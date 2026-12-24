#!/usr/bin/env python3
"""Revista de estudio del Bloque 2 · «Expediente Antivirus · Temporada 2: El parche tardío».

Usa el mismo molde que la revista del Bloque 1 (mk_comic.py): cada tema del sílabo
en cinco tiempos (problema, tratado íntegro, norma literal, jurisprudencia, decisión),
tres episodios que se abren en secuencia y A4 por episodio. Elegido por el docente
el 21/12/2026 (opción A, paleta verde).

El texto de estudio se toma literal de contenido-b2/index.html. La revista NO resuelve
el caso Harvard (art. 185 COA, director fuera del sumario) ni reproduce el Taller 2:
los vicios del acto se estudian con FarmaSur.

Uso:  python3 _fuentes/mk_comic_b2.py      (escribe comic/bloque-2.html)
"""
import re
import mk_comic as M
from mk_comic import E

M.CONTENIDO = (M.RAIZ / 'contenido-b2' / 'index.html').read_text(encoding='utf-8')
capitulo, cap_intro = M.capitulo, M.cap_intro

# ------------------------------------------------------------------ normas
# Cotejadas: COA 14, 99 y 105 (trabajo.gob.ec, 21/12); CRE 76.7.l y 86.4 (gob.ec);
# COA 42.8, CRE 233, LOSEP 41 y 43, Reglamento LOSEP 93, 94 y 96 y COGEP 306
# (cuaderno «Derecho Administrativo Ecuatoriano», VERIFICACION_NORMAS_NOTEBOOKLM.md).
# CRE 173 y 226 y COA 217 y 224: cotejados el 21/12 con los PDF oficiales del docente
# (Ediciones Legales: CRE con reforma R.O. 568, 30-V-2024; COA con reforma R.O. 149, 13-I-2026).
PENDIENTES = []
M.NORMAS = {
 'CRE 226': ('Constitución, art. 226',
   ['Las instituciones del Estado, sus organismos, dependencias, las servidoras o servidores públicos y las personas que actúen en virtud de una potestad estatal ejercerán solamente las competencias y facultades que les sean atribuidas en la Constitución y la ley. Tendrán el deber de coordinar acciones para el cumplimiento de sus fines y hacer efectivo el goce y ejercicio de los derechos reconocidos en la Constitución.']),
 'CRE 173': ('Constitución, art. 173',
   ['Los actos administrativos de cualquier autoridad del Estado podrán ser impugnados, tanto en la vía administrativa como ante los correspondientes órganos de la Función Judicial.']),
 'CRE 233': ('Constitución, art. 233 (inciso 1, primera oración)',
   ['Ninguna servidora ni servidor público estará exento de responsabilidades por los actos realizados en el ejercicio de sus funciones o por omisiones […]']),
 'CRE 76.7.l': M.NORMAS['CRE 76.7.l'],
 'COA 14': ('Código Orgánico Administrativo, art. 14',
   ['Principio de juridicidad. La actuación administrativa se somete a la Constitución, a los instrumentos internacionales, a la ley, a los principios, a la jurisprudencia aplicable y al presente Código. La potestad discrecional se utilizará conforme a Derecho.']),
 'COA 42.8': ('Código Orgánico Administrativo, art. 42, numeral 8',
   ['La impugnación de los procedimientos disciplinarios salvo aquellos que estén regulados bajo su propia normativa y apliquen subsidiariamente este Código.']),
 'COA 99': ('Código Orgánico Administrativo, art. 99',
   ['Requisitos de validez del acto administrativo. Son requisitos de validez:', '1. Competencia', '2. Objeto', '3. Voluntad', '4. Procedimiento', '5. Motivación']),
 'COA 105': ('Código Orgánico Administrativo, art. 105 (numerales 1 a 3)',
   ['Causales de nulidad del acto administrativo. Es nulo el acto administrativo que:',
    '1. Sea contrario a la Constitución y a la ley.',
    '2. Viole los fines para los que el ordenamiento jurídico ha otorgado la competencia al órgano o entidad que lo expide.',
    '3. Se dictó sin competencia por razón de la materia, territorio o tiempo. […]']),
 'COA 217': ('Código Orgánico Administrativo, art. 217 (numerales 1 a 3)',
   ['Impugnación. En la impugnación se observarán las siguientes reglas:', '1. Solo el acto administrativo puede ser impugnado en vía administrativa por las personas interesadas, con independencia de que hayan comparecido o no en el procedimiento, mediante el recurso de apelación.',
    '2. El recurso extraordinario de revisión cabe, exclusivamente, respecto del acto administrativo que ha causado estado en vía administrativa en los supuestos previstos en este Código.',
    '3. La elección de la vía judicial impide la impugnación en vía administrativa.']),
 'COA 224': ('Código Orgánico Administrativo, art. 224',
   ['Oportunidad. El término para la interposición del recurso de apelación es de diez días contados a partir de la notificación del acto administrativo, objeto de la apelación.']),
 'LOSEP 41': ('Ley Orgánica del Servicio Público, art. 41 (fragmento)',
   ['La sanción administrativa se aplicará conforme a las garantías básicas del derecho a la defensa y el debido proceso.']),
 'LOSEP 43': ('Ley Orgánica del Servicio Público, art. 43 (sanciones)',
   ['1. Amonestación verbal; 2. Amonestación escrita; 3. Sanción pecuniaria administrativa; 4. Suspensión temporal sin goce de remuneración; y, 5. Destitución.']),
 'MDT 21-24': ('Acuerdo MDT-2026-026, arts. 21, 23 y 24 (síntesis, no texto literal)',
   ['Art. 21. La UATH pone los indicios en conocimiento del servidor en el término de siete días desde que conoció la presunta falta.',
    'Art. 23. Se notifica por medios digitales tres veces, en días distintos; si no es posible, en persona; y, en último caso, con dos boletas.',
    'Art. 24. El servidor contesta en el término de siete días, contado desde el día siguiente a la última notificación.']),
 'MDT 37-51': ('Acuerdo MDT-2026-026, arts. 37, 44, 48 y 51 (síntesis, no texto literal)',
   ['Art. 37. El auto de llamamiento a sumario fija la falta, las pruebas y la fecha de la audiencia.',
    'Arts. 44 y 48. Audiencia única, telemática por regla general, en tres fases: saneamiento, prueba y alegatos.',
    'Art. 51. El Ministerio del Trabajo resuelve de forma motivada en cinco días desde la audiencia.']),
 'COGEP 306': ('Código Orgánico General de Procesos, art. 306 (numeral 1)',
   ['En los casos en que se interponga una acción subjetiva o de plena jurisdicción, el término para proponer la demanda será de noventa días, contados a partir del día siguiente a la fecha en que se notificó el acto impugnado.']),
 'CRE 86.4': M.NORMAS['CRE 86.4'],
}

# ----------------------------------------------------------- jurisprudencia
M.JURIS = {
 '1158': M.JURIS['1158'],
 '141': M.JURIS['141'],
 '001pjo': M.JURIS['001pjo'],
 'baena': dict(n='Corte IDH · Caso Baena Ricardo y otros vs. Panamá (2001)', estado=('vig', 'Estándar interamericano'),
   ratio='Las garantías del debido proceso del art. 8 de la Convención Americana no se limitan a los jueces: alcanzan a toda autoridad administrativa que decide sobre derechos, con más razón cuando sanciona.',
   cita='', uso='Es la base para exigir en un sumario las mismas garantías mínimas que en un proceso: que se le comunique la acusación, que tenga tiempo para defenderse, que pueda presentar pruebas y que la decisión esté motivada.'),
 'lopez': dict(n='Corte IDH · Caso López Mendoza vs. Venezuela (2011)', estado=('vig', 'Estándar interamericano'),
   ratio='La sanción administrativa debe estar motivada: la autoridad tiene que exponer las razones de hecho y de derecho que la llevan a sancionar, y no basta con que tenga la facultad de hacerlo.',
   cita='', uso='Si la resolución sancionatoria repite una plantilla o no se hace cargo de los descargos, la falta de motivación es su punto débil (art. 76.7.l CRE).'),
 'acevedo': dict(n='Corte IDH · Caso Acevedo Jaramillo y otros vs. Perú (2006)', estado=('vig', 'Estándar interamericano'),
   ratio='La protección judicial no termina con la sentencia. El Estado debe cumplir de verdad lo que el juez ordenó, por ejemplo un reintegro, porque una sentencia que no se ejecuta no protege a nadie (art. 25.2.c de la Convención).',
   cita='', uso='Si la entidad demora el reintegro o el pago, pide la ejecución y alega que el incumplimiento es, en sí mismo, una nueva vulneración.'),
 '2006': dict(n='Sentencia 2006-18-EP/24', estado=('deb', 'Citada en el contenido · cotejar antes de litigar'),
   ratio='El contenido científico del bloque la cita para la reparación integral de una destitución anulada: reintegro, remuneraciones dejadas de percibir y demás medidas.',
   cita='', uso='Antes de citarla en un escrito, lee la sentencia completa en el buscador de la Corte y verifica el párrafo exacto.'),
}

SIN_CORTE = ('<div class="juris"><div class="jcab"><b>Sin precedente propio en este tema</b><span class="sello ant">Se litiga con la norma</span></div>'
             '<p><span class="et">Para litigar</span>Este tema se apoya en el texto de la Constitución y del COA. La jurisprudencia que lo aplica aparece en los temas de control de legalidad (2.3) y del sumario (2.4).</p></div>')
_juris = M.juris_html
M.juris_html = lambda claves: _juris(claves) if claves else SIN_CORTE

# ------------------------------------------------------------------ viñetas
def pend(desc, cartela='', g=(), nar=''):
    v = dict(img=None, desc=desc)
    if cartela: v['cartela'] = cartela
    if g: v['g'] = list(g)
    if nar: v['nar'] = nar
    v['a4'] = [('pc', cartela or nar, 'left:2mm;top:2mm;max-width:85%')] if (cartela or nar) else []
    return v

M.VINETAS = {
 'PORTADA': pend('Quizhpi abraza el expediente; detrás, Valeria abre el holograma del edificio de la Administración.',
     'Expediente Antivirus · Temporada 2 · Bloque 2 · Derecho Administrativo',
     nar='La Administración también corre programas. Lee el registro de eventos: quién ejecutó qué orden, con qué permiso y en qué plazo.'),
 'B2E1_V01': pend('Noche. Quizhpi, solo en la farmacia del hospital, abre el sobre del sumario.',
     'Azogues, 7 de diciembre de 2026. La Coordinación Zonal inicia el proceso disciplinario.',
     [('Quizhpi', 'Nueve años de carrera… y ahora el sumariado soy yo.', 'piensa')]),
 'B2E1_V02': pend('En el consultorio, Valeria abre el holograma del Estado como una máquina de engranajes.',
     'Consultorio jurídico, al día siguiente.',
     [('Quizhpi', 'Me acusan de incumplir una orden judicial. ¿Por dónde empiezo?', ''),
      ('Valeria', 'Antes de defenderte tengo que entender la máquina que te acusa. Se llama Administración pública, y funciona con reglas propias.', 'sys')]),
 'B2E1_V03': pend('Pantalla partida: el ciudadano camina libre por el campo; el servidor solo avanza por el sendero que la luz ilumina.',
     'La regla que separa a un ciudadano de un servidor público.',
     [('Valeria', 'Tú, como ciudadano, puedes hacer todo lo que la ley no prohíbe. Como servidor, solo puedes hacer lo que la ley te permite. El resto está a oscuras.', 'sys')]),
 'B2E1_V04': pend('Valeria sostiene una orden de luz verde rodeada de seis candados dorados.',
     '', [('Valeria', 'Cada decisión de la Administración tiene que abrir todos estos candados. Si uno no abre, la decisión se puede atacar.', 'sys')],
     nar='Los principios del COA no son consejos: son mandatos que se aplican directamente (art. 14 COA).'),
 'B2E1_V05': pend('Holograma de un edificio de cuatro pisos: Ministerio, Coordinación Zonal, hospital con Vintimilla y farmacia con Quizhpi.',
     '', [('Valeria', 'Cuatro pisos, cuatro niveles. Para demandar, recurrir o notificar, primero tengo que saber en qué piso está cada uno.', 'sys')]),
 'B2E1_V06': pend('En la puerta aparece Sigüenza, de Talento Humano, con un expediente grueso atado con piola.',
     '', [('Sigüenza', 'Abogada Cando. Traigo el expediente del señor Quizhpi.', '')], nar='Continúa en el Episodio 2.'),
 'B2E2_V01': pend('La dueña de FarmaSur entrega a Valeria la resolución de clausura; sobre ella flota un acto con cinco luces ámbar.',
     'FarmaSur, una farmacia privada de Azogues. Le clausuraron el local.',
     [('Dueña', 'Me llegó esta resolución y me cerraron. ¿Puedo hacer algo?', ''),
      ('Valeria', 'Un acto administrativo se presume legítimo, pero la presunción admite prueba en contra. Vamos a revisar sus cinco requisitos uno por uno.', 'sys')]),
 'B2E2_V02': pend('Pantalla partida: un acto de luz se quiebra en rojo (nulidad); otro se repara con un parche dorado (convalidación).',
     '', [('Valeria', 'Hay vicios que rompen el acto sin remedio y otros que se pueden reparar. Confundirlos es perder el caso.', 'sys')]),
 'B2E2_V03': pend('Valeria, de espaldas, frente a una puerta verde (vía administrativa), una dorada (vía judicial) y una pequeña al fondo.',
     'Desde el COA de 2017, ya no hay que agotar la vía administrativa.',
     [('Valeria', 'Puedo apelar ante la misma Administración o ir directo al tribunal. Pero si elijo el tribunal, la puerta verde se cierra.', 'sys')]),
 'B2E2_V04': pend('Sala del Tribunal Distrital de lo Contencioso Administrativo, tres jueces en el estrado; Valeria expone.',
     'Tribunal Distrital de lo Contencioso Administrativo.',
     [('Valeria', 'No pido solo que se anule el acto. Pido que se restablezca el derecho y se repare el daño.', '')]),
 'B2E2_V05': pend('De noche, Valeria marca días en un calendario de pared; Quizhpi la mira desde la puerta.',
     '', [('Quizhpi', '¿Y mi sumario? ¿Cuánto tiempo tengo?', ''),
          ('Valeria', 'En derecho administrativo el reloj no perdona. Cada término se cuenta en días hábiles, y el tuyo ya empezó a correr.', '')],
     nar='Continúa en el Episodio 3.'),
 'B2E3_V01': pend('Oficina de la Coordinación Zonal: Sigüenza entrega un documento; Quizhpi firma el recibido; flota un reloj verde.',
     'Coordinación Zonal. Talento Humano notifica los indicios en persona.',
     [('Valeria', 'Firma el recibido y revisa que te entreguen todo el expediente. Desde mañana corren tus siete días.', '')]),
 'B2E3_V02': pend('Audiencia única del sumario: Valeria habla ante el Experto de Sumarios; Quizhpi a su lado con una carpeta cerrada.',
     'Audiencia única ante el Ministerio del Trabajo.',
     [('Experto de Sumarios', 'Tiene la palabra la defensa del sumariado.', ''),
      ('Valeria', 'Un sumario es un procedimiento sancionador: rigen las garantías del debido proceso, y la carga de probar la falta es de la Administración.', '')]),
 'B2E3_V03': pend('Escena hipotética de bordes difusos: Valeria entrega una demanda en la ventanilla del Tribunal; arriba, un reloj de arena.',
     '¿Y si el sumario termina en destitución?',
     [('Valeria', 'Entonces la siguiente puerta es la acción subjetiva, y el término es de noventa días desde la notificación.', 'piensa')]),
 'B2E3_V04': pend('Un servidor, de espaldas, espera con una sentencia en la mano frente a una puerta cerrada; tras el vidrio, un juez firma.',
     'Ganar la sentencia no es lo mismo que cumplirla.',
     nar='Cuando la entidad no cumple, empieza otro juicio: el de ejecución.'),
 'B2E3_V05': pend('Valeria en medio de una mesa larga: a un lado Lucía, al otro Quizhpi; entre los dos, un expediente partido por una línea de luz.',
     'Una sola cadena de hechos. Dos clientes.',
     [('Valeria', 'Si Lucía gana la reparación, el Estado podrá intentar cobrársela al servidor responsable. ¿A cuál?', 'sys')],
     nar='La respuesta la construyes tú en el caso Harvard (7 de febrero de 2027).'),
}

# ------------------------------------------------------------------ esquemas
def esquema(titulo, cajas, pie):
    return ('<figure class="esq"><figcaption>' + E(titulo) + '</figcaption><div class="esq-c">'
            + ''.join(f'<div><b>{E(a)}</b><span>{E(b)}</span></div>' for a, b in cajas)
            + f'</div><p class="esq-pie">{E(pie)}</p></figure>')

ESQ = {
 'art-2-3-2': esquema('Esquema · Las vías frente a un acto administrativo', [
     ('Vía administrativa (opcional)', 'Recurso de apelación ante la máxima autoridad, en el término de 10 días (arts. 217 y 224 COA).'),
     ('Vía judicial', 'Demanda ante el Tribunal Distrital de lo Contencioso Administrativo (art. 173 CRE; art. 306 COGEP).'),
     ('Regla de bloqueo', 'Si eliges la vía judicial, ya no puedes impugnar en vía administrativa (art. 217.3 COA).'),
     ('Recurso extraordinario de revisión', 'Solo contra actos que causaron estado y por las causales tasadas del COA.')],
     'No hay que agotar la vía administrativa: elegir es una decisión estratégica, no un trámite previo.'),
 'art-2-4-1': esquema('Esquema · Las fases del sumario administrativo (Acuerdo MDT-2026-026)', [
     ('1. Actuaciones previas', 'La UATH comunica los indicios al servidor en 7 días (arts. 20 a 23).'),
     ('2. Contestación', 'Término de 7 días, con las pruebas de descargo (arts. 24 y 25).'),
     ('3. Dictamen', 'La UATH recomienda en 5 días y remite el expediente al Ministerio del Trabajo (arts. 27 a 29).'),
     ('4. Avoco y llamamiento', 'El Experto de Sumarios revisa la caducidad y dicta el auto de llamamiento (arts. 33 a 37).'),
     ('5. Audiencia única', 'Saneamiento, prueba y alegatos; telemática por regla general (arts. 44 a 50).'),
     ('6. Resolución y recursos', 'El Ministerio resuelve en 5 días; se apela en 10 (arts. 51, 81 y 82).')],
     'En cada fase pregunta: ¿se respetó el término? ¿pudo el servidor defenderse? ¿la decisión está motivada?'),
 'art-2-5-1': esquema('Esquema · Las acciones del contencioso administrativo', [
     ('Acción subjetiva o de plena jurisdicción', 'Protege un derecho individual: nulidad, restablecimiento y reparación. Término de 90 días desde la notificación (art. 306.1 COGEP).'),
     ('Acción objetiva o de anulación', 'Tutela el orden jurídico frente a actos de alcance general.'),
     ('Medida cautelar', 'Suspensión del acto mientras se tramita el juicio, cuando su ejecución causaría un daño grave.'),
     ('Juicio de ejecución', 'Cuando la entidad no cumple la sentencia, el juez ordena y apremia su cumplimiento (tema 2.5.2).')],
     'Término significa días hábiles: cuéntalos con el calendario de feriados de la Clase 5.'),
}

# ------------------------------------------------------------------- temas
CAP = {c: capitulo(f'cap-{c.replace(".", "-")}') for c in ['2.1', '2.2', '2.3', '2.4', '2.5']}
ARTS = {}
for intro, arts, conex in CAP.values():
    ARTS.update(arts)
for k, h in ESQ.items():
    ARTS[k] += h
TITULOS = {'2.1': 'Práctica en el área de Derecho Administrativo', '2.2': 'Organización y funcionamiento de la administración pública',
           '2.3': 'Herramientas jurídicas para el control de la legalidad administrativa', '2.4': 'El sumario administrativo',
           '2.5': 'Procesos en la vía contencioso administrativa'}
ant = lambda c: cap_intro(c, TITULOS[c], CAP[c][0])
desp = lambda c: CAP[c][2]

TEMAS_1 = [
 dict(id='2.1.1', titulo='Qué es el Derecho Administrativo', art='art-2-1-1', antes=ant('2.1'),
   pregunta='¿Qué rama del derecho rige el expediente que Quizhpi tiene en la mano?',
   problema=['B2E1_V01', 'B2E1_V02'], normas=['CRE 173', 'COA 42.8'], juris=[], decision=[],
   piensa=['El sumario no es un juicio penal ni un conflicto laboral cualquiera: es el ejercicio de la función administrativa sobre un servidor.',
           'Lo regulan normas propias (LOSEP y su Reglamento) y el COA se aplica de forma supletoria (art. 42.8 COA).',
           'Todo acto de esa función se puede impugnar, en la vía administrativa o ante los jueces (art. 173 CRE).'],
   concluye='Primero ubico la rama y sus normas. Recién entonces puedo leer el expediente.',
   error=('«Esto es laboral: vamos al juez del trabajo.»',
          'El servidor de carrera de la LOSEP no está regido por el Código del Trabajo. Su sanción es un acto administrativo y se discute en la vía administrativa o en el contencioso administrativo.')),
 dict(id='2.1.2', titulo='Naturaleza y objeto: la vinculación positiva', art='art-2-1-2',
   pregunta='¿Puede una autoridad hacer algo que la ley no le prohíbe?',
   problema=['B2E1_V03'], normas=['CRE 226'], juris=[], decision=[],
   piensa=['El particular es libre en todo lo que la ley no prohíbe. La autoridad solo puede lo que la Constitución y la ley le atribuyen (art. 226 CRE).',
           'Ante cualquier acto, mi primera pregunta es: ¿qué norma le da esta competencia a quien lo firmó?',
           'Si no hay norma que lo habilite, el acto nace sin competencia.'],
   concluye='En derecho administrativo, el silencio de la ley no autoriza: limita.',
   error=('«La ley no le prohíbe al director hacer esto, así que puede hacerlo.»',
          'Aplica a la autoridad la libertad del particular. La vinculación positiva exige una norma que atribuya la competencia; la falta de prohibición no basta.')),
 dict(id='2.1.3', titulo='Los principios rectores', art='art-2-1-3',
   pregunta='¿Con qué principio se ataca una decisión administrativa que «parece» legal?',
   problema=[], normas=['COA 14', 'CRE 76.7.l'], juris=['baena', '1158'], decision=['B2E1_V04'], despues=desp('2.1'),
   piensa=['Los principios son mandatos de aplicación directa, no adornos del escrito (art. 14 COA).',
           'Juridicidad: el acto debe respetar la Constitución, los tratados, la ley y la jurisprudencia, no solo un reglamento.',
           'Debido proceso y motivación: también rigen en sede administrativa (Baena Ricardo; art. 76.7.l CRE).',
           'En el escrito nombro el principio, la norma que lo recoge y el hecho concreto que lo vulnera.'],
   concluye='Un principio bien usado es un argumento; un principio citado en abstracto es relleno.',
   error=('«Se vulneraron todos los principios del art. 14 y siguientes del COA.»',
          'Enumerar principios sin hechos no prueba nada. Hay que mostrar qué principio concreto falla, en qué hecho y con qué consecuencia.')),
 dict(id='2.2.1', titulo='La estructura de la administración pública', art='art-2-2-1', antes=ant('2.2'),
   pregunta='Si Quizhpi demanda algún día, ¿contra quién lo hace y a quién debe notificar?',
   problema=['B2E1_V05'], normas=['CRE 233'], juris=[], decision=['B2E1_V06'], despues=desp('2.2'),
   piensa=['El hospital y la Coordinación Zonal son órganos desconcentrados del Ministerio de Salud: no tienen personería propia.',
           'La legitimación pasiva se define por la entidad con personería, por medio de su representante legal, y no por la oficina que firmó.',
           'La Procuraduría General del Estado interviene en los juicios contra el Estado.',
           'La responsabilidad personal de cada servidor es otra cuestión (art. 233 CRE), y no se resuelve eligiendo a quién demandar.'],
   concluye='Ya conozco los pisos del edificio. Ahora toca leer el registro de lo que pasó en ellos.',
   error=('«Demandamos al director del hospital, que fue quien firmó.»',
          'Confunde al funcionario con la entidad. La demanda se dirige contra la institución con personería jurídica, y se cuenta con la Procuraduría cuando corresponde.')),
]

TEMAS_2 = [
 dict(id='2.3.1', titulo='El control de los actos administrativos', art='art-2-3-1', antes=ant('2.3'),
   pregunta='¿La resolución que clausuró FarmaSur cumple los cinco requisitos de validez?',
   problema=['B2E2_V01'], normas=['COA 99', 'COA 105'], juris=['1158'], decision=['B2E2_V02'],
   piensa=['Recorro los cinco requisitos del art. 99 COA en orden: competencia, objeto, voluntad, procedimiento y motivación.',
           'Por cada requisito busco el documento del expediente que lo prueba o lo desmiente.',
           'Clasifico el vicio: si encaja en el art. 105 COA, el acto es nulo; si no, es un vicio que puede convalidarse.',
           'Si falla la motivación, nombro la deficiencia exacta: inexistencia, insuficiencia o apariencia (1158-17-EP/21).'],
   concluye='La nulidad se demuestra requisito por requisito, no se proclama.',
   error=('«El acto es ilegal porque le causa perjuicio a mi clienta.»',
          'El perjuicio no es un vicio. Hay que identificar qué requisito del art. 99 falta y por qué esa falta encaja en una causal del art. 105.')),
 dict(id='2.3.2', titulo='Los medios de impugnación administrativa', art='art-2-3-2',
   pregunta='¿FarmaSur debe apelar primero ante la Administración o puede ir directo al tribunal?',
   problema=['B2E2_V03'], normas=['COA 217', 'COA 224'], juris=[], decision=[],
   piensa=['Desde el COA no es obligatorio agotar la vía administrativa: es una opción.',
           'Apelar sirve si la autoridad superior puede corregir rápido; el término es de 10 días (art. 224 COA).',
           'Si elijo la vía judicial, pierdo la administrativa (art. 217.3 COA). La elección debe ser consciente.',
           'El recurso extraordinario de revisión no es una segunda apelación: solo procede contra actos que causaron estado y por causales tasadas.'],
   concluye='Elegir la vía es estrategia: tiempo, costo y probabilidad de que la propia Administración se corrija.',
   error=('«Primero tenemos que agotar la vía administrativa; después recién podemos demandar.»',
          'Esa exigencia desapareció con el COA (2017). Presentarla como obligatoria hace perder tiempo y puede dejar correr el término judicial.')),
 dict(id='2.3.3', titulo='El control jurisdiccional de los actos administrativos', art='art-2-3-3',
   pregunta='¿Qué le pide FarmaSur al Tribunal Distrital y por qué no a un juez de garantías?',
   problema=['B2E2_V04'], normas=['CRE 173', 'CRE 76.7.l'], juris=['141', '001pjo'], decision=['B2E2_V05'], despues=desp('2.3'),
   piensa=['El tribunal contencioso controla la legalidad del acto y puede anularlo, restablecer el derecho y ordenar reparar.',
           'La acción de protección queda para la vulneración de derechos constitucionales; no se la niega solo porque exista el contencioso (141-14-EP/20).',
           'Pero si el conflicto es de mera legalidad, el juez de garantías, tras analizar el fondo, puede remitirme a la vía ordinaria (001-16-PJO-CC).',
           'En la demanda pido medidas cautelares si la ejecución del acto causa un daño grave mientras dura el juicio.'],
   concluye='Cada vía tiene su juez. La clausura de FarmaSur es un conflicto de legalidad: su lugar natural es el contencioso.',
   error=('«Presentemos acción de protección: es más rápida.»',
          'La rapidez no define la vía. Si no hay una vulneración constitucional real, el juez de garantías la declarará improcedente y el término del contencioso habrá seguido corriendo.')),
]

TEMAS_3 = [
 dict(id='2.4.1', titulo='Normas y reglas del sumario administrativo', art='art-2-4-1', antes=ant('2.4'),
   pregunta='Quizhpi ya fue notificado. ¿Qué tiene que hacer su defensa, y cuándo?',
   problema=['B2E3_V01'], normas=['LOSEP 41', 'MDT 21-24', 'MDT 37-51', 'LOSEP 43'], juris=['baena', 'lopez'], decision=['B2E3_V02'], despues=desp('2.4'),
   piensa=['La notificación me trae los indicios y las pruebas (arts. 21 y 22 del Acuerdo). Reviso que estén completos y si la UATH los comunicó dentro de los 7 días.',
           'Cuento el término de 7 días para contestar y adjuntar las pruebas de descargo (art. 24 del Acuerdo). Son días hábiles.',
           'Preparo la audiencia única: allí se practican las pruebas y se alega ante el Experto del Ministerio del Trabajo (arts. 44 a 48).',
           'Exijo las garantías del debido proceso en todo el sumario (art. 41 LOSEP; Baena Ricardo) y una resolución motivada (López Mendoza).',
           'Qué argumentos de fondo tiene Quizhpi no se decide aquí: es la tarea de la defensa en el caso Harvard.'],
   concluye='El sumario se gana o se pierde en los términos y en la prueba. Un descargo fuera de término es un descargo que no existe.',
   error=('«Esperemos a la audiencia para presentar todo de una vez.»',
          'La contestación y las pruebas de descargo tienen su propio término de 7 días desde la notificación. Quien espera a la audiencia llega sin pruebas.')),
 dict(id='2.5.1', titulo='La acción subjetiva o de plena jurisdicción', art='art-2-5-1', antes=ant('2.5'),
   pregunta='Si un servidor es destituido, ¿qué acción presenta y hasta cuándo?',
   problema=['B2E3_V03'], normas=['COGEP 306'], juris=['2006', '1158'], decision=[],
   piensa=['La acción subjetiva protege un derecho individual lesionado por un acto de alcance particular, como una destitución.',
           'El término es de noventa días hábiles desde el día siguiente a la notificación (art. 306 COGEP).',
           'La pretensión no se queda en la nulidad: pido el restablecimiento del derecho y la reparación integral.',
           'La entidad debe probar los hechos que fundaron la sanción; mi demanda señala qué requisito de validez falló.'],
   concluye='Demanda en término, con pretensión completa: nulidad, reintegro y reparación.',
   error=('«Tenemos noventa días calendario, hay tiempo de sobra.»',
          'Es un término: se cuentan días hábiles, y se descuentan feriados. Un cálculo en días calendario puede dejar la demanda fuera de tiempo o, al revés, hacer perder días útiles.')),
 dict(id='2.5.2', titulo='El juicio de ejecución', art='art-2-5-2',
   pregunta='El servidor ganó la sentencia, pero la entidad no lo reintegra. ¿Ahora qué?',
   problema=['B2E3_V04'], normas=['CRE 86.4'], juris=['acevedo'], decision=['B2E3_V05'], despues=desp('2.5'),
   piensa=['La sentencia firme se ejecuta: pido al juez que ordene y aprecie su cumplimiento.',
           'El incumplimiento de una decisión judicial por un servidor público tiene consecuencias propias; en las garantías, la Constitución llega a ordenar su destitución (art. 86.4 CRE).',
           'Una sentencia que no se cumple no protege: la tutela judicial incluye la ejecución (Acevedo Jaramillo).',
           'Y aquí se cierra el círculo del bloque: una sentencia cumplida tarde es el «parche tardío» del caso Harvard.'],
   concluye='El litigio termina cuando la sentencia se cumple, no cuando se dicta.',
   error=('«Ya ganamos; ahora le toca a la entidad cumplir cuando pueda.»',
          'La ejecución también se litiga. Si el abogado no la impulsa, el derecho reconocido en la sentencia se queda en el papel.')),
]

FUENTES = [
 'Asamblea Constituyente. (2008). <i>Constitución de la República del Ecuador</i>. Registro Oficial 449, 20 de octubre de 2008.',
 'Asamblea Nacional. (2010). <i>Ley Orgánica del Servicio Público</i> y su Reglamento General.',
 'Asamblea Nacional. (2015). <i>Código Orgánico General de Procesos</i>.',
 'Asamblea Nacional. (2017). <i>Código Orgánico Administrativo</i>.',
 'Corte Constitucional del Ecuador. (2016). <i>Sentencia 001-16-PJO-CC</i>.',
 'Corte Constitucional del Ecuador. (2020). <i>Sentencia 141-14-EP/20</i>.',
 'Corte Constitucional del Ecuador. (2021). <i>Sentencia 1158-17-EP/21</i>.',
 'Corte Constitucional del Ecuador. (2024). <i>Sentencia 2006-18-EP/24</i>.',
 'Corte Interamericana de Derechos Humanos. (2001). <i>Caso Baena Ricardo y otros vs. Panamá</i>.',
 'Corte Interamericana de Derechos Humanos. (2006). <i>Caso Acevedo Jaramillo y otros vs. Perú</i>.',
 'Corte Interamericana de Derechos Humanos. (2011). <i>Caso López Mendoza vs. Venezuela</i>.',
 'Chica Villacís, C. E. (2026). <i>Contenido científico del Bloque 2: Prácticas jurídicas en materia administrativa</i>. Universidad Católica de Cuenca.',
]

PREAMBULO = ('<h3 class="articulo"><span class="n">Bloque 2 · Preámbulo</span>Derecho Administrativo práctico</h3>'
             + re.search(r'<section class="preambulo" id="preambulo">.*?</header>(.*?)</section>', M.CONTENIDO, re.S).group(1))
G2 = 'minmax(0,1fr) minmax(0,1fr)'
EP1 = dict(n=1, titulo='La máquina que acusa', temas='Temas 2.1.1 a 2.2.1 del sílabo',
  clase='Clase 4 · martes 19 de enero de 2027', apertura=PREAMBULO,
  temas_lista=TEMAS_1, arts=ARTS, conexion='', fuentes=FUENTES,
  proximo='Episodio 2 · El registro de eventos (temas 2.3.1 a 2.3.3): validez del acto, vías de impugnación y control jurisdiccional.',
  heroes=[('La máquina', 'La Administración pública: órganos y entidades que ejercen la función administrativa.'),
          ('El sendero de luz', 'La vinculación positiva: la autoridad solo puede lo que la norma le atribuye (art. 226 CRE).'),
          ('Los candados', 'Los principios rectores, de aplicación directa (art. 14 COA).')],
  regla='Antes de defender a alguien frente a la Administración, ubica la norma que le da competencia a quien decidió y el piso del edificio desde el que decidió.',
  a4=[dict(filas=G2, grid=[['TIT', 'B2E1_V01', '62mm 1fr'], ['B2E1_V02', 'B2E1_V03', '1fr 1fr']]),
      dict(filas=G2, grid=[['B2E1_V04', 'B2E1_V05', '1fr 1fr'], ['B2E1_V06']])])
EP2 = dict(n=2, titulo='El registro de eventos', temas='Temas 2.3.1 a 2.3.3 del sílabo',
  clase='Clase 5 · miércoles 27 de enero de 2027', temas_lista=TEMAS_2, arts=ARTS, conexion='', fuentes=FUENTES,
  proximo='Episodio 3 · El sumario y la puerta del tribunal (temas 2.4.1 a 2.5.2).',
  heroes=[('Las cinco luces', 'Competencia, objeto, voluntad, procedimiento y motivación (art. 99 COA).'),
          ('Grieta o parche', 'Nulidad (art. 105 COA) o vicio convalidable.'),
          ('Dos puertas', 'Vía administrativa opcional o vía judicial; elegir la judicial cierra la otra (art. 217.3 COA).')],
  regla='El acto se presume legítimo hasta que el abogado demuestra, requisito por requisito, cuál de sus luces está apagada.',
  a4=[dict(filas=G2, grid=[['B2E2_V01', 'B2E2_V02', '1fr 1fr'], ['B2E2_V03', 'B2E2_V04', '1fr 1fr']]),
      dict(filas='150mm', grid=[['B2E2_V05']])])
EP3 = dict(n=3, titulo='El sumario y la puerta del tribunal', temas='Temas 2.4.1 a 2.5.2 del sílabo',
  clase='Clase 6 · martes 2 de febrero de 2027', temas_lista=TEMAS_3, arts=ARTS, conexion='', fuentes=FUENTES,
  proximo='Caso Harvard · La receta, la sentencia y el sumario (7 de febrero de 2027). Allí decides tú.',
  heroes=[('El reloj verde', 'Los términos del sumario: notificación, contestación en 7 días, prueba y audiencia.'),
          ('El reloj de arena', 'Noventa días hábiles para la acción subjetiva (art. 306 COGEP).'),
          ('La puerta cerrada', 'La sentencia que no se cumple: se abre con el juicio de ejecución.')],
  regla='Contra la Administración se litiga con el reloj en la mano: el término que se pierde no vuelve.',
  a4=[dict(filas=G2, grid=[['B2E3_V01', 'B2E3_V02', '1fr 1fr'], ['B2E3_V03', 'B2E3_V04', '1fr 1fr']]),
      dict(filas='150mm', grid=[['B2E3_V05']])])

CSS_B2 = ('.esq{margin:1.4rem 0;border:3px solid var(--tinta);background:#fff;box-shadow:5px 5px 0 var(--g)}'
          '.esq figcaption{background:var(--g);color:#fff;padding:.5rem .9rem;font-family:var(--titulo);letter-spacing:.05em;font-size:1.15em}'
          '.esq-c{display:grid;grid-template-columns:repeat(auto-fit,minmax(14rem,1fr));gap:.6rem;padding:.8rem}'
          '.esq-c div{border:2px solid var(--g);border-left:8px solid var(--g);padding:.5rem .7rem;background:#f3f8f4}'
          '.esq-c b{display:block;color:var(--g);font-size:1.02em}.esq-c span{font-size:.95em;line-height:1.5}'
          '.esq-pie{margin:0;padding:.5rem .9rem .8rem;font-style:italic}'
          '@media print{.esq{break-inside:avoid;box-shadow:none}.esq-c{grid-template-columns:1fr 1fr}}')


def armar():
    h = M.armar_revista([EP1, EP2, EP3])
    h = (h.replace('<title>Expediente Antivirus · Revista del Bloque 1</title>',
                   '<title>Expediente Antivirus · Temporada 2 · Revista del Bloque 2</title>')
          .replace('--g:#7a1f2b;--guinda:#6e1423;--guinda-2:#9b1d32;', '--g:#1f5e3b;--guinda:#163f29;--guinda-2:#2a7a50;')
          .replace("const K='antivirus_b1';", "const K='antivirus_b2';")
          .replace('</style>', CSS_B2 + '</style>', 1))
    h = h.replace('Tu revista completa del Bloque 1', 'Tu revista completa del Bloque 2')
    for a, b in [('Bloque 1', 'Bloque 2'), ('Las garantías jurisdiccionales', 'Derecho Administrativo'), ('Las garantías', 'Derecho Administrativo')]:
        h = re.sub(r'(<header class="cab".*?</header>)', lambda m: m.group(1).replace(a, b), h, count=1, flags=re.S)
    return h


if __name__ == '__main__':
    salida = M.RAIZ / 'comic' / 'bloque-2.html'
    salida.write_text(armar(), encoding='utf-8')
    print('escrito', salida, len(salida.read_text(encoding='utf-8')), 'bytes · normas pendientes de cotejo:', ', '.join(PENDIENTES))
