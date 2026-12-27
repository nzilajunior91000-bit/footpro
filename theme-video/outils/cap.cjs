const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const c=await b.newContext({viewport:{width:393,height:699},deviceScaleFactor:2.75,isMobile:true,hasTouch:true,locale:'fr-FR',timezoneId:'Europe/Paris',userAgent:'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 FootProApp/1.0'});
// nom de la capture -> page publique (remplacer ID par l'identifiant de l'annonce)
const O='opportunites/',L={agents:'annuaire?type=agent',annonce1:O+'ID',annonce2:O+'ID',dubai:O+'ID',roumanie:O+'ID'};
await Promise.all(Object.entries(L).map(async([k,u])=>{const p=await c.newPage();const r=await p.goto('https://footpro.site/fr/'+u,{waitUntil:'load',timeout:45000});await p.waitForTimeout(2000);const f=p.getByRole('button',{name:'Continuer en français'});if(await f.isVisible().catch(()=>0)){await f.click();await p.waitForTimeout(1500)}
await p.evaluate(()=>document.querySelectorAll('img').forEach(i=>i.loading='eager'));await p.waitForTimeout(1500);
await p.evaluate(()=>{[...document.querySelectorAll('*')].forEach(e=>{const s=getComputedStyle(e).position;if(s==='fixed')e.style.display='none'})});await p.waitForTimeout(400);console.log(k,r.status(),p.url());await p.screenshot({path:'c_'+k+'.png',fullPage:true})}));await b.close()})()
