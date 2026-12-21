(function(){
'use strict';
var d=document,$=function(s,r){return (r||d).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||d).querySelectorAll(s))};
var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
d.documentElement.classList.remove('no-js');d.documentElement.classList.add('js');
/* first screen height for older in-app browsers without svh: measured once, and again on rotation */
if(!(window.CSS&&CSS.supports&&CSS.supports('height','100svh'))){var setVh=function(){d.documentElement.style.setProperty('--vh100',innerHeight+'px')};setVh();addEventListener('orientationchange',function(){setTimeout(setVh,300)})}

/* header + progress rule: scroll work runs at most once per frame, reads first, then writes */
var head=$('.head'),bar=$('.progress'),scrolled=null,ticking=false;
var cssBar=!reduce&&window.CSS&&CSS.supports&&CSS.supports('(animation-timeline:scroll()) and (animation-range:0% 100%)');
function update(){
  ticking=false;
  var y=window.pageYOffset,h=d.documentElement.scrollHeight-window.innerHeight,s=y>8;
  var gr=words.length&&!reduce?gap.getBoundingClientRect():null,vh=window.innerHeight;
  if(head&&s!==scrolled){head.classList.toggle('scrolled',s);scrolled=s}
  if(bar&&!cssBar)bar.style.transform='scaleX('+(h>0?Math.min(1,y/h):0)+')';
  lightWords(gr,vh);
}
function onScroll(){if(!ticking){ticking=true;requestAnimationFrame(update)}}
window.addEventListener('scroll',onScroll,{passive:true});window.addEventListener('resize',onScroll);

/* hero + page-hero intro */
var intro=$('.hero')||$('.phero');
if(intro){requestAnimationFrame(function(){requestAnimationFrame(function(){intro.classList.add('go')})})}

/* hero spotlight on the ruled paper: moved with transform only, paused when the hero is off screen */
var hero=$('.hero'),lit=$('.hero__lit'),litIn=lit&&lit.firstElementChild;
var fine=window.matchMedia&&matchMedia('(hover:hover) and (pointer:fine)').matches;
if(hero&&litIn&&fine){
  var R=280,P=52,W=0,H=0,mx=0,my=0,over=false,vis=true,raf=0,t0=null;
  /* P = line spacing (--rl); the inner layer is 560px + P tall, so P is read back from its height */
  var size=function(){W=hero.clientWidth;H=hero.clientHeight;P=parseFloat(getComputedStyle(litIn).height)-2*R||52};
  var place=function(x,y){var bx=Math.round(x-R),by=Math.round(y-R),ph=((by%P)+P)%P;
    lit.style.transform='translate3d('+bx+'px,'+by+'px,0)';litIn.style.transform='translate3d(0,'+(-ph).toFixed(2)+'px,0)'};
  var frame=function(t){raf=0;if(!t0)t0=t;
    if(!over){mx=W*(.62+.18*Math.sin((t-t0)/2600));my=H*(.42+.2*Math.cos((t-t0)/3300))}
    place(mx,my);if(vis&&!over)raf=requestAnimationFrame(frame)};
  var kick=function(){if(!raf&&vis&&!reduce)raf=requestAnimationFrame(frame)};
  size();place(W*.7,H*.35);
  window.addEventListener('resize',function(){size();if(reduce)place(W*.7,H*.35)});
  if(!reduce){
    hero.addEventListener('pointermove',function(e){var r=hero.getBoundingClientRect();mx=e.clientX-r.left;my=e.clientY-r.top;over=true;
      if(!raf)raf=requestAnimationFrame(function(){raf=0;place(mx,my)})});
    hero.addEventListener('pointerleave',function(){over=false;kick()});
    if('IntersectionObserver' in window)new IntersectionObserver(function(es){vis=es[0].isIntersecting;kick()}).observe(hero);
    kick();
  }
}

/* touch screens: the ruled lines draw in left to right, top to bottom (about 1 s), then a soft band scans down
   the ledger every 6.5 s. Transform only; paused off screen and in a hidden tab; nothing under reduced motion. */
if(hero&&!fine&&!reduce){
  var probe=d.createElement('div');probe.style.cssText='position:absolute;visibility:hidden;height:var(--rl)';hero.appendChild(probe);
  var rl=probe.getBoundingClientRect().height;hero.removeChild(probe);
  var anchor=lit||hero.firstElementChild;
  if(rl>4){
    var hh=hero.clientHeight,n=Math.ceil(hh/rl),dr=d.createElement('div');dr.className='hero__draw';dr.setAttribute('aria-hidden','true');
    var html='',step=Math.min(28,450/n);
    for(var k=1;k<=n;k++)html+='<i style="top:'+(k*rl-1).toFixed(2)+'px;transition-delay:'+Math.round(k*step)+'ms"></i>';
    dr.innerHTML=html;hero.insertBefore(dr,anchor.nextSibling);hero.classList.add('drawing');
    requestAnimationFrame(function(){requestAnimationFrame(function(){dr.classList.add('on')})});
    var scan=d.createElement('div');scan.className='hero__scan';scan.setAttribute('aria-hidden','true');scan.innerHTML='<i></i>';
    var setSh=function(){hero.style.setProperty('--sh',hero.clientHeight+'px')};setSh();addEventListener('resize',setSh);
    var hv=true,pv=!d.hidden,started=false;
    var sync=function(){scan.classList.toggle('run',started&&hv&&pv)};
    setTimeout(function(){hero.classList.remove('drawing');if(dr.parentNode)dr.parentNode.removeChild(dr);
      hero.insertBefore(scan,anchor.nextSibling);started=true;sync()},Math.round(n*step)+650);
    if('IntersectionObserver' in window)new IntersectionObserver(function(es){hv=es[0].isIntersecting;sync()}).observe(hero);
    d.addEventListener('visibilitychange',function(){pv=!d.hidden;sync()});
  }
}

/* reveal on scroll */
var io='IntersectionObserver' in window&&!reduce?new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12,rootMargin:'0px 0px -6% 0px'}):null;
$$('[data-r],[data-rule],.steps__grid').forEach(function(el){io?io.observe(el):el.classList.add('in')});

/* words light up as the paragraph passes through the viewport */
/* (brand position statement; words after the data-em marker light in italic terracotta) */
var gap=$('.pos__t'),words=[];
if(gap){
  var full=gap.textContent.trim(),txt=full.split(/\s+/),mark=gap.getAttribute('data-em'),em=false;
  gap.innerHTML='<span class="sr">'+full+'</span>'+txt.map(function(w){var c='w'+(em?' em':'');if(w===mark)em=true;return '<span class="'+c+'" aria-hidden="true">'+w+'</span>'}).join(' ');
  words=$$('.w',gap);
}
var litN=-1;
function lightWords(r,vh){
  if(!words.length)return;
  if(reduce){if(litN<0){words.forEach(function(w){w.classList.add('lit')});litN=words.length}return}
  var p=(vh*.92-r.top)/(r.height+vh*.22);if(r.bottom<vh*.75)p=1;p=Math.max(0,Math.min(1,p));
  var n=Math.round(p*words.length);
  if(n<=litN)return;litN=n;  /* once lit, words stay lit */
  words.forEach(function(w,i){w.classList.toggle('lit',i<n)});
}

/* count-up for the figures */
var nums=$$('[data-count]');
function rs(x){return x.replace('₹','<span class="rs">₹</span>')}
function fmt(n){return n.toString().replace(/\B(?=(\d{3})+(?!\d))/g,',')}
if(nums.length){
  var co='IntersectionObserver' in window&&!reduce?new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;co.unobserve(e.target);
    var el=e.target,to=+el.getAttribute('data-count'),pre=el.getAttribute('data-pre')||'',suf=el.getAttribute('data-suf')||'',t0=null;
    function f(t){if(!t0)t0=t;var p=Math.min(1,(t-t0)/1100),v=Math.round(to*(1-Math.pow(1-p,3)));el.innerHTML=rs(pre)+fmt(v)+suf;if(p<1)requestAnimationFrame(f)}
    requestAnimationFrame(f)})},{threshold:.6}):null;
  nums.forEach(function(el){if(co){var to=+el.getAttribute('data-count');el.innerHTML=rs(el.getAttribute('data-pre')||'')+'0'+(el.getAttribute('data-suf')||'');co.observe(el)}})
}

/* mobile menu */
var menu=$('#menu'),ob=$('#menuOpen');
function closeMenu(){if(!menu)return;menu.classList.remove('open');menu.setAttribute('aria-hidden','true');ob.setAttribute('aria-expanded','false');d.body.style.overflow=''}
if(menu&&ob){
  ob.addEventListener('click',function(){menu.classList.add('open');menu.setAttribute('aria-hidden','false');ob.setAttribute('aria-expanded','true');d.body.style.overflow='hidden';$('#menuX').focus()});
  $('#menuX').addEventListener('click',function(){closeMenu();ob.focus()});
  $$('a',menu).forEach(function(a){a.addEventListener('click',closeMenu)});
  d.addEventListener('keydown',function(e){if(e.key==='Escape')closeMenu()});
}

/* lead forms: the hero form on the home page and the counselling dialog */
function wireLead(form,done){
  if(!form)return;var err=$('.err',form);
  form.addEventListener('submit',function(e){
    e.preventDefault();
    var ok=form.elements.fullname.value.trim().length>1&&/^[+0-9 ()-]{8,16}$/.test(form.elements.mobile.value.trim())&&form.elements.consent.checked;
    if(!ok){err.textContent='Please add your name and mobile number, and tick the consent box.';return}
    var ep=form.getAttribute('data-endpoint'),doneMsg=$('.s',done);
    if(!ep){form.hidden=true;done.hidden=false;return}
    var q=new URLSearchParams(location.search),btn=$('button[type=submit]',form);
    var data={name:form.elements.fullname.value.trim(),mobile:form.elements.mobile.value.trim(),who:form.elements.who?form.elements.who.value:'',language:form.elements.lang?form.elements.lang.value:'',consent:'yes',page:location.href,source:q.get('utm_source')||'',medium:q.get('utm_medium')||'',campaign:q.get('utm_campaign')||'',time:new Date().toISOString()};
    btn.disabled=true;err.textContent='';
    fetch(ep,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}).then(function(r){return r.json()}).then(function(j){
      if(!j.ok)throw new Error('rejected');
      doneMsg.textContent=j.delivered?'A counsellor will call or WhatsApp you shortly, in English or Malayalam.':'Preview: the lead system is not connected yet, so nothing was sent.';
      form.hidden=true;done.hidden=false;
    }).catch(function(){btn.disabled=false;err.textContent='Could not send. Please try again.'});
  });
}
var hform=$('.hform');
if(hform)wireLead($('form',hform),$('.done',hform));
var adLink=/^\/book\/?$/.test(location.pathname)||/(^|[?&#])book(=|&|$)/.test(location.search+location.hash);
var dlg=$('#counsel');
if(dlg&&typeof dlg.showModal==='function'){
  $$('[data-counsel]').forEach(function(b){b.addEventListener('click',function(e){e.preventDefault();closeMenu();dlg.showModal()})});
  $$('[data-close]',dlg).forEach(function(b){b.addEventListener('click',function(){dlg.close()})});
  dlg.addEventListener('click',function(e){if(e.target===dlg)dlg.close()});
  wireLead($('form',dlg),$('.done',dlg));
  /* ad links: /book, ?book or #book go straight to a form (the hero form on the home page, otherwise the dialog) */
  if(adLink&&!hform)dlg.showModal();
}else{
  $$('[data-counsel]').forEach(function(b){b.setAttribute('href','#counsel-fallback')});
}
if(adLink&&hform){var r=hform.getBoundingClientRect();if(r.top<0||r.top>innerHeight*.5)hform.scrollIntoView({block:'start'})}
/* AI voice assistant (ElevenLabs): the widget script loads only after a click */
/* phone back button: while the assistant is open, Back ends the call and closes it instead of leaving the page */
function voiceBack(w){
  var pushed=false,popping=false;
  function open(){var sr=w.shadowRoot;return !!(sr&&sr.querySelector('button[aria-label="Collapse"]'))}
  function btn(re){var sr=w.shadowRoot;return sr&&[].slice.call(sr.querySelectorAll('button')).find(function(x){return re.test(x.getAttribute('aria-label')||'')||re.test(x.textContent||'')})}
  function check(){
    var o=open();
    if(o&&!pushed){history.pushState({voice:1},'');pushed=true}
    else if(!o&&pushed&&!popping){pushed=false;if(history.state&&history.state.voice)history.back()}
  }
  var mo=null,t=setInterval(function(){if(w.shadowRoot){clearInterval(t);mo=new MutationObserver(check);mo.observe(w.shadowRoot,{childList:true,subtree:true})}},200);
  addEventListener('popstate',function(){
    if(!pushed)return;
    pushed=false;popping=true;
    var end=btn(/^End( call)?$/i);if(end)end.click();
    setTimeout(function(){var c=btn(/^Collapse$/);if(c)c.click();setTimeout(function(){popping=false},300)},end?250:0);
  });
}
$$('[data-voice]').forEach(function(b){b.addEventListener('click',function(){
  if(dlg&&dlg.open)dlg.close();
  if(!$('elevenlabs-convai')){
    var w=d.createElement('elevenlabs-convai');w.setAttribute('agent-id',b.getAttribute('data-voice'));
    w.setAttribute('avatar-image-url',location.origin+'/assets/apple-touch-icon.png');d.body.appendChild(w);voiceBack(w);
    var s=d.createElement('script');s.src='https://unpkg.com/@elevenlabs/convai-widget-embed';s.async=true;d.head.appendChild(s);
  }
  d.body.classList.add('voice-on');
  /* one click = one call: press the widget's own "Start a call" once it has loaded */
  var n=0,t=setInterval(function(){
    var w=$('elevenlabs-convai'),sr=w&&w.shadowRoot,go=sr&&sr.querySelector('button[aria-label="Start a call"]');
    if(go){clearInterval(t);go.click()}else if(++n>50)clearInterval(t);
  },200);
  $$('.talk [data-voice]').forEach(function(x){x.textContent='Assistant ready, bottom right of the screen'});
})});
/* phone line: on phones a call button dials the number; elsewhere (or before a number exists) it opens the call panel */
var cdl=$('#callDlg');
$$('[data-call]').forEach(function(a){a.addEventListener('click',function(e){
  var tel=(a.getAttribute('href')||'').indexOf('tel:')===0,phone=matchMedia('(pointer:coarse)').matches;
  if(tel&&phone)return;
  e.preventDefault();
  if(cdl&&typeof cdl.showModal==='function'){closeMenu();cdl.showModal()}
})});
if(cdl){
  $$('[data-close],[data-voice],[data-counsel]',cdl).forEach(function(b){b.addEventListener('click',function(){if(cdl.open)cdl.close()})});
  cdl.addEventListener('click',function(e){if(e.target===cdl)cdl.close()});
}
$$('[data-clock]').forEach(function(c){var t=new Date(),h=t.getHours(),m=t.getMinutes();c.textContent=((h%12)||12)+':'+(m<10?'0':'')+m+(h<12?' am':' pm')});
update();

/* hero: sit every line of text just above a ruled line (any screen size). Measures each text block's first
   baseline and nudges it with `translate` (no layout change); multi-line blocks use line-height = ruler pitch. */
(function(){
  var hero=$('.hero'),ruled=$('.hero__ruled');if(!hero||!ruled)return;
  var SEL='.hero__eyebrow .label,.hero h1 .ln>span,.hero .hero__lead,.hero .hero__act a,.hero .hero__note';
  function pitch(){var p=d.createElement('div');p.style.cssText='position:absolute;width:1px;height:var(--rl);visibility:hidden';hero.appendChild(p);var v=p.getBoundingClientRect().height;hero.removeChild(p);return v}
  function snap(){
    var els=$$(SEL).filter(function(el){return el.offsetParent!==null&&!(el.tagName==='A'&&parseFloat(getComputedStyle(el).borderTopWidth)>0)});/* boxed buttons keep their own place */
    els.forEach(function(el){el.style.translate=''});
    var rl=pitch();if(!rl)return;
    var top=ruled.getBoundingClientRect().top,tke=$('.hero .ticker'),tk=tke?tke.getBoundingClientRect().top:0;
    els.forEach(function(el){
      var w=d.createTreeWalker(el,4),tn;while((tn=w.nextNode())&&!tn.data.trim());if(!tn)return;
      var wr=d.createElement('x-sn'),b=d.createElement('x-sn');b.style.cssText='display:inline-block;width:0;height:0;vertical-align:baseline';
      tn.parentNode.insertBefore(wr,tn);wr.appendChild(b);wr.appendChild(tn);
      var y=b.getBoundingClientRect().bottom-top;wr.parentNode.insertBefore(tn,wr);wr.parentNode.removeChild(wr);
      var target=Math.round((y+3)/rl)*rl-3;/* baseline 2px above the 1px rule */
      if(target>y&&tk&&el.getBoundingClientRect().bottom+(target-y)>tk-2)target-=rl;/* never push text into the ticker */
      var dy=Math.round((target-y)*2)/2;if(Math.abs(dy)>.25)el.style.translate='0 '+dy+'px';
    });
  }
  var t;function later(){clearTimeout(t);t=setTimeout(snap,120)}
  snap();if(d.fonts&&d.fonts.ready)d.fonts.ready.then(snap);
  addEventListener('load',snap);addEventListener('resize',later);addEventListener('orientationchange',later);
})();
})();
