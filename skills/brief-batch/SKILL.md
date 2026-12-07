---
name: brief-batch
description: Arma el brief de producción de un BATCH de video (Vitaly / BBuilders) exactamente como lo hace Thomas y con su mismo sistema, en cualquiera de sus tres tipos — imitación 1:1 regenerada con VO (hablada o en rima), ad cantado con letra para Suno, o UGC con creadores de agencia —. Corre el pipeline (transcripción Whisper, detección de cortes, lista de tomas, contact sheet, frames), escribe el brief con el formato estándar de la casa, lo sube a Drive como Google Doc + Google Sheet dentro de la carpeta del batch y deja las tarjetas madre e hija de ClickUp en «brief creativo» con los 3 links obligatorios. Úsala siempre que el usuario pegue un link de tarjeta de ClickUp (app.clickup.com/t/…) de un batch y pida "el brief", "hazme el brief", "vamos con este", "necesito los briefs de…", "vamos a hacer batches", o pida corregir un brief ya subido ("que rime", "acórtalo a 6 minutos", "reencuádralo como ranking", "en primera persona", "pasa el batch a X"), aunque no diga la palabra brief ni skill.
---

# /brief-batch — El brief de producción de un BATCH, tal cual lo hace Thomas

Un batch es una tarjeta madre de ClickUp (+ su hija V1) con una **referencia** (el ad de un competidor o uno propio) y una **carpeta en Drive**. El brief es lo que el editor o la creadora reciben para producir el video: un Google Doc con el formato de la casa, una lista de tomas en Google Sheet (cuando es imitación), las referencias con link, y la tarjeta actualizada. Esta skill reproduce el sistema completo; **no improvises la estructura**: el editor ya conoce este formato y cada pieza que falta le cuesta una vuelta.

La lectura obligatoria antes del primer brief: `references/reglas-vitaly.md` (producto, ritual, hierbas, oferta, compliance, léxico) y `references/errores-conocidos.md` (lo que Thomas ya corrigió: no repetirlo).

## 0 · Qué tipo de brief es

| Señal en la tarjeta / referencia | Tipo | Formato | Referencia |
|---|---|---|---|
| "IMITACIÓN" + ad de competidor (Lymphoria u otro) de hasta ~3 min con VO | **Imitación 1:1 con VO** (hablada; en rima si Thomas lo pide o si los hermanos del lote van en rima) | `assets/plantilla_brief_imitacion_vo.md` | `references/formato-brief-imitacion.md` |
| Storytelling 3D / IA largo (≥ 4 min, narración en primera persona, VSL) | **Ad cantado** (canción-narración: letra para Suno + brief; regla de la casa para los storytelling largos de Vitaly) | `assets/plantilla_brief_cantado.md` + `assets/plantilla_letra_suno.md` | `references/formato-brief-cantado.md` |
| "UGC AGENCIA", creador real, "1 video × 3 hooks" | **Brief UGC** (plantilla de la agencia: un video, 3 hooks, cuerpo universal completo) | `assets/plantilla_brief_ugc.md` | `references/formato-brief-ugc.md` |

Si dudas entre VO y cantado, mira la duración y el tono: una VO de 2 minutos en segunda persona es VO; un relato de 6–9 minutos con drama personal es cantado. Si Thomas ya decidió ("vamos con canción", "que rime", "a 6 minutos"), eso manda.

## 1 · Antes de empezar (una vez por máquina)

Lee `README.md` de esta carpeta: `config.local.json` (rutas, IDs de Drive/ClickUp, packshot), service account de Google, `ffmpeg`, el venv de `faster-whisper`, el MCP de ClickUp y las llaves en `~/research_secrets.env`. Si falta algo, dilo antes de prometer el brief: sin service account no hay Doc ni Sheet, sin ffmpeg no hay lista de tomas.

## 2 · Leer la tarjeta y la carpeta

1. `clickup_get_task` con `include: ["description","subtasks","attachments"]` sobre la madre. Anota: número de batch, tipo, ad ID de la referencia, carpeta Drive, Pegasus, **lo que Thomas ya decidió en la descripción** (nombres, sustituciones, "se mantiene X"), y la hija V1 (si no existe, no la crees sin preguntar; deja los links en la madre y avísalo).
2. Lista la carpeta de Drive (service account): el mp4 de referencia (`ad-facebook_<id>-media.mp4` o ya renombrado `ref_V1_…`) y `analisis_pegasus_BATCH_N.md`. Guarda sus IDs: van al brief como links.
3. Localmente, `casos/<caso>/BATCH_N/referencias/` debe tener el mp4 **real** (no symlink a Downloads: Drive y el brief necesitan un archivo). `scripts/pipeline.sh` lo copia solo desde `~/Downloads` si encuentra el ad ID.
4. Si la tarjeta o la carpeta no existen (batch nuevo desde un link de TrendTrack/GetHookd): busca el número más alto **en la lista de ClickUp** (Thomas también crea batches), crea la carpeta con `scripts/prep_batch.py` (sube el mp4 y corre Pegasus con `assets/pegasus_prompt_imitacion.txt`) y pide a Thomas crear la tarjeta o créala con `clickup_create_task` en «idea aprobada» solo si él lo pidió.

Lee `analisis_pegasus_BATCH_N.md` completo: transcript, texto en pantalla, product shots, escenas. **Confía en el transcript y el texto en pantalla; desconfía de la tabla de product shots y de la segmentación** (Pegasus inventa "planos continuos" y corta en bloques mecánicos de 2 s). La verdad visual sale del pipeline.

## 3 · Pipeline técnico (imitaciones y cantados)

```bash
S=<scratch>  # p. ej. el scratchpad de la sesión; el script crea $S/b<N>
bash scripts/pipeline.sh <N> <adID> <paso_del_contact_sheet_en_s>   # 1 s para ≤ 3 min, 3–4 s para 6–13 min
```

Deja en `$S/b<N>/`: `tx.txt` + `tx.json` (Whisper large-v3 con palabras y timecodes; detecta idioma solo), `shots.txt` (cortes de escena, fusionados < 0,4 s), `fr/mid_NNN.jpg` (frame medio por toma), `shots_part*.jpg` (grilla rotulada `#n t dur`), `sheet_part*.jpg` (contact sheet con timecode). **Mira las grillas y el sheet con Read antes de escribir una sola línea de specs**: ahí ves los estados del personaje, dónde está el frasco, el gotero en la boca, las plantas, las pantallas con texto, los cambios de paleta. El error clásico es copiar specs de otro brief (un cambio de paleta frío→cálido que el original no tiene).

Cuando el detector funde dos tomas (p. ej. un plano que cambia de set a mitad), inserta cortes con `python3 scripts/recut.py $S/b<N> <t1> <t2> …` (regenera frames y grillas). Ojo con la última toma: si dura < 0,3 s, fúndela antes (edita `shots.txt`).

Whisper pierde frases bajo música: la transcripción que se sube lleva Whisper + el texto del Pegasus al final (el pipeline no lo hace; se arma con un `cat` al escribir `transcripcion_original.txt`). El audio en español neutro (ads ya doblados) también se transcribe, pero **nunca se reutiliza**: la VO siempre es nueva, chilena.

## 4 · Decidir la adaptación

Con las grillas y el Pegasus a la vista, define por escrito (van al brief como **"Decisiones de adaptación (propuestas; las confirma Thomas)"**):

- **Personaje(s):** quién se queda y quién pasa a chileno/a; **una sola cara por personaje en todos sus estados** (los originales a veces cambian de modelo entre el antes y el después).
- **Frasco:** todas las apariciones de la botella del competidor → frasco del packshot oficial; nunca texto inventado en la etiqueta.
- **Ritual:** todo gotero a la boca / bajo la lengua → **toma nueva con el vaso de agua tibia** (`reglas-vitaly.md`); las tomas que ya muestran un vaso se quedan.
- **Hierbas:** las del competidor → las 4 de la casa con el mapeo fijo, en el orden en que aparecen los insertos; cambian de planta, no de encuadre.
- **Cifras, oferta, escasez, avales, fármacos, médicos, pantallas con texto, logos, unidades (libras → kilos), lugares y nombres** según `reglas-vitaly.md`.
- **Qué se mantiene literal** (los stakes del original: la deuda emocional concreta; se listan en el brief para que el editor y Thomas vean que no se perdieron).
- **Qué dijo la tarjeta** (si pide mantener algo que choca con una regla de la casa, p. ej. "Ozempic se mantiene": aplica la regla y deja la alternativa a un clic, marcándola como decisión de Thomas).

Todo esto son **propuestas**: nunca escribas que Thomas confirmó algo que no confirmó, nunca asignes la tarjeta, nunca pidas "OK de gasto" ni ofrezcas generar nada: la producción entera es del editor.

## 5 · Escribir

1. **`spec.json`** (`references/pipeline-tecnico.md` tiene el esquema): beats por índice o por tiempo, tomas con frasco, tomas de ritual, insertos de hierbas y "extras" (pantallas, cajas, uniformes, monedas), frames del storyboard (8) y de la grilla de tomas que cambian. Luego `python3 scripts/build_batch.py $S/b<N> <repo>/casos/<caso>/BATCH_N spec.json` → `lista_de_tomas.csv`, `frames/storyboard.jpg`, `frames/tomas_a_regenerar.jpg` y el conteo real de tomas por beat (ese conteo va a la tabla de estructura: nunca lo inventes).
2. **El brief** desde la plantilla del tipo. Secciones en este orden y con estos nombres (`formato-brief-imitacion.md` explica cada una): títulos → **Ficha del batch** (tabla de 2 columnas) → **Documentos base** (viñetas, un documento por línea, con link) → **Decisiones de adaptación** → HOOK → LOGLINE → STORYBOARD → FORMATO Y SPECS → ESTRUCTURA NARRATIVA (+ "Tomas que cambian de contenido") → ANCLAS → VO + SUBTÍTULOS (o LETRA + mapa verso → beat) → PROMPTS (Camino A / Camino B + K01…Kn) → NOTAS → pie. Los links a documentos van como placeholders `{{SHEET}} {{REF}} {{TX}} {{PEGASUS}} {{CS}} {{PACKSHOT}}` (`{{LETRA}}` en cantados): `upload_batch.py` los reemplaza por las URLs reales.
3. **Cantado:** primero la letra con `scripts/letra_build.py` (`formato-brief-cantado.md`: canción de verdad, AABB, coro UNA sola vez al final (regla de Thomas 08-11), stakes literales, ≈ 155 palabras cantadas por minuto; el largo lo fija Thomas) y después el brief con el mapa verso → beat.
4. **UGC:** no hay pipeline de tomas; se lee la referencia (Pegasus o el video), se escribe la plantilla UGC completa (cuerpo universal sin corchetes, cierre reencuadrado de la casa) y se sube solo el Doc.
5. `python3 scripts/check_brief.py <BATCH_N>/brief_*.md` antes de subir: avisa de placeholders sin reemplazar, secciones que faltan, palabras prohibidas ("bajo la lengua", "70 %", "Vitali", "ISP", "Lymphoria" fuera de la ficha), garantía distinta de 45 días, filename sin el patrón.

## 6 · Subir a Drive

`python3 scripts/upload_batch.py <config_del_batch.json>` (ejemplo en `assets/upload.example.json`): copia el packshot a la carpeta, sube storyboard, grilla, contact sheet y transcripción, crea el **Sheet** de tomas con validaciones (Camino / Estado), reemplaza los placeholders, convierte el md a HTML con imágenes en base64 y crea el **Doc** del brief (y el de la letra), renombra el mp4 a `ref_V1_<competidor>_<adID>.mp4`, renombra la carpeta y escribe `drive_ids.json`. Es reanudable: si Drive devuelve un 500, vuelve a correrlo. Verifica en la salida `imgs: 2` y los links contados. Si la Docs API está habilitada en el proyecto de la service account, `scripts/chips.py <docId>` convierte los links en chips; si no, los links en md ya se ven como chips al subir el HTML.

## 7 · ClickUp

`clickup_update_task` sobre la madre: nombre con el patrón de la casa, **descripción completa** con el bloque `### Drive` (carpeta · brief Doc · lista de tomas · referencia con contact sheet y transcripción · Pegasus · packshot), Producto/Awareness/Formato/Plataforma/Tipo, Concepto adaptado, Hipótesis y Avatar (conserva los de Thomas), **Decisiones propuestas (Thomas confirma)**, **Pendientes de Thomas**, Entrega (filename), Valencia, Archivos; estado `brief creativo`; y al final el bloque del checklist del editor (`assets/bloque_checklist_editor.md`, con el filename en `{{ARCHIVO}}`). La hija: nombre `V1 · BATCH #N · <nombre> · <formato> · imitación 1:1 regenerada · ≈<duración>`, descripción corta con los 3 links, estado `brief creativo`. Plantillas en `references/tarjetas-clickup.md`. Nunca cambies asignados.

## 8 · Memoria y reporte

Guarda una memoria de proyecto por batch o por lote (IDs de Doc/Sheet/carpeta/tarjetas, decisiones propuestas, pendientes) y una línea en el índice. El reporte final a Thomas: por batch, una línea con tipo, duración, links a brief/letra/tomas y las decisiones que necesitan su OK; al final, la lista corta de decisiones suyas (OK letra/largo, destino, asignar, cifras reales, avatar chileno). Sin preguntas bloqueantes: se entrega todo y él decide.

## 9 · Correcciones sobre un brief ya subido

Los Docs se **reemplazan en el mismo link** (`python3 scripts/update_doc.py <BATCH_N> brief|letra [--name "… · v2"]`): nunca un Doc nuevo, porque la tarjeta ya apunta ahí. Guarda la versión anterior en el repo (`*_v1_respaldo.md`), actualiza la tarjeta (nombre, concepto, duración) y la memoria. Pedidos típicos y cómo se resuelven:

- **"Que rime"** → la tabla de VO en versos pareados AABB por beat, hablada (no cantada); la rima puede quedar abierta entre beats contiguos; la barra `/` marca el cambio de verso. Timecodes y anclas no cambian.
- **"Acórtalo a N minutos"** (cantado) → letra v2 de ≈ N × 155 palabras cantadas (las etiquetas `[Verse]` no cuentan): comprime, no amputes los stakes; deja escrito qué salió; actualiza ficha, decisiones, mapa verso → beat, notas y la tarjeta; marca en el brief que las tomas que no entran se ponen "Fuera" en la lista.
- **"Reencuádralo como ranking / en primera persona / sin la mamá"** (UGC) → reescribe la plantilla completa manteniendo el cierre de la casa; los formatos UGC no exigen una segunda persona grabando.
- **"Pásalo a la lista de X"** → `clickup_move_task` (la hija viaja con la madre); avisa si la numeración o la carpeta de Drive quedan con el nombre viejo.

## Reglas transversales (las que más se rompen)

- Producto **Vitaly** a secas (la marca registrada es VITALY CORE; en guion no). "Vitáli" solo en letras para Suno; "VITALY" en pantalla, nunca "Vitali".
- Ritual: **20 gotas en un vaso de agua tibia, mañana y noche**. Nunca bajo la lengua, nunca "15 minutos", nunca "dos gotas".
- Oferta: **compras 1 llevas 2 + envío gratis + 45 días de garantía** (en UGC de agencia: "1+1 gratis en el sitio web, llegan en 24 horas", sin garantía). Sin precio, sin "70 % off", sin escasez, sin cifras de reseñas inventadas, sin registro ISP ni laboratorio, sin médico que avale, sin fármacos por nombre.
- Nadie toma alcohol ni fuma ni consume en cámara más allá de lo que ya muestra el original con la copa en la mesa; el vino puede verse, no beberse.
- Chileno con tuteo, sin voseo, sin garabatos fuertes; nada en inglés en los entregables salvo los prompts.
- Filename: `Batch#N - nombre - v1.mp4` (v2, v3… por corrección); canciones `Batch#N - Canción <título> - v1.wav`.
- Cada referencia o documento base va con su **link de Drive**, nunca solo el nombre. Las tarjetas no están listas sin los 3 links.
- Toda la producción la hace el editor: el brief da dirección (resultado exigido, caminos, prompts), no modelos obligatorios ni pruebas ni gasto.
