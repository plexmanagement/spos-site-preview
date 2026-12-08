const puppeteer = require('puppeteer-core');
const BASE = 'http://localhost:8931/';
const OUT = '/workspace/spos-site/previews/';
const pages = [['home',''],['owners','for/owners/'],['calculator','tools/comp-leakage-calculator/'],['signup-wizard','start/?venue=Sample%20Tavern']];
(async () => {
  const b = await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--hide-scrollbars'],headless:'new'});
  const errors=[], external=new Set();
  for (const [vp,opt] of [['desktop',{width:1440,height:900,deviceScaleFactor:1}],['mobile',{width:390,height:844,deviceScaleFactor:2,isMobile:true,hasTouch:true}]]) {
    for (const [name,path] of pages) {
      const p = await b.newPage(); await p.setViewport(opt);
      if (vp==='mobile') await p.setUserAgent('Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1');
      p.on('pageerror',e=>errors.push(name+': '+e.message)); p.on('console',m=>{if(m.type()==='error')errors.push(name+' console: '+m.text())});
      p.on('request',r=>{const u=new URL(r.url()); if(u.hostname!=='localhost') external.add(u.hostname)});
      await p.goto(BASE+path,{waitUntil:'networkidle0'}); await new Promise(r=>setTimeout(r,400));
      await p.screenshot({path:`${OUT}${name}-${vp}-v2.png`,fullPage:true});
      if (name==='signup-wizard') {
        // walk the wizard to the confirmation screen
        await p.$eval('input[name=role][value=Owner]',e=>e.click());
        await p.$eval('[data-next]',e=>e.click()); await p.$eval('input[name=locations][value="2–3"]',e=>e.click()); await p.select('#w-type','Sports bar'); await p.select('#w-state','North Dakota');
        await p.$eval('[data-next]',e=>e.click()); await p.select('#w-pos','Toast'); await p.select('#w-acct','QuickBooks Online');
        await p.$eval('[data-next]',e=>e.click()); await p.$eval('input[name=goals][value="Morning digest"]',e=>e.click()); await p.$eval('input[name=goals][value="Comps & discounts"]',e=>e.click()); await p.$eval('input[name=setup][value="Setup team"]',e=>e.click());
        await p.$eval('[data-next]',e=>e.click()); await new Promise(r=>setTimeout(r,300));
        await p.screenshot({path:`${OUT}signup-wizard-step5-${vp}-v2.png`,fullPage:false});
        await p.type('#w-name','Sample Owner'); await p.type('#w-email','owner@example.com'); await p.$eval('#w-consent',e=>e.click());
        await p.$eval('[data-submit]',e=>e.click()); await new Promise(r=>setTimeout(r,900));
        const shown = await p.$eval('#wiz-done',e=>!e.hidden); const lead = await p.evaluate(()=>window.__spLastLead);
        console.log(vp,'wizard done shown:',shown,'preview lead captured:',!!lead, lead&&lead.form_id, lead&&lead.utm_source===''?'utm fields present':'');
        await p.evaluate(()=>{document.activeElement&&document.activeElement.blur();window.scrollTo(0,0)}); await new Promise(r=>setTimeout(r,600)); await p.screenshot({path:`${OUT}signup-wizard-done-${vp}-v2.png`,fullPage:true});
      }
      if (name==='calculator') {
        const v = await p.$eval('#r-gap-year',e=>e.textContent); console.log(vp,'calc sample result /yr:',v);
      }
      await p.close();
    }
  }
  // quiz + lead form smoke test
  const p = await b.newPage(); await p.setViewport({width:1440,height:900});
  p.on('pageerror',e=>errors.push('quiz: '+e.message));
  await p.goto(BASE+'tools/bar-health-check/?utm_source=test&utm_campaign=qa',{waitUntil:'networkidle0'});
  for (let i=1;i<=10;i++) await p.$eval(`input[name=q${i}][value="${i%4}"]`,e=>e.click());
  await p.$eval('#quiz-form button[type=submit]',e=>e.click()); await new Promise(r=>setTimeout(r,600));
  console.log('quiz score',await p.$eval('#q-score',e=>e.textContent),await p.$eval('#q-band',e=>e.textContent));
  await p.type('#hc-email','x@example.com'); await p.$eval('#hc-consent',e=>e.click()); await p.$eval('form[data-lead-form="health-check"] button[type=submit]',e=>e.click()); await new Promise(r=>setTimeout(r,500));
  const lead = await p.evaluate(()=>window.__spLastLead); console.log('quiz lead', lead.form_id, lead.utm_source, lead.utm_campaign, lead.quiz_score, lead.quiz_band);
  await p.evaluate(()=>window.scrollTo(0,0)); await new Promise(r=>setTimeout(r,600)); await p.screenshot({path:`${OUT}health-check-result-desktop-v2.png`,fullPage:true});
  await b.close();
  console.log('errors:',errors.length?errors:'none'); console.log('external hosts:',[...external]);
})();
