import * as THREE from './vendor/three.module.js';
import {OrbitControls} from './vendor/OrbitControls.js';
import {RoomEnvironment} from './vendor/RoomEnvironment.js';

// Original architectural concept: a vertically planted, mixed-use urban tower.
// The reference images inform the architectural language, not an actual project identity.
export function createStudy(host, options={}){
 const scene=new THREE.Scene();
 const dayColor=0xe4e2da, nightColor=0x263745;
 scene.background=new THREE.Color(dayColor);
 const renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:!!options.capture});
 renderer.setPixelRatio(Math.min(devicePixelRatio||1,options.capture?1:1.6));renderer.outputColorSpace=THREE.SRGBColorSpace;
 renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.08;renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;
 host.appendChild(renderer.domElement);const canvas=renderer.domElement;canvas.style.touchAction='none';canvas.setAttribute('aria-label','Interactive planted high-rise architectural concept');
 const camera=new THREE.PerspectiveCamera(34,1,.5,520);const controls=new OrbitControls(camera,canvas);controls.enableDamping=false;controls.minDistance=32;controls.maxDistance=280;controls.minPolarAngle=.23;controls.maxPolarAngle=1.52;
 const room=new RoomEnvironment(),pmrem=new THREE.PMREMGenerator(renderer);const env=pmrem.fromScene(room,.05);scene.environment=env.texture;scene.environmentIntensity=.82;room.dispose?.();pmrem.dispose();
 const hemi=new THREE.HemisphereLight(0xf5f4ec,0x8b8071,1.45);scene.add(hemi);
 const sun=new THREE.DirectionalLight(0xffead3,2.7);sun.position.set(-68,105,44);sun.castShadow=true;sun.target.position.set(0,30,0);sun.shadow.mapSize.set(options.capture?2048:1536,options.capture?2048:1536);Object.assign(sun.shadow.camera,{left:-52,right:52,top:65,bottom:-55,near:5,far:220});sun.shadow.normalBias=.075;sun.shadow.bias=-.00025;scene.add(sun,sun.target);
 const fill=new THREE.DirectionalLight(0xb5d3ed,.48);fill.position.set(60,40,-55);scene.add(fill);
 let stage=4,finish='natural',light='day',explosion=.52,raf=0,playing=false,disposed=false,started=0,orbitCenter=0,orbitRadius=0,orbitHeight=0,visible=true;
 const materials=new Set(),geometries=new Set();
 function rnd(seed){let s=seed>>>0;return()=>((s=(1664525*s+1013904223)>>>0)/4294967296)}
 function surface(rgb,kind,seed){
  const n=512,c=document.createElement('canvas'),b=document.createElement('canvas');c.width=c.height=b.width=b.height=n;
  const cx=c.getContext('2d'),bx=b.getContext('2d'),a=cx.createImageData(n,n),q=bx.createImageData(n,n),r=rnd(seed);
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){
   const i=4*(y*n+x);let v=(r()-.5)*15+3.6*Math.sin(x*.027+y*.019)+2.3*Math.sin(x*.19-y*.077);
   if(kind==='wood')v+=12*Math.sin(x*.15+Math.sin(y*.009)*1.8)+6*Math.sin(x*.48+Math.sin(y*.018));
   for(let k=0;k<3;k++)a.data[i+k]=Math.max(0,Math.min(255,rgb[k]+v));
   q.data[i]=q.data[i+1]=q.data[i+2]=Math.max(0,Math.min(255,128+v*3));a.data[i+3]=q.data[i+3]=255;
  }
  cx.putImageData(a,0,0);bx.putImageData(q,0,0);
  if(kind==='stone'||kind==='paving'){
   const step=kind==='stone'?256:128;cx.strokeStyle=kind==='stone'?'#9c998f':'#8b8a81';cx.lineWidth=1.8;bx.strokeStyle='#555';bx.lineWidth=3;
   for(let y=0;y<n;y+=step){for(const t of [cx,bx]){t.beginPath();t.moveTo(0,y);t.lineTo(n,y);t.stroke();for(let x=step/2*((y/step)%2);x<n;x+=step){t.beginPath();t.moveTo(x,y);t.lineTo(x,y+step);t.stroke()}}}
  }
  const map=new THREE.CanvasTexture(c),bumpMap=new THREE.CanvasTexture(b);map.colorSpace=THREE.SRGBColorSpace;for(const t of [map,bumpMap]){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy())}
  return {map,bumpMap};
 }
 function standard(o){const m=new THREE.MeshStandardMaterial(o);materials.add(m);return m}
 function tex(rgb,kind,roughness,seed,bump=.04){return standard({...surface(rgb,kind,seed),roughness,bumpScale:bump})}
 const stone=tex([185,180,165],'stone',.83,11,.05),concrete=tex([167,166,159],'concrete',.91,21,.033),clay=tex([219,214,200],'concrete',.87,12,.025),paver=tex([169,168,161],'paving',.91,31,.025),timber=tex([151,111,70],'wood',.57,42,.035),soil=tex([95,101,74],'concrete',1,33,.045);
 const frame=standard({color:0x3f4a4d,metalness:.78,roughness:.32}),bronze=standard({color:0x92724f,metalness:.7,roughness:.38}),asphalt=standard({color:0x626966,roughness:.98}),paint=standard({color:0xe7e6da,roughness:.86}),dark=standard({color:0x313b39,roughness:.8}),interior=standard({color:0xd3cbb9,roughness:.86}),chair=standard({color:0x6e7671,roughness:.95}),duct=standard({color:0xbac2bd,metalness:.64,roughness:.38}),pipe=standard({color:0xb97846,metalness:.54,roughness:.44});
 const glazing=new THREE.MeshPhysicalMaterial({color:0x90b4c5,metalness:.12,roughness:.16,transparent:true,opacity:.39,depthWrite:false,clearcoat:.8,clearcoatRoughness:.14,envMapIntensity:1.08});materials.add(glazing);
 const spandrel=standard({color:0x405762,metalness:.42,roughness:.24}),warm=standard({color:0xf0d5b0,emissive:0xf4aa52,emissiveIntensity:.35,roughness:.65}),solar=standard({color:0x263e4f,metalness:.53,roughness:.23});
 const greens=[0x405a35,0x667b43,0x819450,0x4a6e40].map(c=>standard({color:c,roughness:1})),bark=standard({color:0x7c6b54,roughness:1});
 const unitBox=new THREE.BoxGeometry(1,1,1),leafGeo=new THREE.IcosahedronGeometry(1,1),trunkGeo=new THREE.CylinderGeometry(.66,1,1,8),personGeo=new THREE.CapsuleGeometry(.19,.84,3,6),headGeo=new THREE.SphereGeometry(.16,8,6);for(const g of [unitBox,leafGeo,trunkGeo,personGeo,headGeo])geometries.add(g);
 // Instanced solid components grouped by level and material, to keep draw calls modest.
 const buckets=new Map(),dummy=new THREE.Object3D();
 function grp(parent){const g=new THREE.Group();parent.add(g);return g}
 function inst(parent,geo,mat,x,y,z,sx,sy,sz,rot=0,shadow=true){
  let p=buckets.get(parent);if(!p)buckets.set(parent,p=new Map());const k=geo.uuid+'|'+mat.uuid+'|'+shadow;
  let b=p.get(k);if(!b)p.set(k,b={geo,mat,shadow,matrices:[]});
  dummy.position.set(x,y,z);dummy.scale.set(sx,sy,sz);dummy.rotation.set(0,rot,0);dummy.updateMatrix();b.matrices.push(dummy.matrix.clone())
 }
 function box(p,w,h,d,x,y,z,m,shadow=true){inst(p,unitBox,m,x,y,z,w,h,d,0,shadow)}
 function finalize(){for(const [p,bs] of buckets)for(const b of bs.values()){const mesh=new THREE.InstancedMesh(b.geo,b.mat,b.matrices.length);for(let i=0;i<b.matrices.length;i++)mesh.setMatrixAt(i,b.matrices[i]);mesh.castShadow=b.shadow&&!b.mat.transparent;mesh.receiveShadow=true;mesh.instanceMatrix.needsUpdate=true;mesh.computeBoundingSphere();p.add(mesh)}buckets.clear()}
 const site=grp(scene),landscape=grp(site),context=grp(site),massing=grp(scene),structure=grp(scene),facades=grp(scene),services=grp(scene),roof=grp(scene),finished=grp(scene);
 const levels=[],skins=[],systems=[],plants=[],rng=rnd(973);
 function bush(p,x,y,z,r){for(let i=0;i<4;i++){const a=i*2.399;inst(p,leafGeo,greens[i],x+Math.cos(a)*r*.42,y+r*.24,z+Math.sin(a)*r*.42,r*.66,r*.42,r*.64,a)}}
 function tree(p,x,y,z,h){inst(p,trunkGeo,bark,x,y+h*.33,z,.115*h/3,h*.66,.115*h/3);for(let i=0;i<11;i++){const a=i*2.399,rad=h*.22*(.25+rng()*.75);inst(p,leafGeo,greens[i%4],x+Math.cos(a)*rad,y+h*(.57+rng()*.32),z+Math.sin(a)*rad,h*(.15+rng()*.09),h*.18,h*(.14+rng()*.09),a)}}
 function planter(p,x,y,z,w,d){box(p,w,.48,d,x,y+.24,z,stone);box(p,w-.18,.06,d-.18,x,y+.5,z,soil);for(let j=0;j<Math.max(1,Math.floor(w/.9));j++)bush(p,x-w/2+.45+j*.85,y+.54,z,.45+rng()*.20)}
 // Presentation plinth and legible streetscape: streets, paving, urban scale and planted plaza.
 box(site,57,.7,49,0,-.58,0,stone);box(site,56.9,.13,48.9,0,-.99,0,dark);box(site,53,.14,45,0,-.16,0,paver,false);
 box(site,53,.12,6.2,0,-.055,19.3,asphalt,false);box(site,6.4,.12,38,-23.3,-.055,-2.5,asphalt,false);
 for(let x=-23;x<26;x+=4.4)box(site,2.1,.014,.085,x,.015,19.3,paint,false);
 for(let z=-17;z<17;z+=4.3)box(site,.085,.014,2.0,-23.3,.015,z,paint,false);
 box(site,34,.20,25.4,1,.04,-.4,paver,false);box(site,22,.15,8.7,0,.15,13.3,stone,false);
 for(let i=0;i<5;i++)box(site,18,.16,1.05,0,.09+i*.15,16.1-i*1.05,concrete);
 for(const x of [-17,17])for(const z of [-13,-5,4,12]){planter(landscape,x,.19,z,2.6,2.8);tree(landscape,x,.72,z,3.2+rng()*1.7)}
 for(let i=0;i<18;i++){const x=(rng()-.5)*28,z=10.2+rng()*6;inst(landscape,personGeo,dark,x,1.04,z,.72,1,.72,rng()*6);inst(landscape,headGeo,chair,x,1.78,z,1,1,1)}
 // Nearby low contextual buildings are neutral physical volumes, not proposed projects.
 for(const [x,z,w,d,h] of [[-18,-16,5.8,6,10],[17,-17,6,6,13],[21,-7,4.2,8,6]]){box(context,w,h,d,x,h/2,z,clay);box(context,w+.14,.19,d+.14,x,h+.08,z,concrete)}
 const H=3.65,N=16,P=3,top=N*H+.38;
 // Podium is broader, tower tapers into a planted roof. The structure has continuous cores and columns.
 function dims(l){return l<P?{w:22.8,d:16.6}:l>=13?{w:16.9,d:13.9}:{w:18.4,d:14.7}}
 for(let l=0;l<N;l++){
  const y=.38+l*H,{w,d}=dims(l),f=grp(structure),sk=grp(facades),sy=grp(services),pl=grp(finished);
  levels.push(f);skins.push(sk);systems.push(sy);plants.push(pl);
  box(massing,w,H-.05,d,0,y+H/2,0,clay);box(massing,w+.18,.23,d+.18,0,y+.15,0,stone);
  box(f,w,.29,d,0,y+.145,0,concrete);
  // Continuous core and perimeter column grid. Floor plates are solid in every stage.
  box(f,4.4,H-.29,5.5,-3.3,y+.29+(H-.29)/2,-2.6,concrete);
  for(const x of [-w/2+.47,w/2-.47])for(const z of [-d/2+.47,0,d/2-.47])box(f,.48,H-.29,.48,x,y+.29+(H-.29)/2,z,concrete);
  for(const x of [-2.9,2.9])box(f,.37,H-.29,.37,x,y+.29+(H-.29)/2,d/2-.53,concrete);
  box(f,w-.4,.11,.28,0,y+H-.25,0,concrete);
  const terrace=(l===3||l===7||l===11||l===14);
  // Transparent curtain wall, deep metal frames, genuine spandrel thickness and shaded stone core.
  function face(axis,length,cx,cz,omit){
   const count=Math.round(length/1.34),bay=length/count,h=H-.65,cy=y+.42+h/2;
   for(let j=0;j<count;j++){
    const at=-length/2+(j+.5)*bay,xx=cx+(axis==='x'?at:0),zz=cz+(axis==='z'?at:0);
    if(!omit(j,count))box(sk,axis==='x'?bay-.07:.08,h,axis==='x'?.08:bay-.07,xx,cy,zz,glazing,false);
    box(sk,axis==='x'?bay:.19,.35,axis==='x'?.19:bay,xx,y+.24,zz,spandrel);
    box(sk,axis==='x'?bay:.16,.14,axis==='x'?.16:bay,xx,y+H-.11,zz,frame);
    const edge=at-bay/2;box(sk,axis==='x'?.075:.21,H-.23,axis==='x'?.21:.075,cx+(axis==='x'?edge:0),y+H/2,cz+(axis==='z'?edge:0),frame);
    if(axis==='x'&&cz>0&&j%2===0&&!terrace)box(sk,.13,h+.2,.62,xx,cy,zz+.22,bronze);
   }
  }
  face('x',w,0,d/2, (j,n)=>terrace&&j>=n*.18&&j<=n*.52);
  face('x',w,0,-d/2,()=>false);face('z',d,w/2,0,()=>false);
  // The solid stone side is articulated with individual horizontal and vertical panel joints.
  for(let j=0;j<Math.ceil(d/2.45);j++){
   const z=-d/2+(j+.5)*d/Math.ceil(d/2.45);box(sk,.30,H-.08,d/Math.ceil(d/2.45)-.045,-w/2-.035,y+H/2,z,stone)
  }
  // Rear/side vertical planted spine has supported planters at each floor, not unsupported foliage.
  if(l>=P){box(sk,.62,H,1.2,w/2-.46,y+H/2,-d/2+1.0,stone);
   planter(pl,w/2-.25,y+.24,d/2-.6,1.7,1.25);
   for(let j=0;j<6;j++)bush(pl,w/2-.23,y+.7+j*.42,d/2+.04,.36+rng()*.12);
   if(terrace){box(f,5.8,.30,2.45,-2.8,y+.16,d/2+1,concrete);planter(pl,-2.7,y+.32,d/2+1.8,5.4,.58);box(pl,5.6,.9,.08,-2.8,y+.78,d/2+2.17,glazing,false);tree(pl,-4.5,y+.82,d/2+1.42,2.05)}
  }
  // Occupied interior furniture, ceiling lighting and architectural circulation clues.
  for(let j=0;j<5;j++){const x=-w/2+1.6+j*(w-3.2)/4;if(x<-1.1&&x>-5.8)continue;
   for(const z of [d/2-2.05,-d/2+1.8]){box(pl,1.55,.085,.76,x,y+1.12,z,timber);for(const dx of [-.58,.58])box(pl,.07,.78,.07,x+dx,y+.72,z,frame);box(pl,.44,.48,.44,x,y+.69,z+.78,chair);box(pl,.43,.55,.09,x,y+1.03,z+1.0,chair);box(pl,.48,.30,.045,x,y+1.37,z-.19,dark)}
   box(pl,1.75,.07,.11,x,y+H-.25,d/2-1.7,warm,false)
  }
  // Separate physical coordination systems, supported below floor slabs.
  box(sy,w-1.5,.30,.48,0,y+H-.61,-.6,duct);box(sy,.55,.29,d-1.3,3.5,y+H-.61,0,duct);
  for(const z of [-4,0,4])box(sy,w*.45,.23,.26,-w*.21,y+H-.79,z,duct);
  for(const x of [-1.6,2.2])box(sy,.16,.16,d-1.2,x,y+H-.96,0,pipe);
 }
 // Lobby arrival canopy, stepped podium terrace and roof landscape.
 box(finished,15.6,.32,3.1,0,3.7,9.6,stone);for(const x of [-7,7])box(finished,.29,3.55,.29,x,1.91,10.78,frame);
 for(let j=0;j<15;j++)box(finished,.10,.13,2.85,-7+j,3.93,9.6,bronze);
 const podiumY=.38+P*H;
 for(const z of [-7.95,7.95]){planter(finished,0,podiumY+.31,z,15.8,.55);for(const x of [-6.8,6.8])tree(finished,x,podiumY+.82,z,2.4)}
 box(roof,17.2,.30,14.2,0,top+.15,0,concrete);box(roof,16.3,.10,13.3,0,top+.35,0,paver);
 for(const z of [-6.75,6.75]){box(roof,17.0,.85,.19,0,top+.75,z,stone);planter(roof,0,top+.40,z*.83,14.8,1.1)}
 for(const x of [-8.36,8.36])box(roof,.19,.85,13.3,x,top+.75,0,stone);
 for(const [x,z] of [[-5,-4],[5,-4],[-5,4],[5,4],[0,4]])tree(roof,x,top+.98,z,2.3+rng()*.55);
 box(roof,5.2,2.45,3.8,-1.7,top+1.56,-2,stone);box(roof,5.5,.20,4.1,-1.7,top+2.88,-2,concrete);
 for(let x=-2;x<=2;x++)box(roof,1.2,.10,2.15,x*1.35,top+3.01,-2,solar);
 // Presentation background and contact shadows are rendered by the same real 3D scene.
 const ground=grp(scene);box(ground,320,.25,320,0,-1.28,0,standard({color:0xe3e0d7,roughness:1}),false);
 finalize();
 function render(){raf=0;if(!disposed)renderer.render(scene,camera)}
 function request(shadow=false){if(disposed)return;if(shadow)renderer.shadowMap.needsUpdate=true;if(!raf&&!playing)raf=requestAnimationFrame(render)}
 function resetCamera(){
  const ratio=Math.max(.6,host.clientWidth/Math.max(1,host.clientHeight));
  const lift=stage===3?explosion*.95*(N-1):0,center=(top+lift+2)/2;
  const dist=(top+lift+12)/(2*Math.tan(THREE.MathUtils.degToRad(17)))*1.24*Math.max(1,.87/ratio);
  controls.target.set(0,center,0);camera.position.set(-dist*.62,center+dist*.42,dist*.68);controls.update();request()
 }
 function pause(){playing=false;canvas.dataset.playing='false';if(raf){cancelAnimationFrame(raf);raf=0}request()}
 function setStage(n){
  stage=Math.max(0,Math.min(4,Number(n)));canvas.dataset.stage=String(stage);const mass=stage===0,technical=stage===3;
  massing.visible=mass;structure.visible=!mass;facades.visible=stage>=2;services.visible=technical;roof.visible=stage>=2;finished.visible=stage>=2;context.visible=stage===0||stage===4;landscape.visible=stage!==3;
  const gap=technical?explosion*.95:0;
  for(let l=0;l<N;l++){levels[l].position.y=l*gap;skins[l].position.set(technical?explosion*3.3:0,l*gap,technical?explosion*2.7:0);systems[l].position.y=l*gap+gap*.48;plants[l].position.y=l*gap}
  roof.position.y=N*gap;glazing.opacity=technical?.24:stage===2?.32:.39;
  glazing.color.set(finish==='graphite'?0x6f8994:0x90b4c5);stone.color.set(finish==='graphite'?0x929b9b:0xffffff);bronze.color.set(finish==='graphite'?0x7c8588:0x92724f);
  request(true)
 }
 function setExplode(v){explosion=Math.max(0,Math.min(1,Number(v)));setStage(stage)}
 function setFinish(v){finish=v==='graphite'?'graphite':'natural';canvas.dataset.finish=finish;setStage(stage)}
 function setLight(v){light=v==='dusk'?'dusk':'day';const dusk=light==='dusk';canvas.dataset.lighting=light;scene.background.set(dusk?nightColor:dayColor);hemi.color.set(dusk?0x9db7d9:0xf5f4ec);hemi.intensity=dusk?.56:1.45;sun.color.set(dusk?0xffbf8d:0xffead3);sun.intensity=dusk?1.5:2.7;sun.position.set(dusk?-85:-68,dusk?40:105,dusk?65:44);warm.emissiveIntensity=dusk?2.1:.35;renderer.toneMappingExposure=dusk?1.02:1.08;request(true)}
 function rotate(a){pause();const delta=camera.position.clone().sub(controls.target);delta.applyAxisAngle(new THREE.Vector3(0,1,0),a);camera.position.copy(controls.target).add(delta);controls.update();request()}
 function zoom(f){pause();const d=camera.position.clone().sub(controls.target);camera.position.copy(controls.target).add(d.setLength(Math.max(controls.minDistance,Math.min(controls.maxDistance,d.length()*f))));controls.update();request()}
 function animate(t){raf=0;if(disposed||!playing)return;if(!visible){pause();return}if(renderer.shadowMap.needsUpdate)renderer.shadowMap.needsUpdate=true;const elapsed=(t-started)/1000;const phase=2*Math.PI*elapsed/20;const angle=orbitCenter+.70*(1-Math.cos(phase));const r=orbitRadius*(1-.035*(1-Math.cos(phase)));camera.position.set(controls.target.x+Math.sin(angle)*r,controls.target.y+orbitHeight*(1+.04*Math.sin(phase)),controls.target.z+Math.cos(angle)*r);camera.lookAt(controls.target);renderer.render(scene,camera);canvas.dataset.cameraAngle=angle.toFixed(4);raf=requestAnimationFrame(animate)}
 function play(){if(playing||disposed)return false;if(raf)cancelAnimationFrame(raf);const d=camera.position.clone().sub(controls.target);orbitCenter=Math.atan2(d.x,d.z);orbitRadius=Math.hypot(d.x,d.z);orbitHeight=d.y;started=performance.now();playing=true;canvas.dataset.playing='true';raf=requestAnimationFrame(animate);return true}
 function resize(){if(disposed)return;const w=Math.max(2,host.clientWidth),h=Math.max(2,host.clientHeight);renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();request()}
 const ro=new ResizeObserver(resize);ro.observe(host);
 const io=new IntersectionObserver(es=>{visible=es.some(e=>e.isIntersecting);if(!visible&&playing)pause()},{threshold:0});io.observe(host);
 controls.addEventListener('change',()=>request());controls.addEventListener('start',pause);document.addEventListener('visibilitychange',onVisibility);
 function onVisibility(){if(document.hidden)pause()}
 resize();setStage(4);resetCamera();renderer.shadowMap.needsUpdate=true;renderer.render(scene,camera);
 function dispose(){disposed=true;playing=false;cancelAnimationFrame(raf);ro.disconnect();io.disconnect();document.removeEventListener('visibilitychange',onVisibility);controls.dispose();scene.traverse(o=>{if(o.isInstancedMesh)o.dispose()});for(const g of geometries)g.dispose();for(const m of materials){m.map?.dispose();m.bumpMap?.dispose();m.dispose()}env.dispose();renderer.dispose();canvas.remove()}
 return {setStage,setExplode,setFinish,setLight,resetCamera:()=>{pause();resetCamera()},rotate,zoom,play,pause,isPlaying:()=>playing,render:()=>{renderer.shadowMap.needsUpdate=true;renderer.render(scene,camera)},dispose,canvas};
}
