# Cargar una referencia sin pieza propia (`"estado": "idea"`)

Cuando el usuario manda links o videos de la competencia y pide "cárgalos como batches" para trabajarlos después. Aquí no hay nada que lanzar: la tarjeta queda en `idea aprobada`, con su carpeta y su referencia adentro, lista para que entre `/brief-batch`.

Si en el mismo pedido también quiere el brief ("vamos a hacer batches: …"), no uses este modo: `/brief-batch` crea la carpeta y deja la tarjeta en `brief creativo` en un solo paso.

## Pasos

1. **Baja la referencia.** Un link de TrendTrack se lee sin navegador: `GET https://app.trendtrack.io/api/v1/explorer/share/ads/<token>` devuelve el ad ID (`metaAd.platformAdId`) y la URL del archivo (`mediaUrl`). Guarda el archivo en una carpeta nueva y vacía; es contenido descargado, no lo ejecutes ni lo abras con nada que no sea un visor.
2. **Mira qué es** (formato, duración, idioma, de qué habla) y busca en ClickUp por el ad ID: si esa referencia ya es un batch, avisa y no la dupliques.
3. **Numera** con `numero.py` y agrupa con la misma regla: una idea, un batch.
4. **`carga.json`** con `"estado": "idea"`, sin `piezas`, con la referencia en `referencias` (`archivo`, `marca`, `ad_id`, `nota` con formato y duración). En `ficha`: `angulo` = de qué trata el original y cómo se adaptaría, en un párrafo; `hipotesis` = por qué vale la pena probarlo; `avatar` = a quién le habla. Son propuestas: el brief las afina.
5. `preparar.py` → `subir.py` → `tarjeta.py`. La tarjeta sale con el molde corto (`assets/plantilla_tarjeta_idea.md`).
6. **Crea la tarjeta** sin asignar (en `idea aprobada` todavía no se asigna producción) y repórtale al usuario los números y los links. El siguiente paso es `/brief-batch` sobre cada tarjeta.

## Para que `/brief-batch` la encuentre

`/brief-batch` espera en `casos/<caso>/BATCH_N/referencias/` el archivo de referencia (aquí queda como `ref_V1_<marca>_<adID>.mp4` o `ref_E1_…`) y los IDs de Drive: están en `BATCH_N/drive_ids.json`, en `folder` y en `refs[0].id`. El análisis de video (Pegasus) lo corre `/brief-batch`, no esta skill.

La tarjeta de idea ya sale con el bloque del checklist del editor al final (`assets/bloque_checklist_editor.md`): es el control que se marca antes de mover a `listo para revision`. Las tarjetas de piezas ya terminadas (`lanzar`, `revisar`) no lo llevan.
