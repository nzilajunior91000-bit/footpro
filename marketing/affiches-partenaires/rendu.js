// Transforme une affiche du canevas (.dc.html) en image PNG 1080 x 1350.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const dossier = __dirname;
const blobs = {
  '/_blob/f65eb89d5e4da3a3c005a983d45059d5': path.join(dossier, 'logos/nicosia.png'),
  '/_blob/c1c29e1ff5f3b77f833abcb97c3e6314': path.join(dossier, 'logos/svoge.png'),
  '/_blob/cska1948': path.join(dossier, 'logos/cska1948.png'),
};
function enHtml(source) {
  const accent = /this\.props\.accent \?\? '([^']+)'/.exec(source)[1];
  const helmet = /<helmet>([\s\S]*?)<\/helmet>/.exec(source)[1];
  let corps = /<x-dc>([\s\S]*?)<\/x-dc>/.exec(source)[1].replace(/<helmet>[\s\S]*?<\/helmet>/, '');
  corps = corps.replace(/\{\{accent\}\}/g, accent);
  for (const [b, f] of Object.entries(blobs)) corps = corps.split(b).join('data:image/png;base64,' + fs.readFileSync(f).toString('base64'));
  return `<!doctype html><html><head><meta charset="utf-8">${helmet}</head><body>${corps}</body></html>`;
}
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  for (const [src, sortie] of process.argv.slice(2).map((a) => a.split('='))) {
    await p.setContent(enHtml(fs.readFileSync(src, 'utf8')), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    const polices = await p.evaluate(() => [...document.fonts].filter((f) => f.status === 'loaded').map((f) => f.family + ' ' + f.weight + ' ' + f.style));
    await p.screenshot({ path: sortie, clip: { x: 0, y: 0, width: 1080, height: 1350 } });
    console.log(sortie, 'polices chargées:', [...new Set(polices)].join(', ') || 'AUCUNE');
  }
  await b.close();
})();
