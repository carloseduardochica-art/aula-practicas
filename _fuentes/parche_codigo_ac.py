"""El código del autocontrol lleva, además del total, las respuestas (R...),
las salidas de la página (S...) y minutos de trabajo reales. armar.py lo aplica
al generar; también se puede correr solo sobre las páginas ya armadas:
    python3 _fuentes/parche_codigo_ac.py
"""
from pathlib import Path

PARES = [
 ("      minutos() + 'M',\n      new Date().toISOString().slice(0, 16).replace('T', ' ')\n    ]",
  "      minutos() + 'M',\n      new Date().toISOString().slice(0, 16).replace('T', ' '),\n"
  "      'R' + letras(), 'S' + (estado.salidas || 0) + (estado.pase ? 'P' : '')\n    ]"),
 ("  function serializar(){\n    var orden = ordenApartados(), respuestas = '';\n    for (var i = 0; i < orden.length; i++) {\n"
  "      var v = estado.respuestas[orden[i]];\n      respuestas += (v === undefined) ? '-' : String(v);\n    }\n",
  "  function letras(){\n    var orden = ordenApartados(), respuestas = '';\n    for (var i = 0; i < orden.length; i++) {\n"
  "      var v = estado.respuestas[orden[i]];\n      respuestas += (v === undefined) ? '-' : String(v);\n    }\n    return respuestas;\n  }\n"
  "  function serializar(){\n    var respuestas = letras();\n"),
 ("  function minutos(){\n    if (!estado.inicio) return 0;\n",
  "  /* Tiempo con la página a la vista mientras faltan respuestas, y salidas.\n"
  "     Un avance traído con pase no conoce el tiempo del otro equipo: va marcado. */\n"
  "  function trabajando(){ var n = Object.keys(estado.respuestas).length; return identificado() && n < TOTAL_AP; }\n"
  "  setInterval(function(){ if (trabajando() && !document.hidden) { estado.seg = (estado.seg || 0) + 5; guardar(); } }, 5000);\n"
  "  document.addEventListener('visibilitychange', function(){\n"
  "    if (document.hidden && trabajando()) { estado.salidas = (estado.salidas || 0) + 1; guardar(); }\n  });\n"
  "  function minutos(){\n    if (estado.seg) return Math.max(1, Math.round(estado.seg / 60));\n    if (!estado.inicio) return 0;\n"),
 ("inicio: parseInt(p[5], 10) * 60000, ultima: Date.now() };",
  "inicio: parseInt(p[5], 10) * 60000, ultima: Date.now(), pase: true };"),
]

def aplicar(s):
    if "'R' + letras()" in s:
        return s
    for a, b in PARES:
        assert s.count(a) == 1, (s.count(a), a[:60])
        s = s.replace(a, b)
    return s

if __name__ == '__main__':
    for b in ('b1', 'b2'):
        p = Path(__file__).resolve().parent.parent / f'autocontrol-{b}' / 'index.html'
        p.write_text(aplicar(p.read_text(encoding='utf-8')), encoding='utf-8')
        print('ok', p.parent.name)
