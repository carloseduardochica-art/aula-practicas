/* PDF mínimo sin librerías (Helvetica, WinAnsi) para las actas del aula.
   Uso: const A = ActaPDF(); A.T('texto', 10, true); A.B(); A.descargar(pie, titulo, archivo); */
window.ActaPDF = function(){
  function latin(s){ return String(s).replace(/[“”«»]/g,'"').replace(/[‘’]/g,"'").replace(/[–—]/g,'-').replace(/…/g,'...').replace(/→/g,'->').split('').map(c=>c.charCodeAt(0)<256?c:'?').join(''); }
  function envolver(t,max){ const out=[]; String(t).split('\n').forEach(par=>{ let l=''; par.split(/\s+/).forEach(w=>{ if((l+' '+w).trim().length>max){ if(l) out.push(l); l=w; } else l=(l+' '+w).trim(); }); out.push(l); }); return out; }
  const L=[];
  const api={
    latin,
    T(t,s=10,b=false,max=100){ envolver(latin(t),max).forEach(x=>L.push([x,s,b])); },
    B(){ L.push(['',6,false]); },
    descargar(pie,titulo,archivo){
      const limpia=s=>latin(s).replace(/[()\\]/g,'');
      const pages=[]; let y=800,cur=[];
      L.forEach(([t,s,b])=>{ const lh=s+4; if(y-lh<50){ pages.push(cur); cur=[]; y=800; } cur.push([t,s,b,y]); y-=lh; }); pages.push(cur);
      const objs=[]; const add=o=>{ objs.push(o); return objs.length; };
      const fR=add('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>');
      const fB=add('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>');
      const pagesId=objs.length+1; objs.push(null); const kids=[];
      pages.forEach((p,pi)=>{ let s='BT\n';
        p.forEach(([t,sz,b,yy])=>{ const e=t.replace(/\\/g,'\\\\').replace(/\(/g,'\\(').replace(/\)/g,'\\)'); s+=`/${b?'F2':'F1'} ${sz} Tf 1 0 0 1 50 ${yy} Tm (${e}) Tj\n`; });
        s+=`/F1 8 Tf 1 0 0 1 50 30 Tm (${limpia(pie)} - pagina ${pi+1} de ${pages.length}) Tj\nET`;
        const c=add(`<< /Length ${s.length} >>\nstream\n${s}\nendstream`);
        kids.push(add(`<< /Type /Page /Parent ${pagesId} 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 ${fR} 0 R /F2 ${fB} 0 R >> >> /Contents ${c} 0 R >>`)); });
      objs[pagesId-1]=`<< /Type /Pages /Kids [${kids.map(k=>k+' 0 R').join(' ')}] /Count ${kids.length} >>`;
      const cat=add(`<< /Type /Catalog /Pages ${pagesId} 0 R >>`);
      const info=add(`<< /Title (${limpia(titulo)}) /Producer (aula-practicas) >>`);
      let pdf='%PDF-1.4\n'; const off=[];
      objs.forEach((o,i)=>{ off.push(pdf.length); pdf+=`${i+1} 0 obj\n${o}\nendobj\n`; });
      const x=pdf.length;
      pdf+=`xref\n0 ${objs.length+1}\n0000000000 65535 f \n`+off.map(o=>String(o).padStart(10,'0')+' 00000 n \n').join('');
      pdf+=`trailer\n<< /Size ${objs.length+1} /Root ${cat} 0 R /Info ${info} 0 R >>\nstartxref\n${x}\n%%EOF`;
      const bytes=new Uint8Array(pdf.length); for(let i=0;i<pdf.length;i++) bytes[i]=pdf.charCodeAt(i)&255;
      const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([bytes],{type:'application/pdf'}));
      a.download=archivo; document.body.appendChild(a); a.click(); a.remove();
    }
  };
  return api;
};
