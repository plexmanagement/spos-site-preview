/* Silent Partner OS site runtime: config, UTM capture, event tracking, preview-safe lead forms, tabs.
   PREVIEW MODE: when no endpoint/HubSpot GUID is configured (src/site_config.py), SP.send() makes NO network request. */
(function(){
  'use strict';
  document.documentElement.classList.remove('no-js');
  var cfg={preview:true};
  try{cfg=JSON.parse(document.getElementById('sp-config').textContent)||cfg}catch(e){}
  window.dataLayer=window.dataLayer||[];
  var SP=window.SP={cfg:cfg};

  /* ---------- analytics placeholder: every CTA and form step pushes to dataLayer (inert until GA4/GTM is set) */
  SP.track=function(event,props){
    var o={event:event,page_path:location.pathname};
    for(var k in props){ if(Object.prototype.hasOwnProperty.call(props,k)) o[k]=props[k]; }
    try{ window.dataLayer.push(o) }catch(e){}
    if(cfg.preview && window.console && console.debug) console.debug('[SP track]',o);
  };
  document.addEventListener('click',function(e){
    var a=e.target.closest('[data-track]'); if(!a) return;
    SP.track(a.getAttribute('data-track'),{cta:a.getAttribute('data-cta')||'',cta_text:(a.textContent||'').trim().slice(0,60),href:a.getAttribute('href')||''});
  });

  /* ---------- UTM / attribution capture into hidden fields */
  var KEYS=['utm_source','utm_medium','utm_campaign','utm_content','utm_term','gclid','fbclid','msclkid','ref'];
  function readQS(){var q={},s=new URLSearchParams(location.search);KEYS.forEach(function(k){var v=s.get(k);if(v)q[k]=v.slice(0,200)});return q}
  var qs=readQS(),store={};
  try{
    var ft=JSON.parse(localStorage.getItem('sp_first_touch')||'null');
    if(!ft){ft={landing_page:location.href,referrer:document.referrer||'',first_seen:new Date().toISOString()};KEYS.forEach(function(k){if(qs[k])ft[k]=qs[k]});localStorage.setItem('sp_first_touch',JSON.stringify(ft))}
    var lt=JSON.parse(sessionStorage.getItem('sp_last_touch')||'{}');
    if(Object.keys(qs).length){lt=qs;sessionStorage.setItem('sp_last_touch',JSON.stringify(lt))}
    store={first:ft,last:lt};
  }catch(e){store={first:{landing_page:location.href,referrer:document.referrer||''},last:qs}}
  SP.attribution=function(){
    var a={},l=store.last||{},f=store.first||{};
    KEYS.forEach(function(k){a[k]=l[k]||f[k]||''});
    a.first_utm_source=f.utm_source||''; a.first_utm_campaign=f.utm_campaign||'';
    a.landing_page=f.landing_page||location.href; a.referrer=f.referrer||document.referrer||''; a.page_url=location.href;
    return a;
  };
  function fillHidden(form){
    var a=SP.attribution();
    Object.keys(a).forEach(function(k){
      var el=form.querySelector('input[type=hidden][name="'+k+'"]');
      if(!el){el=document.createElement('input');el.type='hidden';el.name=k;form.appendChild(el)}
      el.value=a[k];
    });
  }
  SP.fillHidden=fillHidden;
  [].forEach.call(document.querySelectorAll('form'),fillHidden);

  /* ---------- sender: HubSpot Forms API v3 > endpoint > PREVIEW (nothing sent) */
  SP.isLive=function(formId){
    if(cfg.hubspotPortalId && cfg.hubspotFormGuids && cfg.hubspotFormGuids[formId]) return true;
    return !!(formId==='trial-signup' ? (cfg.onboardingEndpoint||cfg.leadEndpoint) : cfg.leadEndpoint);
  };
  SP.send=function(formId,data){
    data.form_id=formId; data.submitted_at=new Date().toISOString();
    if(cfg.hubspotPortalId && cfg.hubspotFormGuids && cfg.hubspotFormGuids[formId]){
      var fields=Object.keys(data).filter(function(k){return data[k]!==''&&data[k]!=null}).map(function(k){return {name:k,value:Array.isArray(data[k])?data[k].join('; '):String(data[k])}});
      return fetch('https://api.hsforms.com/submissions/v3/integration/submit/'+cfg.hubspotPortalId+'/'+cfg.hubspotFormGuids[formId],
        {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({fields:fields,context:{pageUri:location.href,pageName:document.title}})})
        .then(function(r){if(!r.ok)throw new Error('status '+r.status);return {live:true}});
    }
    var ep=formId==='trial-signup'?(cfg.onboardingEndpoint||cfg.leadEndpoint):cfg.leadEndpoint;
    if(ep){
      return fetch(ep,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
        .then(function(r){if(!r.ok)throw new Error('status '+r.status);return {live:true}});
    }
    window.__spLastLead=data;                       /* PREVIEW MODE: kept in the page only */
    if(window.console&&console.info) console.info('[SP preview] nothing sent for form "'+formId+'"',data);
    return Promise.resolve({preview:true});
  };

  /* ---------- validation helpers (shared with the wizard, calculator and quiz) */
  var EMAIL=/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  SP.checkField=function(el){
    var f=el.closest('.field'),v=(el.value||'').trim(),ok=true;
    if(el.type==='checkbox'){ok=!el.required||el.checked}
    else if(el.type==='radio'){var g=el.form?el.form.querySelectorAll('input[name="'+el.name+'"]'):[];ok=!el.required||[].some.call(g,function(i){return i.checked})}
    else if(el.required&&!v) ok=false;
    else if(el.type==='email'&&v) ok=EMAIL.test(v);
    else if(el.type==='tel'&&v) ok=/^[0-9+().\-\s]{7,20}$/.test(v)&&v.replace(/\D/g,'').length>=7;
    else if(el.type==='number'&&v){var n=parseFloat(v);ok=!isNaN(n)&&(el.min===''||n>=parseFloat(el.min))}
    if(f){f.classList.toggle('invalid',!ok)}
    if(ok) el.removeAttribute('aria-invalid'); else el.setAttribute('aria-invalid','true');
    return ok;
  };
  SP.validate=function(scope){
    var bad=null,seen={};
    [].forEach.call(scope.querySelectorAll('input,select,textarea'),function(el){
      if(el.type==='hidden'||el.closest('.hp')) return;
      if(el.type==='radio'){if(seen[el.name])return;seen[el.name]=1}
      if(!SP.checkField(el)&&!bad) bad=el;
    });
    [].forEach.call(scope.querySelectorAll('[data-need-one]'),function(g){
      var any=g.querySelector('input:checked');g.classList.toggle('invalid',!any);if(!any&&!bad)bad=g.querySelector('input');
    });
    if(bad){bad.focus();return false}
    return true;
  };
  SP.collect=function(form){
    var d={};
    [].forEach.call(form.elements,function(el){
      if(!el.name||el.name==='company_website'||el.type==='submit'||el.type==='button') return;
      if(el.type==='checkbox'){ if(el.name==='consent'){d.consent=el.checked;return} if(!d[el.name])d[el.name]=[]; if(el.checked)d[el.name].push(el.value); return }
      if(el.type==='radio'){ if(el.checked) d[el.name]=el.value; else if(!(el.name in d)) d[el.name]=''; return }
      d[el.name]=(el.value||'').trim();
    });
    return d;
  };
  document.addEventListener('input',function(e){var f=e.target.closest&&e.target.closest('.field.invalid');if(f&&e.target.matches('input,select,textarea'))SP.checkField(e.target)});
  document.addEventListener('change',function(e){var g=e.target.closest&&e.target.closest('[data-need-one].invalid');if(g&&g.querySelector('input:checked'))g.classList.remove('invalid')});

  /* ---------- generic lead forms: <form data-lead-form="form-id"> with a sibling [data-ok] panel */
  [].forEach.call(document.querySelectorAll('form[data-lead-form]'),function(form){
    var id=form.getAttribute('data-lead-form'),started=false,busy=false;
    var ok=document.getElementById(form.getAttribute('data-ok')),sum=form.querySelector('.form-sum');
    form.addEventListener('focusin',function(){if(!started){started=true;SP.track('form_start',{form_id:id})}});
    form.addEventListener('submit',function(e){
      e.preventDefault(); if(busy) return;
      var hp=form.querySelector('[name=company_website]'); if(hp&&hp.value) return;   /* honeypot */
      if(!SP.validate(form)){ if(sum){sum.hidden=false;sum.textContent='Please fix the highlighted fields.'} SP.track('form_error',{form_id:id}); return }
      if(sum) sum.hidden=true;
      fillHidden(form);
      var data=SP.collect(form); if(form.__extra) { var x=form.__extra(); for(var k in x) data[k]=x[k]; }
      busy=true; var b=form.querySelector('[type=submit]'),bt=b?b.innerHTML:''; if(b){b.disabled=true;b.textContent='Sending…'}
      SP.send(id,data).then(function(res){
        SP.track('form_submit',{form_id:id,mode:res.preview?'preview':'live'});
        form.hidden=true; if(ok){ok.hidden=false;var pv=ok.querySelector('[data-pv]');if(pv)pv.hidden=!res.preview;ok.setAttribute('tabindex','-1');ok.focus()}
        form.dispatchEvent(new CustomEvent('sp:sent',{detail:{data:data,preview:!!res.preview}}));
      }).catch(function(){
        if(sum){sum.hidden=false;sum.textContent='Something went wrong sending this. Please try again in a minute.'}
        SP.track('form_fail',{form_id:id});
      }).then(function(){busy=false;if(b){b.disabled=false;b.innerHTML=bt}});
    });
  });

  /* ---------- hero quick start: venue name -> /start/?venue=... */
  [].forEach.call(document.querySelectorAll('form[data-quick]'),function(f){
    f.addEventListener('submit',function(e){
      e.preventDefault(); var v=(f.querySelector('input[name=venue]').value||'').trim();
      SP.track('cta_click',{cta:f.getAttribute('data-quick'),has_venue:!!v});
      var u=f.getAttribute('action')+(v?('?venue='+encodeURIComponent(v.slice(0,120))):'');
      var q=location.search.replace(/^\?/,''); if(q) u+=(u.indexOf('?')>-1?'&':'?')+q;
      location.href=u;
    });
  });

  /* ---------- product tour tabs */
  [].forEach.call(document.querySelectorAll('[data-tabs]'),function(w){
    var tabs=[].slice.call(w.querySelectorAll('[role=tab]')),panels=tabs.map(function(t){return document.getElementById(t.getAttribute('aria-controls'))});
    function sel(i,focus){tabs.forEach(function(t,k){var on=k===i;t.setAttribute('aria-selected',on);t.tabIndex=on?0:-1;panels[k].hidden=!on});if(focus)tabs[i].focus();SP.track('tour_tab',{tab:tabs[i].getAttribute('data-key')})}
    tabs.forEach(function(t,i){
      t.addEventListener('click',function(){sel(i)});
      t.addEventListener('keydown',function(e){if(e.key==='ArrowRight'){e.preventDefault();sel((i+1)%tabs.length,true)}if(e.key==='ArrowLeft'){e.preventDefault();sel((i-1+tabs.length)%tabs.length,true)}});
    });
    tabs.forEach(function(t,k){t.setAttribute('aria-selected',k===0);t.tabIndex=k===0?0:-1;panels[k].hidden=k!==0});
  });

  /* ---------- FAQ open tracking */
  [].forEach.call(document.querySelectorAll('.faq details'),function(d){d.addEventListener('toggle',function(){if(d.open)SP.track('faq_open',{q:(d.querySelector('summary').textContent||'').slice(0,80)})})});

  /* ---------- demo calendar embed (only when DEMO_CALENDAR_URL is set) */
  var cal=document.getElementById('cal-slot');
  if(cal&&cfg.demoCalendarUrl){cal.innerHTML='';var fr=document.createElement('iframe');fr.src=cfg.demoCalendarUrl;fr.title='Book a demo';fr.style.cssText='width:100%;min-height:680px;border:0;border-radius:14px';cal.appendChild(fr)}
})();
