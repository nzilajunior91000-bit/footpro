const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport:{width:390,height:844}, deviceScaleFactor:3, userAgent:'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 FootProApp', locale:'fr-FR' });
  await ctx.addCookies([{name:'NEXT_LOCALE',value:'fr',domain:'footpro.site',path:'/'}]);
  const pages = [['accueil','/fr',false],['joueurs','/fr/joueurs',false],['fiche','/fr/joueurs/23e74a20-827d-4622-82b9-5c436ce8a806',true],['fiche2','/fr/joueurs/d7fb0553-d22b-42eb-8803-4a8b75ba9c1a',true],['talents','/fr/talents',true],['clubs','/fr/annuaire?type=club',false],['agents','/fr/annuaire?type=agent',false],['opps','/fr/opportunites',false],['inscription','/fr/inscription',false]];
  for (const [n,u,full] of pages) {
    const p = await ctx.newPage();
    await p.goto('https://footpro.site'+u,{waitUntil:'networkidle'});
    await p.addStyleTag({content:'[class*="Bienvenue"],[role=dialog]{display:none!important}'});
    await p.evaluate(()=>{for(const d of [...document.querySelectorAll('body *')]){ const cs=getComputedStyle(d); if(cs.position==='fixed'){ const r=d.getBoundingClientRect(); if(r.height>500 || (d.innerText||'').length>60) d.remove(); } }});
    await p.waitForTimeout(800);
    await p.screenshot({path:`captures/${n}.png`, fullPage: full});
    await p.close();
  }
  await b.close();
})();
