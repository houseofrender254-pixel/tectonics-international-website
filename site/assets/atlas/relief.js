// A camera-centred tessellation keeps elevation detail near the viewer at any zoom.
import * as T from '../design-study/vendor/three.module.js';
const vertex = `
uniform mat3 basis;
uniform float zoom,slant;
uniform vec2 scaleXY;
uniform sampler2D world,continental,regional,detail;
uniform vec2 ready;
varying vec3 normalView;
varying vec3 worldPosition;
varying vec3 land;
varying vec3 elevation;
varying float edge;
vec3 sampleTile(sampler2D tex,vec2 uv,vec3 prev,float available){
 if(available<0.5 || min(uv.x,uv.y)<0.0 || max(uv.x,uv.y)>1.0)return prev;
 vec2 fade=smoothstep(vec2(0.),vec2(.018),min(uv,1.-uv));
 return mix(prev,texture2D(tex,uv).rgb,fade.x*fade.y);
}
void main(){
 vec2 xy=position.xy*min(vec2(1.02),vec2(1.08,1.85)/(scaleXY*zoom));
 float rr=dot(xy,xy);
 edge=1.-rr;
 vec3 local=vec3(xy,sqrt(max(0.,edge)));
 vec3 sphere=basis*local;
 float lon=atan(sphere.x,sphere.z);
 float lat=asin(clamp(sphere.y,-.99999,.99999));
 worldPosition=sphere;
 vec2 coordinates=vec2(lon/6.28318530718+.5,.5-lat/3.14159265);
 land=texture2D(world,coordinates).rgb;
 vec2 merc=vec2(coordinates.x,.5-log(tan(.78539816339+.5*lat))/6.28318530718);
 vec3 h=sampleTile(continental,(merc*32.-vec2(13.,11.))/vec2(9.,10.),vec3(0.,.49,.49),1.);
 h=sampleTile(regional,(merc*256.-vec2(149.,123.))/vec2(10.,12.),h,ready.x);
 elevation=sampleTile(detail,(merc*1024.-vec2(611.,508.))/vec2(10.,11.),h,ready.y);
 float height=elevation.r*.016*max(.0,land.r);
 vec3 pt=local*(1.+height/sqrt(zoom));
 normalView=local;
 pt.y=pt.y*cos(slant)-(pt.z-1.)*sin(slant);
 gl_Position=vec4(pt.xy*zoom*scaleXY,-.5*pt.z,1.);
}`;
const fragment = `
uniform float zoom;
uniform sampler2D world,forest;
varying vec3 normalView;
varying vec3 worldPosition;
varying vec3 land,elevation;
varying float edge;
void main(){
 if(edge<0.) discard;
 vec3 n=normalize(normalView);
 vec3 pos=normalize(worldPosition);
 vec2 coordinates=vec2(atan(pos.x,pos.z)/6.28318530718+.5,.5-asin(clamp(pos.y,-1.,1.))/3.14159265);
 vec3 ground=texture2D(world,coordinates).rgb;
 float landMask=smoothstep(.22,.84,ground.r);
 float z=max(n.z,0.);
 float light=.58+.42*dot(n,normalize(vec3(-.56,.68,.48)));
 float amount=smoothstep(1.,6.,zoom);
 float shade=clamp(.54+1.55*(elevation.g-.49)+.54*elevation.r,.1,1.);
 float rim=pow(1.-z,3.);
 float glow=pow(1.-z,12.);
 vec3 water=vec3(.018,.029,.039)*(.8+amount);
 vec3 base=vec3(.065,.076,.085)+vec3(.28,.285,.29)*shade;
 vec2 uv=(coordinates-vec2(.55,.3))/vec2(.075,.4);
 if(min(uv.x,uv.y)>0. && max(uv.x,uv.y)<1.)
    base=mix(base,vec3(.044,.19,.146)*(.6+shade),texture2D(forest,uv).r);
 base+=vec3(.14)*ground.b;
 base*=mix(.31,1.,amount)*light;
 vec2 grid=coordinates*vec2(380.,190.);
 float radius=.153+.125*light+.034*elevation.r;
 float dist=length(fract(grid)-.5);
 float dots=1.-smoothstep(radius-.07,radius+.075,dist);
 vec3 color=mix(water,base,landMask);
 color+=landMask*vec3(1.09,1.12,1.14)*dots*light*(.46+.54*z)*(1.-smoothstep(1.12,3.2,zoom));
 color+=vec3(.052,.065,.078)*rim+vec3(.29,.34,.38)*glow;
 gl_FragColor=vec4(color,1.);
}`;
export async function createRelief(canvas,redraw) {
 const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true,powerPreference:'low-power'});
 const loader=new T.TextureLoader();
 const tex=async name=>{
   const t=await loader.loadAsync(new URL(name+(name==='forest'?'.png':'.webp'),import.meta.url).href);
   t.flipY=false;t.minFilter=T.LinearFilter;t.generateMipmaps=false;
   return t;
 };
 const [world,continental,forest]=await Promise.all([tex('earth'),tex('continent'),tex('forest')]);
 const uniforms={};
 for(const [k,value] of Object.entries({world,continental,forest,regional:continental,detail:continental,
  ready:new T.Vector2(),basis:new T.Matrix3(),scaleXY:new T.Vector2(),zoom:1,slant:0}))uniforms[k]={value};
 const scene=new T.Scene(),camera=new T.Camera();
 const segments=canvas.clientWidth>560?360:244;
 const mesh=new T.Mesh(new T.PlaneGeometry(2,2,segments,segments),
  new T.ShaderMaterial({vertexShader:vertex,fragmentShader:fragment,uniforms,side:T.DoubleSide}));
 mesh.frustumCulled=false;
 scene.add(mesh);
 const pending=new Set();
 function upgrade(key,axis){
   if(pending.has(key))return;
   pending.add(key);
   tex(key).then(t=>{uniforms[key].value=t;uniforms.ready.value[axis]=1;redraw()}).catch(()=>{});
 }
 return (w,h,dpr,r,basis,zoom,tilt)=>{
   const W=Math.round(w*dpr), H=Math.round(h*dpr);
   if(canvas.width!==W||canvas.height!==H)renderer.setSize(W,H,false);
   if(zoom>3)upgrade('regional','x');
   if(zoom>20)upgrade('detail','y');
   uniforms.basis.value.fromArray(basis);
   uniforms.scaleXY.value.set(2*r/w,2*r/h);
   uniforms.zoom.value=zoom;uniforms.slant.value=tilt;
   renderer.render(scene,camera);
 };
}
