
/* V1.9 additional map camera controls, within the existing controller. */
const expand=root.querySelector('[data-v19-fullscreen]'),focusButton=root.querySelector('[data-v19-focus]');
function expansionState(){const active=document.fullscreenElement===wrap||wrap.classList.contains('v19-expanded');expand.setAttribute('aria-pressed',String(active));expand.textContent=active?'Close map ×':'Expand map ↗'}
async function toggleExpand(){if(document.fullscreenElement===wrap){await document.exitFullscreen();return}if(wrap.classList.contains('v19-expanded')){wrap.classList.remove('v19-expanded');expansionState();return}try{if(wrap.requestFullscreen){await wrap.requestFullscreen();expansionState();return}}catch{}wrap.classList.add('v19-expanded');expansionState()}
expand.addEventListener('click',toggleExpand);document.addEventListener('fullscreenchange',expansionState);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&wrap.classList.contains('v19-expanded')){wrap.classList.remove('v19-expanded');expansionState();expand.focus()}});
focusButton.addEventListener('click',()=>{if(locality){const l=byLocality.get(locality);view('locality');const x=(l.longitude+29)/95*1040,y=(40-l.latitude)/78*590;const w=155,h=w*590/1040;camera([x-w/2,y-h/2,w,h])}else if(selected){view('locality');focusCountry(selected)}else{view('africa');fit()}});
for(const m of wrap.querySelectorAll('.rp-map')){
 m.addEventListener('wheel',e=>{if(!e.ctrlKey&&!e.metaKey)return;e.preventDefault();zoom(e.deltaY>0?1.16:.86)},{passive:false});
 let pinch=null;
 m.addEventListener('touchstart',e=>{if(e.touches.length!==2||!dragEnabled)return;drag=null;pinch={distance:Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY),box:cameras[modeKey()].slice()};e.preventDefault()},{passive:false});
 m.addEventListener('touchmove',e=>{if(!pinch||e.touches.length!==2)return;e.preventDefault();const d=Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY);if(d<1)return;const [x,y,w,h]=pinch.box,f=pinch.distance/d,nw=w*f,nh=h*f;camera([x+(w-nw)/2,y+(h-nh)/2,nw,nh])},{passive:false});
 m.addEventListener('touchend',()=>{pinch=null});m.addEventListener('touchcancel',()=>{pinch=null});
}
