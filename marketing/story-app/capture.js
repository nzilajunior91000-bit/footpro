const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const c = await b.newContext({ ...devices['iPhone 13'], locale: 'fr-FR' });
  const p = await c.newPage();
  for (const [url, out] of [['https://footpro.site/fr', 'site.png'], ['https://footpro.site/fr/joueurs', 'site-joueurs.png']]) {
    await p.goto(url, { waitUntil: 'networkidle' });
    const fr = p.getByRole('button', { name: /Continuer en français/ });
    if (await fr.count()) { await fr.first().click(); await p.waitForTimeout(1500); }
    await p.waitForTimeout(1000);
    await p.screenshot({ path: out });
  }
  await b.close();
})();
