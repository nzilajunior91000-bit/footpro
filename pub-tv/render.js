// Rendu de la pub en MP4 : node render.js  (nécessite playwright + ffmpeg)
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const path = require('path');

const FPS = 30, SUB = 3, DURATION = 20.5, W = 1920, H = 1080;   // SUB = sous-images par image (flou de mouvement)
const dir = __dirname;
const only = process.argv[2] === 'stills' ? process.argv.slice(3).map(Number) : null;

// Mixage : musique + voix off calée sur l'image
function mixAudio() {
  const vo = [['vo1', 0.5], ['vo2', 2.1], ['vo3', 6.05], ['vo4', 9.5], ['vo5', 13.5], ['vo6', 16.5]];
  const args = ['-y', '-v', 'error', '-i', path.join(dir, 'audio/music.mp3')];
  vo.forEach(([f]) => args.push('-i', path.join(dir, `audio/${f}.mp3`)));
  let fc = `[0:a]volume=0.42,afade=t=in:d=0.15,afade=t=out:st=${DURATION - 1}:d=1[m];`;
  vo.forEach(([, at], i) => { fc += `[${i + 1}:a]volume=1.9,adelay=${at * 1000}:all=1[v${i}];`; });
  fc += `[m]${vo.map((_, i) => `[v${i}]`).join('')}amix=inputs=${vo.length + 1}:normalize=0,alimiter=limit=0.95[a]`;
  args.push('-filter_complex', fc, '-map', '[a]', '-t', String(DURATION), '-b:a', '192k', path.join(dir, 'footpro-pub-tv.mp3'));
  execFileSync('ffmpeg', args, { stdio: 'inherit' });
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(dir, 'index.html') + '?render');
  await page.waitForLoadState('networkidle');
  await page.evaluate(() => document.fonts.load("italic 800 100px Barlow").then(() => document.fonts.ready));

  if (only) {
    for (const t of only) {
      await page.evaluate(t => window.renderAt(t), t);
      await page.screenshot({ path: path.join(process.env.OUT || dir, `still-${t.toFixed(2)}.jpg`), type: 'jpeg', quality: 80 });
    }
    await browser.close();
    return;
  }

  mixAudio();
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS * SUB), '-c:v', 'mjpeg', '-i', '-',
    '-i', path.join(dir, 'footpro-pub-tv.mp3'),
    '-vf', `tmix=frames=${SUB},fps=${FPS}`, '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
    '-movflags', '+faststart', '-shortest', path.join(dir, 'footpro-pub-tv.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise(r => ff.on('close', r));
  for (let i = 0; i < FPS * SUB * DURATION; i++) {
    await page.evaluate(t => window.renderAt(t), i / (FPS * SUB));
    const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await done;
  await browser.close();
  console.log('OK → footpro-pub-tv.mp4');
})();
