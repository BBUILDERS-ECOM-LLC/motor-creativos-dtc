# El molde de la tarjeta madre

`scripts/tarjeta.py` arma la tarjeta desde `carga.json` con `assets/plantilla_tarjeta.md`. Aquí está qué lleva cada parte y para quién es. Si la casa cambia el molde, se cambia la plantilla, no cada tarjeta a mano.

## Nombre

```
BATCH #N · PRODUCTO | AWARENESS | «TITULAR» (nota) | FORMATO · ORIGEN · CAMPAÑA | META
```

- **PRODUCTO:** `VITALY`, `VITALY HOMBRE` (sale de `config.productos`).
- **AWARENESS:** `MOST AWARE`, `PROBLEM → MOST AWARE`, `PROBLEM → SOLUTION AWARE`, `SOLUTION → PRODUCT AWARE`, `UNAWARE → SOLUTION AWARE`. Un nivel o un tramo con flecha.
- **TITULAR:** lo que la pieza dice, en mayúsculas, entre «». Es lo que alguien busca cuando quiere encontrar la tarjeta: tiene que reconocerse la pieza sin abrirla.
- **nota** (opcional): el dispositivo visual o la relación — `(CAJA DE BODEGA)`, `(HERMANO DEL #280)`.
- **FORMATO:** `1 ESTÁTICA 4:5`, `3 ESTÁTICAS 4:5`, `VIDEO 9:16 ≈1:25`, `1 VIDEO × 3 HOOKS`.
- **ORIGEN:** `IMITACIÓN LYMPHORIA`, `IA · IMITACIÓN LYMPHORIA`, `IDEACIÓN PROPIA`, `UGC AGENCIA`, `REMAKE DEL GANADOR PROPIO`.
- **CAMPAÑA** (opcional): `BLACK FRIDAY`, `CYBER`.

## Descripción, sección por sección

| Sección | Qué lleva | Para quién |
|---|---|---|
| `### Drive` | Carpeta del batch · pieza final (con medidas) · master · referencia (marca, ad ID) · packshot · extras (brief, análisis). **Todo con link.** | Todos. Es lo primero que se revisa en una tarjeta |
| `### … pieza TERMINADA y revisada · lista para lanzar` | La campaña, la oferta tal como la fijó el usuario y quién la fijó. Línea de Producto · Awareness · Formato · Plataforma · Tipo | El media buyer: sabe en qué estado llega y con qué oferta |
| Ficha | Ad Concept · Ángulo · Hipótesis · Avatar · Sub avatar · Deseo masivo · Valence dominante · Emociones · Nivel de conciencia · Tipo de ad | Quien reporta y quien itera: sin hipótesis escrita, el resultado no enseña nada |
| Texto en la pieza / Guion | Los textos de la estática, o el resumen por beats del video | Revisión rápida sin abrir el archivo; base para iterar |
| Qué cambió respecto del original | Solo en imitaciones: qué se tradujo, qué se sacó, qué se reemplazó | Quien compare contra la referencia |
| Relación | Hermanos, remakes, de qué batch viene | Para leer los resultados en conjunto |
| Ojo al lanzar | Riesgos de política, escasez o plazo reales y quién los confirmó, fechas | El media buyer, antes de encender |
| `### Meta · lanzamiento` | Destino con URL y CTA, y quién lo decidió · nombre exacto del ad · nombre del conjunto · recordatorio de pausado → revisar URL → encender · IDs a completar | El media buyer: copia de aquí |
| `### Copy (2 textos + 2 títulos)` | Texto 1, Texto 2 (citados, con sus saltos de línea), Títulos, Descripción | El media buyer: pega tal cual |
| Archivos | "todo en la carpeta Drive del batch" + dónde viven los fuentes (prompts, proyecto) | Quien tenga que corregir la pieza |

Las líneas cuyo dato está vacío no se imprimen (sin «Relación», no sale la línea). Las que el molde exige y faltan las marca `tarjeta.py`.

## Ejemplo real (BATCH #278, lanzado el 27-11-2026 tal cual)

Nombre:

```
BATCH #278 · VITALY | MOST AWARE | «LOS POST-ITS DEL BLACK FRIDAY: HASTA 70% OFF · COMPRAS 1, TE LLEGAN 2 · ¡SOLO HASTA EL LUNES!» | 1 ESTÁTICA 4:5 · IA · IMITACIÓN LYMPHORIA · BLACK FRIDAY | META
```

Descripción (los links van completos; aquí abreviados):

```
### Drive
*   **Carpeta del batch:** [https://drive.google.com/drive/folders/…](…)
*   **Estática final (la que se sube a Meta):** [Batch#278 - E1 Post-its - v1.jpg](https://drive.google.com/file/d/…/view) · 4:5 · 1080×1350 · JPG
*   **Master (PNG 1792×2240):** [https://drive.google.com/file/d/…/view](…)
*   **Referencia (Lymphoria `1425399836463794`, estática 4:5):** [https://drive.google.com/file/d/…/view](…)
*   **Packshot oficial:** [https://drive.google.com/file/d/…/view](…)

### Black Friday · pieza TERMINADA y revisada · lista para lanzar
**Oferta (Thomas, 26-11):** hasta 70 % OFF y unidades de regalo · 1+1 GRATIS (compras uno y te llegan dos) · **hasta el lunes** · sin precio en la pieza.

**Producto:** Vitaly · **Awareness:** Most Aware · **Formato:** 1 estática 4:5 · 1080×1350 · **Plataforma:** Meta feed · **Tipo:** imitación (swipe hecho con IA: frasco oficial como referencia; textos, tildes y etiqueta revisados uno por uno)

* * *

**Ad Concept:** Los post-its del Black Friday
**Ángulo:** Foto casera, tomada desde arriba, del frasco sobre una toalla blanca rodeado de seis notas adhesivas escritas a mano. El original listaba beneficios; aquí las notas cuentan la oferta en seis golpes cortos y cierran con el plazo subrayado.
**Hipótesis:** Una foto que parece sacada con el celular y escrita a mano no se lee como aviso, por eso frena el scroll; la oferta entra de a una nota y el plazo queda al final. La nota «Menos hinchada ♡» mantiene el porqué del producto dentro de la imagen.
**Avatar:** Mujer chilena 35–60 que ya conoce las gotas (visitó la página o vio un ad largo) y estaba esperando una oferta.
**Sub avatar:** La que amanece hinchada y lleva semanas con la pestaña abierta sin decidirse.
**Deseo masivo:** Deshincharse, y sentir que compró en el mejor momento del año.
**Valence dominante:** Positiva (oferta cercana, liviana)
**Emociones:** oportunidad · cercanía · urgencia con plazo real
**Nivel de conciencia:** Most Aware
**Tipo de ad:** ESTÁTICA 4:5 · foto nativa tipo UGC con notas manuscritas

**Texto en la pieza:** «Black Friday ⚡» · «Hasta 70% OFF» · «y unidades de regalo» · «Compras 1, te llegan 2» · «Menos hinchada ♡» · «¡Solo hasta el lunes!»
**Qué cambió respecto del original:** las seis notas eran beneficios en inglés («Flatter belly», «Less bloated», «My jeans fit again!»…); ahora cinco llevan la oferta y una conserva el beneficio. Frasco Lymphoria → frasco Vitaly.

### Meta · lanzamiento
*   **Destino (instrucción de Thomas, 26-11): directo a PDP** → [https://vitaly-chile.com/products/vitaly-pdp-nueva](…) · CTA **Comprar** (es la PDP que usan hoy los ads activos de la RT; si la de Black Friday es otra, se cambia aquí)
*   **Nombre del ad = nombre del archivo:** `Batch#278 - E1 Post-its - v1`
*   **Nombre del conjunto:** `DD/MM - Batch#278 - Most Aware | Black Friday · Los post-its (estática)` (DD/MM = el día que se lanza)
*   Campaña y conjunto: los define el media buyer al cargar. Todo PAUSADO primero → revisar la URL → encender. Al lanzar, completar aquí los IDs de campaña, adset y ad.

### Copy (2 textos + 2 títulos)
**Texto 1**
> Black Friday de Vitaly: hasta 70 % OFF y unidades de regalo. 🖤
>
> Compras un frasco y te llegan dos. […]

**Texto 2**
> Compras uno y te llegan dos. 🎁
>
> Uno para ti y el otro para la que lleva años diciéndote lo mismo que tú decías […]

**Títulos:** «Hasta 70 % OFF + unidades de regalo» · «El segundo es para ella»
**Descripción:** Compras uno y te llegan dos · llega en 24 horas

**Archivos:** todo en la carpeta Drive del batch · prompts de generación en el repo `casos/…/requests_v2.json`
```

Así salió en Meta: conjunto `27/11 - Batch#278 - Most Aware | Black Friday · Los post-its (estática)`, ad `Batch#278 - E1 Post-its - v1`, destino `…/products/vitaly-pdp-nueva`, CTA Comprar, 2 textos y 2 títulos.

## Variantes

- **Video:** la línea de Drive dice «Video final (el que se sube a Meta)» con duración, medidas, fps y peso; en vez de «Texto en la pieza» va `guion` (el resumen por beats, o los hooks si son varios). Si el batch tiene brief o lista de tomas, van como `extras` con su link.
- **Varias piezas en un batch:** una línea de Drive por pieza y todos los nombres de ad en la línea «Nombre del ad», en el orden E1, E2, E3. El copy es uno solo para el batch (3:2:2).
- **`revisar`:** el título de estado dice «pieza terminada · falta la revisión antes de lanzar». El bloque de Meta y el copy van igual, para que al aprobar no haya que volver a escribir nada.
- **Pieza propia sin referencia:** `origen` con `IDEACIÓN PROPIA` o `PROPIA`; el molde no exige referencia.
- **`idea`:** otro molde, corto (`assets/plantilla_tarjeta_idea.md`): Drive, línea de producto, Concepto, Hipótesis, Avatar, pendientes.

## Lo que no va en la tarjeta

- Llaves, tokens o links con credenciales.
- Texto plano donde debería ir un link («ver en Drive»).
- Decisiones del usuario escritas como si las hubiera tomado, cuando son propuestas tuyas: se marcan como propuesta.
- Presupuesto, campaña o audiencia: los define el media buyer.
- Hijas (`V1`, `E1` como subtareas): solo si el usuario las pide.
