/* =====================================================================
   Cliente de IA del aula de Prácticas Jurídicas (PJCA).
   Habla con el Worker de Cloudflare del docente (el mismo de aula-mercantil
   y aula-internacional). El Worker guarda la clave de Gemini fuera del
   navegador, solo acepta páginas de carloseduardochica-art.github.io e
   impone modelo, filtros y topes.

   Regla de diseño: la IA NUNCA decide la nota ni los hallazgos. Las reglas
   de cada instrumento deciden; la IA solo pone la voz (preguntas socráticas,
   réplicas de un personaje). Si el Worker falla o tarda, la página sigue
   con las reglas y el acta lo anota.
   ===================================================================== */
(function(){
  const WORKER_URL = 'https://aula-mercantil-ia.carloseduardochica.workers.dev';
  const ESPERA_MS = 20000;

  async function pedir(sistema, mensajes, temp, espera){
    const ctl = new AbortController();
    const t = setTimeout(()=>ctl.abort(), espera||ESPERA_MS);
    try{
      const r = await fetch(WORKER_URL, {
        method:'POST', signal:ctl.signal,
        headers:{'Content-Type':'application/json'},
        body: JSON.stringify({
          systemInstruction:{ parts:[{ text: sistema }] },
          contents: mensajes.map(m=>({ role: m.role||'user', parts:[{ text: m.text }] })),
          generationConfig:{ temperature: temp==null ? 0.4 : temp }
        })
      });
      if(!r.ok) throw new Error('HTTP '+r.status);
      const d = await r.json();
      const partes = (d && d.candidates && d.candidates[0] && d.candidates[0].content && d.candidates[0].content.parts) || [];
      const txt = partes.map(p=>p && typeof p.text==='string' ? p.text : '').join('').trim();
      return txt || null;
    }catch(e){ return null; }
    finally{ clearTimeout(t); }
  }
  window.PJCA_IA = { pedir, url: WORKER_URL };
})();
