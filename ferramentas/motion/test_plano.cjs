const assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const prepare=require('./preparar.cjs'), example=require('./exemplo.json');
const normalized=prepare(example);
assert.deepEqual(prepare(JSON.parse(JSON.stringify(normalized))),normalized);
assert.equal(normalized.events.length,1);
assert.throws(()=>prepare({...example,events:[{id:'abrir',type:'hit',t:1}]}));
assert.throws(()=>prepare({...example,events:[{id:'fora',type:'hit',t:12}]}));
const M=globalThis.MotionEmpresa;
assert.throws(()=>M.camera({style:{}},[{x:0,y:1,z:.8,at:0}]));
assert.throws(()=>M.camera({style:{}},[{x:.5,y:.5,z:2,at:0},{x:.5,y:.5,z:1,at:.1}]));
const el={style:{}};
const camera=M.camera(el,[{x:0,y:1,z:2,at:0}]);camera(2);assert.equal(el.style.transform,'translate(0%,-100%) scale(2)');
assert.ok(camera.end>M.camera(el,[{x:.5,y:.5,z:1.1,at:0}]).end);
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'Estúdio motion '));
const {execFileSync}=require('node:child_process');
try {
 const p=structuredClone(example);
 p.scenes[0].items.push('Cobertura');
 p.scenes.push({start:12,end:15,title:'Contato',kind:'mapa',subject:'Bola',transition:'iris',style:'suave',
 route:[{t:12,x:.2,y:.4},{t:13,x:.6,y:.5,id:'toque',type:'hit'}]});
 p.scenes.push({start:15,end:18,title:'Resumo',kind:'cartao',subject:'Recado',transition:'fundir',style:'girar',items:['Fim']});
 p.duration=18;
 fs.writeFileSync(path.join(dir,'plano.json'),JSON.stringify(p));
 for(const ratio of ['9x16','16x9']){
  const args=[path.join(__dirname,'preparar.cjs'),path.join(dir,'plano.json'),path.join(dir,ratio),ratio];
  execFileSync(process.execPath,args);
  assert.throws(()=>execFileSync(process.execPath,args,{stdio:'pipe'}));
  assert.equal(JSON.parse(fs.readFileSync(path.join(dir,ratio,'plano.json'))).events.length,2);
 }
 console.log('Planos, rotas, câmera, duplicação, limites e formatos OK');
 if(process.env.MOTION_PLAYWRIGHT){
  const {chromium}=require(process.env.MOTION_PLAYWRIGHT);
  (async()=>{
   const browser=await chromium.launch({channel:'chrome'});
   try{
    for(const ratio of ['9x16','16x9']){
     const page=await browser.newPage({offline:true});
     const errors=[];page.on('pageerror',e=>errors.push(e.message));
     await page.goto(require('node:url').pathToFileURL(path.join(dir,ratio,'index.html')).href);
     assert.deepEqual(errors,[]);
     const bad=await page.evaluate(()=>{
       const bad=[];
       for(const t of [2.9,5.9,8.9,11.9,14.9,17.9,2.9]){
         window.__timelines.main.seek(t);
         const s=document.querySelector('section:not([hidden])');
         const bounds=s.getBoundingClientRect(), title=s.querySelector('h1').getBoundingClientRect();
         const group=s.querySelector('.group').getBoundingClientRect();
         if(title.bottom>=group.top||group.bottom>bounds.bottom)bad.push(t);
       }
       return bad;
     });
     assert.deepEqual(bad,[]);
    }
    console.log('Seis modelos no Chrome em dois formatos OK');
   }finally{await browser.close()}
  })().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>fs.rmSync(dir,{recursive:true,force:true}));
 }else fs.rmSync(dir,{recursive:true,force:true});
}catch(err){fs.rmSync(dir,{recursive:true,force:true});throw err}
