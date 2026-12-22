import * as THREE from 'three';
import {EST} from './estaciones.js';
const $=s=>document.querySelector(s), N=EST.length;
const quieto=matchMedia('(prefers-reduced-motion: reduce)').matches;
let cur=0, abierto=-1, conTexto=true, rol=null;

/* ---------- panel ---------- */
function acordeon(e,i){return e.p.map((x,j)=>`<div class="item"><button type="button" class="ab" aria-expanded="false" data-j="${j}"><span>${x[0]}</span></button><div class="cu" hidden>${x[1]}</div></div>`).join('')}
function pintar(){
  const e=EST[cur];
  $('#cont').innerHTML=`<p class="k">${e.k}</p><h1>${e.t}</h1>${e.h}<div class="items">${acordeon(e)}</div>`;
  $('#cont').scrollTop=0; abierto=-1; cablear($('#cont'));
  $('#ant').disabled=cur===0; $('#sig').hidden=cur===N-1; $('#sig').textContent=cur<N-1?'Seguir: '+EST[cur+1].n:'';
  document.querySelectorAll('#ruta button').forEach((b,i)=>{b.classList.toggle('ya',i<cur);b.classList.toggle('es',i===cur);i===cur?b.setAttribute('aria-current','step'):b.removeAttribute('aria-current')});
  $('#donde').textContent=`${cur+1} de ${N} · ${e.n}`;
}
function cablear(r){
  r.querySelectorAll('.ab').forEach(b=>b.onclick=()=>{
    const ab=b.getAttribute('aria-expanded')==='true';
    if(r.id==='cont')r.querySelectorAll('.ab').forEach(o=>{o.setAttribute('aria-expanded','false');o.nextElementSibling.hidden=true});
    b.setAttribute('aria-expanded',String(!ab)); b.nextElementSibling.hidden=ab; abierto=ab?-1:+b.dataset.j;
    if(!ab&&r.id==='cont')$('#cont').scrollTo({top:b.offsetTop-$('#cont').offsetTop-8,behavior:quieto?'auto':'smooth'});
  });
  r.querySelectorAll('.dig button').forEach(b=>b.onclick=()=>{
    const par=+b.dataset.d%2===0; rol=par?'par':'impar';
    r.querySelectorAll('.dig button').forEach(o=>o.setAttribute('aria-pressed',String(o===b)));
    r.querySelector('.rol').innerHTML=par?'<b>Par.</b> Usted defiende a <b>Lucía Sarmiento</b>.':'<b>Impar.</b> Usted defiende al <b>Q.F. Andrés Quizhpi</b>.';
    r.querySelector('.rol').className='rol '+rol;
  });
}
function ir(i){i=Math.max(0,Math.min(N-1,i));if(i===cur)return;const a=cur;cur=i;pintar();viajar(a,i);campana()}
$('#ruta').innerHTML=EST.map((e,i)=>`<button type="button" data-i="${i}" title="${e.n}"><i></i><span>${e.n}</span></button>`).join('');
$('#ruta').onclick=e=>{const b=e.target.closest('button');if(b)ir(+b.dataset.i)};
$('#ant').onclick=()=>ir(cur-1); $('#sig').onclick=()=>ir(cur+1);
addEventListener('keydown',e=>{if(document.body.classList.contains('texto')||e.altKey||e.ctrlKey||e.metaKey)return;if(e.key==='ArrowRight'||e.key==='PageDown'){ir(cur+1);e.preventDefault()}if(e.key==='ArrowLeft'||e.key==='PageUp'){ir(cur-1);e.preventDefault()}});
let z=1;$('#letra').onclick=()=>{z=z>=1.45?1:z+.15;document.documentElement.style.setProperty('--z',z);medir()};
$('#ver').onclick=()=>{conTexto=!conTexto;document.body.classList.toggle('sintexto',!conTexto);$('#ver').textContent=conTexto?'Ocultar texto':'Mostrar texto';medir()};
$('#lectura').innerHTML=EST.map((e,i)=>`<section><p class="k">${i+1} · ${e.k}</p><h2>${e.t}</h2>${e.h}${e.p.map(x=>`<h3>${x[0]}</h3>${x[1]}`).join('')}</section>`).join('');
cablear($('#lectura'));
function modoTexto(on){document.body.classList.toggle('texto',on);$('#modo').textContent=on?'Volver al mundo 3D':'Leer sin 3D'; if(!on)medir()}
$('#modo').onclick=()=>modoTexto(!document.body.classList.contains('texto'));

/* ---------- campana (apagada de inicio) ---------- */
let ac=null,son=false;
$('#son').onclick=()=>{son=!son;$('#son').textContent=son?'Sonido: sí':'Sonido: no';$('#son').setAttribute('aria-pressed',son);if(son){ac=ac||new (window.AudioContext||webkitAudioContext)();ac.resume();campana()}};
function campana(){if(!son||!ac)return;const t=ac.currentTime,f0=[392,440,494,523,587,659,698,784,880][cur];[[1,.16],[2.01,.07],[2.76,.05],[4.1,.02]].forEach(([m,g],i)=>{const o=ac.createOscillator(),v=ac.createGain();o.frequency.value=f0*m/2;v.gain.setValueAtTime(0,t);v.gain.linearRampToValueAtTime(g,t+.012);v.gain.exponentialRampToValueAtTime(.0001,t+3.6-i*.6);o.connect(v).connect(ac.destination);o.start(t);o.stop(t+3.8)})}

/* ---------- mundo ---------- */
let R,escena,cam,viajar=()=>{},medir=()=>{};
pintar();
try{mundo()}catch(err){console.warn('Sin WebGL:',err.message);$('#modo').hidden=true;modoTexto(true)}

function mundo(){
const cv=$('#mundo'); R=new THREE.WebGLRenderer({canvas:cv,antialias:true,powerPreference:'high-performance'});
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.08;
escena=new THREE.Scene();cam=new THREE.PerspectiveCamera(46,1,.1,900);
let sem=7;const rnd=()=>{sem=(sem*16807)%2147483647;return sem/2147483647};
const M=(c,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:.86,flatShading:true,...o});
const m={piedra:M('#cbb99c'),piedra2:M('#a8947a'),blanco:M('#f1e9da'),guinda:M('#8b1a2b'),guinda2:M('#5e1220'),madera:M('#7a4a2b'),oscuro:M('#33303a'),verde:M('#2e7d5b'),teja:M('#b4533a'),papel:M('#fff8e6',{emissive:'#fff1cf',emissiveIntensity:.16}),oro:M('#e0a93b',{metalness:.35,roughness:.45}),hoja:M('#58803f'),hoja2:M('#7a9a45'),jaca:M('#9a78c4'),cesped:M('#6f8d4a'),cam:M('#d8c6a4'),azul:M('#3f8fc4',{roughness:.4}),vidrio:M('#ffd98a',{emissive:'#ffb84d',emissiveIntensity:.55}),piel:M('#c58c63')};
const add=(g,geo,mat,x=0,y=0,z=0,o={})=>{const k=new THREE.Mesh(geo,mat);k.position.set(x,y,z);if(o.r)k.rotation.set(...o.r);k.castShadow=!o.ns;k.receiveShadow=true;g.add(k);return k};
const B=(w,h,d)=>new THREE.BoxGeometry(w,h,d),C=(a,b,h,s=14)=>new THREE.CylinderGeometry(a,b,h,s);
function rotulo(lin,w,h,o={}){const e=o.e||128,c=document.createElement('canvas');c.width=w*e;c.height=h*e;const x=c.getContext('2d');if(o.f){x.fillStyle=o.f;x.fillRect(0,0,c.width,c.height)}if(o.borde){x.strokeStyle=o.borde;x.lineWidth=e*.07;x.strokeRect(e*.1,e*.1,c.width-e*.2,c.height-e*.2)}
  x.textAlign=o.al||'center';x.textBaseline='middle';let y=o.y0!==undefined?o.y0*e:0;const tot=lin.reduce((a,l)=>a+l[1]*1.24,0);if(o.y0===undefined)y=(h-tot)/2*e;
  lin.forEach(l=>{const s=l[1]*e;x.font=`${l[2]||700} ${s}px ${l[4]||'Georgia,"Times New Roman",serif'}`;x.fillStyle=l[3]||o.c||'#3a1a1e';let t=l[0];let k=x.measureText(t).width,mx=c.width-e*.36;if(k>mx)x.font=x.font.replace(/[\d.]+px/,(s*mx/k)+'px');x.fillText(t,o.al==='left'?e*.28:c.width/2,y+s*.62);y+=s*1.24});
  const tx=new THREE.CanvasTexture(c);tx.colorSpace=THREE.SRGBColorSpace;tx.anisotropy=8;return new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshStandardMaterial({map:tx,transparent:!o.f,roughness:.9,emissive:'#ffffff',emissiveMap:tx,emissiveIntensity:o.em??.22}))}
const pon=(g,k,x,y,z,ry=0,rx=0)=>{k.position.set(x,y,z);k.rotation.set(rx,ry,0);g.add(k);return k};

/* cielo */
const cielo=new THREE.Mesh(new THREE.SphereGeometry(700,32,18),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,uniforms:{n:{value:0}},vertexShader:'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 p;uniform float n;void main(){float h=clamp(p.y,0.,1.);vec3 a=mix(vec3(1.,.70,.42),vec3(.94,.50,.44),smoothstep(0.,.18,h));a=mix(a,vec3(.40,.46,.72),smoothstep(.10,.55,h));a=mix(a,vec3(.20,.28,.55),smoothstep(.5,1.,h));
 vec3 b=mix(vec3(.42,.25,.38),vec3(.13,.13,.31),smoothstep(0.,.25,h));b=mix(b,vec3(.03,.04,.13),smoothstep(.2,.9,h));float s=pow(max(dot(p,normalize(vec3(-.55,.13,-.82))),0.),40.);a+=vec3(1.,.72,.38)*s*.7;gl_FragColor=vec4(mix(a,b,n),1.);}`}));escena.add(cielo);
const eg=new THREE.BufferGeometry(),ep=[];for(let i=0;i<900;i++){const t=rnd()*6.283,f=Math.acos(rnd()*.94+.03);ep.push(640*Math.sin(f)*Math.cos(t),640*Math.cos(f),640*Math.sin(f)*Math.sin(t))}eg.setAttribute('position',new THREE.Float32BufferAttribute(ep,3));
const estre=new THREE.Points(eg,new THREE.PointsMaterial({color:'#fff4d6',size:2.4,sizeAttenuation:false,transparent:true,opacity:0,fog:false,depthWrite:false}));escena.add(estre);
escena.fog=new THREE.Fog('#e9a27c',60,330);
const hemi=new THREE.HemisphereLight('#ffe0bd','#5c6b45',1.25);escena.add(hemi);
const sol=new THREE.DirectionalLight('#ffc489',2.7);sol.castShadow=true;sol.shadow.mapSize.set(2048,2048);Object.assign(sol.shadow.camera,{left:-42,right:42,top:42,bottom:-42,near:1,far:170});sol.shadow.bias=-.0006;sol.shadow.normalBias=.05;escena.add(sol,sol.target);
const calido=new THREE.PointLight('#ffb35c',0,42,1.6);escena.add(calido);

/* trazado */
const PX=i=>9*Math.sin(i*.95), PZ=i=>-i*46;
const pts=[new THREE.Vector3(0,0,70),new THREE.Vector3(0,0,34)];for(let i=0;i<N;i++){pts.push(new THREE.Vector3(PX(i),0,PZ(i)));}
const curva=new THREE.CatmullRomCurve3(pts,false,'catmullrom',.5);
const suelo=add(escena,new THREE.PlaneGeometry(900,1100,60,70),m.cesped,0,0,-160,{r:[-Math.PI/2,0,0],ns:1});
{const a=suelo.geometry.attributes.position;for(let i=0;i<a.count;i++){const x=a.getX(i),y=a.getY(i);const d=Math.abs(x);let h=d>46?Math.pow((d-46)/60,1.6)*9*(.6+.5*Math.sin(x*.05+y*.03)):0;const wz=-160-y;if(wz<PZ(N-1)-10&&d<=200)h=-Math.min(17,(PZ(N-1)-10-wz)*.6);a.setZ(i,h)}suelo.geometry.computeVertexNormals()}
{const v=[],ix=[],n=260;for(let i=0;i<=n;i++){const u=i/n,p=curva.getPointAt(u),t=curva.getTangentAt(u),s=new THREE.Vector3(-t.z,0,t.x).multiplyScalar(2.7);v.push(p.x-s.x,.05,p.z-s.z,p.x+s.x,.05,p.z+s.z);if(i<n){const k=i*2;ix.push(k,k+1,k+2,k+1,k+3,k+2)}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setIndex(ix);g.computeVertexNormals();const k=new THREE.Mesh(g,M('#d9c39c',{side:THREE.DoubleSide}));k.receiveShadow=true;escena.add(k);
 const lo=new THREE.InstancedMesh(B(1,.06,.7),M('#c4ab82'),420),q=new THREE.Object3D();for(let i=0;i<420;i++){const p=curva.getPointAt(rnd()),r=(rnd()-.5)*4.4;q.position.set(p.x+r,.07,p.z);q.rotation.y=rnd()*.5-.25;q.scale.set(.6+rnd()*.7,1,.6+rnd()*.8);q.updateMatrix();lo.setMatrixAt(i,q.matrix)}lo.receiveShadow=true;escena.add(lo)}

/* montañas y catedral al fondo */
for(let i=0;i<46;i++){const a=i/46*Math.PI*2,r=330+rnd()*90,h=50+rnd()*75;add(escena,new THREE.ConeGeometry(60+rnd()*50,h,5+(rnd()*3|0)),M(['#6b5f86','#7b6a8c','#5b5878'][i%3]),Math.sin(a)*r,h/2-16,-190+Math.cos(a)*r*1.12,{r:[0,rnd()*3,0],ns:1})}
function catedral(g,x,y,z,s){const k=new THREE.Group();k.position.set(x,y,z);k.scale.setScalar(s);const l=M('#b5654a');add(k,B(26,12,40),l,0,6,0,{ns:1});[[0,-10],[0,2],[0,14]].forEach(([a,b],i)=>{add(k,C(5.4,5.4,5,16),l,a,14,b,{ns:1});add(k,new THREE.SphereGeometry(5.6,18,10,0,6.3,0,1.6),m.azul,a,16.4,b,{ns:1});add(k,C(.7,.7,2.4,8),m.blanco,a,22.6,b,{ns:1})});[-10,10].forEach(a=>{add(k,B(6,19,6),l,a,9.5,20,{ns:1});add(k,new THREE.SphereGeometry(3,12,7,0,6.3,0,1.6),m.azul,a,19,20,{ns:1})});g.add(k)}
catedral(escena,-92,0,-150,1.15);

/* árboles, bancas y faroles */
const lejos=(x,z)=>{for(let i=0;i<N;i++){if(Math.abs(z-PZ(i)+16)<20&&x>PX(i)-27&&x<PX(i)+7)return false}for(let u=0;u<=1;u+=.01){const p=curva.getPointAt(u);if(Math.hypot(p.x-x,p.z-z)<6.4)return false}return z>PZ(N-1)-2};
function bosque(geo,mat,tr){const im=new THREE.InstancedMesh(geo,mat,tr.length),q=new THREE.Object3D();tr.forEach((t,i)=>{q.position.set(...t.p);q.scale.set(...t.s);q.rotation.set(0,t.r||0,0);q.updateMatrix();im.setMatrixAt(i,q.matrix)});im.castShadow=im.receiveShadow=true;escena.add(im);return im}
{const tr=[],co=[[],[],[]];let n=0;while(n<190){const x=(rnd()-.5)*150,z=50-rnd()*430;if(!lejos(x,z))continue;n++;const s=.8+rnd()*.9,k=rnd()<.28?2:rnd()<.5?1:0;tr.push({p:[x,1.7*s,z],s:[s,s,s]});for(let j=0;j<4;j++)co[k].push({p:[x+(rnd()-.5)*2.6*s,(4+rnd()*2)*s,z+(rnd()-.5)*2.6*s],s:[1.5*s+rnd()*.6,1.35*s+rnd()*.5,1.5*s+rnd()*.6],r:rnd()*3})}
 bosque(C(.22,.36,3.6,7),m.madera,tr);const ic=new THREE.IcosahedronGeometry(1,1);bosque(ic,m.hoja,co[0]);bosque(ic,m.hoja2,co[1]);bosque(ic,m.jaca,co[2])}
const halo=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),g=x.createRadialGradient(64,64,2,64,64,64);g.addColorStop(0,'rgba(255,214,140,.95)');g.addColorStop(.25,'rgba(255,180,90,.42)');g.addColorStop(1,'rgba(255,160,70,0)');x.fillStyle=g;x.fillRect(0,0,128,128);return new THREE.CanvasTexture(c)})();
const faroles=[];for(let i=0;i<N;i++)for(let j=0;j<3;j++){const u=(PZ(i)-j*13-4);const x=PX(i+j*.29)+3.9;const g=new THREE.Group();g.position.set(x,0,u);add(g,C(.09,.14,4.2,8),m.oscuro,0,2.1,0);add(g,B(.62,.1,.62),m.oscuro,0,4.2,0);const vm=M('#d9cba8',{emissive:'#ffb347',emissiveIntensity:0});add(g,B(.46,.7,.46),vm,0,4.6,0,{ns:1});add(g,new THREE.ConeGeometry(.52,.4,4),m.oscuro,0,5.15,0,{r:[0,.785,0]});const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:halo,transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending}));sp.position.y=4.6;sp.scale.setScalar(5);g.add(sp);escena.add(g);faroles.push({i,vm,sp,v:0})}
function banca(g,x,z,r){const b=new THREE.Group();b.position.set(x,0,z);b.rotation.y=r;add(b,B(3,.14,.9),m.madera,0,.8,0);add(b,B(3,.7,.12),m.madera,0,1.35,-.42);[-1.2,1.2].forEach(a=>add(b,B(.16,.8,.8),m.oscuro,a,.4,0));g.add(b);return b}

/* personas: figuras sencillas */
function persona(g,x,z,ropa,o={}){const k=new THREE.Group();k.position.set(x,o.y||0,z);k.rotation.y=o.r||0;const s=o.sentado;if(s){add(k,B(.62,.3,.9),m.oscuro,0,1,.25);add(k,B(.56,1,.24),m.oscuro,0,.5,.62)}else add(k,B(.6,1.2,.38),m.oscuro,0,.6,0);add(k,C(.3,.42,1.15,8),ropa,0,s?1.65:1.75,0);add(k,new THREE.SphereGeometry(.31,14,10),m.piel,0,s?2.52:2.62,0);add(k,new THREE.SphereGeometry(.335,14,8,0,6.3,0,1.5),o.pelo||m.oscuro,0,s?2.57:2.67,-.03);[-.44,.44].forEach(a=>add(k,C(.1,.12,1,7),ropa,a,s?1.65:1.72,.05,{r:[s?-.5:0,0,a*.25]}));g.add(k);return k}
const hoja=(lin,w,h,o={})=>{const g=new THREE.Group();add(g,B(w,h,.07),m.papel,0,0,-.05);g.add(rotulo(lin,w,h,{f:'#fffaf0',borde:o.b||'#8b1a2b',e:o.e||150,...o}));return g};
const anim=[], S=[];const SAN='Arial,Helvetica,sans-serif';
const est=i=>{const g=new THREE.Group();g.position.set(PX(i)-9.5,0,PZ(i)-17);g.rotation.y=.42;escena.add(g);S.push(g);return g};
const base=(g,w,d)=>add(g,B(w,.24,d),m.cam,0,.12,0);

{ // 0 entrada
 const g=new THREE.Group();g.position.set(PX(0)-.6,0,PZ(0)-15);escena.add(g);S.push(g);
 [-6,6].forEach(x=>{add(g,B(2.4,8.4,2.4),m.piedra,x,4.2,0);add(g,B(3,.6,3),m.blanco,x,8.6,0);add(g,B(3,.9,3),m.piedra2,x,.45,0);add(g,new THREE.SphereGeometry(.62,14,10),m.vidrio,x,9.5,0,{ns:1})});
 add(g,B(15,2.5,1.3),m.guinda,0,10.4,0);add(g,B(15.8,.4,1.7),m.blanco,0,11.8,0);add(g,B(15.8,.3,1.7),m.blanco,0,9.1,0);
 pon(g,rotulo([['PRÁCTICAS JURÍDICAS',.95,700,'#fff3dc'],['Constitucional y Administrativa',.6,400,'#ffd9a0']],14,2.4),0,10.45,.68);
 [-1,1].forEach(s=>{for(let k=0;k<5;k++)add(g,B(.12,5.4,.12),m.oscuro,s*(4.6-k*.12),2.7,-.4-k*.85);add(g,B(.14,.14,3.7),m.oscuro,s*4.36,5.3,-2.1);});
 banca(escena,PX(0)-6.6,PZ(0)-6,1.1);const mo=add(escena,B(.8,1,.5),m.guinda,PX(0)-6.3,1.35,PZ(0)-6.7,{r:[0,1,0]});
}
{ // 1 farmacia
 const g=est(1);base(g,15,10);add(g,B(8,5.6,6),m.blanco,-2.4,3,-1.4);add(g,B(8.8,.5,6.9),m.verde,-2.4,6,-1.4);add(g,B(8.2,.2,2.2),m.verde,-2.4,4.6,2.3,{r:[.28,0,0]});add(g,B(2,3.6,.2),m.madera,-4.6,2,1.7);add(g,B(3.4,2,.2),m.vidrio,-1.1,2.7,1.7,{ns:1});
 const cz=new THREE.Group();const vc=M('#35b77b',{emissive:'#1fae6b',emissiveIntensity:.8});add(cz,B(2.2,.75,.4),vc,0,0,0,{ns:1});add(cz,B(.75,2.2,.4),vc,0,0,0,{ns:1});cz.position.set(-2.4,8,-1);g.add(cz);anim.push(t=>cz.rotation.y=t*.6);
 const h=hoja([['RECETA MÉDICA',.52,700,'#1f5e3b',SAN],['Paciente: Lucía Sarmiento',.34,400,'#333'],['Dx: esclerosis múltiple',.34,400,'#333'],['Rp. tratamiento modificador',.34,400,'#333'],['Uso continuo',.44,700,'#8b1a2b']],4.6,5.4,{b:'#1f5e3b'});h.position.set(4.6,3.2,2.2);h.rotation.set(-.1,-.24,0);g.add(h);
 persona(g,2,3.6,M('#b8486a'),{r:.5,pelo:m.madera});
}
{ // 2 juzgado
 const g=est(2);for(let k=0;k<4;k++)add(g,B(17-k*1.1,.4,11-k*1.1),m.blanco,0,.2+k*.4,0);add(g,B(11,6,6),m.piedra,0,4.6,-1);[-5.2,-3.1,3.1,5.2,-1,1].forEach(x=>{add(g,C(.42,.5,5.8,14),m.blanco,x,4.5,3);add(g,B(1.2,.3,1.2),m.blanco,x,7.5,3)});add(g,B(2.1,4,.2),m.guinda2,0,3.6,2.05);
 add(g,B(13.4,1.1,8.6),m.blanco,0,8.1,.2);const f=new THREE.Shape();f.moveTo(-6.9,0);f.lineTo(6.9,0);f.lineTo(0,2.7);f.closePath();add(g,new THREE.ExtrudeGeometry(f,{depth:8.6,bevelEnabled:false}),m.teja,0,8.65,-4.1);
 pon(g,rotulo([['UNIDAD JUDICIAL',.72,700,'#5e1220']],10,.95),0,8.12,4.53);
 const b=new THREE.Group();b.position.set(0,11.2,.2);add(b,C(.12,.2,3.4,8),m.oro,0,1.7,0);const vg=new THREE.Group();vg.position.y=3.2;add(vg,B(5.4,.16,.16),m.oro);[-2.6,2.6].forEach(x=>{[-.5,.5].forEach(d=>add(vg,C(.025,.025,1.5,5),m.oro,x+d*.5,-.75,0,{r:[0,0,d*.62]}));add(vg,C(.95,.5,.26,16),m.oro,x,-1.55,0)});b.add(vg);g.add(b);anim.push(t=>vg.rotation.z=Math.sin(t*.8)*.09);
 const r=new THREE.Group();r.position.set(8.4,3.4,4.6);r.rotation.y=-.2;add(r,C(2.2,2.2,.4,36),m.guinda,0,0,0,{r:[1.571,0,0]});add(r,C(.2,.3,3,8),m.oscuro,0,-2.4,-.2);pon(r,rotulo([['72',2,700,'#8b1a2b',SAN],['HORAS',.6,700,'#8b1a2b',SAN]],3.6,3.4),0,.1,.23);const di=new THREE.Mesh(new THREE.CircleGeometry(1.95,36),M('#fffaf0',{emissive:'#fff0d0',emissiveIntensity:.3}));di.position.z=.21;r.add(di);const ar=new THREE.Mesh(new THREE.TorusGeometry(1.85,.1,8,40,4.4),M('#e0a93b',{emissive:'#e0a93b',emissiveIntensity:.6}));ar.position.z=.28;r.add(ar);g.add(r);anim.push(t=>ar.rotation.z=-t*.5);
}
{ // 3 hospital
 const g=est(3);base(g,18,11);add(g,B(13,9,6),m.blanco,-1,4.7,-2);add(g,B(13.5,.5,6.5),m.guinda,-1,9.4,-2);for(let a=0;a<5;a++)for(let b=0;b<3;b++)if(!(b===0&&a===2))add(g,B(1.5,1.5,.12),(a*3+b*5)%4?m.vidrio:m.oscuro,-6+a*2.5,2.4+b*2.7,1.05,{ns:1});add(g,B(2.2,2.8,.2),m.oscuro,-1,1.6,1.05);add(g,B(4,.25,2),m.guinda,-1,3.3,1.9);
 pon(g,rotulo([['HOSPITAL PÚBLICO',.8,700,'#8b1a2b',SAN]],10,1),-1,10.3,1);
 const h=hoja([['MEMORANDO',.62,700,'#8b1a2b',SAN],['De: Dirección   Para: Farmacia',.3,400,'#333'],['«Esperar certificación',.42,700,'#222'],['presupuestaria...',.42,700,'#222'],['No proceder sin',.42,700,'#222'],['disposición escrita»',.42,700,'#222']],5.2,4.6);h.position.set(-3.4,3.2,5);h.rotation.y=.12;g.add(h);
 ['10 nov','13 nov','17 nov'].forEach((d,i)=>{const s=hoja([['SOLICITUD',.27,700,'#7a5200',SAN],[d,.5,700,'#222',SAN],['«con urgencia»',.24,400,'#444']],2.1,2.1,{b:'#b7791f'});s.position.set(1.4+i*2.4,2.3+i*.5,5+i*.2);s.rotation.y=-.12;g.add(s);anim.push(t=>s.position.y=2.3+i*.5+Math.sin(t*1.2+i)*.14)});
 persona(g,8.7,4.4,M('#e8eef0'),{r:-.4});
}
{ // 4 sumario
 const g=est(4);base(g,16,11);add(g,C(6.8,7,.5,40),m.guinda2,0,.4,.5);
 [-2.4,2.4].forEach(x=>{add(g,B(1.7,.2,1.6),m.madera,x,1.5,1);add(g,B(1.7,2.2,.2),m.madera,x,2.6,.25);[[-.7,.35],[.7,.35],[-.7,1.65],[.7,1.65]].forEach(p=>add(g,B(.16,.9,.16),m.madera,x+p[0],1.05,p[1]))});
 persona(g,-2.4,.8,M('#e8eef0'),{y:.62,sentado:1});
 pon(g,rotulo([['Q.F. QUIZHPI',.4,700,'#fff3dc',SAN]],3,.7,{f:'#8b1a2b',em:.4}),-2.4,.95,3.4,0,-.35);pon(g,rotulo([['EL DIRECTOR',.4,700,'#d8cfd0',SAN]],3,.7,{f:'#4a4650',em:.35}),2.4,.95,3.4,0,-.35);
 for(let k=0;k<6;k++)add(g,B(5.6-(k%2)*.3,.62,3.4),[m.madera,m.cam,m.teja][k%3],0,.95+k*.63,-3.4,{r:[0,(k%3-1)*.07,0]});
 const h=hoja([['EXPEDIENTE',.5,700,'#333',SAN],['SUMARIO',.95,700,'#a3262a',SAN],['ADMINISTRATIVO',.5,700,'#a3262a',SAN],['07/12/2026',.4,400,'#333',SAN]],5.2,4);h.position.set(0,7,-2.6);g.add(h);anim.push(t=>{h.position.y=7+Math.sin(t)*.12});
 const fo=new THREE.Mesh(new THREE.ConeGeometry(2.3,9,24,1,true),new THREE.MeshBasicMaterial({color:'#ffd890',transparent:true,opacity:.17,side:THREE.DoubleSide,depthWrite:false,blending:THREE.AdditiveBlending}));fo.position.set(-2.4,5.2,.9);g.add(fo);
}
let luzP,luzI,arcoP,arcoI;
{ // 5 bifurcación
 const g=est(5);const arco=(x,c,l1,l2,r)=>{const a=new THREE.Group();a.position.set(x,0,0);a.rotation.y=r;const mt=M(c,{emissive:c,emissiveIntensity:.12});[-2.3,2.3].forEach(k=>add(a,B(.9,6.2,.9),mt,k,3.1,0));add(a,new THREE.TorusGeometry(2.3,.45,8,24,Math.PI),mt,0,6.2,0);pon(a,rotulo([[l1,.95,700,'#fff',SAN],[l2,.5,700,'#fff',SAN]],4.6,1.9,{f:c,em:.4}),0,9.9,.2);add(a,B(4.8,2.1,.2),mt,0,9.9,.06);const p=add(a,B(3.7,.08,13),M('#d9c39c'),0,.05,-4,{ns:1});const lz=new THREE.Mesh(new THREE.PlaneGeometry(3.7,6.6),new THREE.MeshBasicMaterial({map:halo,color:c,transparent:true,opacity:.35,depthWrite:false,blending:THREE.AdditiveBlending}));lz.scale.set(1.7,1.6,1);lz.position.set(0,3.8,-.4);a.add(lz);g.add(a);return[mt,lz]};
 [arcoP,luzP]=arco(-4.7,'#2a6f9e','PAR','Lucía Sarmiento',.16);[arcoI,luzI]=arco(4.7,'#b7791f','IMPAR','Andrés Quizhpi',-.16);
 persona(g,-7.9,1.6,M('#b8486a'),{r:.4,pelo:m.madera});persona(g,8,1.6,M('#e8eef0'),{r:-.4});
}
const puertas=[];
{ // 6 despacho
 const g=est(6);base(g,21,11);add(g,B(19,6.4,5.4),m.piedra,0,3.4,-2);add(g,B(20,.5,6.4),m.guinda,0,6.8,-2);const te=new THREE.Shape();te.moveTo(-10,0);te.lineTo(10,0);te.lineTo(0,3);te.closePath();add(g,new THREE.ExtrudeGeometry(te,{depth:6,bevelEnabled:false}),m.teja,0,7,-5);
 pon(g,rotulo([['DESPACHO JURÍDICO',.85,700,'#fff3dc']],9.4,1.15,{f:'#5e1220',em:.4}),0,8.1,1.1);
 ['Recepción','Archivo','Biblioteca','Redacción','Audiencia'].forEach((n,i)=>{const x=-7.4+i*3.7;add(g,B(2.5,4.3,.16),m.vidrio,x,2.3,.74,{ns:1});const e=new THREE.Group();e.position.set(x-1.2,2.2,.9);const mp=M(['#8b1a2b','#2a6f9e','#5b3fa0','#1f7a4d','#b7791f'][i]);add(e,B(2.4,4.2,.16),mp,1.2,0,0);add(e,new THREE.SphereGeometry(.12,8,6),m.oro,2.1,-.1,.16);pon(e,rotulo([[String(i+1),1.5,700,'#fff']],2,1.9),1.2,.8,.1);g.add(e);puertas.push(e);pon(g,rotulo([[n,.4,700,'#3a1a1e',SAN]],3.3,.66,{f:'#fff3dc',em:.35}),x,5.2,.78)});
}
{ // 7 auditorio
 const g=est(7);add(g,C(8,8.3,.8,44),m.madera,0,.4,-1);add(g,B(14,7.6,.5),m.guinda2,0,4.5,-6);for(let k=0;k<9;k++)add(g,C(.75,.75,7.4,10),m.guinda,-6.2+k*1.55,4.5,-5.6);add(g,B(15.6,.7,1.6),m.oro,0,8.5,-5.7);
 pon(g,rotulo([['¿Quién responde y quién paga?',.74,700,'#fff3dc']],11.5,1.3,{f:'#33303a',em:.45}),0,6.6,-4.6);add(g,B(11.8,1.6,.15),m.oro,0,6.6,-4.72);
 [[-3.4,'#2a6f9e','LUCÍA',M('#22406b')],[3.4,'#b7791f','QUIZHPI',M('#4b3a2a')]].forEach(([x,c,l,ro])=>{const a=new THREE.Group();a.position.set(x,.8,1);a.rotation.y=x>0?-.35:.35;add(a,B(2.1,2.3,1.1),m.madera,0,1.15,0);add(a,B(2.5,.16,1.5),m.madera,0,2.4,0,{r:[.18,0,0]});pon(a,rotulo([[l,.46,700,'#fff',SAN]],1.8,.8,{f:c,em:.4}),0,1.3,.57);persona(a,0,-1.2,ro,{y:.35});g.add(a)});
 for(let f=0;f<2;f++)for(let k=0;k<6-f;k++){const a=-.75+k*.3+f*.15,r=9.2+f*2.2;const s=new THREE.Group();s.position.set(Math.sin(a)*r-1,0,Math.cos(a)*r-1);s.rotation.y=a+Math.PI;add(s,B(1.3,.2,1.1),m.guinda,0,.8,0);add(s,B(1.3,1.2,.18),m.guinda,0,1.4,-.5);add(s,B(.2,.8,.2),m.oscuro,0,.4,0);g.add(s)}
}
const birretes=[];const ciudad=[];
{ // 8 mirador
 const z0=PZ(N-1),x0=PX(N-1),g=new THREE.Group();g.position.set(x0,0,z0);escena.add(g);S.push(g);
 add(g,C(9,9.4,.5,40),m.cam,-3,.15,-3);for(let k=0;k<13;k++){const a=Math.PI+.35+k*.2;add(g,C(.12,.12,1.3,6),m.oscuro,-3+Math.cos(a)*8.6,.95,-3+Math.sin(a)*8.6)}
 {const t=new THREE.TorusGeometry(8.6,.1,6,40,2.45);add(g,t,m.oscuro,-3,1.6,-3,{r:[-Math.PI/2,0,.34]})}
 banca(g,-4.6,-5.2,Math.PI);const li=add(g,B(.7,.14,.5),m.guinda,-5.5,.95,-5.2,{r:[0,.4,0]});
 add(g,C(.5,.8,6,9),m.madera,-10.4,3,-5);[[0,7.4,0,3],[-2,6.4,1,2.2],[1.9,6.6,-.6,2.3],[.3,8.8,.8,2.1]].forEach(p=>add(g,new THREE.IcosahedronGeometry(p[3],1),m.jaca,-10.4+p[0],p[1],-5+p[2]));
 // ciudad en el valle
 const im=new THREE.InstancedMesh(B(1,1,1),M('#cdb7a0'),420),te=new THREE.InstancedMesh(new THREE.ConeGeometry(.82,.6,4),m.teja,420),q=new THREE.Object3D();const lp=[];
 for(let i=0;i<420;i++){const x=x0-4+(rnd()-.5)*210,d=60+rnd()*120,h=3+rnd()*5,w=4+rnd()*4,y=-17;q.position.set(x,y+h/2+2,z0-d);q.rotation.set(0,(rnd()-.5)*.6,0);q.scale.set(w,h,w);q.updateMatrix();im.setMatrixAt(i,q.matrix);q.position.y=y+h+2+w*.17;q.rotation.y+=.785;q.scale.set(w*.95,w*.6,w*.95);q.updateMatrix();te.setMatrixAt(i,q.matrix);for(let j=0;j<4;j++)lp.push(x+(rnd()-.5)*w,y+2+rnd()*h,z0-d+w/2+.3)}
 escena.add(im,te);const lg=new THREE.BufferGeometry();lg.setAttribute('position',new THREE.Float32BufferAttribute(lp,3));const lm=new THREE.PointsMaterial({color:'#ffc766',size:1.5,transparent:true,opacity:0,map:halo,depthWrite:false,blending:THREE.AdditiveBlending});escena.add(new THREE.Points(lg,lm));ciudad.push(lm);
 catedral(escena,x0-20,-15,z0-88,.8);
 for(let i=0;i<22;i++){const b=new THREE.Group();add(b,B(1.15,.07,1.15),i%3?m.oscuro:m.guinda,0,.2,0,{ns:1});add(b,C(.36,.4,.36,10),i%3?m.oscuro:m.guinda,0,0,0,{ns:1});add(b,C(.03,.03,.62,4),m.oro,.52,-.08,.52,{ns:1});b.visible=false;b.userData={x:-4+(rnd()-.5)*15,z:-9-rnd()*9,v:9+rnd()*4.5,d:rnd()*1.4,r:rnd()*4-2,q:rnd()*4-2};g.add(b);birretes.push(b)}
}
/* águila roja: guía el recorrido */
const ag=new THREE.Group();{const r=M('#c2202f',{side:THREE.DoubleSide}),r2=M('#8b1a2b',{side:THREE.DoubleSide});add(ag,new THREE.SphereGeometry(.34,10,8),r2,0,0,0).scale.set(.85,.8,2.1);add(ag,new THREE.SphereGeometry(.24,10,8),m.blanco,0,.14,.8);add(ag,new THREE.ConeGeometry(.1,.32,6),m.oro,0,.1,1.1,{r:[1.7,0,0]});
 const tri=(p,mt)=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.computeVertexNormals();const k=new THREE.Mesh(g,mt);k.castShadow=true;return k};ag.add(tri([0,0,-.5,-.5,.05,-1.5,.5,.05,-1.5],m.blanco));
 const ala=s=>{const a=new THREE.Group();a.add(tri([0,0,.5,s*1.5,.05,.42,0,0,-.5, s*1.5,.05,.42,s*1.3,.02,-.6,0,0,-.5],r));const b=new THREE.Group();b.position.set(s*1.5,.05,0);b.add(tri([0,0,.42,s*1.5,0,-.15,-s*.2,-.03,-.6, s*1.5,0,-.15,s*1.15,0,-.72,-s*.2,-.03,-.6],r2));a.add(b);ag.add(a);return[a,b]};ag.userData={i:ala(-1),d:ala(1)}}ag.scale.setScalar(1.15);escena.add(ag);
/* hojas que caen */
const hj=new THREE.InstancedMesh(new THREE.PlaneGeometry(.22,.15),new THREE.MeshStandardMaterial({color:'#b58be0',side:THREE.DoubleSide,emissive:'#6a4a90',emissiveIntensity:.35}),110),hd=[...Array(110)].map(()=>[rnd()*40-24,rnd()*12,-7-rnd()*30,rnd()*6]);hj.frustumCulled=false;escena.add(hj);

/* cámara */
const vista=i=>{if(i===0)return{p:[PX(0)+1.6,3.4,PZ(0)+13],t:[PX(0)-.6,5.6,PZ(0)-15]};if(i===N-1)return{p:[PX(i)-2.4,7.6,PZ(i)+11],t:[PX(i)-4.4,4.4,PZ(i)-22]};
 const D=[0,0,3,2,0,2,5,2][i]||0;return{p:[PX(i)+1.2,4.1,PZ(i)+4+D],t:[PX(i)-9.3,[0,4.2,5.6,4.6,4.1,5,4.2,3.9][i],PZ(i)-16.5]}};
const pos=new THREE.Vector3(),mir=new THREE.Vector3();let via=null,gx=0,gy=0,tx=0,ty=0,W=1,H=1,noche=0,tl=-99,lento=0;
{const v=vista(0);pos.set(...v.p);mir.set(...v.t)}
viajar=(a,b)=>{const v=vista(b),p0=pos.clone(),t0=mir.clone(),p1=new THREE.Vector3(...v.p),t1=new THREE.Vector3(...v.t);tx=ty=0;const n=Math.abs(b-a);
 // sigue el sendero: pasa por los puntos del camino, no a través de los edificios
 const P=[p0];if(n>=1&&n<=3){const s=Math.sign(b-a);for(let k=.35;k<n-.1;k+=.5){const u=a+s*k;P.push(new THREE.Vector3(PX(u)+1.2,4.3,PZ(u)+4))}}else if(n>3)P.push(p0.clone().lerp(p1,.5).setY(34));P.push(p1);
 const cu=new THREE.CatmullRomCurve3(P,false,'centripetal');const dir=Math.sign(p1.z-p0.z);
 via={cu,t0,t1,k:0,d:quieto?.01:n===1?3:n<=3?4.6:4.2,dir,alto:n>3};if(b===N-1)tl=99};
medir=()=>{W=innerWidth;H=innerHeight;R.setPixelRatio(Math.min(devicePixelRatio,1.75));R.setSize(W,H,false);cam.aspect=W/H;const pn=$('#panel').getBoundingClientRect(),mov=W<820;cam.fov=mov?66:46;
 if(!conTexto||document.body.classList.contains('texto'))cam.clearViewOffset();else if(mov)cam.setViewOffset(W,H,0,(H-pn.top)/2-24,W,H);else cam.setViewOffset(W,H,(W-pn.left)/2,0,W,H);
 const libre=mov?W/(pn.top||H):(conTexto?pn.left:W)/H;cam.fov=mov?(conTexto?72:64):libre<1.05?56:46;cam.updateProjectionMatrix()};
addEventListener('resize',medir);medir();setTimeout(medir,60);
let ar=null;cv.addEventListener('pointerdown',e=>{ar=[e.clientX,e.clientY,tx,ty];cv.setPointerCapture(e.pointerId);cv.classList.add('ag')});cv.addEventListener('pointermove',e=>{if(!ar)return;tx=Math.max(-1.25,Math.min(1.25,ar[2]+(e.clientX-ar[0])*.0032));ty=Math.max(-.3,Math.min(.5,ar[3]+(e.clientY-ar[1])*.0024))});['pointerup','pointercancel'].forEach(n=>cv.addEventListener(n,()=>{ar=null;cv.classList.remove('ag')}));
const col=(a,b,k)=>new THREE.Color(a).lerp(new THREE.Color(b),k),v3=new THREE.Vector3(),q=new THREE.Object3D();const sua=k=>k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;
function paso(dt,t){
 if(via){via.k=Math.min(1,via.k+dt/via.d);const e=sua(via.k);via.cu.getPoint(e,pos);if(via.alto||quieto)mir.lerpVectors(via.t0,via.t1,e);else{const fr=via.cu.getPoint(Math.min(1,e+.12)).sub(via.cu.getPoint(e));v3.copy(pos).add(new THREE.Vector3(fr.x*.6-2,-.2,via.dir<0?-18:-6));const s=Math.sin(Math.PI*e);mir.lerpVectors(via.t0,via.t1,e).lerp(v3,s*.85)}if(via.k>=1){via=null;if(cur===N-1)tl=t}}
 gx+=(tx-gx)*Math.min(1,dt*6);gy+=(ty-gy)*Math.min(1,dt*6);
 cam.position.copy(pos);if(!quieto)cam.position.y+=Math.sin(t*.7)*.05;v3.copy(mir).sub(pos);const l=Math.hypot(v3.x,v3.z),a=Math.atan2(v3.x,v3.z)+gx;v3.set(Math.sin(a)*l,v3.y+gy*l,Math.cos(a)*l);cam.lookAt(v3.add(cam.position));
 const obj=cur/(N-1);noche+=(obj-noche)*Math.min(1,dt*.9);const n=Math.pow(noche,1.25);
 cielo.position.copy(cam.position);estre.position.copy(cam.position);cielo.material.uniforms.n.value=n;estre.material.opacity=Math.max(0,n*1.5-.5);
 escena.fog.color.copy(col('#eda884','#3a2c48',n));hemi.intensity=1.25-.45*n;hemi.color.copy(col('#ffe0bd','#8f9be0',n));sol.intensity=2.7-1.75*n;sol.color.copy(col('#ffc489','#a9b6ff',n));
 sol.position.set(pos.x-34,34,pos.z+16);sol.target.position.set(pos.x-7,0,pos.z-17);
 const g=S[cur];calido.position.set(g.position.x+4,6,g.position.z+9);calido.intensity=30+150*n;
 faroles.forEach(f=>{const o=f.i<=cur?1:0;f.v+=(o-f.v)*Math.min(1,dt*2.2);f.vm.emissiveIntensity=f.v*2.4;f.sp.material.opacity=f.v*(.35+.5*n)});m.vidrio.emissiveIntensity=.4+.9*n;ciudad[0].opacity=Math.max(0,n*1.4-.4);
 anim.forEach(h=>h(quieto?0:t));
 puertas.forEach((p,i)=>{const o=cur===6&&(abierto===i)?-1.25:0;p.rotation.y+=(o-p.rotation.y)*Math.min(1,dt*5)});
 const lz=(L,A,r)=>{const o=rol===null?.35:rol===r?1:.05;L.material.opacity+=(o-L.material.opacity)*Math.min(1,dt*4);A.emissiveIntensity+=((rol===r?.9:rol?.02:.14)-A.emissiveIntensity)*Math.min(1,dt*4)};lz(luzP,arcoP,'par');lz(luzI,arcoI,'impar');
 // águila
 const tt=quieto?0:t;v3.set(pos.x-(cur===0?11:7)+Math.sin(tt*.45)*(cur===0?2:5.5),pos.y+(cur===0?5.2:6.1)+Math.sin(tt*.9)*.5,pos.z-20+Math.cos(tt*.45)*3);if(via)v3.set(pos.x-1,6.2,pos.z+(via.dir<0?-15:-11));const an=ag.position.clone();ag.position.lerp(v3,quieto||ag.position.lengthSq()===0?1:Math.min(1,dt*1.8));const dx=ag.position.x-an.x,dz=ag.position.z-an.z;if(Math.hypot(dx,dz)>.004){const r=Math.atan2(dx,dz);let d=r-ag.rotation.y;d=Math.atan2(Math.sin(d),Math.cos(d));ag.rotation.y+=d*Math.min(1,dt*4);ag.rotation.z=Math.max(-.5,Math.min(.5,-d*.8))}
 const al=Math.sin(tt*5.2)*(.35+.3*Math.sin(tt*.8)**2);[['i',-1],['d',1]].forEach(([k,s])=>{ag.userData[k][0].rotation.z=s*(al+.12);ag.userData[k][1].rotation.z=s*(al*.8-.1)});
 hd.forEach((h,i)=>{const y=((h[1]-tt*.55)%12+12)%12;q.position.set(pos.x+h[0]+Math.sin(tt*.6+h[3])*1.2,y,pos.z+h[2]);q.rotation.set(tt+h[3],tt*.7+h[3],h[3]);q.updateMatrix();hj.setMatrixAt(i,q.matrix)});hj.instanceMatrix.needsUpdate=true;
 birretes.forEach(b=>{const u=b.userData;if(cur!==N-1||tl===99||tl<-50){b.visible=false;return}let s=(t-tl-u.d);if(quieto)s=.9;b.visible=s>0;s=Math.max(0,s);const T=2*u.v/7;const f=Math.floor(s/(T+1.6));s=s%(T+1.6);if(f>1&&!quieto){b.visible=false;return}b.position.set(u.x,1+u.v*s-3.5*s*s,u.z);b.rotation.set(s*u.r,s*u.q,s*.6);if(b.position.y<-1)b.visible=false});
 R.render(escena,cam)}
let ult=performance.now(),T0=0;function bucle(a){requestAnimationFrame(bucle);const dt=Math.min(.05,(a-ult)/1000);ult=a;if(document.hidden||document.body.classList.contains('texto')||window.__pausa)return;T0+=dt;paso(dt,T0)}requestAnimationFrame(bucle);
window.__ruta={ir,saltar(i,seg=6){if(i!==cur)ir(i);noche=i/(N-1);for(let s=0;s<seg;s+=.05){T0+=.05;const r=R.render;R.render=()=>{};paso(.05,T0);R.render=r}paso(.001,T0)},info:()=>R.info.render,paso:(d)=>{T0+=d;paso(d,T0)}};
document.body.classList.add('listo');
}
