// Saves full-size pictures of a scene page, so Claude can look at its own work.
// Setup once: npm i playwright   (uses your installed Chrome)
// node shot.mjs <folder> <out.jpg> <seconds[,seconds]> [width] [height] [supersample]
// The page must offer window.make(width,height,supersample) and window.shot(seconds) -> base64 jpg. See example/index.html.
import {chromium} from 'playwright';import fs from 'fs';import http from 'http';import path from 'path';
const [dir,out,ts,w='1080',h='1920',ss='1.5']=process.argv.slice(2),root=path.resolve(dir),mt={'.js':'text/javascript','.html':'text/html','.jpg':'image/jpeg'};
const s=http.createServer((q,a)=>{let f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(f.endsWith('/'))f+='index.html';if(!f.startsWith(root)||!fs.existsSync(f)){if(!f.includes('favicon'))console.log('missing',q.url);a.writeHead(404);return a.end();}a.writeHead(200,{'content-type':mt[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(a);}).listen(0,'127.0.0.1');
await new Promise(r=>s.on('listening',r));
const b=await chromium.launch({channel:'chrome',headless:true,args:[...(process.platform==='darwin'?['--use-angle=metal']:[]),'--enable-gpu','--ignore-gpu-blocklist']}),p=await b.newPage();
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://127.0.0.1:${s.address().port}/#shot`);await p.waitForFunction(()=>window.ready,null,{timeout:60000});
await p.evaluate(([w,h,s])=>make(w,h,s),[+w,+h,+ss]);
for(const t of ts.split(',')){const f=ts.includes(',')?out.replace(/\.jpg$/,`_${t}.jpg`):out;fs.writeFileSync(f,Buffer.from(await p.evaluate(t=>shot(t),+t),'base64'));console.log('saved',f);}
await b.close();s.close();process.exit(0);
