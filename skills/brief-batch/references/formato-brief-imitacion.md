# Formato · brief de imitación 1:1 regenerada (VO hablada o en rima)

Modelos reales: `casos/vitaly-linfatico/BATCH_191/brief_produccion.md` (esqueleto 3D con VO), `BATCH_193/brief_produccion.md` (VO en rima), `BATCH_196/` (criaturas), `BATCH_199/` (día a día). Plantilla vacía: `assets/plantilla_brief_imitacion_vo.md`.

## Qué es
El original (un ad de competidor) se **regenera al 100 %**: ni footage, ni audio, ni subtítulos quemados, ni la botella del competidor. Se conserva la estructura toma por toma, la cámara, la luz y el ritmo; cambian el frasco, el personaje (chileno), las hierbas, el ritual, la oferta y la VO (nueva, chilena). El editor decide el modelo; el brief fija el resultado y dos caminos: **re-render de la toma original** (video como referencia) o **keyframe → image-to-video** (frame original + packshot → imagen → video).

## Secciones, en este orden

1. **Títulos** (dos `#`): `VIDEO V1 · BATCH #N` y `MARCA · GOTAS DE DRENAJE LINFÁTICO — <NOMBRE DEL CONCEPTO EN MAYÚSCULAS>`.
2. **Ficha del batch** (tabla 2 columnas, 6 filas): Referencia (competidor + `adID` + duración + resolución + estilo + tipo de VO + qué tiene de raro: avatar de doctor, título fijo, dos modelos…) · Qué se hace (imitación 1:1, regeneración total, VO nueva, estructura resumida, cambio de protagonista) · Generación (a elección del editor; re-render o keyframe → i2v; packshot como referencia) · Resultado exigido (identidad estable en N tomas, frasco en las M tomas con frasco, ritual con vaso en las K tomas del gotero, hierbas, nada del original) · Duración (≈ original +10 % por la VO en español; N tomas, mediana, la más larga) · Entrega (filename con patrón, 1080×1920, 30 fps, −14 LUFS, `.txt` de la VO, versiones).
3. **Documentos base** (viñetas, un documento por línea, cada uno con link): lista de tomas (Sheet) · video de referencia · transcripción · análisis Pegasus (con la advertencia si su tabla está mal) · contact sheet · packshot.
4. **Decisiones de adaptación (propuestas; las confirma Thomas)** (viñetas agrupadas: protagonista · ritual · hierbas · cifras y oferta · tono/léxico · marca y destino · lo que pidió la tarjeta).
5. **HOOK**: la primera frase de la VO, y en cursiva: timecode, n.º de tomas, si hay o no hook tipográfico y cuál es el gancho visual.
6. **LOGLINE**: un párrafo que cuenta el ad entero adaptado (con las hierbas en su lugar y la oferta real), y cierra con el formato ("Pixar 3D calcado toma por toma, regenerado completo con…").
7. **STORYBOARD DE REFERENCIA**: `![storyboard](frames/storyboard.jpg)` + una línea de pie ("8 frames clave del original · 9:16 · qué se respeta / qué cambia").
8. **FORMATO Y SPECS TÉCNICOS** (viñetas, no tabla): Formato · Duración (regla: el montaje se ajusta a la VO) · Audio (−14 LUFS, nada del original, música nueva −22 LUFS bajo la VO, SFX sí/no) · VO (género, edad, chilena tuteo sin voseo, persona gramatical, tono, ppm, rima sí/no) · Subtítulos (palabras por corte como el original, estilo, safe area, "VITALY nunca Vitali") · Estilo (lo que se vio en las grillas: estados del personaje, escenarios, insertos) · Producto (tomas con frasco por timecode; marca una vez) · Reglas de copy · Destino. Sin disclaimer: la tarjeta legal se agrega al lanzar, no la pone el editor.
9. **ESTRUCTURA NARRATIVA**: párrafo que remite a la lista de tomas + tabla `Código | Función | Timecode | Tomas | Visual`, una fila por beat con el **conteo real** de `build_batch.py`; la última fila es la pantalla final (sin fila de tarjeta legal: se agrega al lanzar).
10. **### Tomas que cambian de contenido**: `![tomas](frames/tomas_a_regenerar.jpg)` + frase ("todas se regeneran; estas además cambian lo que se ve") + tabla `Timecode (#n) | Beat | Plano | Frame original | Qué cambia`.
11. **ANCLAS DE CONSISTENCIA** (prompts de refuerzo, en inglés, un párrafo cada una): A personaje principal (con sus estados), B anatomía/lodo o segundo personaje, C escenarios, D frasco Vitaly (texto fijo del packshot), E las 4 hierbas (+ ritual), F/G mundo y estilo. Cada ancla termina en "No text."
12. **VOICEOVER + SUBTÍTULOS**: párrafo de reglas + tabla `Timecode | VO exacto | Subtítulo | Nota`, **una fila por beat**, la Nota con el código del beat, qué palabra cae sobre qué toma, pausas obligatorias y qué reemplaza del original; la tabla termina en la pantalla final.
13. **PROMPTS PARA IA (clips)**: Camino A (prompt base del re-render entre backticks + líneas "Añadir cuando hay frasco / cuando aparece el personaje / en los flashbacks") · Camino B (prompt base del keyframe) · K01…Kn solo para las tomas que cambian, cada uno con `· Movimiento:` · párrafo "Respaldo por identidad".
14. **NOTAS DE PRODUCCIÓN Y EDICIÓN**: orden de trabajo numerado (1)→(9) que empieza por cortar el original con la lista y una **prueba de identidad** sobre un beat completo · "toda la producción la hace el editor" · "nada del original en la entrega" · "la VO manda el tiempo" · continuidad del frasco · el ritual · estados del personaje · pausas · subtítulos · música · **Pendientes de Thomas** · **Filename de entrega**.
15. **Pie**: `Brief estándar · Marca · Batch #N Video V1 · fecha · notas cortas`.

## La VO
- Segunda persona si el original la usa ("vas a orinar"), tercera si cuenta a "ella", primera en testimonios. Chilena, tuteo, sin voseo, sin inglés.
- Largo: la VO en español corre ~10 % más que la inglesa; nunca se recorta para que calce: el montaje se estira.
- **En rima** (cuando Thomas lo pide, y por defecto en los lotes donde ya lo pidió): versos pareados AABB por beat; la rima puede quedar abierta entre beats contiguos (S2 → S2B); se lee como narración con cadencia, sin cantar ni rapear, sin marcar la rima con pausas; la barra `/` en la tabla marca el cambio de verso. Rimas consonantes cuando se pueda, asonantes cuando no; nunca sacrificar un stake o una regla por la rima.
- Marca una sola vez; las hierbas se nombran en el orden de los insertos; "veinte gotas en un vaso de agua tibia, mañana y noche" cae sobre la toma nueva del vaso.

## Imágenes
`frames/storyboard.jpg` (8 frames rotulados `CÓDIGO · m:ss`, elegidos para cubrir todos los actos) y `frames/tomas_a_regenerar.jpg` (todas las tomas que cambian de contenido, rotuladas `#n · m:ss.s`), ambas generadas por `build_batch.py` desde `spec.json`.
