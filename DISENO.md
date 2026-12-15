# Aula EVEA · Prácticas Jurídicas en Materia Constitucional y Administrativa

8.º ciclo · 3 créditos · dos bloques · módulo del 21/12/2026 al 17/02/2027.
Tramo 1, del 15/12/2026: revisión de las aulas modelo y propuesta de tareas.

Fuentes revisadas, todas en la PC del docente: Filosofía 2C (`DISENO_AULA_2C.md`, `INVENTARIO_AULA_OJOS_DE_ALUMNO.md`, repo `aula-filosofia/2c`), Filosofía 1 (`Aula_EVEA/MAPA_AULA.md`, repo `aula-filosofia`, worker), Derecho Internacional (repo `aula-internacional`, su README, la Mesa del docente, `ESTRUCTURA AULA.docx`) y el sílabo v2 de esta materia.
El recorrido en vivo por el EVEA queda para cuando haya sesión iniciada.

---

## 1. Qué funciona en las tres aulas (se copia tal cual)

1. **GitHub Pages + botón lanzador en Moodle.** Cada actividad es una página publicada, y Moodle la abre con un botón que lleva `!important` en cada estilo, porque si no el tema lo convierte en un enlace azul. Antes de enlazar una URL se comprueba que devuelve 200.
2. **El autocontrol con preguntas incrustadas** (modelo 2C, reutilizado en Internacional): la lectura va por pestañas y cada apartado tiene su pregunta de control. Hay variante par o impar según la cédula, la respuesta va con hash, al final sale una constancia en PDF con los datos dentro y existe un *pase de avance* (`PASE|…`) para rescatar el trabajo. Se arma con un script desde el contenido científico: si se corrige el contenido, se vuelve a generar.
3. **El foro socrático con IA** a través de un Worker de Cloudflare propio. La clave es un Secret, el modelo es Flash, la salida tiene un tope de 4000 y el Worker solo acepta los orígenes autorizados. Tiene un mandato por rondas y emite un acta firmada (`PASEO|AD1|…`).
4. **`proteccion.js`:** bloquea copiar y la impresión, difumina la página cuando pierde el foco y firma la pantalla con nombre y cédula. No impide una foto con el celular, por eso firma.
5. **La Mesa del docente:** lee el ZIP de entregas de Moodle, verifica las firmas, recalcula la nota pregunta por pregunta, regenera la constancia, exporta un CSV del grupo y arma una ficha de sustentación por estudiante con preguntas que salen de sus fallos.
6. **El inventario con ojos de alumno:** se cambia el rol a Estudiante y se recorre el aula. Fue lo que más errores encontró con menos esfuerzo.
7. **El calificador de cuatro categorías:** 20 / 20 / 40 / 20. Ya coincide con el sílabo.

## 2. Qué no funcionó (no se repite)

| Problema | Regla para Prácticas |
|---|---|
| Una fecha distinta en Moodle, en la descripción y en `CIERRE_TAREA` | Las fechas viven en **un solo archivo** (`fechas.json`) del que leen la portada y cada actividad. En Moodle se cargan una vez y se verifican con el rol de alumno. |
| Trampas del formulario de Moodle: año → mes → día, `gradingduedate`, la pestaña que deja de guardar | Fijar las fechas en orden año, mes, día. Poner siempre «recordarme calificar en». Abrir una pestaña nueva cada pocas cargas. |
| Una imagen pegada desde un borrador que caduca | Las imágenes se sirven desde GitHub Pages o se suben al módulo. |
| El foro socrático no guarda avance: si se cierra la página, se pierde | **Mejora:** guardar la ronda en `localStorage` y dar un pase de rescate, igual que el autocontrol. |
| ÁguilaBot exigía cuenta de Google | Ningún recurso obligatorio pide una cuenta externa. |
| Recursos «Archivo» con la carátula en blanco (bibliografías) | Usar el tipo **Página**. |
| Grabaciones mal enlazadas y la diagnóstica cerrada | Tabla de grabaciones con una fila por sesión, revisada después de cada clase. La diagnóstica sin cierre duro. |
| Autocontrol de 7,8 MB con las láminas incrustadas (2C) | Las láminas van como archivos aparte. Objetivo: menos de 1 MB por página, por los celulares. |
| Diseño de Internacional de mayo: video-defensas, audios y foros «Antigravity» | Daban mucho trabajo de corrección y casi ninguna métrica. Se prefiere lo que se corrige solo y deja datos. |

## 3. Las tareas de Prácticas: qué mejoro

Regla del docente (15/12): el foro socrático y el autocontrol son un repertorio de tareas ya instituidas, no una plantilla obligatoria. En esta materia se mantiene el autocontrol; los dos talleres son propios de la materia y conservan su nombre. El objetivo es que las tareas con IA evolucionen sobre esa estructura. Las clases magistrales son del docente y no se tocan.

| # | Tarea del sílabo v2 | Comp. | Pts | Cierra | Propuesta |
|---|---|---|---|---|---|
| 1 | Taller: organizador gráfico de la clase magistral 1 «Audiencia de una Acción de Protección» | CD | 10 | 05/01 | **Conserva su nombre** (tarea propia de la materia). Página donde el alumno arma el organizador de la audiencia (fases, partes, cargas, art. 14 LOGJCC) a partir de la clase magistral del docente, con rastro de decisiones y verificación de comprensión. |
| 2 | Taller: el interrogatorio al funcionario virtual sobre la clase magistral 2 | CD | 10 | 25/01 | **Conserva su nombre.** Se construye como variante del foro socrático: la IA es el funcionario que defiende su acto y el alumno lo interroga con base en la clase magistral; sale acta firmada. **Cierre aprobado: 01/02/2027** (antes, 25/01). |
| 3 | Autocontrol B1 | AA | 5 | 14/01 | Modelo 2C sobre el contenido científico B1, una pestaña por subtema 1.1 a 1.6. |
| 4 | Demanda de Acción de Protección | AA | 10 | 10/01 | Se mantiene. Nivel de IA «permitida con declaración» y se entrega con el rastro de decisiones. Una plantilla HTML guía la estructura de la demanda (art. 10 LOGJCC) sin redactarla. |
| 5 | Simulación de audiencia de AP | AP | 10 | 17/01 | Roles asignados por cédula (accionante, accionado, juez). Rúbrica publicada desde el 21/12. La demanda (4) es su insumo. |
| 6 | Autocontrol B2 | AA | 5 | **31/01** (aprobado; antes 07/02) | Modelo 2C, una pestaña por subtema 2.1 a 2.5. |
| 7 | Panel de control de legalidad (video-debate) | AA | 10 | 01/02 | Es lo más caro de corregir. **Propuesta:** debate por escrito en grupos dentro de una página con turnos y acta, o video corto de 3 minutos con una lista de cotejo cerrada. |
| 8 | Contestación a sumario administrativo | AA | 10 | 05/02 | Es el escrito que se usa en la simulación (9). |
| 9 | Simulación de audiencia de sumario | AP | 10 | 07/02 | Igual que la 5. |

**Choque de calendario.** Entre el 01/02 y el 07/02 cierran el panel, la contestación, la simulación de sumario, el autocontrol B2 y el caso Harvard, cinco entregas en una semana. Propuesta: adelantar el autocontrol B2 al 31/01, o abrir su lectura el 18/01 con cierre el 31/01. Respeta la regla de escalonar cada 7 a 8 días.

**ERP (aprobado 15/12).** Los nombres no cambian. El Taller 2 cierra el 01/02 y el autocontrol B2 el 31/01. Regla: nunca en fiestas y siempre al menos un día para calificar la última tarea antes del caso Harvard o del examen. La simulación de sumario (07/02) cierra el mismo día que el caso Harvard. El carnaval es el 08 y 09/02, así que quedan el 10 y 11/02 para calificar antes del examen del 12/02. Si el ERP no deja guardar fechas del bloque 2 más allá del 25/01, hay que esperar la ampliación del módulo.

## 4. Métricas: lo que de verdad nos dice cómo va un alumno

**Lo que ya dan los modelos:** la nota por pregunta y por tema del sílabo, si entregó y cuándo, las respuestas del foro y una ficha individual. Pero todo eso llega **solo cuando el estudiante entrega**. No hay datos mientras trabaja y no se registra cuántas veces sale de la página: `proteccion.js` difumina, pero no cuenta.

**Mejoras que propongo, en orden de costo:**

1. **Registro dentro de la constancia (costo bajo):** salidas de la página, segundos fuera, tiempo por pestaña y número de intentos. Va firmado dentro del código, así que la Mesa lo lee sin servidor y no cambia la privacidad.
2. **Tablero del paralelo en la Mesa (costo bajo):** un semáforo por estudiante con lo entregado o pendiente, el dominio por tema del sílabo (1.1 a 2.5), las salidas y el tiempo, y los temas débiles del grupo para llevarlos a la tutoría siguiente. Se exporta a Excel.
3. **Cruce con Moodle (costo bajo):** el informe de participación y el de calificaciones se sueltan en la Mesa, que ya los lee.
4. **Datos en vivo (costo medio, es decisión tuya):** que cada página envíe un evento mínimo (cédula con hash, tarea, avance) a un almacén propio, por ejemplo el Worker con KV. Daría una alerta temprana antes de que venza la tarea. Implica guardar datos de estudiantes fuera de Moodle y hay que informarlo en el aula.

## 5. Estructura propuesta del aula (repo `aula-practicas`)

```
index.html            portada: dos bloques, tareas y fechas (lee fechas.json)
fechas.json           única fuente de fechas
contenido-b1/ -b2/    contenido científico en HTML (desde los Word del periodo)
autocontrol-b1/ -b2/  autocontrol con preguntas incrustadas
foro-b1/ -b2/         foro socrático (Worker propio de la materia)
demanda-ap/           guía de la demanda con rastro de decisiones
audiencia-ap/ audiencia-sumario/   roles, rúbrica y acta
caso-harvard/         ruta del caso integrador
clase-1/ …            recursos de los guiones (ya existen los de la Clase 1)
docente/              Mesa del docente con tablero del paralelo
recursos/proteccion.js · recursos/registro.js
_fuentes/             scripts que generan todo lo anterior
```

Secciones en Moodle: Avisos · Punto de partida (sílabo, diagnóstica sin cierre duro, foro de presentación, canales, grabaciones) · Bloque 1 · Tareas B1 · Bloque 2 · Tareas B2 y caso Harvard · Recuperación.

## 6. Datos que faltan

- El número del curso de Prácticas en `evea.ome.ucacue.edu.ec`.
- Crear el repositorio público `aula-practicas` en GitHub. Pages en un repo privado exige plan de pago.
- ¿Un Worker nuevo para la materia o el de Filosofía con el origen añadido? Recomiendo uno propio, como dice el README del worker: si uno falla, el otro sigue.
