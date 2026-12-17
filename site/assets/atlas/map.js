const host=document.querySelector('[data-globe]');
const resource=file=>new URL(file,import.meta.url);
const site=file=>resource('../../'+file).href;
const json=file=>fetch(resource(file)).then(r=>{if(!r.ok)throw Error(file);return r.json()});
const $=selector=>host.querySelector(selector);
const box=$('.geo-screen'),surface=$('.geo-surface'),ink=$('.geo-ink'),ctx=ink.getContext('2d');
const countries=$('[data-countries]'),towns=$('[data-places]'),readout=$('.geo-readout');
const clamp=(x,min,max)=>Math.max(min,Math.min(max,x)),D=Math.PI/180;
const preference=matchMedia('(prefers-reduced-motion: reduce)');
const quiet=()=>document.documentElement.classList.contains('reduced-motion')||preference.matches;
const wrap=x=>((x+180)%360+360)%360-180;
const initial=[29,2,1,0,0];
let [lon,lat,zoom,bearing,tilt]=initial;
let w,h,ratio,radius,renderSurface,basis,queued,flight,visible=true;
let places=[],records=[],borders=[],hydro=[],districts=[],country,place,chosen,group=[];
const ids=new Map(),labels=new Map(),hits=[];
const option=(s,label,value)=>s.add(new Option(label,value));
const lookup=id=>records.find(p=>p.id===id);
function node(tag,text,cl){
 const el=document.createElement(tag);el.textContent=text;if(cl)el.className=cl;return el;
}
const region={BWA:'Southern Africa',EGY:'Northern Africa',KEN:'Eastern Africa',RWA:'Eastern Africa',TZA:'Eastern Africa',UGA:'Eastern Africa'};
function updateList(){
 towns.length=1;
 for(const p of places.filter(x=>!x.nation&&(!country||x.country===country.country)).sort((a,b)=>a.name.localeCompare(b.name)))
   option(towns,p.name,p.name);
 towns.value=place?.name||'';
 towns.disabled=towns.length===1;
}
function showCard(id){
 chosen=lookup(id)||group[0];
 const index=group.indexOf(chosen);
 if(index<0)return;
 readout.replaceChildren();
 const bar=node('div','','geo-pager');
 const sel=document.createElement('select');
 sel.setAttribute('aria-label','Select portfolio entry');
 for(const p of group)option(sel,p.title,p.id);
 sel.value=chosen.id;
 sel.onchange=()=>{showCard(sel.value);$('.geo-pager select').focus({preventScroll:true})};
 bar.append(node('small',(index+1)+' / '+group.length));
 function step(dir){
  const b=node('button',dir===1?'→':'←');
  b.type='button';b.setAttribute('aria-label',dir===1?'Next project':'Previous project');
  b.onclick=()=>{showCard(group[(index+dir+group.length)%group.length].id);$('.geo-pager button:'+(dir===1?'last-child':'first-of-type')).focus({preventScroll:true})};
  return b;
 }
 if(group.length>1)bar.append(step(-1),sel,step(1));
 else bar.append(node('small','Portfolio record'));
 const card=node('article','','geo-card');
 if(chosen.image){
  const image=new Image();image.alt=chosen.title;image.src=site(chosen.image);card.append(image);
 }
 const local=places.filter(x=>!x.nation && x.ids.includes(id));
 const point=place?.name==='Nairobi' ? local.at(-1) : (place||local.at(-1));
 const area=[...new Set([point?.name,point?.city,point?.constituency && point.constituency+' Constituency',point?.county?point.county+' County':'',country.name].filter(Boolean))].join(' · ');
 card.append(node('small',region[country.country]+' / '+chosen.category),node('h3',chosen.title),node('p',area,'geo-place'));
 if(chosen.description && chosen.description!==chosen.title)card.append(node('p',chosen.description));
 if(chosen.client)card.append(node('p','Client · '+chosen.client));
 if(chosen.status)card.append(node('p',chosen.status,'geo-note'));
 card.append(node('p',point?.precision==='Project site' ? point.source : point ? point.precision+' reference · '+point.source : 'Country reference only · No verified local point','geo-note'));
 const a=node('a','View project ↗');a.href=site(chosen.url);card.append(a);
 readout.append(bar,card);

 if(country && place!==point && point) {
  const b=node('button','Find '+point.name+' ↗','geo-find');b.onclick=()=>select(point,chosen.id);card.append(b);
 }
}
function select(p,id,immediate=false){
 place=p?.nation?null:p;
 country=p&&places.find(x=>x.nation&&x.country===p.country);
 host.classList.toggle('has-place',!!p);
 countries.value=country?.name||'';
 updateList();
 if(!p){
  readout.innerHTML='<div class="geo-counts"><div><strong>06</strong><small>Countries</small></div><div><strong>32</strong><small>Places</small></div><div><strong>97</strong><small>Records</small></div></div>';
  chosen=null;fly(initial,immediate);return;
 }
 group=p.ids.map(lookup).sort((a,b)=>Number(!!b.image)-Number(!!a.image));
 showCard(id||group[0].id);
 const scale=p.nation?({KEN:6,RWA:20,EGY:5,TZA:5,BWA:5,UGA:9})[p.country]:p.county==='Nairobi'?190:32;
 fly([p.x,p.y,scale,0,0],immediate);
}
function stopFlight(){
 cancelAnimationFrame(flight);
 flight=0;
 lastFrame=null;
}
function fly(target,immediate=false){
 stopFlight();
 // Follow the shortest arc even after a full revolution.
 target=[lon+wrap(target[0]-lon),...target.slice(1)];
 const from=[lon,lat,zoom,bearing,tilt],start=performance.now();
 function step(now){
  const t=quiet()||immediate?1:clamp((now-start)/930,0,1);
  const u=t*t*(3-2*t);
  [lon,lat,zoom,bearing,tilt]=target.map((v,i)=>i===2?Math.exp(Math.log(from[i])*(1-u)+Math.log(v)*u):from[i]+(v-from[i])*u);
  lon=wrap(lon);
  flight=t<1?requestAnimationFrame(step):0;
  request();
 }
 step(start);
}
function resize(){
 w=box.clientWidth;h=box.clientHeight;if(!w||!h)return;
 ratio=Math.min(2,devicePixelRatio||1);
 ink.width=Math.round(w*ratio);ink.height=Math.round(h*ratio);
 ctx.setTransform(ratio,0,0,ratio,0,0);
 radius=Math.min(w,h)*.426;
 request();
}
function request(){if(!queued&&visible)queued=requestAnimationFrame(draw)}
function unit(x,y){
 const c=Math.cos(y*D);return [Math.sin(x*D)*c,Math.sin(y*D),Math.cos(x*D)*c];
}
function axes(){
 const a=unit(lon+90,0),b=unit(lon,lat+90),c=unit(lon,lat);
 const cos=Math.cos(bearing),sin=Math.sin(bearing);
 return [...a.map((v,i)=>v*cos+b[i]*sin),...b.map((v,i)=>v*cos-a[i]*sin),...c];
}
function project([a,b,c]){
 const m=basis,z=m[6]*a+m[7]*b+m[8]*c;
 const k=zoom*radius;
 return [w*.5+k*(m[0]*a+m[1]*b+m[2]*c),h*.5-k*((m[3]*a+m[4]*b+m[5]*c)*Math.cos(tilt)-(z-1)*Math.sin(tilt)),z];
}
function line(coords){
 let l=180,t=90,r=-180,b=-90;const points=[];
 for(let i=0;i<coords.length;i+=2){
  const x=coords[i],y=coords[i+1];l=Math.min(l,x);r=Math.max(r,x);b=Math.max(b,y);t=Math.min(t,y);
  points.push(unit(x,y));
 }
 return {l,t,r,b,points};
}
function path(data,fill,stroke,width){
 const range=Math.min(170,260/zoom);
 if(data.t>lat+range||data.b<lat-range)return;
 if(Math.abs(wrap(lon-(data.l+data.r)/2))>range+(data.r-data.l)/2)return;
 ctx.beginPath();let connect=false;
 for(const v of data.points){
  const [x,y,z]=project(v);
  if(z<0){connect=false;continue}
  if(connect)ctx.lineTo(x,y);else ctx.moveTo(x,y);
  connect=true;
 }
 if(fill){ctx.fillStyle=fill;ctx.fill()}
 if(stroke){ctx.lineWidth=width;ctx.strokeStyle=stroke;ctx.stroke()}
}
function paintGeography(){
 // The rim is an orientation scale, independent of project marks.
 if(zoom<1.18 && tilt===0){
  ctx.save();ctx.translate(w/2,h/2);ctx.rotate(bearing);
  ctx.globalAlpha=clamp((1.18-zoom)*5,0,1);
  for(let i=0;i<180;i++){
   ctx.rotate(Math.PI/90);
   const length=i%15===0?15:i%5===0?7:2;
   ctx.strokeStyle=i%5===0?'#ffffff77':'#ffffff3a';
   ctx.beginPath();ctx.moveTo(0,-radius*zoom-2);ctx.lineTo(0,-radius*zoom-2-length);ctx.stroke();
  }
  ctx.restore();
 }
 for(const [code,l] of borders){
  const match=ids.has(code);
  path(l,match?'#ffa05818':null,match?'#ffffffe3':zoom>2?'#ffffff50':'#ffffff26',match?1:.55);
 }
 if(zoom>2.3){
  for(const d of districts)for(const edge of d.edges)path(edge,null,'#ffffff47',.65);
  for(const [lake,l] of hydro)path(l,lake?'#0b1d28':null,lake?'#7192ab88':'#7fcaff70',lake?.65:.85);
 }
}
const fallback=document.createElement('canvas');
let mask;
function software(){
 const size=radius*zoom;
 ctx.save();ctx.beginPath();ctx.arc(w*.5,h*.5,size,0,Math.PI*2);ctx.clip();
 const g=ctx.createRadialGradient(w*.46,h*.39,0,w*.5,h*.5,size);
 g.addColorStop(0,'#0c1013');g.addColorStop(.96,'#040609');g.addColorStop(1,'#45525c');
 ctx.fillStyle=g;ctx.fillRect(0,0,w,h);
 if(mask){
  const step=clamp(330/size,.13,2);
  let area=Math.min(180,150/zoom);
  for(let y=Math.floor(Math.max(-88,lat-area)/step)*step;y<Math.min(88,lat+area);y+=step){
   for(let x=Math.floor((lon-area)/step)*step;x<lon+area;x+=step){
    const i=4*(Math.floor((90-y)*512/180)*1024+Math.floor(((x+540)%360)*1024/360));
    if(mask[i]<110)continue;
    const [px,py,z]=project(unit(x,y));if(z<0||px<0||py<0||px>w||py>h)continue;
    ctx.fillStyle='rgba(240,244,250,'+(.15+.53*z)+')';
    ctx.beginPath();ctx.arc(px,py,.65+z*.9,0,Math.PI*2);ctx.fill();
   }
  }
 }
 ctx.restore();
}
function paintLabels(){
 const used=[],anchors=[],small=w<530;
 hits.length=0;
 const current=place||country;
 const candidates=places.filter(p=>p===current||(p.nation?zoom<10:zoom>1.62));
 candidates.sort((a,b)=>Number(b===current)-Number(a===current)||Number(zoom<3.2)*(b.nation-a.nation)||b.ids.length-a.ids.length);
 const free=(x,y,width,height)=>x>=3&&x+width<w-3&&y>=3&&y+height<h-3&&!used.some(([a,b,c,d])=>x<a+c+5&&x+width>a-5&&y<b+d+9&&y+height>b-9);
 const active=new Set();
 for(const p of candidates){
  const [x,y,z]=project(p.v);
  if(z<.06||x<0||x>w||y<0||y>h)continue;
  const el=labels.get(p);
  const bw=p.width+4,bh=p.height;
  const sel=p===current;
  const close=anchors.find(a=>!a.p.nation&&Math.hypot(x-a.x,y-a.y)<(zoom<2?0:18));
  if(close&&!sel&&!p.nation){close.children.push(p);continue}
  const side=p.name==='Egypt'||p.name==='Kenya'||p.name==='Tanzania'?1:p.nation?-1:x<w/2?-1:1;
  const span=p.nation&&zoom<2?w*.215:small?22:42;
  const rise=p.nation&&zoom<2?({Egypt:-.095,Uganda:-.16,Botswana:.085,Tanzania:.115,Kenya:-.075,Rwanda:.04})[p.name]*h:0;
  let pos;
  for(const offset of [0,-1,1,-2,2,-3,3,-4,4]){
   for(const dir of [side,-side]){
    const lx=clamp(x+dir*span-(dir<0?bw:0),5,w-bw-6);
    const ly=clamp(y+rise-bh/2+offset*(bh+12),4,h-bh-5);
    if(free(lx,ly,bw,bh)&&!(x>=lx-4&&x<lx+bw+4&&y>ly-8&&y<ly+bh+8)){pos=[lx,ly,dir];break}
   }
   if(pos)break;
  }
  if(pos){
   const [lx,ly,dir]=pos;used.push([lx,ly,bw,bh]);
   el.style.left=lx+'px';el.style.top=ly+'px';
   if(el.getAttribute('aria-pressed')!==String(sel))el.setAttribute('aria-pressed',String(sel));active.add(p);
   ctx.beginPath();ctx.moveTo(x,y);
   const end=lx+(dir<0?bw:0);
   ctx.lineTo(end-dir*9,ly+bh/2);ctx.lineTo(end,ly+bh/2);
   ctx.lineWidth=sel?1.3:.83;ctx.strokeStyle=sel?'#ff8229':'#ffffffaf';ctx.stroke();
  }
  used.push([x-5,y-5,10,10]);const a={p,x,y,children:[]};anchors.push(a);hits.push(a);
 }
 for(const [p,el] of labels)if(el.hidden===active.has(p))el.hidden=!active.has(p);
 for(const {x,y,p,children} of anchors){
  const selected=p===current,cluster=children.length>0;
  const rad=selected?5:cluster?4:3;
  ctx.beginPath();ctx.arc(x,y,rad+4,0,7);
  ctx.fillStyle='#0008';ctx.fill();ctx.strokeStyle=selected||cluster?'#ff842e':'#ffffff6a';ctx.lineWidth=1;ctx.stroke();
  ctx.beginPath();ctx.arc(x,y,rad,0,7);ctx.fillStyle=selected||cluster?'#ff842e':'#fff';ctx.fill();
  const b=labels.get(p).querySelector('b');
  const count=new Set([p,...children].flatMap(t=>t.ids)).size;
  const number=cluster?'+'+children.length:String(count);
  if(b.textContent!==number)b.textContent=number;
  const title=cluster?'Zoom to separate '+[p,...children].map(a=>a.name).join(', '):p.name+' · '+count+' portfolio entries';
  if(labels.get(p).title!==title)labels.get(p).title=title;
 }
 if(zoom>4){
  ctx.font='500 10px "Inter Variable",sans-serif';ctx.textAlign='center';
  for(const d of districts){
   const [x,y,z]=project(d.v);const name=d.name.toUpperCase(),width=ctx.measureText(name).width;
   if(z<.5||!free(x-width/2,y-7,width,14)||anchors.some(a=>Math.hypot(x-a.x,y-a.y)<40))continue;
   used.push([x-width/2,y-7,width,14]);ctx.fillStyle='#ddd';ctx.strokeStyle='#111';ctx.lineWidth=3;ctx.strokeText(name,x,y);ctx.fillText(name,x,y);
  }
 }
}
// Share the render queue with gestures and camera flights. Only animate visible pixels.
const spin=node('button','');
spin.type='button';
spin.dataset.do='spin';
$('.geo-tools').prepend(spin);
let paused=false, optIn=false, onScreen=false, lastFrame=null;
const pauseKey='tectonics-globe-paused';
function restorePause(){
 try{paused=sessionStorage.getItem(pauseKey)==='1'}catch{}
 syncSpin();
}
function running(){return !paused&&(!quiet()||optIn)}
function syncSpin(){
 const label=running()?'Pause globe rotation':'Play globe rotation';
 spin.title=label;
 spin.setAttribute('aria-label',label);
 spin.dataset.playing=String(running());
 lastFrame=null;
 request();
}
spin.onclick=()=>{
 paused=running();
 optIn=!paused&&quiet();
 try{sessionStorage.setItem(pauseKey,paused?'1':'0')}catch{}
 syncSpin();
};
let reduced=quiet();
function motionChanged(){
 if(reduced===quiet())return;
 reduced=quiet();optIn=false;syncSpin();
}
preference.addEventListener('change',motionChanged);
new MutationObserver(motionChanged).observe(document.documentElement,{attributes:true,attributeFilter:['class']});
window.addEventListener('pageshow',restorePause);
document.addEventListener('visibilitychange',syncSpin);
new IntersectionObserver(([entry])=>{
 onScreen=entry.isIntersecting;
 lastFrame=null;
 if(onScreen)request();
}).observe(box);
restorePause();

function draw(now){
 queued=0;if(!w||!h||!places.length||!visible)return;
 if(onScreen&&!document.hidden&&running()&&!flight&&!fingers.size){
  // Two degrees per second at overview, with finer drift at locality scales.
  const dt=lastFrame===null?0:clamp(now-lastFrame,0,250);
  lon=wrap(lon+dt*.002/Math.max(1,zoom*zoom));
  lastFrame=now;
  request();
 }else lastFrame=null;
 basis=axes();ctx.clearRect(0,0,w,h);
 if(renderSurface)renderSurface(w,h,ratio,radius,basis,zoom,tilt);
 else software();
 paintGeography();
 paintLabels();
}

function focusPoint(p){
 const hit=hits.find(x=>x.p===p);
 if(hit?.children.length){
  const next=Math.min(640,Math.max(zoom*3.5,p.county==='Nairobi'?146:16));
  select(p);
  fly([p.x,p.y,next,0,0]);
 } else select(p);
 if(w<650 && !host.classList.contains('full')){
   const top=box.getBoundingClientRect().top;
   window.scrollBy({top:top-85,behavior:quiet()?'instant':'smooth'});
 }
}
const fingers=new Map();
let gap=0;
function pan(dx,dy){
 const k=radius*zoom*D;
 stopFlight();
 lon=wrap(lon-(dx*Math.cos(bearing)+dy*Math.sin(bearing))/k);
 lat=clamp(lat+(dy*Math.cos(bearing)-dx*Math.sin(bearing))/k,-56,55);
 request();
}
function magnify(v){
 stopFlight();zoom=clamp(zoom*v,.8,640);request();
}
box.addEventListener('pointerdown',e=>{
 if(e.target.closest('button'))return;
 stopFlight();box.setPointerCapture(e.pointerId);
 fingers.set(e.pointerId,{x:e.clientX,y:e.clientY,d:0});gap=0;
});
box.addEventListener('pointermove',e=>{
 const a=fingers.get(e.pointerId);if(!a)return;
 const dx=e.clientX-a.x,dy=e.clientY-a.y;
 a.x=e.clientX;a.y=e.clientY;a.d+=Math.abs(dx)+Math.abs(dy);
 if(fingers.size===2){
  const [m,n]=[...fingers.values()];m.d=n.d=100;
  const next=Math.hypot(m.x-n.x,m.y-n.y);
  if(gap)magnify(next/gap);gap=next;
 } else pan(dx,dy);
});
box.addEventListener('pointerup',e=>{
 const a=fingers.get(e.pointerId);
 if(a&&a.d<7){
  const r=box.getBoundingClientRect();
  const marker=hits.find(v=>Math.hypot(v.x+r.left-a.x,v.y+r.top-a.y)<16);
  if(marker)focusPoint(marker.p);
 }
 fingers.delete(e.pointerId);request();
});
box.addEventListener('pointercancel',e=>{fingers.delete(e.pointerId);request()});
box.addEventListener('wheel',e=>{
 if(!host.classList.contains('full')&&!e.shiftKey&&document.activeElement!==box)return;
 e.preventDefault();magnify(Math.exp(-e.deltaY*.002));
},{passive:false});
box.addEventListener('keydown',e=>{
 const dx={ArrowRight:-40,ArrowLeft:40},dy={ArrowUp:40,ArrowDown:-40};
 if(e.key in dx||e.key in dy){e.preventDefault();pan(dx[e.key]||0,dy[e.key]||0)}
 if(e.key==='+'||e.key==='=')magnify(1.7);
 if(e.key==='-')magnify(1/1.7);
});
let anchor=0;
function expand(){
 const open=host.classList.toggle('full');
 const button=$('[data-do=expand]');
 button.setAttribute('aria-expanded',String(open));button.setAttribute('aria-label',open?'Close expanded map':'Expand map');
 button.textContent=open?'×':'⛶';
 if(open){anchor=scrollY;host.scrollTop=0}
 else window.scrollTo({top:anchor,behavior:'instant'});
 requestAnimationFrame(resize);
}
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&host.classList.contains('full'))expand();
 if(e.key==='Tab'&&host.classList.contains('full')){
  const list=[...host.querySelectorAll('a,button,select,summary,[tabindex]')].filter(n=>n.offsetWidth&&!n.disabled);
  if(e.shiftKey&&document.activeElement===list[0]){e.preventDefault();list.at(-1).focus()}
  if(!e.shiftKey&&document.activeElement===list.at(-1)){e.preventDefault();list[0].focus()}
 }
});
$('.geo-tools').addEventListener('click',e=>{
 const action=e.target.closest('button')?.dataset.do;
 if(action==='home')select(null);
 if(action==='expand')expand();
 if(action==='in'||action==='out')fly([lon,lat,clamp(zoom*(action==='in'?2:.5),.8,640),bearing,tilt]);
 if(action==='rotate')fly([lon,lat,zoom,bearing+Math.PI/6,tilt]);
 if(action==='tilt')fly([lon,lat,Math.max(zoom,2.2),bearing,tilt>.7?0:tilt+.38]);
});
function measure(){
 const list=[...labels.values()];list.forEach(el=>{el.hidden=false;el.style.visibility='hidden'});
 for(const [p,el] of labels){p.width=el.offsetWidth;p.height=el.offsetHeight}
 for(const el of list){el.hidden=true;el.style.visibility=''}
 resize();
}
async function start(){
 const [points,catalogue]=await Promise.all([json('places.json'),json('../../portfolio.json')]);
 records=catalogue.records;
 places=points;
 for(const p of places){
  p.v=unit(p.x,p.y);p.nation=p.precision==='Country';
  if(p.nation)ids.set(p.country,p);
  const el=node('button',p.name);el.type='button';el.append(node('b',String(p.ids.length)));
  el.onclick=()=>focusPoint(p);el.hidden=true;
  $('.geo-labels').append(el);labels.set(p,el);
 }
 for(const p of [...ids.values()].sort((a,b)=>a.name.localeCompare(b.name)))option(countries,p.name,p.name);
 countries.onchange=()=>select(places.find(p=>p.nation&&p.name===countries.value));
 towns.onchange=()=>select(places.find(p=>!p.nation&&p.name===towns.value)||country);
 const id=new URL(location.href).searchParams.get('project');
 const target=places.filter(p=>p.ids.includes(id)).at(-1);
 select(target,id,true);
 measure();
 document.fonts.ready.then(measure);
 new ResizeObserver(measure).observe(box);
 const im=new Image();im.onload=()=>{
  fallback.width=1024;fallback.height=512;
  const f=fallback.getContext('2d');f.drawImage(im,0,0,1024,512);
  mask=f.getImageData(0,0,1024,512).data;request();
 };im.src=resource('earth.webp');
 import('./relief.js').then(m=>m.createRelief(surface,request)).then(fn=>{renderSurface=fn;request()}).catch(()=>{surface.hidden=true;request()});
 surface.addEventListener('webglcontextlost',()=>{renderSurface=null;surface.hidden=true;request()});
 const later=(file,apply)=>json(file).then(data=>{apply(data);request()}).catch(()=>{});
 later('borders.json',a=>borders=a.map(([iso,coords])=>[iso,line(coords)]));
 later('hydro.json',a=>hydro=a.map(([lake,coords])=>[lake,line(coords)]));
 for(const key of ids.keys())later(key+'.json',a=>{
  for(const [,name,xy,rings] of a)districts.push({name,v:unit(...xy),edges:rings.map(line)});
 });
}
let started=false;
new IntersectionObserver(([entry])=>{
 visible=entry.isIntersecting;
 if(!visible)return;
 if(!started){
  started=true;start().catch(()=>{readout.textContent='The globe is unavailable. Browse the geographical index below.'});
 }else request();
},{rootMargin:'450px'}).observe(host);
