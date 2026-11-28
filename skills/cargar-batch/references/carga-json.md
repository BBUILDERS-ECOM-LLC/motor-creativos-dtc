# `carga.json` · campo por campo

Un archivo por carga. Ejemplo completo: `assets/carga.example.json`. Las rutas aceptan `~`.

## Nivel de la carga

| Campo | Obligatorio | Qué es |
|---|---|---|
| `estado` | sí | `lanzar` (launch ad) · `revisar` (listo para revision) · `idea` (idea aprobada). Los nombres reales de los estados salen de `config.clickup.estados` |
| `campana` | no | `BLACK FRIDAY`, `CYBER`… Va al nombre de la tarjeta, a la carpeta y al título de estado |
| `oferta` + `oferta_fuente` | si la pieza o el copy llevan oferta | La oferta con las palabras del usuario, y quién y cuándo la fijó (`"Thomas, 26-11"`) |
| `asignar` | no | `{"nombres": ["Nombre Apellido"], "lo_pidio": "Thomas, 26-11: «asigna a …»"}`. Sin `lo_pidio` el script marca error. Si el usuario no nombró a nadie, no pongas el campo |
| `lote` | no | `{"nombre": "BLACK FRIDAY · ESTÁTICAS · VITALY (BATCH #298–#300)"}` crea una carpeta de lote dentro de CREATIVOS; `{"folder_id": "…"}` usa una que ya existe. Sin `lote`, las carpetas de batch van directo en CREATIVOS |
| `batches` | sí | La lista de batches |

## Cada batch

| Campo | Obligatorio | Qué es |
|---|---|---|
| `numero` | sí | Entero. Sale de `numero.py`, no del ojo |
| `producto` | sí | Una clave de `config.productos` (`vitaly`, `vitaly-hombre`). De ahí salen el nombre, la PDP y el CTA por defecto |
| `awareness` | sí | `Most Aware`, `Problem → Most Aware`… |
| `titular` | sí | Lo que la pieza dice, en mayúsculas; va entre «» en el nombre de la tarjeta |
| `titular_nota` | no | Dispositivo o relación, entre paréntesis después del titular: `caja de bodega` |
| `concepto` | sí | Corto, en minúsculas normales: es el Ad Concept, el nombre de la carpeta y la base del conjunto |
| `formato` | sí | `1 ESTÁTICA 4:5`, `VIDEO 9:16 ≈1:25`, `1 VIDEO × 3 HOOKS` |
| `origen` | sí | `IMITACIÓN LYMPHORIA`, `IA · IMITACIÓN LYMPHORIA`, `IDEACIÓN PROPIA`, `UGC AGENCIA` |
| `tipo` | recomendado | La línea «Tipo» de la ficha: `imitación (swipe hecho con IA: …)`, `UGC real`, `remake del ganador propio` |
| `plataforma` | no | Por defecto `Meta`. `Meta feed` para estáticas 4:5 |
| `piezas` | sí, salvo `idea` | Lista de `{"archivo", "nombre", "aspecto"?, "codigo"?, "version"?}`. `nombre` es el corto que va en el archivo (`Post-its`). `aspecto` (`4:5`, `9:16`, `1:1`, `16:9`): si no va, se deduce de las medidas. `codigo`: por defecto `E1…` para estáticas y `V1…` para videos cuando hay más de uno. `version`: 1 |
| `referencias` | en imitaciones | Lista de `{"archivo" \| "drive_id", "marca", "ad_id", "nota"?}`. `archivo` es local y se sube; `drive_id` es un archivo que ya está en Drive (se copia a la carpeta si no vive ahí). Un `url` solo no basta |
| `extras` | no | Links que ya existen y deben ir en el bloque Drive: `[{"etiqueta": "Brief (Doc)", "url": "https://docs.google.com/…"}]` |
| `carpeta_drive_id` | no | Si el batch ya tiene carpeta, su ID |
| `packshot` | no | `false` para no copiar el packshot |
| `ficha` | sí | `angulo`, `hipotesis`, `avatar` (obligatorios) · `sub_avatar`, `deseo_masivo`, `valence`, `emociones`, `tipo_de_ad` (el molde los lleva; si faltan, avisa) |
| `texto_en_pieza` | estáticas | Los textos de la imagen, entre «» y separados por ` · ` |
| `guion` | videos | Resumen por beats o los hooks: `Hook A «…» · Hook B «…» · cuerpo: … · cierre: …` |
| `que_cambio` | imitaciones | Qué se tradujo, se sacó o se reemplazó respecto del original |
| `relacion` | no | `hermano del #282 (misma plantilla, con plazo en vez de escasez)` |
| `ojo` | no | Lista de avisos para quien lanza |
| `destino` | sí, salvo `idea` | `{"tipo": "PDP" \| "advertorial" \| …, "url"?, "cta"?, "fuente", "nota"?}`. Sin `url` se usa la PDP del producto. `fuente` es obligatorio: quién lo decidió, o `propuesta: confirma X` |
| `conjunto` | recomendado | Lo que va después de la barra en el nombre del conjunto: `Black Friday · Los post-its (estática)`. Por defecto: campaña + concepto |
| `copy` | sí en `lanzar` | `{"textos": ["…", "…"], "titulos": ["…", "…"], "descripcion"?, "fuente"}`. Los saltos de párrafo van como `\n\n` |
| `archivos_extra` | no | Dónde viven los fuentes: ``prompts de generación en el repo `casos/…` `` |
| `list_id` | no | Otra lista de ClickUp para este batch (otra marca); por defecto la de la config |

## Lo que escriben los scripts

En `<caso>/BATCH_N/`: `entrega/` (piezas con su nombre final), `referencias/`, `manifest.json` (medidas, peso, avisos), `drive_ids.json` (IDs de carpeta y archivos), `tarjeta.md`, `tarjeta.json`. Con la variable `CB_CASO_DIR` esos `BATCH_N/` se escriben en otra carpeta (ensayos y pruebas).
