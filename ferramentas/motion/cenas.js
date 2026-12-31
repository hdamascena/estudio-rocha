// Composição local. Para o kit narrado, monte na timeline existente.
function montarCenas(root,tl,plan){
  const M=globalThis.MotionEmpresa,S=M.segment;
  function add(parent,tag,cls,text){
    const el=document.createElement(tag);
    el.className=cls;
    if(text!==undefined)el.textContent=text;
    parent.append(el);
    return el;
  }
  const tracks=plan.scenes.map((s,i)=>{
    const scene=add(root,'section',''),plane=add(scene,'div','plane');
    const title=add(scene,'h1','',s.title);
    const group=add(plane,'div',s.items?.length>=3&&+root.dataset.width>+root.dataset.height&&s.kind==='fluxo'?'group compact':'group');
    const len=s.end-s.start;
    const actions=[S(s.start+(i ? .32 : 0),Math.min(.58,len*.3),M.enter(title,s.style))];

    if(i)actions.push(S(s.start,.32,M.transition(scene,s.transition)));
    const at=k=>s.start+len*(.16+.45*k/(s.items||[1]).length);
    if(s.kind==='contador'){
      const count=add(group,'div','count');
      actions.push(S(at(0),len*.6,M.counter(count,s.value)));
    }else if(s.kind==='mapa'){
      add(plane,'div','mapa');
    }else if(s.kind==='barras'){
      const bars=s.items.map((item,k)=>{
        const row=add(group,'div','row');
        add(row,'span','',item);
        const bar=add(add(row,'div','bar'),'div','');
        const count=add(row,'span','');
        actions.push(S(at(0),len*.52,M.counter(count,s.values[k])));
        return bar;
      });
      actions.push(S(at(0),len*.52,M.bars(bars,s.values)));
    }else{
      s.items.forEach((item,k)=>{
        if(k&&s.kind==='fluxo'){
          const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
          svg.setAttribute('viewBox','0 0 40 40');
          svg.style.cssText='margin:auto;width:40px;height:40px';
          const arrow=document.createElementNS(svg.namespaceURI,'path');
          arrow.setAttribute('d','M20 0V36M5 20L20 36L35 20');
          arrow.setAttribute('stroke','currentColor');arrow.setAttribute('fill','none');arrow.setAttribute('stroke-width','4');
          svg.append(arrow);group.append(svg);
          actions.push(S(at(k)-len*.09,len*.09,M.draw([arrow])));
        }
        const card=add(group,'div','card',item);
        actions.push(S(at(k),Math.min(.4,len*.17),M.enter(card,s.style)));
      });
    }
    if(s.camera)actions.push(M.camera(plane,s.camera));
    if(s.route){
      const mover=add(plane,'div','pointer');
      mover.style.cssText='position:absolute;top:0;left:0';
      if(s.kind==='produto'){
        mover.innerHTML='<svg viewBox="0 0 32 42" class="cursor"><path stroke="#171717" stroke-width="2" fill="white" d="M2 2L29 23 17 24 23 36 17 39 11 26 2 35Z"/></svg>';
      }else add(mover,'div','ball');
      actions.push(M.route(mover,s.route,root).sample);
    }
    // Ajuste único antes da reprodução. Impede que o título invada os cartões.
    const gap=root.clientHeight*.035;
    const limit=s.kind==='mapa'?root.clientHeight*.38:group.offsetTop-group.offsetHeight/2;
    for(let n=0;n<9 && title.offsetTop+title.offsetHeight+gap>limit;n++)
      title.style.fontSize=parseFloat(getComputedStyle(title).fontSize)*.92+'px';
    if(title.offsetTop+title.offsetHeight+gap>limit||title.scrollWidth>title.clientWidth+1||
      group.scrollWidth>group.clientWidth+1||group.offsetTop+group.offsetHeight/2>root.clientHeight*.91)
      throw Error('Reduza o texto ou divida a cena '+(i+1));
    scene.hidden=true;
    return {scene,actions};
  });
  let visible=[];
  M.mount(tl,plan.duration,t=>{
    let a=0,b=tracks.length;
    while(a<b){const m=(a+b)>>1;if(plan.scenes[m].start<=t)a=m+1;else b=m;}
    const i=Math.max(0,a-1);
    const active=i&&t<plan.scenes[i].start+.32?[i-1,i]:[i];
    for(const j of visible)if(!active.includes(j))tracks[j].scene.hidden=true;
    for(const j of active){
      const {scene,actions}=tracks[j];
      if(scene.hidden)scene.hidden=false;
      for(const fn of actions)fn(Math.min(t,plan.scenes[j].end));
    }
    visible=active;
  });
}
