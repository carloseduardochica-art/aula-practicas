/* =====================================================================
   Lector de citas del aula: encuentra artículos y sentencias en un texto y
   dice si se corresponden con el tema. No usa IA ni internet.

   Estados de un artículo:
     corresponde  está en la lista del tema
     mirar        existe o puede existir, pero no está en la lista del tema
     no-existe    el número pasa del último artículo de ese cuerpo normativo
     sin-cuerpo   dice «art. 14» y no dice de qué norma
   Estados de una sentencia:
     verificada   leída completa en los cuadernos del docente
     del-aula     citada en el material del aula
     verificar    no está en el catálogo: NO significa que sea falsa
     imposible    se habría resuelto antes de que el caso ingresara
   ===================================================================== */
(function(){
  const CUERPOS = [
    ['MDT',    /\bMDT\b|norma t[ée]cnica|\bdel acuerdo\b|acuerdo (?:ministerial|(?:n[.º°o]*\s*)?0?26\b|2026)/i],
    ['RLOSEP', /reglamento[^,;]{0,40}(?:losep|servicio p[úu]blico)|\bRLOSEP\b|\bRGLOSEP\b/i],
    ['LOGJCC', /\bLOGJCC\b|garant[íi]as jurisdiccionales/i],
    ['CRE',    /\bCRE\b|constituci[óo]n/i],
    ['COGEP',  /\bCOGEP\b|general de procesos/i],
    ['COA',    /\bCOA\b|c[óo]digo org[áa]nico administrativo/i],
    ['LOSEP',  /\bLOSEP\b|servicio p[úu]blico/i]
  ];
  const ULTIMO = { CRE:444, LOGJCC:202, COGEP:439, MDT:84 };   // solo donde el total es seguro
  const r = (a,b)=>Array.from({length:b-a+1},(_,i)=>a+i);
  /* Temas del Taller 1 (un nodo del mapa cada uno), Taller 2 (un vicio) y Despacho (un rol). */
  const TEMAS = {
    T1: [
      { CRE:r(11,83).concat(86,88), LOGJCC:[10,39,40,41] },
      { CRE:[86,88], LOGJCC:[9,39,41] },
      { CRE:[88], LOGJCC:[39,40,41,42] },
      { CRE:[86], LOGJCC:[8,10,13] },
      { CRE:[76,86,168], LOGJCC:[8,14] },
      { CRE:[76,86], LOGJCC:[14,16] },
      { CRE:[76,86], LOGJCC:[15,17,18,19] },
      { CRE:[86], LOGJCC:[21,22,24].concat(r(162,165)) }
    ],
    T2: { MDT:r(3,53).concat(r(80,84)), CRE:[76,82,173,226,229,233], LOSEP:[41,42,43,44,45,46,48,92], RLOSEP:r(90,98), COA:[99,100,105,164,165,185,217,224], COGEP:[300,303,304,306,326] },
    HV: { MDT:r(3,53).concat(r(80,84)), CRE:[11,32,50,76,82,86,93,173,226,229,233,436], LOGJCC:[5,17,18,19,20,21,22].concat(r(52,57),r(67,73),r(162,165)), LOSEP:[22,41,42,43,44,45,46,48,92], RLOSEP:r(90,98), COA:[99,100,105,185].concat(r(330,344)), COGEP:[300,303,304,306,326] }
  };
  const VERIFICADAS = ['679-18-JP/20','1158-17-EP/21','141-14-EP/20','1580-18-EP/23','1116-13-EP/20','2006-18-EP/24'];
  const DEL_AULA = ['365-18-JH/21','2064-14-EP/21','22-22-IN/24','89-19-JD/21','282-13-JP/19','12-23-JC/24','11-18-CN/19','1178-19-JP/21','1754-13-EP/19','2951-17-EP/21','102-13-SEP-CC','55-10-SEP-CC','1-13-SCN-CC','1-16-PJO-CC','34-13-SCN-CC'];

  function cuerpoDe(t){ let mejor=null,pos=1e9; for(const [k,re] of CUERPOS){ const m=re.exec(t); if(m&&m.index<pos){ mejor=k; pos=m.index; } } return mejor; }
  /* Devuelve [{cuerpo, art, txt}] en el orden del texto. */
  function articulos(texto){
    const t=String(texto||''), out=[];
    const re=/\bart(?:[íi]culos?|s?\.|s)?\s*(\d+(?:\.\d+)*(?:\s*(?:,|y|e|a|al)\s*\d+(?:\.\d+)*)*)/gi; const ms=[...t.matchAll(re)];
    ms.forEach((m,i)=>{
      const desde=m.index+m[0].length, hasta=Math.min(desde+110, i+1<ms.length?ms[i+1].index:t.length);
      let c=cuerpoDe(t.slice(desde,hasta));
      if(!c) c=cuerpoDe(t.slice(Math.max(i?ms[i-1].index+ms[i-1][0].length:0,m.index-45),m.index));   // «LOGJCC, art. 14»
      const rango=/(\d+)\s*(?:a|al)\s*(\d+)/i.exec(m[1]);
      const n=[...m[1].matchAll(/(\d+)(?:\.\d+)*/g)].map(x=>+x[1]);
      const nums=rango&&n.length===2&&n[1]>n[0]&&n[1]-n[0]<40 ? r(n[0],n[1]) : n;
      out.push({cuerpo:c, arts:nums, txt:m[0].trim()+(c?' '+c:'')});
    });
    /* «art. 88 y art. 86 de la CRE»: hereda el cuerpo de la cita siguiente. */
    for(let i=out.length-2;i>=0;i--) if(!out[i].cuerpo&&ms[i+1].index-(ms[i].index+ms[i][0].length)<8) out[i].cuerpo=out[i+1].cuerpo;
    return out;
  }
  function estado(c,tema){
    if(!c.cuerpo) return 'sin-cuerpo';
    if(ULTIMO[c.cuerpo]&&c.arts.some(a=>a>ULTIMO[c.cuerpo]||a<1)) return 'no-existe';
    return tema&&tema[c.cuerpo]&&c.arts.some(a=>tema[c.cuerpo].includes(a)) ? 'corresponde' : 'mirar';
  }
  const citas=(texto,tema)=>articulos(texto).map(c=>({...c,estado:estado(c,tema)}));
  /* Un campo «norma» suelto: vale la mejor cita que contenga, salvo que alguna no exista. */
  function campo(texto,tema){
    const t=/\bart/i.test(texto||'')?texto:'art. '+(texto||''); const e=citas(t,tema).map(c=>c.estado);
    if(!e.length) return 'sin-norma';
    return ['no-existe','corresponde','mirar','sin-cuerpo'].find(x=>e.includes(x));
  }
  function sentencias(texto){
    const out=new Map(), t=String(texto||'');
    for(const m of t.matchAll(/\b(\d{1,4})-(\d{2})-([A-Z]{2})[\/-](\d{2})\b/g)){
      const n=`${+m[1]}-${m[2]}-${m[3]}/${m[4]}`;
      out.set(n, VERIFICADAS.includes(n)?'verificada':DEL_AULA.includes(n)?'del-aula':+m[4]<+m[2]?'imposible':'verificar');
    }
    for(const m of t.matchAll(/\b(\d{1,4})-(\d{2})-(SEP|SCN|SIN|PJO|JPO)-CC\b/g)){
      const n=`${+m[1]}-${m[2]}-${m[3]}-CC`; out.set(n, DEL_AULA.includes(n)?'del-aula':'verificar');
    }
    return [...out].map(([n,e])=>({n,estado:e}));
  }
  window.PJCA_NORMAS={articulos,citas,campo,sentencias,TEMAS};
})();
