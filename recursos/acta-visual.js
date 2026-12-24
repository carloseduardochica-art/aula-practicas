/* =====================================================================
   Acta institucional en PDF, maquetada y sin librerías (Helvetica, WinAnsi).
   El texto va sin comprimir para que la Mesa del docente lo pueda leer.
   Uso:
     const A = await ActaVisual({pie:'Nombre - cédula'});
     A.portada({...}); A.rubrica([...]); A.organizador({...}); A.titulo('...'); A.parrafo('...');
     A.reservar(60);                      // deja sitio para la cadena
     const huella = await A.huella();     // resumen de todo el texto anterior
     A.cerrar(cadena, codigo);  A.descargar('archivo.pdf','título');
   ===================================================================== */
(function(){
const ANCHOS={"r":[278,278,355,556,556,889,667,191,333,333,389,584,278,333,278,278,556,556,556,556,556,556,556,556,556,556,278,278,584,584,584,556,1015,667,667,722,722,667,611,778,722,278,500,667,556,833,722,778,667,778,722,667,611,722,667,944,667,667,611,278,278,278,469,556,333,556,556,500,556,556,278,556,556,222,222,500,222,833,556,556,556,556,333,500,278,556,500,722,500,500,500,334,260,334,584,350,556,350,222,556,333,1000,556,556,333,1000,667,333,1000,350,611,350,350,222,222,333,333,350,556,1000,333,1000,500,333,944,350,500,667,278,333,556,556,556,556,260,556,333,737,370,556,584,333,737,333,400,584,333,333,333,556,537,278,333,333,365,556,834,834,834,611,667,667,667,667,667,667,1000,722,667,667,667,667,278,278,278,278,722,722,778,778,778,778,778,584,778,722,722,722,722,667,667,611,556,556,556,556,556,556,889,500,556,556,556,556,278,278,278,278,556,556,556,556,556,556,556,584,611,556,556,556,556,500,556,500],"b":[278,333,474,556,556,889,722,238,333,333,389,584,278,333,278,278,556,556,556,556,556,556,556,556,556,556,333,333,584,584,584,611,975,722,722,722,722,667,611,778,722,278,556,722,611,833,722,778,667,778,722,667,611,722,667,944,667,667,611,333,278,333,584,556,333,556,611,556,611,556,333,611,611,278,278,556,278,889,611,611,611,611,389,556,333,611,556,778,556,556,500,389,280,389,584,350,556,350,278,556,500,1000,556,556,333,1000,667,333,1000,350,611,350,350,278,278,500,500,350,556,1000,333,1000,556,333,944,350,500,667,278,333,556,556,556,556,280,556,333,737,370,556,584,333,737,333,400,584,333,333,333,611,556,278,333,333,365,556,834,834,834,611,722,722,722,722,722,722,1000,722,667,667,667,667,278,278,278,278,722,722,778,778,778,778,778,584,778,722,722,722,722,667,667,611,556,556,556,556,556,556,889,556,556,556,556,556,278,278,278,278,611,611,611,611,611,611,611,584,611,611,611,611,611,556,611,556]};
const TINTA='.1 .1 .12', GRIS='.42 .42 .45', CREMA='.985 .97 .945', AMAR='1 .82 .25', BLANCO='1 1 1', LINEA='.82 .78 .74';
const BASE=document.currentScript.src.replace(/[^\/]*$/,'')+'institucional/';
function latin(s){ return String(s).normalize('NFC').replace(/[“”«»]/g,'"').replace(/[‘’]/g,"'").replace(/[–—]/g,'-').replace(/…/g,'...').replace(/→/g,'->').replace(/[\u0000-\u001f\u007f-\u009f\u00a0\u202f]/g,' ').split('').map(c=>c.charCodeAt(0)<256?c:'?').join(''); }
function ancho(t,s,b){ const w=b?ANCHOS.b:ANCHOS.r; let n=0; for(let i=0;i<t.length;i++) n+=w[t.charCodeAt(i)-32]||278; return n*s/1000; }
function partir(t,max,s,b){
  const out=[]; let l='';
  latin(t).split(/\s+/).filter(Boolean).forEach(p=>{
    while(ancho(p,s,b)>max){ let k=p.length-1; while(k>1&&ancho(p.slice(0,k),s,b)>max) k--; if(l){ out.push(l); l=''; } out.push(p.slice(0,k)); p=p.slice(k); }
    const x=l?l+' '+p:p; if(ancho(x,s,b)>max){ out.push(l); l=p; } else l=x; });
  if(l) out.push(l); return out;
}
async function jpg(url){
  try{ const r=await fetch(BASE+url); if(!r.ok) return null; const u=new Uint8Array(await r.arrayBuffer());
    for(let i=2;i<u.length;){ if(u[i]!==0xFF) return null; const m=u[i+1], n=u[i+2]*256+u[i+3]; if(m>=0xC0&&m<=0xC2) return {u,h:u[i+5]*256+u[i+6],w:u[i+7]*256+u[i+8],gris:u[i+9]===1}; i+=2+n; }
  }catch(e){} return null;
}
async function sha(t){ const b=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(t)); return [...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('').slice(0,16).toUpperCase(); }

window.ActaVisual=async function(cfg){
  const [logo,sello]=await Promise.all([jpg('logo-ucacue.jpg'),jpg('sello-aula.jpg')]);
  const GUINDA=cfg.verde?'.114 .341 .322':'.545 .102 .169';   // guinda en el Bloque 1, verde en el Bloque 2
  const pags=[], textos=[]; let P=null, y=0, codigo='';
  const M=46;
  const op=s=>P.ops.push(s);
  /* Todo texto pasa por aquí: lo dibuja y lo suma a la huella. */
  function txt(t,x,yy,s,o={}){
    t=latin(t); if(!t) return; textos.push(t);
    const w=ancho(t,s,o.b), px=o.al==='c'?x-w/2:o.al==='d'?x-w:x, e=t.replace(/\\/g,'\\\\').replace(/\(/g,'\\(').replace(/\)/g,'\\)');
    op(`BT ${o.c||TINTA} rg /${o.b?'F2':'F1'} ${s} Tf 1 0 0 1 ${px.toFixed(2)} ${yy.toFixed(2)} Tm (${e}) Tj ET`);
  }
  const caja=(x,yy,w,h,rell,borde,g=1)=>op(`${rell?rell+' rg ':''}${borde?borde+' RG '+g+' w ':''}${x.toFixed(2)} ${yy.toFixed(2)} ${w.toFixed(2)} ${h.toFixed(2)} re ${rell&&borde?'B':rell?'f':'S'}`);
  const linea=(x1,y1,x2,y2,c,g)=>op(`${c} RG ${g} w ${x1} ${y1} m ${x2} ${y2} l S`);
  function circulo(x,yy,r,c){ const k=r*.5523; op(`${c} rg ${x+r} ${yy} m ${x+r} ${yy+k} ${x+k} ${yy+r} ${x} ${yy+r} c ${x-k} ${yy+r} ${x-r} ${yy+k} ${x-r} ${yy} c ${x-r} ${yy-k} ${x-k} ${yy-r} ${x} ${yy-r} c ${x+k} ${yy-r} ${x+r} ${yy-k} ${x+r} ${yy} c f`); }
  const imagen=(n,x,yy,w,h)=>op(`q ${w} 0 0 ${h} ${x} ${yy} cm /${n} Do Q`);
  function flecha(x1,y1,x2,y2){ linea(x1,y1,x2,y2,GUINDA,2.2); const a=Math.atan2(y2-y1,x2-x1), p=(d,r)=>`${(x2+r*Math.cos(a+d)).toFixed(2)} ${(y2+r*Math.sin(a+d)).toFixed(2)}`; op(`${GUINDA} rg ${p(0,5)} m ${p(2.4,7)} l ${p(-2.4,7)} l f`); }
  function pagina(ap){ P={ops:[],w:ap?842:595,h:ap?595:842}; pags.push(P); y=P.h-40; }
  function cabeza(){
    if(logo) imagen('Lg',M,y-14,86,86*logo.h/logo.w);
    txt(cfg.corto,P.w-M,y+3,8.5,{al:'d',b:1,c:GUINDA}); txt(cfg.pie,P.w-M,y-8,8,{al:'d',c:GRIS});
    linea(M,y-20,P.w-M,y-20,GUINDA,1.2); y-=38;
  }
  const sitio=h=>{ if(y-h<52){ pagina(P.w>P.h); cabeza(); } };

  const A={
    portada(d){
      pagina(false); const W=P.w-2*M;
      if(logo) imagen('Lg',M,y-46,172,172*logo.h/logo.w);
      if(sello) imagen('Sl',P.w-M-84,y-62,84,84);
      const cx=M+186; txt('UNIVERSIDAD CATÓLICA DE CUENCA',cx,y-4,11.6,{b:1,c:GUINDA});
      d.membrete.forEach((t,i)=>txt(t,cx,y-19-i*11.5,8.3,{c:GRIS}));
      y-=76; caja(M,y,W,3,GUINDA); caja(M,y-3,W,1,AMAR);
      y-=48; caja(M,y,W,36,GUINDA); txt(d.titulo,M+14,y+20,14,{b:1,c:BLANCO}); txt(d.subtitulo,M+14,y+7,9,{c:BLANCO});
      y-=12; const h=104, wn=138, wd=W-wn-10; caja(M,y-h,wd,h,CREMA,LINEA,.8);
      d.datos.forEach(([k,v],i)=>{ const yy=y-17-i*17; txt(k,M+12,yy,8,{b:1,c:GUINDA}); partir(v,wd-104,i?9:10.5,!i).slice(0,1).forEach(t=>txt(t,M+92,yy,i?9:10.5,{b:!i})); });
      const nx=M+wd+10; caja(nx,y-h,wn,h,BLANCO,GUINDA,2); caja(nx,y-20,wn,20,GUINDA); txt('NOTA PREVIA',nx+wn/2,y-14,10.5,{b:1,al:'c',c:BLANCO});
      txt(d.nota,nx+wn/2,y-60,34,{b:1,al:'c',c:GUINDA}); txt(`sobre ${d.sobre||10} puntos`,nx+wn/2,y-74,8.5,{al:'c'}); txt('Referencial. La nota definitiva',nx+wn/2,y-88,7.5,{al:'c',c:GRIS}); txt('la pone el docente.',nx+wn/2,y-97,7.5,{al:'c',c:GRIS});
      y-=h+22; caja(M,y-8,W,22,'.1 .1 .12'); P.codigo={x:M+12,y:y-1}; y-=26;
    },
    rubrica(c){
      const W=P.w-2*M; txt('Criterio',M+8,y,8.5,{b:1,c:GUINDA}); txt('Nota previa',P.w-M-8,y,8.5,{b:1,c:GUINDA,al:'d'}); y-=6; linea(M,y,P.w-M,y,GUINDA,1);
      c.forEach(([n,m,s])=>{ y-=15; txt(n,M+8,y,9.5); caja(M+230,y-1,190,8,'.93 .91 .88'); if(s>0) caja(M+230,y-1,190*s/m,8,GUINDA); txt(`${s} / ${m}`,P.w-M-8,y,9.5,{b:1,al:'d'}); linea(M,y-5,P.w-M,y-5,LINEA,.5); }); y-=22;
    },
    /* Organizador: ocho nodos en serpentina, en una hoja apaisada. */
    organizador(d){
      pagina(true); cabeza(); const W=P.w-2*M, n=d.nodos;
      caja(M,y-18,W,28,GUINDA); txt(d.titulo,P.w/2,y-8,12.5,{b:1,al:'c',c:BLANCO}); y-=30;
      if(d.tesis){ let L=partir('Tesis: '+d.tesis,W-16,8.5); if(L.length>3){ L=L.slice(0,3); L[2]='(sigue en la primera página)'; } const h=L.length*11+7; caja(M,y+6-h,W,h,CREMA,LINEA,.8); L.forEach((t,k)=>txt(t,M+8,y-5-k*11,8.5)); y-=h+4; }
      const g=20, bw=(W-3*g)/4, gy=24, bh=(y-48-gy)/2;
      const pos=i=>{ const f=i<4?0:1, c=f?7-i:i; return [M+c*(bw+g),y-bh-f*(bh+gy)]; };
      n.forEach((m,i)=>{ const [x,b]=pos(i); if(i<3) flecha(x+bw+1,b+bh/2,x+bw+g-7,b+bh/2); else if(i===3) flecha(x+bw/2,b-1,x+bw/2,b-gy+7); else if(i<7) flecha(x-1,b+bh/2,x-g+7,b+bh/2); });
      n.forEach((m,i)=>{
        const [x,b]=pos(i), tit=partir(m.t,bw-40,9,true).slice(0,2);
        caja(x,b,bw,bh,BLANCO,GUINDA,1.4); caja(x,b+bh-28,bw,28,GUINDA); circulo(x+16,b+bh-14,9.5,AMAR); txt(String(i+1),x+16,b+bh-17.5,10.5,{b:1,al:'c'});
        tit.forEach((t,k)=>txt(t,x+32,b+bh-(tit.length>1?12:17)-k*10.5,9,{b:1,c:BLANCO}));
        caja(x+.7,b+.7,bw-1.4,31,CREMA); partir(m.norma,bw-14,8,true).slice(0,1).forEach(t=>txt(t,x+7,b+19,8,{b:1,c:GUINDA})); txt('Clase: min '+m.min,x+7,b+8,7.5,{c:GRIS}); if(m.sello) txt(m.sello,x+bw-7,b+8,7,{b:1,al:'d',c:m.bien?'.11 .48 .23':GUINDA});
        const cx=m.nexo?partir(`Conecta con ${i+2}: ${m.nexo}`,bw-14,7,true):[]; if(cx.length>2){ cx.length=2; cx[1]=cx[1].slice(0,-3)+'...'; }
        const ph=cx.length?cx.length*8.5+5:0; if(ph){ linea(x+7,b+31+ph,x+bw-7,b+31+ph,LINEA,.6); cx.forEach((t,k)=>txt(t,x+7,b+31+ph-9-k*8.5,7,{b:1,c:GRIS})); }
        const hueco=bh-28-31-12-ph; let s=9, L=partir(m.texto,bw-14,s); while(s>6.5&&L.length*(s+2)>hueco){ s-=.5; L=partir(m.texto,bw-14,s); }
        const cab=Math.floor(hueco/(s+2)); if(L.length>cab){ L=L.slice(0,cab); L[cab-1]='(sigue en el texto completo)'; }
        L.forEach((t,k)=>txt(t,x+7,b+bh-28-6-s-k*(s+2)+2,s));
      });
      y=0;
    },
    nueva(){ pagina(false); cabeza(); },
    titulo(t){ sitio(60); y-=6; caja(M,y-5,4,16,GUINDA); txt(t,M+11,y,12,{b:1,c:GUINDA}); y-=20; },
    sub(t,s=10){ sitio(40); partir(t,P.w-2*M,s,true).forEach(l=>{ txt(l,M,y,s,{b:1}); y-=s+4; }); },
    parrafo(t,s=9.5,o={}){ const x=M+(o.sangria||0); partir(t,P.w-M-x,s,o.b).forEach(l=>{ sitio(s+4); txt(l,x,y,s,o); y-=s+3.8; }); y-=o.sep===undefined?5:o.sep; },
    reservar(h){ sitio(h); },
    huella(){ return sha(textos.join('').replace(/\s+/g,'')); },
    cerrar(cad,cod){
      codigo=cod; y-=6; linea(M,y+8,P.w-M,y+8,LINEA,.8); y-=4;
      txt('Cadena verificable (la Mesa del docente recalcula el código con ella):',M,y,8.5,{b:1}); y-=12;
      partir(cad,P.w-2*M,7.5).forEach(l=>{ txt(l,M,y,7.5); y-=10; });
      P=pags[0]; txt('Código de verificación: '+cod,P.codigo.x,P.codigo.y,11.5,{b:1,c:AMAR});
      pags.forEach((p,i)=>{ P=p; linea(M,40,P.w-M,40,LINEA,.6); txt(`${cfg.pie.replace(/[()\\]/g,'')} - codigo ${cod} - página ${i+1} de ${pags.length}`,M,28,7.5,{c:GRIS}); });
    },
    descargar(archivo,titulo){
      const objs=[], add=o=>{ objs.push(o); return objs.length; }, enc='/Encoding /WinAnsiEncoding';
      const f1=add(`<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica ${enc} >>`), f2=add(`<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold ${enc} >>`);
      const arbol=objs.push(null), res=objs.push(null), kids=pags.map(p=>{ const s=p.ops.join('\n'), c=add(`<< /Length ${s.length} >>\nstream\n${s}\nendstream`);
        return add(`<< /Type /Page /Parent ${arbol} 0 R /MediaBox [0 0 ${p.w} ${p.h}] /Resources ${res} 0 R /Contents ${c} 0 R >>`); });
      /* Las imágenes van al final: sus bytes no estorban al lector de la Mesa. */
      const im=[['Lg',logo],['Sl',sello]].filter(x=>x[1]).map(([n,j])=>{ let s=''; j.u.forEach(b=>s+=String.fromCharCode(b)); return `/${n} ${add(`<< /Type /XObject /Subtype /Image /Width ${j.w} /Height ${j.h} /ColorSpace /${j.gris?'DeviceGray':'DeviceRGB'} /BitsPerComponent 8 /Filter /DCTDecode /Length ${s.length} >>\nstream\n${s}\nendstream`)} 0 R`; });
      objs[res-1]=`<< /Font << /F1 ${f1} 0 R /F2 ${f2} 0 R >> /XObject << ${im.join(' ')} >> >>`; objs[arbol-1]=`<< /Type /Pages /Kids [${kids.map(k=>k+' 0 R').join(' ')}] /Count ${kids.length} >>`;
      const cat=add(`<< /Type /Catalog /Pages ${arbol} 0 R >>`), info=add(`<< /Title (${latin(titulo).replace(/[()\\]/g,'')}) /Subject (${codigo}) /Producer (aula-practicas) >>`);
      let pdf='%PDF-1.4\n'; const off=[]; objs.forEach((o,i)=>{ off.push(pdf.length); pdf+=`${i+1} 0 obj\n${o}\nendobj\n`; }); const x=pdf.length;
      pdf+=`xref\n0 ${objs.length+1}\n0000000000 65535 f \n`+off.map(o=>String(o).padStart(10,'0')+' 00000 n \n').join('')+`trailer\n<< /Size ${objs.length+1} /Root ${cat} 0 R /Info ${info} 0 R >>\nstartxref\n${x}\n%%EOF`;
      const u=new Uint8Array(pdf.length); for(let i=0;i<pdf.length;i++) u[i]=pdf.charCodeAt(i)&255;
      const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([u],{type:'application/pdf'})); a.download=archivo; document.body.appendChild(a); a.click(); a.remove();
    }
  };
  return A;
};
})();
