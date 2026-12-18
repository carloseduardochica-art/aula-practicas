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

Uso:  python3 _fuentes/mk_comic.py      (escribe comic/episodio-1.html)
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

# ================================================================ episodio 2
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
})
JURIS.update({
 '679e': dict(n='Sentencia 679-18-JP/20', estado=('vig', 'Vigente · jurisprudencia vinculante'),
   ratio='La falta de provisión de medicamentos de calidad, seguros y eficaces a personas con enfermedades catastróficas vulnera el derecho a la salud; no se puede negar la protección alegando problemas presupuestarios o «mera legalidad».',
   cita='«…las personas tienen derecho a recibir medicamentos cuando no consten en el cuadro básico siempre que no sea posible utilizar las alternativas terapéuticas disponibles en el CNMB.» (párr. 149)',
   uso='Prueba la vulneración estructural y pide, además de la entrega del fármaco, medidas de no repetición.'),
 '365': dict(n='Sentencia 365-18-JH/21', estado=('vig', 'Vigente · jurisprudencia vinculante'),
   ratio='El hábeas corpus correctivo procede para hacer cesar la tortura y los tratos crueles, inhumanos o degradantes contra personas privadas de libertad, no solo para recuperar la libertad.',
   cita='', uso='Si el daño es a la integridad de una persona detenida, el héroe es Custodio (hábeas corpus), no Protectora.'),
 '1754': dict(n='Sentencia 1754-13-EP/19', estado=('vig', 'Vigente'),
   ratio='La acción de protección es una garantía directa e independiente: no es residual ni exige agotar otras vías antes de presentarla.',
   cita='«directa e independiente, que bajo ningún concepto puede ser residual ni exigir el agotamiento de otras vías» (párrs. 31 y 32, citada en la 2951-17-EP/21)',
   uso='Tu respuesta cuando la defensa exige que el cliente primero reclame en sede administrativa.'),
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
})
INTRO_2, ARTS_2, CONEX_2 = capitulo('cap-1-2')
TEMAS_2_MUESTRA = [
 dict(id='1.2.1', titulo='Casos prácticos de vulneración', art='art-1-2-1',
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
]
EP2_MUESTRA = dict(
  n=2, titulo='La audiencia (muestra: tema 1.2.1)', temas='Muestra · Tema 1.2.1 del sílabo',
  clase='Clase 2 · martes 5 de enero de 2027',
  apertura=INTRO_2, temas_lista=TEMAS_2_MUESTRA, arts=ARTS_2, conexion='', fuentes=[
   'Asamblea Constituyente. (2008). <i>Constitución de la República del Ecuador</i>. Registro Oficial 449, 20 de octubre de 2008.',
   'Asamblea Nacional. (2009). <i>Ley Orgánica de Garantías Jurisdiccionales y Control Constitucional</i>. Registro Oficial, Segundo Suplemento 52, 22 de octubre de 2009.',
   'Corte Constitucional del Ecuador. (2019). <i>Sentencia 1754-13-EP/19</i>.',
   'Corte Constitucional del Ecuador. (2020). <i>Sentencia 679-18-JP/20</i>.',
   'Corte Constitucional del Ecuador. (2021). <i>Sentencia 365-18-JH/21</i>.',
   'Chica Villacís, C. E. (2026). <i>Contenido científico del Bloque 1: Prácticas jurídicas en materia constitucional</i>. Universidad Católica de Cuenca.'],
  proximo='En el episodio completo siguen los temas 1.2.2, 1.2.3, 1.3.1 y 1.3.2: la carga de la prueba, la sentencia y por qué ganar no es cumplir.',
  heroes=EP1['heroes'], regla=EP1['regla'],
  a4=[dict(filas='minmax(0,1fr) minmax(0,1fr)', grid=[['E2_V01', 'E2_V02', '1fr 1fr'], ['E2_V03', 'E2_V04', '1fr 1fr']])],
)


def vineta_html(vid, v, i):
    h = f'<article class="v papel sec" id="{vid}" data-min="6" data-rot="la viñeta {vid}">'
    if v.get('cartela'):
        h += f'<div class="cart">{E(v["cartela"])}</div>'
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


def tema_html(t, arts, V, cont):
    arts = arts
    cab = (f'<header class="dominical" id="tema-{t["id"]}"><span class="dn">Página dominical · Tema {t["id"]}</span>'
           f'<h2>{E(t["titulo"])}</h2><p class="preg">{E(t["pregunta"])}</p></header>')
    h = [cab, paso(1)]
    for vid in t['problema']:
        h.append(vineta_html(vid, V[vid], next(cont)))
    tratado = arts[t['art']]
    h += [paso(2), f'<section class="estudio papel sec" data-min="{seg(tratado)}" data-rot="el tratado del tema {t["id"]}">{tratado}</section>']
    nh = normas_html(t['normas'])
    h += [paso(3), f'<section class="bloque normas sec" data-min="{seg(nh)}" data-rot="la norma del tema {t["id"]}">{nh}</section>']
    jh = juris_html(t['juris'])
    h += [paso(4), f'<section class="bloque corte sec" data-min="{seg(jh)}" data-rot="la jurisprudencia del tema {t["id"]}">{jh}</section>']
    h.append(paso(5))
    for vid in t['decision']:
        h.append(vineta_html(vid, V[vid], next(cont)))
    dh = decision_html(t)
    h.append(f'<section class="bloque decide sec" data-min="{seg(dh)}" data-rot="la decisión del tema {t["id"]}">{dh}</section>')
    a4 = (f'<div class="tema-a4"><div class="dominical"><span class="dn">Tema {t["id"]}</span><h2>{E(t["titulo"])}</h2><p class="preg">{E(t["pregunta"])}</p></div>'
          f'{tratado}<h4 class="pasoa4">La norma a la vista</h4>{nh}<h4 class="pasoa4">Lo que dijo la Corte</h4>{jh}<h4 class="pasoa4">La decisión</h4>{dh}</div>')
    return '\n'.join(h), a4, palabras(tratado + nh + jh + dh)


def p_a4(vid, v):
    if vid == 'TIT':
        return ''
    h = '<div class="p">' + (f'<img src="{v["img"]}" alt="">' if v.get('img') else '<div class="pend">Viñeta en producción</div>')
    h += ''.join(f'<div class="{c}" style="{s}">{E(t)}</div>' for c, t, s in v.get('a4', []))
    return h + '</div>'


def armar(ep):
    import itertools
    n, V, cont = ep['n'], VINETAS, itertools.count(0)
    cuerpo = [vineta_html('PORTADA', V['PORTADA'], next(cont)),
              f'<section class="estudio papel sec" data-min="{seg(ep["apertura"])}" data-rot="el preámbulo">{ep["apertura"]}</section>']
    a4_estudio, total = [f'<div class="est-a4">{ep["apertura"]}</div>'], palabras(ep['apertura'])
    for t in ep['temas_lista']:
        h, a4, w = tema_html(t, ep['arts'], V, cont)
        cuerpo.append(h); a4_estudio.append(a4); total += w
    fuentes = '<section class="bloque fuentes"><h3>Fuentes del episodio</h3><ul>' + ''.join(f'<li>{f}</li>' for f in ep['fuentes']) + '</ul></section>'
    if ep['conexion']:
        cuerpo.append(f'<section class="estudio papel sec" data-min="{seg(ep["conexion"])}" data-rot="la conexión integradora">{ep["conexion"]}</section>')
        a4_estudio.append(f'<div class="est-a4">{ep["conexion"]}</div>')
    cuerpo += [fuentes, f'<p class="proximo"><b>Próximo episodio</b>{E(ep["proximo"])}</p>']
    a4_estudio.append(fuentes)
    total += palabras(ep['conexion'])
    titulo_a4 = (f'<div class="ptit"><div><div class="e">Episodio {n}</div><h1>Expediente Antivirus</h1></div>'
                 f'<div class="e" style="font-size:5mm;color:#f6e7b8">{E(ep["titulo"])}</div>'
                 '<div class="u">Prácticas Jurídicas Constitucional y Administrativa · UCACUE<br>Ejemplar de: <b class="pn"></b></div></div>')
    pags = []
    for pg in ep['a4']:
        filas = ''
        for fila in pg['grid']:
            cols = fila[-1] if len(fila) == 3 else '1fr'
            ids = fila[:2] if len(fila) == 3 else fila[:1]
            filas += f'<div class="fila" style="grid-template-columns:{cols}">' + ''.join(titulo_a4 if x == 'TIT' else p_a4(x, V[x]) for x in ids) + '</div>'
        pags.append(f'<section class="pag papel" style="grid-template-rows:{pg["filas"]}">{filas}</section>')
    heroes = ''.join(f'<div><b>{E(a)}</b>{E(b)}</div>' for a, b in ep['heroes'])
    return (PLANTILLA
        .replace('@@CSS_REVISTA@@', css_revista())
        .replace('@@N@@', str(n)).replace('@@TITULO@@', E(ep['titulo'])).replace('@@TEMAS@@', E(ep['temas']))
        .replace('@@CLASE@@', E(ep['clase'])).replace('@@CUERPO@@', '\n'.join(cuerpo))
        .replace('@@PAGINAS@@', ''.join(pags)).replace('@@ESTUDIO_A4@@', ''.join(a4_estudio))
        .replace('@@REGLA@@', E(ep['regla'])).replace('@@HEROES@@', heroes)
        .replace('@@PALABRAS@@', str(total)))


PLANTILLA = (RAIZ / '_fuentes' / 'comic_plantilla.html').read_text(encoding='utf-8')

if __name__ == '__main__':
    salida = RAIZ / 'comic' / 'episodio-1.html'
    salida.write_text(armar(EP1), encoding='utf-8')
    print('escrito', salida, len(salida.read_text(encoding='utf-8')), 'bytes')
    import sys
    if '--muestra-e2' in sys.argv:   # muestra para el docente, no se publica
        m = RAIZ / 'comic' / '_muestra-episodio-2.html'
        m.write_text(armar(EP2_MUESTRA), encoding='utf-8'); print('muestra', m)
