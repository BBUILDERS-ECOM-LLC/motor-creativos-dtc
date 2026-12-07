# Errores que Thomas ya corrigió (no repetirlos)

Cada línea es una corrección real con su fecha. Si estás por hacer algo de esta lista, para.

- **"Está súper mal hecho, mira los que has hecho antes" (02-10, #189):** inventé estructura. El modelo de imitación 1:1 es el #176/#189/#191; el de UGC IA propio es el #211; el de UGC de agencia es la plantilla de la agencia. No se improvisa el orden de secciones ni sus nombres.
- **Header como muro de texto (06-10, #178):** "condensas la información… se ve muy desordenada". El header es la **ficha en tabla de 2 columnas** + **Documentos base en viñetas con link** + **Decisiones en viñetas cortas**. Nunca tres párrafos separados por "·".
- **Links como texto azul (06-10):** los documentos base van con `[nombre](URL de Drive/Docs/Sheets)`, uno por línea: Google los muestra como chips. Nunca el nombre en backticks ni "está en la carpeta".
- **"ESTO NO ES UNA CANCION" (06-10, #178):** una letra no es el guion en primera persona con rima suelta. Versos cortos (9–14 sílabas), rima en pares AABB, diálogos condensados, coro de 4 líneas que vuelve 3 veces, ≈ 155 palabras cantadas por minuto.
- **"Se pierde el stake alto de la narrativa" (05-10, #181):** al rimar o acortar, la deuda emocional concreta del original (cifras de años, hijos, "de la mitad de mi edad", la toalla en el baño) se mantiene literal; la rima se acomoda alrededor.
- **Specs inventadas (02-10, #189):** copié un cambio de paleta frío→cálido de otro brief que el original no tenía. Las specs salen de las grillas y el contact sheet, mirados con Read antes de escribir.
- **VO partida en 35 filas por frase (02-10):** la tabla de VO va **una fila por beat**.
- **Doc sin imágenes (02-10):** el storyboard y la grilla de tomas van incrustados (`md2html.py` las convierte a base64). Verificar `imgs: 2` al subir.
- **Nombre del archivo (06-10):** `Batch#N - nombre - v1.mp4`, versión por corrección. El patrón viejo `V1_B211_..._v02` no va.
- **"Nosotros no animamos nada ni hacemos pruebas en KIE" (22-09):** nada de voice IDs, pruebas, OK de gasto ni modelos obligatorios. El brief fija el resultado y los caminos; el editor elige el modelo (nómbralos solo como "p. ej.").
- **"No es Vitaly Core, es simplemente Vitaly" (28-09, #208).**
- **"Las referencias ancladas con link, no con el nombre" (05-10, #181).**
- **"NO VEO NADA" / "debe ser cargada en Drive" (21-09):** una tarjeta sin carpeta, sin brief como Google Doc o con la referencia solo en el repo (symlink a Downloads) no está terminada.
- **Asignar sin preguntar:** nunca se deduce el responsable de una tarjeta.
- **Agregar piezas no pedidas (16-10):** lo que propongo y no se confirma, se saca. Las decisiones de adaptación se marcan como propuestas.
- **Hooks sin cubrir los 3 ángulos (19-10, UGC #225):** los hooks A/B/C de un UGC de Vitaly cubren hinchazón en la mañana · retención de líquidos · cara hinchada.
- **"La 3.ª cosa ES Vitaly, no 3 + una cuarta" (19-10, #225):** en listas de "las N cosas que hago", el producto es una de las N.
- **Corchetes de experiencia en UGC (20-10, regla de la agencia):** el cuerpo universal va completo, sin "[tu experiencia]"; cifras y tiempos como líneas concretas; la creadora reemplaza lo que no le acomode y avisa.
- **Cierre UGC viejo (19-10):** nada de "45 días de garantía", "marca chilena", "empresa chica" en UGC de agencia; va el cierre reencuadrado (gotas sin marca → cañerías → ojo Vitaly → pago en casa → 1+1).
- **Segunda persona grabando (21-10, #229):** ningún UGC de agencia exige un familiar o una voz ajena; se reescribe en primera persona.
- **Pegasus se cree (26-09, #211; 12-10, #193/#201):** su tabla de product shots inventa planos continuos y su segmentación es mecánica. Lista de tomas y grillas mandan.
- **Mp4 de Downloads vs link publicado (21-09, #184):** cuando llegan link y archivo, el link publicado es la fuente de verdad; `ffprobe` antes de analizar.
- **Mantener un fármaco por nombre porque la tarjeta lo dice (12-10, #195):** aplicar la regla (Ozempic → inyecciones) y dejar la alternativa marcada para que Thomas decida; no asumir ninguna de las dos.
- **Tarjeta legal en el brief (03-11, Escuela de Editores):** no se le pide al editor ni se cuenta en la duración; se agrega al lanzar. Nada de fila "Tarjeta legal", "Disclaimer" ni "+ 4 s".
- **"Probemos" / "OK de gasto" en el brief:** no existe. Cada paso de producción se redacta como instrucción al editor.

## Rima y música de fondo (correcciones de Thomas, 04-11 y 08-11-2026)
- **No poner la VO en rima si Thomas no la pide** (ni porque los hermanos del lote vayan en rima). Por defecto la imitación es fiel: VO hablada. Corrigió el #247 ("no es en rima").
- **Música de fondo = la misma pista del original, exacta**: se extrae del mp4 de referencia por stems, se limpia la voz original, se estira o loopea lo que pida la VO más larga; nunca se entrega con la voz original audible. Corrigió el #244 y el #247. Dejarlo escrito en la ficha, en specs de audio, en el orden de trabajo y en las notas.
- **Vitaly Hombre: VO masculina grave.**

## Coro una sola vez (regla de Thomas, 08-11-2026)
- En los ads cantados **el coro va una sola vez, al final**. Nada de "Coro 1 suave" / "Coro 2 pleno" en medio de la historia: la narración corre de verso en verso y el coro cierra. Se corrigieron las letras vivas (#245, #246, #252) ese día.
