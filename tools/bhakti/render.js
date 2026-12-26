const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');
(async()=>{const sid=process.argv[2],mode=process.argv[3]||'video';const plan=JSON.parse(fs.readFileSync(`${sid}/plan.json`));
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file:///home/user/bk/reel.html');
await p.evaluate(async()=>{await document.fonts.load('800 66px "Noto Sans Devanagari"','अ');await document.fonts.load('120px "Tiro Devanagari Hindi"','अ');});
await p.evaluate(pl=>{window.P=pl},plan);
const grab=async t=>{const u=await p.evaluate(t=>{draw(t);return document.getElementById('c').toDataURL('image/jpeg',0.9)},t);return Buffer.from(u.split(',')[1],'base64')};
if(mode==='stills'){for(const t of [1.2,...plan.starts.map(s=>s+2.5),plan.dur-1]){fs.writeFileSync(`${sid}/s_${t.toFixed(1)}.jpg`,await grab(t))}await b.close();return}
const fps=30,N=Math.ceil(plan.dur*fps);const ff=spawn('ffmpeg',['-y','-f','image2pipe','-framerate',''+fps,'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-preset','veryfast',`${sid}/video.mp4`],{stdio:['pipe','ignore','inherit']});
for(let i=0;i<N;i++){const buf=await grab(i/fps);if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r))}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close()})();
