// node tools/render.js work/<id> [still times csv]
const { chromium } = require('playwright'); const { spawn } = require('child_process'); const fs = require('fs'), path = require('path');
(async () => {
  const work = path.resolve(process.argv[2]); const stills = process.argv[3];
  const plan = JSON.parse(fs.readFileSync(path.join(work, 'plan.json'))); const [W, H] = plan.land ? [1920, 1080] : [1080, 1920];
  const eng = path.join(__dirname, '..', 'engine'); const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: W, height: H } });
  p.on('pageerror', e => console.log('ERR', e.message));
  await p.addInitScript(fs.readFileSync(path.join(eng, 'styles/_h.js'), 'utf8') + '\n' + fs.readFileSync(path.join(work, 'style.js'), 'utf8'));
  await p.goto('file://' + path.join(eng, plan.land ? 'engine-land.html' : 'engine.html')); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  if (stills) { for (const t of stills.split(',').map(Number)) { await p.evaluate(t => render(t), t); await p.screenshot({ path: path.join(work, `still-${t}.jpg`), type: 'jpeg', quality: 70 }); } await b.close(); return; }
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_range=tv', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-movflags', '+faststart', path.join(work, 'video.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
  const NF = Math.round(plan.dur * 30);
  for (let f = 0; f < NF; f++) { await p.evaluate(t => render(t), f === 0 ? 0.6 : f / 30); const buf = await p.screenshot({ type: 'jpeg', quality: 97 }); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close(); console.log('rendered', NF, 'frames');
})();
