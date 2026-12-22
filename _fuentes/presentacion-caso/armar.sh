#!/bin/sh
# Arma presentacion-caso/index.html en un solo archivo (three.js 0.160 incluido, sin CDN).
# Uso: npm i three@0.160.0 esbuild  &&  sh armar.sh
set -e
cd "$(dirname "$0")"
npx esbuild mundo.js --bundle --minify --format=iife --charset=utf8 --legal-comments=inline --outfile=/tmp/mundo.min.js
python3 - <<'P'
t=open('plantilla.html',encoding='utf8').read();a=open('/tmp/mundo.min.js',encoding='utf8').read().replace('</script','<\\/script')
import os;os.makedirs('../../presentacion-caso',exist_ok=True)
open('../../presentacion-caso/index.html','w',encoding='utf8').write(t.replace('/*APP*/',a))
P
