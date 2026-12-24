# -*- coding: utf-8 -*-
"""Genera la descripción de cada tarea del EVEA (curso 2076) con la estructura
que pidió el docente el 16/12/2026:

  Tarea · Descripción · Orientaciones metodológicas · Instrucciones ·
  Recursos · Rúbrica · botón «INICIAR LA TAREA» (si es interactiva o con agente)

Salida: _etiquetas/TAREA_<cmid>.html. Moodle las copia desde GitHub Pages.
Uso: python3 _fuentes/mk_tareas.py
"""
import html, os

BASE = 'https://carloseduardochica-art.github.io/aula-practicas/'
COLOR = {'B1': ('#8b1a2b', '#fbf3f4'), 'B2': ('#1d5752', '#eef6f5'),
         'EF': ('#7b3fc4', '#f7f2fd'), 'SP': ('#4b5563', '#f3f4f6')}
COMP = {'AD': 'Aprendizaje en contacto con el docente', 'AA': 'Aprendizaje autónomo',
        'AP': 'Aprendizaje práctico-experimental', 'EF': 'Evaluación final', 'SP': 'Supletorio'}

e = html.escape


def bloque(titulo, cuerpo, c):
    return (f'<div style="margin:0 0 14px"><p style="margin:0 0 6px;font-size:.78rem;letter-spacing:.08em;'
            f'font-weight:700;color:{c}">{e(titulo).upper()}</p>{cuerpo}</div>')


def parrafos(lista):
    return ''.join(f'<p style="margin:0 0 6px">{x}</p>' for x in lista)


def lista(items, ordenada=False):
    tag = 'ol' if ordenada else 'ul'
    return f'<{tag} style="margin:0;padding-left:22px">' + ''.join(
        f'<li style="margin:0 0 4px">{x}</li>' for x in items) + f'</{tag}>'


def rubrica(filas, niveles, c, claro):
    th = ''.join(f'<th style="border:1px solid #d6d6d6;padding:6px 8px;background:{c};color:#ffffff;text-align:left">{e(n)}</th>' for n in ['Criterio'] + niveles)
    trs = ''
    for crit, pts, celdas in filas:
        tds = ''.join(f'<td style="border:1px solid #d6d6d6;padding:6px 8px;vertical-align:top">{x}</td>' for x in celdas)
        trs += (f'<tr><td style="border:1px solid #d6d6d6;padding:6px 8px;vertical-align:top;background:{claro}">'
                f'<span style="font-weight:700">{e(crit)}</span><br><span style="font-size:.85rem">{e(pts)}</span></td>{tds}</tr>')
    return (f'<div style="overflow-x:auto"><table style="border-collapse:collapse;width:100%;font-size:.88rem">'
            f'<thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')


def boton(url, texto='INICIAR LA TAREA', c='#8b1a2b'):
    return (f'<p style="text-align:center;margin:16px 0"><a href="{url}" target="_blank" rel="noopener" '
            f'style="display:inline-block;background:{c};color:#ffffff;padding:12px 26px;border-radius:8px;'
            f'text-decoration:none;font-weight:700;letter-spacing:.06em;white-space:nowrap">{e(texto)}</a></p>')


def tarea(t):
    c, claro = COLOR[t['bloque']]
    cab = (f'<div style="background:{c};color:#ffffff;padding:12px 18px">'
           f'<span style="font-size:.75rem;letter-spacing:.1em;font-weight:700;color:#ffffff">{e(t["etiqueta"])}</span><br>'
           f'<span style="font-size:1.15rem;font-weight:700;color:#ffffff">{e(t["titulo"])}</span></div>')
    cuerpo = ''
    cuerpo += bloque('Tarea', parrafos([t['tarea']]), c)
    cuerpo += bloque('Descripción', parrafos(t['descripcion']), c)
    if t.get('url'):
        cuerpo += boton(t['url'], t.get('boton', 'INICIAR LA TAREA'), c)
    cuerpo += bloque('Orientaciones metodológicas', lista(t['orientaciones']), c)
    cuerpo += bloque('Instrucciones', lista(t['instrucciones'], True), c)
    cuerpo += bloque('Recursos', lista(t['recursos']), c)
    tit = 'Rúbrica · ' + t['puntos'] + (' · precalificada por el agente' if t.get('precal') else '')
    nota = (f'<p style="margin:8px 0 0;font-size:.88rem">{t["precal"]}</p>' if t.get('precal') else '')
    cuerpo += bloque(tit, rubrica(t['rubrica'], t['niveles'], c, claro) + nota, c)
    pie = (f'<div style="background:{claro};padding:10px 18px;font-size:.9rem;border-top:1px solid #e5e5e5">'
           f'<p style="margin:0 0 4px"><span style="font-weight:700">Uso de IA:</span> {t["ia"]}</p>'
           f'<p style="margin:0"><span style="font-weight:700">Entrega:</span> {t["entrega"]}</p></div>')
    return (f'<div style="border:2px solid {c};border-radius:12px;overflow:hidden;max-width:900px">{cab}'
            f'<div style="padding:16px 18px">{cuerpo}</div>{pie}</div>')


NIV3 = ['Excelente', 'Suficiente', 'Insuficiente']

TAREAS = {
 136843: dict(bloque='B1', etiqueta='Bloque 1 · AD · Taller 1 · 10 puntos · cierra el 05/01/2027',
   titulo='Organizador gráfico sobre la clase magistral #1 «Audiencia de una Acción de Protección»',
   tarea='Construir, nodo por nodo, el organizador gráfico de la audiencia de una Acción de Protección a partir de la clase magistral #1, defender en él una tesis del caso y mejorarlo con las preguntas de un crítico socrático.',
   descripcion=['Usted arma el mapa en un instrumento interactivo. Un crítico socrático, conectado a la IA del aula, lee su mapa entero y le pregunta por los nodos más débiles: no le da la respuesta, le obliga a precisar la norma, el hecho o la consecuencia. Usted corrige y responde. La IA ayuda; el trabajo lo termina usted. Al final recibe un acta con su organizador gráfico ya dibujado y su nota previa.'],
   url=BASE + 'taller-1/',
   orientaciones=['Vea primero la clase magistral #1 completa (está en este bloque) y anote el minuto de cada momento de la audiencia.',
     'Escriba con sus palabras: cada nodo pide al menos 35 palabras propias, la norma que lo sostiene (CRE o LOGJCC), el minuto de la clase y la razón que lo une con el nodo siguiente.',
     'Trate al crítico como a un juez exigente: responda lo que pregunta, con artículo, y corrija el nodo; una corrección cosmética no cierra la ronda.',
     'Tiene un solo comodín en toda la tarea: una pista, una radiografía del mapa o una ronda extra del crítico. No regala puntos: le ayuda a corregir. Úselo cuando de verdad lo necesite; el acta lo registra.',
     'Si consulta otra IA, pídale que le pregunte, no que le escriba, y declárelo.'],
   instrucciones=['Pulse «INICIAR LA TAREA», escriba su nombre completo y su cédula.',
     'Arme los 8 nodos: hechos y derecho vulnerado, legitimación, procedencia y mera legalidad, demanda y calificación, desarrollo de la audiencia, prueba y carga, sentencia y reparación integral, apelación y cumplimiento. Escriba también su tesis del caso (25 palabras o más).',
     'Pida la revisión al crítico socrático y cierre sus rondas (una o dos) corrigiendo y respondiendo con al menos 25 palabras.',
     'Declare el uso de IA y escriba su reflexión final (60 palabras o más).',
     'Descargue el acta en PDF y súbala en esta tarea.'],
   recursos=['Clase magistral #1 (en este bloque).', 'Instrumento de estudio del Bloque 1, revista «Expediente Antivirus».',
     'Constitución de la República del Ecuador y LOGJCC.'],
   puntos='10 puntos', niveles=NIV3,
   rubrica=[('Estructura del proceso', '3 pts', ['Los 8 nodos completos (35 palabras propias o más), en orden, conectados entre sí y con el caso.', 'Algunos nodos quedan cortos o genéricos.', 'Mapa incompleto.']),
            ('Fundamento normativo', '3 pts', ['Cada nodo cita el artículo correcto de la CRE o la LOGJCC y lo usa bien.', 'Faltan normas o hay citas imprecisas.', 'Sin normas, o con artículos que no existen.']),
            ('Anclaje en la clase magistral', '2 pts', ['Cada nodo trae el minuto de la clase que lo sostiene.', 'Faltan minutos en varios nodos.', 'Sin anclaje en la clase.']),
            ('Mejora con el crítico', '2 pts', ['Responde al crítico, corrige de verdad y la versión final queda sin nodos débiles.', 'Corrige poco o quedan nodos débiles.', 'No responde o solo maquilla el texto.'])],
   precal='El instrumento calcula una nota sugerida con estos criterios (nodos completos, nodos con la norma que corresponde, nodos con minuto y nodos que siguen débiles) y la imprime en el acta, en enteros o medios puntos. Esa nota es <span style="font-weight:700">referencial</span>: la calificación definitiva la pone el docente al leer el acta.',
   ia='requerida dentro del instrumento: el crítico socrático usa la IA del aula para preguntar, nunca para escribir ni para calificar. Otra IA externa solo con declaración. El instrumento no permite pegar texto y registra las salidas de la página.',
   entrega='suba el acta en PDF que descarga al terminar. El docente verifica su código.'),

 136846: dict(bloque='B1', etiqueta='Bloque 1 · AA · 10 puntos · cierra el 10/01/2027',
   titulo='Demanda de Acción de Protección',
   tarea='Redactar, como abogado patrocinador de la parte afectada, una demanda de Acción de Protección (con medidas cautelares conjuntas cuando el caso lo exija), conforme al artículo 10 de la LOGJCC.',
   descripcion=['Litigación constitucional estratégica frente a nodos críticos estatales y privados. Es una actividad individual. El trabajo exige superar la tensión entre la mera legalidad ordinaria y la justicia constitucional, con control de constitucionalidad y convencionalidad fundamentado en la jurisprudencia vinculante de la Corte Constitucional.'],
   orientaciones=['Abandone el formalismo civil: la demanda constitucional no sigue la rigidez del COGEP. Argumente desde principios, gravedad del daño y ponderación de derechos; evite pretensiones puramente patrimoniales o de mera legalidad (Sentencia 1158-17-EP/21).',
     'Analice la asimetría de poder: según el caso, desarme la justificación de «falta de presupuesto» del ente público o supere el test de procedencia contra particulares (subordinación, indefensión, servicio público delegado).',
     'Use el precedente con estrategia: extraiga la ratio decidendi y aplíquela por analogía estricta; no transcriba páginas de jurisprudencia.',
     'Diseñe la reparación integral con todas las dimensiones del artículo 18 de la LOGJCC: restitución, rehabilitación, satisfacción y garantías de no repetición.'],
   instrucciones=['Revise el anexo «Casos Prácticos de Litigación AP» de esta tarea. Caso 1 (Elena y Clara, omisión del MSP): apellidos de la A a la L. Caso 2 (Mateo, algoritmo UDP): apellidos de la M a la Z. Resolver el caso que no le corresponde vale 0.',
     'Siga este orden: juez competente; generales de ley y legitimación activa y pasiva; relación circunstanciada de los hechos; medidas cautelares conjuntas, si proceden; derechos vulnerados y argumentación (tesis, base fáctica y conclusión); declaración de no haber interpuesto otra garantía por los mismos hechos; pretensión y reparación integral.',
     'Formato: PDF, Arial o Times New Roman 12, interlineado 1,5, justificado, máximo 6 páginas sin la portada, citas en APA 7.',
     'Al final, añada el rastro de decisiones: qué buscó, qué consultó y qué corrigió.'],
   recursos=['CRE: arts. 11, 75, 76, 86, 87 y 88.', 'LOGJCC: arts. 6, 7, 8, 10, 18, 26, 27, 39, 40, 41 y 42.',
     'Clase magistral #1 e instrumento de estudio del Bloque 1.',
     'Sentencias de la Corte Constitucional: 1158-17-EP/21, 282-13-JP/19, 679-18-JP/20, 12-23-JC-24 y 102-13-SEP-CC.'],
   puntos='10 puntos', niveles=['Cumple', 'Insuficiente', 'Nulo'],
   rubrica=[('Sustentación teórica y jurisprudencial', '3 pts', ['Extrae la ratio de los precedentes obligatorios (679-18-JP/20 en el Caso 1; 282-13-JP/19 en el Caso 2) y la aplica por analogía estricta. (3)', 'Cita jurisprudencia de forma mecánica o confunde obiter dicta con precedente. (1,5)', 'Sin soporte jurisprudencial o con sentencias impertinentes. (0)']),
            ('Estrategia procesal y nodos críticos', '3 pts', ['Caso 1: justifica verosimilitud y peligro en la demora para las cautelares. Caso 2: desarticula la cláusula arbitral y supera el test contra particulares. (3)', 'Aborda las trampas con debilidad y cae en legalidad ordinaria. (1,5)', 'Ignora los nodos críticos e incurre en el art. 42 de la LOGJCC. (0)']),
            ('Técnica de reparación integral', '2 pts', ['Esquema sistémico conforme al art. 18 de la LOGJCC, con medidas materiales e inmateriales. (2)', 'Reduce la reparación a una indemnización. (1)', 'Omite la reparación o pide algo inejecutable. (0)']),
            ('Rigor formal (art. 10 LOGJCC)', '2 pts', ['Cumple todos los requisitos, con redacción jurídica fluida y coherente. (2)', 'Omite requisitos no esenciales o la narración es confusa. (1)', 'Faltan requisitos sustanciales o hay uso de IA sin control. (0)'])],
   ia='permitida con declaración. La IA puede ayudarle a revisar, no a redactar. Declare al final qué le pidió y qué aceptó o descartó.',
   entrega='un solo archivo PDF en esta tarea.'),

 136844: dict(bloque='B1', etiqueta='Bloque 1 · AP · 10 puntos · cierra el 17/01/2027',
   titulo='Simulación de Audiencia de Acción de Protección',
   tarea='Simular en grupo una audiencia de Acción de Protección conforme a la LOGJCC, grabarla y entregar el enlace junto con el documento del caso.',
   descripcion=['Es la puesta en escena de lo aprendido en el Bloque 1. Cuatro roles: juez (que también actúa como secretario), abogado de la parte accionante, abogado de la parte accionada y amicus curiae. La demanda que redactó en la tarea anterior puede ser su insumo.'],
   orientaciones=['Formen grupos de 4 y acuerden un caso hipotético de Acción de Protección.',
     'El juez dirige según la LOGJCC: instala la audiencia, pide al secretario constatar la comparecencia, fija los tiempos, interrumpe cuando corresponde, recibe la prueba, da las réplicas y la última palabra, y dicta la sentencia oral.',
     'Cada rol argumenta con norma y precedente, no con opiniones. El amicus aporta un punto de vista técnico que el juez debe valorar.',
     'La actividad exige respeto y seriedad: es una audiencia, no una dramatización.'],
   instrucciones=['Un integrante envía al correo institucional del docente (carlos.chica@ucacue.edu.ec) el caso y los roles.',
     'Redacten un documento breve con el resumen del caso y de la demanda.',
     'Graben la audiencia y súbanla a YouTube en modo Oculto.',
     'Todos los integrantes suben aquí el documento y pegan el enlace del video.',
     'Si el grupo no se completa o no tiene cómo grabar, avisen al docente: él asume el rol de juez o facilita un enlace institucional.'],
   recursos=['LOGJCC (arts. 8, 13, 14, 15, 17 y 18) y CRE (arts. 86 y 88).', 'Clase magistral #1 e instrumento de estudio del Bloque 1.',
     'Grabaciones de las clases y bibliografía complementaria.'],
   puntos='10 puntos', niveles=NIV3,
   rubrica=[('Dominio del rol y del procedimiento', '4 pts', ['Cada rol actúa conforme a la LOGJCC y la audiencia sigue su orden. (4)', 'Hay saltos de procedimiento o roles poco claros. (2)', 'No se respeta el procedimiento. (0)']),
            ('Argumentación con norma y precedente', '3 pts', ['Las intervenciones citan artículos y precedentes pertinentes. (3)', 'Argumentos generales con pocas normas. (1,5)', 'Opiniones sin sustento. (0)']),
            ('Documento del caso y sentencia oral', '2 pts', ['Caso claro y sentencia oral coherente con lo debatido. (2)', 'Caso o sentencia incompletos. (1)', 'Falta el documento o la sentencia. (0)']),
            ('Participación y formalidad', '1 pt', ['Todos participan con seriedad y lenguaje forense. (1)', 'Participación desigual. (0,5)', 'No participan todos. (0)'])],
   ia='permitida para preparar el caso, con declaración en el documento. La audiencia es en vivo y sin guion leído.',
   entrega='el documento del caso y el enlace del video, cada integrante en su propia entrega.'),

 136845: dict(bloque='B1', etiqueta='Bloque 1 · AA · Autocontrol · 5 puntos · cierra el 14/01/2027',
   titulo='Autocontrol: Práctica en el área del Derecho Constitucional',
   tarea='Comprobar su lectura del instrumento de estudio del Bloque 1 en el autocontrol interactivo y entregar aquí el código de validación.',
   descripcion=['El autocontrol tiene 17 apartados y las preguntas se asignan según el último dígito de su cédula. Al terminar le entrega un código de validación con su nota y la hora de cierre.'],
   url=BASE + 'autocontrol-b1/', boton='INICIAR LA TAREA',
   orientaciones=['Lea antes el instrumento de estudio del Bloque 1: el autocontrol sale de él.', 'Responda con calma; la página registra el tiempo y las salidas.'],
   instrucciones=['Pulse «INICIAR LA TAREA», escriba su nombre completo y su cédula, y responda todos los apartados.',
     'Copie el código de validación del final. También puede descargar la constancia en PDF.',
     'Vuelva aquí, pulse «Intente resolver el cuestionario ahora» y pegue el código en la única pregunta.', 'Envíe.'],
   recursos=['Instrumento de estudio del Bloque 1, revista «Expediente Antivirus».'],
   puntos='5 puntos', niveles=['Válido', 'Observado', 'No válido'],
   rubrica=[('Código de validación', '5 pts', ['El código coincide: vale la nota que calcula el instrumento. (hasta 5)', 'Fuera de plazo o con alertas de integridad: el docente revisa. (según revisión)', 'Código alterado o ajeno. (0)'])],
   ia='prohibida. Es una comprobación de su propia lectura.',
   entrega='el código pegado en la única pregunta de este cuestionario.'),

 136855: dict(bloque='B2', etiqueta='Bloque 2 · AD · Taller 2 · 10 puntos · cierra el 01/02/2027',
   titulo='El interrogatorio al funcionario virtual sobre la clase magistral #2',
   tarea='Interrogar a la funcionaria que hizo las actuaciones previas y el dictamen de un sumario administrativo, descubrir sus vicios y escribir el alegato de defensa.',
   descripcion=['Es una variante del foro socrático: aquí las preguntas las hace usted. Defiende a una servidora del hospital destituida tras un sumario y entrevista a la analista de Talento Humano, que responde con la IA del aula. Ella dice la verdad, pero solo responde lo que se le pregunta con precisión.'],
   url=BASE + 'taller-2/',
   orientaciones=['Vea la clase magistral #2 (está en este bloque) y lea el expediente que le muestra el instrumento.',
     'Pregunte como en una audiencia: una sola cosa por pregunta, con datos que se puedan pedir (fechas, documentos, notificación, prueba, resolución). Las preguntas vagas gastan su cupo y quedan en el acta.',
     'La funcionaria no le dirá «hay un vicio»: usted lo descubre comparando su respuesta con la norma.'],
   instrucciones=['Pulse «INICIAR LA TAREA», escriba su nombre completo y su cédula.',
     'Use sus 18 preguntas. Su libreta de hallazgos se marca sola; hay cinco vicios por descubrir.',
     'Por cada vicio, escriba el alegato: el hecho que lo prueba, la norma violada con artículo y la consecuencia (al menos 35 palabras). Luego, la pretensión y la vía.',
     'Descargue el acta en PDF y súbala en esta tarea.'],
   recursos=['Clase magistral #2 (en este bloque).', 'Instrumento de estudio del Bloque 2, expediente administrativo.', 'Acuerdo MDT-2026-026, que rige el caso; LOSEP y su Reglamento, COA y CRE.'],
   puntos='10 puntos', niveles=NIV3,
   rubrica=[('Estrategia del interrogatorio', '3 pts', ['Preguntas precisas, una cosa por pregunta, sin repetir.', 'Muchas preguntas vagas o repetidas.', 'Interrogatorio sin estrategia.']),
            ('Vicios descubiertos', '3 pts', ['Descubre 4 o 5 de los cinco vicios.', 'Descubre 2 o 3.', 'Descubre 1 o ninguno.']),
            ('Alegato con norma', '3 pts', ['Cada vicio tiene hecho, artículo y consecuencia.', 'Alegatos sin artículo o sin consecuencia.', 'Alegato genérico.']),
            ('Pretensión y vía', '1 pt', ['Pide lo correcto, ante quién y en qué término.', 'Pretensión incompleta.', 'Sin pretensión.'])],
   precal='El instrumento calcula una nota sugerida con estos criterios (precisión de las preguntas, vicios descubiertos, artículos citados por vicio y pretensión) y la imprime en el acta. Esa nota es <span style="font-weight:700">referencial</span>: la calificación definitiva la pone el docente al leer el acta.',
   ia='integrada: la funcionaria responde con la IA del aula, pero los hallazgos y la nota los deciden reglas fijas. Puede usar otra IA para preparar sus preguntas, no para hacerlas. El instrumento no permite pegar texto y registra las salidas.',
   entrega='suba el acta en PDF con la transcripción de su entrevista. El docente verifica su código.'),

 136857: dict(bloque='B2', etiqueta='Bloque 2 · AA · Autocontrol · 5 puntos · cierra el 31/01/2027',
   titulo='Autocontrol: Práctica en el área de Derecho Administrativo',
   tarea='Comprobar su lectura del instrumento de estudio del Bloque 2 en el autocontrol interactivo y entregar aquí el código de validación.',
   descripcion=['El autocontrol tiene 12 apartados y las preguntas se asignan según el último dígito de su cédula. Al terminar le entrega un código de validación con su nota y la hora de cierre.'],
   url=BASE + 'autocontrol-b2/',
   orientaciones=['Lea antes el instrumento de estudio del Bloque 2: el autocontrol sale de él.', 'Responda con calma; la página registra el tiempo y las salidas.'],
   instrucciones=['Pulse «INICIAR LA TAREA», escriba su nombre completo y su cédula, y responda todos los apartados.',
     'Copie el código de validación del final. También puede descargar la constancia en PDF.',
     'Vuelva aquí, pulse «Intente resolver el cuestionario ahora» y pegue el código en la única pregunta.', 'Envíe.'],
   recursos=['Instrumento de estudio del Bloque 2, expediente administrativo.'],
   puntos='5 puntos', niveles=['Válido', 'Observado', 'No válido'],
   rubrica=[('Código de validación', '5 pts', ['El código coincide: vale la nota que calcula el instrumento. (hasta 5)', 'Fuera de plazo o con alertas de integridad: el docente revisa. (según revisión)', 'Código alterado o ajeno. (0)'])],
   ia='prohibida. Es una comprobación de su propia lectura.',
   entrega='el código pegado en la única pregunta de este cuestionario.'),

 136859: dict(bloque='B2', etiqueta='Bloque 2 · AA · Trabajo grupal · 10 puntos · cierra el 01/02/2027',
   titulo='El Panel de Control de Legalidad (video-debate)',
   tarea='Actuar como un panel de abogados litigantes que explica, con su lectura asignada, cómo se usa una herramienta de control de la legalidad en el litigio ecuatoriano.',
   descripcion=['Herramientas jurídicas para el control de la legalidad administrativa: del COA a la Corte Constitucional. No es un resumen escrito: cada grupo analiza su fuente, resuelve preguntas estratégicas y graba un debate.'],
   orientaciones=['Grupo 1, control administrativo: COA, arts. 217 a 234, y el capítulo de recursos de Andrés Moreta. ¿Qué diferencia estratégica hay entre apelación y revisión extraordinaria? ¿Siempre hay que agotar la vía administrativa?',
     'Grupo 2, control jurisdiccional: «Acciones contencioso administrativas» y la Sentencia 2006-18-EP/24. ¿Qué cuellos de botella señala la Corte? ¿Cuándo procede la plena jurisdicción y cuándo la acción objetiva?',
     'Grupo 3, control cautelar: jurisprudencia de la Corte Constitucional de 2023 sobre medidas cautelares. ¿Cuándo pedir la cautelar administrativa del COA y cuándo la constitucional autónoma? ¿Qué dice la Corte sobre su abuso?',
     'Grupo 4, teoría de la nulidad: Gordillo, control de la administración y vicios del acto. ¿Por qué el juez puede anular un acto sin violar la separación de poderes? ¿Cómo se vincula con la tutela judicial efectiva?',
     'No lean un guion: simulen una mesa redonda de abogados que analizan un caso.'],
   instrucciones=['Organícense en grupos de 4 y revisen el archivo «Control de lectura grupal: asignaciones específicas».',
     'Graben por Zoom, Teams o Meet con todas las cámaras encendidas, entre 10 y 12 minutos: introducción (1 min), exposición de fuentes (4), debate de las preguntas (5) y consejo práctico final (1 a 2).',
     'Suban el video a YouTube en modo Oculto, o a OneDrive o Drive con enlace público.',
     'Un solo integrante sube el enlace aquí, con los nombres del grupo.'],
   recursos=['Bibliografía complementaria del Bloque 2 (COA, sentencias de la Corte Constitucional, Moreta y Gordillo).',
     'Clase sobre control de legalidad y jurisdicción (unidad 2.3).', 'Plataforma de videoconferencia para grabar.'],
   puntos='10 puntos', niveles=NIV3,
   rubrica=[('Dominio del material de lectura', '4 pts', ['Citan artículos, párrafos de sentencias o conceptos exactos. (4)', 'Mencionan la lectura de forma general. (2)', 'No leyeron el material. (0 a 1)']),
            ('Análisis y respuesta a las preguntas', '3 pts', ['Responden con pensamiento crítico y conexión con la práctica. (3)', 'Responden de forma literal, sin debate. (1,5)', 'No responden o responden mal. (0)']),
            ('Dinámica del panel y expresión oral', '3 pts', ['Todos participan, con vocabulario técnico y en el tiempo. (3)', 'Uno domina o leen apuntes; exceden el tiempo. (1,5)', 'Video incomprensible o sin todos. (0)'])],
   ia='permitida para preparar, con declaración en la descripción del video. El debate es suyo y sin guion leído.',
   entrega='el enlace del video, subido por un integrante, con los nombres del grupo.'),

 136858: dict(bloque='B2', etiqueta='Bloque 2 · AA · Trabajo grupal · 10 puntos · cierra el 05/02/2027',
   titulo='Contestación a sumario administrativo',
   tarea='Redactar, como abogado defensor, la contestación a los indicios de una falta grave que la UATH comunica al servidor, con respuesta a cada indicio, excepciones y pruebas de descargo.',
   descripcion=['El sumario es donde el Estado ejerce su poder punitivo más severo contra un servidor público: la destitución. Recibirá un caso con vicios de procedimiento y de fondo, y deberá contestarlo dentro del término que manda la ley.'],
   orientaciones=['Cuidado con los términos: el Acuerdo MDT-2026-026 da siete días de término para contestar (art. 24), no los diez del COA ni los tres del art. 64, que son para autoridades del nivel jerárquico superior. Su escrito debe reflejarlo.',
     'Demuestre rigor técnico: no basta con decir que su cliente es inocente. Subsuma los hechos en la LOSEP y ataque el uso del Acuerdo MDT-2024-175, derogado, en lugar del MDT-2026-026, vigente desde el 9 de febrero de 2026.',
     'No confunda dos relojes: la caducidad (la UATH debió comunicar los indicios en 7 días, arts. 21 y 34), que se declara de oficio, y la prescripción (90 días para sancionar, art. 3 y art. 92 de la LOSEP), que solo declara el juez.',
     'El COA se aplica de forma supletoria en materia de nulidades.'],
   instrucciones=['Identifique su caso por la inicial de su primer apellido. Caso 1, de la A a la L: el Dr. Roberto Cedeño y la notificación tardía (caducidad, prescripción y norma derogada). Caso 2, de la M a la Z: la Ing. Mariana Torres y la falta de probidad sin prueba (tipicidad, prueba y norma derogada).',
     'Estructura obligatoria (art. 25 del Acuerdo): autoridad a la que se dirige; datos del servidor, institución, unidad, cargo y correo para notificaciones; respuesta a cada indicio; excepciones de fondo y forma; pruebas de descargo documentales y testimoniales, con lo que declarará cada testigo; petición clara de archivo; firmas del servidor y de su abogado.',
     'Entregue un PDF con formato de escrito real.'],
   recursos=['LOSEP, arts. 48 y 71.', 'Reglamento General a la LOSEP, arts. 91 y 92.', 'Norma técnica para la sustanciación de sumarios (Acuerdo MDT-2026-026), arts. 3 y 20 a 29.', 'COA, supletorio para nulidades.'],
   puntos='10 puntos', niveles=['Excelente', 'Bueno', 'No cumple'],
   rubrica=[('Excepciones y argumentación jurídica', '5 pts', ['Identifica la excepción principal (caducidad y prescripción en el Caso 1; falta de tipicidad en el Caso 2) y ataca el uso de la norma derogada. (5)', 'Defiende al cliente sin estructurar excepciones o confunde los términos del Acuerdo con los del COA. (2 a 3)', 'Relato subjetivo sin LOSEP. (0)']),
            ('Estructura procesal y formalidad', '3 pts', ['Formato real de contestación y presentación dentro del término de 7 días. (3)', 'Omite partes del escrito o parece un ensayo. (1,5)', 'Sin formato legal. (0)']),
            ('Anuncio de prueba', '2 pts', ['Individualiza la prueba y explica su utilidad. (2)', 'Menciona pruebas sin individualizarlas. (1)', 'Sin anuncio de prueba. (0)'])],
   ia='permitida con declaración. La IA puede revisar, no redactar. Declare al final qué le pidió.',
   entrega='un solo archivo PDF en esta tarea.'),

 136856: dict(bloque='B2', etiqueta='Bloque 2 · AP · 10 puntos · cierra el 07/02/2027',
   titulo='Simulación de Audiencia de Sumario Administrativo',
   tarea='Simular en grupo la audiencia de un sumario administrativo conforme a la LOSEP, su Reglamento y la norma técnica del MDT, grabarla y entregar el enlace con el documento del caso.',
   descripcion=['Usen el caso de su contestación a sumario. Cuatro roles: legitimado activo (la institución), sumariado con su defensa, Experto de Sumarios del Ministerio del Trabajo, que dirige la audiencia y resuelve, y Secretario Ad-Hoc, que constata la comparecencia y hace el extracto.'],
   orientaciones=['Formen grupos de 4 y acuerden el caso a partir de la tarea de contestación a sumario.',
     'La audiencia es única y telemática por regla general (art. 44). El Secretario Ad-Hoc constata la comparecencia; el Experto la instala y la dirige. Interviene primero la institución y luego el sumariado (art. 46).',
     'Sigan las tres fases del art. 48: saneamiento (hasta 5 minutos); prueba (hasta 20 minutos para objetar y hasta 30 para practicarla), y alegatos (20 minutos por parte y una réplica de 10).',
     'En el trámite real la resolución motivada se notifica por escrito en 5 días (art. 51). Para la tarea, el Experto la adelanta oralmente al cerrar.',
     'Respeten el procedimiento de la LOSEP, su Reglamento y el Acuerdo Ministerial MDT-2026-026.',
     'Las mejores simulaciones podrán difundirse en las redes de la Unidad Académica de Otras Modalidades de Estudio.'],
   instrucciones=['Un integrante envía al correo institucional del docente (carlos.chica@ucacue.edu.ec) el caso y los roles.',
     'Redacten un documento breve con el caso hipotético.',
     'Graben la audiencia y súbanla a YouTube en modo Oculto.',
     'Todos los integrantes suben aquí el documento y el enlace del video.',
     'Si no tienen cómo grabar por tiempo extendido, avisen al docente para recibir un enlace institucional.'],
   recursos=['LOSEP y su Reglamento General.', 'Acuerdo Ministerial MDT-2026-026.', 'COA, supletorio.', 'Clase magistral #2 e instrumento de estudio del Bloque 2.'],
   puntos='10 puntos', niveles=NIV3,
   rubrica=[('Dominio del rol y del procedimiento', '4 pts', ['Cada rol actúa conforme a la LOSEP y la norma técnica. (4)', 'Saltos de procedimiento o roles poco claros. (2)', 'No se respeta el procedimiento. (0)']),
            ('Argumentación con norma', '3 pts', ['Intervenciones con artículos pertinentes y prueba valorada. (3)', 'Argumentos generales. (1,5)', 'Opiniones sin sustento. (0)']),
            ('Documento del caso y resolución oral', '2 pts', ['Caso claro y resolución coherente con lo actuado. (2)', 'Incompletos. (1)', 'Faltan. (0)']),
            ('Participación y formalidad', '1 pt', ['Todos participan con seriedad. (1)', 'Participación desigual. (0,5)', 'No participan todos. (0)'])],
   ia='permitida para preparar el caso, con declaración en el documento. La audiencia es en vivo y sin guion leído.',
   entrega='el documento del caso y el enlace del video, cada integrante en su propia entrega.'),

 136870: dict(bloque='EF', etiqueta='Evaluación final · parte escrita · 8 puntos · cierra el 07/02/2027',
   titulo='Entrega de la resolución del caso «La receta, la sentencia y el sumario»',
   tarea='Resolver por escrito el caso Harvard del módulo en el Despacho por salas y entregar el acta que este genera.',
   descripcion=['El caso une los dos bloques: una Acción de Protección por el derecho a la salud y un sumario administrativo. Se trabaja en el Despacho, sala por sala; cada sala se abre cuando termina la anterior. Todo lo referente al caso está en «Presentación del caso | MC» del Bloque 1.'],
   url=BASE + 'caso-harvard/',
   orientaciones=['Repase antes los instrumentos de estudio de los dos bloques y sus tareas: el caso los integra.',
     'En cada sala decida como abogado: qué garantía, qué norma, qué prueba y qué pretensión.',
     'Declare en el Despacho si usó IA y para qué.'],
   instrucciones=['Pulse «INICIAR LA TAREA» y resuelva las cinco salas en orden.',
     'Al final, descargue el acta en PDF con su código de verificación. No la edite: un acta alterada no pasa la verificación.',
     'Suba el acta aquí antes del 07/02/2027, 23:59.'],
   recursos=['Presentación del caso (Bloque 1).', 'Instrumentos de estudio de los Bloques 1 y 2.', 'CRE, LOGJCC, LOSEP y COA.'],
   puntos='8 puntos', niveles=NIV3,
   rubrica=[('Identificación de la garantía y de la vía', '2 pts', ['Elige la garantía y la vía correctas y lo justifica con norma. (2)', 'Elige bien sin justificar. (1)', 'Vía equivocada. (0)']),
            ('Argumentación normativa y jurisprudencial', '3 pts', ['Cada decisión cita el artículo o el precedente que la sostiene. (3)', 'Normas citadas sin aplicarlas al caso. (1,5)', 'Sin normas. (0)']),
            ('Prueba y pretensión', '2 pts', ['Prueba pertinente y pretensión coherente con la reparación. (2)', 'Incompletas. (1)', 'Ausentes. (0)']),
            ('Declaración de IA e integridad del acta', '1 pt', ['Declaración honesta y acta verificable. (1)', 'Declaración incompleta. (0,5)', 'Acta alterada. (0)'])],
   precal='El Despacho calcula una nota sugerida con estos criterios (intentos en recepción, normas acertadas en la biblioteca, artículos citados, anexos clave, extensión del escrito, declaración de IA) y la imprime en el acta. Es <span style="font-weight:700">referencial</span>: la calificación definitiva la pone el docente al leer el acta.',
   ia='permitida para estudiar, con declaración en el Despacho. El razonamiento y las normas que cite son suyos.',
   entrega='el acta en PDF que entrega el Despacho.'),

 136871: dict(bloque='EF', etiqueta='Evaluación final · exposición · 12 puntos · 12/02/2027',
   titulo='Exposición de la resolución del caso «La receta, la sentencia y el sumario»',
   tarea='Sustentar oralmente la resolución del caso ante el docente y registrar aquí que la rindió.',
   descripcion=['Solo pueden exponer quienes entregaron el caso escrito. Después de exponer, añada en este foro un tema nuevo con la palabra SUSTENTADO: sin ese registro no se puede poner la nota.'],
   orientaciones=['Prepare una exposición breve que siga su acta: garantía, vía, normas, prueba y pretensión.',
     'Espere preguntas del docente sobre cualquier sala del Despacho.'],
   instrucciones=['Revise el calendario de exposiciones y llegue a su hora.', 'Exponga su resolución y responda las preguntas.', 'Añada aquí un tema nuevo con la palabra SUSTENTADO.'],
   recursos=['Su acta del Despacho.', 'Instrumentos de estudio de los dos bloques.'],
   puntos='12 puntos', niveles=NIV3,
   rubrica=[('Dominio del caso', '4 pts', ['Explica los hechos y su decisión sin leer. (4)', 'Lee o se pierde en los hechos. (2)', 'No domina el caso. (0)']),
            ('Argumentación normativa', '4 pts', ['Sostiene cada decisión con norma y precedente. (4)', 'Normas sin aplicación. (2)', 'Sin normas. (0)']),
            ('Respuesta a preguntas', '2 pts', ['Responde con precisión. (2)', 'Responde a medias. (1)', 'No responde. (0)']),
            ('Expresión oral y tiempo', '2 pts', ['Lenguaje forense y dentro del tiempo. (2)', 'Lenguaje informal o excede el tiempo. (1)', 'Exposición desordenada. (0)'])],
   ia='prohibida durante la exposición.',
   entrega='el tema nuevo con la palabra SUSTENTADO en este foro.'),

 136874: dict(bloque='SP', etiqueta='Supletorio · parte escrita · 8 puntos · 16/02/2027',
   titulo='Supletorio: entrega de la resolución del caso «La receta, la sentencia y el sumario»',
   tarea='Resolver por escrito el caso en el Despacho y entregar el acta, en la convocatoria supletoria.',
   descripcion=['Mismo caso y mismo Despacho que la evaluación final. Vale para quienes deben rendir el supletorio.'],
   url=BASE + 'caso-harvard/',
   orientaciones=['Repase los instrumentos de estudio de los dos bloques.', 'Declare en el Despacho si usó IA y para qué.'],
   instrucciones=['Pulse «INICIAR LA TAREA» y resuelva las salas en orden.', 'Descargue el acta en PDF sin editarla.', 'Súbala aquí el 16/02/2027.'],
   recursos=['Presentación del caso (Bloque 1).', 'Instrumentos de estudio de los Bloques 1 y 2.'],
   puntos='8 puntos', niveles=NIV3,
   rubrica=[('Identificación de la garantía y de la vía', '2 pts', ['Correctas y justificadas. (2)', 'Correctas sin justificar. (1)', 'Equivocadas. (0)']),
            ('Argumentación normativa y jurisprudencial', '3 pts', ['Cada decisión con su norma. (3)', 'Normas sin aplicar. (1,5)', 'Sin normas. (0)']),
            ('Prueba y pretensión', '2 pts', ['Pertinentes y coherentes. (2)', 'Incompletas. (1)', 'Ausentes. (0)']),
            ('Declaración de IA e integridad del acta', '1 pt', ['Honesta y verificable. (1)', 'Incompleta. (0,5)', 'Acta alterada. (0)'])],
   precal='El Despacho calcula una nota sugerida con estos criterios (intentos en recepción, normas acertadas en la biblioteca, artículos citados, anexos clave, extensión del escrito, declaración de IA) y la imprime en el acta. Es <span style="font-weight:700">referencial</span>: la calificación definitiva la pone el docente al leer el acta.',
   ia='permitida para estudiar, con declaración en el Despacho.',
   entrega='el acta en PDF que entrega el Despacho.'),

 136875: dict(bloque='SP', etiqueta='Supletorio · exposición · 12 puntos · 17/02/2027',
   titulo='Supletorio: exposición de la resolución del caso',
   tarea='Sustentar oralmente la resolución del caso en la convocatoria supletoria.',
   descripcion=['Solo exponen quienes entregaron el escrito del supletorio. El docente publicará el cronograma de exposiciones en Avisos.'],
   orientaciones=['Prepare una exposición breve que siga su acta.', 'Espere preguntas sobre cualquier sala del Despacho.'],
   instrucciones=['Inscriba su hora en el cronograma que publique el docente.', 'Exponga su resolución y responda las preguntas.'],
   recursos=['Su acta del Despacho.'],
   puntos='12 puntos', niveles=NIV3,
   rubrica=[('Dominio del caso', '4 pts', ['Sin leer y con precisión. (4)', 'Lee o se pierde. (2)', 'No domina. (0)']),
            ('Argumentación normativa', '4 pts', ['Con norma y precedente. (4)', 'Normas sin aplicar. (2)', 'Sin normas. (0)']),
            ('Respuesta a preguntas', '2 pts', ['Precisa. (2)', 'A medias. (1)', 'No responde. (0)']),
            ('Expresión oral y tiempo', '2 pts', ['Forense y a tiempo. (2)', 'Informal o excede. (1)', 'Desordenada. (0)'])],
   ia='prohibida durante la exposición.',
   entrega='la exposición, en la hora que inscriba.'),
}

if __name__ == '__main__':
    raiz = os.path.join(os.path.dirname(__file__), '..', '_etiquetas')
    for cmid, t in TAREAS.items():
        with open(os.path.join(raiz, f'TAREA_{cmid}.html'), 'w', encoding='utf-8') as f:
            f.write(tarea(t))
    print(len(TAREAS), 'tareas')
