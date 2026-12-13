
/* V1.8 regional atlas: synchronous local SVG, source-driven filters, camera and fallback directory. */
(()=>{'use strict';
document.querySelectorAll('[data-copyright-year]').forEach(e=>e.textContent=String(new Date().getFullYear()));
const root=document.querySelector('[data-regional]');if(!root)return;
const meta=JSON.parse(root.querySelector('#atlas-meta').textContent);
const byCountry=new Map(meta.countries.map(c=>[c.code,c])),byLocality=new Map(meta.localities.map(c=>[c.id,c]));
const wrap=root.querySelector('.rp-map-wrap'),panels=[...root.querySelectorAll('[data-country-panel]')],choices=[...root.querySelectorAll('.rp-country-controls [data-country-select]')],markers=[...root.querySelectorAll('.rp-marker')],filters=[...root.querySelectorAll('[data-region-filter]')],modes=[...root.querySelectorAll('[data-map-view]')],status=root.querySelector('[data-regional-status]');
const cityMarkers=[...root.querySelectorAll('.atlas-locality-marker')],localityInput=root.querySelector('[data-atlas-locality]'),query=root.querySelector('[data-atlas-search]'),precision=root.querySelector('[data-atlas-precision]'),unlocated=root.querySelector('[data-atlas-unlocated-panel]'),unpinned=[...unlocated.querySelectorAll('[data-atlas-unlocated]')];
const title=root.querySelector('[data-atlas-preview-name]'),description=root.querySelector('[data-atlas-preview-text]'),previewImg=root.querySelector('[data-atlas-preview-img]'),previewLink=root.querySelector('[data-atlas-preview-link]');
const byCode=new Map(panels.map(p=>[p.dataset.countryPanel,p]));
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
function focusCountry(code){if(viewMode!=='locality'||!byCountry.has(code))return;const [x,y,w,h]=byCountry.get(code).focus;const bw=Math.max(100,w*1.5,h*1.5*1040/590);const bh=bw*590/1040;camera([x+w/2-bw/2,y+h/2-bh/2,bw,bh])}
function view(mode){viewMode=mode;wrap.dataset.view=mode;modes.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mapView===mode)));camera(cameras[modeKey()]);if(mode==='locality'&&selected)focusCountry(selected)}
function inspect(code,city=''){const c=byCountry.get(code),l=byLocality.get(city);if(!c){title.textContent='Regional overview.';description.textContent='Select a country or named-city reference point to explore its documented portfolio.';previewImg.hidden=true;previewImg.removeAttribute('src');previewLink.href='#regional-directory';return}
title.textContent=l?l.name+' / '+c.name:c.name;
description.textContent=l?l.count+' documented reference groups associated with this named city. Marker denotes the city, not a project site.':c.count+' documented reference groups · '+c.record_count+' source records · '+c.region+'. This is not a count of completed projects.';
if(c.image){previewImg.src=c.image;previewImg.alt='Illustrative image from the '+c.name+' portfolio';previewImg.hidden=false}else{previewImg.hidden=true;previewImg.removeAttribute('src')}
previewLink.href='#rp-country-'+code}
function render(){const words=normalize(query.value).split(/\s+/).filter(Boolean);let shown=0,groupCount=0,recordCount=0,unlocatedCount=0;const kind=precision.value;
const match=e=>words.every(w=>normalize(e.dataset.atlasSearch).includes(w));
for(const p of panels){const eligible=(!region||p.dataset.region===region)&&(!selected||p.dataset.countryPanel===selected)&&kind!=='unlocated';let visible=0;
for(const card of p.querySelectorAll('[data-atlas-group]')){const keys=card.dataset.atlasLocalities.split(' ').filter(Boolean);const ok=eligible&&(!locality||keys.includes(locality))&&(kind!=='locality'||keys.length>0)&&(kind!=='country'||keys.length===0)&&match(card);card.hidden=!ok;if(ok){visible++;groupCount++;recordCount+=Number(card.dataset.atlasRecordCount)}}
p.hidden=!eligible||!visible;if(!p.hidden)shown++}
const includeUnlocated=!selected&&!region&&!locality&&(kind===''||kind==='unlocated');for(const r of unpinned){const ok=includeUnlocated&&match(r);r.hidden=!ok;if(ok)unlocatedCount++}unlocated.hidden=!includeUnlocated||unlocatedCount===0;
choices.forEach(b=>{const code=b.dataset.countrySelect;b.hidden=!!region&&byCode.get(code)?.dataset.region!==region;b.setAttribute('aria-pressed',String(code===selected))});
markers.forEach(a=>{a.classList.toggle('is-selected',a.dataset.countrySelect===selected);a.setAttribute('aria-current',a.dataset.countrySelect===selected?'true':'false')});
root.querySelectorAll('[data-map-country]').forEach(p=>p.classList.toggle('is-selected',p.dataset.mapCountry===selected));
cityMarkers.forEach(a=>{a.toggleAttribute('hidden',!!selected&&a.dataset.localityCountry!==selected||!!region&&byCountry.get(a.dataset.localityCountry)?.region!==region);a.classList.toggle('is-selected',a.dataset.localitySelect===locality)});
filters.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.regionFilter===region)));
localityInput.value=locality;
const prefix=locality?byLocality.get(locality).name+' · ':selected?byCountry.get(selected).name+' · ':'';
status.textContent=prefix+shown+' countries · '+groupCount+' reference groups ('+recordCount+' source records) · '+unlocatedCount+' unlocated records'+(shown+unlocatedCount===0?' · No matching records.':'');
inspect(selected,locality)}
function revealPanel(p){if(!p||p.hidden)return;const h=p.querySelector('h3');h.tabIndex=-1;h.focus({preventScroll:true});p.scrollIntoView({block:'start',behavior:noMotion()?'instant':'smooth'})}
function select(code,scroll=false){if(!byCode.has(code))return;selected=code;locality='';query.value='';precision.value='';if(region&&byCode.get(code).dataset.region!==region)region='';render();if(viewMode==='locality')focusCountry(code);if(scroll)revealPanel(byCode.get(code))}
function selectCity(key,scroll=false){const l=byLocality.get(key);if(!l)return;selected=l.country;locality=l.id;region='';query.value='';precision.value='';view('locality');render();focusCountry(selected);if(scroll)revealPanel(byCode.get(selected))}
for(const b of [...choices,...markers]){b.addEventListener('click',e=>{if(moved)return;e.preventDefault();select(b.dataset.countrySelect,b.matches('.rp-marker'))});if(b.matches('.rp-marker')){b.addEventListener('pointerenter',()=>inspect(b.dataset.countrySelect));b.addEventListener('pointerleave',()=>inspect(selected,locality));b.addEventListener('focus',()=>inspect(b.dataset.countrySelect));b.addEventListener('blur',()=>inspect(selected,locality))}}
for(const p of root.querySelectorAll('[data-map-country]'))p.addEventListener('click',()=>{if(!moved)select(p.dataset.mapCountry,false)});
for(const a of cityMarkers){a.addEventListener('click',e=>{e.preventDefault();if(!moved)selectCity(a.dataset.localitySelect,false)});a.addEventListener('pointerenter',()=>inspect(a.dataset.localityCountry,a.dataset.localitySelect));a.addEventListener('pointerleave',()=>inspect(selected,locality));a.addEventListener('focus',()=>inspect(a.dataset.localityCountry,a.dataset.localitySelect));a.addEventListener('blur',()=>inspect(selected,locality))}
filters.forEach(b=>b.addEventListener('click',()=>{region=b.dataset.regionFilter;selected='';locality='';query.value='';precision.value='';render();fit()}));
modes.forEach(b=>b.addEventListener('click',()=>view(b.dataset.mapView)));
function reset(){selected='';region='';locality='';query.value='';precision.value='';cameras.world=baseBoxes.world.slice();cameras.africa=baseBoxes.africa.slice();view(innerWidth<=760?'africa':'world');render();fit()}
root.querySelector('[data-map-reset]').addEventListener('click',reset);
root.querySelector('[data-atlas-clear]').addEventListener('click',reset);
query.addEventListener('input',()=>{selected='';region='';locality='';render()});
precision.addEventListener('change',()=>{if(precision.value==='unlocated'){selected='';region='';locality=''}render()});
localityInput.addEventListener('change',()=>{if(localityInput.value)selectCity(localityInput.value);else{locality='';render()}});
root.querySelectorAll('[data-atlas-zoom]').forEach(b=>b.addEventListener('click',()=>zoom(b.dataset.atlasZoom==='in'?.72:1/.72)));
root.querySelector('[data-atlas-camera-reset]').addEventListener('click',fit);
const pan=root.querySelector('[data-atlas-pan]');pan.addEventListener('click',()=>{dragEnabled=!dragEnabled;wrap.dataset.drag=String(dragEnabled);pan.setAttribute('aria-pressed',String(dragEnabled));pan.textContent=dragEnabled?'Stop dragging':'Drag map'});
root.querySelectorAll('[data-atlas-direction]').forEach(b=>b.addEventListener('click',()=>{const a=cameras[modeKey()].slice(),d=b.dataset.atlasDirection;if(d==='left')a[0]-=a[2]*.18;if(d==='right')a[0]+=a[2]*.18;if(d==='up')a[1]-=a[3]*.18;if(d==='down')a[1]+=a[3]*.18;camera(a)}));
for(const m of wrap.querySelectorAll('.rp-map')){m.addEventListener('pointerdown',e=>{moved=false;if(!dragEnabled||e.button!==0)return;drag={id:e.pointerId,x:e.clientX,y:e.clientY,box:cameras[modeKey()].slice()}});m.addEventListener('pointermove',e=>{if(!drag||drag.id!==e.pointerId)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(Math.hypot(dx,dy)<5&&!moved)return;moved=true;try{m.setPointerCapture(e.pointerId)}catch{}const ct=m.getScreenCTM(),a=drag.box.slice(),k=ct&&ct.a?1/Math.abs(ct.a):a[2]/m.getBoundingClientRect().width;a[0]-=dx*k;a[1]-=dy*k;camera(a)});const stop=()=>{drag=null;setTimeout(()=>{moved=false},0)};m.addEventListener('pointerup',stop);m.addEventListener('pointercancel',stop);m.addEventListener('click',e=>{if(moved){e.preventDefault();e.stopImmediatePropagation()}},true)}
previewLink.addEventListener('click',e=>{if(selected){e.preventDefault();revealPanel(byCode.get(selected))}});
view(innerWidth<=760?'africa':'world');render();
})();
