#!/usr/bin/env python3
"""Arma cada episodio del cómic «Expediente Antivirus» como revista de estudio.

El texto de estudio NO se escribe aquí: se toma del instrumento de estudio ya
publicado (contenido-b1/index.html), capítulo por capítulo, para que el cómic
y el contenido científico digan exactamente lo mismo.

Estructura elegida por el docente (opción B, 18/12/2026): «expediente de litigio
por temas». Cada tema del sílabo es una página dominical en cinco tiempos:
1 el problema (viñetas), 2 el tratado (texto íntegro del instrumento),
3 la norma a la vista (texto literal), 4 lo que dijo la Corte (regla, cita y
estado de cada sentencia) y 5 la decisión (viñeta, nota de despacho de Valeria
y «el error del pasante»). El autocontrol NO va aquí: va en la tarea.

Uso:  python3 _fuentes/mk_comic.py      (escribe comic/bloque-1.html: la revista
      completa del bloque; cada episodio se abre al terminar de leer el anterior)
"""
import html, json, re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CONTENIDO = (RAIZ / 'contenido-b1' / 'index.html').read_text(encoding='utf-8')
CSS_REVISTA = (RAIZ / 'recursos' / 'comic.css').read_text(encoding='utf-8')


def capitulo(cap_id):
    """Devuelve los trozos de un capítulo: intro, artículos (por id) y conexión."""
    m = re.search(r'<section class="capitulo" id="%s">(.*?)</section>' % cap_id, CONTENIDO, re.S)
    cuerpo = m.group(1)
    cuerpo = re.sub(r'<header class="parte">.*?</header>', '', cuerpo, flags=re.S)
    conexion = ''
    mc = re.search(r'<aside class="conexion">.*?</aside>', cuerpo, re.S)
    if mc:
        conexion, cuerpo = mc.group(0), cuerpo.replace(mc.group(0), '')
    partes = re.split(r'(?=<h3 class="articulo")', cuerpo)
    intro, arts = partes[0], {}
    for p in partes[1:]:
        art_id = re.search(r'id="(art-[\d-]+)"', p).group(1)
        # «Viñeta 1.1.1» en el instrumento; aquí la viñeta es el dibujo, el texto es el artículo
        arts[art_id] = p.replace('<span class="n">Viñeta ', '<span class="n">Tema ')
    return intro, arts, conexion


def preambulo():
    m = re.search(r'<section class="preambulo" id="preambulo">.*?</header>\s*(<p>.*?</p>)', CONTENIDO, re.S)
    return m.group(1)


def css_revista():
    """Estilos del instrumento para los bloques de estudio (sin body ni print)."""
    ini = CSS_REVISTA.index('h3.articulo{')
    fin = CSS_REVISTA.index('.anexo p{')
    return CSS_REVISTA[ini:fin]


E = lambda s: html.escape(s, quote=True)

CREADOR = 'Creado por el Prof. Carlos Eduardo Chica Villacís'
CURSO = 'Prácticas Jurídicas en Materia Constitucional y Administrativa · 8.º ciclo, paralelo 8A · Derecho en línea · UCACUE · septiembre 2026 a febrero 2027'

# ------------------------------------------------------------------ normas
# Texto literal. Cotejado: arts. 32, 88 y 94 CRE con gob.ec (constitucion_de_bolsillo.pdf);
# art. 428 CRE con la cita de derechoecuador.com. Arts. 87, 424, 425, 426 CRE y art. 3 LOGJCC:
# transcritos del texto oficial (R. O. 449, 2008; R. O. 2.º Supl. 52, 2009), pendientes de
# cotejo del docente con el PDF de su cuaderno.
NORMAS = {
 'CRE 32': ('Constitución, art. 32 (primera oración)',
   ['La salud es un derecho que garantiza el Estado, cuya realización se vincula al ejercicio de otros derechos, entre ellos el derecho al agua, la alimentación, la educación, la cultura física, el trabajo, la seguridad social, los ambientes sanos y otros que sustentan el buen vivir.']),
 'CRE 424': ('Constitución, art. 424',
   ['La Constitución es la norma suprema y prevalece sobre cualquier otra del ordenamiento jurídico. Las normas y los actos del poder público deberán mantener conformidad con las disposiciones constitucionales; en caso contrario carecerán de eficacia jurídica.',
    'La Constitución y los tratados internacionales de derechos humanos ratificados por el Estado que reconozcan derechos más favorables a los contenidos en la Constitución, prevalecerán sobre cualquier otra norma jurídica o acto del poder público.']),
 'CRE 426': ('Constitución, art. 426 (incisos 2 y 3)',
   ['Las juezas y jueces, autoridades administrativas y servidoras y servidores públicos, aplicarán directamente las normas constitucionales y las previstas en los instrumentos internacionales de derechos humanos siempre que sean más favorables a las establecidas en la Constitución, aunque las partes no las invoquen expresamente.',
    'Los derechos consagrados en la Constitución y los instrumentos internacionales de derechos humanos serán de inmediato cumplimiento y aplicación. No podrá alegarse falta de ley o desconocimiento de las normas para justificar la vulneración de los derechos y garantías establecidos en la Constitución, para desechar la acción interpuesta en su defensa, ni para negar el reconocimiento de tales derechos.']),
 'CRE 425': ('Constitución, art. 425 (incisos 1 y 2)',
   ['El orden jerárquico de aplicación de las normas será el siguiente: La Constitución; los tratados y convenios internacionales; las leyes orgánicas; las leyes ordinarias; las normas regionales y las ordenanzas distritales; los decretos y reglamentos; las ordenanzas; los acuerdos y las resoluciones; y los demás actos y decisiones de los poderes públicos.',
    'En caso de conflicto entre normas de distinta jerarquía, la Corte Constitucional, las juezas y jueces, autoridades administrativas y servidoras y servidores públicos, lo resolverán mediante la aplicación de la norma jerárquica superior.']),
 'LOGJCC 3': ('LOGJCC, art. 3, numerales 1 y 2',
   ['1. Reglas de solución de antinomias.- Cuando existan contradicciones entre normas jurídicas, se aplicará la competente, la jerárquicamente superior, la especial, o la posterior.',
    '2. Principio de proporcionalidad.- Cuando existan contradicciones entre principios o normas, y no sea posible resolverlas a través de las reglas de solución de antinomias, se aplicará el principio de proporcionalidad. Para tal efecto, se verificará que la medida en cuestión proteja un fin constitucionalmente válido, que sea idónea, necesaria para garantizarlo, y que exista un debido equilibrio entre la protección y la restricción constitucional.']),
 'CRE 88': ('Constitución, art. 88',
   ['La acción de protección tendrá por objeto el amparo directo y eficaz de los derechos reconocidos en la Constitución, y podrá interponerse cuando exista una vulneración de derechos constitucionales, por actos u omisiones de cualquier autoridad pública no judicial; contra políticas públicas cuando supongan la privación del goce o ejercicio de los derechos constitucionales; y cuando la violación proceda de una persona particular, si la violación del derecho provoca daño grave, si presta servicios públicos impropios, si actúa por delegación o concesión, o si la persona afectada se encuentra en estado de subordinación, indefensión o discriminación.']),
 'CRE 87': ('Constitución, art. 87',
   ['Se podrán ordenar medidas cautelares conjunta o independientemente de las acciones constitucionales de protección de derechos, con el objeto de evitar o hacer cesar la violación o amenaza de violación de un derecho.']),
 'CRE 94': ('Constitución, art. 94',
   ['La acción extraordinaria de protección procederá contra sentencias o autos definitivos en los que se haya violado por acción u omisión derechos reconocidos en la Constitución, y se interpondrá ante la Corte Constitucional. El recurso procederá cuando se hayan agotado los recursos ordinarios y extraordinarios dentro del término legal, a menos que la falta de interposición de estos recursos no fuera atribuible a la negligencia de la persona titular del derecho constitucional vulnerado.']),
 'CRE 428': ('Constitución, art. 428',
   ['Cuando una jueza o juez, de oficio o a petición de parte, considere que una norma jurídica es contraria a la Constitución o a los instrumentos internacionales de derechos humanos que establezcan derechos más favorables que los reconocidos en la Constitución, suspenderá la tramitación de la causa y remitirá en consulta el expediente a la Corte Constitucional, que en un plazo no mayor a cuarenta y cinco días, resolverá sobre la constitucionalidad de la norma.',
    'Si transcurrido el plazo previsto la Corte no se pronuncia, el perjudicado podrá interponer la acción correspondiente.']),
}

# ----------------------------------------------------------- jurisprudencia
# estado: vig (vigente), deb (debatido / voto no mayoritario), ant (antecedente)
JURIS = {
 '679': dict(n='Sentencia 679-18-JP/20', estado=('vig', 'Vigente · jurisprudencia vinculante'),
   ratio='El derecho a medicamentos de calidad alcanza también a los que no constan en el Cuadro Nacional de Medicamentos Básicos, cuando no es posible usar las alternativas terapéuticas que el cuadro ofrece.',
   cita='«…las personas tienen derecho a recibir medicamentos cuando no consten en el cuadro básico siempre que no sea posible utilizar las alternativas terapéuticas disponibles en el CNMB.» (párr. 149)',
   uso='Es el precedente que pesa en el caso de Lucía: el cuadro básico no es un muro absoluto.'),
 '1116m': dict(n='Sentencia 1116-13-EP/20 · voto de mayoría', estado=('vig', 'Vigente'),
   ratio='No vulnera la seguridad jurídica el juez que, frente a una regla inferior contraria, aplica al caso concreto la norma constitucional superior (art. 425 CRE y art. 3.1 LOGJCC).',
   cita='«lo que hicieron los jueces constitucionales fue considerar que al caso concreto correspondía la aplicación de una norma jurídica superior, esto es, el artículo 68 de la Constitución.» (párr. 28)',
   uso='Enseña a aislar la regla inferior que choca y a resolver con la superior, sin «borrar» la norma del ordenamiento.'),
 'ant': dict(n='Sentencias 055-10-SEP-CC y 001-13-SCN-CC', estado=('ant', 'Antecedente'),
   ratio='Línea del control concentrado: el juez ordinario no inaplica por sí solo la norma que considera inconstitucional; suspende la causa y la consulta a la Corte.',
   cita='', uso='Explica por qué la consulta del art. 428 nació como la vía obligatoria. Hoy se lee junto con la línea posterior.'),
 '11-18': dict(n='Sentencia 11-18-CN/19', estado=('vig', 'Hito de la línea actual'),
   ratio='La Corte reconoció que las juezas y jueces pueden aplicar directamente la Constitución, exista o no regulación secundaria (según la citan la 1116-13-EP/20 y la doctrina, párrs. 287 y 290).',
   cita='', uso='Abre la puerta a la aplicación directa cuando la contradicción con una regla constitucional es evidente.'),
 '1116c': dict(n='Sentencia 1116-13-EP/20 · voto concurrente de cuatro jueces', estado=('deb', 'Punto debatido · no es la mayoría'),
   ratio='Ante un conflicto entre normas constitucionales e infraconstitucionales, el juez puede aplicar directamente la Constitución o elevar la consulta, según la complejidad del conflicto.',
   cita='«…las juezas y jueces están en la posibilidad de aplicar directamente la Constitución o de elevar la consulta ante la Corte Constitucional, lo que dependerá de la complejidad del conflicto…» (párr. 25)',
   uso='Cítalo como voto concurrente. Si la duda es razonable y la ley es indispensable para resolver, la consulta sigue siendo la vía segura.'),
 '141': dict(n='Sentencia 141-14-EP/20', estado=('vig', 'Vigente'),
   ratio='No se puede negar una acción de protección solo porque el acto administrativo pueda impugnarse en la vía contencioso administrativa ni por calificarlo de «mera legalidad».',
   cita='«los jueces constitucionales no deben ni pueden negar una acción de protección únicamente bajo el argumento de que los actos administrativos son impugnables en la justicia contencioso administrativa…» (párr. 27)',
   uso='Es tu respuesta si el juez o el hospital dicen: «vaya al contencioso».'),
}

# ------------------------------------------------------------------ viñetas
VINETAS = {
 'PORTADA': dict(img='img/PORTADA.jpg', cartela='Expediente Antivirus · Bloque 1 · Las garantías',
     nar='La Constitución es el sistema operativo. Encuentra el virus. Llama al héroe correcto.'),
 'E1_V01': dict(img='img/E1_V01.jpg', cartela='Azogues, octubre de 2026. Hospital público.',
     g=[('Quizhpi', 'No consta en el Cuadro Nacional de Medicamentos Básicos. Así lo dispone el acuerdo ministerial. Lo siento.', ''),
        ('Lucía', 'Mi neuróloga dice que sin este medicamento puedo tener un brote.', 'der')],
     a4=[('pc', 'Azogues, octubre de 2026. Hospital público.', 'left:2mm;top:2mm'),
         ('pg', 'No consta en el Cuadro Nacional de Medicamentos Básicos. Así lo dispone el acuerdo ministerial.', 'left:4mm;bottom:5mm;width:52mm'),
         ('pg', 'Sin este medicamento puedo tener un brote...', 'right:4mm;top:10mm;width:36mm')]),
 'E1_V02': dict(img='img/E1_V02.jpg', cartela='Lucía pagó dos meses de su bolsillo. El tercero ya no puede.',
     g=[('Lucía', 'Con mi sueldo no alcanza. ¿Y ahora?', 'piensa')],
     a4=[('pc', 'Lucía pagó dos meses de su bolsillo. El tercero ya no puede.', 'left:2mm;top:2mm'),
         ('pg piensa', 'Con mi sueldo no alcanza... ¿y ahora?', 'right:4mm;bottom:5mm;width:34mm')]),
 'E1_V03': dict(img='img/E1_V03.jpg', cartela='Consultorio jurídico gratuito, al día siguiente.',
     g=[('Valeria', 'Esto no es un problema de plata, Lucía. Es un derecho en riesgo: tu salud.', ''),
        ('Lucía', 'Pero el hospital dice que cumple la norma.', 'der')],
     a4=[('pc', 'Consultorio jurídico gratuito, al día siguiente...', 'left:2mm;top:2mm'),
         ('pg', 'Esto no es un problema de plata, Lucía. ¡Es un derecho en riesgo!', 'left:4mm;bottom:5mm;width:40mm'),
         ('pg', 'Pero el hospital dice que cumple la norma...', 'right:4mm;top:9mm;width:34mm')]),
 'E1_V04': dict(img='img/E1_V04.jpg', g=[('Valeria', 'Activando modo antivirus.', 'sys')],
     nar='La Constitución es el sistema operativo: prevalece sobre cualquier otra norma (art. 424 CRE). Leyes, reglamentos y acuerdos ministeriales son programas que corren encima.',
     a4=[('pg sys', '¡Activando modo antivirus!', 'right:3mm;top:3mm;width:30mm'),
         ('pc', 'La Constitución es el sistema operativo: prevalece sobre toda norma (art. 424 CRE).', 'left:2mm;bottom:2mm;max-width:85%')]),
 'E1_V05': dict(img='img/E1_V05.jpg', g=[('Valeria', 'El acuerdo ministerial no está infectado entero. El virus es una línea: la que no admite ninguna excepción, ni siquiera con informe médico.', 'sys')],
     a4=[('pg sys', 'El virus no es el acuerdo entero: es una línea. La que no admite ninguna excepción, ni con informe médico.', 'left:3mm;top:3mm;width:60mm')]),
 'E1_V06': dict(img='img/E1_V06.jpg', cartela='¿La restricción es proporcional? (art. 3.2 LOGJCC)',
     g=[('Valeria', 'Fin legítimo: pasa. Idoneidad: pasa. Necesidad: falla. Había una puerta más pequeña, la excepción con informe médico, y el Estado eligió el muro.', 'sys')],
     a4=[('pc', '¿La restricción es proporcional? (art. 3.2 LOGJCC)', 'left:2mm;top:2mm'),
         ('pg sys', 'Fin legítimo: pasa. Idoneidad: pasa. Necesidad: ¡falla! Había una puerta más pequeña y el Estado eligió el muro.', 'left:4mm;bottom:4mm;width:56mm')]),
 'E1_V07': dict(img='img/E1_V07.jpg', g=[('Valeria', 'Primera pregunta: ¿Lucía tiene un juicio? No. Tiene un acto de autoridad que la daña ahora. Entonces no llamo a cualquiera.', 'sys')],
     puertas=[('Protectora · acción de protección (art. 88 CRE)', ''), ('Centinela · acción extraordinaria de protección (art. 94 CRE)', ''),
              ('El Administrador · acción pública de inconstitucionalidad ante la Corte (art. 436.2 CRE)', ''),
              ('Puerta cerrada · consulta de norma (art. 428 CRE): se abre dentro de un juicio', 'cerrada')],
     a4=[('pg sys', '¿Lucía tiene un juicio? No: tiene un acto que la daña ahora. No llamo a cualquiera.', 'left:70mm;top:2mm;width:50mm'),
         ('pc', 'Protectora (art. 88 CRE) · Centinela (art. 94) · El Administrador (art. 436.2) · Puerta cerrada: consulta de norma (art. 428), dentro de un juicio.', 'right:2mm;bottom:2mm;max-width:58%')]),
 'E1_V08': dict(img='img/E1_V08.jpg', g=[('Valeria', 'Acción de protección, con medida cautelar: Lucía necesita el fármaco antes de la sentencia.', '')],
     nar='Protectora no borra el virus del sistema: impide que se ejecute contra Lucía. Centella, la medida cautelar, llega antes que la sentencia. Solo el Administrador, la Corte Constitucional, lo desinstala para todos.',
     a4=[('pg', '¡Acción de protección, con medida cautelar! Lucía necesita el fármaco antes de la sentencia.', 'right:4mm;top:3mm;width:50mm'),
         ('pc', 'Protectora impide que el virus se ejecute contra Lucía. Solo el Administrador, la Corte, lo desinstala para todos.', 'left:2mm;bottom:2mm;max-width:60%')]),
}

# ------------------------------------------------------------------- temas
INTRO_1, ARTS_1, CONEX_1 = capitulo('cap-1-1')
TEMAS_1 = [
 dict(id='1.1.1', titulo='Supremacía constitucional', art='art-1-1-1',
   pregunta='¿Puede un acuerdo ministerial dejar a Lucía sin el medicamento que necesita?',
   problema=['E1_V01', 'E1_V02', 'E1_V03'], normas=['CRE 424', 'CRE 426', 'CRE 32'], juris=['679'], decision=['E1_V04'],
   piensa=['¿Qué norma usa el hospital? Un acuerdo ministerial: en el orden del art. 425 está muy por debajo de la Constitución.',
           '¿Con qué derecho choca? Con la salud (art. 32) y la vida digna (art. 66.2).',
           '¿Necesito una ley que me autorice a invocar la Constitución? No: el art. 426 prohíbe alegar falta de ley para negar un derecho.',
           '¿Hay precedente? Sí: la 679-18-JP/20 ya resolvió el medicamento que no consta en el cuadro básico.'],
   concluye='El acuerdo no puede ejecutarse contra Lucía en lo que contradice la Constitución. Ahora debo encontrar dónde está exactamente el virus.',
   error=('«El hospital cumplió el acuerdo ministerial. Si la norma lo prohíbe, no hay nada que hacer.»',
          'Confunde legalidad con constitucionalidad y razona como el juez «boca muda» del modelo legalista. El art. 424 deja sin eficacia jurídica el acto que no es conforme con la Constitución, y el art. 426 obliga también a las autoridades administrativas, incluido el hospital, a aplicarla directamente.')),
 dict(id='1.1.2', titulo='Identificar la norma que contradice', art='art-1-1-2',
   pregunta='¿El virus es todo el acuerdo ministerial o una sola línea?',
   problema=['E1_V05'], normas=['CRE 425', 'LOGJCC 3'], juris=['1116m'], decision=['E1_V06'],
   piensa=['No ataco el acuerdo entero: un cuadro básico que ordena las compras públicas de medicamentos persigue un fin legítimo.',
           'Aíslo la línea infectada: la que no admite ninguna excepción, ni siquiera con informe médico.',
           'Aplico el test del art. 3.2 LOGJCC. Fin constitucionalmente válido: pasa. Idoneidad: pasa. Necesidad: falla, porque existía una medida menos lesiva, la excepción con informe médico. Equilibrio: el ahorro no compensa el riesgo de un brote.',
           'Pediré que esa regla no se aplique a Lucía, y lo sostendré con la norma superior, como en la 1116-13-EP/20.'],
   concluye='Ya sé dónde está el virus y por qué no supera el test. Falta decidir a qué héroe llamo.',
   error=('«Pido que se declare nulo todo el acuerdo ministerial, porque la Constitución es superior.»',
          'La jerarquía sola no basta: el tratado exige diseccionar cómo la regla restringe el derecho y por qué falla el test de proporcionalidad. Además, el juez de garantías no expulsa normas del ordenamiento; eso solo lo hace la Corte Constitucional con efectos generales.')),
 dict(id='1.1.3', titulo='Decidir la vía constitucional', art='art-1-1-3',
   pregunta='Ya encontré el virus. ¿A qué héroe llamo?',
   problema=['E1_V07'], normas=['CRE 88', 'CRE 87', 'CRE 94', 'CRE 428'], juris=['ant', '11-18', '1116c', '141'], decision=['E1_V08'],
   piensa=['¿Hay un juicio en curso en el que un juez deba aplicar la norma? No. La puerta del art. 428 está cerrada.',
           '¿El daño viene de una sentencia o auto definitivo? No. Centinela (art. 94) tampoco es la vía.',
           '¿Hay un acto u omisión de una autoridad pública no judicial? Sí: el hospital. Llamo a Protectora (art. 88).',
           '¿Puede Lucía esperar la sentencia? No: hay riesgo de brote. Pido a Centella, la medida cautelar (art. 87), junto con la demanda.',
           '¿Y si me dicen que vaya al contencioso administrativo? La 141-14-EP/20 responde: no se puede negar la acción solo por eso.',
           '¿Quién borra el virus para todos? Solo la Corte Constitucional (art. 436.2). Es otra batalla, con otro héroe.'],
   concluye='Acción de protección con medida cautelar, ante el juez de primer nivel. La regla del episodio queda escrita abajo.',
   error=('«Es un acto administrativo: presentemos una demanda en el Tribunal Contencioso Administrativo y esperemos.»',
          'Lucía no puede esperar: una vía ordinaria tardía no es adecuada ni eficaz frente a un riesgo inminente para su salud, y la 141-14-EP/20 impide negar la acción de protección solo porque el acto sea impugnable en lo contencioso. El otro error típico es pedirle a un juez ordinario que inaplique la norma por sí solo, como si en Ecuador rigiera un control difuso absoluto.')),
]

FUENTES_1 = [
 'Asamblea Constituyente. (2008). <i>Constitución de la República del Ecuador</i>. Registro Oficial 449, 20 de octubre de 2008.',
 'Asamblea Nacional. (2009). <i>Ley Orgánica de Garantías Jurisdiccionales y Control Constitucional</i>. Registro Oficial, Segundo Suplemento 52, 22 de octubre de 2009.',
 'Corte Constitucional del Ecuador. (2010). <i>Sentencia 055-10-SEP-CC</i>.',
 'Corte Constitucional del Ecuador. (2013). <i>Sentencia 001-13-SCN-CC</i>.',
 'Corte Constitucional del Ecuador. (2019). <i>Sentencia 11-18-CN/19</i>.',
 'Corte Constitucional del Ecuador. (2020). <i>Sentencia 141-14-EP/20</i>.',
 'Corte Constitucional del Ecuador. (2020). <i>Sentencia 679-18-JP/20</i>.',
 'Corte Constitucional del Ecuador. (2020). <i>Sentencia 1116-13-EP/20</i>.',
 'Chica Villacís, C. E. (2026). <i>Contenido científico del Bloque 1: Prácticas jurídicas en materia constitucional</i>. Universidad Católica de Cuenca.',
]

EP1 = dict(
  n=1, titulo='El virus está en una línea', temas='Temas 1.1.1 a 1.1.3 del sílabo',
  clase='Clase 1 · lunes 21 de diciembre de 2026',
  apertura='<h3 class="articulo"><span class="n">Capítulo 1 · Preámbulo</span>Estrategia y táctica en el litigio</h3>' + preambulo() + INTRO_1,
  temas_lista=TEMAS_1, arts=ARTS_1, conexion=CONEX_1, fuentes=FUENTES_1,
  proximo='Episodio 2 · Derechos constitucionales y su protección (temas 1.2 y 1.3): casos de vulneración, interpretación en conflictos sociales, uso de precedentes y audiencias de garantías.',
  heroes=[('Protectora', 'Acción de protección (art. 88 CRE). Su escudo cubre a la persona frente al acto u omisión de autoridad pública no judicial que vulnera un derecho. Punto débil: la mera legalidad.'),
          ('Centella', 'Medida cautelar (art. 87 CRE). Llega antes que la sentencia para evitar o hacer cesar la violación. Es provisional.'),
          ('El Administrador', 'La Corte Constitucional (art. 436 CRE). El único que desinstala el virus del sistema, con efectos para todos.')],
  regla='El abogado encuentra el virus; el juez de garantías impide que se ejecute contra su cliente; solo la Corte Constitucional lo desinstala del sistema para todos.',
  a4=[dict(filas='88mm 92mm minmax(0,1fr)', grid=[['TIT', 'E1_V01', '62mm 1fr'], ['E1_V02', 'E1_V03', '1fr 1fr'], ['E1_V04']]),
      dict(filas='86mm 86mm minmax(0,1fr)', grid=[['E1_V05', 'E1_V06', '1fr 1fr'], ['E1_V07'], ['E1_V08']])],
)

# ================================================================ episodios 2 y 3
# Cotejadas con gob.ec: CRE 11.2, 66.19, 76.7.l, 86 (1 a 4), 89 y 92 (inc. 1).
# Sin cotejo en línea (pendientes del docente): CRE 436.6 y los artículos de la LOGJCC.
NORMAS.update({
 'CRE 50': ('Constitución, art. 50',
   ['El Estado garantizará a toda persona que sufra de enfermedades catastróficas o de alta complejidad el derecho a la atención especializada y gratuita en todos los niveles, de manera oportuna y preferente.']),
 'LOGJCC 40': ('LOGJCC, art. 40',
   ['Requisitos.- La acción de protección se podrá presentar cuando concurran los siguientes requisitos:',
    '1. Violación de un derecho constitucional;',
    '2. Acción u omisión de autoridad pública o de un particular de conformidad con el artículo siguiente; y,',
    '3. Inexistencia de otro mecanismo de defensa judicial adecuado y eficaz para proteger el derecho violado.']),
 'LOGJCC 43': ('LOGJCC, art. 43 (encabezado)',
   ['Objeto.- La acción de hábeas corpus tiene por objeto proteger la libertad, la vida, la integridad física y otros derechos conexos de la persona privada o restringida de libertad, por autoridad pública o por cualquier persona, tales como: […]']),
 'CRE 11.2': ('Constitución, art. 11, numeral 2 (incisos 1 y 2)',
   ['Todas las personas son iguales y gozarán de los mismos derechos, deberes y oportunidades.',
    'Nadie podrá ser discriminado por razones de etnia, lugar de nacimiento, edad, sexo, identidad de género, identidad cultural, estado civil, idioma, religión, ideología, filiación política, pasado judicial, condición socio-económica, condición migratoria, orientación sexual, estado de salud, portar VIH, discapacidad, diferencia física; ni por cualquier otra distinción, personal o colectiva, temporal o permanente, que tenga por objeto o resultado menoscabar o anular el reconocimiento, goce o ejercicio de los derechos.']),
 'CRE 66.19': ('Constitución, art. 66, numeral 19',
   ['El derecho a la protección de datos de carácter personal, que incluye el acceso y la decisión sobre información y datos de este carácter, así como su correspondiente protección. La recolección, archivo, procesamiento, distribución o difusión de estos datos o información requerirán la autorización del titular o el mandato de la ley.']),
 'CRE 436.6': ('Constitución, art. 436, numeral 6',
   ['Expedir sentencias que constituyan jurisprudencia vinculante respecto de las acciones de protección, cumplimiento, hábeas corpus, hábeas data, acceso a la información pública y demás procesos constitucionales, así como los casos seleccionados por la Corte para su revisión.']),
 'LOGJCC 2.3': ('LOGJCC, art. 2, numeral 3',
   ['Obligatoriedad del precedente constitucional.- Los parámetros interpretativos de la Constitución fijados por la Corte Constitucional en los casos sometidos a su conocimiento tienen fuerza vinculante. La Corte podrá alejarse de sus precedentes de forma explícita y argumentada garantizando la progresividad de los derechos y la vigencia del estado constitucional de derechos y justicia.']),
 'CRE 76.7.l': ('Constitución, art. 76, numeral 7, letra l',
   ['Las resoluciones de los poderes públicos deberán ser motivadas. No habrá motivación si en la resolución no se enuncian las normas o principios jurídicos en que se funda y no se explica la pertinencia de su aplicación a los antecedentes de hecho. Los actos administrativos, resoluciones o fallos que no se encuentren debidamente motivados se considerarán nulos. Las servidoras o servidores responsables serán sancionados.']),
 'CRE 86.3': ('Constitución, art. 86, numeral 3',
   ['Presentada la acción, la jueza o juez convocará inmediatamente a una audiencia pública, y en cualquier momento del proceso podrá ordenar la práctica de pruebas y designar comisiones para recabarlas. Se presumirán ciertos los fundamentos alegados por la persona accionante cuando la entidad pública requerida no demuestre lo contrario o no suministre información. La jueza o juez resolverá la causa mediante sentencia, y en caso de constatarse la vulneración de derechos, deberá declararla, ordenar la reparación integral, material e inmaterial, y especificar e individualizar las obligaciones, positivas y negativas, a cargo del destinatario de la decisión judicial, y las circunstancias en que deban cumplirse.',
    'Las sentencias de primera instancia podrán ser apeladas ante la corte provincial. Los procesos judiciales sólo finalizarán con la ejecución integral de la sentencia o resolución.']),
 'CRE 86.1': ('Constitución, art. 86, numeral 1',
   ['Cualquier persona, grupo de personas, comunidad, pueblo o nacionalidad podrá proponer las acciones previstas en la Constitución.']),
 'CRE 86.2': ('Constitución, art. 86, numeral 2',
   ['Será competente la jueza o juez del lugar en el que se origina el acto o la omisión o donde se producen sus efectos, y serán aplicables las siguientes normas de procedimiento:',
    'a) El procedimiento será sencillo, rápido y eficaz. Será oral en todas sus fases e instancias.', 'b) Serán hábiles todos los días y horas.',
    'c) Podrán ser propuestas oralmente o por escrito, sin formalidades, y sin necesidad de citar la norma infringida. No será indispensable el patrocinio de un abogado para proponer la acción.',
    'd) Las notificaciones se efectuarán por los medios más eficaces que estén al alcance del juzgador, del legitimado activo y del órgano responsable del acto u omisión.',
    'e) No serán aplicables las normas procesales que tiendan a retardar su ágil despacho.']),
 'CRE 86.4': ('Constitución, art. 86, numeral 4 (primera oración)',
   ['Si la sentencia o resolución no se cumple por parte de servidoras o servidores públicos, la jueza o juez ordenará su destitución del cargo o empleo, sin perjuicio de la responsabilidad civil o penal a que haya lugar.']),
 'LOGJCC 41': ('LOGJCC, art. 41',
   ['Procedencia y legitimación pasiva.- La acción de protección procede contra:',
    '1. Todo acto u omisión de una autoridad pública no judicial que viole o haya violado los derechos, que menoscabe, disminuya o anule su goce o ejercicio.',
    '2. Toda política pública, nacional o local, que conlleve la privación del goce o ejercicio de los derechos y garantías.',
    '3. Todo acto u omisión del prestador de servicio público que viole los derechos y garantías.',
    '4. Todo acto u omisión de personas naturales o jurídicas del sector privado, cuando ocurra al menos una de las siguientes circunstancias: a) Presten servicios públicos impropios o de interés público; b) Presten servicios públicos por delegación o concesión; c) Provoque daño grave; d) La persona afectada se encuentre en posición de subordinación o indefensión frente a un poder económico, social, cultural, religioso o de cualquier otro tipo.',
    '5. Todo acto discriminatorio cometido por cualquier persona.']),
 'LOGJCC 42': ('LOGJCC, art. 42',
   ['Improcedencia de la acción.- La acción de protección de derechos no procede:',
    '1. Cuando de los hechos no se desprenda que existe una violación de derechos constitucionales.',
    '2. Cuando los actos hayan sido revocados o extinguidos, salvo que de tales actos se deriven daños susceptibles de reparación.',
    '3. Cuando en la demanda exclusivamente se impugne la constitucionalidad o legalidad del acto u omisión, que no conlleven la violación de derechos.',
    '4. Cuando el acto administrativo pueda ser impugnado en la vía judicial, salvo que se demuestre que la vía no fuere adecuada ni eficaz.',
    '5. Cuando la pretensión del accionante sea la declaración de un derecho.',
    '6. Cuando se trate de providencias judiciales.',
    '7. Cuando el acto u omisión emane del Consejo Nacional Electoral y pueda ser impugnado ante el Tribunal Contencioso Electoral.',
    'En estos casos, de manera sucinta la jueza o juez, mediante auto, declarará inadmisible la acción y especificará la causa por la que no procede la misma.']),
 'LOGJCC 4': ('LOGJCC, art. 4, numerales 7 y 13',
   ['7. Formalidad condicionada.- La jueza o juez tiene el deber de adecuar las formalidades previstas en el sistema jurídico al logro de los fines de los procesos constitucionales. No se podrá sacrificar la justicia constitucional por la mera omisión de formalidades.',
    '13. Iura novit curia.- La jueza o juez podrá aplicar una norma distinta a la invocada por los participantes en un proceso constitucional.']),
 'CRE 89': ('Constitución, art. 89 (inciso 1)',
   ['La acción de hábeas corpus tiene por objeto recuperar la libertad de quien se encuentre privado de ella de forma ilegal, arbitraria o ilegítima, por orden de autoridad pública o de cualquier persona, así como proteger la vida y la integridad física de las personas privadas de libertad.']),
 'CRE 92': ('Constitución, art. 92 (inciso 1)',
   ['Toda persona, por sus propios derechos o como representante legitimado para el efecto, tendrá derecho a conocer de la existencia y a acceder a los documentos, datos genéticos, bancos o archivos de datos personales e informes que sobre sí misma, o sobre sus bienes, consten en entidades públicas o privadas, en soporte material o electrónico.']),
})

JURIS.update({
 '679e': dict(n='Sentencia 679-18-JP/20', estado=('vig', 'Vigente · jurisprudencia vinculante'),
   ratio='La falta de provisión de medicamentos de calidad, seguros y eficaces a personas con enfermedades catastróficas vulnera el derecho a la salud; no se puede negar la protección alegando problemas presupuestarios o «mera legalidad».',
   cita='«…las personas tienen derecho a recibir medicamentos cuando no consten en el cuadro básico siempre que no sea posible utilizar las alternativas terapéuticas disponibles en el CNMB.» (párr. 149)',
   uso='Prueba la vulneración estructural y pide, además de la entrega del fármaco, medidas de no repetición.'),
 '679x': dict(n='Sentencia 679-18-JP/20 · el juez inquisitivo', estado=('vig', 'Vigente · jurisprudencia vinculante'),
   ratio='En derechos sociales el juez no se limita a escuchar a las partes: ordena de oficio peritos imparciales, escucha obligatoriamente al paciente y, si hace falta, se traslada al lugar donde está la víctima.',
   cita='', uso='Pídele expresamente a la jueza que escuche a tu cliente y que convoque a un perito imparcial.'),
 '365': dict(n='Sentencia 365-18-JH/21', estado=('vig', 'Vigente · jurisprudencia vinculante'),
   ratio='El hábeas corpus correctivo procede para hacer cesar la tortura y los tratos crueles, inhumanos o degradantes contra personas privadas de libertad, no solo para recuperar la libertad.',
   cita='', uso='Si el daño es a la integridad de una persona detenida, el héroe es Custodio (hábeas corpus), no Protectora.'),
 '365a': dict(n='Sentencia 365-18-JH/21 · la inmediación', estado=('vig', 'Vigente · jurisprudencia vinculante'),
   ratio='En el hábeas corpus correctivo el juez debe constatar por sí mismo las lesiones: ordena la comparecencia de la persona detenida o se traslada al centro, y dispone atención médica integral o medidas alternativas.',
   cita='', uso='Pide la comparecencia física de tu defendido o la visita del juez; no te conformes con el informe de la autoridad penitenciaria.'),
 '1754': dict(n='Sentencia 1754-13-EP/19', estado=('vig', 'Vigente'),
   ratio='La acción de protección es una garantía directa e independiente: no es residual ni exige agotar otras vías antes de presentarla.',
   cita='«directa e independiente, que bajo ningún concepto puede ser residual ni exigir el agotamiento de otras vías» (párrs. 31 y 32, citada en la 2951-17-EP/21)',
   uso='Tu respuesta cuando la defensa exige que el cliente primero reclame en sede administrativa.'),
 '2222': dict(n='Sentencia 22-22-IN/24', estado=('vig', 'Vigente'),
   ratio='Para juzgar una medida que se dice discriminatoria: se verifica la injerencia real en la igualdad, se fija el escrutinio (estricto, intermedio o débil) según si usa categorías sospechosas, y se aplican idoneidad, necesidad y proporcionalidad en sentido estricto.',
   cita='', uso='Estructura tu demanda de igualdad en esos tres pasos, en ese orden.'),
 '2064p': dict(n='Sentencia 2064-14-EP/21 · ponderación', estado=('vig', 'Vigente'),
   ratio='Frente a la difusión no autorizada de imágenes íntimas, la protección de datos y la autodeterminación informativa se ponderan con la libertad de expresión: pesa si había una expectativa razonable de privacidad y si la difusión persigue un fin constitucional imperioso.',
   cita='', uso='Argumenta una relación de preferencia condicionada a los hechos, no una jerarquía abstracta entre derechos.'),
 '2064h': dict(n='Sentencia 2064-14-EP/21 · hábeas data', estado=('vig', 'Vigente'),
   ratio='Ante datos sensibles, el hábeas data permite exigir la dimensión cancelatoria (la destrucción del material) y obliga a proteger la reserva del expediente desde la calificación de la demanda para evitar la revictimización.',
   cita='', uso='Pide desde la demanda que el expediente no se publique en el SATJE.'),
 '8919': dict(n='Sentencia 89-19-JD/21', estado=('vig', 'Vigente'),
   ratio='La información documental generada en el ejercicio de funciones públicas, como los correos institucionales, no constituye prima facie datos personales: el hábeas data no es la vía para obtenerla.',
   cita='', uso='Si tu cliente necesita esos documentos para defenderse, pídelos; ante la negativa, la vía es la acción de protección por el debido proceso.'),
 '1158': dict(n='Sentencia 1158-17-EP/21', estado=('vig', 'Vigente · estándar de motivación'),
   ratio='Toda decisión debe tener una fundamentación fáctica y normativa suficiente. La Corte abandonó el antiguo test de motivación y fijó tres deficiencias: inexistencia, insuficiencia y apariencia.',
   cita='«Hay tres tipos básicos de deficiencia motivacional: (1) la inexistencia; (2) la insuficiencia; y, (3) la apariencia.» (párr. 66)',
   uso='Si el juez rechaza con una plantilla o dice «mera legalidad» sin explicar por qué, nombra la deficiencia exacta.'),
 '1158a': dict(n='Sentencia 1158-17-EP/21 · un alejamiento explícito', estado=('vig', 'Vigente'),
   ratio='Es el ejemplo de cómo la Corte se aparta de su propio precedente: dejó atrás el test de motivación anterior, de forma explícita y argumentada, y fijó un estándar nuevo.',
   cita='«Hay tres tipos básicos de deficiencia motivacional: (1) la inexistencia; (2) la insuficiencia; y, (3) la apariencia.» (párr. 66)',
   uso='Si vas a pedir que la Corte se aleje de un precedente, sigue el mismo método: di cuál, por qué y qué estándar más protector propones.'),
 '364': dict(n='Sentencia 364-16-SEP-CC', estado=('vig', 'Vigente · línea reiterada'),
   ratio='La prueba en garantías jurisdiccionales es razonablemente flexible: se presumen ciertos los hechos del accionante cuando la entidad pública no demuestra lo contrario o no entrega la información.',
   cita='', uso='Pide expresamente la presunción del art. 86.3 CRE cuando la entidad no presente su informe técnico.'),
 '1580': dict(n='Sentencia 1580-18-EP/23', estado=('vig', 'Vigente'),
   ratio='Ante una improcedencia manifiesta, por ejemplo una obligación contractual con otra vía idónea, el juez no está obligado a analizar si hubo vulneración de derechos.',
   cita='«los jueces constitucionales no están obligados a realizar un análisis sobre la existencia o no de vulneraciones de derechos constitucionales en los casos de manifiesta improcedencia de la garantía.» (párr. 25)',
   uso='Antes de demandar, descarta que tu caso sea un cobro disfrazado.'),
 '001pjo': dict(n='Sentencia 001-16-PJO-CC', estado=('vig', 'Vigente · jurisprudencia vinculante'),
   ratio='Para declarar improcedente una acción de protección por existir otra vía, el juez debe analizar primero, con profundidad, si hay o no una vulneración real de derechos.',
   cita='', uso='Si el juez te manda a otra vía sin revisar el fondo, esa es tu objeción.'),
})

VINETAS.update({
 'E2_V01': dict(img='img/E2_V01.jpg', cartela='Unidad Judicial de Azogues. Audiencia de acción de protección.',
     g=[('Jueza Guamán', 'Se instala la audiencia. Tiene la palabra la parte accionante.', '')],
     a4=[('pc', 'Unidad Judicial de Azogues. Audiencia de acción de protección.', 'left:2mm;top:2mm'),
         ('pg', 'Se instala la audiencia. Tiene la palabra la parte accionante.', 'right:4mm;top:10mm;width:46mm')]),
 'E2_V02': dict(img='img/E2_V02.jpg',
     g=[('Valeria', 'Hay un derecho vulnerado: la salud (arts. 32 y 50 CRE). Hay un acto de autoridad pública: esta negativa escrita. Y no hay otra vía adecuada y eficaz para Lucía (art. 40 LOGJCC).', '')],
     a4=[('pg', 'Un derecho vulnerado, un acto de autoridad y ninguna otra vía eficaz (art. 40 LOGJCC).', 'left:4mm;top:4mm;width:58mm')]),
 'E2_V03': dict(img='img/E2_V03.jpg',
     g=[('Ab. León', 'Señora jueza, es improcedente. El hospital aplicó un acuerdo vigente. Si la accionante no está de acuerdo, que vaya a lo contencioso administrativo.', 'der')],
     a4=[('pg', 'Es improcedente: que vaya a lo contencioso administrativo.', 'right:4mm;top:4mm;width:46mm')]),
 'E2_V04': dict(img='img/E2_V04.jpg',
     g=[('Valeria', 'Un juicio contencioso tarda meses. Un brote de esclerosis múltiple puede llegar en semanas. Una vía que llega tarde no es eficaz.', 'sys')],
     a4=[('pg sys', 'Un contencioso tarda meses; un brote llega en semanas. Una vía que llega tarde no es eficaz.', 'left:4mm;bottom:4mm;width:58mm')]),
 'E2_V05': dict(img='img/E2_V05.jpg',
     g=[('Jueza Guamán', 'Doctor, si la entidad pública no demuestra lo contrario, se presumen ciertos los hechos. ¿Dónde está el informe técnico que justifique negar el fármaco sin excepción?', '')],
     a4=[('pg', 'Si la entidad no demuestra lo contrario, se presumen ciertos los hechos. ¿Dónde está el informe técnico?', 'left:4mm;bottom:4mm;width:60mm')]),
 'E2_V06': dict(img='img/E2_V06.jpg',
     cartela='La jueza no declara inconstitucional el acuerdo: eso es de la Corte. Declara que se vulneró el derecho de Lucía y ordena repararlo. Protectora solo actúa con esa orden.',
     g=[('Jueza Guamán', 'La Corte ya dijo que la salud incluye el acceso a medicamentos de calidad, seguros y eficaces (sentencia 679-18-JP/20).', '')],
     a4=[('pc', 'La jueza no declara inconstitucional el acuerdo: declara la vulneración y ordena repararla.', 'left:2mm;top:2mm'),
         ('pg', 'La salud incluye el acceso a medicamentos de calidad (679-18-JP/20).', 'right:4mm;bottom:4mm;width:48mm')]),
 'E2_V07': dict(img='img/E2_V07.jpg', cartela='9 de noviembre de 2026. Sentencia verbal, en la misma audiencia.',
     g=[('Jueza Guamán', 'Se acepta la acción de protección. El hospital entregará el fármaco recetado en 72 horas y mientras la paciente lo necesite. Informará el cumplimiento a la Defensoría del Pueblo en 30 días.', '')],
     a4=[('pc', '9 de noviembre de 2026. Sentencia verbal.', 'left:2mm;top:2mm'),
         ('pg', 'Se acepta la acción. Fármaco en 72 horas, mientras lo necesite. Informe a la Defensoría en 30 días.', 'right:4mm;top:8mm;width:56mm')]),
 'E2_V08': dict(img='img/E2_V08.jpg',
     g=[('Lucía', '¿Ya está? ¿Ganamos?', ''), ('Valeria', 'Ganamos la sentencia. Ahora falta que se cumpla.', 'der')],
     a4=[('pg', '¿Ya está? ¿Ganamos?', 'left:4mm;top:4mm;width:30mm'),
         ('pg', 'Ganamos la sentencia. Ahora falta que se cumpla.', 'right:4mm;top:4mm;width:40mm')]),
 'R_E1_V06': dict(img='img/E1_V06.jpg', cartela='Recuerda el Episodio 1: las tres compuertas del test de proporcionalidad.',
     g=[('Valeria', 'Cuando chocan dos derechos válidos, ninguno se borra. Paso las compuertas una por una y decido cuál pesa más en estos hechos.', 'sys')], a4=[]),
 'S_132': dict(img=None, solo=True, cartela='En la audiencia, el abogado del hospital pide la palabra por tercera vez.',
     g=[('Ab. León', 'Señora jueza, necesito media hora más para explicar el presupuesto del hospital.', 'der'),
        ('Jueza Guamán', 'Tuvo su exposición y tiene diez minutos de réplica, doctor. La accionante cierra. Y dictaré sentencia en esta misma audiencia.', '')]),
 # episodio 3
 'E3_V01': dict(img='img/E3_V01.jpg', cartela='Variante A. Lucía pide su historia clínica para el juicio. El hospital se la niega.',
     g=[('Funcionario', 'La historia clínica es reservada.', 'der'), ('Lucía', '¿Reservada de mí? Son mis datos.', '')],
     a4=[('pc', 'Variante A. El hospital niega a Lucía su historia clínica.', 'left:2mm;top:2mm'),
         ('pg', '¿Reservada de mí? ¡Son mis datos!', 'left:4mm;bottom:4mm;width:40mm')]),
 'E3_V02': dict(img='img/E3_V02.jpg',
     g=[('Valeria', 'Reservada para terceros, no para su titular. Esto es para Llave: hábeas data, acceso a tus datos personales y a saber quién los tiene (art. 92 CRE; arts. 49 a 51 LOGJCC).', 'sys')],
     a4=[('pg sys', 'Reservada para terceros, no para su titular. ¡Llamo a Llave: hábeas data! (art. 92 CRE)', 'right:4mm;bottom:4mm;width:58mm')]),
 'E3_V03': dict(img='img/E3_V03.jpg', cartela='Variante B. Julio, el hermano de Lucía, fue detenido de madrugada. Sin orden judicial. Nadie dice dónde está.',
     g=[('Lucía', '¡Se lo llevaron y nadie me dice adónde!', '')],
     a4=[('pc', 'Variante B. Julio fue detenido sin orden judicial. Nadie dice dónde está.', 'left:2mm;top:2mm'),
         ('pg', '¡Se lo llevaron y nadie me dice adónde!', 'right:4mm;bottom:5mm;width:42mm')]),
 'E3_V04': dict(img=None, desc='Valeria llama a Custodio, el hábeas corpus.',
     g=[('Valeria', 'Esto es para Custodio: hábeas corpus. La jueza debe convocar a audiencia dentro de las 24 horas, y la autoridad tiene que presentar a Julio y la orden de detención (art. 89 CRE; arts. 43 a 46 LOGJCC).', 'sys')],
     a4=[('pg sys', '¡Llamo a Custodio: hábeas corpus! Audiencia en 24 horas; deben presentar a Julio y la orden (art. 89 CRE).', 'left:4mm;bottom:4mm;width:60mm')]),
 'E3_V05': dict(img='img/E3_V05.jpg', cartela='Variante C. Lucía ya tiene el fármaco. Solo quiere que le devuelvan lo que pagó.',
     g=[('Valeria', 'Eso es un cobro, no un derecho en riesgo. Mera legalidad: vía ordinaria (art. 42 LOGJCC). El que disfraza un cobro de garantía le quita el turno a otra Lucía.', 'sys')],
     a4=[('pc', 'Variante C. Lucía ya tiene el fármaco: quiere que le devuelvan lo que pagó.', 'left:2mm;top:2mm'),
         ('pg sys', 'Eso es un cobro: mera legalidad, vía ordinaria (art. 42 LOGJCC).', 'right:4mm;bottom:4mm;width:50mm')]),
 'E3_V06': dict(img='img/E3_V06.jpg', cartela='El cuartel de las garantías.',
     puertas=[('Protectora · acción de protección (art. 88 CRE)', ''), ('Centella · medidas cautelares (art. 87 CRE)', ''),
              ('Custodio · hábeas corpus (art. 89 CRE)', ''), ('Llave · hábeas data (art. 92 CRE)', ''),
              ('Puerta de la información pública (art. 91 CRE)', ''), ('Puerta gris · vía ordinaria (mera legalidad)', 'cerrada')],
     g=[('Valeria', 'Antes de escribir una demanda, el abogado elige a quién llama. Llamar al héroe equivocado también vulnera a tu cliente.', 'sys')],
     a4=[('pg sys', 'Antes de escribir una demanda, el abogado elige a quién llama.', 'left:4mm;top:4mm;width:48mm')]),
 'E3_V07': dict(img='img/E3_V07.jpg', cartela='Hospital, 10 de noviembre de 2026. Al día siguiente de la sentencia.',
     g=[('Dr. Vintimilla', 'Previo a cualquier adquisición fuera del Cuadro, espere la certificación presupuestaria. No proceda sin disposición escrita de esta Dirección.', ''),
        ('Quizhpi', 'Doctor, la jueza dio 72 horas…', 'der')],
     a4=[('pc', 'Hospital, 10 de noviembre de 2026. Al día siguiente de la sentencia.', 'left:2mm;top:2mm'),
         ('pg', 'Espere la certificación presupuestaria. No proceda sin disposición escrita.', 'left:4mm;bottom:4mm;width:52mm'),
         ('pg', 'Doctor, la jueza dio 72 horas...', 'right:4mm;top:10mm;width:34mm')]),
 'E3_V08': dict(img='img/E3_V08.jpg', cartela='El fármaco llegó 20 días tarde. Lucía tuvo un brote. El 7 de diciembre se abrió un sumario administrativo. Contra Andrés Quizhpi. Solo contra él.',
     g=[('Quizhpi', 'Pedí la certificación tres veces. Por escrito.', 'piensa')],
     nar='El parche llegó tarde. ¿A quién se culpa del fallo? Continúa en el Bloque 2.',
     a4=[('pc', 'El fármaco llegó 20 días tarde. Lucía tuvo un brote. Sumario contra Quizhpi. Solo contra él.', 'left:2mm;top:2mm'),
         ('pg piensa', 'Pedí la certificación tres veces. Por escrito.', 'right:4mm;bottom:12mm;width:40mm'),
         ('pc', '¿A quién se culpa del fallo? Continúa en el Bloque 2.', 'left:2mm;bottom:2mm')]),
 'R_E2_V01': dict(img='img/E2_V01.jpg', cartela='Recuerda el Episodio 2: la audiencia de Lucía.',
     g=[('Valeria', 'Veinte minutos para exponer, diez para replicar y la última palabra para el accionante. Lo que no cabe en ese tiempo no es mi argumento principal.', 'sys')], a4=[]),
 'R_E1_V08': dict(img='img/E1_V08.jpg', cartela='Recuerda el Episodio 1: Protectora y Centella.',
     g=[('Valeria', 'La acción de protección corrige la omisión del hospital, y la cautelar llega antes que la sentencia.', '')], a4=[]),
 'S_143': dict(img=None, solo=True, cartela='Consultorio jurídico. Valeria lee la sentencia de otro caso, rechazado con una plantilla.',
     g=[('Valeria', 'Rechazó la acción en dos párrafos copiados: «es mera legalidad». No dice por qué. Eso no es motivación: es apariencia.', 'sys')]),
 'S_151': dict(img=None, solo=True, cartela='Sábado, 22:00. Lucía llama a Valeria: el hospital volvió a suspender el fármaco.',
     g=[('Lucía', '¿Tengo que esperar al lunes? ¿Necesito un abogado para presentar algo?', ''),
        ('Valeria', 'No. Para las garantías son hábiles todos los días y horas, y puedes proponerla incluso de forma oral, sin abogado y sin citar la norma (art. 86.2 CRE).', 'der')]),
 'S_152': dict(img=None, solo=True, cartela='La mesa de Valeria: el borrador de la demanda.',
     g=[('Valeria', 'Hechos con fechas. Entidad accionada. Declaración de no haber presentado otra garantía por los mismos actos. Medida cautelar. Pruebas que anuncio. Y la reparación que pido, concreta.', 'sys')]),
})

INTRO_2, ARTS_2, CONEX_2 = capitulo('cap-1-2')
INTRO_3, ARTS_3, CONEX_3 = capitulo('cap-1-3')
INTRO_4, ARTS_4, CONEX_4 = capitulo('cap-1-4')
INTRO_5, ARTS_5, CONEX_5 = capitulo('cap-1-5')
INTRO_6, ARTS_6, CONEX_6 = capitulo('cap-1-6')
ARTS_B1 = {**ARTS_1, **ARTS_2, **ARTS_3, **ARTS_4, **ARTS_5, **ARTS_6}


def cap_intro(n, titulo, html_intro):
    return f'<h3 class="articulo"><span class="n">Capítulo {n}</span>{E(titulo)}</h3>' + html_intro


TEMAS_2 = [
 dict(id='1.2.1', titulo='Casos prácticos de vulneración', art='art-1-2-1',
   antes=cap_intro('1.2', 'Derechos constitucionales y su protección', INTRO_2),
   pregunta='¿Cómo se prueba ante la jueza que a Lucía se le vulneró un derecho, y no solo que «está inconforme»?',
   problema=['E2_V01', 'E2_V02'], normas=['CRE 50', 'LOGJCC 40', 'LOGJCC 43'], juris=['679e', '365', '1754'], decision=['E2_V03', 'E2_V04'],
   piensa=['Separo los tres requisitos del art. 40 LOGJCC y los pruebo uno por uno: derecho, acto y falta de otra vía eficaz.',
           'El derecho: la salud de una persona con enfermedad catastrófica, con atención oportuna y preferente (arts. 32 y 50 CRE).',
           'El acto: la negativa escrita del hospital, una autoridad pública no judicial (art. 88 CRE).',
           'La vía: el contencioso llega tarde frente a un brote. No es adecuada ni eficaz para este daño, y la acción de protección no es residual (1754-13-EP/19).',
           'Muestro el daño material, no un silogismo: la 679-18-JP/20 pide probar la vulneración estructural y pedir medidas de no repetición.',
           'Si el caso fuera de un detenido torturado, cambiaría de héroe: hábeas corpus correctivo (art. 43 LOGJCC y 365-18-JH/21).'],
   concluye='La vulneración se demuestra con hechos, derecho y daño. La defensa del hospital no responde al reloj de Lucía.',
   error=('«Basta con decir que el acuerdo ministerial es injusto: la jueza ya sabe que la salud es un derecho.»',
          'La acción de protección no se gana con indignación ni con enunciados líricos: hay que acreditar cada requisito del art. 40 LOGJCC y el daño material concreto. Sin informe médico ni prueba del riesgo, la jueza solo tiene una opinión.')),
 dict(id='1.2.2', titulo='Interpretar derechos en conflicto', art='art-1-2-2',
   pregunta='Si dos derechos válidos chocan, ¿cuál gana?',
   problema=['R_E1_V06'], normas=['CRE 11.2', 'CRE 66.19', 'LOGJCC 3'], juris=['2222', '2064p'], decision=[],
   piensa=['No anulo un derecho para salvar otro: la ley me lo prohíbe. Los pongo en la balanza.',
           'Si alegan discriminación, sigo la 22-22-IN/24: ¿hay injerencia real en la igualdad? ¿La medida usa una categoría sospechosa del art. 11.2? Entonces el escrutinio es estricto.',
           'Paso las tres compuertas: idoneidad, necesidad y proporcionalidad en sentido estricto (art. 3.2 LOGJCC).',
           'Si chocan intimidad y libertad de expresión, como en la 2064-14-EP/21, pregunto: ¿había una expectativa razonable de privacidad? ¿La difusión persigue un fin constitucional imperioso?',
           'La respuesta es una preferencia condicionada a estos hechos: con otros hechos, podría ganar el otro derecho.'],
   concluye='En la ponderación no gana el derecho «más importante», sino el que, en estos hechos, justifica mejor su peso.',
   error=('«La libertad de expresión siempre prevalece, porque sin ella no hay democracia.»',
          'No existe una jerarquía abstracta entre derechos. El art. 3 LOGJCC obliga a ponderar en el caso concreto, y en la 2064-14-EP/21 la difusión de imágenes íntimas no se justificó por la libertad de expresión. Una regla de «siempre» es el error que la ponderación vino a corregir.')),
 dict(id='1.2.3', titulo='Usar el precedente constitucional', art='art-1-2-3',
   pregunta='La jueza citó la 679-18-JP/20. ¿Qué parte de esa sentencia la obliga?',
   problema=['E2_V06'], normas=['CRE 436.6', 'LOGJCC 2.3'], juris=['1158a'], decision=[],
   despues=CONEX_2,
   piensa=['Lo que vincula no son las páginas de la sentencia: es su ratio decidendi, el argumento con nexo necesario con la decisión.',
           'Compruebo la analogía: en la 679-18-JP/20 se negaron medicamentos a personas con enfermedades catastróficas; en el caso de Lucía, también. Los hechos relevantes coinciden.',
           'Reviso los efectos: si la Corte los moduló (art. 5 LOGJCC), sé si alcanzan inter pares o inter comunis.',
           'Si un precedente antiguo protege menos, puedo pedir que la Corte se aleje de él, como hizo en la 1158-17-EP/21: de forma explícita, argumentada y hacia más protección (art. 2.3 LOGJCC).'],
   concluye='El precedente es un argumento de autoridad solo si demuestro que los hechos son análogos y cito su ratio, no su resumen.',
   error=('«Pego en la demanda tres páginas de la sentencia para que la jueza vea que hay precedente.»',
          'Citar páginas enteras sin estructura es el error que el tratado llama imperdonable. La jueza necesita la ratio decidendi y la comparación de hechos; lo demás es ruido y debilita la demanda.')),
 dict(id='1.3.1', titulo='Decisiones judiciales que guían al juez', art='art-1-3-1',
   antes=cap_intro('1.3', 'Rol del juez constitucional en la práctica', INTRO_3),
   pregunta='El hospital no presentó su informe técnico. ¿Qué puede hacer la jueza con ese silencio?',
   problema=['E2_V05'], normas=['CRE 86.3', 'CRE 76.7.l'], juris=['364', '679x', '1158'], decision=['E2_V07'],
   piensa=['La prueba en garantías es flexible: si la entidad no demuestra lo contrario, se presumen ciertos mis hechos (art. 86.3 CRE y 364-16-SEP-CC).',
           'Pido que la jueza aplique esa presunción de forma expresa: el silencio del hospital juega en su contra.',
           'Pido además que escuche a Lucía y que llame a un perito imparcial: el juez de la 679-18-JP/20 es inquisitivo, no espectador.',
           'Cuando dicte sentencia, reviso su motivación con la 1158-17-EP/21: hechos, normas y la pertinencia entre ambos. Sin eso, la sentencia sería nula (art. 76.7.l CRE).'],
   concluye='La jueza decide con la presunción, escucha a la víctima y motiva. Una sentencia verbal también se motiva.',
   error=('«Como el hospital no trajo pruebas, hay que pedir una nueva audiencia para que las traiga.»',
          'Eso premia la omisión de la entidad y retrasa la protección. El art. 86.3 CRE ya resuelve el silencio: se presumen ciertos los fundamentos del accionante. Pedir más tiempo para el Estado es trabajar para la otra parte.')),
 dict(id='1.3.2', titulo='La audiencia de garantías', art='art-1-3-2',
   pregunta='¿Cuánto dura la audiencia, quién habla al final y cuándo se dicta la sentencia?',
   problema=['S_132'], normas=['CRE 86.2', 'CRE 86.4'], juris=['365a'], decision=['E2_V08'],
   despues=CONEX_3,
   piensa=['La audiencia es una sala de emergencias: la jueza dirige, pregunta, interrumpe y ajusta los tiempos (art. 14 LOGJCC).',
           'Preparo 20 minutos de exposición y 10 de réplica; el accionante cierra. Jerarquizo: lo que no cabe en ese tiempo no es mi argumento principal.',
           'Si la entidad no comparece, la audiencia sigue: su ausencia no paraliza el trámite.',
           'La sentencia se dicta verbalmente en la misma audiencia; solo se suspende si hace falta nueva prueba.',
           'Ganar no es cumplir: si el hospital no cumple, la jueza puede ordenar la destitución del servidor responsable (art. 86.4 CRE). Vigilo el cumplimiento.'],
   concluye='La audiencia se gana preparando el tiempo; el caso se gana cuando la sentencia se cumple.',
   error=('«Ya tenemos sentencia: cerramos el expediente y archivamos.»',
          'Los procesos de garantías solo terminan con la ejecución integral de la sentencia (art. 86.3 CRE). El abogado que archiva al ganar deja a su cliente sola frente al incumplimiento. Es exactamente lo que el Episodio 3 va a mostrar.')),
]

TEMAS_3 = [
 dict(id='1.4.1', titulo='¿Procede o no procede?', art='art-1-4-1',
   antes=cap_intro('1.4', 'Concepto y casos de procedencia', INTRO_4),
   pregunta='Lucía ya tiene el fármaco y quiere que le devuelvan lo que pagó. ¿Es otra acción de protección?',
   problema=['E3_V05'], normas=['LOGJCC 41', 'LOGJCC 42'], juris=['1580', '001pjo', '141'], decision=[],
   piensa=['Pregunto primero: ¿hay hoy un derecho en riesgo? No: Lucía ya recibe el fármaco. Lo que queda es un reembolso.',
           'Un cobro es una pretensión patrimonial con vía ordinaria idónea: art. 42 LOGJCC. Es el Supuesto A del tratado, el contratista impago.',
           'Si la demanda es manifiestamente improcedente, el juez ni siquiera debe analizar la vulneración (1580-18-EP/23).',
           'Distinto sería el Supuesto B: una clínica privada que retiene a un paciente en emergencia presta un servicio público impropio y deja a la víctima en indefensión (art. 41.4 LOGJCC). Ahí sí procede, incluso contra un particular.',
           'Y si el juez rechaza sin revisar el fondo, la 001-16-PJO-CC y la 141-14-EP/20 me permiten objetar.'],
   concluye='El reembolso va por la vía ordinaria. Llamar a Protectora para cobrar desnaturaliza la garantía.',
   error=('«Toda pérdida de dinero causada por el Estado afecta mi derecho a la propiedad: presento acción de protección.»',
          'Casi todo conflicto puede vestirse con un derecho, pero eso no lo vuelve constitucional. Si la pretensión es patrimonial y hay vía idónea, es mera legalidad (art. 42 LOGJCC). Con esa lógica, la garantía colapsa y le quita el turno a quien de verdad la necesita.')),
 dict(id='1.4.2', titulo='Qué derechos protege la acción de protección', art='art-1-4-2',
   pregunta='¿La acción de protección sirve para todos los derechos?',
   problema=['E3_V06'], normas=['CRE 88', 'LOGJCC 4'], juris=['1754'], decision=[],
   piensa=['Protege todos los derechos constitucionales, salvo los que tienen un héroe propio: la libertad e integridad del detenido (Custodio) y los datos personales (Llave).',
           'Si en la demanda cité mal el artículo, el juez aplica el correcto: iura novit curia (art. 4.13 LOGJCC).',
           'Si falta una formalidad, el juez la adecua para lograr el fin del proceso: formalidad condicionada (art. 4.7 LOGJCC). No puede inadmitir por forma ante una vulneración grave.',
           'La acción es directa: no tengo que agotar antes otras vías (1754-13-EP/19).'],
   concluye='Elijo a Protectora cuando ningún otro héroe tiene la llave exacta de ese derecho.',
   error=('«Presentemos acción de protección para que liberen a Julio: es la garantía más amplia.»',
          'La amplitud de la acción de protección tiene excepciones: la libertad de una persona detenida tiene su propia garantía, el hábeas corpus, más rápida y específica (art. 89 CRE). Usar la vía general cuando existe la específica hace perder el tiempo que Julio no tiene.')),
 dict(id='1.4.3', titulo='Casos emblemáticos', art='art-1-4-3',
   pregunta='Un juez rechazó otra acción con una plantilla que dice «mera legalidad». ¿Qué hace Valeria?',
   problema=['S_143'], normas=['CRE 76.7.l'], juris=['679x', '1158'], decision=[],
   despues=CONEX_4,
   piensa=['Leo la sentencia buscando su ratio operativa, no para memorizarla.',
           'La 1158-17-EP/21 prohíbe las plantillas: el juez debe explicar por qué el caso pertenece a la justicia ordinaria. Dos párrafos copiados son motivación aparente.',
           'Identifico la deficiencia exacta (inexistencia, insuficiencia o apariencia) y la uso en la apelación.',
           'Si el caso es de derechos sociales, recuerdo la 679-18-JP/20: el juez debía escuchar a la víctima y llamar a peritos, no resolver en abstracto.'],
   concluye='Ante una plantilla, la respuesta es la apelación con la deficiencia motivacional nombrada.',
   error=('«El juez dijo que es mera legalidad. Si lo dice el juez, es así; busquemos otra vía.»',
          'Decirlo no basta: el juez debe demostrarlo con una argumentación racional (1158-17-EP/21 y art. 76.7.l CRE). Aceptar una plantilla sin impugnarla es renunciar al derecho del cliente a una decisión motivada.')),
 dict(id='1.5.1', titulo='Interponer la acción de protección', art='art-1-5-1',
   antes=cap_intro('1.5', 'Procedimiento práctico de la Acción de Protección', INTRO_5),
   pregunta='Es sábado por la noche y el hospital suspendió el fármaco. ¿Se puede presentar algo ya?',
   problema=['S_151'], normas=['CRE 86.1', 'CRE 86.2'], juris=['1754'], decision=[],
   piensa=['Legitimación amplia: cualquier persona puede proponerla, incluso de forma oral y sin abogado (art. 86.1 y 86.2.c CRE).',
           'Competencia: la jueza o el juez del lugar donde se origina la omisión o donde se producen sus efectos (art. 86.2 CRE).',
           'Para las garantías son hábiles todos los días y horas (art. 86.2.b CRE): no espero al lunes.',
           'No necesito citar la norma infringida: el juez conoce el derecho. Pero como abogada la cito bien.'],
   concluye='Se presenta hoy, ante el juez de turno, y se pide la medida cautelar junto con la demanda.',
   error=('«Hay que esperar al lunes, porque los fines de semana no corren los términos.»',
          'Esa regla es de la justicia ordinaria. En las garantías son hábiles todos los días y horas (art. 86.2.b CRE). Esperar dos días frente a un riesgo para la salud es una omisión del abogado.')),
 dict(id='1.5.2', titulo='Los escritos: demanda, contestación y apelación', art='art-1-5-2',
   pregunta='¿Qué no puede faltar en la demanda, y qué pasa si el Estado apela?',
   problema=['S_152'], normas=['CRE 86.3'], juris=['364'], decision=[],
   piensa=['Armo la demanda con el esqueleto del art. 10 LOGJCC: generales de ley, entidad accionada, hechos con fechas, declaración de no haber presentado otra garantía por los mismos actos, medida cautelar y anuncio de pruebas.',
           'Si falta un requisito, el juez da tres días; si el daño es grave, subsana de oficio y convoca.',
           'En la contestación, el Estado no puede solo negar: si no prueba, se presumen ciertos mis hechos (art. 86.3 CRE y 364-16-SEP-CC).',
           'Si el Estado apela ante la Corte Provincial, la apelación no suspende la ejecución de la reparación.'],
   concluye='Una demanda precisa y una pretensión de reparación concreta: qué, quién, en qué plazo y cómo se verifica.',
   error=('«Como el Estado apeló, el hospital no tiene que entregar el fármaco hasta que resuelva la Corte Provincial.»',
          'La apelación del Estado no suspende la ejecución de la sentencia que concedió la reparación. Detener el cumplimiento por la apelación deja a la víctima sin protección mientras se litiga.')),
 dict(id='1.5.3', titulo='La oralidad en la audiencia', art='art-1-5-3',
   pregunta='¿Cómo se prepara una intervención de 20 minutos?',
   problema=['R_E2_V01'], normas=['CRE 86.2'], juris=['1158'], decision=[],
   despues=CONEX_5,
   piensa=['La audiencia es oral en todas sus fases (art. 86.2.a CRE). Escribo un guion, no un alegato para leer.',
           'Ordeno por peso: derecho vulnerado, acto, falta de vía eficaz, prueba y reparación. Lo que no cabe en 20 minutos sale.',
           'Guardo la réplica de 10 minutos para responder a la defensa, no para repetir mi exposición. El accionante cierra.',
           'Si el juez dicta la sentencia verbal sin motivarla, lo dejo anotado: también la sentencia oral debe cumplir la 1158-17-EP/21.'],
   concluye='En la oralidad gana quien jerarquiza razones y usa bien su tiempo.',
   error=('«Leo la demanda completa en la audiencia, así no se me olvida nada.»',
          'La audiencia no es un trámite escrito leído en voz alta: el juez ya tiene la demanda. Leerla consume el tiempo y oculta el argumento principal. Hay que exponer, priorizar y responder.')),
 dict(id='1.6.1', titulo='Hábeas corpus', art='art-1-6-1',
   antes=cap_intro('1.6', 'Casos prácticos más comunes', INTRO_6),
   pregunta='Julio fue detenido sin orden y nadie dice dónde está. ¿A quién llama Valeria?',
   problema=['E3_V03'], normas=['CRE 89', 'LOGJCC 43'], juris=['365', '365a'], decision=['E3_V04'],
   piensa=['Hay una privación de libertad sin orden judicial: ilegal y arbitraria. El bien protegido es la libertad y la integridad (art. 89 CRE).',
           'Llamo a Custodio, el hábeas corpus: la audiencia se convoca dentro de las 24 horas y la autoridad debe presentar a Julio y la orden.',
           'Si además hubiera tortura o malos tratos, es hábeas corpus correctivo (365-18-JH/21): el juez constata las lesiones y ordena atención médica o medidas alternativas (art. 45 LOGJCC).'],
   concluye='Para la libertad y la integridad del detenido, el héroe es Custodio, y su reloj corre en horas.',
   error=('«Pongamos una queja en la Defensoría y esperemos a que la policía informe.»',
          'Una queja administrativa no obliga a presentar a Julio ante un juez. El hábeas corpus sí, y en horas. Ante una detención sin orden, la demora puede costar la vida o la integridad del detenido.')),
 dict(id='1.6.2', titulo='Acción de protección: la corrección dogmática', art='art-1-6-2',
   pregunta='¿Qué debe pedir el abogado, además de la entrega del fármaco?',
   problema=['R_E1_V08'], normas=['CRE 32', 'CRE 50'], juris=['679e'], decision=[],
   piensa=['Argumento la vulneración directa de la salud y de la vida (arts. 32 y 50 CRE).',
           'En la audiencia pido que la jueza abandone el rol pasivo: que escuche a Lucía (679-18-JP/20).',
           'Como reparación integral pido la entrega inmediata e ininterrumpida del fármaco y garantías de no repetición, porque la falla es estructural.'],
   concluye='La reparación no es solo el fármaco de hoy: es que el hospital no vuelva a fallar mañana.',
   error=('«Pedimos solo la entrega del medicamento de este mes; lo demás ya se verá.»',
          'Una reparación que cubre un mes deja abierta la misma vulneración el mes siguiente. La 679-18-JP/20 exige atender la falla estructural: entrega ininterrumpida y no repetición.')),
 dict(id='1.6.3', titulo='Hábeas data', art='art-1-6-3',
   pregunta='El hospital le niega a Lucía su propia historia clínica. ¿Con qué héroe se abre esa puerta?',
   problema=['E3_V01'], normas=['CRE 92', 'CRE 66.19'], juris=['2064h', '8919'], decision=['E3_V02'],
   despues=CONEX_6,
   piensa=['La historia clínica contiene datos personales de Lucía: la reserva es frente a terceros, no frente a su titular.',
           'Llamo a Llave, el hábeas data, para acceder a sus datos y saber quién los tiene (art. 92 CRE; arts. 49 a 51 LOGJCC).',
           'Si fueran datos sensibles difundidos sin autorización, pediría su eliminación y la reserva del expediente (2064-14-EP/21).',
           'Pero si se tratara de documentos de su trabajo como servidora pública, no serían datos personales (89-19-JD/21): ahí la vía sería otra.'],
   concluye='Para los datos personales, el héroe es Llave. Para los documentos públicos, no.',
   error=('«Un exfuncionario quiere sus correos institucionales para defenderse: presentemos hábeas data.»',
          'La información generada en el ejercicio de funciones públicas no es, en principio, dato personal (89-19-JD/21). El hábeas data será rechazado. Hay que pedir los documentos y, ante la negativa que afecte la defensa, usar la acción de protección.')),
]

FUENTES_BASE = FUENTES_1[:2]
EP2 = dict(
  n=2, titulo='La audiencia', temas='Temas 1.2 y 1.3 del sílabo',
  clase='Clase 2 · martes 5 de enero de 2027', abre=None,
  temas_lista=TEMAS_2, arts=ARTS_B1, conexion='',
  fuentes=FUENTES_BASE + [
   'Corte Constitucional del Ecuador. (2016). <i>Sentencia 364-16-SEP-CC</i>.',
   'Corte Constitucional del Ecuador. (2019). <i>Sentencia 1754-13-EP/19</i>.',
   'Corte Constitucional del Ecuador. (2020). <i>Sentencia 679-18-JP/20</i>.',
   'Corte Constitucional del Ecuador. (2021). <i>Sentencia 1158-17-EP/21</i>.',
   'Corte Constitucional del Ecuador. (2021). <i>Sentencia 2064-14-EP/21</i>.',
   'Corte Constitucional del Ecuador. (2021). <i>Sentencia 365-18-JH/21</i>.',
   'Corte Constitucional del Ecuador. (2024). <i>Sentencia 22-22-IN/24</i>.',
   FUENTES_1[-1]],
  proximo='Episodio 3 · Tres puertas y un memorando (temas 1.4 a 1.6): procedencia, procedimiento, hábeas corpus y hábeas data.',
  heroes=[('Protectora', 'Acción de protección (art. 88 CRE). Actúa con la orden de la jueza: declara la vulneración y ordena repararla.'),
          ('La jueza', 'Dirige la audiencia, presume ciertos los hechos ante el silencio de la entidad (art. 86.3 CRE) y dicta sentencia verbal motivada.'),
          ('El Administrador', 'La Corte Constitucional fija precedentes vinculantes (art. 436.6 CRE) y solo se aleja de ellos para proteger más.')],
  regla='Ganar la audiencia exige probar hechos, derecho y daño; ganar el caso exige que la sentencia se cumpla.',
  a4=[dict(filas='minmax(0,1fr) minmax(0,1fr)', grid=[['E2_V01', 'E2_V02', '1fr 1fr'], ['E2_V03', 'E2_V04', '1fr 1fr']]),
      dict(filas='minmax(0,1fr) minmax(0,1fr)', grid=[['E2_V05', 'E2_V06', '1fr 1fr'], ['E2_V07', 'E2_V08', '1fr 1fr']])],
)
EP3 = dict(
  n=3, titulo='Tres puertas y un memorando', temas='Temas 1.4 a 1.6 del sílabo',
  clase='Clase 3 · martes 12 de enero de 2027', abre=None, cierre=['E3_V07', 'E3_V08'],
  temas_lista=TEMAS_3, arts=ARTS_B1, conexion='',
  fuentes=FUENTES_BASE + [
   'Corte Constitucional del Ecuador. (2016). <i>Sentencia 001-16-PJO-CC</i>.',
   'Corte Constitucional del Ecuador. (2016). <i>Sentencia 364-16-SEP-CC</i>.',
   'Corte Constitucional del Ecuador. (2019). <i>Sentencia 1754-13-EP/19</i>.',
   'Corte Constitucional del Ecuador. (2020). <i>Sentencia 141-14-EP/20</i>.',
   'Corte Constitucional del Ecuador. (2020). <i>Sentencia 679-18-JP/20</i>.',
   'Corte Constitucional del Ecuador. (2021). <i>Sentencia 1158-17-EP/21</i>.',
   'Corte Constitucional del Ecuador. (2021). <i>Sentencia 2064-14-EP/21</i>.',
   'Corte Constitucional del Ecuador. (2021). <i>Sentencia 365-18-JH/21</i>.',
   'Corte Constitucional del Ecuador. (2021). <i>Sentencia 89-19-JD/21</i>.',
   'Corte Constitucional del Ecuador. (2023). <i>Sentencia 1580-18-EP/23</i>.',
   FUENTES_1[-1]],
  proximo='Bloque 2 · El expediente de Andrés Quizhpi: el sumario administrativo y el control de legalidad.',
  heroes=[('Custodio', 'Hábeas corpus (art. 89 CRE). Libertad, vida e integridad de la persona privada de libertad. Su reloj corre en horas.'),
          ('Llave', 'Hábeas data (art. 92 CRE). Acceso, rectificación y eliminación de datos personales. No abre documentos públicos.'),
          ('La puerta gris', 'La vía ordinaria. Para cobros, contratos y mera legalidad (art. 42 LOGJCC). No es un héroe: es el camino correcto para otros conflictos.')],
  regla='Antes de escribir la demanda, el abogado elige al héroe: Protectora para los derechos en general, Custodio para la libertad, Llave para los datos y la puerta gris para la mera legalidad.',
  a4=[dict(filas='minmax(0,1fr) minmax(0,1fr)', grid=[['E3_V01', 'E3_V02', '1fr 1fr'], ['E3_V03', 'E3_V04', '1fr 1fr']]),
      dict(filas='minmax(0,1fr) minmax(0,1fr)', grid=[['E3_V05', 'E3_V06', '1fr 1fr'], ['E3_V07', 'E3_V08', '1fr 1fr']])],
)


def vineta_html(vid, v, i):
    h = f'<article class="v papel sec" id="{vid}" data-min="6" data-rot="la viñeta {vid}">'
    if v.get('cartela'):
        h += f'<div class="cart">{E(v["cartela"])}</div>'
    if not v.get('solo'):
        h += '<div class="marco">' + (f'<img src="{v["img"]}" alt="Viñeta {vid}" loading="{"eager" if i < 2 else "lazy"}">' if v.get('img')
              else f'<div class="pend"><b>Viñeta en producción</b><span>{E(v["desc"])}</span></div>') + '</div>'
    if v.get('puertas'):
        h += '<div class="puertas">' + ''.join(f'<span class="{c}">{E(t)}</span>' for t, c in v['puertas']) + '</div>'
    if v.get('g'):
        h += '<div class="globos">' + ''.join(f'<div class="gl {c}"><small>{E(q)}</small>{E(t)}</div>' for q, t, c in v['g']) + '</div>'
    if v.get('nar'):
        h += f'<div class="cart nar">{E(v["nar"])}</div>'
    return h + '</article>'


def palabras(fragmento):
    return len(re.sub(r'<[^>]+>', ' ', fragmento).split())


def seg(fragmento, minimo=10):
    return max(minimo, round(palabras(fragmento) / 230 * 60 * 0.6))   # 60 % del tiempo de lectura a 230 ppm


PASOS = ['El problema', 'El tratado', 'La norma a la vista', 'Lo que dijo la Corte', 'La decisión']


def paso(n):
    return f'<div class="paso"><b>{n}</b>{PASOS[n - 1]}</div>'


def normas_html(claves):
    h = ''
    for k in claves:
        ref, incisos = NORMAS[k]
        h += f'<blockquote class="norma"><cite>{E(ref)}</cite>' + ''.join(f'<p>{E(p)}</p>' for p in incisos) + '</blockquote>'
    return h


def juris_html(claves):
    h = ''
    for k in claves:
        j = JURIS[k]
        h += (f'<div class="juris"><div class="jcab"><b>{E(j["n"])}</b><span class="sello {j["estado"][0]}">{E(j["estado"][1])}</span></div>'
              f'<p><span class="et">Regla</span>{E(j["ratio"])}</p>'
              + (f'<p class="lit">{E(j["cita"])}</p>' if j['cita'] else '')
              + f'<p><span class="et">Para litigar</span>{E(j["uso"])}</p></div>')
    return h


def decision_html(t):
    return ('<div class="despacho"><div class="dcab">Nota de despacho · así razona Valeria</div><ol>'
            + ''.join(f'<li>{E(p)}</li>' for p in t['piensa']) + f'</ol><p class="concl">{E(t["concluye"])}</p></div>'
            f'<div class="pasante"><div class="sellorojo">Error del pasante</div><p class="dice">{E(t["error"][0])}</p>'
            f'<p><span class="et">Por qué falla</span>{E(t["error"][1])}</p></div>')


class Ctx:
    def __init__(self, n):
        self.n, self.i, self.img = n, 0, 0

    def sid(self):
        self.i += 1
        return f'e{self.n}-t{self.i}'

    def num(self):
        self.img += 1
        return self.img


def estudio(ctx, html_, rot, clase='estudio papel'):
    return f'<section class="{clase} sec" id="{ctx.sid()}" data-min="{seg(html_)}" data-rot="{E(rot)}">{html_}</section>'


def tema_html(t, arts, ctx):
    V = VINETAS
    h, a4 = [], ''
    if t.get('antes'):
        h.append(estudio(ctx, t['antes'], 'la introducción del capítulo ' + t['id'][:3]))
        a4 += f'<div class="est-a4">{t["antes"]}</div>'
    h += [f'<header class="dominical" id="tema-{t["id"]}"><span class="dn">Página dominical · Tema {t["id"]}</span>'
          f'<h2>{E(t["titulo"])}</h2><p class="preg">{E(t["pregunta"])}</p></header>', paso(1)]
    h += [vineta_html(vid, V[vid], ctx.num()) for vid in t['problema']]
    tratado = arts[t['art']]
    nh, jh, dh = normas_html(t['normas']), juris_html(t['juris']), decision_html(t)
    h += [paso(2), estudio(ctx, tratado, 'el tratado del tema ' + t['id']),
          paso(3), estudio(ctx, nh, 'la norma del tema ' + t['id'], 'bloque normas'),
          paso(4), estudio(ctx, jh, 'la jurisprudencia del tema ' + t['id'], 'bloque corte'), paso(5)]
    h += [vineta_html(vid, V[vid], ctx.num()) for vid in t['decision']]
    h.append(estudio(ctx, dh, 'la decisión del tema ' + t['id'], 'bloque decide'))
    a4 += (f'<div class="tema-a4"><div class="dominical"><span class="dn">Tema {t["id"]}</span><h2>{E(t["titulo"])}</h2><p class="preg">{E(t["pregunta"])}</p></div>'
           f'{tratado}<h4 class="pasoa4">La norma a la vista</h4>{nh}<h4 class="pasoa4">Lo que dijo la Corte</h4>{jh}<h4 class="pasoa4">La decisión</h4>{dh}</div>')
    if t.get('despues'):
        h.append(estudio(ctx, t['despues'], 'la conexión integradora ' + t['id'][:3]))
        a4 += f'<div class="est-a4">{t["despues"]}</div>'
    return '\n'.join(h), a4


def p_a4(vid, v):
    if vid == 'TIT':
        return ''
    h = '<div class="p">' + (f'<img src="{v["img"]}" alt="">' if v.get('img') else '<div class="pend">Viñeta en producción</div>')
    h += ''.join(f'<div class="{c}" style="{s}">{E(t)}</div>' for c, t, s in v.get('a4', []))
    return h + '</div>'


def episodio(ep):
    n, V, ctx = ep['n'], VINETAS, Ctx(ep['n'])
    cuerpo, a4 = [], []
    if n == 1:
        cuerpo += [vineta_html('PORTADA', V['PORTADA'], ctx.num()),
                   f'<p class="credito"><b>{E(CREADOR)}</b><br>{E(CURSO)}</p>',
                   estudio(ctx, ep['apertura'], 'el preámbulo')]
        a4.append(f'<div class="est-a4">{ep["apertura"]}</div>')
    for t in ep['temas_lista']:
        h, x = tema_html(t, ep['arts'], ctx)
        cuerpo.append(h); a4.append(x)
    if ep.get('conexion'):
        cuerpo.append(estudio(ctx, ep['conexion'], 'la conexión integradora'))
        a4.append(f'<div class="est-a4">{ep["conexion"]}</div>')
    for vid in ep.get('cierre', []):
        cuerpo.append(vineta_html(vid, V[vid], ctx.num()))
    fuentes = '<section class="bloque fuentes"><h3>Fuentes del episodio</h3><ul>' + ''.join(f'<li>{f}</li>' for f in ep['fuentes']) + '</ul></section>'
    heroes = ''.join(f'<div><b>{E(a)}</b>{E(b)}</div>' for a, b in ep['heroes'])
    cuerpo += [fuentes, f'<p class="proximo"><b>Próximo episodio</b>{E(ep["proximo"])}</p>',
               f'<section class="cierre papel"><h2>Tu ejemplar A4 del Episodio {n}</h2>'
               '<p>Se habilita cuando has leído cada bloque con calma. El tiempo solo avanza mientras la página está visible.</p>'
               '<p><label>Tu nombre para el ejemplar de colección:<br><input type="text" class="nombre" maxlength="60" placeholder="Nombres y apellidos"></label></p>'
               f'<div class="candado"></div><p class="falta"></p><button class="btn bajar" data-ep="{n}" disabled>📥 Descargar mi A4 del Episodio {n}</button></section>']
    a4.append(fuentes)
    titulo_a4 = (f'<div class="ptit"><div><div class="e">Episodio {n}</div><h1>Expediente Antivirus</h1></div>'
                 f'<div class="e" style="font-size:5mm;color:#f6e7b8">{E(ep["titulo"])}</div>'
                 f'<div class="u"><b>{E(CREADOR)}</b><br>{E(CURSO)}<br>Ejemplar de: <b class="pn"></b></div></div>')
    pags = []
    for pg in ep['a4']:
        filas = ''
        for fila in pg['grid']:
            cols = fila[-1] if len(fila) == 3 else '1fr'
            ids = fila[:2] if len(fila) == 3 else fila[:1]
            filas += f'<div class="fila" style="grid-template-columns:{cols}">' + ''.join(titulo_a4 if x == 'TIT' else p_a4(x, V[x]) for x in ids) + '</div>'
        pags.append(f'<section class="pag papel" style="grid-template-rows:{pg["filas"]}">{filas}</section>')
    pantalla = (f'<section class="episodio" id="ep{n}" data-ep="{n}">'
                f'<div class="portada-ep"><span>Episodio {n}</span><b>{E(ep["titulo"])}</b><small>{E(ep["temas"])} · {E(ep["clase"])}</small></div>'
                f'<div class="cerrojo"><b>🔒 Episodio {n} cerrado</b>Se abre cuando termines de leer con calma el Episodio {n - 1}.</div>'
                '<div class="cont">' + '\n'.join(cuerpo) + '</div></section>')
    impreso = (f'<div class="imp" data-ep="{n}">' + ''.join(pags) + '<section class="flujo">'
               f'<div class="cabest">Expediente del abogado · Episodio {n}<small>Material de estudio · {E(ep["temas"])} · {E(ep["clase"])}</small>'
               f'<small>{E(CREADOR)} · {E(CURSO)}</small><small>Ejemplar de colección de: <b class="pn"></b></small></div>' + ''.join(a4)
               + f'<div class="resumen"><h4>La regla del episodio</h4>{E(ep["regla"])}<div class="heroes">{heroes}</div>'
               f'<p class="nota" style="margin:3mm 0 0">Ejemplar de colección de <b class="pn"></b> · Expediente Antivirus · Episodio {n}</p></div></section></div>')
    indice = f'<a href="#ep{n}"><small></small>Episodio {n} · {E(ep["titulo"])}</a>'
    return pantalla, impreso, indice


def armar_revista(eps):
    partes = [episodio(ep) for ep in eps]
    imp_css = ' '.join(f'body[data-imp="{ep["n"]}"] #impreso .imp[data-ep="{ep["n"]}"]{{display:block}}' for ep in eps)
    return (PLANTILLA.replace('@@CSS_REVISTA@@', css_revista()).replace('@@IMP_CSS@@', imp_css)
            .replace('@@INDICE@@', ''.join(p[2] for p in partes))
            .replace('@@EPISODIOS@@', '\n'.join(p[0] for p in partes))
            .replace('@@IMPRESOS@@', ''.join(p[1] for p in partes)))


PLANTILLA = (RAIZ / '_fuentes' / 'comic_plantilla.html').read_text(encoding='utf-8')

if __name__ == '__main__':
    salida = RAIZ / 'comic' / 'bloque-1.html'
    salida.write_text(armar_revista([EP1, EP2, EP3]), encoding='utf-8')
    print('escrito', salida, len(salida.read_text(encoding='utf-8')), 'bytes')
