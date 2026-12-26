(()=>{'use strict';const names=['Opening','The practice','Design philosophy','Architecture in motion','Selected works','People','Regional presence','The next chapter'];const root=document.documentElement;const pref=matchMedia('(prefers-reduced-motion: reduce)');let reduced=pref.matches;try{const value=localStorage.getItem('tectonics-reduced');if(value!==null)reduced=value==='true'||pref.matches}catch{};const toggle=document.querySelector('.motion-toggle');function applyMotion(){root.classList.toggle('reduced-motion',reduced);if(toggle){toggle.setAttribute('aria-pressed',String(reduced));toggle.querySelector('span').textContent=reduced?'off':'on'}schedule()}if(toggle)toggle.addEventListener('click',()=>{reduced=!reduced;try{localStorage.setItem('tectonics-reduced',String(reduced))}catch{}applyMotion()});pref.addEventListener?.('change',e=>{reduced=e.matches;applyMotion()});const menu=document.querySelector('.menu'),nav=document.querySelector('#navigation');function closeMenu(){if(!menu)return;menu.setAttribute('aria-expanded','false');nav.classList.remove('open');menu.querySelector('span').textContent='+'}menu?.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')!=='true';menu.setAttribute('aria-expanded',String(open));nav.classList.toggle('open',open);menu.querySelector('span').textContent=open?'−':'+'});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav?.classList.contains('open')){closeMenu();menu.focus()}});nav?.querySelectorAll('a').forEach(a=>{if(a.href===location.href)a.setAttribute('aria-current','page');a.addEventListener('click',closeMenu)});
// The frame loop is scheduled only by native scroll/resize events, with no continuous animation loop.
const chapterMenu=document.querySelector('.chapter-menu');chapterMenu?.addEventListener('click',()=>{const expanded=chapterMenu.getAttribute('aria-expanded')!=='true';chapterMenu.setAttribute('aria-expanded',String(expanded));chapterMenu.closest('.chapter-nav').classList.toggle('expanded',expanded)});document.querySelectorAll('.chapter-dots a').forEach(a=>a.addEventListener('click',()=>{chapterMenu?.setAttribute('aria-expanded','false');chapterMenu?.closest('.chapter-nav').classList.remove('expanded')}));const chapters=[...document.querySelectorAll('[data-chapter]')];const media=[...document.querySelectorAll('.motion-media')];const reveals=[...document.querySelectorAll('.reveal')];const masks=[...document.querySelectorAll('.masked-image')];const hero=document.querySelector('.hero');let queued=false;const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));function frame(){queued=false;const h=innerHeight;let active=1;for(const c of chapters){const r=c.getBoundingClientRect();if(r.top<=h*.46)active=Number(c.dataset.chapter)}if(chapters.length&&document.querySelector('#chapter-number')){document.querySelector('#chapter-number').textContent=String(active).padStart(2,'0');document.querySelector('#chapter-name').textContent=names[active-1];document.querySelector('.chapter-track i').style.width=(active/names.length*100)+'%';document.querySelectorAll('.chapter-dots a').forEach((a,i)=>a.setAttribute('aria-current',String(i+1===active)))}if(reduced||innerWidth<=760){media.forEach(m=>{m.style.removeProperty('--media-y');m.style.removeProperty('--media-scale')});reveals.forEach(r=>{r.style.removeProperty('--reveal-y');r.style.removeProperty('--reveal-opacity');r.style.removeProperty('--reveal-cut')});masks.forEach(r=>r.style.removeProperty('--mask'));hero?.style.removeProperty('--type-y');return}for(const el of media){const r=el.getBoundingClientRect();if(r.bottom<-100||r.top>h+100)continue;const pos=clamp((h/2-(r.top+r.height/2))/h,-.55,.55);el.style.setProperty('--media-y',(pos*35).toFixed(1)+'px');el.style.setProperty('--media-scale',(1.045+Math.abs(pos)*.055).toFixed(3))}for(const el of reveals){const r=el.getBoundingClientRect();if(r.bottom<-100||r.top>h+150)continue;const p=clamp((h-r.top)/(h*.26),0,1);el.style.setProperty('--reveal-y',((1-p)*24).toFixed(1)+'px');el.style.setProperty('--reveal-opacity',String(.72+.28*p));el.style.setProperty('--reveal-cut',((1-p)*10).toFixed(1)+'%')}for(const el of masks){const r=el.getBoundingClientRect();const p=clamp((h-r.top)/(h*.45),0,1);el.style.setProperty('--mask',((1-p)*12).toFixed(1)+'%')}if(hero){const progress=clamp(scrollY/Math.max(1,hero.offsetHeight),0,1);hero.style.setProperty('--type-y',(-progress*38).toFixed(1)+'px');const image=hero.querySelector('.motion-media');if(image){image.style.setProperty('--media-y',(progress*22).toFixed(1)+'px');image.style.setProperty('--media-scale',(1.045+progress*.08).toFixed(3))}}}function schedule(){if(!queued){queued=true;requestAnimationFrame(frame)}}window.addEventListener('scroll',schedule,{passive:true});window.addEventListener('resize',schedule,{passive:true});document.fonts?.ready.then(schedule);applyMotion();
// Selected works. Keep the current image painted until the next one decodes.
for(const hero of document.querySelectorAll('[data-switcher]')){
 const get=q=>hero.querySelector(q);
 const slides=JSON.parse(get('[data-switch-data]').textContent);
 const media=get('.featured-media');
 let index=0,desired=0,token=0,touch;
 async function advance(dir){
  const id=++token;
  desired=(desired+dir+slides.length)%slides.length;
  if(desired===index)return;
  const slide=slides[desired];
  const image=new Image();
  image.src=slide.src;image.alt=slide.alt;
  try{await image.decode()}catch{if(id===token)desired=index;return}
  if(token!==id)return;
  const previous=[...media.children];
  media.append(image);
  index=desired;
  for(const key of ['title','category','location'])get('[data-'+key+']').textContent=slide[key];
  get('[data-counter]').textContent=String(index+1).padStart(2,'0')+' / '+String(slides.length).padStart(2,'0');
  get('[data-project-link]').href=slide.url;
  if(!reduced){
   get('.featured-story').animate([{opacity:.4,transform:'translateY(10px)'},{opacity:1,transform:'none'}],
     {duration:470,easing:'cubic-bezier(.22,.7,.16,1)'});
   await image.animate([{opacity:0,scale:'1.045'},{opacity:1,scale:'1'}],
     {duration:730,easing:'ease-in-out'}).finished.catch(()=>{});
  }
  previous.forEach(im=>im.remove());
 }
 get('[data-prev]').onclick=()=>advance(-1);
 get('[data-next]').onclick=()=>advance(1);
 hero.addEventListener('keydown',e=>{
  if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();advance(e.key==='ArrowLeft'?-1:1)}
 });
 hero.addEventListener('touchstart',e=>{touch=e.touches.length===1?e.touches[0]:null},{passive:true});
 hero.addEventListener('touchend',e=>{
   if(!touch)return;
   const dx=e.changedTouches[0].clientX-touch.clientX,dy=e.changedTouches[0].clientY-touch.clientY;
   if(Math.abs(dx)>55 && Math.abs(dx)>Math.abs(dy)*1.6)advance(dx<0?1:-1);
   touch=null;
 },{passive:true});
}

// Gallery modal with native keyboard focus management, and return focus.
const dialog=document.querySelector('.lightbox');let opener=null;document.querySelectorAll('[data-full]').forEach(b=>b.addEventListener('click',()=>{opener=b;dialog.querySelector('img').src=b.dataset.full;dialog.querySelector('img').alt=b.dataset.caption;dialog.querySelector('p').textContent=b.dataset.caption;dialog.showModal()}));dialog?.querySelector('.lightbox-close').addEventListener('click',()=>dialog.close());dialog?.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});dialog?.addEventListener('close',()=>{opener?.focus();dialog.querySelector('img').removeAttribute('src')});
const search=document.querySelector('[data-search-input]'),cat=document.querySelector('[data-category-input]');if(search&&cat){const cards=[...document.querySelectorAll('.directory .work-card[data-search]')],more=document.querySelector('[data-v23-more]'),pager=document.querySelector('[data-v23-pagination]'),result=document.querySelector('[data-result-count]'),empty=document.querySelector('[data-no-results]');
// Preserve this particular history entry, including its pagination, on Back.
const saved = history.state?.portfolio;
let limit = saved?.limit || 18;
if (saved) {
  search.value = saved.query;
  cat.value = saved.category;
}
const grid = document.querySelector('.directory .work-grid');
const views = document.querySelector('.views');
let list = saved?.list ?? false;
function filter() {
  const q = search.value.trim().toLowerCase(), c = cat.value;
  const matched = cards.filter(card =>
    (!q || card.dataset.search.toLowerCase().includes(q)) && (!c || card.dataset.category === c));
  const show = new Set(matched.slice(0,limit));
  for (const card of cards) card.hidden = !show.has(card);
  if (result) result.textContent = matched.length + (matched.length === 1 ? ' project' : ' projects') +
    (matched.length > limit ? ' · '+limit+' shown' : '');
  if (empty) empty.hidden = matched.length !== 0;
  if (pager) pager.hidden = matched.length <= limit;
  if (views) {
    views.hidden = false;
    grid.classList.toggle('as-list',list);
    [...views.children].forEach((btn,i) => btn.setAttribute('aria-pressed', String(list === !!i)));
  }
}
function remember() {
  try {
    history.replaceState({...history.state, plate:document.querySelector('.exhibition')?.dataset.activeIndex, portfolio:{limit, query:search.value, category:cat.value, list}},'');
  } catch {}
}
function update() { filter(); remember() }
search.addEventListener('input',()=>{ limit=18; update() });
cat.addEventListener('change',()=>{ limit=18; update() });
more?.addEventListener('click',()=>{ limit+=18; update() });
views?.addEventListener('click',event=>{
  const btn=event.target.closest('button');
  if (btn) { list=btn===views.lastElementChild; update() }
});
grid?.addEventListener('click',remember);
filter();
}
})();

/* Adaptive sticky overlap: no scroll hijacking, natural-height panels, covered controls inert. */
(()=>{'use strict';const root=document.documentElement;const groups=[...document.querySelectorAll('.opening-stack,.service-stack')].map(el=>({el,panels:[...el.children].filter(p=>p.matches('.panel,.service-panel')),service:el.classList.contains('service-stack'),metrics:[]}));if(!groups.length)return;
const reduce=matchMedia('(prefers-reduced-motion: reduce)');let pending=0,dirty=true;
const clamp01=v=>Math.max(0,Math.min(1,v));const ease=v=>{v=clamp01(v);return v*v*(3-2*v)};
function motion(g,i,enabled,groupRect){const p=g.panels[i],m=g.metrics[i],vh=innerHeight,top=groupRect.top+m.offset, next=i+1<g.metrics.length?groupRect.top+g.metrics[i+1].offset:groupRect.bottom;const incoming=ease(1-top/vh),outgoing=ease(1-next/vh);const small=innerWidth<=760;const amp=small ? .45 : 1;const y=(v)=>`${(v*amp).toFixed(2)}px`;const a=enabled?incoming:1,b=enabled?outgoing:0;const visualH=m.visualH||vh;const shift=Math.min(visualH*.036,42);const imageY=enabled?(b-(1-a)) *shift:0;const phase=i===0&&g.el.classList.contains('opening-stack')?1:a;const stage=n=>ease((phase-n)/(1-n));const set=(k,v)=>p.style.setProperty(k,String(v));set('--cinema-image-y',y(imageY));set('--cinema-image-scale',enabled?(1.045+Math.max(1-a,b)*.07).toFixed(4):'1.04');set('--cinema-shade',enabled?(1-.09*(1-a)).toFixed(3):'1');set('--cinema-mask',enabled?((1-a)*11).toFixed(2)+'%':'0%');set('--word-y',y(-b*39));set('--word-y2',y(-b*21));set('--kinetic-y',y((1-stage(0))*39-b*10));set('--kinetic-y2',y((1-stage(.13))*51-b*16));set('--kinetic-y3',y((1-stage(.24))*64-b*22));set('--kinetic-alpha',(.84+.16*stage(0)).toFixed(3));set('--kinetic-alpha2',(.84+.16*stage(.13)).toFixed(3));set('--kinetic-alpha3',(.84+.16*stage(.24)).toFixed(3));set('--detail-y',y((1-a)*13-b*7));set('--copy-y',y((1-a)*18-b*6));}
const changed=new Set();function clear(){for(const el of changed)el.inert=false;changed.clear()}function inert(el,on){if(on&&!el.inert&&!el.contains(document.activeElement)){el.inert=true;changed.add(el)}else if(!on&&changed.has(el)){el.inert=false;changed.delete(el)}}
function measure(){clear();dirty=false;for(const g of groups){const top=g.service?80:0;const h=innerHeight-top;const enabled=!reduce.matches&&!root.classList.contains('reduced-motion')&&h>=560&&(!g.service||innerWidth>760);g.el.classList.toggle('overlap-ready',enabled);g.el.classList.toggle('cinema-ready',enabled);let offset=0;g.metrics=g.panels.map((p,i)=>{const ph=p.offsetHeight;p.style.setProperty('--pin-top',Math.min(top,innerHeight-ph)+'px');p.style.setProperty('--pin-order',i+1);const m={p,offset,h:ph,visualH:p.querySelector('.hero-media,.masked-image,.service-visual')?.clientHeight||innerHeight};offset+=ph;return m})}}
function paint(){pending=0;if(dirty)measure();for(const g of groups){const enabled=g.el.classList.contains('overlap-ready');const groupRect=g.el.getBoundingClientRect(),rects=g.panels.map(p=>p.getBoundingClientRect());for(let i=0;i<g.panels.length;i++){const p=g.panels[i],r=rects[i],next=rects[i+1];motion(g,i,enabled,groupRect);const covered=enabled&&next&&next.top<=Math.max(0,r.top)+1&&next.bottom>0&&r.bottom>0;inert(p,!!covered);for(const a of p.querySelectorAll('a[href],button,input,select,textarea,[tabindex]')){const ar=a.getBoundingClientRect();inert(a,!!(enabled&&!covered&&next&&next.top<ar.bottom&&next.bottom>ar.top&&r.bottom>0))}}}}
function request(){if(!pending)pending=requestAnimationFrame(paint)}function invalidate(){dirty=true;request()}
function jump(target,focus){const g=groups.find(x=>x.panels.includes(target));if(!g)return false;if(dirty)measure();const m=g.metrics.find(x=>x.p===target);const offset=g.el.getBoundingClientRect().top+scrollY+m.offset-(g.service?80:0);window.scrollTo({top:Math.max(0,offset),behavior:'instant'});paint();if(focus){target.setAttribute('tabindex','-1');target.focus({preventScroll:true})}return true}
function hashTarget(){try{return document.getElementById(decodeURIComponent(location.hash.slice(1)))}catch{return null}}
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#chapter-"]');if(!a||e.defaultPrevented||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;const target=document.getElementById(a.hash.slice(1));if(!target||!jump(target,true))return;e.preventDefault();try{history.pushState(null,'',a.hash)}catch{}});addEventListener('hashchange',()=>jump(hashTarget(),false));addEventListener('popstate',()=>jump(hashTarget(),false));addEventListener('scroll',request,{passive:true});addEventListener('resize',invalidate,{passive:true});reduce.addEventListener?.('change',invalidate);new MutationObserver(invalidate).observe(root,{attributes:true,attributeFilter:['class']});if('ResizeObserver'in window){const ro=new ResizeObserver(invalidate);groups.forEach(g=>g.panels.forEach(p=>ro.observe(p)))}document.fonts?.ready.then(invalidate);document.addEventListener('focusin',e=>{const p=e.target.closest('.opening-stack>.panel,.service-stack>.service-panel');if(!p||p.inert)return;const r=e.target.getBoundingClientRect();if(r.top<0||r.bottom>innerHeight)jump(p,false)});paint();if(location.hash)requestAnimationFrame(()=>jump(hashTarget(),false));})();


/* V1.3 client carousel: manual selection, no autoplay, logo files remain unmodified. */
(()=>{'use strict';const root=document.querySelector('[data-client-showcase]');if(!root)return;const cards=[...root.querySelectorAll('[data-client-select]')],slides=[...root.querySelectorAll('[data-client-slide]')],counter=root.querySelector('[data-client-count]');let i=0;function show(n){i=(n+slides.length)%slides.length;slides.forEach((s,j)=>{s.hidden=j!==i;s.classList.remove('client-enter')});cards.forEach((c,j)=>c.setAttribute('aria-pressed',String(j===i)));counter.textContent=String(i+1).padStart(2,'0')+' / '+String(slides.length).padStart(2,'0');if(!matchMedia('(prefers-reduced-motion: reduce)').matches&&!document.documentElement.classList.contains('reduced-motion'))requestAnimationFrame(()=>slides[i].classList.add('client-enter'))}cards.forEach((c,j)=>c.addEventListener('click',()=>show(j)));root.querySelector('[data-client-prev]').addEventListener('click',()=>show(i-1));root.querySelector('[data-client-next]').addEventListener('click',()=>show(i+1));root.addEventListener('keydown',e=>{if(e.key!=='ArrowLeft'&&e.key!=='ArrowRight')return;e.preventDefault();show(i+(e.key==='ArrowRight'?1:-1));if(cards.includes(document.activeElement))cards[i].focus({preventScroll:true})});for(const img of root.querySelectorAll('img[data-client-file]')){const fallback=img.parentElement.querySelector('.client-mark-fallback');function state(){const good=img.complete&&img.naturalWidth>0;img.hidden=!good;fallback.hidden=good}img.addEventListener('load',state);img.addEventListener('error',state);state()}show(0)})();


/* V1.4: progressive reveal and original-photo viewer. No changes to existing project lightboxes. */
(()=>{'use strict';const root=document.documentElement;const reveals=[...document.querySelectorAll('.company-gallery-v14 .cg-reveal,.client-unified-v14 .cg-reveal')];if(reveals.length&&'IntersectionObserver'in window){root.classList.add('cg-reveal-ready');const observer=new IntersectionObserver(entries=>{for(const e of entries)if(e.isIntersecting){e.target.classList.add('cg-in');observer.unobserve(e.target)}},{threshold:.1});reveals.forEach(e=>observer.observe(e))}
const dataEl=document.querySelector('#company-photo-data'),dialog=document.querySelector('.company-viewer');if(!dataEl||!dialog)return;const photos=JSON.parse(dataEl.textContent),image=dialog.querySelector('img'),count=dialog.querySelector('.cv-count'),title=dialog.querySelector('.cv-title'),desc=dialog.querySelector('.cv-description'),close=dialog.querySelector('.cv-close'),stage=dialog.querySelector('.cv-stage');let index=0,opener=null,previousOverflow='',start=null;function render(n){index=(n+photos.length)%photos.length;const p=photos[index];image.src=p.src;image.alt=p.alt;count.textContent=String(index+1).padStart(2,'0')+' / '+String(photos.length).padStart(2,'0');title.textContent=p.title;desc.textContent=p.caption}
for(const a of document.querySelectorAll('[data-company-index]'))a.addEventListener('click',e=>{if(e.ctrlKey||e.metaKey||e.altKey||e.shiftKey)return;e.preventDefault();opener=a;render(Number(a.dataset.companyIndex));previousOverflow=document.body.style.overflow;document.body.style.overflow='hidden';dialog.showModal();close.focus()});dialog.querySelector('.cv-prev').addEventListener('click',()=>render(index-1));dialog.querySelector('.cv-next').addEventListener('click',()=>render(index+1));close.addEventListener('click',()=>dialog.close());dialog.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();render(index+(e.key==='ArrowRight'?1:-1))}});stage.addEventListener('touchstart',e=>{if(e.touches.length===1)start={x:e.touches[0].clientX,y:e.touches[0].clientY};else start=null},{passive:true});stage.addEventListener('touchend',e=>{if(!start)return;const touch=e.changedTouches[0],dx=touch.clientX-start.x,dy=touch.clientY-start.y;if(Math.abs(dx)>65&&Math.abs(dx)>Math.abs(dy)*1.5)render(index+(dx<0?1:-1));start=null},{passive:true});stage.addEventListener('touchcancel',()=>start=null,{passive:true});dialog.addEventListener('close',()=>{document.body.style.overflow=previousOverflow;image.removeAttribute('src');opener?.focus({preventScroll:true})});})();


/* V1.5: viewport-bounded cinematic layering. No scroll interception or persistent frame loop. */
(()=>{'use strict';const root=document.documentElement,pref=matchMedia('(prefers-reduced-motion: reduce)');const disabled=()=>pref.matches||root.classList.contains('reduced-motion');const targets=[...document.querySelectorAll('.route-hero.with-image,.closing,.cu-image-wrap')];const visible=new Set();let raf=0;const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));const props=['--v15-image-y','--v15-scale','--v15-type-y','--v15-copy-y','--v15-mask','--v15-client-y','--v15-client-scale'];function reset(el){for(const p of props)el.style.removeProperty(p)}function frame(){raf=0;if(disabled()||innerWidth<=760||document.hidden){targets.forEach(reset);return}const vh=innerHeight;const reads=[...visible].map(el=>[el,el.getBoundingClientRect()]);for(const [el,r] of reads){const p=clamp((vh/2-r.top-r.height/2)/vh,-.65,.65);if(el.matches('.cu-image-wrap')){el.style.setProperty('--v15-client-y',(p*12).toFixed(2)+'px');el.style.setProperty('--v15-client-scale',(1+Math.abs(p)*.025).toFixed(3));continue}el.style.setProperty('--v15-image-y',(p*22).toFixed(2)+'px');el.style.setProperty('--v15-scale',(1.045+Math.abs(p)*.045).toFixed(3));el.style.setProperty('--v15-type-y',(-p*15).toFixed(2)+'px');el.style.setProperty('--v15-copy-y',(-p*7).toFixed(2)+'px');el.style.setProperty('--v15-mask',(clamp((r.top-vh*.68)/vh,0,.32)*6).toFixed(2)+'%')}}function schedule(){if(!raf)raf=requestAnimationFrame(frame)}function mode(){root.classList.toggle('v15-motion',!disabled());schedule()}if('IntersectionObserver'in window){const obs=new IntersectionObserver(entries=>{for(const e of entries){if(e.isIntersecting)visible.add(e.target);else{visible.delete(e.target);reset(e.target)}}schedule()},{rootMargin:'120px 0px'});targets.forEach(el=>obs.observe(el));const entrances=[...document.querySelectorAll('.cg-section-head h2,.cu-identity-head h2,.cu-history h2,.selected>.display,.innovation .display,.people .lead')];const reveal=new IntersectionObserver(entries=>{for(const e of entries)if(e.isIntersecting){if(!disabled()){e.target.classList.add('v15-entry');if(e.target.matches('.cu-identity-head h2,.people .lead'))e.target.classList.add('v15-stagger')}reveal.unobserve(e.target)}},{threshold:.2});entrances.forEach(el=>reveal.observe(el));}else targets.forEach(el=>visible.add(el));window.addEventListener('scroll',schedule,{passive:true});window.addEventListener('resize',schedule,{passive:true});document.addEventListener('visibilitychange',schedule);pref.addEventListener?.('change',mode);new MutationObserver(mode).observe(root,{attributes:true,attributeFilter:['class']});mode()})();
/* V1.5: no server submission. All drafts remain local and are explicitly user controlled. */
(()=>{'use strict';const f=document.querySelector('#contact-form');if(!f)return;const panel=f.querySelector('[data-enquiry-draft]'),preview=f.querySelector('#enquiry-preview'),open=f.querySelector('[data-enquiry-open]'),copy=f.querySelector('[data-enquiry-copy]'),download=f.querySelector('[data-enquiry-download]'),status=f.querySelector('[data-form-status]'),detail=f.querySelector('[data-draft-status]');let draft='';f.addEventListener('submit',e=>{e.preventDefault();if(!f.reportValidity())return;const d=new FormData(f),subject='TECTONICS INTERNATIONAL — '+d.get('type'),body=['Name: '+d.get('name'),'Organisation: '+(d.get('organisation')||'Not specified'),'Email: '+d.get('email'),'Enquiry type: '+d.get('type'),'','Brief:',d.get('brief')].join('\n');draft='To: '+f.dataset.recipient+'\nSubject: '+subject+'\n\n'+body;preview.value=draft;panel.hidden=false;const gmail=f.querySelector('[data-webmail]');
gmail.href='https://mail.google.com/mail/?'+new URLSearchParams({view:'cm',fs:'1',to:f.dataset.recipient,su:subject,body});
gmail.hidden=gmail.href.length>7900;
const uri='mailto:'+f.dataset.recipient+'?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(body);if(uri.length<=1900){open.href=uri;open.hidden=false;detail.textContent='Your draft is ready. Choose how to send or save it.'}else{open.hidden=true;open.removeAttribute('href');detail.textContent='This message is too long for a reliable email link. Use Gmail if available, or copy the draft into your email app.'}status.textContent='Draft prepared locally. No enquiry has been sent.';preview.focus()});f.addEventListener('input',e=>{if(e.target===preview||panel.hidden)return;panel.hidden=true;draft='';preview.value='';open.removeAttribute('href');status.textContent='Details changed. Prepare a new draft before sending.'});copy.addEventListener('click',async()=>{if(!draft)return;try{await navigator.clipboard.writeText(draft);detail.textContent='Draft copied. Paste it into your email application and send it yourself.'}catch{preview.focus();preview.select();detail.textContent='Draft selected. Use your device’s Copy command.'}});download.addEventListener('click',()=>{if(!draft)return;const url=URL.createObjectURL(new Blob([draft],{type:'text/plain;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='TECTONICS-enquiry-draft.txt';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);detail.textContent='Text copy requested. No enquiry has been sent.'});})();


/* V1.6: optional design progression and compact navigation enhancements. */
(()=>{'use strict';const header=document.querySelector('.v16-glass-nav'),menu=header?.querySelector('.menu'),nav=header?.querySelector('nav');if(header){let busy=false;function update(){busy=false;header.dataset.scrolled=String(scrollY>40)}addEventListener('scroll',()=>{if(!busy){busy=true;requestAnimationFrame(update)}},{passive:true});update();document.addEventListener('pointerdown',e=>{if(nav?.classList.contains('open')&&!header.contains(e.target))menu.click()});matchMedia('(max-width:760px)').addEventListener?.('change',()=>{if(nav?.classList.contains('open'))menu.click()});const pref=matchMedia('(prefers-reduced-motion: reduce)');const toggle=header.querySelector('.motion-toggle');toggle?.addEventListener('click',()=>{if(pref.matches&&!document.documentElement.classList.contains('reduced-motion'))toggle.click()});}
})();


/* V1.8 regional atlas: synchronous local SVG, source-driven filters, camera and fallback directory. */
(()=>{'use strict';
document.querySelectorAll('[data-copyright-year]').forEach(e=>e.textContent=String(new Date().getFullYear()));
const root=document.querySelector('[data-regional]');if(!root)return;
const meta=JSON.parse(root.querySelector('#atlas-meta').textContent);
const byCountry=new Map(meta.countries.map(c=>[c.code,c])),byLocality=new Map(meta.localities.map(c=>[c.id,c]));
const wrap=root.querySelector('.rp-map-wrap'),choices=[...root.querySelectorAll('.rp-country-controls [data-country-select]')],markers=[...root.querySelectorAll('.rp-marker')],modes=[...root.querySelectorAll('[data-map-view]')];
const cityMarkers=[...root.querySelectorAll('.atlas-locality-marker')],localityInput=root.querySelector('[data-atlas-locality]');
const title=root.querySelector('[data-atlas-preview-name]'),description=root.querySelector('[data-atlas-preview-text]'),previewImg=root.querySelector('[data-atlas-preview-img]'),previewLink=root.querySelector('[data-atlas-preview-link]');

const baseBoxes={world:[0,0,1200,500],africa:[0,0,1040,590]};const cameras={world:baseBoxes.world.slice(),africa:baseBoxes.africa.slice()};const scaleLabel=root.querySelector('[data-atlas-scale]');
let selected='',region='',locality='',viewMode='world',dragEnabled=false,drag=null,moved=false;
const noMotion=()=>matchMedia('(prefers-reduced-motion: reduce)').matches||document.documentElement.classList.contains('reduced-motion');
const normalize=s=>(s||'').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
const modeKey=()=>viewMode==='world'?'world':'africa';
const svg=()=>wrap.querySelector('.rp-map-'+modeKey());
function constrain(box,key){const [,,W,H]=baseBoxes[key];let [x,y,w,h]=box;w=Math.max(W/12,Math.min(W,w));h=w*H/W;x=Math.max(0,Math.min(W-w,x));y=Math.max(0,Math.min(H-h,y));return[x,y,w,h]}
function camera(box){const key=modeKey();cameras[key]=constrain(box,key);svg().setAttribute('viewBox',cameras[key].join(' '));scaleLabel.textContent=(baseBoxes[key][2]/cameras[key][2]).toFixed(1)+'×'}
function fit(){camera(baseBoxes[modeKey()].slice())}
function zoom(f){const [x,y,w,h]=cameras[modeKey()];const nw=w*f,nh=h*f;camera([x+(w-nw)/2,y+(h-nh)/2,nw,nh])}
function focusCountry(code){if(viewMode!=='locality'||!byCountry.has(code))return;const [x,y,w,h]=byCountry.get(code).focus;const bw=Math.max(220,w*1.7,h*1.7*1040/590);const bh=bw*590/1040;camera([x+w/2-bw/2,y+h/2-bh/2,bw,bh])}
function view(mode){viewMode=mode;wrap.dataset.view=mode;modes.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mapView===mode)));camera(cameras[modeKey()]);if(mode==='locality'&&selected)focusCountry(selected)}
function inspect(code,city=''){const c=byCountry.get(code),l=byLocality.get(city);if(!c){title.textContent='Regional overview.';description.textContent='Choose a country or city to explore our work.';previewImg.hidden=true;previewImg.removeAttribute('src');previewLink.href='../geographical-index/index.html';return}
title.textContent=l?l.name+' / '+c.name:c.name;
description.textContent=l?.precision==='project site'?'Rhamu Affordable Housing · Mandera North Constituency, Mandera County. Project site supplied by the practice.':l?'City reference · '+c.name:c.region+'.';
if(l?.image){previewImg.src=l.image;previewImg.alt=l.name+' project visualisation';previewImg.hidden=false}
else if(c.image){previewImg.src=c.image;previewImg.alt='Illustrative image from the '+c.name+' portfolio';previewImg.hidden=false}else{previewImg.hidden=true;previewImg.removeAttribute('src')}
previewLink.href='../geographical-index/index.html?'+(city?'city='+encodeURIComponent(city):'country='+encodeURIComponent(code))}
function render(){choices.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.countrySelect===selected)));
markers.forEach(a=>{a.classList.toggle('is-selected',a.dataset.countrySelect===selected);a.setAttribute('aria-current',String(a.dataset.countrySelect===selected))});
root.querySelectorAll('[data-map-country]').forEach(p=>p.classList.toggle('is-selected',p.dataset.mapCountry===selected));
cityMarkers.forEach(a=>{a.toggleAttribute('hidden',!!selected&&a.dataset.localityCountry!==selected);a.classList.toggle('is-selected',a.dataset.localitySelect===locality)});
localityInput.value=locality;inspect(selected,locality)}
function select(code){if(!byCountry.has(code))return;selected=code;locality='';render();if(viewMode==='locality')focusCountry(code)}
function selectCity(key){const l=byLocality.get(key);if(!l)return;selected=l.country;locality=l.id;view('locality');render();focusCountry(selected)}
for(const b of [...choices,...markers]){b.addEventListener('click',e=>{if(moved)return;e.preventDefault();select(b.dataset.countrySelect,b.matches('.rp-marker'))});if(b.matches('.rp-marker')){b.addEventListener('pointerenter',()=>inspect(b.dataset.countrySelect));b.addEventListener('pointerleave',()=>inspect(selected,locality));b.addEventListener('focus',()=>inspect(b.dataset.countrySelect));b.addEventListener('blur',()=>inspect(selected,locality))}}
for(const p of root.querySelectorAll('[data-map-country]'))p.addEventListener('click',()=>{if(!moved)select(p.dataset.mapCountry,false)});
for(const a of cityMarkers){a.addEventListener('click',e=>{e.preventDefault();if(!moved)selectCity(a.dataset.localitySelect,false)});a.addEventListener('pointerenter',()=>inspect(a.dataset.localityCountry,a.dataset.localitySelect));a.addEventListener('pointerleave',()=>inspect(selected,locality));a.addEventListener('focus',()=>inspect(a.dataset.localityCountry,a.dataset.localitySelect));a.addEventListener('blur',()=>inspect(selected,locality))}

modes.forEach(b=>b.addEventListener('click',()=>view(b.dataset.mapView)));
function reset(){selected='';region='';locality='';cameras.world=baseBoxes.world.slice();cameras.africa=baseBoxes.africa.slice();view('africa');render();fit()}
root.querySelector('[data-map-reset]').addEventListener('click',reset);
localityInput.addEventListener('change',()=>{if(localityInput.value)selectCity(localityInput.value);else{locality='';render()}});
root.querySelectorAll('[data-atlas-zoom]').forEach(b=>b.addEventListener('click',()=>zoom(b.dataset.atlasZoom==='in'?.72:1/.72)));
root.querySelector('[data-atlas-camera-reset]').addEventListener('click',fit);
const pan=root.querySelector('[data-atlas-pan]');pan.addEventListener('click',()=>{dragEnabled=!dragEnabled;wrap.dataset.drag=String(dragEnabled);pan.setAttribute('aria-pressed',String(dragEnabled));pan.textContent=dragEnabled?'Stop dragging':'Drag map'});
root.querySelectorAll('[data-atlas-direction]').forEach(b=>b.addEventListener('click',()=>{const a=cameras[modeKey()].slice(),d=b.dataset.atlasDirection;if(d==='left')a[0]-=a[2]*.18;if(d==='right')a[0]+=a[2]*.18;if(d==='up')a[1]-=a[3]*.18;if(d==='down')a[1]+=a[3]*.18;camera(a)}));
for(const m of wrap.querySelectorAll('.rp-map')){m.addEventListener('pointerdown',e=>{moved=false;if(!dragEnabled||e.button!==0)return;drag={id:e.pointerId,x:e.clientX,y:e.clientY,box:cameras[modeKey()].slice()}});m.addEventListener('pointermove',e=>{if(!drag||drag.id!==e.pointerId)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(Math.hypot(dx,dy)<5&&!moved)return;moved=true;try{m.setPointerCapture(e.pointerId)}catch{}const ct=m.getScreenCTM(),a=drag.box.slice(),k=ct&&ct.a?1/Math.abs(ct.a):a[2]/m.getBoundingClientRect().width;a[0]-=dx*k;a[1]-=dy*k;camera(a)});const stop=()=>{drag=null;setTimeout(()=>{moved=false},0)};m.addEventListener('pointerup',stop);m.addEventListener('pointercancel',stop);m.addEventListener('click',e=>{if(moved){e.preventDefault();e.stopImmediatePropagation()}},true)}


/* V1.9 additional map camera controls, within the existing controller. */
const expand=root.querySelector('[data-v19-fullscreen]'),focusButton=root.querySelector('[data-v19-focus]');
function expansionState(){const active=document.fullscreenElement===wrap||wrap.classList.contains('v19-expanded');expand.setAttribute('aria-pressed',String(active));expand.textContent=active?'Close map ×':'Expand map ↗'}
async function toggleExpand(){if(document.fullscreenElement===wrap){await document.exitFullscreen();return}if(wrap.classList.contains('v19-expanded')){wrap.classList.remove('v19-expanded');expansionState();return}try{if(wrap.requestFullscreen){await wrap.requestFullscreen();expansionState();return}}catch{}wrap.classList.add('v19-expanded');expansionState()}
expand.addEventListener('click',toggleExpand);document.addEventListener('fullscreenchange',expansionState);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&wrap.classList.contains('v19-expanded')){wrap.classList.remove('v19-expanded');expansionState();expand.focus()}});
focusButton.addEventListener('click',()=>{if(locality){const l=byLocality.get(locality);view('locality');const x=(l.longitude+29)/95*1040,y=(40-l.latitude)/78*590;const w=235,h=w*590/1040;camera([x-w/2,y-h/2,w,h])}else if(selected){view('locality');focusCountry(selected)}else{view('africa');fit()}});
for(const m of wrap.querySelectorAll('.rp-map')){
 m.addEventListener('wheel',e=>{if(!e.ctrlKey&&!e.metaKey)return;e.preventDefault();zoom(e.deltaY>0?1.16:.86)},{passive:false});
 let pinch=null;
 m.addEventListener('touchstart',e=>{if(e.touches.length!==2||!dragEnabled)return;drag=null;pinch={distance:Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY),box:cameras[modeKey()].slice()};e.preventDefault()},{passive:false});
 m.addEventListener('touchmove',e=>{if(!pinch||e.touches.length!==2)return;e.preventDefault();const d=Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY);if(d<1)return;const [x,y,w,h]=pinch.box,f=pinch.distance/d,nw=w*f,nh=h*f;camera([x+(w-nw)/2,y+(h-nh)/2,nw,nh])},{passive:false});
 m.addEventListener('touchend',()=>{pinch=null});m.addEventListener('touchcancel',()=>{pinch=null});
}

view('africa');render();
const legacy=location.hash.match(/^#rp-country-([A-Z]{3})$/);if(legacy&&byCountry.has(legacy[1]))location.replace('../geographical-index/index.html?country='+legacy[1]);else if(location.hash==='#regional-unlocated')location.replace('../geographical-index/index.html?precision=unlocated');
})();


(()=>{'use strict';
 const lab=document.querySelector('.v20-study[data-design-lab]');if(!lab)return;
 const stages=[
 {title:'Concept & context',label:'CONCEPT & CONTEXT',text:'Consider how a vertical building meets its urban context, balancing podium, tower proportions and landscaped public space.',materials:['Physical massing','Stone','Landscape']},
 {title:'Spatial development',label:'SPATIAL DEVELOPMENT',text:'Explore the structural core, perimeter columns, solid floor plates and vertical organization of the tower.',materials:['Concrete slabs','Columns','Interior cores']},
 {title:'Material & facade design',label:'MATERIAL & FACADE DESIGN',text:'Explore the relationship between reflective curtain walls, articulated stone surfaces, bronze fins and planted terraces.',materials:['Stone','Reflective glazing','Timber','Aluminium']},
 {title:'Technical coordination',label:'TECHNICAL COORDINATION',text:'Separate floor plates, facade systems and building services to understand their spatial relationships.',materials:['Concrete','Ductwork','Pipework','Facade systems']},
 {title:'Architectural experience',label:'ARCHITECTURAL EXPERIENCE',text:'Experience a resolved tower with detailed glazing, furnished interiors, green terraces, a roof garden and an urban arrival.',materials:['Stone','Glazing','Bronze','Landscape']}
 ];
 const base=new URL('./',new URL(lab.querySelector('[data-study-poster]').getAttribute('src'),document.baseURI));
 const buttons=[...lab.querySelectorAll('[data-design-step]')],range=lab.querySelector('[data-design-range]'),counter=lab.querySelector('[data-design-counter]'),title=lab.querySelector('[data-design-title]'),desc=lab.querySelector('[data-design-text]'),label=lab.querySelector('[data-study-view-label]'),materials=lab.querySelector('[data-study-materials]'),poster=lab.querySelector('[data-study-poster]'),host=lab.querySelector('[data-study-canvas]'),viewer=lab.querySelector('[data-material-viewer]'),launch=lab.querySelector('[data-study-launch]'),loading=lab.querySelector('[data-study-loading]'),status=lab.querySelector('[data-study-status]'),explode=lab.querySelector('[data-study-explode]'),explodeWrap=lab.querySelector('[data-study-explode-wrap]'),finish=lab.querySelector('[data-study-finish]'),light=lab.querySelector('[data-study-light]'),expand=lab.querySelector('[data-study-expand]');
 const picker=lab.querySelector("[data-study-stage-picker]");let index=0,study=null,pending=false;
 function setStage(n){index=Math.max(0,Math.min(4,Number(n)));const d=stages[index];buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===index)));range.value=index;picker.value=index;counter.textContent=String(index+1).padStart(2,'0')+' / 05';title.textContent=d.title;desc.textContent=d.text;label.textContent=String(index+1).padStart(2,'0')+' / '+d.label;materials.replaceChildren(...d.materials.map(t=>{const s=document.createElement('span');s.textContent=t;return s}));const nextPoster=new URL('stage-0'+(index+1)+'.webp',base).href;if(poster.src!==nextPoster)poster.src=nextPoster;poster.alt=d.title+' — rendered architectural material study';explodeWrap.hidden=index!==3;lab.querySelector('[data-stage-real]').hidden=index!==4;study?.setStage(index);if(study)study.resetCamera()}
 function enableControls(on){for(const e of lab.querySelectorAll('[data-study-orbit],[data-study-zoom],[data-study-reset],[data-study-finish],[data-study-light],[data-study-explode]'))e.disabled=!on}
 async function init(){if(study||pending)return;pending=true;launch.hidden=true;loading.hidden=false;status.textContent='Loading 3D material study…';
 try{const {createStudy}=await import(new URL('model.js',base).href);host.hidden=false;study=createStudy(host);lab.towerStudy=study;study.setStage(index);study.setFinish(finish.value);study.setLight(light.value);study.setExplode(Number(explode.value)/100);study.resetCamera();poster.hidden=true;enableControls(true);status.textContent='Drag to orbit, pinch or scroll to zoom, or play the cinematic camera sequence.';lab.dataset.studyReady='true';study.canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();try{study.dispose()}catch{}study=null;lab.towerStudy=null;host.hidden=true;poster.hidden=false;enableControls(false);launch.hidden=false;lab.dataset.studyReady='false';status.textContent='3D is unavailable. Explore the rendered stages instead.'},{once:true})}
 catch{try{study?.dispose()}catch{}study=null;lab.towerStudy=null;host.replaceChildren();host.hidden=true;poster.hidden=false;enableControls(false);launch.hidden=false;status.textContent='Interactive 3D is unavailable on this device. All five rendered stages remain available.';lab.dataset.studyReady='false'}
 finally{loading.hidden=true;pending=false}}
 buttons.forEach((b,j)=>b.addEventListener('click',()=>setStage(j)));range.addEventListener('input',()=>setStage(range.value));picker.addEventListener('change',()=>setStage(picker.value));lab.querySelector('.v20-steps').addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home','End'].includes(e.key))return;e.preventDefault();setStage(e.key==='Home'?0:e.key==='End'?4:index+(['ArrowRight','ArrowDown'].includes(e.key)?1:-1));buttons[index].focus()});
 launch.addEventListener('click',init);lab.querySelectorAll('[data-study-orbit]').forEach(b=>b.addEventListener('click',()=>study?.rotate(Number(b.dataset.studyOrbit)*Math.PI/10)));lab.querySelectorAll('[data-study-zoom]').forEach(b=>b.addEventListener('click',()=>study?.zoom(b.dataset.studyZoom==='in'?.83:1/.83)));lab.querySelector('[data-study-reset]').addEventListener('click',()=>study?.resetCamera());finish.addEventListener('change',()=>study?.setFinish(finish.value));light.addEventListener('change',()=>study?.setLight(light.value));explode.addEventListener('input',()=>study?.setExplode(Number(explode.value)/100));
 function expanded(){const on=document.fullscreenElement===viewer||viewer.classList.contains('v20-expanded');expand.setAttribute('aria-pressed',String(on));expand.textContent=on?'Close view ×':'Expand view ↗'}
 async function toggle(){if(document.fullscreenElement===viewer){await document.exitFullscreen();return}if(viewer.classList.contains('v20-expanded')){viewer.classList.remove('v20-expanded');expanded();return}try{if(viewer.requestFullscreen){await viewer.requestFullscreen();expanded();return}}catch{}viewer.classList.add('v20-expanded');expanded()}
 expand.addEventListener('click',toggle);document.addEventListener('fullscreenchange',expanded);document.addEventListener('keydown',e=>{if(e.key==='Escape'&&viewer.classList.contains('v20-expanded')){viewer.classList.remove('v20-expanded');expanded();expand.focus()}});
 setStage(4);
 // Live WebGL is explicitly activated so the page never traps ordinary scrolling or loads heavy assets before the visitor chooses it.
})();

(()=>{'use strict';const a=document.querySelector('.atlas-v21');if(a){const b=a.querySelector('[data-v21-africa]');b?.addEventListener('click',()=>{a.querySelector('[data-map-view="africa"]')?.click();a.querySelector('[data-atlas-camera-reset]')?.click()})}const panel=document.querySelector('[data-innovation-feature]');if(!panel)return;const records=JSON.parse(document.querySelector('#v21-innovation-images').textContent);const im=panel.querySelector('img'),title=panel.querySelector('[data-innovation-project]'),detail=panel.querySelector('[data-innovation-detail]'),buttons=[...panel.querySelectorAll('[data-innovation-image]')];for(const button of buttons)button.addEventListener('click',()=>{const r=records[button.dataset.innovationImage];if(!r)return;im.src=r.src;im.alt=r.alt;im.width=r.width;im.height=r.height;title.textContent=r.title;detail.textContent=r.label;buttons.forEach(b=>b.setAttribute('aria-pressed',String(b===button)))})})();
(()=>{'use strict';const lab=document.querySelector('.tower-v22');if(!lab)return;const btn=lab.querySelector('[data-tower-cinema]'),launch=lab.querySelector('[data-study-launch]'),status=lab.querySelector('[data-study-status]');let requested=false,observer=null;
function sync(){const on=!!lab.towerStudy?.isPlaying();btn.setAttribute('aria-pressed',String(on));btn.textContent=on?'Ⅱ Pause cinematic orbit':'▶ Play cinematic orbit'}
function watch(){observer?.disconnect();const canvas=lab.towerStudy?.canvas;if(canvas){observer=new MutationObserver(sync);observer.observe(canvas,{attributes:true,attributeFilter:['data-playing']});}}
function play(){if(!lab.towerStudy)return;watch();lab.towerStudy.play();sync();status.textContent='Cinematic camera sequence. Pause or drag the model to resume manual exploration.'}
new MutationObserver(()=>{if(lab.dataset.studyReady==='true'){watch();if(requested){requested=false;play()}}else if(lab.dataset.studyReady==='false'){requested=false;sync()}}).observe(lab,{attributes:true,attributeFilter:['data-study-ready']});
btn.addEventListener('click',()=>{if(lab.towerStudy){if(lab.towerStudy.isPlaying())lab.towerStudy.pause();else play();sync()}else{requested=true;launch.click()}});
lab.querySelectorAll('[data-design-step],[data-study-stage-picker],[data-design-range],[data-study-reset]').forEach(e=>{for(const evt of ['click','input','change'])e.addEventListener(evt,()=>{lab.towerStudy?.pause();sync()})});
})();
(()=>{'use strict';
const root=document.querySelector('[data-geographical-index]');if(!root)return;
const panels=[...root.querySelectorAll('[data-country-panel]')],choices=[...root.querySelectorAll('[data-country-select]')],regions=[...root.querySelectorAll('[data-region-filter]')],city=root.querySelector('[data-atlas-locality]'),query=root.querySelector('input[data-atlas-search]'),precision=root.querySelector('[data-atlas-precision]'),unlocated=root.querySelector('[data-atlas-unlocated-panel]'),status=root.querySelector('[data-regional-status]');
const params=new URLSearchParams(location.search),codes=new Set(panels.map(p=>p.dataset.countryPanel)),cities=new Set([...city.options].map(o=>o.value));
let selected=codes.has(params.get('country'))?params.get('country'):'',region='',locality=cities.has(params.get('city'))?params.get('city'):'';
if(locality)selected=city.querySelector('option[value="'+CSS.escape(locality)+'"]').dataset.country;
if(['locality','country','unlocated'].includes(params.get('precision')))precision.value=params.get('precision');
const norm=t=>(t||'').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
function render(){let groups=0,records=0,countries=0,extra=0;const words=norm(query.value).split(/\s+/).filter(Boolean),kind=precision.value,match=e=>words.every(w=>norm(e.dataset.atlasSearch).includes(w));
for(const p of panels){let count=0;const eligible=(!selected||p.dataset.countryPanel===selected)&&(!region||p.dataset.region===region)&&kind!=='unlocated';
for(const card of p.querySelectorAll('[data-atlas-group]')){const keys=card.dataset.atlasLocalities.split(' ').filter(Boolean);const ok=eligible&&(!locality||keys.includes(locality))&&(kind!=='locality'||keys.length>0)&&(kind!=='country'||!keys.length)&&match(card);card.hidden=!ok;if(ok){count++;groups++;records+=Number(card.dataset.atlasRecordCount)}}p.hidden=!count;if(count)countries++}
for(const card of unlocated.querySelectorAll('[data-atlas-unlocated]')){const ok=!selected&&!region&&!locality&&(!kind||kind==='unlocated')&&match(card);card.hidden=!ok;if(ok)extra++}unlocated.hidden=!extra;
choices.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.countrySelect===selected)));regions.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.regionFilter===region)));city.value=locality;
status.textContent=countries+' countries · '+groups+' portfolio references ('+records+' entries) · '+extra+' additional works'+(!groups&&!extra?' · No matching projects.':'');
}
choices.forEach(b=>b.addEventListener('click',()=>{selected=b.dataset.countrySelect;region='';locality='';precision.value='';render()}));
regions.forEach(b=>b.addEventListener('click',()=>{region=b.dataset.regionFilter;selected='';locality='';precision.value='';render()}));
city.addEventListener('change',()=>{locality=city.value;selected=locality?city.selectedOptions[0].dataset.country:'';region='';precision.value='';render()});
query.addEventListener('input',render);precision.addEventListener('change',()=>{if(precision.value==='unlocated'){selected='';region='';locality=''}render()});
root.querySelector('[data-atlas-clear]').addEventListener('click',()=>{selected=region=locality='';query.value=precision.value='';render();history.replaceState(null,'',location.pathname)});
render();
})();
// Mobile navigation and the opening architectural sequence.
(() => {
  const phone = matchMedia('(max-width:760px)');
  const root = document.documentElement;
  const bar = document.querySelector('.topbar');
  const menu = bar?.querySelector('.menu');
  const nav = bar?.querySelector('#navigation');
  if (!nav || !menu) return;
  const base = new URL('.', bar.querySelector('.logo').href);
  const motion = bar.querySelector('.motion-toggle');
  const reduced = () => root.classList.contains('reduced-motion');
  const section = document.querySelector('#chapter-01.hero');
  const aside = document.querySelector('.chapter-nav');
  const path = href => new URL(href).pathname.replace(/index\.html$/, '');
  const links = [...nav.querySelectorAll('a')];
  links.forEach((link, i) => {
    link.style.setProperty('--order', i);
    if (path(link.href) === path(location.href)) link.setAttribute('aria-current', 'page');
  });
  const atlas = document.createElement('a');
  atlas.className = 'phone-atlas';
  atlas.href = new URL('atlas/index.html', base);
  atlas.innerHTML = 'Regional atlas <span aria-hidden="true">↗</span>';
  nav.append(atlas);
  // Load a single editorial background only while the small-screen menu is open.
  const backdrop = document.createElement('div');
  backdrop.className = 'menu-backdrop';
  backdrop.setAttribute('aria-hidden','true');
  nav.prepend(backdrop);
  const scenes = ['practice-film','service-projects/marigat-01','studio-hero',
                  'services-model','service-projects/university-03','studio-hero'];
  let request = 0;
  function preview(scene) {
    const id = ++request;
    const photo = new Image();
    photo.alt = '';
    photo.src = new URL('assets/'+scene+'.webp',base);
    if (backdrop.lastChild?.src === photo.src) return;
    photo.decode().then(()=>{
      if (id !== request || !nav.classList.contains('open')) return;
      backdrop.firstChild?.remove();
      backdrop.append(photo);
    }).catch(()=>{});
  }
  links.forEach((link,i)=>{
    link.addEventListener('focus',()=>preview(scenes[i]));
    link.addEventListener('pointerenter',e=>{
      if (e.pointerType==='mouse' && phone.matches && nav.classList.contains('open')) preview(scenes[i]);
    });
  });
  atlas.addEventListener('focus',()=>preview('service-projects/marigat-01'));

  menu.setAttribute('aria-label','Open menu');
  menu.querySelector('span').setAttribute('aria-hidden','true');
  const blocked = new Set();
  function syncMenu() {
    const open = phone.matches && nav.classList.contains('open');
    root.classList.toggle('phone-open',open);
    menu.firstChild.nodeValue = open ? 'Close ' : 'Menu ';
    menu.setAttribute('aria-label',open ? 'Close menu' : 'Open menu');
    if (open) {
      nav.scrollTop = 0;
      if (aside?.classList.contains('expanded')) aside.querySelector('button').click();
      for (const el of document.body.children) {
        if (el !== bar && !el.contains(bar) && !el.inert && !el.matches('script,style')) {
          el.inert = true;
          blocked.add(el);
        }
      }
      for (const el of bar.querySelectorAll('.logo,.motion-toggle')) el.inert = true;
      links[0].focus({preventScroll:true});
    } else {
      for (const el of blocked) el.inert = false;
      blocked.clear();
      for (const el of bar.querySelectorAll('.logo,.motion-toggle')) el.inert = false;
    }
  }
  new MutationObserver(syncMenu).observe(menu,{attributes:true,attributeFilter:['aria-expanded']});
  document.addEventListener('keydown',e=>{
    if (e.key!=='Tab' || !root.classList.contains('phone-open')) return;
    if (e.shiftKey && document.activeElement===links[0]) {e.preventDefault();menu.focus()}
    if (!e.shiftKey && document.activeElement===menu) {e.preventDefault();links[0].focus()}
  });
  window.addEventListener('pagehide',()=>{if(nav.classList.contains('open')) menu.click()});
  const updateToggle = () => {
    const label = reduced() ? 'Enable motion' : 'Pause motion';
    motion.setAttribute('aria-label',label);
    motion.title = label;
    motion.disabled = matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (motion.disabled) motion.setAttribute('aria-label','Motion disabled by device settings');
  };
  updateToggle();
  matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change', updateToggle);
  // Fade individual cards into view once, without hiding content during loading.
  if ('IntersectionObserver' in window) {
    const entries = new IntersectionObserver(items=>{
      for (const item of items) if (item.isIntersecting) {
        const el=item.target;
        entries.unobserve(el);
        if (phone.matches && !reduced() && item.boundingClientRect.top>innerHeight*.4)
          el.animate([{opacity:.58,transform:'translateY(16px)'},{opacity:1,transform:'none'}],
            {duration:590,easing:'cubic-bezier(.22,.7,.16,1)'});
      }
    });
    document.querySelectorAll('.work-card,.gallery-image,.panel-copy h2,.editorial h2,.switch-info').forEach(el=>entries.observe(el));
  }
  if (!section) {
    new MutationObserver(updateToggle).observe(root,{attributeFilter:['class']});
    return;
  }
  const picker = aside.querySelector('.chapter-menu');
  for (const item of aside.querySelectorAll('.chapter-dots a')) {
    item.dataset.label=item.getAttribute('aria-label').split(': ')[1];
  }
  document.addEventListener('keydown',e=>{
    if (phone.matches && e.key==='Escape' && aside.classList.contains('expanded')) {
      picker.click();
      picker.focus();
    }
  });
  document.addEventListener('pointerdown',e=>{
    if (phone.matches && aside.classList.contains('expanded') && !aside.contains(e.target)) picker.click();
  });
  const media = section.querySelector('.hero-media');
  const first = media.querySelector('img');
  const credit = section.querySelector('.image-credit');
  const slides = [
    [null,'Naivasha','Lakeside residential development'],
    ['university-02','Johana Ngeno University','University façade and glazing'],
    ['marigat-02','Marigat','Poolside terrace in evening light'],
    ['emurua-04','Emurua Dikirr','Affordable housing development']
  ];
  const controls = document.createElement('div');
  controls.className = 'film';
  controls.setAttribute('role','group');
  controls.setAttribute('aria-label','Architectural visualisations');
  section.querySelector('.scrollcue').setAttribute('aria-label','Scroll to the practice');
  const caption = document.createElement('span');
  caption.className = 'film-caption';
  const buttons = slides.map((slide,i)=>{
    const b=document.createElement('button');
    b.type='button';
    b.setAttribute('aria-label','Image '+(i+1)+' of 4, '+slide[1]+', '+slide[2]);
    b.addEventListener('click',()=>show(i));
    controls.append(b);
    return b;
  });
  controls.append(caption);
  credit.after(controls);
  let index=0, generation=0, timer, visible=true, busy=false;
  let current=first;
  const images=[first];
  function load(i) {
    if (!images[i]) {
      const img = new Image();
      img.alt=slides[i][2];
      img.decoding='async';
      img.src=new URL('assets/service-projects/'+slides[i][0]+'.webp',base);
      images[i]=img;
    }
    return images[i];
  }
  function select() {
    buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
    caption.textContent=slides[index][1];
  }
  function schedule() {
    clearTimeout(timer);
    const play=phone.matches && visible && !section.inert && !document.hidden && !reduced() && !root.classList.contains('phone-open');
    section.classList.toggle('playing',play);
    if (!play || busy) return;
    timer=setTimeout(()=>show((index+1)%slides.length,true),7200);
    if (!navigator.connection?.saveData) load((index+1)%slides.length);
  }
  async function show(i,automatic=false) {
    if (!phone.matches || busy) return;
    clearTimeout(timer);
    if (i===index) { generation++; schedule(); return }
    const token=++generation;
    const next=load(i);
    try { await next.decode() } catch {
      if (token===generation) { images[i]=null; schedule() }
      return;
    }
    if (token!==generation) return;
    if (automatic && !section.classList.contains('playing')) {schedule();return}
    busy=true;
    const old=current;
    media.append(next);
    index=i;
    current=next;
    select();
    if (!reduced()) {
      const fade=next.animate([{opacity:0},{opacity:1}], {duration:automatic?1450:560,easing:'ease-in-out'});
      await fade.finished.catch(()=>{});
    }
    if(token!==generation) return;
    old.remove();
    busy=false;
    schedule();
  }
  let start;
  section.addEventListener('touchstart',e=>{
    const t=e.touches[0];
    start=e.touches.length===1 ? [t.clientX,t.clientY] : null;
  },{passive:true});
  section.addEventListener('touchend',e=>{
    if(!start)return;
    const dx=e.changedTouches[0].clientX-start[0],dy=e.changedTouches[0].clientY-start[1];
    start=null;
    if(Math.abs(dx)>42 && Math.abs(dx)>Math.abs(dy)*1.6)
      show((index+(dx<0?1:slides.length-1))%slides.length);
  },{passive:true});
  function layout() {
    if(!phone.matches) {
      generation++;
      busy=false;
      current=first;
      index=0;
      media.replaceChildren(first);
    }
    select();
    schedule();
  }
  new IntersectionObserver(([entry])=>{
    visible=entry.isIntersecting && entry.intersectionRatio>.48;
    schedule();
  },{threshold:[0,.48,.5]}).observe(section);
  new MutationObserver(()=>{updateToggle();schedule()}).observe(root,{attributeFilter:['class']});
  new MutationObserver(schedule).observe(section,{attributeFilter:['inert']});
  phone.addEventListener('change',layout);
  document.addEventListener('visibilitychange',schedule);
  layout();
})();

// Move the glass and its light at different depths, independent of the copy.
{
  const hero = document.querySelector('.practice-sunset');
  if (hero && 'IntersectionObserver' in window) {
    const depth = hero.querySelector('.practice-depth');
    const motion = matchMedia('(prefers-reduced-motion: reduce)');
    const root = document.documentElement;
    let visible = false, active = false, frame = 0, pointer = null;
    function paint() {
      frame = 0;
      const r = hero.getBoundingClientRect();
      const x = pointer ? (pointer.clientX - r.left) / r.width - .5 : 0;
      const y = pointer ? (pointer.clientY - r.top) / r.height - .5 : 0;
      const scroll = Math.max(0, Math.min(1, -r.top / r.height));
      depth.style.setProperty('--depth-x', (-x * 1.55).toFixed(3) + '%');
      depth.style.setProperty('--depth-y', (scroll * 1.5 - y * .7).toFixed(3) + '%');
      depth.style.setProperty('--glint-x', (x * 4).toFixed(3) + '%');
      depth.style.setProperty('--glint-y', (y * 2 - scroll * 4).toFixed(3) + '%');
    }
    function schedule() {
      if (!frame) frame = requestAnimationFrame(paint);
    }
    function track(e) {
      pointer = e.type === 'pointermove' && e.pointerType === 'mouse' ? e : null;
      schedule();
    }
    function update() {
      const enabled = visible && !document.hidden && !motion.matches && !root.classList.contains('reduced-motion');
      if (enabled === active) return;
      active = enabled;
      hero.classList.toggle('sunset-active', active);
      if (active) {
        hero.addEventListener('pointermove', track);
        hero.addEventListener('pointerleave', track);
        window.addEventListener('scroll', schedule, {passive:true});
        window.addEventListener('resize', schedule);
        schedule();
      } else {
        hero.removeEventListener('pointermove', track);
        hero.removeEventListener('pointerleave', track);
        window.removeEventListener('scroll', schedule);
        window.removeEventListener('resize', schedule);
        cancelAnimationFrame(frame);
        frame = 0;
        pointer = null;
      }
    }
    new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; update(); }).observe(hero);
    new MutationObserver(update).observe(root,{attributes:true,attributeFilter:['class']});
    motion.addEventListener('change',update);
    document.addEventListener('visibilitychange',update);
  }
}
