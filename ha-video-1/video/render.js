// node render.js stills t1 t2 ... | node render.js video
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path'),{spawn}=require('child_process');
const FPS=25,W=4,mt={'.html':'text/html','.js':'text/javascript','.json':'application/json','.ttf':'font/ttf'};
const srv=http.createServer((q,r)=>{const f=path.join(__dirname,path.normalize(decodeURI(q.url.split('?')[0])));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end()}else{r.writeHead(200,{'content-type':mt[path.extname(f)]||'application/octet-stream'});r.end(d)}})});
srv.listen(0,'127.0.0.1',async()=>{const b=await chromium.launch(),url=`http://127.0.0.1:${srv.address().port}/index.html`;
 const mk=async()=>{const p=await b.newPage();p.on('pageerror',e=>{console.error('PAGE',e.message);process.exitCode=1});await p.goto(url);const tl=await p.evaluate(()=>init());return[p,tl]};
 const get=async(p,t)=>Buffer.from((await p.evaluate(t=>shot(t),t)).split(',')[1],'base64');
 const [m,...ts]=process.argv.slice(2);fs.mkdirSync('build',{recursive:true});
 if(m=='stills'){const[p]=await mk();for(const t of ts)fs.writeFileSync(`build/s_${String((+t).toFixed(1)).padStart(6,'0')}.jpg`,await get(p,+t))}
 else{const jobs=[];for(let w=0;w<W;w++)jobs.push((async()=>{const[p,tl]=await mk(),N=Math.ceil(tl.dur*FPS),a=Math.floor(N*w/W),z=Math.floor(N*(w+1)/W);
  const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-threads','1',`build/part${w}.mp4`],{stdio:['pipe','inherit','inherit']});
  for(let i=a;i<z;i++)if(!ff.stdin.write(await get(p,i/FPS)))await new Promise(r=>ff.stdin.once('drain',r));ff.stdin.end();await new Promise((r,j)=>ff.on('close',c=>c?j(c):r()));console.log('part',w,z-a)})());await Promise.all(jobs)}
 await b.close();srv.close()});
