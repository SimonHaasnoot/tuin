import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RGBELoader} from 'three/addons/loaders/RGBELoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {GTAOPass} from 'three/addons/postprocessing/GTAOPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';

const $=s=>document.querySelector(s);
const V=new URL(import.meta.url).search;          // versie uit index.html, tegen oude bestanden in de browser
const A='assets/',raak=matchMedia('(pointer:coarse)').matches,param=new URLSearchParams(location.search);
let licht=param.has('licht')||raak;           // lichte weergave voor telefoons (of ?licht)
document.body.classList.toggle('raak',raak);

// ---------------------------------------------------------------- basis
const doek=$('#beeld');
let rend;
const geen3D=async v=>(await import('./geen3d.js'+V)).geen3D(v);
for(const [i,o] of [{antialias:true,powerPreference:'high-performance'},{antialias:true},{antialias:false,powerPreference:'low-power'}].entries())   // eerst mooi, dan steeds zuiniger
  try{rend=new THREE.WebGLRenderer({canvas:doek,...o});if(i)licht=true;break}catch(e){console.warn('3D poging',i+1,e.message)}
if(!rend){await geen3D(false);throw new Error('geen WebGL')}
let kwijt;doek.addEventListener('webglcontextlost',()=>{kwijt=setTimeout(()=>geen3D(true),5000)});doek.addEventListener('webglcontextrestored',()=>{clearTimeout(kwijt);rend.shadowMap.needsUpdate=true;vies()});
rend.toneMapping=THREE.AgXToneMapping;rend.shadowMap.enabled=true;rend.shadowMap.type=THREE.PCFSoftShadowMap;rend.shadowMap.autoUpdate=false;
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(60,1,.06,400);
scene.fog=new THREE.Fog(0xb9c0c6,70,320);
const sleep=new OrbitControls(cam,doek);
Object.assign(sleep,{enableDamping:true,dampingFactor:.12,maxPolarAngle:Math.PI*.497,minDistance:1.2,maxDistance:55,screenSpacePanning:false,zoomToCursor:true});

// zelfde zon als in het Blender-model
const ZON=new THREE.Vector3(-.5545,.742,-.3768),zon=new THREE.DirectionalLight(new THREE.Color().setRGB(1,.95,.86),4.8);zon.target.position.set(5.4,0,-14);zon.position.copy(zon.target.position).addScaledVector(ZON,45);scene.add(zon,zon.target);
zon.castShadow=true;zon.shadow.mapSize.setScalar(licht?2048:4096);Object.assign(zon.shadow.camera,{left:-17,right:17,top:17,bottom:-17,near:5,far:90});zon.shadow.bias=-.0004;zon.shadow.normalBias=.03;zon.shadow.radius=1.6;
const uAvond={value:0};

// ---------------------------------------------------------------- texturen en materialen
const tl=new THREE.TextureLoader(),tex={};
const T=(n,kleur=true)=>tex[n]??=(()=>{const t=tl.load(A+'tex/'+n+(n==='gaas'?'.png':'.webp')+V,vies);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=licht?4:8;if(kleur)t.colorSpace=THREE.SRGBColorSpace;return t})();
const RUIS=`varying vec3 vWp;
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float ruis(vec3 p){return vn(p)*.55+vn(p*2.1)*.28+vn(p*4.3)*.17;}`;
// zachte kleurvariatie in wereldcoordinaten, zoals in het Blender-model; blad houdt zijn gladde normalen
function verrijk(m,o){
  m.onBeforeCompile=s=>{
    s.uniforms.uAvond=uAvond;
    const bak=`#ifdef BAK\nattribute vec4 _dag;attribute vec4 _avond;varying vec3 vBak;uniform float uAvond;\n#endif\n`;
    s.vertexShader='varying vec3 vWp;\n'+bak+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
      #ifdef BAK
      vBak=mix(_dag.rgb*_dag.rgb,_avond.rgb*_avond.rgb,uAvond)*2.;
      #endif`).replace('#include <project_vertex>',`#include <project_vertex>
      vec4 wq=vec4(transformed,1.);
      #ifdef USE_INSTANCING
      wq=instanceMatrix*wq;
      #endif
      vWp=(modelMatrix*wq).xyz;`);
    s.fragmentShader='#ifdef BAK\nvarying vec3 vBak;\n#endif\n'+RUIS+'\n'+s.fragmentShader;
    // omgevingslicht uit Blender in plaats van de gelijkmatige lucht; spiegeling dooft mee in donkere hoeken
    s.fragmentShader=s.fragmentShader.replace('#include <lights_fragment_maps>',THREE.ShaderChunk.lights_fragment_maps
      .replace('iblIrradiance += getIBLIrradiance( geometryNormal );',`#ifdef BAK
        ${o.blad?'iblIrradiance+=vBak*PI*(.86+.2*geometryNormal.y);':'{float a=dot(getIBLIrradiance(normal),vec3(.33)),b=dot(getIBLIrradiance(nonPerturbedNormal),vec3(.33));iblIrradiance+=vBak*PI*clamp(a/max(b,1e-4),.6,1.5);}'}
        #else
        iblIrradiance+=getIBLIrradiance(geometryNormal);
        #endif`)
      .replace('radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );',`radiance+=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness);
        #ifdef BAK
        radiance*=clamp(dot(vBak,vec3(.33))*PI/max(dot(getIBLIrradiance((viewMatrix*vec4(0.,1.,0.,0.)).xyz),vec3(.33))*.8,1e-4),.05,1.);
        #endif`));
    if(o.blad)s.fragmentShader=s.fragmentShader.replace('#include <lights_physical_pars_fragment>',THREE.ShaderChunk.lights_physical_pars_fragment
      .replace('float dotNL = saturate( dot( geometryNormal, directLight.direction ) );',`float dl=dot(geometryNormal,directLight.direction);float dotNL=saturate(dl*.55+.35);
        float door=pow(saturate(dot(-geometryViewDir,directLight.direction)*.5+.5),4.);`)
      .replace('vec3 irradiance = dotNL * directLight.color;','vec3 irradiance=dotNL*directLight.color;reflectedLight.directDiffuse+=directLight.color*material.diffuseColor*vec3(1.25,1.3,.55)*(.03+.17*door);').replace('reflectedLight.directSpecular += irradiance * BRDF_GGX(','reflectedLight.directSpecular+=saturate(dl)*directLight.color*BRDF_GGX('));
    if(o.ruis)s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
      {float n=smoothstep(.25,.75,ruis(vWp*${o.ruis[0].toFixed(3)}));${o.naar?`diffuseColor.rgb=mix(diffuseColor.rgb,vec3(${o.naar.map(x=>x.toFixed(4))}),n);`:`diffuseColor.rgb*=mix(${o.ruis[1].toFixed(3)},${o.ruis[2].toFixed(3)},n);`}}`);
    if(o.dof)s.fragmentShader=s.fragmentShader.replace('#include <aomap_fragment>','#include <aomap_fragment>\nreflectedLight.indirectSpecular*=.12;reflectedLight.directSpecular*=.25;');
    if(o.blad)s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>',THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0','1.0'));
  };
  m.customProgramCacheKey=()=>JSON.stringify(o)+(m.defines?.BAK?'b':'');return m;
}
const kleur=(a,k=1)=>new THREE.Color().setRGB(a[0]*k,a[1]*k,a[2]*k);
const NOR={brick_col:'brick_n',paver_col:'paver_n',tegel_col:'tegel_n',wood_col:'wood_n'},NS={brick_col:1.3,paver_col:1.2,tegel_col:.6,wood_col:.5};
const VAR={Baksteen:[.6,.88,1.15],Rollaag:[.6,.88,1.15],'Klinkers waalformaat':[.7,.95,1.4],'Terrastegel beige 80x80':[.5,.92,1.04],'Dakpan antraciet':[2.2,.72,1.28],Zand:[.12,.6,1.2],'Klinkers oprit':[.5,.85,1.12],'Klinkers weg':[.5,.85,1.12],Flagstone:[2.2,.74,1.18],Aarde:[.8,.8,1.12],Bodem:[.5,.8,1.15]};
const mats={},gloei=[],BLAD={Klimop:'klimopblad',Boomblad:'blad',Struik:'blad',Haagblad:'blad','Haagblad strak':'blad','Haagblad rood':'blad',Hosta:'blad',Groente:'blad',Tomatenblad:'blad','Kruid grijs':'blad','Kruid donker':'blad'};
function materiaal(n,d={}){
  if(mats[n])return mats[n];
  const S=o=>new THREE.MeshStandardMaterial({side:THREE.DoubleSide,...o});let m;
  if(n.startsWith('W ')&&n!=='W gaas'){const k=n==='W split'?'grind':n.slice(2);m=verrijk(S({map:T(k+'_c'),normalMap:T(k+'_n',false),roughness:.95,color:n==='W split'?kleur([2.05,1.68,1.2]):kleur([1,1,1],k==='grind'?1.1:1)}),{dof:1,ruis:k==='grind'?[.9,.86,1.1]:[.45,.72,1.3]});m.normalScale.setScalar(k==='grind'?.9:.55)}
  else if(n==='W gaas')m=S({map:T('gaas'),transparent:true,depthWrite:false,roughness:.5});
  else if(n==='Glas'||n==='Lichtstraatglas')m=S({color:0x10181a,transparent:true,opacity:.12,roughness:.02,metalness:0,envMapIntensity:1.3,depthWrite:false});
  else if(n==='Glas boven')m=S({color:0x141c22,transparent:true,opacity:.6,roughness:.02,envMapIntensity:1.4,depthWrite:false});
  else if(n==='Vlam')m=new THREE.MeshBasicMaterial({color:kleur([2.4,.75,.12]),transparent:true,opacity:.8,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide});
  else if(n==='Cortenstaal')m=verrijk(S({color:kleur([.107,.027,.0116]),roughness:.85}),{ruis:[7,1,1],naar:[.434,.122,.037]});
  else if(n==='Flagstone'||n==='Steenwand')m=verrijk(S({vertexColors:true,roughness:.75}),{ruis:VAR.Flagstone});
  else if(d.leaf)m=verrijk(S({vertexColors:true,roughness:.7,color:kleur(BLAD[n]?[1.15,1.2,1.05]:[1,1.03,.92]),...(BLAD[n]?{map:T(BLAD[n]),alphaTest:.4}:{})}),{blad:1,dof:1,ruis:[1.1,.66,1.3]});
  else if(d.map){const t=d.tint||[1,1,1];m=S({map:T(d.map),normalMap:T(NOR[d.map]||d.map.replace('_diff','_n'),false),color:kleur(t),roughness:Math.max(d.rough||.8,d.map==='wood_col'?.7:.8)});m.normalScale.setScalar(NS[d.map]||.8);if(VAR[n])verrijk(m,{ruis:VAR[n]});else if(d.map==='wood_col')verrijk(m,{ruis:[1.6,.88,1.12]})}
  else{m=S({color:kleur(d.color||[.5,.5,.5]),roughness:d.rough??.6,metalness:d.metal||0});if(VAR[n])verrijk(m,{ruis:VAR[n]})}
  if(!m.isMeshBasicMaterial&&!m.transparent&&n!=='gras-spriet'){if(!Object.hasOwn(m,'onBeforeCompile'))verrijk(m,{});m.defines={...m.defines,BAK:''}}
  if(n==='gras-spriet')m.defines={...m.defines,BAK:''};
  if(d.emit){m.emissive=kleur(d.emit);m.userData.nacht=!!d.nacht;gloei.push(m)}
  m.name=n;return mats[n]=m;
}

// ---------------------------------------------------------------- lucht
const pm=new THREE.PMREMGenerator(rend),lucht={};
async function haalLucht(w){
  if(lucht[w])return lucht[w];
  const [h,b]=await Promise.all([new RGBELoader().loadAsync(A+`lucht_${w}.hdr${V}`),tl.loadAsync(A+`lucht_${w}.webp${V}`)]);
  h.mapping=b.mapping=THREE.EquirectangularReflectionMapping;b.colorSpace=THREE.SRGBColorSpace;
  const env=pm.fromEquirectangular(h).texture;h.dispose();return lucht[w]={env,b};
}

// ---------------------------------------------------------------- willekeur, gras en boompjes
const zaad=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
function pol(r,n,spreid,h,b,c0,c1){
  const p=[],nn=[],c=[];
  for(let i=0;i<n;i++){const a=r()*6.283,q=r()*spreid,x=Math.cos(a)*q,z=Math.sin(a)*q,e=r()*6.283,dx=Math.cos(e)*b,dz=Math.sin(e)*b,l=h*(.55+r()*.6),s=l*(.25+r()*.55),f=r()*6.283,k=r();
    p.push(x-dx,0,z-dz,x+dx,0,z+dz,x+Math.cos(f)*s,l,z+Math.sin(f)*s);nn.push(0,1,0,0,1,0,Math.cos(f)*.35,.94,Math.sin(f)*.35);
    const t=c0.map((v,j)=>v+(c1[j]-v)*k);c.push(...t.map(v=>v*.42),...t.map(v=>v*.42),...t.map(v=>v*1.15))}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nn,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));return g;
}
const GRAS={'W gras':[330,16,.05,.085,.0024,[.03,.085,.011],[.165,.30,.05]],'W gazon':[900,14,.03,.032,.0016,[.03,.102,.012],[.15,.30,.042]],'W sedum':[520,14,.04,.045,.0035,[.089,.15,.03],[.3,.27,.065]]};
function gras(mesh,naam){
  const [dicht,n,sp,h,b,c0,c1]=GRAS[naam],r=zaad(7),g=mesh.geometry,P=g.attributes.position,LD=g.attributes._dag,LA=g.attributes._avond,I=g.index,v=[new THREE.Vector3,new THREE.Vector3,new THREE.Vector3],opp=[],tri=[];let som=0;
  mesh.updateWorldMatrix(true,false);
  for(let i=0;i<I.count;i+=3){const q=[0,1,2].map(k=>new THREE.Vector3().fromBufferAttribute(P,I.getX(i+k)).applyMatrix4(mesh.matrixWorld));
    const mx=(q[0].x+q[1].x+q[2].x)/3,mz=-(q[0].z+q[1].z+q[2].z)/3;if(mx<-1||mx>10.9||mz<2||mz>24)continue;
    const a=v[0].subVectors(q[1],q[0]).cross(v[1].subVectors(q[2],q[0])).length()/2;if(a<1e-6)continue;som+=a;opp.push(som);q.i=I.getX(i);tri.push(q)}
  if(!som)return;
  const N=Math.min(licht?9000:42000,Math.round(som*dicht*(licht?.4:1))),soort=3,per=Math.ceil(N/soort),M=new THREE.Matrix4,Q=new THREE.Quaternion,E=new THREE.Euler,S=new THREE.Vector3,W=new THREE.Vector3,uit=new THREE.Group;
  const m=materiaal('gras-spriet',{leaf:1});
  for(let s=0;s<soort;s++){const im=new THREE.InstancedMesh(pol(r,n,sp,h,b,c0,c1),m,per),zd=new Uint8Array(per*4),za=new Uint8Array(per*4);
    for(let i=0;i<per;i++){const x=r()*som;let lo=0,hi=opp.length-1;while(lo<hi){const k=lo+hi>>1;opp[k]<x?lo=k+1:hi=k}
      let a=r(),c=r();if(a+c>1){a=1-a;c=1-c}const [p,q,t]=tri[lo];W.copy(p).addScaledVector(v[0].subVectors(q,p),a).addScaledVector(v[1].subVectors(t,p),c);
      const g=.75+.5*Math.sin(W.x*2.1+Math.sin(W.z*1.7)*1.5)*Math.sin(W.z*1.9+1);S.setScalar((.7+r()*.6)*(naam==='W gras'?.75+g*.45:1));E.set((r()-.5)*.3,r()*6.283,(r()-.5)*.3);im.setMatrixAt(i,M.compose(W,Q.setFromEuler(E),S));for(let c=0;c<3;c++){zd[i*4+c]=LD.getComponent(tri[lo].i,c)*255;za[i*4+c]=LA.getComponent(tri[lo].i,c)*255}}
    im.geometry.setAttribute('_dag',new THREE.InstancedBufferAttribute(zd,4,true));im.geometry.setAttribute('_avond',new THREE.InstancedBufferAttribute(za,4,true));
    im.receiveShadow=true;im.userData.geenAO=true;im.computeBoundingSphere();uit.add(im)}
  return uit;
}
const BOOM=[[1.786,2.286],[1.166,1.492],[1.702,2.178],[1.984,2.539],[1.687,2.160]];
function bomen(lijst){
  const g=new THREE.Group,m=materiaal('verre-boom')&&(mats['verre-boom']=new THREE.MeshStandardMaterial({map:T('bomen'),transparent:true,depthWrite:false,side:THREE.DoubleSide,roughness:1,color:0xb0aca6}));
  for(let i=0;i<5;i++){const L=lijst.filter(t=>t[0]===i);if(!L.length)continue;const [w,h]=BOOM[i],p=[],u=[],n=[];
    for(const [x,z] of [[1,0],[0,1]]){const a=[-w/2,0],b=[w/2,0];for(const [k,y] of [[a[0],0],[b[0],0],[b[0],h],[a[0],0],[b[0],h],[a[0],h]]){p.push(k*x,y,k*z);u.push((i+k/w+.5)/5,y/h);n.push(0,1,0)}}
    const q=new THREE.BufferGeometry;q.setAttribute('position',new THREE.Float32BufferAttribute(p,3));q.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));q.setAttribute('normal',new THREE.Float32BufferAttribute(n,3));
    const im=new THREE.InstancedMesh(q,m,L.length),M=new THREE.Matrix4;L.forEach((t,j)=>im.setMatrixAt(j,M.makeRotationY(j*2.4).scale(new THREE.Vector3(t[4],t[4],t[4])).setPosition(t[1],t[2],t[3])));im.userData.geenAO=true;im.computeBoundingSphere();g.add(im)}
  return g;
}

// ---------------------------------------------------------------- versies laden
const lader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const versies=await (await fetch('versies.json'+V)).json(),klaar=new Map();
// gloed van verborgen ledstrips: strook over de grond die de ondergrond oplicht (kleur eronder x (1 + licht)), sterk bij de rand en uitdovend
function ledgloed(lijnen){
  const P=[],K=[],I=[],D=[[.012,.050,9],[.05,.048,7],[.11,.046,3.6],[.20,.044,1.3],[.34,.042,0]];
  for(const L of lijnen){const b=P.length/3;L.forEach(([x,y,z,nx,ny],i)=>{for(const [d,h,s] of D){P.push(x+nx*d,z+h,-(y+ny*d));const e=i===0||i===L.length-1?0:s;K.push(e,e*.66,e*.36)}
    if(i)for(let k=0;k<D.length-1;k++){const p=b+(i-1)*D.length+k,q=p+D.length;I.push(p,q,p+1,p+1,q,q+1)}})}
  const g=new THREE.BufferGeometry;g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('color',new THREE.Float32BufferAttribute(K,3));g.setIndex(I);
  const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({vertexColors:true,transparent:true,depthWrite:false,side:THREE.DoubleSide,fog:false,toneMapped:false,blending:THREE.CustomBlending,blendSrc:THREE.DstColorFactor,blendDst:THREE.OneFactor}));m.renderOrder=5;m.name='ledgloed';return m;
}
let comp=null,gloed=null,nu=null,avond=false,lopen=false,verzoek=0;
async function haal(url,voort){
  const r=await fetch(url);if(!r.ok)throw Error(r.status);const tot=+r.headers.get('content-length')||5e6,l=r.body.getReader(),d=[];let n=0;
  for(;;){const {done,value}=await l.read();if(done)break;d.push(value);n+=value.length;voort(Math.min(1,n/tot))}
  return new Blob(d).arrayBuffer();
}
// eerste keer: schermvullend beeld met balk; daarna blijft de tuin staan en loopt er een streep onder de titel
function voortgang(f,v){if(v){$('#laadtekst').textContent=v.naam+' laden';if(!nu)$('#voorbeeld').src=A+`plek/${v.id}_10.webp${V}`;$('#titel').classList.add('laadt')}$('#balk').style.width=$('#streep').style.width=f*100+'%'}
async function laadVersie(id){
  if(klaar.has(id))return klaar.get(id);
  voortgang(0,versies.find(v=>v.id===id));
  const [buf,meta]=await Promise.all([haal(A+`modellen/${id}.glb${V}`,f=>voortgang(f*.92)),fetch(A+`modellen/${id}.json${V}`).then(r=>r.json())]);
  const g=(await lader.parseAsync(buf,'')).scene,r=zaad(11),extra=[],K=new THREE.Color;
  g.traverse(o=>{if(!o.isMesh)return;
    const n=o.material.name,d=meta.mats[n]||{};o.material=materiaal(n,d);const door=o.material.transparent;
    o.castShadow=!door&&!n.startsWith('W ');o.receiveShadow=!door;o.userData.geenAO=door||!!d.leaf;
    if(o.isInstancedMesh){if(d.leaf)for(let i=0;i<o.count;i++){const k=.82+r()*.36;o.setColorAt(i,K.setRGB(k*(.94+r()*.12),k,k*(.92+r()*.16)))}o.computeBoundingSphere();
      const k=[o.name,o.parent?.name].map(x=>/^I(\d+)$/.exec(x)?.[1]).find(x=>x);if(k!=null){const I=meta.inst[+k];o.geometry=o.geometry.clone();for(const [a,b] of [['_dag','_DAG'],['_avond','_AVOND']]){const q=atob(I[b]),z=new Uint8Array(o.count*4);for(let i=0;i<o.count;i++)for(let c=0;c<3;c++)z[i*4+c]=q.charCodeAt(i*3+c);o.geometry.setAttribute(a,new THREE.InstancedBufferAttribute(z,4,true))}}}
    if(GRAS[n])extra.push([o,n])});
  for(const [o,n] of extra){const x=gras(o,n);if(x)g.add(x)}
  g.add(bomen(meta.trees));
  if(meta.gloed){const m=ledgloed(meta.gloed);m.userData.geenAO=true;g.add(m)}
  const b=atob(meta.walk.data),kaart=new Uint8Array(b.length);for(let i=0;i<b.length;i++)kaart[i]=b.charCodeAt(i);
  meta.walk.kaart=kaart;voortgang(1);
  const v={id,g,meta};klaar.set(id,v);return v;
}
async function zetLicht(){
  const w=avond?'avond':'dag',l=await haalLucht(w);if(w!==(avond?'avond':'dag'))return;
  scene.environment=l.env;scene.background=l.b;scene.backgroundIntensity=avond?.4:2;scene.environmentIntensity=1;uAvond.value=avond?1:0;
  rend.toneMappingExposure=avond?3.6:1.55;scene.fog.color.set(avond?0x232a3a:0xb4c3d2);zon.visible=!avond;for(const m of gloei)m.emissiveIntensity=avond?1.2:m.userData.nacht?0:.5;
  if(gloed)gloed.enabled=avond;for(const m of scene.getObjectsByProperty('name','ledgloed'))m.visible=avond;rend.shadowMap.needsUpdate=true;vies();
}
let recent=[];
async function kies(id,start){
  const mijn=++verzoek;let v;
  try{v=await laadVersie(id)}catch(e){console.error(e);$('#titel').classList.remove('laadt');const m='Laden lukte niet. Ververs de pagina om het opnieuw te proberen.';if(nu)tip(m);else $('#laadtekst').textContent=m;return}
  if(mijn!==verzoek)return;
  if(nu)scene.remove(nu.g);
  nu=v;scene.add(v.g);
  recent=[id,...recent.filter(x=>x!==id)];         // alleen de laatste versies blijven in de videokaart, anders loopt die vol
  for(const x of recent.splice(licht?1:3)){const oud=klaar.get(x);klaar.delete(x);oud?.g.traverse(o=>{if(o.isMesh){o.geometry.dispose();if(o.isInstancedMesh)o.dispose()}})}
  const i=versies.find(x=>x.id===id);$('#naam').textContent=$('#infonaam').textContent=i.naam;$('#onder').textContent=i.onder;$('#tekst').textContent=i.tekst;maakBeelden(i);const n=versies.indexOf(i);$('#vorigeversie').disabled=!n;$('#volgendeversie').disabled=n===versies.length-1;
  $('#maten').replaceChildren(...i.maten.map(([a,b])=>{const d=document.createElement('div'),t=document.createElement('dt'),e=document.createElement('dd');t.textContent=a;e.textContent=b;d.append(t,e);return d}));
  for(const b of $('#versies').children){b.setAttribute('aria-pressed',b.dataset.id===id);if(b.dataset.id===id)b.scrollIntoView({block:'nearest'})}
  maakPlekken();await zetLicht();if(start)naarPlek(plekken()[0],true);else if(lopen)opDeGrond();
  $('#laden').classList.add('weg');$('#titel').classList.remove('laadt');bewaar();vies();
}
const bewaar=()=>history.replaceState(null,'','#'+nu.id+(avond?'-avond':''));

// ---------------------------------------------------------------- standpunten
const GROEP=[['Overzicht',[['10','Overzicht'],['2','Vogelvlucht'],['5','Van boven'],['1','Achterin'],['20','Vanaf appartement']]],
  ['Terras',[['9','Terras'],['23','Parasol'],['21','Naar de straat'],['3','Vanuit de pui'],['18','Woonkamer']]],
  ['Overkapping',[['14','Overkapping'],['24','Zitbank en latten'],['26','Vanaf de bank'],['27','Keuken en steenwand'],['15','Doorgang'],['13','Langs het huis']]],
  ['Tuin',[['12','Vuurplek'],['16','Hangmat'],['22','Moestuin'],['28','Moestuin'],['29','Kippenhok'],['25','Kraan']]],
  ['Rondom',[['17','Poort'],['7','Schuur'],['6','Oprit'],['19','Straatkant']]],
  ['Voortuin',[['32','Voorgevel'],['4','Voortuin'],['30','Containers'],['33','Groene container'],['31','Naar voren']]]];
const PLEK=GROEP.flatMap(g=>g[1]);let groep=0,hier='10';
// bovenste woonlaag van het geplande gebouw, 100 m verderop (7 lagen van 3 m, plek geschat): bij elke versie te vergelijken, met inzoomen
const FLAT={n:'20',t:'Vanaf appartement',c:{pos:[-99.4,19.6,-17],dir:[.9834,-.1809,-.0122]}};
const plekken=()=>PLEK.flatMap(([n,t])=>{if(n==='12'&&!/^v/.test(nu.id)||n==='1'&&/^v[4-6]/.test(nu.id)||n==='4'&&!/^v[3-6]/.test(nu.id))return[];if(n==='20')return[FLAT];const c=nu.meta.cams.find(c=>c.name.startsWith(`Camera ${n} `));return c?[{n,t,c}]:[]});
function maakPlekken(){
  const p=plekken(),in_=g=>p.filter(x=>GROEP[g][1].some(([n])=>n===x.n));if(!in_(groep).length)groep=0;
  $('#groepen').replaceChildren(...GROEP.flatMap(([naam],g)=>{if(!in_(g).length)return[];const b=document.createElement('button');b.textContent=naam;b.setAttribute('aria-pressed',g===groep);b.onclick=()=>{groep=g;strook(true);maakPlekken()};return b}));
  $('#plekken').replaceChildren(...in_(groep).map(x=>{const b=document.createElement('button'),m=document.createElement('img'),s=document.createElement('span');m.alt='';m.loading='lazy';m.onerror=()=>m.remove();m.src=A+`plek/${nu.id}_${x.n}.webp${V}`;s.textContent=x.t;b.append(m,s);b.dataset.n=x.n;if(x.n===hier)b.setAttribute('aria-current','true');b.onclick=()=>naarPlek(x);return b}));
}
function strook(a){document.body.classList.toggle('dicht',!a);$('#strook').setAttribute('aria-expanded',a)}
const merk=n=>{hier=n;for(const b of $('#plekken').children)b.dataset.n===n?b.setAttribute('aria-current','true'):b.removeAttribute('aria-current')};
let vlucht=null,kijker=false;
function ver(a){if(a===kijker)return;kijker=a;cam.near=a?4:.06;sleep.maxDistance=a?135:55;scene.fog.near=a?160:70;maat()}
function naarPlek(p,direct){
  merk(p.n);
  ver(p.n==='20');const hoog=(['10','2','5','6','19','20','30','32'].includes(p.n)||p.c.pos[1]>3.5),pos=new THREE.Vector3(...p.c.pos),dir=new THREE.Vector3(...p.c.dir).normalize();
  if(p.n==='5'){pos.set(5.4,innerWidth<innerHeight?34:25,-15.5);dir.set(0,-1,-.02).normalize()}
  modus(!hoog,true);
  const doel=hoog&&dir.y<-.05?pos.clone().addScaledVector(dir,Math.min(p.n==='20'?120:40,(pos.y-.3)/-dir.y)):pos.clone().addScaledVector(dir,6);
  const q=new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().lookAt(pos,doel,new THREE.Vector3(0,1,0)));
  if(!hoog){voet.x=pos.x;voet.z=pos.z;opDeGrond();pos.set(voet.x,cam.position.y,voet.z);const e=new THREE.Euler().setFromQuaternion(q,'YXZ');gier=e.y;knik=e.x}
  if(direct||matchMedia('(prefers-reduced-motion:reduce)').matches){cam.position.copy(pos);cam.quaternion.copy(q);sleep.target.copy(doel);vlucht=null;vies();return}
  vlucht={t:0,p0:vorig.p.clone(),q0:vorig.q.clone(),p1:pos,q1:q,doel};vies();
}
const vorig={p:new THREE.Vector3,q:new THREE.Quaternion};

// ---------------------------------------------------------------- lopen
let gier=0,knik=0,hoogte=1.65;const voet=new THREE.Vector3(5.5,0,-18.5),toets=new Set,stok={x:0,y:0};
function vak(x,z){const w=nu.meta.walk,i=Math.floor((x-w.x0)/w.cell),j=Math.floor((-z-w.y0)/w.cell);return i<0||j<0||i>=w.nx||j>=w.ny?255:w.kaart[j*w.nx+i]}
function opDeGrond(){
  if(vak(voet.x,voet.z)===255){let b=null,bd=1e9;const w=nu.meta.walk;for(let j=0;j<w.ny;j++)for(let i=0;i<w.nx;i++)if(w.kaart[j*w.nx+i]!==255){const x=w.x0+(i+.5)*w.cell,z=-(w.y0+(j+.5)*w.cell),d=(x-voet.x)**2+(z-voet.z)**2;if(d<bd){bd=d;b=[x,z]}}if(b){voet.x=b[0];voet.z=b[1]}}
  voet.y=(vak(voet.x,voet.z)-100)/100;cam.position.set(voet.x,voet.y+hoogte,voet.z);vies();
}
function modus(l,stil){
  if(l===lopen&&stil)return;if(l)ver(false);lopen=l;document.body.classList.toggle('loop',l);sleep.enabled=!l;toets.clear();stok.x=stok.y=0;
  for(const b of $('#modus').children)b.setAttribute('aria-pressed',(b.dataset.w==='loop')===l);
  if(l&&raak)strook(false);
  if(!stil){vlucht=null;merk('');
    if(l){const e=new THREE.Euler().setFromQuaternion(cam.quaternion,'YXZ');gier=e.y;knik=Math.max(-.35,Math.min(.2,e.x));const d=sleep.target;voet.set(d.x,0,d.z);if(cam.position.y<2.6)voet.set(cam.position.x,0,cam.position.z);opDeGrond()}
    else{const d=cam.getWorldDirection(new THREE.Vector3);sleep.target.copy(cam.position).addScaledVector(d,5);sleep.target.y=Math.max(.1,sleep.target.y)}}
  if(l)tip(raak?'Loop met de knop linksonder en sleep om rond te kijken':'Loop met de pijltjes of WASD en sleep om rond te kijken');vies();
}
let tt;function tip(s){const h=$('#hint');h.textContent=s;h.classList.add('aan');clearTimeout(tt);tt=setTimeout(()=>h.classList.remove('aan'),4500)}
function stap(dt){
  const v=(toets.has('w')||toets.has('arrowup')?1:0)-(toets.has('s')||toets.has('arrowdown')?1:0)-stok.y,z=(toets.has('d')||toets.has('arrowright')?1:0)-(toets.has('a')||toets.has('arrowleft')?1:0)+stok.x;
  const doelY=(vak(voet.x,voet.z)-100)/100;let bezig=Math.abs(doelY-voet.y)>.002;voet.y+=(doelY-voet.y)*Math.min(1,dt*9);
  if(v||z){const l=Math.max(1,Math.hypot(v,z)),s=(toets.has('shift')?3.2:1.7)*dt/l,dx=(-Math.sin(gier)*v+Math.cos(gier)*z)*s,dz=(-Math.cos(gier)*v-Math.sin(gier)*z)*s;
    if(vak(voet.x+dx,voet.z+dz)!==255){voet.x+=dx;voet.z+=dz}else if(vak(voet.x+dx,voet.z)!==255)voet.x+=dx;else if(vak(voet.x,voet.z+dz)!==255)voet.z+=dz;bezig=true}
  cam.position.set(voet.x,voet.y+hoogte,voet.z);cam.quaternion.setFromEuler(new THREE.Euler(knik,gier,0,'YXZ'));return bezig;
}
const LT=['w','a','s','d','arrowup','arrowdown','arrowleft','arrowright','shift'];
addEventListener('keydown',e=>{const k=e.key.toLowerCase();if(!LT.includes(k)||e.ctrlKey||e.metaKey||e.altKey||$('#galerij').open)return;if(k!=='shift'){if(!lopen){if(document.activeElement!==doek&&document.activeElement!==document.body)return;modus(true)}e.preventDefault();vlucht=null}toets.add(k);vies()});
addEventListener('keyup',e=>toets.delete(e.key.toLowerCase()));addEventListener('blur',()=>toets.clear());
let kijk=null;
doek.addEventListener('pointerdown',e=>{doek.focus({preventScroll:true});if(smal())paneel();if(vlucht){vlucht=null}if(lopen&&!kijk){kijk={id:e.pointerId,x:e.clientX,y:e.clientY};doek.setPointerCapture(e.pointerId)}});
doek.addEventListener('pointermove',e=>{if(!kijk||e.pointerId!==kijk.id)return;gier+=(e.clientX-kijk.x)*.0042;knik=Math.max(-1.3,Math.min(1.3,knik+(e.clientY-kijk.y)*.0042));kijk.x=e.clientX;kijk.y=e.clientY;vies()});
for(const n of ['pointerup','pointercancel'])doek.addEventListener(n,e=>{if(kijk?.id===e.pointerId)kijk=null});
const st=$('#stick'),kn=st.firstElementChild;let sid=null;
const sm=e=>{const r=st.getBoundingClientRect();let x=(e.clientX-r.left-r.width/2)/42,y=(e.clientY-r.top-r.height/2)/42;const l=Math.max(1,Math.hypot(x,y));stok.x=x/l;stok.y=y/l;kn.style.transform=`translate(${stok.x*36}px,${stok.y*36}px)`;vies()};
st.addEventListener('pointerdown',e=>{sid=e.pointerId;vlucht=null;st.setPointerCapture(sid);sm(e)});st.addEventListener('pointermove',e=>{if(e.pointerId===sid)sm(e)});
for(const n of ['pointerup','pointercancel'])st.addEventListener(n,()=>{sid=null;stok.x=stok.y=0;kn.style.transform='';vies()});

// ---------------------------------------------------------------- tekenen: alleen als er iets verandert
let ao=null;
if(!licht){
  comp=new EffectComposer(rend,new THREE.WebGLRenderTarget(4,4,{type:THREE.HalfFloatType,samples:4}));comp.addPass(new RenderPass(scene,cam));
  ao=new GTAOPass(scene,cam,4,4);ao.updateGtaoMaterial({radius:.55,distanceExponent:1.4,thickness:1.2,scale:1.25,samples:12});ao.blendIntensity=.6;
  // doorzichtig glas, gaas en los blad horen niet in de schaduwberekening
  ao.overrideVisibility=function(){this.scene.traverse(o=>{this._visibilityCache.set(o,o.visible);if(o.isPoints||o.isLine||o.userData.geenAO)o.visible=false})};
  gloed=new UnrealBloomPass(new THREE.Vector2(256,256),.22,.5,1);gloed.enabled=false;comp.addPass(ao);comp.addPass(gloed);comp.addPass(new OutputPass());
}
let vuil=3,schaal=1,traag=0,snel=0,rustig=0,oud=0,aoBij=!0;
function vies(){vuil=Math.max(vuil,2)}
function maat(){const w=innerWidth,h=innerHeight,pr=Math.min(devicePixelRatio,licht?1.6:1.75)*schaal;rend.setPixelRatio(pr);rend.setSize(w,h,false);if(comp){comp.setPixelRatio(pr);comp.setSize(w,h)}cam.aspect=w/h;cam.fov=kijker?(w<h?14:7.5):w<h?68:w/h>1.5?56:62;cam.updateProjectionMatrix();vies()}
addEventListener('resize',maat);sleep.addEventListener('change',vies);
function lus(t){
  requestAnimationFrame(lus);const dt=Math.min(.1,(t-oud)/1000);oud=t;if(!nu)return;
  let beweegt=false;
  if(vlucht){vlucht.t=Math.min(1,vlucht.t+dt/1.3);const k=vlucht.t<.5?4*vlucht.t**3:1-(-2*vlucht.t+2)**3/2;cam.position.lerpVectors(vlucht.p0,vlucht.p1,k);cam.quaternion.slerpQuaternions(vlucht.q0,vlucht.q1,k);beweegt=true;if(vlucht.t>=1){sleep.target.copy(vlucht.doel);vlucht=null}}
  else if(lopen)beweegt=stap(dt);
  else{sleep.update();if(cam.position.y<.35)cam.position.y=.35;const g=sleep.target;g.x=Math.max(-12,Math.min(20,g.x));g.z=Math.max(-36,Math.min(8,g.z))}
  vorig.p.copy(cam.position);vorig.q.copy(cam.quaternion);
  if(beweegt)vies();if(!vuil){if(rustig>0&&--rustig===0&&(schaal<1||!aoBij)){teken(true)}return}
  vuil--;rustig=8;
  if(dt>.034)traag++;else if(traag)traag-=.5;
  if(traag>10&&!document.hidden){traag=0;if(aoBij&&ao)aoBij=false;else if(schaal>.6){schaal-=.2;maat()}}
  teken(false);
}
function teken(mooi){
  if(!comp)return rend.render(scene,cam);
  ao.enabled=aoBij||mooi;comp.render();
}

// ---------------------------------------------------------------- knoppen
const smal=()=>innerWidth<760,PAN=[['#versiepaneel','#kiesversie'],['#info','#kiesinfo']];
function paneel(open){                              // links de versies, rechts maten en beelden; op een telefoon een tegelijk
  for(const [p,k] of PAN){const a=p===open?$(p).hidden:smal()||!open?false:!$(p).hidden;$(p).hidden=!a;$(k).setAttribute('aria-expanded',a)}
  if(open==='#versiepaneel')$('#versies [aria-pressed=true]')?.scrollIntoView({block:'nearest'});
}
for(const [p,k] of PAN){$(k).onclick=()=>paneel(p);$(p).querySelector('.sluit').onclick=()=>{paneel(p);$(k).focus()}}
addEventListener('keydown',e=>{if(e.key==='Escape'&&!$('#galerij').open)paneel()});
$('#versies').replaceChildren(...versies.map(v=>{const b=document.createElement('button'),m=document.createElement('img'),s=document.createElement('span'),n=document.createElement('b'),o=document.createElement('small');b.dataset.id=v.id;m.alt='';m.loading='lazy';m.src=A+`plek/${v.id}_10.webp${V}`;n.textContent=v.naam;o.textContent=v.onder;s.append(n,o);b.append(m,s);b.setAttribute('aria-pressed','false');b.onclick=()=>{if(smal())paneel();if(nu?.id!==v.id)kies(v.id)};return b}));
const buur=d=>{const v=versies[versies.findIndex(v=>v.id===nu?.id)+d];if(nu&&v)kies(v.id)};
$('#vorigeversie').onclick=()=>buur(-1);$('#volgendeversie').onclick=()=>buur(1);$('#strook').onclick=()=>strook(document.body.classList.contains('dicht'));
if(document.fullscreenEnabled)$('#vol').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();else $('#vol').hidden=true;
function maakBeelden(i){$('#beelden').replaceChildren(...i.beelden.map((n,k)=>{const b=document.createElement('button'),m=document.createElement('img');m.alt='';m.loading='lazy';m.src=A+`beelden/${n}.webp${V}`;b.setAttribute('aria-label',`Beeld ${k+1} van ${i.beelden.length} groot bekijken`);b.append(m);b.onclick=()=>{foto=k;toon(0);gal.showModal()};return b}))}
$('#modus').onclick=e=>{const w=e.target.closest('[data-w]')?.dataset.w;if(w&&nu&&(w==='loop')!==lopen)modus(w==='loop')};
$('#licht').onclick=e=>{const w=e.target.closest('[data-w]')?.dataset.w;if(w&&nu){avond=w==='avond';lichtknop();zetLicht();bewaar()}};
const lichtknop=()=>{for(const b of $('#licht').children)b.setAttribute('aria-pressed',(b.dataset.w==='avond')===avond)};
let foto=0;const gal=$('#galerij'),fl=()=>versies.find(v=>v.id===nu.id).beelden;
const toon=d=>{const l=fl();foto=(foto+d+l.length)%l.length;$('#foto').src=A+`beelden/${l[foto]}.webp${V}`;$('#foto').alt=`Render ${foto+1} van ${versies.find(v=>v.id===nu.id).naam}`;$('#teller').textContent=`${foto+1} van ${l.length}`;$('#vorige').hidden=$('#volgende').hidden=l.length<2};
$('#vorige').onclick=()=>toon(-1);$('#volgende').onclick=()=>toon(1);$('#sluit').onclick=()=>gal.close();
gal.addEventListener('keydown',e=>{if(e.key==='ArrowLeft')toon(-1);if(e.key==='ArrowRight')toon(1)});gal.addEventListener('click',e=>{if(e.target===gal)gal.close()});

const [h,h1]=location.hash.slice(1).split('-'),h0=h==='v4b'?'v4c':h;avond=h1==='avond';lichtknop();
maat();requestAnimationFrame(lus);
await kies(versies.some(v=>v.id===h0)?h0:versies.at(-1).id,true);
if(!lopen)tip(raak?'Sleep om te draaien, knijp om te zoomen':'Sleep om te draaien, scrol om te zoomen, rechtsklik om te schuiven');
window.tuin={cam,scene,rend,kies,naarPlek,plekken,modus,voet,get nu(){return nu},teken,zet:(n)=>naarPlek(plekken().find(p=>p.n===n),true),toets,vak};
