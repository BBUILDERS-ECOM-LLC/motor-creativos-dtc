# Pipeline técnico · de la referencia a la lista de tomas

Todo corre en local con `ffmpeg`, Python 3 (Pillow) y `faster-whisper`; los scripts viven en `scripts/` y leen `config.local.json` vía `bbconfig.py`.

## 1. `pipeline.sh <N> <adID> <paso>`
- Busca `casos/<caso>/BATCH_N/referencias/ref_V1_<competidor>_<adID>.mp4`; si es un symlink lo aparta y copia el mp4 real desde `~/Downloads/*<adID>*.mp4`; si no existe, aborta (`NO REF`). Copia a `$S/b<N>/ref.mp4`.
- `ffprobe` (duración/resolución) → `audio.wav` 16 kHz → **Whisper large-v3 int8** con VAD y timestamps por palabra (`tx.txt` legible, `tx.json` con palabras; detecta el idioma solo; el modelo se cachea en `~/.cache/huggingface`) → detección de escenas (`select='gt(scene,0.12)'`, cortes fusionados < 0,4 s) → `shots.txt` → frames medios `fr/mid_NNN.jpg` → `shots_part*.jpg` (grilla rotulada `#n m:ss.s dur`, 10 columnas) → `sheet.jpg` (un frame cada `<paso>` s con timecode, `tile=10xN`) partido en `sheet_part*.jpg`.
- Paso del sheet: 1 s para ads de hasta 3 min; 3–4 s para 6–13 min. Mira **todas** las partes con Read.
- Dura entre 1 y 15 min según el largo (Whisper en CPU). Corre en segundo plano y espera con `until grep -q "done <N>" …; do sleep 15; done`; nunca `sleep` largos en primer plano.
- Si la última toma dura < 0,3 s, `ffmpeg` no saca el frame y el script cae en la grilla: edita `shots.txt` (fúndela con la anterior) y corre `recut.py` sin cortes para regenerar.

## 2. `recut.py <scratch/bN> t1 t2 …`
Inserta cortes manuales (segundos) donde el detector fundió dos planos (cambios de set sin corte duro, planos largos con dos acciones), regenera `fr/` y las grillas. Revisa con un strip de frames (`ffmpeg -ss t -t 2.5 -vf fps=4,…,tile=10x1`) antes de decidir el punto exacto.

## 3. `spec.json` → `build_batch.py <scratch/bN> <BATCH_N> spec.json`
Claves (índices de toma 1-based, o tiempos en segundos con el sufijo `_ranges`/`_times`):
- `beats`: `[["H1",1,3],["P1",4,10],…]` **o** `beats_by_time`: `[["B01",0,15],…]` (el último límite ≥ duración).
- `bottle` / `bottle_ranges`: tomas con la botella del competidor (→ Keyframe, nota "Botella X → frasco VITALY…").
- `ritual` / `ritual_ranges`: gotero a la boca (→ "Toma nueva", nota del vaso).
- `herbs`: `{"13":"Raíces de stillingia → raíz de JENGIBRE…"}` (→ Keyframe, nota propia).
- `extra` / `extra_ranges`: `[[s,e,"nota"]]` para pantallas, cajas, uniformes, monedas, avales, "ya es correcto" (prioridad: ritual > herbs > extra > bottle).
- `notes`: `{"default": "Igual · …", "bottle": "…", "ritual": "…"}`.
- `storyboard` / `storyboard_times`: 8 `[idx|t, "CÓDIGO · m:ss"]` que cubran todos los actos.
- `grid` / `grid_times`: las tomas que cambian de contenido (lo que se muestra en la segunda imagen).
Salida: `lista_de_tomas.csv` (#, Beat, Entrada, Salida, Dur (s), Frasco, Camino (sugerido), Estado, Qué cambia), `frames/storyboard.jpg`, `frames/tomas_a_regenerar.jpg`, y en consola el conteo por beat (va a la tabla de estructura tal cual). Ejemplo completo: `assets/spec.example.json`.

## 4. Archivos del batch en el repo (`casos/<caso>/BATCH_N/`)
`brief_produccion.md` (+ `.html` generado) · `letra_suno_v1.md` (cantados) · `lista_de_tomas.csv` · `transcripcion_original.txt` (Whisper + "--- Texto completo (Pegasus 1.5) ---" + el transcript del Pegasus) · `frames/` · `referencias/` (mp4 real, `contact_sheet_<paso>s.jpg`, packshot) · `analisis_pegasus.md` · `drive_ids.json`. Las versiones anteriores de un Doc se guardan como `*_v1_respaldo.md`.

## 5. `upload_batch.py <upload.json>`
JSON: `batch`, `dir` (absoluto), `folder`, `ref` (ID del mp4 en Drive), `ref_name` (`ref_V1_<competidor>_<adID>.mp4`), `pegasus`, `sung` (true/false), `letra_name`, `sheet_name`, `brief_name`, `folder_name`, `cs_file`, `cs_name`. Hace: packshot (copia server-side desde `drive.packshot_file_id` si no está), storyboard, grilla, contact sheet, transcripción, letra Doc (si `sung`), Sheet con validaciones (Camino: Re-render / Keyframe → i2v / Toma nueva; Estado: Pendiente / Generada / Aprobada / Rehacer [/ Fuera (no entra en la canción)]), reemplazo de placeholders, brief Doc (HTML con imágenes base64), renombre del mp4 y de la carpeta, `drive_ids.json`, y verificación (`imgs`, `links`). Reanudable: busca por nombre antes de crear. Ejemplo: `assets/upload.example.json`.

## 6. `update_doc.py <BATCH_N> brief|letra [--name "nuevo nombre"]`
Reconvierte el md y reemplaza el contenido del Doc existente (mismo link). Úsalo para toda corrección.

## 7. `check_brief.py <brief.md>`
Lint: placeholders `{{…}}`, secciones obligatorias, palabras prohibidas, garantía ≠ 45 días, filename sin patrón, "Vitali", "Lymphoria" fuera de la ficha/decisiones. Corrígelo todo antes de subir; si algo es intencional (p. ej. citar el claim del original en una decisión), está bien que avise.

## 8. `prep_batch.py` (batch sin carpeta)
`--num N --adid <id> --ref <mp4> [--competidor lymphoria] [--pegasus]`: crea `BATCH #N · DRENAJE LINFÁTICO | IMITACIÓN (referencia pendiente de análisis)` bajo CREATIVOS, sube el mp4, corre Pegasus 1.5 con `assets/pegasus_prompt_imitacion.txt` (≤ 30 MB en base64; si pesa más, comprime a 720×1280 antes: Pegasus rechaza ancho < 360 px) y sube `analisis_pegasus_BATCH_N.md`; escribe `drive_ids.json` con `folder`, `ref`, `pegasus`. Pide OK de gasto si son varios videos (~$0.06/min).

## 9. Chips (opcional)
`chips.py <docId>`: convierte los hyperlinks a Drive/Docs/Sheets en chips (Docs API: deleteContentRange + insertRichLink). Requiere la **Docs API habilitada** en el proyecto GCP de la service account; si está apagada (403), los links en md ya se ven como chips al subir el HTML, así que no bloquea.
