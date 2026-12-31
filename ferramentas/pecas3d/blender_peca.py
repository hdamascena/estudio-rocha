"""Roda DENTRO do Blender (chamado por pecas3d.py): blender -b --factory-startup --python blender_peca.py -- config.json
Constrói peças 3D a partir de uma linguagem própria (veja LEIA-ME.md), exporta GLB, renderiza uma prévia
e imprime uma linha `PECA3D_JSON:{...}` com o relatório. Só a API de dados do Blender (bmesh, modificador
booleano avaliado); bpy.ops só para limpar a cena, exportar e renderizar. Inspirado na ideia do Forma
(uma linha descreve a peça); nenhum código dele foi lido ou copiado."""
import ast, difflib, inspect, json, math, re, sys, time
import bpy, bmesh
from mathutils import Matrix, Vector

LIM_NOS, LIM_SEG, LIM_REP = 2000, 128, 200
UNIDADES = {"m": 1.0, "cm": 0.01, "mm": 0.001}  # o que o script escreve vale nesta unidade; o GLB sai em metros
CORES = {"vermelho": "#d62828", "laranja": "#ff6a00", "amarelo": "#fcbf49", "verde": "#2a9d8f", "azul": "#1d4ed8",
         "branco": "#f5f5f5", "preto": "#1a1a1a", "cinza": "#8d99ae", "madeira": "#a9744f", "metal": "#b0b7c3"}


class Erro(Exception):
    tipo = "script"  # "geometria" quando a peça sai inválida (código de saída 3 na linha de comando)

    def __init__(self, msg, linha=None):
        super().__init__(msg)
        self.linha = linha


class ErroGeometria(Erro):
    tipo = "geometria"


def _sugere(nome_, opcoes):
    t = difflib.get_close_matches(str(nome_), list(opcoes), n=1, cutoff=0.6)
    return f" Você quis dizer '{t[0]}'?" if t else ""


_MATS = {}


def _material(c, metal, rug):
    """Um material por combinação de cor, metal e rugosidade (compartilhado entre as peças)."""
    k = (c, metal, rug)
    if k not in _MATS:
        m = bpy.data.materials.new(f"mat{c}")
        m.use_nodes = True
        pb = m.node_tree.nodes["Principled BSDF"]
        pb.inputs["Base Color"].default_value = _linear(c)
        pb.inputs["Metallic"].default_value, pb.inputs["Roughness"].default_value = metal, rug
        m["hex"] = c
        _MATS[k] = m
    return _MATS[k]


class Peca:
    """Um sólido: malha (com materiais nos próprios slots) + nome. Toda operação devolve uma Peca nova."""
    def __init__(s, me, nome="peca"):
        s.me, s.nome = me, nome
        if not me.materials:
            me.materials.append(_material("#c8c8c8", 0.0, 0.6))

    def com(s, me):
        """Nova peça com a malha `me` (sem materiais) herdando nome e materiais desta."""
        for m in s.me.materials:
            me.materials.append(m)
        return Peca(me, s.nome)


# ---------- helpers ----------
def _num(**kv):
    for k, v in kv.items():
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise Erro(f"{k} deve ser um número (recebi {v!r})")


def _pos(**kv):
    _num(**kv)
    for k, v in kv.items():
        if v <= 0:
            raise Erro(f"{k} deve ser maior que 0 (recebi {v})")


def _seg(n, minimo=3):
    _num(seg=n)
    n = int(n)
    if not minimo <= n <= LIM_SEG:
        raise Erro(f"seg deve ficar entre {minimo} e {LIM_SEG} (recebi {n})")
    return n


def _malha(bm):
    me = bpy.data.meshes.new("m")
    bm.to_mesh(me)
    bm.free()
    return me


def _bm(p):
    bm = bmesh.new()
    bm.from_mesh(p.me)
    return bm


def _peca(p):
    if not isinstance(p, Peca):
        raise Erro("esta operação espera uma peça (use caixa, cilindro, cone, esfera ou o resultado de outra operação)")
    return p


def _mat(p, m):
    bm = _bm(_peca(p))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    if m.determinant() < 0:  # espelhar vira a peça do avesso; recalcular as normais estragaria cascas com cavidade
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return p.com(_malha(bm))


def _juntar(ps):
    bm = bmesh.new()
    for p in ps:
        bm.from_mesh(p.me)
    return ps[0].com(_malha(bm))


# ---------- primitivas: centradas na origem, eixo Z para cima, medidas em metros ----------
def caixa(x, y, z):
    _pos(x=x, y=y, z=z)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x, y, z), verts=bm.verts)
    return Peca(_malha(bm))


def cone(raio_base, raio_topo, altura, seg=32):
    _pos(raio_base=raio_base, altura=altura)
    _num(raio_topo=raio_topo)
    if raio_topo < 0:
        raise Erro("raio_topo deve ser 0 (ponta) ou maior")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=_seg(seg), radius1=raio_base,
                          radius2=raio_topo, depth=altura)
    return Peca(_malha(bm))


def cilindro(raio, altura, seg=32):
    return cone(raio, raio, altura, seg)


def esfera(raio, seg=24):
    _pos(raio=raio)
    seg = _seg(seg, 4)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(3, seg // 2), radius=raio)
    return Peca(_malha(bm))


def _pontos(pts, minimo=3):
    ok = isinstance(pts, list) and minimo <= len(pts) <= 512 and all(
        isinstance(q, list) and len(q) == 2 and all(isinstance(v, (int, float)) for v in q) for q in pts)
    if not ok:
        raise Erro(f"pontos deve ser uma lista de pelo menos {minimo} pares, ex.: [(0, 0), (1, 0), (1, 1)]")
    return pts


def plano(x, y):
    """Superfície aberta (piso, fundo), não é sólida: só sai com --aberta-ok."""
    _pos(x=x, y=y)
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((sx * x / 2, sy * y / 2, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    return Peca(_malha(bm))


def revolucao(pontos, seg=32):
    """Gira o contorno [(raio, z), ...] em volta do eixo Z. O contorno fecha sozinho; raio 0 toca o eixo."""
    pts, seg = _pontos(pontos), _seg(seg)
    if any(r < 0 for r, _ in pts):
        raise Erro("o raio (primeiro número de cada par) não pode ser negativo")
    bm = bmesh.new()
    aneis = [[bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z))
              for k in range(seg)] if r > 0 else [bm.verts.new((0, 0, z))] for r, z in pts]
    try:
        for i, a in enumerate(aneis):
            b = aneis[(i + 1) % len(aneis)]
            if len(a) == 1 and len(b) == 1:
                continue  # aresta em cima do eixo não gera superfície
            for k in range(seg):
                k2 = (k + 1) % seg
                bm.faces.new([a[0], b[k2], b[k]] if len(a) == 1 else [a[k], a[k2], b[0]] if len(b) == 1
                             else [a[k], a[k2], b[k2], b[k]])
    except ValueError:
        raise Erro("o contorno tem pontos repetidos ou se cruza")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return Peca(_malha(bm))


def extruda(pontos, altura):
    """Contorno plano [(x, y), ...] (sem furos) esticado na altura (eixo Z), centrado."""
    pts = _pontos(pontos)
    _pos(altura=altura)
    bm = bmesh.new()
    try:
        f = bm.faces.new([bm.verts.new((x, y, -altura / 2)) for x, y in pts])
    except ValueError:
        raise Erro("o contorno tem pontos repetidos")
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, altura), verts=[g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return Peca(_malha(bm))


# ---------- operações (o primeiro argumento é a peça; com '|' ele vem da esquerda) ----------
def move(p, x=0, y=0, z=0):
    _num(x=x, y=y, z=z)
    return _mat(p, Matrix.Translation((x, y, z)))


def gira(p, x=0, y=0, z=0):
    """Graus, em torno de X, depois Y, depois Z."""
    _num(x=x, y=y, z=z)
    r = lambda a, e: Matrix.Rotation(math.radians(a), 4, e)
    return _mat(p, r(z, "Z") @ r(y, "Y") @ r(x, "X"))


def escala(p, x, y=None, z=None):
    y, z = (x if y is None else y), (x if z is None else z)
    _pos(x=x, y=y, z=z)
    return _mat(p, Matrix.Diagonal((x, y, z, 1.0)))


def apoia(p):
    """Desce ou sobe a peça até a base tocar z=0 (o chão)."""
    zmin = min(v.co.z for v in _peca(p).me.vertices)
    return move(p, 0, 0, -zmin)


def espelha(p, eixo="x"):
    """Junta a peça com o espelho dela no plano que passa pela origem (eixo x, y ou z)."""
    if eixo not in ("x", "y", "z"):
        raise Erro(f"eixo deve ser 'x', 'y' ou 'z' (recebi {eixo!r})")
    d = {"x": (-1, 1, 1), "y": (1, -1, 1), "z": (1, 1, -1)}[eixo]
    return _juntar([_peca(p), _mat(p, Matrix.Diagonal((*d, 1.0)))])


def repete(p, n, dx=0, dy=0, dz=0):
    """n cópias (sem unir) deslocadas de (dx,dy,dz) uma da outra. As cópias não devem se sobrepor."""
    _num(n=n, dx=dx, dy=dy, dz=dz)
    if not 2 <= int(n) <= LIM_REP:
        raise Erro(f"n deve ficar entre 2 e {LIM_REP} (recebi {n})")
    return _juntar([move(p, i * dx, i * dy, i * dz) for i in range(int(n))])


def bisel(p, raio, seg=2, onde="todas"):
    """Arredonda quinas vivas (ângulo > 30 graus; curvas suaves ficam como estão).
    onde: 'todas', 'topo' (arestas no plano mais alto), 'base' (no mais baixo) ou 'verticais'."""
    _pos(raio=raio)
    if onde not in ("todas", "topo", "base", "verticais"):
        raise Erro(f"onde deve ser 'todas', 'topo', 'base' ou 'verticais' (recebi {onde!r})")
    bm = _bm(_peca(p))
    zs = [v.co.z for v in bm.verts]
    tol = max(1e-6, 1e-3 * (max(zs) - min(zs)))  # relativa ao tamanho da peça, não absoluta

    def vale(e):
        a, b = e.verts
        return {"todas": True, "topo": min(a.co.z, b.co.z) > max(zs) - tol, "base": max(a.co.z, b.co.z) < min(zs) + tol,
                "verticais": abs(a.co.z - b.co.z) > 0.7 * e.calc_length()}[onde]
    quinas = [e for e in bm.edges if e.calc_face_angle(None) is not None
              and e.calc_face_angle(None) > math.radians(30) and vale(e)]
    if not quinas:
        raise Erro(f"nenhuma quina viva encontrada para onde={onde!r}")
    if quinas:
        bmesh.ops.bevel(bm, geom=quinas, offset=raio, segments=_seg(seg, 1), affect="EDGES", clamp_overlap=True)
    return p.com(_malha(bm))


def cor(p, c, metal=0.0, rugosidade=0.6):
    """Pinta a peça inteira. c = '#rrggbb' ou um nome (vermelho, laranja, amarelo, verde, azul, branco, preto,
    cinza, madeira, metal). Cada parte mantém a sua cor quando unida com une()."""
    c = CORES.get(c, c)
    if not (isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c)):
        raise Erro(f"cor deve ser '#rrggbb' ou um nome de {sorted(CORES)} (recebi {c!r}).{_sugere(c, CORES)}")
    _num(metal=metal, rugosidade=rugosidade)
    me = _peca(p).me.copy()
    me.materials.clear()
    me.materials.append(_material(c.lower(), float(metal), float(rugosidade)))
    for pl in me.polygons:
        pl.material_index = 0
    return Peca(me, p.nome)


def nome(p, texto):
    if not isinstance(texto, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", texto):
        raise Erro("nome deve ter 1 a 40 letras, números, '_' ou '-' (sem espaço nem acento)")
    return Peca(_peca(p).me.copy(), texto)


def casca(p, espessura, aberta_topo=False):
    """Oca a peça: parede de `espessura` para dentro. aberta_topo=True tira a tampa de cima (copo, caixa aberta).
    Faça o bisel antes da casca."""
    _pos(espessura=espessura)
    bm = _bm(_peca(p))
    if aberta_topo:
        zs = [v.co.z for v in bm.verts]
        zmax, tol = max(zs), max(1e-6, 1e-3 * (max(zs) - min(zs)))
        topo = [f for f in bm.faces if f.normal.z > 0.7 and all(abs(v.co.z - zmax) < tol for v in f.verts)]
        if not topo:
            raise Erro("não achei uma face plana no topo para abrir")
        bmesh.ops.delete(bm, geom=topo, context="FACES")
    me = _malha(bm)
    for m in p.me.materials:
        me.materials.append(m)
    o = bpy.data.objects.new("c", me)
    bpy.context.scene.collection.objects.link(o)
    mod = o.modifiers.new("c", "SOLIDIFY")
    mod.thickness, mod.offset, mod.use_even_offset = espessura, -1.0, True
    bpy.context.view_layer.update()
    novo = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)
    if not novo.vertices:
        raise Erro("a casca ficou vazia: espessura grande demais para a peça?")
    return Peca(novo, p.nome)


def radial(p, n):
    """n cópias giradas em volta do eixo Z (360/n graus entre elas). Afaste a peça do centro com move() antes."""
    _num(n=n)
    if not 2 <= int(n) <= LIM_REP:
        raise Erro(f"n deve ficar entre 2 e {LIM_REP} (recebi {n})")
    return _juntar([gira(p, z=360.0 * i / int(n)) for i in range(int(n))])


def _booleana(p, q, op):
    _peca(p), _peca(q)
    col = bpy.context.scene.collection
    oa, ob = (bpy.data.objects.new(n, m.copy()) for n, m in (("a", p.me), ("b", q.me)))
    for o in (oa, ob):
        col.objects.link(o)
    mod = oa.modifiers.new("bool", "BOOLEAN")
    mod.operation, mod.object, mod.solver = op, ob, "EXACT"
    mod.material_mode = "TRANSFER"  # cada parte leva a própria cor para o resultado
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(oa.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for o in (oa, ob):
        m = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(m)
    if not me.vertices:
        raise Erro("o resultado ficou vazio: as duas peças não se tocam, ou o corte consumiu tudo. "
                   "Confira posições com move() e tamanhos")
    return Peca(me, p.nome)


def une(p, q):
    return _booleana(p, q, "UNION")


def corta(p, q):
    """Tira de p o volume de q."""
    return _booleana(p, q, "DIFFERENCE")


def cena(*pecas):
    """Várias peças separadas (cada uma vira um objeto com a sua cor) no mesmo GLB."""
    if not pecas:
        raise Erro("cena() precisa de pelo menos uma peça")
    return [_peca(p) for p in pecas]


PRIM = {f.__name__: f for f in (caixa, cilindro, cone, esfera, plano, revolucao, extruda)}
OPS = {f.__name__: f for f in (move, gira, escala, apoia, espelha, repete, radial, bisel, casca, cor, nome, une, corta)}
FUN = {**PRIM, **OPS, "cena": cena}


# ---------- interpretador seguro: só números, textos, nomes definidos, chamadas da lista e '|' ----------
def _uso(nome_f, pipe):
    ps = list(inspect.signature(FUN[nome_f]).parameters.values())[1 if pipe else 0:]
    return f"{nome_f}({', '.join(map(str, ps))})"


def chama(no, env, esq=None):
    if not isinstance(no.func, ast.Name) or no.func.id not in FUN:
        quem = getattr(no.func, "id", "?")
        raise Erro(f"função desconhecida '{quem}'.{_sugere(quem, FUN)} Funções: {', '.join(sorted(FUN))}", no.lineno)
    f, pipe = no.func.id, esq is not None
    if pipe and f not in OPS:
        raise Erro(f"'{f}' cria uma peça e não pode vir depois de '|'. Depois do '|' use: {', '.join(sorted(OPS))}",
                   no.lineno)
    if any(k.arg is None for k in no.keywords):
        raise Erro("'**' não é aceito", no.lineno)
    args = ([esq] if pipe else []) + [avalia(a, env) for a in no.args]
    kw = {k.arg: avalia(k.value, env) for k in no.keywords}
    try:
        return FUN[f](*args, **kw)
    except TypeError:
        raise Erro(f"argumentos inválidos. Uso: {_uso(f, pipe)}", no.lineno)
    except Erro as e:
        e.linha = e.linha or no.lineno
        e.args = (f"{f}(): {e}",)
        raise


def avalia(no, env):
    t = type(no)
    if t is ast.Constant and isinstance(no.value, (int, float, str, bool)):
        return no.value
    if t is ast.UnaryOp and isinstance(no.op, (ast.USub, ast.UAdd)):
        v = avalia(no.operand, env)
        if isinstance(v, (int, float)):
            return -v if isinstance(no.op, ast.USub) else v
    if t is ast.Name:
        if no.id in env:
            return env[no.id]
        raise Erro(f"'{no.id}' não foi definido antes.{_sugere(no.id, env)} Defina com: {no.id} = caixa(1, 1, 1)", no.lineno)
    if t is ast.BinOp and isinstance(no.op, ast.BitOr):
        esq = avalia(no.left, env)
        if not isinstance(esq, Peca):
            raise Erro("o lado esquerdo do '|' deve ser uma peça", no.lineno)
        if not isinstance(no.right, ast.Call):
            raise Erro(f"depois do '|' use uma operação, por exemplo corta(...). Operações: {', '.join(sorted(OPS))}",
                       no.lineno)
        return chama(no.right, env, esq)
    if t is ast.BinOp and isinstance(no.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
        a, b = avalia(no.left, env), avalia(no.right, env)
        if all(isinstance(v, (int, float)) for v in (a, b)):
            try:
                return {ast.Add: a + b, ast.Sub: a - b, ast.Mult: a * b, ast.Div: a / b}[type(no.op)]
            except ZeroDivisionError:
                raise Erro("divisão por zero", no.lineno)
    if t is ast.Call:
        return chama(no, env)
    if t in (ast.List, ast.Tuple):
        if len(no.elts) > 512:
            raise Erro("lista com mais de 512 itens", no.lineno)
        return [avalia(e, env) for e in no.elts]
    raise Erro("expressão não permitida (só números, textos, nomes definidos, chamadas como caixa(1,2,3) e '|')",
               getattr(no, "lineno", None))


def interpreta(codigo):
    tree = ast.parse(codigo)
    if sum(1 for _ in ast.walk(tree)) > LIM_NOS:
        raise Erro(f"script grande demais (mais de {LIM_NOS} nós)")
    env, ultimo, fator = {}, None, 1.0
    for st in tree.body:
        if isinstance(st, ast.Expr) and isinstance(st.value, ast.Call) and getattr(st.value.func, "id", "") == "unidades":
            a = st.value.args
            if len(a) != 1 or not isinstance(a[0], ast.Constant) or a[0].value not in UNIDADES:
                raise Erro('uso: unidades("m"), unidades("cm") ou unidades("mm"), sozinha em uma linha', st.lineno)
            fator = UNIDADES[a[0].value]
        elif isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
            ultimo = env[st.targets[0].id] = avalia(st.value, env)
        elif isinstance(st, ast.Expr):
            ultimo = avalia(st.value, env)
        else:
            raise Erro("só são aceitas linhas 'nome = expressão' ou uma expressão", st.lineno)
    if ultimo is None:
        raise Erro("o script está vazio. Exemplo: caixa(4, 2, 0.4) | corta(cilindro(0.5, 1))")
    saida = ultimo if isinstance(ultimo, list) else [ultimo]
    if not all(isinstance(p, Peca) for p in saida):
        raise Erro("a última linha deve ser uma peça ou cena(...)")
    return saida, fator


# ---------- saída: acabamento, GLB, prévia, relatório ----------
def _linear(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]


def _acabamento(me):
    """Faces suaves e quinas vivas (>30 graus) marcadas, para curvas sem facetas e cantos duros."""
    bm = bmesh.new()
    bm.from_mesh(me)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        a = e.calc_face_angle(None)
        e.smooth = not (a is not None and a > math.radians(30))
    bm.to_mesh(me)
    bm.free()


def _estatisticas(p):
    bm = _bm(p)
    abertas = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    tri = bmesh.ops.triangulate(bm, faces=bm.faces)
    vol = abs(bm.calc_volume()) if not abertas else None
    n_tri = len(bm.faces)
    cs = [v.co for v in bm.verts]
    mn = [min(c[i] for c in cs) for i in range(3)]
    mx = [max(c[i] for c in cs) for i in range(3)]
    bm.free()
    return {"nome": p.nome, "tamanho_m": [round(mx[i] - mn[i], 4) for i in range(3)],
            "min_m": [round(x, 4) for x in mn], "max_m": [round(x, 4) for x in mx],
            "triangulos": n_tri, "volume_m3": None if vol is None else round(vol, 6),
            "estanque": abertas == 0, "arestas_abertas": abertas,
            "cores": [m["hex"] for m in p.me.materials if "hex" in m.keys()]}


def _previa(objs, caminho):
    sc = bpy.context.scene
    mn = Vector([min(o.bound_box[i][k] + o.location[k] for o in objs for i in range(8)) for k in range(3)])
    mx = Vector([max(o.bound_box[i][k] + o.location[k] for o in objs for i in range(8)) for k in range(3)])
    centro, raio = (mn + mx) / 2, max((mx - mn).length / 2, 0.01)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    d = Vector((1.0, -1.3, 0.8)).normalized()
    cam.location = centro + d * raio * 3.2
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.clip_start, cam.data.clip_end = raio / 100, raio * 20
    sc.camera = cam
    sol = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))
    sol.data.energy = 3.0
    sol.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    sc.collection.objects.link(sol)
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.44, 0.48, 1)
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 16
    sc.render.resolution_x = sc.render.resolution_y = 768
    sc.render.filepath = caminho
    bpy.ops.render.render(write_still=True)


def principal(cfg):
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()
    pecas, fator = interpreta(cfg["codigo"])
    if fator != 1.0:
        pecas = [_mat(p, Matrix.Diagonal((fator, fator, fator, 1.0))) for p in pecas]
    t1 = time.time()
    nomes_usados, objs = set(), []
    for i, p in enumerate(pecas):
        n = p.nome if p.nome != "peca" else (cfg["nome"] if len(pecas) == 1 else f"{cfg['nome']}_{i + 1}")
        while n in nomes_usados:
            n += "_"
        nomes_usados.add(n)
        p.nome = n
        _acabamento(p.me)
        o = bpy.data.objects.new(n, p.me)
        bpy.context.scene.collection.objects.link(o)
        objs.append(o)
    estat = [_estatisticas(p) for p in pecas]
    abertas = [e for e in estat if not e["estanque"]]
    if abertas and not cfg.get("aberta_ok"):
        e = abertas[0]
        raise ErroGeometria(f"a peça '{e['nome']}' não é fechada ({e['arestas_abertas']} arestas soltas ou com mais de "
                            "2 faces), então não foi exportada. Causas comuns: contorno da revolucao/extruda errado, "
                            "uso de plano() (superfície), bisel maior que a quina. Para exportar assim mesmo: --aberta-ok")
    saida = cfg["saida"]
    glb = f"{saida}/{cfg['nome']}.glb"
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", export_yup=True, export_materials="EXPORT",
                              export_cameras=False, export_lights=False, use_selection=False)
    t2 = time.time()
    png = None
    if cfg.get("previa", True):
        png = f"{saida}/{cfg['nome']}.png"
        _previa(objs, png)
    t3 = time.time()
    import os
    return {"ok": True, "nome": cfg["nome"], "pecas": estat, "glb": glb,
            "glb_bytes": os.path.getsize(glb), "png": png,
            "tempo_s": {"construir": round(t1 - t0, 2), "exportar": round(t2 - t1, 2), "previa": round(t3 - t2, 2)}}


if __name__ == "__main__":
    cfg = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
    try:
        res = principal(cfg)
    except SyntaxError as e:
        res = {"ok": False, "tipo": "script", "linha": e.lineno, "erro": f"sintaxe inválida: {e.msg}. Exemplo: caixa(4, 2, 0.4) | corta(cilindro(0.5, 1))"}
    except Erro as e:
        res = {"ok": False, "tipo": e.tipo, "linha": e.linha, "erro": str(e)}
    except Exception as e:  # erro do Blender: devolve a causa em uma linha, não o traceback inteiro
        res = {"ok": False, "tipo": "script", "linha": None, "erro": f"erro interno do Blender: {type(e).__name__}: {e}"}
    print("PECA3D_JSON:" + json.dumps(res, ensure_ascii=True))
    sys.stdout.flush()
    sys.exit(0 if res["ok"] else 1)
