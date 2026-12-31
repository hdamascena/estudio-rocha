// GSAP vem do projeto. O estado depende apenas do segundo solicitado.
(function (root) {
  'use strict';
  const clamp = (v,lo=0,hi=1) => Math.min(hi,Math.max(lo,v));
  const smooth = t => t*t*(3-2*t);
  const lerp = (a,b,t) => a+(b-a)*t;
  const valid = (ok,why) => { if (!ok) throw new Error(why); };
  function point(p) {
    valid([p.x,p.y].every(v=>Number.isFinite(v)&&v>=0&&v<=1),'Coordenadas 0..1');
    return p;
  }
  // Centro no espaço da cena. Sem bordas expostas.
  function camera(layer,keys,labels=[]) {
    let prev={x:.5,y:.5,z:1,end:0};
    const shots=keys.map(k=>{
      point(k);
      valid(Number.isFinite(k.z)&&k.z>=1&&Number.isFinite(k.at)&&k.at>=prev.end,'Zoom inválido ou movimentos sobrepostos');
      const distance=Math.hypot(k.x-prev.x,k.y-prev.y);
      const duration=k.duration??(.36+.65*Math.abs(Math.log2(k.z/prev.z))+.9*distance);
      valid(Number.isFinite(duration)&&duration>0,'Duração inválida');
      const item={...k,from:prev,end:k.at+duration,duration};
      prev=item;
      return item;
    });
    layer.style.transformOrigin='0 0';
    const sample=t=>{
      let a=0,b=shots.length;
      while(a<b){const mid=(a+b)>>1;if(shots[mid].at<=t)a=mid+1;else b=mid;}
      const s=shots[a-1];
      let z=1,x=.5,y=.5;
      if(s){
        const p=smooth(clamp((t-s.at)/s.duration));
        z=s.from.z*Math.pow(s.z/s.from.z,p);
        x=lerp(s.from.x,s.x,p); y=lerp(s.from.y,s.y,p);
      }
      const shift=v=>100*clamp(.5-z*v,1-z,0);
      layer.style.transform='translate('+shift(x)+'%,'+shift(y)+'%) scale('+z+')';
      for(const tag of labels) tag.style.scale=String(1/z);
    };
    sample.end=prev.end;
    return sample;
  }
  function draw(paths) {
    const list=Array.from(paths);
    const lens=list.map(path=>path.getTotalLength());
    const total=lens.reduce((a,b)=>a+b,0);
    valid(total>0,'Traçado vazio');
    list.forEach((el,i)=>el.style.strokeDasharray=String(lens[i]));
    return p=>{
      let left=total*clamp(p);
      list.forEach((el,i)=>{
        el.style.strokeDashoffset=String(clamp(lens[i]-left,0,lens[i]));
        el.style.opacity=left<=0?'0':'1';
        left-=lens[i];
      });
    };
  }
  // Máscara de tinta para letras reais. Guias no mesmo sistema de coordenadas do texto.
  function ink(text,guides,width) {
    valid(width>0 && text.ownerSVGElement,'Texto SVG e largura do pincel obrigatórios');
    const svg=text.ownerSVGElement, ns=svg.namespaceURI;
    const mask=document.createElementNS(ns,'mask');
    mask.id='motion-ink-'+(++ink.id);
    for(const d of guides){
      const path=document.createElementNS(ns,'path');
      for(const [key,value] of Object.entries({d,fill:'none',stroke:'white','stroke-width':width,'stroke-linecap':'round','stroke-linejoin':'round'})) path.setAttribute(key,value);
      mask.appendChild(path);
    }
    svg.prepend(mask);
    const paint=draw(mask.children);
    return p=>{paint(p);text.setAttribute('mask',p>=1?'none':'url(#'+mask.id+')');};
  }
  ink.id=0;
  const styles={
    subir:p=>'translateY('+28*(1-p)+'px)',
    aproximar:p=>'scale('+(.89+.11*p)+')',
    lateral:p=>'translateX('+(-48*(1-p))+'px)',
    impacto:p=>'scale('+(1+.38*(1-p)-.09*Math.sin(Math.PI*p))+')',
    girar:p=>'rotate('+(-6*(1-p))+'deg) translateY('+20*(1-p)+'px)',
    suave:()=> 'none'
  };
  function enter(el,name='subir'){
    valid(Object.hasOwn(styles,name),'Estilo desconhecido');
    return p=>{el.style.opacity=String(clamp(p*1.4));el.style.transform=styles[name](smooth(clamp(p)));};
  }
  function counter(el,value,options={}){
    const fmt=new Intl.NumberFormat('pt-BR',Number.isInteger(value)?{maximumFractionDigits:0,...options}:options);
    return p=>el.textContent=fmt.format(value*smooth(clamp(p)));
  }
  function bars(els,values){
    valid(els.length===values.length&&values.length&&values.every(v=>Number.isFinite(v)&&v>=0),'Série inválida');
    const max=Math.max(1,...values);
    return p=>els.forEach((el,i)=>{
      el.style.transformOrigin='left';
      el.style.transform='scaleX('+values[i]/max*smooth(clamp(p*1.4-.4*i/values.length))+')';
    });
  }
  function transition(el,kind){
    valid(['cortina','iris','deslizar','fundir'].includes(kind),'Transição inválida');
    return p=>{
      const q=smooth(clamp(p));
      if(kind==='cortina')el.style.clipPath='inset(0 '+100*(1-q)+'% 0 0)';
      if(kind==='iris')el.style.clipPath='circle('+72*q+'% at center)';
      if(kind==='deslizar')el.style.transform='translateX('+100*(1-q)+'%)';
      if(kind==='fundir')el.style.opacity=String(q);
    };
  }
  // O mesmo instante de contato move a peça e determina o som. Velocidade em larguras normalizadas/s.
  function route(el,keys,viewport) {
    const ux=viewport?viewport.clientWidth:100,uy=viewport?viewport.clientHeight:100;
    const unit=viewport?'px':'%';
    valid(keys.length>0,'Rota vazia');
    const events=[];
    keys.forEach((k,i)=>{
      point(k);
      const last=keys[i-1];
      valid(Number.isFinite(k.t)&&k.t>=0&&(!last||k.t>last.t),'Tempos da rota fora de ordem');
      if(k.type)events.push({id:k.id,type:k.type,t:k.t,x:k.x,size:k.size,sound:k.sound,
        speed:last?clamp(Math.hypot(k.x-last.x,k.y-last.y)/(k.t-last.t)):0});
    });
    const sample=t=>{
      let i=0;
      while(i<keys.length-1&&keys[i+1].t<=t)i++;
      const a=keys[i], b=keys[i+1]||a;
      let p=b===a?0:clamp((t-a.t)/(b.t-a.t));
      if(b.ease)p=smooth(p);
      const x=lerp(a.x,b.x,p),y=lerp(a.y,b.y,p)-4*p*(1-p)*(b.arc||0);
      const press=a.type==='click'?Math.sin(Math.PI*clamp((t-a.t)/.18)):0;
      el.style.transform='translate('+x*ux+unit+','+y*uy+unit+') scale('+(1-.18*press)+')';
    };
    el.style.transformOrigin='0 0';
    return {sample,events};
  }
  function segment(start,length,fn){
    valid(Number.isFinite(start)&&Number.isFinite(length)&&length>0,'Intervalo inválido');
    return t=>fn(clamp((t-start)/length));
  }
  function mount(tl,duration,...tracks){
    valid(Number.isFinite(duration)&&duration>0,'Duração inválida');
    const render=t=>tracks.forEach(fn=>fn(t));
    // Um setter funciona mesmo com seek(..., true), que suprime callbacks do GSAP.
    const clock={get second(){return 0;},set second(t){render(t);}};
    render(0);
    tl.fromTo(clock,{second:0},{second:duration,ease:'none',duration,lazy:false,immediateRender:false},0);
    return tl;
  }
  root.MotionEmpresa={camera,draw,ink,enter,counter,bars,transition,route,segment,mount,styles:Object.keys(styles)};
})(globalThis);
