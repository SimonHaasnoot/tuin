// kleine beeldjes van elk standpunt voor de balk onderin: node plek.js v6 [v5 ...]
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
for(const id of process.argv.slice(2)){const p=await b.newPage({viewport:{width:400,height:250}});await p.goto('http://localhost:8123/?licht#'+id);await p.waitForFunction(()=>window.tuin,null,{timeout:90000});
await p.addStyleTag({content:'body>*:not(#beeld){visibility:hidden!important}'});const N=await p.evaluate(()=>tuin.plekken().map(x=>x.n));const t=Date.now();
for(const n of N){await p.evaluate(n=>{tuin.zet(n);tuin.teken(true)},n);await p.waitForTimeout(150);await p.screenshot({path:`../plek/${id}_${n}.png`,timeout:60000})}
if(!N.includes('10')){await p.evaluate(async()=>{const m=await(await fetch('assets/modellen/v6.json')).json(),c=m.cams.find(c=>c.name.startsWith('Camera 10 '));tuin.naarPlek({n:'10',c},true);tuin.teken(true)});await p.waitForTimeout(150);await p.screenshot({path:`../plek/${id}_10.png`,timeout:60000})}
console.log(id,N.length,N.includes('10'),Date.now()-t);await p.close()}await b.close()})().catch(e=>{console.log('FOUT',e.message.slice(0,300));process.exit(1)})
