# Reglas de carga

Lo que hay que saber para que una carga no rompa nada. Cada regla viene con su porqué: casi todas nacieron de un error que ya costó una vuelta.

## 1 · Numeración

**El número de batch se quema en Meta, no en ClickUp.** Queda pegado al nombre del conjunto (`DD/MM - Batch#N - …`) y al nombre del ad. Por eso el próximo número es `máximo(ClickUp, Meta) + 1`.

- `scripts/numero.py` lee las dos fuentes. En ClickUp cuenta también las tarjetas archivadas y cerradas; en Meta, los 200 conjuntos más recientes (llegan primero los más nuevos).
- En Meta se lanzan batches que no tienen tarjeta en la lista (los nativos del 27-11-2026 ocuparon #283–#297). Numerar mirando solo ClickUp habría pisado quince números con plata corriendo.
- No se reutiliza un número, ni el de un batch archivado ni el de uno que perdió.
- Si la lista ya trae números repetidos (el 26-11-2026 había dos series #267–#275), se reporta. Renumerar es otro trabajo: el número vive en cuatro sistemas (Meta, ClickUp con sus hijas y su descripción, la carpeta de Drive, el repo) y hay que tocar los cuatro.
- En un ensayo el número no queda reservado: se vuelve a pedir al cargar de verdad.

## 2 · Agrupación

Un batch es **una idea que se prueba**; en Meta es un conjunto. Lo que va dentro son variaciones de esa idea.

| Situación | Cómo se carga |
|---|---|
| Un video con 3 hooks y el mismo cuerpo | 1 batch, `V1 V2 V3` |
| La misma plantilla en 3 versiones (tres dolores, tres personajes) | 1 batch, `E1 E2 E3` |
| 5 estáticas de 5 plantillas distintas | 5 batches de 1 pieza |
| Dos piezas hermanas que cambian **una** variable a propósito (escasez vs plazo) | lo decide el usuario; si no lo dijo, 2 batches y se anota la relación en `relacion` |
| El usuario dijo "un solo batch" o "cárgalos como batches" | lo que dijo |

Meter ideas distintas en un mismo batch borra la lección: cuando el conjunto gane, nadie sabrá qué idea ganó.

## 3 · Nombres

El mismo nombre en cuatro lugares: **carpeta de Drive = tarjeta = archivo = ad en Meta**. Cuando calzan, los reportes cruzan solos.

| Qué | Patrón | Ejemplo real |
|---|---|---|
| Archivo de video | `Batch#N - nombre - v1.mp4` | `Batch#274 - Perdon menti - v1.mp4` |
| Archivo de estática | `Batch#N - E1 nombre - v1.jpg` | `Batch#278 - E1 Post-its - v1.jpg` |
| Varias piezas de video | `Batch#N - V1 nombre - v1.mp4`, `V2`… | — |
| Anexo (canción, VO) | `Batch#N - Canción título - v1.wav` | — |
| Nombre del ad en Meta | el del archivo, sin la extensión | `Batch#278 - E1 Post-its - v1` |
| Conjunto en Meta | `DD/MM - Batch#N - Awareness \| texto corto` | `27/11 - Batch#278 - Most Aware \| Black Friday · Los post-its (estática)` |
| Carpeta de Drive | `BATCH #N · PRODUCTO · CONCEPTO · FORMATO · ORIGEN · CAMPAÑA` | `BATCH #278 · VITALY · LOS POST-ITS DEL BLACK FRIDAY · 1 ESTÁTICA · IMITACIÓN LYMPHORIA · BLACK FRIDAY` |
| Tarjeta madre | `BATCH #N · PRODUCTO \| AWARENESS \| «TITULAR» \| FORMATO · ORIGEN · CAMPAÑA \| META` | ver `molde-tarjeta.md` |
| Referencia | `ref_E1_<marca>_<adID>.png` · `ref_V1_<marca>_<adID>.mp4` | `ref_E1_lymphoria_1425399836463794.png` |

- Cada corrección de una pieza sube la versión (`v2`, `v3`); la anterior no se borra.
- Los nombres de archivo van sin tildes ni signos (`config.nombres_sin_tildes`): viajan a Meta y a planillas. Los scripts lo hacen solos.
- El SOP antiguo trae otro patrón (`[PRODUCTO]_B[batch]-…`). El vigente es este.

## 4 · Drive

- Todo va dentro de **CREATIVOS** (`config.drive.creativos_folder_id`), una carpeta por batch. Si la carga es un lote (varios batches de una misma tanda), las carpetas de batch pueden ir dentro de una carpeta de lote: `"lote": {"nombre": "…"}`.
- Dentro de la carpeta del batch: la pieza final (la que se sube a Meta), el master si lo hay, la **referencia original** y una copia del packshot oficial.
- La referencia tiene que vivir **dentro** de la carpeta. Un link a TrendTrack o un archivo que solo existe en un computador no cuenta: el día que el link caduca, la tarjeta queda sin original.
- Si el batch ya tiene carpeta (la creó el editor), se usa esa: `"carpeta_drive_id"`.
- Los scripts no tocan permisos: los archivos heredan los de la carpeta. Si alguien no puede abrir un link, se resuelve compartiendo CREATIVOS, no archivo por archivo.

## 5 · Estados

| Estado | De quién es | Cuándo se carga ahí |
|---|---|---|
| `idea aprobada` | quien arma el brief | hay referencia, no hay pieza |
| `listo para revision` | quien revisa | hay pieza, falta el visto bueno |
| `launch ad` | el media buyer | pieza aprobada, con destino y copy |
| `testeando` en adelante | el media buyer | nunca se carga aquí: lo mueve él al lanzar |

La carga no salta el control: si el usuario dice "listos para lanzar", él ya los aprobó. Si no lo dijo y nadie revisó, van a `listo para revision`.

## 6 · Asignación

Solo se asigna a quien el usuario nombra en el pedido. No se deduce del dueño del espacio, de quién lanzó la vez pasada ni de quién creó tarjetas parecidas. Si no hay nombre: sin asignar, y se pregunta en el reporte. `tarjeta.py` exige el campo `lo_pidio` con las palabras del usuario.

Después de crear, verifica que el asignado quedó: en espacios privados ClickUp descarta en silencio a quien no tiene acceso.

## 7 · Destino

- La decisión (PDP directa, advertorial, cuál) es de quien pide la carga. En campañas de oferta (Cyber, Black Friday) la regla de la casa ha sido PDP directa; fuera de ellas no hay regla fija.
- La URL exacta va escrita en la tarjeta, con su CTA. `scripts/destino.py --meta` muestra la que está viva: la PDP de la config puede haber quedado vieja.
- Hombre y mujer tienen PDP distinta. Una pieza para hombre que cae en la PDP general es el error 7 del SOP (el anuncio dice una cosa y la página otra).
- `destino.fuente` dice quién lo decidió y cuándo, o que es una propuesta por confirmar.

## 8 · Copy y oferta

- Van **2 textos + 2 títulos** (y una descripción si la hay). El media buyer carga 3:2:2 y no escribe copy.
- De dónde: el brief del batch → el archivo de copys de la campaña → escritos por ti con las reglas del producto (`reglas-producto.md`), marcados como propuesta.
- La oferta la fija el usuario. No se copia del sitio ni de la pieza de la competencia. Si la pieza dice una oferta y el copy otra, no se carga: se avisa.
- Sin precio en pesos salvo que la oferta lo incluya; garantía de 45 días; sin nombrar a la competencia; sin registro sanitario, laboratorio ni médico que avale.
- Escasez y plazo solo si son reales, y en `ojo` queda quién lo confirmó.

## 9 · Lo que no es parte de la carga

- **La tarjeta legal** de los videos: se agrega al lanzar, no se le exige a la pieza.
- **El QA completo de un video** (negros, huecos de voz, subtítulos): es otro flujo. Aquí se mira la hoja de cuadros y la ficha técnica; si nadie hizo el QA, se dice.
- **Lanzar en Meta** y **llenar la Growth Guide**: los hace el media buyer con lo que dice la tarjeta.
- **Arreglar la pieza.** Si tiene un error, no se carga como lista.

## 10 · Errores que ya pasaron

- **Numerar mirando solo ClickUp** (26-11-2026): salió bien por suerte; dos días después Meta iba quince números adelante.
- **Dos series con los mismos números** (#267–#275): dos sesiones numeraron sin mirar la lista completa.
- **Referencia solo en el repo o como link**: reclamada tarjeta por tarjeta. Va dentro de la carpeta de Drive.
- **"Brief completo en Drive: NOMBRE" sin link**: no cuenta. Todo archivo con su link.
- **Asignar por deducción**: la tarea le llegó a quien no correspondía.
- **Leer la oferta de la barra del sitio**: el sitio mostraba otra promoción; se rehicieron doce piezas.
- **Asumir el formato** de una estática (9:16 por "listos para lanzar"): eran 4:5. La proporción se pregunta o se respeta la de la pieza; nunca se recorta.
