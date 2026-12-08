/* Trial signup wizard (/start/). Rebuilt from the earlier 5-step onboarding wizard, own brand.
   One question group per screen, progress bar, inline validation, back/next, recap screen.
   Sends through SP.send('trial-signup') -> SPOS_ONBOARDING_ENDPOINT / HubSpot; blank = PREVIEW MODE, nothing sent. */
(function(){
  var form=document.getElementById('trial-form'); if(!form||!window.SP) return;
  var SP=window.SP,steps=[].slice.call(form.querySelectorAll('.wstep')),cur=0,started=false,busy=false;
  var bar=document.querySelector('.prog i'),count=document.getElementById('wiz-count'),names=[].slice.call(document.querySelectorAll('.wiz-names li'));
  var back=form.querySelector('[data-back]'),next=form.querySelector('[data-next]'),submit=form.querySelector('[data-submit]'),sum=form.querySelector('.form-sum');
  var done=document.getElementById('wiz-done'),fail=document.getElementById('wiz-fail');
  var p=new URLSearchParams(location.search),venue=(p.get('venue')||'').slice(0,120);
  if(venue){form.elements.venue_name.value=venue}
  var role=p.get('role'); if(role){var r=form.querySelector('input[name=role][value="'+role+'"]'); if(r) r.checked=true}
  function show(i,focus){
    cur=i; steps.forEach(function(s,k){s.hidden=k!==i});
    var n=steps.length; bar.style.width=Math.round((i+1)/n*100)+'%';
    document.querySelector('.prog').setAttribute('aria-valuenow',i+1);
    count.textContent='Step '+(i+1)+' of '+n+' · '+steps[i].getAttribute('data-label');
    names.forEach(function(li,k){li.className=k===i?'on':(k<i?'ok':'')});
    back.hidden=i===0; next.hidden=i===n-1; submit.hidden=i!==n-1; sum.hidden=true;
    if(focus){var h=steps[i].querySelector('h2');if(h)h.focus({preventScroll:true});var t=form.getBoundingClientRect().top;if(t<60||t>innerHeight*.5)form.scrollIntoView({block:'start',behavior:'smooth'})}
    SP.track('form_step',{form_id:'trial-signup',step:i+1,step_name:steps[i].getAttribute('data-label')});
  }
  function ok(i){var v=SP.validate(steps[i]);if(!v){sum.hidden=false;sum.textContent='Please answer the highlighted question to continue.'}else sum.hidden=true;return v}
  next.addEventListener('click',function(){if(!started){started=true;SP.track('form_start',{form_id:'trial-signup'})} if(ok(cur)) show(cur+1,true)});
  back.addEventListener('click',function(){if(cur>0)show(cur-1,true)});
  form.addEventListener('keydown',function(e){if(e.key==='Enter'&&e.target.tagName!=='TEXTAREA'&&e.target.tagName!=='BUTTON'){e.preventDefault();if(cur<steps.length-1)next.click();else submit.click()}});
  /* POS honesty note */
  var pos=form.elements.pos,note=document.getElementById('pos-note');
  function posNote(){var v=pos.value;note.classList.toggle('show',!!v&&v!=='Toast')}
  pos.addEventListener('change',posNote);
  function recap(d){
    var rows=[['Venue',d.venue_name+(d.venue_type?' · '+d.venue_type:'')],['You are',d.role],['Locations',d.locations],['State',d.state||'—'],
      ['POS',d.pos],['Accounting',d.accounting],['First wins',(d.goals||[]).join('; ')],['Setup',d.setup],['Contact',d.full_name+' · '+d.email+(d.phone?' · '+d.phone:'')]];
    var dl=document.getElementById('wiz-recap'); dl.innerHTML='';
    rows.forEach(function(r){var w=document.createElement('div'),t=document.createElement('dt'),x=document.createElement('dd');t.textContent=r[0];x.textContent=r[1]||'—';w.appendChild(t);w.appendChild(x);dl.appendChild(w)});
  }
  form.addEventListener('submit',function(e){
    e.preventDefault(); if(busy) return;
    if(form.elements.company_website.value) return;
    for(var i=0;i<steps.length;i++){ if(!SP.validate(steps[i])){ show(i,false); ok(i); return } }
    SP.fillHidden(form); var d=SP.collect(form);
    busy=true; submit.disabled=true; var t=submit.innerHTML; submit.textContent='Starting…';
    SP.send('trial-signup',d).then(function(res){
      recap(d); form.hidden=true; document.querySelector('.wiz-head').hidden=true; done.hidden=false;
      done.querySelector('[data-pv]').hidden=!res.preview; done.focus(); done.scrollIntoView({block:'start',behavior:'smooth'});
      SP.track('form_submit',{form_id:'trial-signup',mode:res.preview?'preview':'live',role:d.role,locations:d.locations,pos:d.pos});
    }).catch(function(){form.hidden=true;fail.hidden=false;fail.focus();SP.track('form_fail',{form_id:'trial-signup'})})
      .then(function(){busy=false;submit.disabled=false;submit.innerHTML=t});
  });
  fail.querySelector('[data-retry]').addEventListener('click',function(){fail.hidden=true;form.hidden=false;show(steps.length-1,true)});
  done.querySelector('[data-restart]').addEventListener('click',function(){form.reset();form.hidden=false;done.hidden=true;document.querySelector('.wiz-head').hidden=false;posNote();show(0,true)});
  show(0,false);
  if(venue){var r1=form.querySelector('input[name=role]');if(r1&&!role)setTimeout(function(){r1.focus({preventScroll:true})},50)}
})();
