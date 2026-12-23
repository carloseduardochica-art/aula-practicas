/* =====================================================================
   Mesa del docente · Foja 3 «Antes de la clase».
   Compara la misma destreza en dos momentos: en casa (con IA permitida) y en
   clase (control de cinco minutos sin IA). No pone notas ni acusa a nadie:
   propone qué repetir y a quién preguntar. Todo se calcula en este navegador.
   ===================================================================== */
const DIM={
  via:{n:'Elegir la vía',haz:'Da dos hechos parecidos con vías distintas (una factura impaga y un derecho vulnerado) y pide que justifiquen la elección en una frase.',q:'¿Qué hecho del caso le hizo escoger esa vía y no la otra?'},
  norma:{n:'Citar la norma que corresponde',haz:'Proyecta un argumento sin artículos y pide que pongan la norma con el código abierto, sin IA.',q:'Ábrame ese artículo y léame la parte que sostiene lo que usted escribió.'},
  ratio:{n:'Separar la ratio del comentario de paso',haz:'Lee un párrafo de sentencia y tacha frases en voz alta: si al quitarla la decisión se cae, era la ratio.',q:'Si borramos esa frase, ¿la decisión se sostiene?'},
  sentencia:{n:'Detectar jurisprudencia dudosa',haz:'Muestra tres números de sentencia, uno imposible, y verifíquenlos juntos en el sitio de la Corte Constitucional.',q:'¿Dónde comprobó que esa sentencia existe y dice eso?'}
};
const CORTE=.7, MIN_PAR=4;
/* Apartados del autocontrol que miden una de las cuatro destrezas. */
const AC_DIM={'supremacia::2':'via','procedencia::0':'via','derechos::2':'ratio','control::2':'via','contencioso::0':'via'};
const bancos={};
async function banco(b){ if(!bancos[b]){ const t=await (await fetch(`../autocontrol-${b.toLowerCase()}/`)).text(); bancos[b]=JSON.parse(new DOMParser().parseFromString(t,'text/html').getElementById('datos-control').textContent); } return bancos[b]; }
const par=(ok,n)=>({ok,n});
function suma(o,k,ok,n){ if(!n) return; o[k]=o[k]||par(0,0); o[k].ok+=ok; o[k].n+=n; }

/* ---- lo que cada evidencia dice de las destrezas ---- */
async function detalleAC(b,letras,ced){
  const B=await banco(b), g=(+ced.slice(-1))%2?'impares':'pares', dim={}, ap={}; let i=0;
  B.secciones.forEach(s=>s.apartados.forEach(a=>{ const o=letras[i++]; if(o===undefined||o==='-') return; const p=B.indice[a.id].grupos[g];
    const ok=djb2(B.sal+a.id+g+p.o[+o])===p.h?1:0; ap[b+' · '+a.titulo.replace(/^\w · /,'')]=ok; if(AC_DIM[a.id]) suma(dim,AC_DIM[a.id],ok,1); }));
  return {modo:'casa',dim,ap};
}
/* Solo el texto del estudiante: fuera las preguntas de la IA, del juez y de la funcionaria. */
function textoAlumno(tipo,L){
  const t=L.join('\n'), tramo=(a,b)=>{ const i=t.indexOf(a); if(i<0) return ''; const j=t.indexOf(b,i+a.length); return t.slice(i,j<0?undefined:j); };
  if(tipo==='PJCA-T1') return tramo('MAPA FINAL',L.includes('CRÍTICO SOCRÁTICO')?'CRÍTICO SOCRÁTICO':'CRITICO SOCRATICO');
  if(tipo==='PJCA-T2') return tramo('\nALEGATO','Cadena verificable');
  return tramo('\nESCRITO','\nAUDIENCIA');
}
function detalleCitas(texto,tema){
  const c=PJCA_NORMAS.citas(texto,tema), s=PJCA_NORMAS.sentencias(texto);
  return {malos:[...c.filter(x=>x.estado==='no-existe').map(x=>x.txt),...s.filter(x=>x.estado==='imposible').map(x=>'sentencia '+x.n)],
          ver:s.filter(x=>x.estado==='verificar').map(x=>x.n), s, c};
}
function detalleActa(tipo,c,L){
  const N=PJCA_NORMAS.TEMAS, texto=textoAlumno(tipo,L), k=detalleCitas(texto,{'PJCA-T2':N.T2,'PJCA-HV':N.HV}[tipo]), dim={};
  if(tipo==='PJCA-T1'){ if(c.exactas!==undefined) suma(dim,'norma',+c.exactas,8); }
  else suma(dim,'norma',k.c.filter(x=>x.estado==='corresponde').length,k.c.length);
  if(tipo==='PJCA-HV'){ const m=/^1\. [\s\S]*?\(intentos: (\d+)\)/m.exec(L.slice(L.findIndex(x=>/^BIBLIOTECA/.test(x))).join('\n')); if(m) suma(dim,'via',+m[1]<=1?1:0,1); }
  const s=k.s.filter(x=>x.estado!=='verificar'); suma(dim,'sentencia',s.filter(x=>x.estado!=='imposible').length,s.length);
  return {modo:'casa',dim,malos:k.malos,ver:k.ver,ia:c.ia};
}

/* ---- controles sin IA ---- */
const RE_CTL=/C[123]\|\d{10}\|[^|\n]+\|[^|]*\|\d+\|\d+\|\d+\|\d{4}-\d\d-\d\dT\d\d:\d\d\|[0-9A-Z]{1,7}/g;
function leerControl(t){
  const p=t.split('|'), hash=p.pop(), [k,ced,nom,items,seg,sal,peg,fecha]=p, dim={}, abiertas=[], ok=djb2('PJCA-CTL-v1'+p.join('|')).toString(36).toUpperCase()===hash;
  items.split('~').forEach(x=>{ const [d,r,a]=x.split(':'); if(a==='') { if(r) abiertas.push(r); } else if(DIM[d]) suma(dim,d,+a,1); });
  const mot=ok?evaluar('',ced,'',+seg,60,'2099-12-31',+sal,+peg,[]):['el código no coincide: alterado o copiado a medias'], T=Object.values(dim);
  return {luz:ok?(mot.length?'ambar':'verde'):'rojo',act:'Control '+k[1],nom,ced,fecha:fecha+':00Z',ind:`${T.reduce((a,x)=>a+x.ok,0)} de ${T.reduce((a,x)=>a+x.n,0)} sin IA · ${mmss(+seg)} · salidas ${sal} · pegar ${peg}`,nota:'sin puntaje',motivos:mot,archivo:'código pegado',firma:k,cod:hash,d:{modo:'clase',dim,abiertas}};
}

/* ---- archivos: ZIP de Moodle, Word y PDF que no son actas ---- */
async function abrirZip(bytes){
  const d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength), out=[]; let e=bytes.length-22; while(e>=0&&d.getUint32(e,true)!==0x06054b50) e--; if(e<0) throw Error('zip');
  let p=d.getUint32(e+16,true); const n=d.getUint16(e+10,true);
  for(let i=0;i<n;i++){ const met=d.getUint16(p+10,true), tam=d.getUint32(p+20,true), ln=d.getUint16(p+28,true), lx=d.getUint16(p+30,true), lc=d.getUint16(p+32,true), of=d.getUint32(p+42,true);
    const name=new TextDecoder().decode(bytes.subarray(p+46,p+46+ln)); p+=46+ln+lx+lc; if(name.endsWith('/')) continue;
    const ini=of+30+d.getUint16(of+26,true)+d.getUint16(of+28,true), z=bytes.slice(ini,ini+tam);
    out.push({name,leer:async()=>met===0?z:new Uint8Array(await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer())}); }
  return out;
}
let pdfjs=null;
async function textoPDF(bytes){
  if(!pdfjs){ pdfjs=await import('./lib/pdf.min.mjs'); pdfjs.GlobalWorkerOptions.workerSrc=new URL('lib/pdf.worker.min.mjs',document.baseURI).href; }
  const doc=await pdfjs.getDocument({data:bytes.slice(),isEvalSupported:false}).promise; let t='';
  for(let i=1;i<=doc.numPages;i++) t+=(await (await doc.getPage(i)).getTextContent()).items.map(x=>x.str+(x.hasEOL?' ':'')).join('')+'\n';
  return t;
}
async function textoDocx(bytes){ const f=(await abrirZip(bytes)).find(x=>x.name==='word/document.xml'); if(!f) throw Error('docx'); return new TextDecoder().decode(await f.leer()).replace(/<\/w:p>/g,'\n').replace(/<[^>]+>/g,'').replace(/&amp;/g,'&'); }
async function leerDocumento(nombre,bytes,texto){
  const k=detalleCitas(texto,null), pal=(texto.match(/\S+/g)||[]).length, m=/^(?:.*\/)?([^\/]+?)_\d+_assignsubmission/.exec(nombre), dim={}, mot=[];
  const s=k.s.filter(x=>x.estado!=='verificar'); suma(dim,'sentencia',s.filter(x=>x.estado!=='imposible').length,s.length);
  if(pal<40) mot.push('casi no tiene texto: puede ser una foto o un escaneo'); if(k.malos.length) mot.push('citas que no pueden existir: '+k.malos.join(', ')); if(k.ver.length) mot.push('sentencias por comprobar: '+k.ver.join(', '));
  return {luz:mot.length?'ambar':'verde',act:'Documento',nom:m?m[1]:nombre.split('/').pop(),ced:'',fecha:'',ind:`${pal} palabras · ${k.c.length} citas de artículos · ${k.s.length} sentencias`,nota:'',motivos:mot,archivo:nombre.split('/').pop(),firma:'DOC',cod:(await sha256(texto)).slice(0,16),sinNombre:!m,d:{modo:'casa',dim,malos:k.malos,ver:k.ver}};
}

/* ---- registro de Moodle y lista del curso ---- */
let LISTA=JSON.parse(localStorage.getItem('mesa-lista')||'[]'), LOG=JSON.parse(localStorage.getItem('mesa-log')||'null');
const pals=s=>[...new Set(String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toUpperCase().replace(/[^A-Z ]/g,' ').split(/\s+/).filter(x=>x.length>2))];
function mismo(a,b){ const x=pals(a), y=pals(b), c=x.filter(p=>y.includes(p)).length; return c>=3||(c>=2&&c===Math.min(x.length,y.length)); }
const MES={ene:0,feb:1,mar:2,abr:3,may:4,jun:5,jul:6,ago:7,sep:8,oct:9,nov:10,dic:11};
function fechaMoodle(s){ let m=/(\d{1,2})\/(\d{1,2})\/(\d{2,4})\D+(\d{1,2}):(\d\d)/.exec(s); if(m) return new Date((+m[3]<100?2000:0)+ +m[3],m[2]-1,+m[1],+m[4],+m[5]).getTime();
  m=/(\d{1,2})\s*(?:de\s+)?([a-z]{3})[a-z]*\.?\s*(?:de\s+)?(\d{4})\D+(\d{1,2}):(\d\d)/i.exec(s); return m&&MES[m[2].toLowerCase()]!==undefined?new Date(+m[3],MES[m[2].toLowerCase()],+m[1],+m[4],+m[5]).getTime():NaN; }
function csv(t){ const F=[[]]; let c='',q=false; const sep=(t.split('\n')[0].match(/;/g)||[]).length>(t.split('\n')[0].match(/,/g)||[]).length?';':','; for(let i=0;i<t.length;i++){ const x=t[i]; if(q){ if(x==='"'){ if(t[i+1]==='"'){c+='"';i++} else q=false; } else c+=x; } else if(x==='"') q=true; else if(x===sep){F[F.length-1].push(c);c=''} else if(x==='\n'){F[F.length-1].push(c.replace(/\r$/,''));c='';F.push([])} else c+=x; } if(c||F[F.length-1].length) F[F.length-1].push(c); return F.filter(f=>f.length>1); }
/* Lo que cuenta como recurso. Tareas y cuestionarios quedan fuera: son obligatorios. */
const RECURSO=/^(archivo|carpeta|foro|libro|p[áa]gina|url|file|folder|forum|book|page|h5p|glosario|etiqueta|[áa]rea de texto)\b[^:]*:/i;
function leerRegistro(t){
  t=t.replace(/^\ufeff/,''); let F; if(/^\s*[\[{]/.test(t)){ F=JSON.parse(t); while(Array.isArray(F)&&Array.isArray(F[0])&&typeof F[0][0]==='object') F=F[0]; } else { const c=csv(t), h=c.shift(); F=c.map(f=>Object.fromEntries(h.map((k,i)=>[k,f[i]]))); }
  const ks=Object.keys(F[0]||{}), n=k=>k.normalize('NFD').replace(/[\u0300-\u036f\s]/g,'').toLowerCase(), kh=ks.find(k=>/^(hora|time)/.test(n(k))), kn=ks.find(k=>/^(nombrecompleto|userfullname)/.test(n(k))), kc=ks.find(k=>/^(contextodelevento|eventcontext)/.test(n(k)));
  if(!kh||!kn) throw Error('registro'); const u={}, rec={}; let max=0, min=Infinity;
  F.forEach(f=>{ const h=fechaMoodle(f[kh]), q=f[kn]; if(!h||!q||q==='-') return; u[q]=Math.max(u[q]||0,h); max=Math.max(max,h); min=Math.min(min,h);
    const c=String(kc?f[kc]:'').replace(/\s+/g,' ').trim(); if(!RECURSO.test(c)) return; const x=(rec[c]=rec[c]||{})[q]=(rec[c][q]||[]), dia=new Date(h).toLocaleDateString('en-CA'); if(!x.includes(dia)) x.push(dia); });
  if(!max) throw Error('registro'); LOG={u,max,min,rec}; localStorage.setItem('mesa-log',JSON.stringify(LOG));
}

/* ---- uso de los recursos: no pide nada al estudiante, sale del registro ---- */
let HIST=JSON.parse(localStorage.getItem('mesa-historia')||'[]');
const ALTO=.6, BAJO=.25, SALTO=.1;
function recursos(P){
  const L=P.filter(p=>p.lista); if(!LOG?.rec||!L.length) return [];
  const nota=p=>{ const n=p.tc.n+p.ts.n; return n>=4?(p.tc.ok+p.ts.ok)/n:null; }, med=a=>a.reduce((x,y)=>x+y,0)/a.length;
  return Object.entries(LOG.rec).map(([c,q])=>{ const dias=p=>new Set(Object.keys(q).filter(n=>mismo(n,p.nom)).flatMap(n=>q[n])).size, si=L.filter(p=>dias(p)>0), no=L.filter(p=>!dias(p));
    const a=si.map(nota).filter(x=>x!==null), b=no.map(nota).filter(x=>x!==null), uso=si.length/L.length;
    return {c,uso,n:si.length,vuelven:si.filter(p=>dias(p)>1).length,dif:a.length>=MIN_PAR&&b.length>=MIN_PAR?med(a)-med(b):null}; }).sort((a,b)=>b.uso-a.uso);
}
/* Guarda una lectura por día de registro, para ver si el uso sube, baja o se estabiliza. */
function anotarUso(){ const u=recursos(personas()); if(!u.length) return; HIST=HIST.filter(h=>h.f!==LOG.max).concat({f:LOG.max,n:LISTA.length,uso:Object.fromEntries(u.map(x=>[x.c,x.uso]))}).sort((a,b)=>a.f-b.f).slice(-12); localStorage.setItem('mesa-historia',JSON.stringify(HIST)); }
function hojaRecursos(P){
  const u=recursos(P), H=['<h3>Qué recursos usan y cuáles no</h3>'];
  if(!u.length) return H[0]+'<p>Suelta arriba el registro de Moodle (Informes, Registros) y guarda la lista de matriculados. El estudiante no tiene que hacer nada.</p>';
  const N=P.filter(p=>p.lista).length, ant=HIST.filter(h=>h.f<LOG.max).pop(), F=x=>new Date(x).toLocaleDateString('es-EC'), g=(f)=>u.filter(f).map(x=>x.c);
  H.push(`<p>Registro del ${F(LOG.min)} al ${F(LOG.max)}, ${N} matriculados.</p><div style="overflow:auto"><table class="mesa hoja3"><thead><tr><th>Recurso</th><th>Lo abrieron</th><th>Volvieron otro día</th><th>Cambio</th><th>A quienes lo abren</th></tr></thead><tbody>`+u.map(x=>{ const v=ant?.uso[x.c], d=v===undefined?null:x.uso-v; return `<tr><td>${esc(x.c)}</td><td>${x.n} de ${N}</td><td>${x.vuelven}</td><td>${d===null?'primera lectura':Math.abs(d)<SALTO?'estable':(d>0?'sube':'baja')+', antes '+pct(v)}</td><td>${x.dif===null?'faltan datos':x.dif>=.15?'les va mejor':x.dif<=-.15?'les va peor':'les va igual'}</td></tr>`; }).join('')+'</tbody></table></div>');
  const plan=[['Mantener',x=>x.uso>=ALTO,'La mayoría lo usa.'],['Darle entrada',x=>x.uso<ALTO&&x.uso>=BAJO,'Úsalo dos minutos en clase o enlázalo desde la tarea que lo necesita.'],['Revisar',x=>x.uso<BAJO,'Pregunta a dos estudiantes por qué no lo abren antes de retirarlo. Si aún no toca ese tema, espera.']];
  H.push('<p><b>Plan de ajuste</b></p><ul>'+plan.map(([t,f,q])=>{ const l=g(f); return l.length?`<li><b>${t} (${l.length}):</b> ${lee(l,6)}. ${q}</li>`:''; }).join('')+'</ul>');
  H.push('<p>Abrir no es aprender: quizá los más aplicados abren todo. El registro tampoco ve lo que está dentro de una tarjeta, como la revista, los videos o los mundos 3D, porque Moodle no anota esos clics.</p>');
  return H.join('');
}

/* ---- reunir a cada persona ---- */
function personas(){
  const P=LISTA.map(n=>({nom:n,ced:'',reg:[],lista:true}));
  R.filter(r=>r.luz!=='rojo'&&r.d&&!r.sinNombre).forEach(r=>{ let p=(r.ced&&P.find(x=>x.ced===r.ced))||(()=>{ const c=P.filter(x=>(!x.ced||!r.ced)&&mismo(x.nom,r.nom)); return c.length===1?c[0]:null; })();
    if(!p) P.push(p={nom:r.nom,ced:'',reg:[],lista:false}); if(r.ced) p.ced=r.ced; p.reg.push(r); });
  P.forEach(p=>{ p.casa={}; p.clase={}; p.reg.forEach(r=>Object.entries(r.d.dim).forEach(([k,x])=>suma(p[r.d.modo],k,x.ok,x.n)));
    const tot=o=>Object.values(o).reduce((a,x)=>par(a.ok+x.ok,a.n+x.n),par(0,0)); p.tc=tot(p.casa); p.ts=tot(p.clase); p.perfil=perfil(p.tc.n>=4?p.tc.ok/p.tc.n:null,p.ts.n>=4?p.ts.ok/p.ts.n:null);
    if(LOG){ const u=Object.keys(LOG.u).filter(n=>mismo(n,p.nom)); p.ult=u.length?Math.max(...u.map(n=>LOG.u[n])):0; } });
  return P;
}
const PERFIL={andamio:['Le sirve','Resuelve bien en casa y también sin IA.'],muleta:['Se apoya demasiado','En casa resuelve bien; sin IA, no todavía.'],estorbo:['Le estorba o le falta tiempo','Sin IA resuelve bien; en casa sale peor.'],base:['Falta base','Le cuesta en casa y en clase.']};
function perfil(c,s){ return c===null||s===null?null:c>=CORTE?(s>=CORTE?'andamio':'muleta'):(s>=CORTE?'estorbo':'base'); }
const pct=x=>Math.round(100*x)+' %';
const debil=o=>Object.entries(o).filter(([,x])=>x.ok/x.n<CORTE).sort((a,b)=>a[1].ok/a[1].n-b[1].ok/b[1].n)[0]?.[0];
const lee=(a,n=8)=>a.length<=n?a.map(esc).join(' · '):a.slice(0,n).map(esc).join(' · ')+` y ${a.length-n} más`;

function pintarHoja(){
  const P=personas(), con=P.filter(p=>p.reg.length), ctl=P.filter(p=>p.ts.n), H=[];
  if(!con.length&&!LOG){ $('#hoja').innerHTML='<p>Todavía no hay evidencia. Suelta arriba las entregas o pega los códigos, y esta hoja se arma sola.</p>'; return; }
  H.push(`<p class="grande">Hay evidencia de <b>${con.length}</b>${LISTA.length?` de ${P.filter(p=>p.lista).length} matriculados`:' estudiantes'}; <b>${ctl.length}</b> con control en clase.</p>`);
  /* La misma destreza en las mismas personas. */
  const filas=Object.keys(DIM).map(k=>{ const pares=P.filter(p=>p.casa[k]&&p.clase[k]), sc=P.filter(p=>p.clase[k]), m=(l,q)=>l.length?l.reduce((a,p)=>a+p[q][k].ok/p[q][k].n,0)/l.length:null;
    return {k,n:pares.length,c:m(pares,'casa'),s:m(pares,'clase'),nc:sc.length,sc:m(sc,'clase')}; });
  const flojas=filas.filter(f=>f.nc>=MIN_PAR&&f.sc<CORTE).sort((a,b)=>a.sc-b.sc);
  const ap={}; P.forEach(p=>p.reg.forEach(r=>Object.entries(r.d.ap||{}).forEach(([t,ok])=>suma(ap,t,ok,1)))); const duros=Object.entries(ap).filter(([,x])=>x.n>=MIN_PAR&&x.ok/x.n<CORTE).sort((a,b)=>a[1].ok/a[1].n-b[1].ok/b[1].n).slice(0,3);
  H.push('<h3>Qué hacer en la próxima clase</h3>');
  if(flojas.length) H.push(`<p><b>${DIM[flojas[0].k].n}.</b> Sin IA acierta el ${pct(flojas[0].sc)} (${flojas[0].nc} estudiantes). ${DIM[flojas[0].k].haz}</p>`);
  if(duros.length) H.push('<p><b>Temas del autocontrol que más fallaron:</b></p><ul>'+duros.map(([t,x])=>`<li>${esc(t)}: aciertan ${x.ok} de ${x.n}</li>`).join('')+'</ul>');
  if(!flojas.length&&!duros.length) H.push(ctl.length>=MIN_PAR||Object.values(ap).some(x=>x.n>=MIN_PAR)?`<p>Con lo que hay, ninguna destreza baja del ${pct(CORTE)}. Avanza según lo previsto.</p>`:`<p>Aún no hay datos suficientes para recomendar algo: hacen falta al menos ${MIN_PAR} estudiantes.</p>`);
  H.push('<h3>A quién preguntar</h3>');
  const ord={muleta:0,base:1,estorbo:2}, aq=P.filter(p=>p.perfil&&p.perfil!=='andamio').sort((a,b)=>ord[a.perfil]-ord[b.perfil]||a.ts.ok/a.ts.n-b.ts.ok/b.ts.n).slice(0,5);
  H.push(aq.length?aq.map(p=>{ const k=debil(p.clase)||debil(p.casa)||'norma'; return `<p><b>${esc(p.nom)}.</b> ${PERFIL[p.perfil][1]} En casa ${p.tc.ok} de ${p.tc.n}; sin IA ${p.ts.ok} de ${p.ts.n}. Pregúntale: «${DIM[k].q}»</p>`; }).join(''):'<p>Nadie destaca todavía. Hace falta que una misma persona tenga trabajos de casa y un control en clase.</p>');
  H.push('<h3>Dónde ayudó la IA y dónde no</h3><div style="overflow:auto"><table class="mesa hoja3"><thead><tr><th>Destreza</th><th>En casa, con IA permitida</th><th>En clase, sin IA</th><th>Lectura</th></tr></thead><tbody>'+filas.map(f=>{ const x=f.n>=MIN_PAR?perfil(f.c,f.s):null; return `<tr><td><b>${DIM[f.k].n}</b></td><td>${f.n?pct(f.c):'sin datos'}</td><td>${f.n?pct(f.s):f.nc?pct(f.sc)+` (${f.nc} est., sin comparar)`:'sin datos'}</td><td>${x?`<b>${PERFIL[x][0]}.</b> ${f.n} estudiantes comparados`:`Datos insuficientes: ${f.n} de ${MIN_PAR} estudiantes comparables`}</td></tr>`; }).join('')+'</tbody></table></div><p>Es un indicio, no una prueba: en casa la IA está permitida, pero no se sabe si cada uno la usó. Las tareas de casa y los controles tampoco son idénticos.</p>');
  const citas=R.filter(r=>r.luz!=='rojo'&&r.d&&((r.d.malos||[]).length||(r.d.ver||[]).length));
  if(citas.length) H.push('<h3>Citas que conviene abrir</h3>'+citas.map(r=>`<p><b>${esc(r.nom)}</b>, ${esc(r.act)}. ${r.d.malos?.length?'No pueden existir: '+lee(r.d.malos)+'. ':''}${r.d.ver?.length?'Fuera del catálogo del aula, pueden ser reales: '+lee(r.d.ver)+'.':''}</p>`).join(''));
  if(LISTA.length){ const L=P.filter(p=>p.lista), sin=L.filter(p=>!p.reg.length).map(p=>p.nom); H.push(`<h3>Quién no aparece</h3>`);
    if(LOG){ const no=L.filter(p=>!p.ult||LOG.max-p.ult>7*864e5).map(p=>p.nom); H.push(`<p><b>Sin entrar en los 7 días previos al ${new Date(LOG.max).toLocaleDateString('es-EC')} (${no.length}):</b> ${no.length?lee(no,30):'nadie'}.</p>`); }
    H.push(`<p><b>Sin ninguna evidencia en la Mesa (${sin.length}):</b> ${sin.length?lee(sin,30):'nadie'}.</p>`); const f=P.filter(p=>!p.lista).map(p=>p.nom); if(f.length) H.push(`<p><b>No coinciden con la lista, revisa el nombre:</b> ${lee(f,30)}.</p>`); }
  H.push(hojaRecursos(P));
  const ab=R.filter(r=>r.d?.abiertas?.length&&r.luz!=='rojo'); 
  H.push('<details><summary>Ver estudiante por estudiante</summary><div style="overflow:auto"><table class="mesa hoja3"><thead><tr><th>Estudiante</th><th>En casa</th><th>Sin IA</th><th>Lectura</th><th>IA declarada</th></tr></thead><tbody>'+con.sort((a,b)=>a.nom.localeCompare(b.nom)).map(p=>`<tr><td>${esc(p.nom)}</td><td>${p.tc.n?p.tc.ok+' de '+p.tc.n:'—'}</td><td>${p.ts.n?p.ts.ok+' de '+p.ts.n:'—'}</td><td>${p.perfil?PERFIL[p.perfil][0]:'Aún sin datos para comparar'}</td><td>${p.reg.some(r=>r.d.ia==='si')?'Sí':p.reg.some(r=>r.d.ia==='no')?'No':'—'}</td></tr>`).join('')+'</tbody></table></div></details>');
  if(ab.length) H.push('<details><summary>Leer cómo comprobaría cada uno una sentencia</summary>'+ab.map(r=>`<p><b>${esc(r.nom)}:</b> ${esc(r.d.abiertas.join(' '))}</p>`).join('')+'</details>');
  let i=0; $('#hoja').innerHTML=H.join('').replace(/<h3>/g,()=>`<h3>${++i}. `);
}
$('#lista').value=LISTA.join('\n');
$('#glista').onclick=()=>{ LISTA=$('#lista').value.split('\n').map(x=>x.replace(/[^\p{L} .'-]/gu,' ').replace(/\s+/g,' ').trim()).filter(x=>pals(x).length>1); localStorage.setItem('mesa-lista',JSON.stringify(LISTA)); $('#av2').textContent=LISTA.length+' estudiantes en la lista.'; anotarUso(); pintarHoja(); };
$('#imp').onclick=()=>{ document.body.classList.add('solo-hoja'); print(); document.body.classList.remove('solo-hoja'); };
pintar();
