// Rendu de la pub en MP4 : node render.js  (nécessite playwright + ffmpeg)
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const path = require('path');

const FPS = 30, DURATION = 16, W = 1920, H = 1080;
const dir = __dirname;
const only = process.argv[2] === 'stills' ? process.argv.slice(3).map(Number) : null;

// Mixage : musique + voix off calée sur l'image
function mixAudio() {
  const vo = [['vo1', 0.5], ['vo2', 2.0], ['vo3', 5.4], ['vo4', 8.8], ['vo5', 12.0]];
  const args = ['-y', '-v', 'error', '-i', path.join(dir, 'audio/music.mp3')];
  vo.forEach(([f]) => args.push('-i', path.join(dir, `audio/${f}.mp3`)));
  let fc = `[0:a]volume=0.42,afade=t=in:d=0.15,afade=t=out:st=${DURATION - 1.2}:d=1.2[m];`;
  vo.forEach(([, at], i) => { fc += `[${i + 1}:a]volume=1.9,adelay=${at * 1000}:all=1[v${i}];`; });
  fc += `[m]${vo.map((_, i) => `[v${i}]`).join('')}amix=inputs=${vo.length + 1}:normalize=0,alimiter=limit=0.95[a]`;
  args.push('-filter_complex', fc, '-map', '[a]', '-t', String(DURATION), '-b:a', '192k', path.join(dir, 'footpro-pub-tv.mp3'));
  execFileSync('ffmpeg', args, { stdio: 'inherit' });
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(dir, 'index.html') + '?render');
  await page.evaluate(() => document.fonts.ready);

  if (only) {
    for (const t of only) {
      await page.evaluate(t => window.renderAt(t), t);
      await page.screenshot({ path: path.join(process.env.OUT || dir, `still-${t.toFixed(2)}.jpg`), type: 'jpeg', quality: 80 });
    }
    await browser.close();
    return;
  }

  mixAudio();
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-i', path.join(dir, 'footpro-pub-tv.mp3'),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
    '-movflags', '+faststart', '-shortest', path.join(dir, 'footpro-pub-tv.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise(r => ff.on('close', r));
  for (let i = 0; i < FPS * DURATION; i++) {
    await page.evaluate(t => window.renderAt(t), i / FPS);
    const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await done;
  await browser.close();
  console.log('OK → footpro-pub-tv.mp4');
})();
