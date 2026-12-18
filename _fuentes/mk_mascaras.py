# -*- coding: utf-8 -*-
"""Máscaras (cabeceras) de las secciones del curso 2076, al estilo del aula de
Internacional: rótulo con fechas, título, «en tres pasos» y resultado de
aprendizaje. Van en el resumen de cada sección. Los enlaces son relativos al
EVEA, así que sirven igual en desarrollo y en producción si se conservan los
números de módulo; al migrar, revisar los id.

Uso: python3 _fuentes/mk_mascaras.py  → _etiquetas/MASCARA_S<n>.html
El texto {{OBJETIVO}} lo reemplaza el script de Chrome con el objetivo que
ya tiene la sección, para no reescribir lo que el docente redactó.
"""
import os

PASOS = [('#2f6b3a', '#eef5ef'), ('#8b1a2b', '#f9eef0'), ('#6b6b6b', '#f2f2f2')]


def a(cm, texto, mod):
    return f'<a href="/mod/{mod}/view.php?id={cm}" style="color:inherit">{texto}</a>'


def paso(n, titulo, items, nota):
    c, fondo = PASOS[n - 1]
    lis = ''.join(f'<div style="margin:2px 0">{x}</div>' for x in items)
    return (f'<div style="border-left:4px solid {c};background:{fondo};border-radius:6px;padding:10px 14px;margin:0 0 10px">'
            f'<div style="font-weight:700;color:{c};letter-spacing:.06em"><span style="font-size:1.4rem;margin-right:8px">{n}</span>{titulo}</div>'
            f'<div style="font-size:.92rem;margin-top:4px">{lis}</div>'
            f'<div style="font-size:.82rem;font-style:italic;color:#555;margin-top:6px">{nota}</div></div>')


def mascara(rotulo, titulo, color, subtitulo, pasos, objetivo=True):
    obj = (f'<div style="border:1px solid #ddd;border-left:4px solid {color};border-radius:6px;padding:10px 14px;margin-top:6px">'
           f'<div style="font-weight:700;color:{color};font-size:.9rem">🎯 Resultado de aprendizaje del bloque</div>'
           f'<div style="font-size:.88rem;font-style:italic;margin-top:4px">{{{{OBJETIVO}}}}</div></div>') if objetivo else ''
    return (f'<div style="border:1px solid #ddd;border-radius:10px;overflow:hidden;max-width:820px;margin:0 auto 8px;background:#fff">'
            f'<div style="background:#f3f3f3;border-bottom:3px solid {color};padding:14px 18px">'
            f'<div style="color:{color};font-weight:700;letter-spacing:.06em;font-size:.9rem">{rotulo}</div>'
            f'<div style="font-weight:700;font-size:1.05rem;margin-top:4px">{titulo}</div></div>'
            f'<div style="padding:14px 18px"><div style="color:{color};font-weight:700;font-size:.75rem;letter-spacing:.1em;margin-bottom:8px">{subtitulo}</div>'
            + ''.join(paso(i + 1, *p) for i, p in enumerate(pasos)) + obj + '</div></div>')


M = {
 1: mascara('PUNTO DE PARTIDA · SEPTIEMBRE 2026 — FEBRERO 2027',
   '¡Bienvenidos a Prácticas Jurídicas en Materia Constitucional y Administrativa! Su último ciclo empieza aquí.', '#8b1a2b',
   'PARA EMPEZAR BIEN, EN TRES PASOS', [
   ('CONOZCA LA ASIGNATURA', ['📄 Sílabo y guía de estudio · ' + a(149052, '🧭 Aula interactiva: fechas, recursos y tareas', 'url') + ' · ' + a(136832, '🗓️ Sesiones sincrónicas', 'url')],
    'Aquí están las fechas de todas las entregas y de las sesiones sincrónicas.'),
   ('PARTICIPE', [a(136825, '👋 Foro de presentación de los estudiantes', 'forum'),
                  a(136829, '📢 Foro de socialización del sílabo y de la guía de estudio', 'forum'),
                  a(136834, '📝 Evaluación diagnóstica', 'quiz') + ' — hasta el 21 de diciembre'],
    'La evaluación diagnóstica no suma puntos: nos dice desde dónde partimos.'),
   ('TENGA A MANO', [a(136832, '🎥 Sesiones sincrónicas por Zoom', 'url') + ' · ' + a(136821, '📣 Avisos del curso', 'forum')],
    'Revise los Avisos cada semana: ahí se anuncian cambios de horario y recordatorios.')], objetivo=False),

 2: mascara('BLOQUE 1 · 21 DE DICIEMBRE DE 2026 — 17 DE ENERO DE 2027',
   'Derecho Constitucional: garantías jurisdiccionales, Acción de Protección, hábeas corpus y hábeas data', '#8b1a2b',
   'LA RUTA DE ESTE BLOQUE, EN TRES PASOS', [
   ('PRIMERO, LEA', [a(149059, '📘 Instrumento de estudio del Bloque 1, revista «Expediente Antivirus»', 'url') + ' · 🎬 Clase magistral n.º 1 · ' + a(136839, '⚖️ Presentación del caso Harvard', 'forum')],
    'Sin esto, lo demás no se puede hacer. El instrumento es la fuente del Autocontrol del Bloque 1.'),
   ('DESPUÉS, ENTREGUE', [a(136843, '✍️ Taller 1, organizador gráfico de la clase magistral 1', 'assign') + ' — <span style="font-weight:700">10 pts</span> — hasta el 5 de enero',
                          a(136846, '✍️ Demanda de Acción de Protección', 'assign') + ' — <span style="font-weight:700">10 pts</span> — hasta el 10 de enero',
                          a(136845, '✍️ Autocontrol del Bloque 1', 'quiz') + ' — <span style="font-weight:700">5 pts</span> — hasta el 14 de enero',
                          a(136844, '✍️ Simulación de audiencia de Acción de Protección', 'assign') + ' — <span style="font-weight:700">10 pts</span> — hasta el 17 de enero'],
    'La demanda es el insumo de la simulación: entréguela a tiempo.'),
   ('SI SE ATASCA', [a(136841, '💬 Foro de atención a consultas', 'forum') + ' · ' + a(136848, '🎥 Grabaciones de clases', 'page')],
    'Pregunte pronto: una duda del día anterior a la entrega llega tarde.')]),

 3: mascara('BLOQUE 2 · 18 DE ENERO — 7 DE FEBRERO DE 2027',
   'Derecho Administrativo: control de legalidad, sumario administrativo y contencioso', '#1d5752',
   'LA RUTA DE ESTE BLOQUE, EN TRES PASOS', [
   ('PRIMERO, LEA', [a(149060, '📗 Instrumento de estudio del Bloque 2, expediente administrativo', 'url') + ' · 🎬 Clase magistral n.º 2'],
    'El instrumento es la fuente del Autocontrol del Bloque 2.'),
   ('DESPUÉS, ENTREGUE', [a(136857, '✍️ Autocontrol del Bloque 2', 'quiz') + ' — <span style="font-weight:700">5 pts</span> — hasta el 31 de enero',
                          a(136855, '✍️ Taller 2, el interrogatorio al funcionario virtual', 'assign') + ' — <span style="font-weight:700">10 pts</span> — hasta el 1 de febrero',
                          a(136859, '✍️ Panel de control de legalidad (video-debate)', 'assign') + ' — <span style="font-weight:700">10 pts</span> — hasta el 1 de febrero',
                          a(136858, '✍️ Contestación a sumario administrativo', 'assign') + ' — <span style="font-weight:700">10 pts</span> — hasta el 5 de febrero',
                          a(136856, '✍️ Simulación de audiencia de sumario', 'assign') + ' — <span style="font-weight:700">10 pts</span> — hasta el 7 de febrero'],
    'La contestación es el insumo de la simulación del sumario.'),
   ('SI SE ATASCA', [a(136853, '💬 Foro de atención a consultas', 'forum') + ' · ' + a(136861, '🎥 Grabaciones de clases', 'page')],
    'Pregunte pronto: una duda del día anterior a la entrega llega tarde.')]),

 5: mascara('EVALUACIÓN FINAL · CASO HARVARD', '«La receta, la sentencia y el sumario»: el caso que une los dos bloques', '#7b3fc4',
   'LA RECTA FINAL, EN TRES PASOS', [
   ('PRIMERO, PREPARE', [a(136839, '⚖️ Presentación del caso', 'forum') + ' · repase los instrumentos de los dos bloques'],
    'El caso integra todo lo que hizo en el módulo.'),
   ('DESPUÉS, ENTREGUE Y SUSTENTE', [a(136870, '✍️ Parte escrita en el Despacho', 'assign') + ' — <span style="font-weight:700">8 pts</span> — hasta el 7 de febrero',
                                      a(136871, '🎤 Exposición oral', 'forum') + ' — <span style="font-weight:700">12 pts</span> — el 12 de febrero'],
    'Solo exponen quienes entregaron el escrito.'),
   ('SI SE ATASCA', [a(136869, '💬 Foro de consultas para la evaluación final', 'forum')],
    'El supletorio es el 16 y el 17 de febrero.')], objetivo=False),
}

if __name__ == '__main__':
    raiz = os.path.join(os.path.dirname(__file__), '..', '_etiquetas')
    for n, h in M.items():
        open(os.path.join(raiz, f'MASCARA_S{n}.html'), 'w', encoding='utf-8').write(h)
    print(len(M), 'máscaras')
