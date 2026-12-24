#!/usr/bin/env python3
"""Arma el contenido científico (instrumento de estudio) y el autocontrol de
lectura de cada bloque de Prácticas Jurídicas a partir del Markdown de
_fuentes/contenido/.

Uso:  python3 _fuentes/armar.py RUTA_PREGUNTAS RUTA_PLANTILLA_AUTOCONTROL

- RUTA_PREGUNTAS: banco fuente con las respuestas en claro (privado, no se
  sube al repositorio).
- RUTA_PLANTILLA_AUTOCONTROL: el autocontrol del aula de Internacional, del
  que se reutilizan el estilo y el motor (cédula, variantes, pase, constancia).
"""
import html, json, re, sys, importlib.util
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUENTES = RAIZ / '_fuentes' / 'contenido'

GUINDA, VERDE = '#6e1423', '#1d5752'

BLOQUES = {
  'B1': dict(md='contenido-b1.md', color=GUINDA, romano='I', n=1,
    materia='Derecho Constitucional práctico', subtemas='Subtemas 1.1 a 1.6.3',
    cierre='14 de enero de 2027', sal='PJCA-AC1-lectura-v1',
    pestanas={'1.1':'SUPREMACÍA Y VÍA','1.2':'DERECHOS Y PRECEDENTES','1.3':'EL JUEZ CONSTITUCIONAL',
              '1.4':'PROCEDENCIA DE LA AP','1.5':'PROCEDIMIENTO DE LA AP','1.6':'CASOS COMUNES'},
    ids={'1.1':'supremacia','1.2':'derechos','1.3':'juez','1.4':'procedencia','1.5':'procedimiento','1.6':'casos'}),
  'B2': dict(md='contenido-b2.md', color=VERDE, romano='II', n=2,
    materia='Derecho Administrativo práctico', subtemas='Subtemas 2.1 a 2.5.2',
    cierre='31 de enero de 2027', sal='PJCA-AC2-lectura-v1',
    pestanas={'2.1':'DERECHO ADMINISTRATIVO','2.2':'ORGANIZACIÓN','2.3':'CONTROL DE LEGALIDAD',
              '2.4':'SUMARIO','2.5':'CONTENCIOSO'},
    ids={'2.1':'derecho-administrativo','2.2':'organizacion','2.3':'control','2.4':'sumario','2.5':'contencioso'}),
}

# Erratas del Markdown que se corrigen al publicar.
ERRATAS = [
  ('Ninety (90) días', 'Noventa (90) días'), ('extrenseco', 'extrínseco'),
  ('laAdministración', 'la Administración'), ('Noteboklm', 'NotebookLM'),
  ('Resolución Sanatoria', 'Resolución Sancionatoria'),
  ('Inscripciones Territoriales', 'Circunscripciones Territoriales'),
  ('(rglosep, art. 233)', '(RGLOSEP, art. 233)'),
  ('patrimoniales e extrapatrimoniales', 'patrimoniales y extrapatrimoniales'),
  ('no suministra la información requerida. (Corte Constitucional, 2020)',
   'no suministra la información requerida. (Corte Constitucional, 2016)'),
]

# Apartados largos que el autocontrol parte en dos: texto donde empieza el segundo.
PARTIR = {'2.2.1': ('**Cuadro Teórico-Práctico', 'La estructura y quién comparece', 'Implicaciones procesales: el caso de la Dirección Zonal'),
          '2.4.1': ('**B. Caducidad', 'Fases del sumario disciplinario', 'Caducidad y prescripción')}

ACTUALIZACION_B1 = ('<aside class="actualizacion"><span class="rotulo">Nota de actualización jurisprudencial</span>'
  '<p>La 055-10-SEP-CC y la 001-13-SCN-CC son hoy antecedentes. En la <strong>11-18-CN/19</strong> la Corte reconoció '
  'que las juezas y jueces pueden aplicar directamente la Constitución, y en la <strong>1116-13-EP/20</strong> el voto '
  'concurrente de cuatro jueces (párr. 25) precisó que el juez «puede aplicar directamente la Constitución o elevar la '
  'consulta, según la complejidad del conflicto». Es un punto debatido: la mayoría de la 1116-13-EP/20 no lo dijo de '
  'forma expresa. Para litigar, la consulta del art. 428 sigue siendo la vía segura cuando la duda es razonable y la ley '
  'es indispensable para resolver; y solo la Corte expulsa la norma del ordenamiento con efectos generales.</p></aside>')

# ---------------------------------------------------------------- esquemas
def esq(titulo, filas, nota='', flujo=False):
  h = ['<div class="esq%s">' % (' flujo' if flujo else ''), '<p class="esq-tit">%s</p>' % titulo]
  for i, fila in enumerate(filas):
    if i: h.append('<div class="esq-flecha" aria-hidden="true">↓</div>')
    h.append('<div class="esq-fila" style="--n:%d">' % len(fila))
    for cab, cue in fila:
      h.append('<div class="esq-nodo"><b>%s</b>%s</div>' % (cab, ('<span>%s</span>' % cue) if cue else ''))
    h.append('</div>')
  if nota: h.append('<p class="esq-nota">%s</p>' % nota)
  h.append('</div>')
  return ''.join(h)

ESQUEMAS = {
 'B1': [
  ('Decisión de la vía: ¿dónde está el virus?', esq('¿Qué produce la vulneración?', [
    [('Una ley que el juez debe aplicar en un juicio', 'Consulta de norma · arts. 428 CRE y 142 LOGJCC. El juez suspende y eleva a la Corte.'),
     ('Un acto u omisión de autoridad no judicial', 'Acción de Protección · art. 88 CRE y arts. 39 a 42 LOGJCC.'),
     ('Una sentencia o auto definitivo', 'Acción Extraordinaria de Protección · art. 94 CRE y art. 58 LOGJCC.'),
     ('Un conflicto patrimonial o contractual', 'Justicia ordinaria: es mera legalidad, no garantía.')]])),
  ('El precedente constitucional en la demanda', esq('Del precedente a la demanda', [
    [('1 · Fuerza vinculante', 'Art. 436.6 CRE y art. 2.3 LOGJCC.'),
     ('2 · Ratio decidendi', 'El argumento con nexo necesario con la decisión, si los hechos son análogos.'),
     ('3 · Efectos modulados', 'Art. 5 LOGJCC: inter pares o inter comunis.'),
     ('4 · Alejamiento', 'Explícito y argumentado, solo para proteger más.')]], flujo=True)),
  ('La audiencia como sala de emergencias', esq('Art. 14 LOGJCC', [
    [('Instalación', 'El juez dirige: pregunta, interrumpe y ajusta los tiempos.'),
     ('Exposiciones', 'Accionante y accionada: hasta 20 minutos cada uno.'),
     ('Réplica', 'Hasta 10 minutos; el accionante interviene al final.'),
     ('Sentencia verbal', 'En la misma audiencia; solo se suspende para nueva prueba.')]], flujo=True,
    nota='Si la entidad no comparece, la audiencia se celebra igual y su silencio juega en su contra.')),
  ('Dos sentencias que reconfiguraron la Acción de Protección', esq('Ratio operativa', [
    [('679-18-JP/20 · Juez inquisitivo', 'Ordena peritos de oficio, escucha a la víctima y se traslada si hace falta.'),
     ('1158-17-EP/21 · Motivación suficiente', 'Sin plantillas: para rechazar por mera legalidad debe explicar por qué el caso es de la justicia ordinaria.')]])),
 ],
 'B2': [
  ('Cinco principios del COA para litigar', esq('Principios rectores', [
    [('Juridicidad · art. 14', 'Constitución, tratados, ley, principios y jurisprudencia.'),
     ('Eficiencia · art. 4', 'Ningún requisito que la ley no exija.'),
     ('Interdicción de la arbitrariedad · art. 18', 'Discrecionalidad motivada y proporcional.'),
     ('Confianza legítima · art. 22', 'Sin cambios de criterio por sorpresa.'),
     ('Buena fe · art. 17', 'La entidad prueba la falta; el administrado no prueba su inocencia.')]])),
  ('¿A quién demando?', esq('Legitimación pasiva según la entidad', [
    [('Ministerio u órgano desconcentrado', 'Sin personería propia: se demanda al Ministro y se cuenta con la PGE.'),
     ('GAD', 'Personería propia: alcalde o prefecto, y citación al procurador síndico.'),
     ('Entidad autónoma (IESS, universidades)', 'Personería propia: su máxima autoridad; la PGE solo si la ley lo dispone.')]])),
  ('Línea de tiempo del caso Carlos Pérez', esq('Prescripción, caducidad y término para demandar', [
    [('10/11/2025', 'La UATH recibe la denuncia.'),
     ('15/01/2026', 'Auto de inicio: pasó más de un mes; la acción estaba prescrita.'),
     ('20/05/2026', 'Destitución: más de 90 días desde el inicio; el sumario caducó.'),
     ('10/06/2026', 'Acude al despacho: dentro de los 90 días de la acción subjetiva.')]], flujo=True)),
 ],
}

# ---------------------------------------------------------------- Markdown
def inline(t):
  t = re.sub(r'(?<=\S) \* (?=\S)', ' ', t)      # "** * *Respuesta" del Markdown exportado
  t = html.escape(t, quote=False)
  t = re.sub(r'\*\*\*(.+?)\*\*\*', r'<strong><em>\1</em></strong>', t)
  t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
  t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', t)
  t = t.replace('<strong></strong>', '').replace('*', '')
  return t.strip()

RE_LI = re.compile(r'^(\s*)(-|\d+\.)\s+(.*)$')
RE_FIG = re.compile(r'^\**\s*Figura\s+\d+\s*[.:]?\s*\**$')

def lista(items):
  niveles = sorted(set(i for i, _, _ in items))
  def construir(pos, nivel):
    ordenada = items[pos][1]
    out = ['<ol class="lista">' if ordenada else '<ul>']
    while pos < len(items) and niveles.index(items[pos][0]) >= nivel:
      if niveles.index(items[pos][0]) > nivel:
        sub, pos = construir(pos, nivel + 1)
        out[-1] = out[-1][:-5] + sub + '</li>' if out[-1].endswith('</li>') else out[-1] + sub
        continue
      out.append('<li>%s</li>' % inline(items[pos][2])); pos += 1
    out.append('</ol>' if ordenada else '</ul>')
    return ''.join(out), pos
  h, _ = construir(0, 0)
  return h

def mayus(t):
  letras = [c for c in t if c.isalpha()]
  return letras and all(c.isupper() for c in letras)

def bloques(lines):
  """Divide en bloques: ('p', texto) ('ul', items) ('tabla', filas) ('cita', lineas) ('fig', fuente)."""
  out, i, n = [], 0, len(lines)
  while i < n:
    l = lines[i]
    if not l.strip(): i += 1; continue
    if l.startswith('>'):
      q = []
      while i < n and lines[i].startswith('>'):
        q.append(lines[i][1:].lstrip()); i += 1
      out.append(('cita', q)); continue
    if l.startswith('|'):
      f = []
      while i < n and lines[i].startswith('|'):
        f.append(lines[i]); i += 1
      out.append(('tabla', f)); continue
    if RE_LI.match(l):
      items = []
      while i < n:
        m = RE_LI.match(lines[i])
        if m:
          ordenada = m.group(2) != '-'
          items.append((len(m.group(1)), ordenada, m.group(3))); i += 1; continue
        if not lines[i].strip():
          j = i
          while j < n and not lines[j].strip(): j += 1
          if j < n and RE_LI.match(lines[j]): i = j; continue
        break
      out.append(('ul', items)); continue
    if RE_FIG.match(l.strip()):
      i += 1; fuente = []
      while i < n and (not lines[i].strip() or 'Imagen / figura' in lines[i]
                       or lines[i].startswith('Fuente') or lines[i].startswith('Elaboración')):
        if lines[i].strip() and 'Imagen' not in lines[i]: fuente.append(lines[i].strip())
        i += 1
      out.append(('fig', fuente)); continue
    p = []
    while i < n and lines[i].strip() and not lines[i].startswith(('>', '|', '#')) and not RE_LI.match(lines[i]):
      p.append(lines[i].strip()); i += 1
    out.append(('p', ' '.join(p)))
  return out

class Render:
  def __init__(self, bloque):
    self.b = bloque; self.nfig = 0
  def fig(self, fuente):
    tit, cuerpo = ESQUEMAS[self.b][self.nfig]; self.nfig += 1
    pie = ' '.join(f.rstrip('.') + '.' for f in fuente) or 'Elaboración propia.'
    pie = pie.replace('Fuente. ', 'Fuente: ').replace('Elaboración propia – co-creación', 'Elaboración propia, co-creación')
    return ('<figure class="esquema">%s<figcaption>Figura %d. %s%s %s</figcaption></figure>'
            % (cuerpo, self.nfig, tit, '' if tit.endswith('?') else '.', pie))
  def cita(self, q):
    texto = [x for x in q]
    primero = next((x for x in texto if x.strip()), '')
    if 'CONEXIÓN INTEGRADORA' in primero:
      tit = re.sub(r'^\**CONEXIÓN INTEGRADORA\s*·?\s*', '', primero).strip('* ')
      cuerpo = []
      for b in bloques(texto[texto.index(primero) + 1:]):
        if b[0] != 'p': continue
        t = b[1]
        if 'Pregunta de transferencia' in t:
          t = re.sub(r'^\*+Pregunta de transferencia:\*+\s*', '', t).strip()
          cuerpo.append('<p class="transferencia"><b>Pregunta de transferencia</b>%s</p>' % inline(t))
        else:
          cuerpo.append('<p>%s</p>' % inline(t))
      return ('<aside class="conexion"><span class="rotulo">Conexión integradora</span>'
              '<span class="tit">%s</span>%s</aside>' % (inline(tit), ''.join(cuerpo)))
    if 'NOTA DE ACTUALIZACIÓN' in primero:
      t = re.sub(r'^\*\*NOTA DE ACTUALIZACIÓN NORMATIVA[^*]*\*\*\s*', '', ' '.join(texto).strip())
      return ('<aside class="actualizacion"><span class="rotulo">Nota de actualización normativa · verificar antes de clase</span>'
              '<p>%s</p></aside>' % inline(t))
    return '<blockquote>%s</blockquote>' % self.html(texto)
  def tabla(self, filas):
    celdas = [[c.strip() for c in f.strip().strip('|').split('|')] for f in filas]
    celdas = [c for c in celdas if not all(re.fullmatch(r':?-+:?', x) for x in c)]
    h = ['<div class="cuadro"><table>']
    h.append('<tr>%s</tr>' % ''.join('<th>%s</th>' % inline(c) for c in celdas[0]))
    for c in celdas[1:]:
      h.append('<tr>%s</tr>' % ''.join('<td>%s</td>' % inline(x) for x in c))
    h.append('</table></div>')
    return ''.join(h)
  def html(self, lines):
    bs = bloques(lines); out = []; i = 0
    def uno(b):
      k, v = b
      if k == 'p':
        if '055-10-SEP-CC' in v and self.b == 'B1':
          return '<p>%s</p>%s' % (inline(v), ACTUALIZACION_B1)
        return '<p>%s</p>' % inline(v)
      if k == 'ul': return lista(v)
      if k == 'tabla': return self.tabla(v)
      if k == 'cita': return self.cita(v)
      if k == 'fig': return self.fig(v)
    while i < len(bs):
      k, v = bs[i]
      solo = k == 'p' and re.fullmatch(r'\*{2,3}([^*]+)\*{2,3}', v)
      if solo:
        t = solo.group(1).strip()
        if t.startswith(('Taller de Litigio', 'Aplicación Práctica')):
          j = i + 1; dentro = []
          while j < len(bs) and bs[j][0] not in ('cita', 'fig'):
            dentro.append(bs[j]); j += 1
          cuerpo = ''.join(self._sub(dentro))
          out.append('<aside class="ejemplo taller"><span class="rotulo">%s</span>%s</aside>'
                     % (html.escape(t.replace(' / ', ' · ')), cuerpo))
          i = j; continue
        if mayus(t) and i + 1 < len(bs):
          out.append('<aside class="ejemplo"><span class="rotulo">%s</span>%s</aside>'
                     % (html.escape(t.rstrip(':').capitalize()), uno(bs[i + 1])))
          i += 2; continue
        out.append('<h4>%s</h4>' % inline(t)); i += 1; continue
      out.append(uno(bs[i])); i += 1
    return ''.join(out)
  def _sub(self, bs):
    for k, v in bs:
      solo = k == 'p' and re.fullmatch(r'\*{2,3}([^*]+)\*{2,3}', v)
      if solo: yield '<h5>%s</h5>' % inline(solo.group(1).rstrip(':') )
      elif k == 'p': yield '<p>%s</p>' % inline(v)
      elif k == 'ul': yield lista(v)
      elif k == 'tabla': yield self.tabla(v)

# ---------------------------------------------------------------- estructura
RE_H = re.compile(r'^(#{1,3})\s+(\d+(?:\.\d+)*)?\.?-?\s*(.*)$')

def leer(bloque):
  txt = (FUENTES / BLOQUES[bloque]['md']).read_text(encoding='utf-8')
  for a, b in ERRATAS: txt = txt.replace(a, b)
  if bloque == 'B2':   # la figura 4 interrumpía el checklist del caso Carlos Pérez
    fig = '**Figura 4.**\n\n*[Imagen / figura]*\n\n'
    txt = txt.replace(fig, '')
    txt = txt.replace('> **CONEXIÓN INTEGRADORA · 2.5', fig + '> **CONEXIÓN INTEGRADORA · 2.5')
  lines = txt.split('\n')
  doc = dict(titulo='', intro=[], secciones=[], refs=[])
  actual = None; art = None; zona = 'intro'
  for l in lines:
    m = RE_H.match(l)
    if m and l.startswith('#'):
      nivel, num, tit = len(m.group(1)), m.group(2), m.group(3).strip()
      if nivel == 1: doc['titulo'] = tit; continue
      if tit.startswith('Referencias'): zona = 'refs'; continue
      if nivel == 2:
        actual = dict(num=num, titulo=tit, intro=[], arts=[], conexion=[]); doc['secciones'].append(actual)
        art = None; zona = 'sec'; continue
      if nivel == 3:
        art = dict(num=num, titulo=tit, lines=[]); actual['arts'].append(art); zona = 'art'; continue
    if zona == 'intro':
      if l.strip() != '> 2026': doc['intro'].append(l)
    elif zona == 'refs': doc['refs'].append(l)
    elif zona == 'sec': actual['intro'].append(l)
    else: art['lines'].append(l)
  # separar la conexión integradora y los párrafos de transición mal ubicados
  secs = doc['secciones']
  for k, s in enumerate(secs):
    ult = s['arts'][-1]['lines']
    ini = next((j for j, l in enumerate(ult) if l.startswith('> **CONEXIÓN')), None)
    if ini is not None:
      s['conexion'] = ult[ini:]; del ult[ini:]
    for j in range(len(ult) - 1, -1, -1):
      if ult[j].startswith(('El paso de la teoría dogmática', 'El litigio constitucional exige el abandono')):
        if k + 1 < len(secs): secs[k + 1]['intro'][0:0] = [ult[j], '']
        del ult[j]
  return doc

def num_romano(n): return ['I','II','III','IV','V','VI','VII','VIII'][n - 1]

def sello(texto_arriba, texto_abajo, color, abajo2=None):
  return ('<svg class="sello" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="46" fill="%s"/>'
          '<circle cx="50" cy="50" r="38" fill="none" stroke="#c9a15a" stroke-width="1.5"/>'
          '<text x="50" y="47" text-anchor="middle" font-family="Cormorant SC, Georgia, serif" font-size="15" fill="#f1dfb2" font-weight="600">%s</text>'
          '<text x="50" y="66" text-anchor="middle" font-family="Cormorant SC, Georgia, serif" font-size="17" fill="#f1dfb2">%s</text></svg>'
          % (color, texto_arriba, texto_abajo))

# ---------------------------------------------------------------- pieles
ONOMATOPEYAS = ['¡ZAS!', '¡BIP!', '¡TOC, TOC!', '¡CRAC!', '¡PUM!', '¡BOOM!']
PIEL = {
 'B1': dict(css='comic.css', indice='En este número',
   fuentes='<link href="https://fonts.googleapis.com/css2?family=Bangers&family=Comic+Neue:ital,wght@0,400;0,700;1,400&display=swap" rel="stylesheet">'),
 'B2': dict(css='expediente.css', indice='Índice del expediente',
   fuentes='<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;700&family=IBM+Plex+Sans+Condensed:wght@400;600;700&family=Source+Serif+4:ital,wght@0,400;0,700;1,400&display=swap" rel="stylesheet">'),
}

HEROE_SVG = '''<svg viewBox="0 0 400 400" role="img" aria-label="Un escudo antivirus con la Constitución destruye a un virus en la pantalla">
<rect x="30" y="40" width="340" height="250" rx="14" fill="#fff" stroke="#111" stroke-width="6"/>
<rect x="30" y="40" width="340" height="40" rx="14" fill="#111"/><rect x="30" y="66" width="340" height="14" fill="#111"/>
<circle cx="58" cy="60" r="7" fill="#ff5a5f"/><circle cx="80" cy="60" r="7" fill="#ffd23f"/><circle cx="102" cy="60" r="7" fill="#2ec4d6"/>
<text x="230" y="67" font-family="Bangers,Impact,sans-serif" font-size="22" fill="#fff" text-anchor="middle">CRE-2008.OS</text>
<g transform="translate(270 190)"><circle r="46" fill="#7bd389" stroke="#111" stroke-width="5"/>
<g stroke="#111" stroke-width="5" stroke-linecap="round"><path d="M0 -46V-66M0 46V66M-46 0H-66M46 0H66M-33 -33L-47 -47M33 33L47 47M-33 33L-47 47M33 -33L47 -47"/></g>
<g fill="#111"><circle cx="0" cy="-66" r="7"/><circle cx="0" cy="66" r="7"/><circle cx="-66" cy="0" r="7"/><circle cx="66" cy="0" r="7"/></g>
<path d="M-22 -16l14 12M-8 -16l-14 12M8 -16l14 12M22 -16l-14 12" stroke="#111" stroke-width="5" stroke-linecap="round"/>
<path d="M-18 22q18 -12 36 0" fill="none" stroke="#111" stroke-width="5" stroke-linecap="round"/></g>
<text x="285" y="122" font-family="Bangers,Impact,sans-serif" font-size="20" fill="#6e1423" text-anchor="middle">¡VIRUS DETECTADO!</text>
<g transform="translate(120 230)"><path d="M0 -110 L80 -80 V0 C80 50 40 80 0 100 C-40 80 -80 50 -80 0 V-80Z" fill="#6e1423" stroke="#111" stroke-width="6"/>
<path d="M0 -92 L62 -68 V-2 C62 38 32 62 0 78Z" fill="#9b1d32"/>
<path d="M-34 -6 L-8 22 L38 -36" fill="none" stroke="#ffd23f" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>
<text x="0" y="62" font-family="Bangers,Impact,sans-serif" font-size="22" fill="#fff" text-anchor="middle">ANTIVIRUS</text></g>
<path d="M196 196 L232 186 L214 204 L246 196" fill="none" stroke="#ffd23f" stroke-width="8" stroke-linejoin="round"/>
<rect x="150" y="300" width="100" height="22" fill="#111"/><rect x="110" y="322" width="180" height="16" rx="6" fill="#111"/>
</svg>'''

def portada_html(bloque, doc):
  c = BLOQUES[bloque]
  if bloque == 'B1':
    return f'''<header class="portada">
  <div class="cab-revista"><span>UCACUE · Derecho en línea · 8.º ciclo</span><b>NÚMERO 1 · BLOQUE I</b><span>Sep. 2026 – Feb. 2027</span></div>
  <div class="cuerpo-portada">
    <div>
      <div class="inst">Prácticas Jurídicas en Materia Constitucional y Administrativa</div>
      <h1>EXPEDIENTE ANTIVIRUS<small>Instrumento de estudio del Bloque I</small></h1>
      <p class="sub">{c['materia']} · {c['subtemas']}</p>
      <p class="autoria"><b>Guion y docencia:</b> Abg. Carlos Eduardo Chica-Villacís, Mgs.</p>
      <a class="volver" href="../">← Volver al aula</a>
    </div>
    <div class="heroe">{HEROE_SVG}</div>
  </div>
  <div class="estallido" aria-hidden="true">¡6 EPISODIOS<br>DE LITIGIO!</div>
</header>'''
  nart = sum(len(s['arts']) for s in doc['secciones'])
  return f'''<header class="portada">
  <div class="caratula">
    <div class="membrete"><div class="escudo">UC</div><div>Universidad Católica de Cuenca<span>Carrera de Derecho en línea · Unidad académica de Prácticas Jurídicas</span></div></div>
    <div class="franja"></div>
    <h1>Expediente administrativo<br>N.º PJCA-B2-2027</h1>
    <p class="sub">Instrumento de estudio del Bloque II · {c['materia']} · {c['subtemas']}</p>
    <div class="campos">
      <div><b>Materia</b>Derecho Administrativo</div><div><b>Apertura</b>18/01/2027</div><div><b>Estado</b>EN TRÁMITE</div>
      <div><b>Cuadernos</b>{len(doc['secciones']):02d}</div><div><b>Considerandos</b>{nart:02d}</div><div><b>Autocontrol</b>cierra 31/01/2027</div>
    </div>
    <p class="autoria"><b>Docente sustanciador:</b> Abg. Carlos Eduardo Chica-Villacís, Mgs. · Septiembre 2026 – Febrero 2027</p>
    <a class="volver" href="../">← Volver al aula</a>
    <div class="timbre" aria-hidden="true">Recibido<i>18 ENE</i>Secretaría<br>PJCA</div>
  </div>
</header>'''

# ---------------------------------------------------------------- contenido
def contenido(bloque, doc):
  c = BLOQUES[bloque]; R = Render(bloque)
  ind = ['<li><a href="#preambulo">Preámbulo</a></li>']
  cuerpo = []
  for k, s in enumerate(doc['secciones'], 1):
    sid = 'cap-' + s['num'].replace('.', '-')
    ind.append('<li><a href="#%s">%s %s · %s</a></li>' % (sid, 'Episodio' if bloque == 'B1' else 'Cuaderno', num_romano(k), html.escape(s['titulo'])))
    if bloque == 'B1':
      extra = '<span class="onomatopeya" aria-hidden="true">%s</span>' % ONOMATOPEYAS[(k - 1) % len(ONOMATOPEYAS)]
      rot = 'Episodio %d · %s' % (k, s['num'])
    else:
      extra = '<span class="providencia">Providencia N.º %02d · VISTOS: agréguese al expediente y estúdiese.</span>' % k
      rot = 'Cuaderno %s · %s' % (num_romano(k), s['num'])
    h = ['<section class="capitulo" id="%s"><header class="parte"><span class="num">%s</span><h2>%s</h2>%s</header>'
         % (sid, rot, html.escape(s['titulo']), extra)]
    h.append(R.html(s['intro']))
    for a in s['arts']:
      aid = 'art-' + a['num'].replace('.', '-')
      et = 'Art.' if bloque == 'B1' else 'Cons.'
      ind.append('<li><a class="art" href="#%s">%s %s</a></li>' % (aid, et, a['num']))
      h.append('<h3 class="articulo" id="%s"><span class="n">%s %s</span>%s</h3>' % (aid, 'Viñeta' if bloque == 'B1' else 'Considerando', a['num'], html.escape(a['titulo'])))
      h.append(R.html(a['lines']))
    h.append(R.html(s['conexion']))
    h.append('</section>')
    cuerpo.append(''.join(h))
  ind += ['<li><a href="#anexo">Anexo bibliográfico</a></li>', '<li><a href="#final">Cláusula final</a></li>']
  refs = ''.join('<p>%s</p>' % inline(b[1]) for b in bloques(doc['refs']) if b[0] == 'p')
  intro = R.html(doc['intro'])
  titulo = doc['titulo'] or c['materia']
  return f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bloque {c['n']} · {c['materia']} · Prácticas Jurídicas</title>
<meta name="robots" content="noindex">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{PIEL[bloque]['fuentes']}
<link rel="stylesheet" href="../recursos/{PIEL[bloque]['css']}">
</head>
<body class="{bloque.lower()}">
<div id="progreso"></div>
{portada_html(bloque, doc)}
<div class="marco">
<nav class="indice" aria-label="Índice"><details id="indice" open><summary>{PIEL[bloque]['indice']}</summary><ol>{''.join(ind)}</ol></details></nav>
<main>
<section class="preambulo" id="preambulo"><header class="parte"><span class="num">Preámbulo</span><h2>{html.escape(titulo)}</h2></header>
{intro}
<div class="considerando"><b>Cómo estudiar este instrumento</b>Cada artículo combina doctrina, norma y un caso para litigar. Al final de cada capítulo, la conexión integradora enlaza el tema con Filosofía del Derecho, Mercantil e Internacional, y deja una pregunta de transferencia para pensar sin apuntes. El Autocontrol del Bloque {c['n']} pregunta por cada artículo, así que puede volver aquí para comprobar su respuesta.</div>
</section>
{''.join(cuerpo)}
<section class="anexo" id="anexo"><header class="parte"><span class="num">Anexo</span><h2>Referencias bibliográficas (APA 7.ª ed.)</h2></header>
{refs}
</section>
<section class="final" id="final"><header class="parte"><span class="num">Cláusula final</span><h2>De la verificación del estudio</h2></header>
<p>Este instrumento es la fuente del <b>Autocontrol del Bloque {c['n']}</b>, que cierra el {c['cierre']}. Las normas y sentencias citadas se verificaron con los cuadernos de NotebookLM de la asignatura; donde el texto advierte una reforma, consulte la versión vigente antes de litigar.</p>
<p class="despedida">Este es uno de los últimos instrumentos de estudio de su carrera. Léalo como lo que es: el puente entre el aula y el despacho donde pronto litigará con su propio nombre.</p>
<p class="firma">Hecho en Cuenca, el 16 de diciembre de 2026.<b>Abg. Carlos Eduardo Chica-Villacís, Mgs. · Docente de la asignatura</b></p>
</section>
</main>
</div>
<script>
(function(){{
  var barra=document.getElementById('progreso');
  addEventListener('scroll',function(){{var h=document.documentElement;barra.style.width=(100*h.scrollTop/(h.scrollHeight-h.clientHeight))+'%';}},{{passive:true}});
  var mq=matchMedia('(max-width:900px)'),ind=document.getElementById('indice');
  function abrir(){{ind.open=!mq.matches;}} abrir(); mq.addEventListener('change',abrir);
  ind.addEventListener('click',function(e){{if(mq.matches&&e.target.tagName==='A')ind.open=false;}});
  var enl={{}};document.querySelectorAll('nav.indice a').forEach(function(a){{enl[a.getAttribute('href').slice(1)]=a;}});
  var marcas=Object.keys(enl).map(function(id){{return document.getElementById(id);}}).filter(Boolean),actual=null;
  function marcar(){{var a=marcas[0];marcas.forEach(function(el){{if(el.getBoundingClientRect().top<140)a=el;}});
    if(a!==actual){{if(actual)enl[actual.id].classList.remove('activo');enl[a.id].classList.add('activo');actual=a;}}}}
  addEventListener('scroll',marcar,{{passive:true}});marcar();
}})();
</script>
<script src="../recursos/proteccion.js"></script>
</body>
</html>
'''

# ---------------------------------------------------------------- autocontrol
AC_CSS = {
'B1': """
body{font-family:var(--cuerpo);color:var(--tinta);padding:0 1rem 4rem}
.hoja{max-width:1180px}
.cabecera{position:relative;margin:24px 0 18px;padding:0 0 16px;background:var(--guinda);border:5px solid var(--tinta);box-shadow:10px 10px 0 var(--tinta);color:#fff;overflow:hidden}
.cabecera::before{content:"";position:absolute;inset:0;background:repeating-conic-gradient(from 0deg at 80% 50%,rgba(255,255,255,.09) 0 9deg,transparent 9deg 18deg);pointer-events:none}
.cabecera .filete{display:none}
.cabecera .inst{position:relative;margin:0;background:var(--amarillo);color:var(--tinta);border-bottom:4px solid var(--tinta);padding:6px 14px;font:700 13px var(--cuerpo);letter-spacing:.08em;text-transform:uppercase}
.sello-fila{display:none}
h1.rotulo{position:relative;font:clamp(40px,7vw,84px)/.95 var(--titulo);letter-spacing:.02em;color:var(--amarillo);-webkit-text-stroke:2.5px var(--tinta);text-shadow:5px 5px 0 var(--tinta);margin:18px 0 6px;transform:rotate(-1.5deg)}
h1.rotulo::after{content:"EXPEDIENTE ANTIVIRUS · EL EXAMEN DEL ANTIVIRUS";display:block;font-size:.3em;color:#fff;-webkit-text-stroke:1px var(--tinta);margin-top:6px}
.subrotulo{position:relative;display:inline-block;background:#fff;color:var(--tinta);border:3px solid var(--tinta);box-shadow:4px 4px 0 var(--tinta);padding:4px 12px;font:700 16px var(--cuerpo);font-style:normal}
.membrete{position:relative;color:#ffe3e8;border:0;font:700 12px var(--cuerpo)}
.identificacion{background:#fff;border:4px solid var(--tinta);box-shadow:8px 8px 0 var(--tinta);border-radius:0}
.identificacion label{font:18px var(--titulo);letter-spacing:.05em;color:var(--guinda)}
.identificacion input{border:3px solid var(--tinta);font:700 18px var(--cuerpo);border-radius:0}
.identificacion .nota-id{background:var(--amarillo);border:2px solid var(--tinta);padding:8px 12px}
.barra-superior{background:#f4e3c1;border-bottom:4px solid var(--tinta)}
.lectura{background:transparent;border:0}
.lectura button,.pestanas button{font-family:var(--cuerpo);font-weight:700;border:2px solid var(--tinta);border-radius:0;background:#fff;color:var(--tinta)}
.pestanas button{font:17px var(--titulo);letter-spacing:.05em}
.pestanas button[aria-selected="true"]{background:var(--guinda);color:#fff;box-shadow:3px 3px 0 var(--tinta)}
.seccion{background:#fff;border:4px solid var(--tinta);box-shadow:10px 10px 0 var(--tinta);padding:20px 26px;margin-top:22px}
.marca-seccion{display:inline-block;font:20px var(--titulo);letter-spacing:.06em;background:var(--amarillo);border:2px solid var(--tinta);padding:2px 12px;color:var(--tinta);transform:rotate(-2deg)}
.antetitulo{font:700 13px var(--cuerpo);color:var(--guinda)}
.titular{font:clamp(30px,5vw,50px)/1 var(--titulo);letter-spacing:.02em;color:var(--guinda);-webkit-text-stroke:1px var(--tinta);text-shadow:3px 3px 0 var(--tinta)}
.entradilla{font-style:normal;background:#e9f9fb;border:3px solid var(--tinta);padding:10px 14px;border-radius:22px}
.cuerpo{column-rule:3px dotted var(--guinda)}
.cuerpo h2{font:24px/1.1 var(--titulo);letter-spacing:.04em;color:#fff;background:var(--guinda);border:3px solid var(--tinta);padding:6px 12px;box-shadow:4px 4px 0 var(--tinta)}
.cuerpo h3.articulo{font-size:22px;display:block}
.control{background:var(--amarillo);border:4px solid var(--tinta);border-left:4px solid var(--tinta);box-shadow:6px 6px 0 var(--tinta);border-radius:0}
.control .etiqueta{font:20px var(--titulo);letter-spacing:.06em;color:var(--guinda)}
.control .etiqueta::before{content:"¡ALTO! "}
.control .enunciado{font-weight:700}
.control button.opcion{font-family:var(--cuerpo);background:#fff;border:3px solid var(--tinta);border-radius:18px;color:var(--tinta)}
.control button.opcion:hover{background:#ffe9ee}
.control button.opcion.acierto{background:#bff0c8}
.control button.opcion.fallo{background:#ffc9cf}
.avance{background:#fff;border:4px solid var(--tinta);box-shadow:8px 8px 0 var(--tinta);border-radius:0}
.avance .etiqueta{font:22px var(--titulo);letter-spacing:.05em;color:var(--guinda)}
.avance .barra{border:3px solid var(--tinta);background:#fff;height:22px}
.avance .barra i{background:repeating-linear-gradient(90deg,var(--guinda) 0 14px,var(--amarillo) 14px 28px)}
.seccion aside .rotulo{display:inline-block;width:auto}
.titular{hyphens:none}
.constancia button{font:18px var(--titulo);letter-spacing:.05em;background:var(--guinda);color:#fff;border:3px solid var(--tinta);box-shadow:4px 4px 0 var(--tinta);border-radius:0}
""",
'B2': """
body{font-family:var(--cuerpo);color:var(--tinta);padding:0 1rem 4rem}
.hoja{max-width:1180px}
.cabecera{position:relative;margin:30px 0 18px;padding:0 0 14px;background:var(--hoja);border:2px solid var(--tinta);box-shadow:0 14px 30px rgba(60,40,10,.3);text-align:left}
.cabecera .filete{display:none}
.cabecera .inst{margin:0;padding:12px 18px;border-bottom:2px solid var(--tinta);font:600 13px var(--sans);letter-spacing:.1em;text-transform:uppercase;border-image:linear-gradient(90deg,var(--verde) 0 60%,#f2c200 60% 80%,var(--rojo) 80%) 1;border-bottom-width:8px}
.sello-fila{position:absolute;right:26px;top:70px;margin:0;transform:rotate(-12deg);opacity:.85}
.sello-fila::before,.sello-fila::after{display:none}
h1.rotulo{font:700 clamp(28px,5vw,50px)/1.05 var(--sans);letter-spacing:.01em;color:var(--verde);text-align:left;padding:0 18px;margin:18px 0 4px}
h1.rotulo::after{content:"Expediente N.º PJCA-B2-2027 · Control de lectura";display:block;font:500 15px var(--mono);letter-spacing:0;text-transform:none;color:var(--gris);margin-top:6px}
.subrotulo{text-align:left;padding:0 18px;font-family:var(--cuerpo)}
.membrete{display:grid;grid-template-columns:repeat(4,1fr);border-top:2px solid var(--tinta);margin-top:12px;font:14px var(--mono)}
.membrete span{border-right:1px solid var(--tinta);padding:6px 12px}
.identificacion{background:var(--hoja);border:2px solid var(--tinta);border-radius:0;box-shadow:0 8px 20px rgba(60,40,10,.2)}
.identificacion label{font:600 12px var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--verde)}
.identificacion input{font:16px var(--mono);border:1px solid var(--tinta);border-radius:0;background:#fbfaf4}
.barra-superior{background:var(--kraft);border-bottom:2px solid var(--kraft-2)}
.lectura{background:transparent;border:0}
.lectura button,.pestanas button{font-family:var(--sans);border-radius:6px 6px 0 0;border:1px solid var(--kraft-2);background:#efe2c4;color:var(--tinta)}
.pestanas button{font-weight:600;letter-spacing:.06em}
.pestanas button[aria-selected="true"]{background:var(--hoja);border-bottom-color:var(--hoja);color:var(--verde)}
.seccion{background:var(--hoja);padding:30px 34px 20px 60px;margin-top:0;box-shadow:0 10px 24px rgba(60,40,10,.25);
  background-image:linear-gradient(90deg,transparent 42px,rgba(163,38,42,.35) 42px 43px,transparent 43px)}
.marca-seccion{font:600 12px var(--sans);letter-spacing:.2em;color:var(--verde)}
.marca-seccion::before{content:"CUADERNO · "}
.antetitulo{font:13px var(--mono);color:var(--gris);letter-spacing:.04em}
.titular{font:700 clamp(26px,4vw,40px)/1.1 var(--sans);text-transform:uppercase;color:var(--tinta)}
.entradilla{border:1px solid var(--tinta);background:#fbfaf4;padding:10px 14px;font-style:normal}
.cuerpo{column-rule:1px solid var(--linea)}
.cuerpo h2{font:700 17px/1.3 var(--sans);text-transform:uppercase;letter-spacing:.04em;color:var(--verde);border-bottom:2px solid var(--verde);padding-bottom:4px}
.control{background:#f4faf8;border:2px solid var(--verde);border-left:6px solid var(--verde);border-radius:0;position:relative}
.control::after{content:"PROVEER";position:absolute;right:10px;top:8px;font:700 11px var(--sans);letter-spacing:.14em;color:var(--rojo);border:2px solid var(--rojo);padding:0 6px;transform:rotate(4deg);opacity:.8}
.control .etiqueta{font:600 12px var(--sans);letter-spacing:.16em;color:var(--verde)}
.control .etiqueta::before{content:"DILIGENCIA · "}
.control button.opcion{font-family:var(--cuerpo);background:#fff;border:1px solid var(--tinta);border-radius:0;color:var(--tinta)}
.control button.opcion:hover{background:var(--verde-tenue)}
.control button.opcion.acierto{background:#d7efe4;border-color:var(--verde)}
.control button.opcion.fallo{background:#f6dcdc;border-color:var(--rojo)}
.avance{background:var(--hoja);border:2px solid var(--tinta);border-radius:0}
.avance .etiqueta{font:600 13px var(--sans);letter-spacing:.16em;color:var(--verde)}
.avance .barra{border:1px solid var(--tinta);background:#fff}
.avance .barra i{background:var(--verde)}
.cabecera .sello{display:block;width:120px;height:120px}
.titular{hyphens:none}
.constancia button{font:600 15px var(--sans);letter-spacing:.06em;text-transform:uppercase;background:var(--verde);color:#fff;border:0;border-radius:0}
"""}
def djb2(t):
  h = 5381
  for ch in t: h = ((h * 33) + ord(ch)) & 0xffffffff
  return h

LETRAS = 'abcdefghij'

def autocontrol(bloque, doc, P, plantilla):
  c = BLOQUES[bloque]; R = Render(bloque); sal = c['sal']
  secciones, indice, tabs, paneles = [], {}, [], []
  total = 0
  for k, s in enumerate(doc['secciones'], 1):
    sid = c['ids'][s['num']]; pest = c['pestanas'][s['num']]
    # apartados (uno por artículo, o dos si se parte)
    aps = []
    for a in s['arts']:
      if a['num'] in PARTIR:
        marca, t1, t2 = PARTIR[a['num']]
        j = next(j for j, l in enumerate(a['lines']) if l.startswith(marca))
        aps.append((a, a['lines'][:j], a['num'] + 'a', t1, True))
        aps.append((a, a['lines'][j:], a['num'] + 'b', t2, False))
      else:
        aps.append((a, a['lines'], a['num'], a['titulo'], True))
    apartados = []; cuerpo = [R.html(s['intro'])]
    for n, (a, lines, clave, tit, cabecera) in enumerate(aps):
      key = '%s::%d' % (sid, n)
      tit_ap = '%s · %s' % (LETRAS[n], tit)
      apartados.append({'id': key, 'titulo': tit_ap})
      grupos = {}
      for g in ('pares', 'impares'):
        e, o, ok = P[clave][g]
        grupos[g] = {'e': e, 'o': o, 'h': djb2(sal + key + g + o[ok])}
      indice[key] = {'grupos': grupos}
      cuerpo.append('<h2>%s</h2>' % html.escape(tit_ap))
      if cabecera:
        aid = 'art-' + a['num'].replace('.', '-')
        cuerpo.append('<h3 class="articulo" id="%s"><span class="n">Artículo %s</span>%s</h3>' % (aid, a['num'], html.escape(a['titulo'])))
      cuerpo.append(R.html(lines))
      cuerpo.append('<div class="control" data-control="%s" role="group" aria-label="Pregunta de control de lectura"></div>' % key)
    cuerpo.append(R.html(s['conexion']))
    total += len(apartados)
    secciones.append({'pestana': pest, 'apartados': apartados})
    sel = 'true' if k == 1 else 'false'
    tabs.append('<button type="button" role="tab" id="tab-%s" aria-controls="%s" aria-selected="%s" tabindex="%s">%s</button>'
                % (sid, sid, sel, '0' if k == 1 else '-1', pest))
    arts = [a['num'] for a in s['arts']]
    sub = ('Subtema ' + arts[0]) if len(arts) == 1 else ('Subtemas ' + ', '.join(arts[:-1]) + ' y ' + arts[-1])
    paneles.append(f'''<section class="seccion" id="{sid}" role="tabpanel" aria-labelledby="tab-{sid}" tabindex="0"{'' if k == 1 else ' hidden'}>
  <p class="marca-seccion">{pest}</p>
  <p class="antetitulo">Capítulo {num_romano(k)} · {sub}</p>
  <p class="titular">{html.escape(s['titulo'])}</p>
  <p class="entradilla">Lea cada apartado del Instrumento de Estudio del Bloque {c['romano']} y responda la pregunta de control que lo cierra. Una sola respuesta por pregunta: queda registrada y no se puede cambiar.<a class="instrumento" href="../contenido-b{c['n']}/" target="_blank" rel="noopener">Abrir el instrumento completo en otra pestaña →</a></p>
  <p class="firma"><b>Abg. Carlos Eduardo Chica-Villacís, Mgs.</b>
  <span class="rol">Docente autor · Universidad Católica de Cuenca</span></p>
<div class="cuerpo">
{''.join(cuerpo)}
</div>
</section>''')
  banco = {'sal': sal, 'bloque': bloque, 'titulo': 'Autocontrol de lectura · Bloque %d' % c['n'],
           'institucion': 'Universidad Católica de Cuenca',
           'membrete': 'Prácticas Jurídicas en Materia Constitucional y Administrativa · %s · Octavo ciclo' % c['materia'],
           'muestra': False, 'secciones_del_bloque': len(secciones), 'nota_maxima': 5.0,
           'puntos_seccion': round(5.0 / len(secciones), 6), 'indice': indice, 'secciones': secciones}

  s = plantilla
  # cabecera
  i = s.index('<header class="cabecera">'); j = s.index('</header>', i) + len('</header>')
  cab = f'''<header class="cabecera">
  <hr class="filete"><hr class="filete filete--fino">
  <p class="inst">Universidad Católica de Cuenca · Carrera de Derecho en línea</p><div class="sello-fila"><svg class="sello" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="46" fill="{c['color']}"/><circle cx="50" cy="50" r="38" fill="none" stroke="#c9a15a" stroke-width="1.5"/><text x="50" y="45" text-anchor="middle" font-family="Cormorant SC, Georgia, serif" font-size="13" fill="#f1dfb2" font-weight="600">AUTO</text><text x="50" y="58" text-anchor="middle" font-family="Cormorant SC, Georgia, serif" font-size="13" fill="#f1dfb2" font-weight="600">CONTROL</text><text x="50" y="73" text-anchor="middle" font-family="Cormorant SC, Georgia, serif" font-size="14" fill="#f1dfb2">B · {c['romano']}</text></svg></div><h1 class="rotulo">Autocontrol del Bloque {c['romano']}</h1><p class="subrotulo">{c['materia']} · {c['subtemas']}</p>
  <hr class="filete filete--fino"><hr class="filete">
  <div class="membrete">
    <span>Universidad Católica de Cuenca</span>
    <span>Bloque {c['n']} · {c['materia']}</span>
    <span>Octavo ciclo</span>
    <span>Sep. 2026 – Feb. 2027</span>
  </div>
  <hr class="filete filete--fino">
</header>'''
  s = s[:i] + cab + s[j:]
  # nota de identificación
  s = re.sub(r'<p class="nota-id">.*?</p>',
    '<p class="nota-id">Al cerrar cada apartado encontrará una pregunta de control (%d en total). Su cédula decide qué variante le toca. '
    'Esta actividad es el Autocontrol del Bloque %d (aprendizaje autónomo), vale 5 puntos y cierra el %s. Al terminar, '
    'descargue la constancia en PDF y súbala a la tarea del aula con su código.</p>' % (total, c['n'], c['cierre']), s, count=1, flags=re.S)
  # pestañas
  i = s.index('<div class="pestanas-pista"'); i = s.index('>', i) + 1; j = s.index('</div>', i)
  s = s[:i] + '\n      ' + '\n      '.join(tabs) + '\n    ' + s[j:]
  # secciones
  i = s.index('<section class="seccion"'); j = s.index('<div class="avance">')
  j = s.rindex('</section>', 0, j) + len('</section>')
  s = s[:i] + '\n'.join(paneles) + s[j:]
  # avance por sección
  s = re.sub(r'(<div class="avance">.*?<ol>)(.*?)(</ol>)', lambda m: m.group(1) + '<li></li>' * len(secciones) + m.group(3), s, count=1, flags=re.S)
  # banco
  s = re.sub(r'(<script type="application/json" id="datos-control">)(.*?)(</script>)',
             lambda m: m.group(1) + json.dumps(banco, ensure_ascii=False).replace('</', '<\\/') + m.group(3), s, count=1, flags=re.S)
  s = s.replace("'::dipyp-v1'", "'::pjca-v1'")
  s = re.sub(r'<title>.*?</title>', '<title>Prácticas Jurídicas · Autocontrol de lectura · Bloque %d</title>' % c['n'], s, count=1)
  s = s.replace('#8e1f1f', c['color'])
  s = s.replace('Instrumento de Estudio de Derecho Internacional', 'Instrumento de Estudio de Prácticas Jurídicas')
  s = s.replace('</style>', EXTRA_CSS.replace('VAR_COLOR', c['color']) + '\n</style>', 1)
  s = s.replace('</head>', PIEL[bloque]['fuentes'] + '\n<link rel="stylesheet" href="../recursos/%s">\n<style>%s</style>\n</head>'
                % (PIEL[bloque]['css'], AC_CSS[bloque]), 1)
  s = s.replace('<body', '<body data-piel="%s"' % bloque.lower(), 1)
  return s, total

EXTRA_CSS = '''
/* --- Prácticas Jurídicas: notas, ejemplos y esquemas --- */
aside.conexion,aside.ejemplo,aside.actualizacion{border-radius:4px;padding:.9em 1.1em .3em;margin:1.2em 0;break-inside:avoid}
aside.conexion{background:#f6f2ea;border:1px solid #d6c8a6;border-left:4px solid VAR_COLOR}
aside.ejemplo{background:#fbf7ec;border:1px solid #d6c8a6;border-left:4px solid #a5822e}
aside.actualizacion{background:#fff6e0;border:1px solid #e3c98a;border-left:4px solid #b7791f}
aside.conexion .rotulo,aside.ejemplo .rotulo,aside.actualizacion .rotulo{display:block;font-size:.7rem;letter-spacing:.16em;text-transform:uppercase;margin-bottom:.3em;color:VAR_COLOR}
aside.ejemplo .rotulo{color:#7d5c2e} aside.actualizacion .rotulo{color:#8a5a12}
aside .tit{display:block;font-weight:600;margin-bottom:.4em}
aside h5{font-size:.95rem;margin:.9em 0 .3em}
p.transferencia{font-style:italic} p.transferencia b{display:block;font-style:normal;font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:VAR_COLOR}
.esq{font-size:.86rem;line-height:1.4}
.esq-tit{text-align:center;font-weight:600;margin:0 0 .6em;text-indent:0}
.esq-fila{display:grid;grid-template-columns:repeat(var(--n),minmax(0,1fr));gap:.5em}
.esq-nodo{border:1px solid #d6c8a6;border-top:3px solid VAR_COLOR;background:#fff;padding:.5em .6em;border-radius:3px}
.esq-nodo b{display:block;margin-bottom:.25em}
.esq-nodo span{color:#5b4a3a}
.esq.flujo .esq-nodo{position:relative}
.esq-flecha{text-align:center;color:VAR_COLOR;margin:.2em 0}
.esq-nota{font-style:italic;text-align:center;margin:.6em 0 0;text-indent:0}
@media (max-width:700px){.esq-fila{grid-template-columns:minmax(0,1fr)}}
'''

sys.path.insert(0, str(Path(__file__).resolve().parent))
from parche_codigo_ac import aplicar

def main():
  ruta_p, ruta_t = sys.argv[1], sys.argv[2]
  spec = importlib.util.spec_from_file_location('preguntas', ruta_p)
  mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
  plantilla = Path(ruta_t).read_text(encoding='utf-8')
  for b in BLOQUES:
    doc = leer(b)
    d = RAIZ / ('contenido-b%d' % BLOQUES[b]['n']); d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(contenido(b, doc), encoding='utf-8')
    a, total = autocontrol(b, doc, mod.P, plantilla)
    d = RAIZ / ('autocontrol-b%d' % BLOQUES[b]['n']); d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(aplicar(a), encoding='utf-8')
    print(b, 'secciones', len(doc['secciones']), 'apartados', total)

if __name__ == '__main__':
  main()
