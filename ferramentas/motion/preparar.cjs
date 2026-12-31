// Gera composição visual local e plano normalizado. Nunca sobrescreve uma pasta.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
require('./motion.js');
const M=globalThis.MotionEmpresa;
const read=file=>JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,''));
function prepare(p){
  assert.ok(typeof p.brand==='string'&&p.brand.trim()&&Number.isFinite(p.duration)&&p.duration>0);
  assert.ok(p.colors.length===3&&p.colors.every(c=>/^#[\da-f]{6}$/i.test(c)),'Esperava três cores hex');
  const events=(p.events||[]).filter(e=>e.source!=='motion-v1');
  const ids=new Set();
  let t=0;
  for(const s of p.scenes){
    assert.ok(Number.isFinite(s.start)&&s.start===t&&Number.isFinite(s.end)&&s.end-t>=1,'Cenas contíguas de pelo menos 1 s');
    const dummy={style:{}};
    assert.ok(s.style&&s.transition&&s.subject,'Faltam estilo, transição ou assunto');
    M.enter(dummy,s.style);M.transition(dummy,s.transition);
    assert.ok(typeof s.title==='string'&&s.title.length>0);
    assert.ok(['fluxo','barras','produto','contador','cartao','mapa'].includes(s.kind),'Modelo desconhecido');
    if(s.kind==='contador')assert.ok(Number.isFinite(s.value));
    if(['fluxo','barras','produto','cartao'].includes(s.kind))
      assert.ok(s.items.length>0&&s.items.length<=4&&s.items.every(x=>typeof x==='string'&&x.trim()));
    if(s.kind==='barras')M.bars(s.items,s.values);
    if(s.route){
      assert.ok(s.route.every(k=>k.t>=s.start&&k.t<s.end));
      events.push(...M.route(dummy,s.route).events.map(e=>({...e,source:"motion-v1"})));
    }
    if(s.camera){
      const cam=M.camera(dummy,s.camera);
      assert.ok(s.camera.every(k=>k.at>=s.start&&k.at<s.end));
      assert.ok(cam.end<=s.end+1e-6,'Câmera ultrapassa a cena');
      for(const k of s.camera)if(k.id)events.push({source:"motion-v1",type:'zoom',id:k.id,t:k.at,x:k.x,sound:k.sound});
    }
    t=s.end;
  }
  assert.equal(t,p.duration);
  for(const e of events){
    assert.ok(typeof e.id==='string'&&e.id.trim()&&!ids.has(e.id),'Evento sem id único');
    ids.add(e.id);
    assert.ok(Number.isFinite(e.t)&&e.t>=0&&e.t<t,'Evento fora do vídeo');
    assert.ok(['hit','land','net','zoom','pop','click'].includes(e.type));
  }
  return {...p,events:events.sort((a,b)=>a.t-b.t)};
}
module.exports=prepare;
if(require.main===module){
 const [input,out,format='16x9']=process.argv.slice(2);
 assert.ok(input&&out&&['16x9','9x16'].includes(format),'node preparar.cjs fonte.json pasta-nova [16x9|9x16]');
 const p=prepare(read(input)),vertical=format==='9x16';
 const assets=['motion.js','cenas.js','../../kit/lousa/assets/gsap.min.js'].map(f=>path.resolve(__dirname,f));
 assets.forEach(f=>fs.accessSync(f));
 const w=vertical?1080:1920,h=vertical?1920:1080;
 const html=`<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Estúdio</title>
 <style>*{box-sizing:border-box}body{margin:0;font-family:Arial,sans-serif}#root{position:relative;width:${w}px;height:${h}px;overflow:hidden;background:${p.colors[0]};color:${p.colors[1]};--accent:${p.colors[2]}}
 section[hidden]{display:none!important}section,.plane{position:absolute;inset:0}section{overflow:hidden;background:${p.colors[0]}}h1{position:absolute;left:10%;top:13%;width:78%;font-size:${vertical?74:84}px;margin:0;line-height:1.07;letter-spacing:-.03em}
 .group{position:absolute;left:12%;width:74%;top:58%;transform:translateY(-50%);display:grid;gap:28px;font-size:52px}
 .compact{gap:10px;font-size:44px}.compact .card{padding:12px 26px}.row{display:flex;align-items:center;gap:28px}.bar{flex:1;min-width:20%}.row span:last-child{width:4em;text-align:right}.bar div{height:42px;background:var(--accent);border-radius:12px}
 .card{padding:24px 36px;background:var(--accent);color:${p.colors[0]};border-radius:20px;font-weight:bold;text-align:center}
 svg{display:block}.cursor{width:68px}.count{color:var(--accent);font-size:174px;font-weight:bold;text-align:center}
 .ball{position:absolute;left:-25px;top:-25px;border-radius:50%;width:50px;height:50px;background:var(--accent)}
 .mapa{position:absolute;left:12%;top:38%;width:74%;height:37%;border:6px solid currentColor;background:linear-gradient(90deg,transparent 49.7%,currentColor 49.7% 50.3%,transparent 50.3%)}${vertical? 'h1{left:20%;top:21%;width:50%;font-size:54px}.group{left:19%;width:51%;top:50%;gap:14px;font-size:40px}.card{padding:16px 20px}.row{gap:14px}.count{font-size:118px}.row span:last-child{width:3em}.bar div{height:30px}':''}</style></head>
 <body><div id="root" data-composition-id="main" data-start="0" data-duration="${p.duration}" data-width="${w}" data-height="${h}"></div>
 <script src="assets/gsap.min.js"></script><script src="assets/motion.js"></script><script src="assets/cenas.js"></script>
 <script>const tl=gsap.timeline({paused:true});montarCenas(document.querySelector('#root'),tl,${JSON.stringify(p).replaceAll('<','\\u003c')});window.__timelines=window.__timelines||{};window.__timelines.main=tl;</script></body></html>`;
 fs.mkdirSync(out);
 fs.mkdirSync(path.join(out,'assets'));
 assets.forEach(f=>fs.copyFileSync(f,path.join(out,'assets',path.basename(f))));
 fs.writeFileSync(path.join(out,'index.html'),html);
 fs.writeFileSync(path.join(out,'plano.json'),JSON.stringify(p,null,2));
}
