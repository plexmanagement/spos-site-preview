/* Free tools: comp & discount leakage calculator, bar health check quiz, scorecard template unlock.
   All math runs in the browser. Email capture goes through SP.send (PREVIEW MODE = nothing sent). */
(function(){
  var SP=window.SP; if(!SP) return;
  function $(id){return document.getElementById(id)}
  var usd=function(n){return (n<0?'−':'')+'$'+Math.round(Math.abs(n)).toLocaleString('en-US')};
  var pct=function(n){return (isFinite(n)?(n*100).toFixed(2):'0.00')+'%'};

  /* ---------- 1. Comp & discount leakage calculator */
  var cf=$('calc-form');
  if(cf){
    var last=null,tracked=false;
    function num(n){var v=parseFloat(String(cf.elements[n].value).replace(/[^0-9.]/g,''));return isNaN(v)||v<0?0:v}
    function run(){
      var net=num('net_sales'),comps=num('comps'),disc=num('discounts'),tgt=num('target_pct')/100,locs=Math.max(1,Math.round(num('locations')||1));
      var gross=net+comps+disc,leak=comps+disc,rate=gross>0?leak/gross:0,target$=gross*tgt,gap=Math.max(0,leak-target$);
      var r={net:net,comps:comps,discounts:disc,gross:gross,leak:leak,rate:rate,comp_rate:gross>0?comps/gross:0,disc_rate:gross>0?disc/gross:0,
             target:tgt,target_dollars:target$,gap_month:gap,gap_year:gap*12,locations:locs,gap_year_all:gap*12*locs};
      $('r-gap-year').textContent=usd(r.gap_year);
      $('r-rate').textContent=pct(r.rate); $('r-comp').textContent=pct(r.comp_rate); $('r-disc').textContent=pct(r.disc_rate);
      $('r-gross').textContent=usd(gross); $('r-leak').textContent=usd(leak); $('r-target').textContent=usd(target$)+' ('+pct(tgt)+')';
      $('r-gap-month').textContent=usd(gap); $('r-all').textContent=usd(r.gap_year_all); $('r-locs').textContent=locs;
      $('r-25').textContent=usd(gap*12*.25); $('r-50').textContent=usd(gap*12*.5); $('r-100').textContent=usd(gap*12);
      var m=Math.min(1,rate/0.12); $('r-meter-i').style.width=(m*100)+'%'; $('r-meter-t').style.left=Math.min(100,tgt/0.12*100)+'%';
      $('r-verdict').textContent= gross<=0?'Enter your numbers to see your result.': gap<=0?'You are at or under your own target. Keep watching it weekly — leakage creeps on slow nights and new staff.':
        'You are '+pct(rate-tgt)+' of gross sales over your own target. That is '+usd(gap)+' a month walking out the door before it reaches the P&L.';
      last=r;
      if(!tracked){tracked=true}else{SP.track('calc_calculate',{tool:'leakage-calculator',over_target:gap>0})}
    }
    cf.addEventListener('input',run); cf.addEventListener('submit',function(e){e.preventDefault();run();SP.track('calc_calculate',{tool:'leakage-calculator',over_target:last&&last.gap_month>0})});
    run();
    var lf=document.querySelector('form[data-lead-form="leakage-calculator"]');
    if(lf) lf.__extra=function(){var o={};if(last)Object.keys(last).forEach(function(k){o['calc_'+k]=typeof last[k]==='number'?Math.round(last[k]*10000)/10000:last[k]});return o};
  }

  /* ---------- 2. Bar health check quiz */
  var qf=$('quiz-form');
  if(qf){
    var qs=[].slice.call(qf.querySelectorAll('fieldset.q')),result=null;
    qf.addEventListener('submit',function(e){
      e.preventDefault();
      var miss=qs.filter(function(q){return !q.querySelector('input:checked')});
      qs.forEach(function(q){q.classList.toggle('invalid',!q.querySelector('input:checked'));q.style.borderColor=q.querySelector('input:checked')?'':'#B0232A'});
      if(miss.length){miss[0].querySelector('input').focus();$('quiz-sum').hidden=false;$('quiz-sum').textContent='Answer all '+qs.length+' questions to see your score ('+miss.length+' left).';return}
      $('quiz-sum').hidden=true;
      var tot=0,max=0,gaps=[];
      qs.forEach(function(q){var v=parseInt(q.querySelector('input:checked').value,10);tot+=v;max+=3;if(v<=1)gaps.push({v:v,t:q.getAttribute('data-gap'),f:q.getAttribute('data-fix'),u:q.getAttribute('data-url')})});
      var score=Math.round(tot/max*100); gaps.sort(function(a,b){return a.v-b.v});
      var band=score<50?'blind':score<75?'partial':'strong';
      $('q-score').textContent=score; $('q-band').textContent={blind:'Flying blind',partial:'Partial view',strong:'Strong rhythm'}[band];
      $('q-msg').textContent={blind:'You are finding out about problems after they have cost money. The fastest fix is a daily rhythm that comes to you — a short walkthrough will show you what that looks like on your own Toast data.',
        partial:'You see some of the picture, some of the time. The gaps below are where money leaks quietly. A 14-day trial on your own data is the quickest way to close them.',
        strong:'You run a tight rhythm. The win now is time: getting the same picture without building it by hand every week, and giving partners a seat instead of a phone call.'}[band];
      var ul=$('q-gaps'); ul.innerHTML='';
      (gaps.length?gaps.slice(0,3):[{t:'No major gaps — your weakest areas are already covered.',f:'Grab the weekly scorecard template to keep the rhythm.',u:$('q-gaps').getAttribute('data-sc')}]).forEach(function(g){
        var li=document.createElement('li'),b=document.createElement('b'),s=document.createElement('span'),a=document.createElement('a');
        b.textContent=g.t+' '; s.textContent=g.f+' '; a.href=g.u; a.textContent='See how →'; li.appendChild(b); li.appendChild(s); li.appendChild(a); ul.appendChild(li)});
      var pri=$('q-primary'),sec=$('q-secondary');
      if(band==='blind'){pri.href=pri.getAttribute('data-demo');pri.textContent='Book a 20-minute walkthrough';pri.setAttribute('data-cta','quiz_blind_demo');sec.href=sec.getAttribute('data-trial');sec.textContent='Or start a free trial'}
      else{pri.href=pri.getAttribute('data-trial');pri.textContent='Start your free trial';pri.setAttribute('data-cta','quiz_'+band+'_trial');sec.href=sec.getAttribute('data-demo');sec.textContent='Or book a demo'}
      $('quiz-result').hidden=false; $('quiz-result').focus(); $('quiz-result').scrollIntoView({block:'start',behavior:'smooth'});
      result={score:score,band:band,gaps:gaps.map(function(g){return g.t}).join(' | ')};
      SP.track('quiz_complete',{tool:'health-check',score:score,band:band});
    });
    var hf=document.querySelector('form[data-lead-form="health-check"]');
    if(hf) hf.__extra=function(){return result?{quiz_score:result.score,quiz_band:result.band,quiz_gaps:result.gaps}:{}};
  }

  /* ---------- 3. Scorecard template unlock + CSV (generated in the browser; no download server) */
  var sf=document.querySelector('form[data-lead-form="scorecard-template"]');
  if(sf){
    sf.addEventListener('sp:sent',function(){var l=$('sc-lock');if(l){l.classList.remove('locked');l.classList.add('unlocked')}});
    var csv=$('sc-csv');
    if(csv) csv.addEventListener('click',function(){
      var rows=[].slice.call(document.querySelectorAll('#sc-table tr')).map(function(tr){return [].slice.call(tr.children).map(function(c){var t=c.textContent.trim();if(t==='—'||t==='___')t='';return '"'+t.replace(/"/g,'""')+'"'}).join(',')});
      var blob=new Blob([rows.join('\n')],{type:'text/csv'}),a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='owners-weekly-scorecard.csv';document.body.appendChild(a);a.click();a.remove();
      SP.track('asset_download',{asset:'scorecard_csv'});
    });
    var pr=$('sc-print'); if(pr) pr.addEventListener('click',function(){SP.track('asset_download',{asset:'scorecard_print'});window.print()});
  }
})();
