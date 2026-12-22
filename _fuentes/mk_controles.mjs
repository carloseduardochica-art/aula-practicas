/* Cifra los controles sin IA. El repositorio es público: aquí solo van los
   archivos cifrados. El banco y las claves se quedan con el docente.
   Uso: node _fuentes/mk_controles.mjs <banco_controles.json>              */
import fs from 'fs'; import {webcrypto as c} from 'crypto'; import path from 'path'; import {fileURLToPath} from 'url';
const raiz=path.join(path.dirname(fileURLToPath(import.meta.url)),'..','controles');
const banco=JSON.parse(fs.readFileSync(process.argv[2],'utf8')), b64=b=>Buffer.from(b).toString('base64');
for(const [n,{clave,...datos}] of Object.entries(banco)){
  const sal=c.getRandomValues(new Uint8Array(16)), iv=c.getRandomValues(new Uint8Array(12));
  const base=await c.subtle.importKey('raw',new TextEncoder().encode(clave.toUpperCase()),'PBKDF2',false,['deriveKey']);
  const k=await c.subtle.deriveKey({name:'PBKDF2',salt:sal,iterations:600000,hash:'SHA-256'},base,{name:'AES-GCM',length:256},false,['encrypt']);
  const x=await c.subtle.encrypt({name:'AES-GCM',iv},k,new TextEncoder().encode(JSON.stringify(datos)));
  fs.writeFileSync(path.join(raiz,`c${n}.json`),JSON.stringify({sal:b64(sal),iv:b64(iv),x:b64(x)}));
  console.log('cifrado',n);
}
