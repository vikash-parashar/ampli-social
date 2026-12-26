const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');
(async()=>{const dir=process.argv[2],art=process.argv[3],n=+process.argv[4],mode=process.argv[5]||'video';const plan=JSON.parse(fs.readFileSync(`${dir}/plan2.json`));
const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file:///home/user/bk/reel2.html');
await p.evaluate(async()=>{await document.fonts.load('800 70px "Noto Sans Devanagari"','अ');await document.fonts.load('150px "Tiro Devanagari Hindi"','अ');});
await p.evaluate(([pl,n,d])=>load(pl,n,d),[plan,n,'file://'+art]);
const grab=async t=>Buffer.from((await p.evaluate(t=>{draw(t);return document.getElementById('c').toDataURL('image/jpeg',0.9)},t)).split(',')[1],'base64');
if(mode==='stills'){const ts=[0.9,...plan.scenes.map(s=>(s.ph[s.ph.length-1].t0+0.6)),plan.dur-0.5];for(const t of ts)fs.writeFileSync(`${dir}/st_${t.toFixed(1)}.jpg`,await grab(t));await b.close();return}
const fps=30,N=Math.ceil(plan.dur*fps);const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',''+fps,'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-preset','veryfast',`${dir}/video.mp4`],{stdio:['pipe','ignore','inherit']});
for(let i=0;i<N;i++){const buf=await grab(i/fps);if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r))}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close()})();
