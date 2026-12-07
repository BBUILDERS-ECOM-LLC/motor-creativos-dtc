---
name: cargar-batch
description: "Carga piezas creativas a ClickUp como BATCHES con el sistema de la casa (Vitaly / BBuilders): busca el próximo número libre mirando ClickUp y Meta, deja cada pieza con el nombre y tamaño correctos, arma una carpeta de Drive por batch (final, master, referencia, packshot) y crea la tarjeta madre con el molde completo (ficha, destino y CTA, nombre exacto del ad y del conjunto, 2 textos + 2 títulos) en «launch ad», lista para que el media buyer la lance sin inventar nada. También carga referencias nuevas en «idea aprobada» para que después entre /brief-batch. Úsala siempre que el usuario pida \"cárgalos como batches\", \"carga este video / estas estáticas a ClickUp\", \"déjalos listos para lanzar\", \"súbelos a ClickUp y asigna a X\", \"carga estos links como batches\", o entregue piezas terminadas que aún no tienen tarjeta, aunque no diga batch ni skill. No es para escribir briefs (/brief-batch), registrar resultados (/ad-iteration) ni lanzar en Meta."
---

# /cargar-batch — de la pieza terminada a la tarjeta lista para lanzar

Cargar un batch es dejar una **tarjeta madre en ClickUp** con todo lo que necesita quien viene después, y una **carpeta en Drive** con los archivos que esa tarjeta nombra. Quien viene después casi siempre es el media buyer, y hace exactamente lo que la tarjeta dice: en la carga del 26-11-2026 (batches #278–#282) los cinco anuncios salieron al aire con el nombre de archivo, la URL de destino y los 2 textos + 2 títulos copiados letra por letra de la tarjeta. Por eso la regla que ordena todo este flujo es la del SOP de la casa:

> **Todo lo que no esté escrito, alguien lo va a inventar.**

Una tarjeta sin destino manda el anuncio a la página equivocada; una sin copy sale con un copy improvisado; un número repetido rompe los reportes. Los scripts de esta carpeta existen para que eso no dependa de la memoria de nadie.

Lee antes de la primera carga: `references/reglas-de-carga.md` (numeración, nombres, agrupación, lo que ya salió mal) y `references/molde-tarjeta.md` (el molde, sección por sección, con un ejemplo real).

## 0 · Qué estás cargando

| Lo que te entregan | Estado de la tarjeta | Clave en `carga.json` |
|---|---|---|
| Piezas terminadas y aprobadas (el usuario dice "listas para lanzar") | `launch ad` | `"estado": "lanzar"` |
| Piezas terminadas que alguien todavía tiene que revisar | `listo para revision` | `"estado": "revisar"` |
| Solo la referencia (un link, un video de la competencia), sin pieza propia | `idea aprobada` | `"estado": "idea"` → `references/referencia-sin-producir.md` |

Antes de crear nada, **busca si esas piezas ya tienen tarjeta** (`clickup_search` por el concepto, el ad ID de la referencia o el nombre del archivo). Si la tienen, no es una carga: se sube la pieza a su carpeta y se mueve o se completa esa tarjeta. Dos tarjetas para el mismo anuncio es el error más caro de arreglar, porque el número queda pegado en cuatro sistemas.

## 1 · Lo que decide el usuario

Hay cuatro cosas que no te corresponde deducir. Si el pedido ya las trae, úsalas; si no, pregúntalas todas juntas, una sola vez, antes de escribir en ClickUp o en Drive:

- **El destino:** PDP directa o advertorial, y cuál. Puedes proponer la URL (paso 6), pero la decisión es de quien pide la carga, y el media buyer no la va a cambiar.
- **La oferta**, si la pieza o el copy la llevan. Nunca se lee de la barra del sitio: el sitio puede estar mostrando otra promoción.
- **A quién se asigna.** Solo se asigna cuando el usuario nombra a la persona. Si no la nombra, la tarjeta va sin asignar y lo dices en el reporte. Una tarjeta mal asignada le llega como notificación a quien no corresponde.
- **Cómo se agrupan**, cuando no es obvio (paso 5).

Todo lo demás — número, nombres, carpeta, ficha, elección del copy — lo resuelves tú y lo reportas al final como decisiones tuyas, para que se puedan corregir.

## 2 · Antes de empezar (una vez por máquina)

`README.md`: config local, service account de Google, `ffmpeg`, MCP de ClickUp, y las llaves opcionales que permiten leer la numeración y los destinos por API. Comprueba con `python3 scripts/cbconfig.py`. Si falta el service account no hay carpeta ni links: dilo antes de prometer la carga.

## 3 · Mira las piezas

Cargar algo como "listo para lanzar" es decir que está bien. Abre cada imagen con Read al tamaño completo y cada hoja de cuadros de video (las genera el paso 7), y revisa: ortografía y tildes de todos los textos, que la marca diga VITALY, que el frasco sea el oficial, que no quede el logo ni el nombre del competidor en ninguna parte (fondos y cajas incluidos), que la oferta de la pieza sea la que fijó el usuario y que se lea en un celular.

Esta skill carga, no arregla. Si una pieza tiene un error, no la cargues como lista: avisa cuál es y qué tiene, y carga el resto. Si nadie hizo el QA de un video, dilo y propón `revisar` en vez de `lanzar`. La tarjeta legal de los videos no se le exige a la pieza: se agrega al lanzar.

## 4 · Numerar

```bash
python3 scripts/numero.py --cuantos <N>
```

Mira **ClickUp y Meta** y propone el siguiente libre. Los dos, porque el número se quema cuando el conjunto se crea en Meta y en Meta se lanzan batches que nunca tuvieron tarjeta: el 28-11-2026 ClickUp llegaba a #282 y Meta ya iba en #297. Si el script no puede leer una fuente (falta la llave), no adivines: mira ClickUp con `clickup_filter_tasks` (lista de la config, `order_by: created`, `subtasks: false`) y pregunta al media buyer el último `Batch#N` de los conjuntos; pásaselos con `--clickup-max` y `--meta-max`. El script también avisa de números repetidos en la lista: repórtalos, no los arregles sin que te lo pidan.

## 5 · Agrupar: un batch es un concepto

Meta recibe un conjunto por batch y reparte la plata entre las piezas de adentro. Por eso:

- Piezas que son **variaciones de una misma idea** (mismo cuerpo con otro hook, la misma plantilla en tres versiones) → un batch, con `E1/E2/E3` o `V1/V2/V3`.
- Piezas que son **ideas distintas** → un batch cada una, aunque lleguen juntas. Si las metes en un solo batch, cuando una gane nadie sabrá qué idea ganó.
- Si el usuario ya lo dijo ("un solo batch", "cárgalos como batches"), eso manda.

En el lote de Black Friday cada estática fue su propio batch (cinco plantillas distintas); en Cyber, doce estáticas se agruparon por plantilla en cuatro batches de tres.

## 6 · Escribir `carga.json`

Es la única fuente de verdad de la carga: de ahí salen los nombres de archivo, las carpetas, el nombre de la tarjeta y su descripción. Guárdalo en `casos/<caso>/CARGA_<aaaa-mm-dd>_<slug>/carga.json`. Campos y ejemplo: `references/carga-json.md` y `assets/carga.example.json`. Lo que más pesa:

- **La ficha** (ángulo, hipótesis, avatar, sub avatar, deseo masivo, valencia, emociones, tipo de ad). La hipótesis es tuya: di por qué esta pieza podría funcionar, en una o dos frases. Describe lo que la pieza muestra; no inventes cifras ni resultados.
- **El destino.** `python3 scripts/destino.py --meta` muestra la PDP de cada producto y a qué URL apuntan hoy los anuncios activos. Escribe en `destino.fuente` quién lo decidió («instrucción de Thomas, 26-11») o que es una propuesta por confirmar; sin fuente el script no deja pasar la tarjeta.
- **El copy: 2 textos + 2 títulos.** El media buyer carga 3:2:2 y no escribe copy. Sácalos, en este orden, del campo de copy del brief del batch, del archivo de copys de la campaña si el usuario lo tiene, o escríbelos tú con `references/reglas-producto.md` a la vista y márcalos como propuesta en el reporte. Anota la fuente en `copy.fuente`.
- **`ojo`:** lo que el media buyer tiene que saber y no se ve en la pieza: un riesgo de rechazo por política, una escasez o un plazo que son reales (y quién lo confirmó), una fecha de término.
- **`conjunto`:** el texto que va después de la barra en el nombre del conjunto de Meta, corto: `Black Friday · Los post-its (estática)`.

## 7 · Preparar, subir, armar

```bash
python3 scripts/preparar.py <carga.json>            # nombres y tamaños de la casa + manifiesto (+ hoja de cuadros por video)
python3 scripts/subir.py <carga.json> --dry-run     # qué haría en Drive
python3 scripts/subir.py <carga.json>               # carpeta por batch: final, master, referencia, packshot
python3 scripts/tarjeta.py <carga.json> --online    # arma tarjeta.md + tarjeta.json y las revisa
```

`preparar.py` no recorta ni recodifica: si una pieza no calza con su proporción, se detiene. Después de correrlo, mira lo que dejó en `BATCH_N/entrega/` (paso 3) antes de subir. `subir.py` es reanudable y no toca permisos. `tarjeta.py` termina con ERRORES o sin ellos: con errores no se crea ninguna tarjeta; se corrige la carga y se vuelve a correr. Lee al menos una `tarjeta.md` entera antes de seguir.

## 8 · Crear en ClickUp

Por cada batch, en orden de número, `clickup_create_task` con lo que dice `BATCH_N/tarjeta.json` (`name`, `status`, `list_id`, `workspace_id`, y `assignees` solo si la carga trae a quién y quién lo pidió) y el contenido de `BATCH_N/tarjeta.md` como `markdown_description`, **tal cual**: no lo resumas ni lo reordenes, porque el media buyer copia de ahí. No crees tarjetas hijas salvo que el usuario las pida.

## 9 · Verificar

`clickup_filter_tasks` sobre la lista con el estado de la carga y comprueba, tarjeta por tarjeta, que el estado y el asignado quedaron: ClickUp descarta en silencio a un asignado que no tiene acceso al espacio. Abre una con `clickup_get_task` (`include: ["description"]`) y confirma que están los links de Drive, el destino y el copy. Lo que falte se corrige con `clickup_update_task` sobre la misma tarjeta, nunca con una nueva.

## 10 · Memoria y reporte

Guarda una memoria del lote (números, IDs de tarjetas y carpetas, destino, de dónde salió el copy) y una línea en el índice. El reporte al usuario, corto:

1. Una tabla: batch con link a la tarjeta · pieza · producto · destino.
2. **Decisiones tuyas** que conviene mirar (la URL si la propusiste, el copy elegido, la agrupación, cualquier aviso de `tarjeta.py`).
3. Lo que quedó pendiente (sin asignar, piezas que no se cargaron y por qué).
4. Anomalías de numeración que encontraste, sin haberlas tocado.

## Ensayo: mostrar sin tocar nada

Si el usuario quiere ver cómo quedaría antes de cargar:

```bash
export CB_CASO_DIR=<carpeta temporal>               # los BATCH_N/ de trabajo van ahí, no al repo
python3 scripts/preparar.py <carga.json> && python3 scripts/subir.py <carga.json> --dry-run && python3 scripts/tarjeta.py <carga.json> --ensayo
```

Muestra el nombre y la `tarjeta.md` de cada batch (los links de Drive salen como pendientes). No se crea nada en Drive ni en ClickUp, y el número queda sin reservar: vuelve a correr `numero.py` cuando se cargue de verdad.

## Correcciones después de cargar

- **Cambió la URL, el copy o la ficha:** edita `carga.json`, corre `tarjeta.py` y `clickup_update_task` con la descripción nueva sobre la misma tarjeta.
- **Llegó una versión corregida de la pieza:** sube `"version"` en la carga (v2), `preparar.py`, `subir.py`, y actualiza la tarjeta. La v1 se queda en Drive.
- **La tarjeta ya está en `testeando`:** el anuncio al aire no se edita (borra su aprendizaje). Corrige la tarjeta si hace falta y di con claridad que el anuncio vivo no cambia.

## Reglas transversales

- El número se busca en ClickUp **y** en Meta. No se reutiliza un número, ni siquiera el de un batch archivado.
- El mismo nombre en los cuatro lugares: carpeta de Drive, tarjeta, archivo y ad en Meta. Archivo: `Batch#N - nombre - v1.mp4`; estáticas `Batch#N - E1 nombre - v1.jpg`; cada corrección sube la versión.
- Cada archivo que la tarjeta nombra va con su **link de Drive**, y la referencia vive dentro de la carpeta del batch. Un nombre de archivo sin link no cuenta.
- Solo se asigna a quien el usuario nombró. No se crean hijas sin pedido. No se cambian asignados de tarjetas existentes.
- La oferta y el destino los fija quien pide la carga; en la tarjeta queda escrito quién y cuándo.
- Nada en inglés en la tarjeta ni en el copy. Producto «Vitaly»; garantía de 45 días; sin precio en pesos salvo que la oferta lo diga; sin nombrar a la competencia en el copy.
- Nunca escribas llaves ni tokens en la carga, en la tarjeta ni en la memoria.
