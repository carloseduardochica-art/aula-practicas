import html
B={'C':('C · Clase','#1d6fe0'),'CH':('CH · Caso Harvard','#7b3fc4'),'T':('T · Tutoría','#0f7a6b')}
def etiqueta(n,color,titulo,rango,filas):
    tr=''
    for i,(dia,hora,tipo,tema) in enumerate(filas,1):
        t,c=B[tipo]
        tr+=f'''<tr><td style="padding:10px;border:1px solid #e3e3e3;text-align:center;">{i}</td><td style="padding:10px;border:1px solid #e3e3e3;">{dia}<br><small style="color:#777;">{hora}</small></td><td style="padding:10px;border:1px solid #e3e3e3;text-align:center;"><span style="display:inline-block;background:{c};color:#fff;font-weight:bold;font-size:12px;padding:4px 10px;border-radius:4px;">{t}</span></td><td style="padding:10px;border:1px solid #e3e3e3;font-size:14px;">{tema}</td><td style="padding:10px;border:1px solid #e3e3e3;text-align:center;"><a href="#" style="display:inline-block;background:#f7d6da;color:#9b2c3a;font-weight:bold;font-size:13px;padding:5px 12px;border-radius:4px;text-decoration:none;white-space:nowrap;">Ver grabación</a></td></tr>'''
    return f'''<div style="border:1px solid #dcdcdc;border-radius:6px;overflow:hidden;font-family:inherit;">
<div style="background:#f4f4f4;padding:18px 24px;border-bottom:3px solid {color};">
<p style="margin:0;color:{color};font-weight:bold;letter-spacing:1px;font-size:14px;">BLOQUE {n} · CLASES, CASOS Y TUTORÍAS</p>
<h4 style="margin:6px 0 0;font-size:18px;">Grabaciones y Registro de Sesiones Sincrónicas ({rango})</h4></div>
<div style="padding:18px 24px;">
<p>Las sesiones sincrónicas se desarrollan en la <strong>sala permanente de Zoom</strong> de la asignatura. A continuación constan los casilleros habilitados para cada sesión del Bloque {n}:</p>
<table style="width:100%;border-collapse:collapse;"><thead><tr style="background:#f4f4f4;"><th style="padding:10px;border:1px solid #e3e3e3;">N.º</th><th style="padding:10px;border:1px solid #e3e3e3;text-align:left;">Fecha y horario</th><th style="padding:10px;border:1px solid #e3e3e3;">Tipo</th><th style="padding:10px;border:1px solid #e3e3e3;text-align:left;">Tema de la sesión (Sílabo)</th><th style="padding:10px;border:1px solid #e3e3e3;">Grabación</th></tr></thead>
<tbody>{tr}</tbody></table>
<p style="font-size:13px;color:#666;margin-top:12px;">Cada botón «Ver grabación» se activa cuando la grabación de la sesión está disponible.</p>
</div></div>'''
H='19:00 – 21:00'; TU='20:00 – 21:00'
b1=[('Lunes 21/12/2026',H,'C','<strong>Encuadre inicial y 1.1:</strong> socialización del sílabo, evaluación diagnóstica y recorrido por el aula; supremacía constitucional (1.1.1), normas infraconstitucionales contradictorias (1.1.2) y decisión de la vía constitucional (1.1.3).'),
('Martes 22/12/2026','19:00 – 20:00','CH','<strong>Caso Harvard:</strong> presentación del caso integrador «La receta, la sentencia y el sumario», roles y directrices de resolución.'),
('Martes 05/01/2027',H,'C','<strong>1.2 y 1.3:</strong> vulneración de derechos fundamentales (1.2.1), interpretación de derechos en conflicto (1.2.2), uso de precedentes (1.2.3), decisiones judiciales relevantes (1.3.1) y audiencias de garantías jurisdiccionales (1.3.2).'),
('Miércoles 06/01/2027',TU,'T','<strong>Tutoría:</strong> orientación de la Demanda de Acción de Protección y revisión de la traza de uso de IA.'),
('Lunes 12/01/2027',H,'C','<strong>1.4 a 1.6:</strong> procedencia de la Acción de Protección (1.4), procedimiento, escritos y oralidad (1.5); hábeas corpus, acción de protección y hábeas data (1.6).'),
('Miércoles 13/01/2027',TU,'T','<strong>Tutoría:</strong> ensayo de la Simulación de audiencia de Acción de Protección.')]
b2=[('Martes 19/01/2027',H,'C','<strong>2.1 y 2.2:</strong> definición, naturaleza y principios del Derecho Administrativo (2.1.1 a 2.1.3); organización y estructura de la administración pública (2.2.1).'),
('Miércoles 20/01/2027',TU,'T','<strong>Tutoría:</strong> retroalimentación del Bloque 1.'),
('Miércoles 27/01/2027',H,'C','<strong>2.3:</strong> control de los actos administrativos (2.3.1), medios de impugnación administrativa (2.3.2) y control jurisdiccional (2.3.3).'),
('Martes 02/02/2027',H,'C','<strong>2.4 y 2.5:</strong> el sumario administrativo (2.4.1), recurso subjetivo o de plena jurisdicción (2.5.1) y juicio de ejecución (2.5.2).'),
('Miércoles 03/02/2027',TU,'T','<strong>Tutoría:</strong> preparación de la evaluación final y del caso Harvard.'),
('Viernes 12/02/2027',H,'CH','<strong>Caso Harvard:</strong> exposición oral del caso integrador y evaluación final.')]
open('ETIQUETA_GRABACIONES_B1.html','w').write(etiqueta(1,'#8b1a2b','',"21/12/2026 – 17/01/2027",b1))
open('ETIQUETA_GRABACIONES_B2.html','w').write(etiqueta(2,'#1d5752','',"18/01/2027 – 07/02/2027",b2))
