const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const FPS=30, SUB=2, DUR=40, dir=path.join(__dirname,'assets');
const stills = process.argv[2]==='stills' ? process.argv.slice(3).map(Number) : null;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport:{width:1080,height:1920}, deviceScaleFactor:1 });
  await p.goto('file://'+dir+'/index.html'); await p.waitForLoadState('networkidle');
  await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(500);
  if (stills) { for (const t of stills) { await p.evaluate(t=>window.renderAt(t),t); await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>r()))); await p.screenshot({path:`st/s-${t.toFixed(2)}.jpg`,type:'jpeg',quality:80}); } await b.close(); return; }
  const ff = spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',String(FPS*SUB),'-c:v','mjpeg','-i','-','-vf',`tmix=frames=${SUB},fps=${FPS}`,'-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','video.mp4'],{stdio:['pipe','inherit','inherit']});
  const done=new Promise(r=>ff.on('close',r));
  const N=FPS*SUB*DUR;
  for (let i=0;i<N;i++){ await p.evaluate(t=>window.renderAt(t), i/(FPS*SUB)); const buf=await p.screenshot({type:'jpeg',quality:92});
    if(!ff.stdin.write(buf)) await new Promise(r=>ff.stdin.once('drain',r)); if(i%300===0) console.log(i,'/',N); }
  ff.stdin.end(); await done; await b.close(); console.log('ok');
})();
