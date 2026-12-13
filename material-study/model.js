import * as THREE from './vendor/three.module.js';
import {OrbitControls} from './vendor/OrbitControls.js';
import {RoomEnvironment} from './vendor/RoomEnvironment.js';

/* Original illustrative civic/campus building; not a survey, BIM or a named commission.
 * All coordinates describe a single coherent conceptual building, in arbitrary model units. */
export function createStudy(host, options={}){
 const scene=new THREE.Scene(); scene.background=new THREE.Color(0x343e38);
 const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false,powerPreference:'low-power',preserveDrawingBuffer:!!options.capture});
 renderer.setPixelRatio(Math.min(devicePixelRatio||1,options.capture?1:1.6));
 renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.17;
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;
 host.appendChild(renderer.domElement);renderer.domElement.setAttribute('aria-label','Interactive architectural material study');renderer.domElement.style.touchAction='none';
 const camera=new THREE.PerspectiveCamera(36,1,.2,240);
 const controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=false;controls.enablePan=true;controls.minDistance=29;controls.maxDistance=115;controls.maxPolarAngle=Math.PI*.48;controls.minPolarAngle=.24;controls.target.set(0,4,0);
 let daylight='day',stage=0,explosion=.52,finish='natural',disposed=false,raf=0;
 const room=new RoomEnvironment(),pmrem=new THREE.PMREMGenerator(renderer);const env=pmrem.fromScene(room,.055);scene.environment=env.texture;scene.environmentIntensity=.88;room.dispose?.();pmrem.dispose();
 const ambient=new THREE.HemisphereLight(0xf4f6ff,0x777264,1.85);scene.add(ambient);
 const sun=new THREE.DirectionalLight(0xffedda,3.1);sun.position.set(-32,48,24);sun.castShadow=true;sun.shadow.mapSize.set(options.capture?2048:1024,options.capture?2048:1024);
 Object.assign(sun.shadow.camera,{left:-29,right:29,top:29,bottom:-29,near:1,far:120});sun.shadow.bias=-.00025;sun.shadow.normalBias=.075;sun.shadow.radius=3;scene.add(sun,sun.target);
 const fill=new THREE.DirectionalLight(0xc3d8ef,.42);fill.position.set(25,18,-35);scene.add(fill);
 // Deterministic, original procedural surface maps. Color and bump maps are separate.
 function random(seed){let n=seed>>>0;return ()=>{n=(1664525*n+1013904223)>>>0;return n/4294967296}}
 function texture(kind,seed=1){
  const size=512,c=document.createElement('canvas');c.width=c.height=size;const ctx=c.getContext('2d');const rand=random(seed);
  const palettes={concrete:[187,181,169],stone:[203,195,180],wood:[139,99,61],paving:[151,150,143],ground:[107,121,92],plaster:[225,218,202],metal:[116,118,116]};
  const rgb=palettes[kind]||palettes.stone;
  const img=ctx.createImageData(size,size),bump=document.createElement('canvas');bump.width=bump.height=size;const bx=bump.getContext('2d'),bi=bx.createImageData(size,size);
  for(let y=0;y<size;y++)for(let x=0;x<size;x++){
   const i=(y*size+x)*4;let n=(rand()-.5)*16;
   n+=3*Math.sin(x*.052+y*.07)+4*Math.sin(x*.018-y*.026)+2*Math.cos(y*.17+x*.09);
   if(kind==='wood')n+=11*Math.sin(x*.16+2.2*Math.sin(y*.008)+.48*Math.sin(y*.03))+4*Math.sin(x*.59+y*.008);
   if(kind==='stone')n+=3*Math.sin(y*.36+x*.1);
   for(let j=0;j<3;j++)img.data[i+j]=Math.max(0,Math.min(255,rgb[j]+n));
   img.data[i+3]=255;const g=Math.max(0,Math.min(255,128+n*2));bi.data[i]=bi.data[i+1]=bi.data[i+2]=g;bi.data[i+3]=255;
  }
  ctx.putImageData(img,0,0);bx.putImageData(bi,0,0);
  if(kind==='paving'||kind==='stone'){
   const step=kind==='paving'?128:256;ctx.strokeStyle=kind==='paving'?'#676963':'#a39b8e';ctx.lineWidth=2;bx.strokeStyle='#444444';bx.lineWidth=3;
   for(let y=0;y<size;y+=step){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(size,y);ctx.stroke();bx.beginPath();bx.moveTo(0,y);bx.lineTo(size,y);bx.stroke();for(let x=(y/step%2)*step/2;x<size;x+=step){ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x,y+step);ctx.stroke();bx.beginPath();bx.moveTo(x,y);bx.lineTo(x,y+step);bx.stroke()}}
  }
  const color=new THREE.CanvasTexture(c),relief=new THREE.CanvasTexture(bump);color.colorSpace=THREE.SRGBColorSpace;for(const t of [color,relief]){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy())}
  return {map:color,bumpMap:relief};
 }
 const mat=(kind,extra={})=>new THREE.MeshStandardMaterial({...texture(kind,kind.length*127),roughness:.86,bumpScale:.045,...extra});
 const concrete=mat('concrete',{roughness:.89,bumpScale:.035}),stone=mat('stone',{roughness:.75,bumpScale:.035}),wood=mat('wood',{roughness:.64,bumpScale:.04}),plaster=mat('plaster',{roughness:.92,bumpScale:.015}),paving=mat('paving',{roughness:.91,bumpScale:.02}),soil=mat('ground',{roughness:1,bumpScale:.07});
 const metal=mat('metal',{color:0x5a5d5c,metalness:.78,roughness:.32,bumpScale:.008}),roof=new THREE.MeshStandardMaterial({color:0x646b65,roughness:.94}),inside=new THREE.MeshStandardMaterial({color:0xd2c8b5,roughness:.85});
 const glass=new THREE.MeshPhysicalMaterial({color:0x67818a,metalness:.24,roughness:.16,clearcoat:.75,clearcoatRoughness:.12,envMapIntensity:1.25});
 const innerGlass=new THREE.MeshStandardMaterial({color:0xb4b8a9,metalness:.25,roughness:.36});
 const dark=new THREE.MeshStandardMaterial({color:0x343b38,roughness:.72}),solar=new THREE.MeshPhysicalMaterial({color:0x263e52,metalness:.5,roughness:.26,clearcoat:.8});
 const duct=new THREE.MeshStandardMaterial({color:0xb5bab6,metalness:.72,roughness:.38}),pipeMat=new THREE.MeshStandardMaterial({color:0xb16c3e,metalness:.55,roughness:.38});
 const leaf=[0x536d42,0x73835a,0x3f593b,0x89976a].map(c=>new THREE.MeshStandardMaterial({color:c,roughness:1}));
 const bark=new THREE.MeshStandardMaterial({color:0x75634d,roughness:1});
 const materialSet=new Set([concrete,stone,wood,plaster,paving,soil,metal,roof,inside,glass,innerGlass,dark,solar,duct,pipeMat,...leaf,bark]);
 const geometrySet=new Set();const boxCache=new Map();
 function boxGeo(w,h,d){const k=[w,h,d].join(',');if(!boxCache.has(k)){const g=new THREE.BoxGeometry(w,h,d);boxCache.set(k,g);geometrySet.add(g)}return boxCache.get(k)}
 function solid(parent,w,h,d,x,y,z,m,shadow=true){const o=new THREE.Mesh(boxGeo(w,h,d),m);o.position.set(x,y,z);o.castShadow=shadow;o.receiveShadow=true;parent.add(o);return o}
 function mesh(parent,g,m,x,y,z){geometrySet.add(g);const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;parent.add(o);return o}
 function group(parent){const g=new THREE.Group();parent.add(g);return g}
 const site=group(scene),land=group(site),base=group(site),massing=group(scene),floors=group(scene),skin=group(scene),systems=group(scene),roofParts=group(scene),detail=group(scene);
 const ground=solid(base,56,.75,44,0,-.52,0,stone);solid(base,47,.18,35,0,-.06,0,soil);
 // Planted edges, central paved court and accessible front approach.
 solid(base,30,.10,23,0,.06,0,paving,false);solid(base,10,.14,14,0,.12,5,paving,false);
 solid(base,5.1,.12,11,0,.15,4.8,stone,false);
 for(const side of [-1,1]){
  solid(land,4.4,.18,14,side*4.4,.17,4.7,soil,false);
  solid(land,4.65,.26,.19,side*4.4,.24,-2.3,stone);
  for(const z of [-.8,3.3,8.0]){solid(land,2.4,.18,.55,side*4.4,.53,z,wood);solid(land,2.0,.35,.45,side*4.4,.28,z,concrete)}
 }
 solid(base,16,.14,4,0,.13,15,paving,false);
 for(let i=0;i<4;i++)solid(base,12,.13,.63,0,.095+i*.13,13.9-i*.63,concrete);
 // Three-storey U-shaped courtyard: two parallel wings and a rear connection.
 const wings=[{x:-10.35,z:0,w:8.5,d:21},{x:10.35,z:0,w:8.5,d:21},{x:0,z:-7.35,w:12.2,d:6.3}];
 const H=3.55,levels=3,slab=.30,levelGroups=[],facadeGroups=[],systemGroups=[],massingGroups=[];
 for(const wing of wings){
  const {x,z,w,d}=wing;
  solid(massing,w,levels*H+.32,d,x,(levels*H+.32)/2+.22,z,plaster);
  solid(massing,w+.34,.24,d+.34,x,levels*H+.66,z,stone);
  for(let l=0;l<levels;l++){
   const y=.22+l*H,fg=group(floors),sg=group(skin),mg=group(systems);levelGroups.push({g:fg,l});facadeGroups.push({g:sg,l,x});systemGroups.push({g:mg,l});
   solid(fg,w,slab,d,x,y+slab/2,z,concrete);
   const colsX=[x-w/2+.38,x+w/2-.38],count=Math.max(2,Math.round(d/3.5));
   for(const cx of colsX)for(let j=0;j<=count;j++){const cz=z-d/2+.35+j*(d-.7)/count;solid(fg,.36,H-slab,.36,cx,y+slab+(H-slab)/2,cz,concrete)}
   // Solid core and interior partition, consistent floor positions.
   const coreZ=z-d/2+1.15;solid(fg,w*.27,H-slab,2.1,x,y+slab+(H-slab)/2,coreZ,stone);
   if(d>10){solid(fg,.15,H-slab,d*.52,x,y+slab+(H-slab)/2,z-.5,inside)}
   const ceiling=y+H-.43;
   solid(mg,w-.9,.28,.46,x,ceiling,z,duct);
   solid(mg,.55,.27,d-1,x,ceiling-.27,z,duct);
   for(const dx of [-1.3,1.3]){const pipe=mesh(mg,new THREE.CylinderGeometry(.10,.10,d-1,10),pipeMat,x+dx,ceiling-.56,z);pipe.rotation.x=Math.PI/2;}
   for(let j=0;j<count;j++){const cz=z-d/2+(j+.5)*d/count;solid(mg,w*.37,.22,.25,x-w*.24,ceiling-.27,cz,duct);solid(mg,w*.37,.22,.25,x+w*.24,ceiling-.27,cz,duct)}
   // Curtain-wall panels, deep reveals, physical mullions, sunshade fins.
   function facade(length,dir,centerX,centerZ){
    const n=Math.max(2,Math.round(length/1.68)),bay=length/n,h=H-slab-.36,cy=y+slab+.17+h/2;
    const gx=(v)=>centerX+(dir==='x'?v:0),gz=(v)=>centerZ+(dir==='z'?v:0);
    const paneDepth=dir==='x'?.13:bay-.16,paneWidth=dir==='x'?bay-.16:.13;
    for(let j=0;j<n;j++){
     const at=-length/2+(j+.5)*bay;
     solid(sg,paneWidth,h,paneDepth,gx(at),cy,gz(at),glass);
     // Solid horizontal spandrels and metal glazing frames.
     const trim=dir==='x'? [bay,.13,.23]:[.23,.13,bay];
     solid(sg,...trim,gx(at),y+slab+.15,gz(at),metal);solid(sg,...trim,gx(at),y+H-.15,gz(at),metal);
     const edge=-length/2+j*bay;solid(sg,dir==='x'?.10:.23,h+.26,dir==='x'?.23:.10,gx(edge),cy,gz(edge),metal);
     if(j%2===0){const offset=dir==='x'?(centerZ>z? .18:-.18):(centerX>x?.18:-.18);
      solid(sg,dir==='x'?.16:.58,h+.24,dir==='x'?.58:.16,gx(at)+(dir==='z'?offset:0),cy,gz(at)+(dir==='x'?offset:0),wood)}
    }
    solid(sg,dir==='x'?.12:.24,h+.26,dir==='x'?.24:.12,gx(length/2),cy,gz(length/2),metal);
   }
   if(d>10){const innerLength=d-6.3,innerCenter=z+3.15;if(x<0){facade(d,'z',x-w/2,z);facade(innerLength,'z',x+w/2,innerCenter)}else{facade(innerLength,'z',x-w/2,innerCenter);facade(d,'z',x+w/2,z)}}facade(w,'x',x,z-d/2);facade(w,'x',x,z+d/2);
   // Recessed pale stone end piers.
   for(const sx of [-1,1])for(const sz of [-1,1])solid(sg,.48,H,.48,x+sx*(w/2-.16),y+H/2,z+sz*(d/2-.16),stone);
  }
  const rg=group(roofParts);rg.userData.level=levels;
  const top=.22+H*levels;solid(rg,w,.32,d,x,top+.16,z,concrete);solid(rg,w,.10,d,x,top+.34,z,roof);
  for(const side of [-1,1]){
   solid(rg,.19,.58,d+.32,x+side*(w/2+.10),top+.59,z,stone);
   solid(rg,w+.32,.58,.19,x,top+.59,z+side*(d/2+.1),stone);
  }
  for(let a=-1;a<=1;a++)for(let j=0;j<Math.max(1,Math.floor(d/3));j++){
   const panel=solid(rg,1.55,.07,2.12,x+a*1.78,top+.49,z-d/2+1.8+j*2.65,solar);panel.rotation.x=-.1;
   solid(rg,1.60,.10,.08,x+a*1.78,top+.44,z-d/2+2.7+j*2.65,metal);
  }
 }
 // Courtyard canopy on physical columns, stair and entry detailing.
 for(const side of [-1,1]){solid(detail,.27,3.25,.27,side*3.15,1.84,10.55,metal)}
 solid(detail,7.1,.23,2.6,0,3.48,10.3,stone);
 for(let j=0;j<10;j++)solid(detail,.12,.14,2.44,-3.25+j*.72,3.62,10.3,wood);
 const rand=random(713);
 function tree(x,z,h){
  const g=group(land);g.position.set(x,.17,z);
  const trunk=mesh(g,new THREE.CylinderGeometry(.105,.18,h*.67,9),bark,0,h*.335,0);
  const foliage=new THREE.IcosahedronGeometry(1,2);geometrySet.add(foliage);
  for(let i=0;i<9;i++){const a=i*2.399,rr=i===0?0:h*.22*(.7+rand()*.5);const o=new THREE.Mesh(foliage,leaf[i%leaf.length]);o.position.set(Math.cos(a)*rr,h*.64+rand()*h*.31,Math.sin(a)*rr);o.scale.set(h*.30,h*.24,h*.28);o.rotation.y=a;o.castShadow=true;o.receiveShadow=true;g.add(o)}
 }
 for(const side of [-1,1])for(const z of [-12,-4,5,13])tree(side*19.4,z,3.4+rand()*1.6);
 for(const side of [-1,1])for(const z of [1.1,7.0])tree(side*4.45,z,2.8+rand()*.8);
 // Small physical landscape planting, not abstract linework.
 for(const side of [-1,1])for(let j=0;j<13;j++){const x=side*(4.4+(rand()-.5)*2),z=-1.5+j*.91;const bush=mesh(land,new THREE.IcosahedronGeometry(.37,1),leaf[j%4],x,.43,z);bush.scale.set(1.45,.72,1)}
 function render(){raf=0;if(disposed)return;renderer.render(scene,camera)}
 function request(shadows=false){if(disposed)return;if(shadows)renderer.shadowMap.needsUpdate=true;if(!raf)raf=requestAnimationFrame(render)}
 function resetCamera(){const w=host.clientWidth||900,h=host.clientHeight||580;const ratio=w/h;let factor=ratio<1.3?1.22:1;const extra=stage===3?1.12:1;
  camera.position.set(39*factor*extra,28*factor*extra,44*factor*extra);controls.target.set(0,stage===3?7:4,0);controls.update();request()}
 function setStage(n){
  stage=Math.max(0,Math.min(4,Number(n)));const isMass=stage===0,isSpatial=stage===1,isExploded=stage===3;renderer.domElement.dataset.stage=String(stage);
  massing.visible=isMass;floors.visible=!isMass;skin.visible=stage>=2;systems.visible=isExploded;roofParts.visible=stage>=2;detail.visible=stage===4;land.visible=stage===0||stage===1||stage===4;
  const lift=isExploded?explosion*3.2:0;
  for(const {g,l} of levelGroups)g.position.set(0,l*lift,0);
  for(const {g,l,x} of facadeGroups)g.position.set(isExploded?(x===0?0:Math.sign(x)*explosion*4.5):0,l*lift, isExploded&&x===0?-explosion*3.5:0);
  for(const {g,l} of systemGroups)g.position.set(0,l*lift+lift*.32,0);
  for(const g of roofParts.children)g.position.y=levels*lift;
  // Initial physical model remains softly lit and fully surfaced; never a wireframe.
  glass.color.set(finish==='graphite'?0x53636b:0x67818a);wood.color.set(finish==='graphite'?0x74685c:0xffffff);
  stone.color.set(finish==='graphite'?0xa2a4a0:0xffffff);
  request(true);
 }
 function setExplode(v){explosion=Math.max(0,Math.min(1,Number(v)));setStage(stage)}
 function setFinish(v){finish=v==='graphite'?'graphite':'natural';renderer.domElement.dataset.finish=finish;setStage(stage)}
 function setLight(v){daylight=v==='dusk'?'dusk':'day';const dusk=daylight==='dusk';renderer.domElement.dataset.lighting=daylight;scene.background.set(dusk?0x222b3b:0x343e38);ambient.color.set(dusk?0xaabde1:0xf4f6ff);ambient.intensity=dusk?.87:1.85;sun.color.set(dusk?0xffbf8b:0xffedda);sun.intensity=dusk?1.8:3.1;sun.position.set(dusk?-37:-32,dusk?18:48,dusk?30:24);glass.emissive.set(dusk?0xcaa36f:0x000000);glass.emissiveIntensity=dusk?.18:0;renderer.toneMappingExposure=dusk?1.02:1.17;request(true)}
 function rotate(a){const delta=camera.position.clone().sub(controls.target);delta.applyAxisAngle(new THREE.Vector3(0,1,0),a);camera.position.copy(controls.target).add(delta);controls.update();request()}
 function zoom(f){const d=camera.position.clone().sub(controls.target);const l=Math.max(controls.minDistance,Math.min(controls.maxDistance,d.length()*f));camera.position.copy(controls.target).add(d.setLength(l));controls.update();request()}
 function resize(){if(disposed)return;const w=Math.max(2,host.clientWidth),h=Math.max(2,host.clientHeight);renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();request()}
 const observer=new ResizeObserver(resize);observer.observe(host);controls.addEventListener('change',()=>request());resize();setStage(0);resetCamera();renderer.shadowMap.needsUpdate=true;renderer.render(scene,camera);
 function dispose(){disposed=true;cancelAnimationFrame(raf);observer.disconnect();controls.dispose();for(const g of geometrySet)g.dispose();for(const m of materialSet){for(const k of ['map','bumpMap'])m[k]?.dispose();m.dispose()}env.dispose();renderer.dispose();renderer.domElement.remove()}
 return {setStage,setExplode,setFinish,setLight,resetCamera,rotate,zoom,render:()=>{renderer.shadowMap.needsUpdate=true;renderer.render(scene,camera)},dispose,canvas:renderer.domElement};
}
