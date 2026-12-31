// Node + Playwright Core local. Não instala navegador nem usa a rede.
const assert=require('node:assert/strict');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {chromium}=require(process.env.MOTION_PLAYWRIGHT||'playwright-core');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
  const page=await browser.newPage({viewport:{width:1040,height:900},offline:true});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto(pathToFileURL(process.argv[2]||path.join(__dirname,'catalogo.html')).href);
  await page.evaluate(()=>document.fonts.ready);
  assert.deepEqual(errors,[]);
  const go=t=>page.evaluate(t=>demo.jump(t),t);
  const snap=async()=>{await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))));return page.locator('main').screenshot()};
  const state=await page.evaluate(()=>{
    const samples=[0,.55,1.2,2,3.5,4.1,5.4,7.9,8.17,9.23,11.7,12.27,14.4,15.8];
    const get=()=>[...document.querySelectorAll('section:not([hidden])')].map(s=>s.outerHTML).join('');
    demo.jump(0);
    const expected=[];
    for(const t of samples){
      for(let u=demo.timeline.time();u<t;u+=1/30)demo.timeline.time(u,false);
      demo.jump(t);expected.push(get());
    }
    const bad=[];
    for(const i of samples.keys()){
      demo.jump(16);demo.jump(samples[i]);if(get()!==expected[i])bad.push(samples[i]);
    }
    return {bad,events:demo.events};
  });
  assert.deepEqual(state.bad,[]);
  assert.deepEqual(state.events.map(e=>e.t),[2,14.3]);
  for(const t of [1.3,5.4,10.2,14.38]){
    await go(t); const a=await snap();
    await go(16); await go(t); assert.ok(a.equals(await snap()),'pixels diferentes em '+t);
  }
  const width=async t=>{await go(t);return page.locator('.tag').evaluate(el=>el.getBoundingClientRect().width)};
  assert.ok(Math.abs(await width(0)-await width(2))<.05);
  for(const w of [390,1040]){
    await page.setViewportSize({width:w,height:900});
    for(const t of [2,7.9,11.9,15.9]){
      await go(t);
      const bad=await page.evaluate(()=>{
       const box=document.querySelector('main').getBoundingClientRect();
       return [...document.querySelectorAll('section:not([hidden]) :is(h2,.tag,text,#count,#cta)')].filter(el=>{
        const r=el.getBoundingClientRect();return r.left<box.left||r.right>box.right||r.top<box.top||r.bottom>box.bottom;
       }).map(el=>el.textContent);
      });
      assert.deepEqual(bad,[]);
      if(process.env.MOTION_SHOTS&&w===1040)require('node:fs').writeFileSync(path.join(process.env.MOTION_SHOTS,t+'.png'),await snap());
    }
  }
  for(const style of await page.locator('option').allTextContents()){
    await page.selectOption('select',style);await go(12.34);
    assert.ok(await page.locator('section:nth-of-type(4) h2').evaluate(el=>Number(el.style.opacity)>0));
  }
  const ms=await page.evaluate(()=>{
    const start=performance.now();
    for(let i=0;i<480;i++)demo.jump(i/30);
    return performance.now()-start;
  });
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify({quadros:480,msDOM:ms,estados:14,comparacoesPixels:4,larguras:[390,1040],eventos:state.events}));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
