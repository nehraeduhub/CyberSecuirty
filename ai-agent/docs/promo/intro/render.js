const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const D = __dirname + '/';
const tl = JSON.parse(fs.readFileSync(D + 'timeline.json'));
const mode = process.argv[2] || 'video';
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file://' + D + 'intro.html'); await p.waitForLoadState('networkidle');
  await p.evaluate((x) => setTimeline(x), tl);
  if (mode === 'stills') {
    for (const s of tl.scenes) { const t = Math.min(s.end - 0.6, s.voAt + 6.5); await p.evaluate((t) => seek(t), t); await p.screenshot({ path: D + 'still_' + s.key + '.jpg', type: 'jpeg', quality: 70 }); }
    await b.close(); return;
  }
  const FPS = 30, n = Math.round(tl.total * FPS);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-r', String(FPS), D + 'video_only.mp4'], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < n; i++) {
    await p.evaluate((t) => seek(t), i / FPS);
    const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (i % 300 === 0) console.log('frame', i, '/', n);
  }
  ff.stdin.end(); await new Promise((r) => ff.on('close', r)); await b.close(); console.log('done');
})();
