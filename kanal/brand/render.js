// node render.js [Name]  -> out/<style>-<kind>.png
const {chromium}=require('playwright');const path=require('path');
const NAME=process.argv[2]||'Tiny Print';
(async()=>{const b=await chromium.launch();
for(const style of ['paper','blueprint','receipt','pop'])for(const [kind,w,h] of [['frame',1080,1920],['avatar',800,800],['banner',2560,1440]]){
 const p=await b.newPage({viewport:{width:w,height:h}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto('file://'+path.resolve(__dirname,'brand.html')+`?style=${style}&kind=${kind}&name=${encodeURIComponent(NAME)}`);
 await p.waitForSelector('body[data-ready]');await p.waitForTimeout(300);
 await p.screenshot({path:`out/${style}-${kind}.png`});if(errs.length)console.log(style,kind,errs);await p.close();}
await b.close();console.log('ok')})();
