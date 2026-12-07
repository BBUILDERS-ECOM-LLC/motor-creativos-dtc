# Tarjetas de ClickUp · madre e hija

Lista: `Workflow Creativo VITALY CHILE` (`901112908802`, workspace `9011889418`); otras marcas tienen su lista (p. ej. Clorofila `901114129639`). Estados: idea → idea aprobada → **brief creativo** → brief aprobado → en progreso → listo para revision → launch ad → testeando → reportar → breaktrought / spend winner / kpi winner / loser ad → tarea completada. El brief deja madre e hija en **brief creativo**. Nunca cambies asignados; nunca crees la hija sin que Thomas lo pida (avísalo como pendiente).

Antes de crear un batch nuevo, el número se busca **en la lista** (el más alto, incluyendo los que creó Thomas), no en el repo ni en Drive.

## Nombre de la madre
`BATCH #N · MARCA [HOMBRE] | AWARENESS | CONCEPTO EN MAYÚSCULAS — SUBTÍTULO · ESTILO (PIXAR 3D / IA FOTORREAL / CRIATURAS 3D / AD CANTADO) | VIDEO 9:16 <seg> S · IMITACIÓN <COMPETIDOR> | META`
UGC agencia: `BATCH #N · UGC AGENCIA | AVATAR k · (mujer 35–42) | «CONCEPTO» (dispositivo) · 1 VIDEO × 3 HOOKS · IMITACIÓN <REF> | META`.

## Descripción de la madre (markdown)
```
### Drive
*   **Carpeta:** [BATCH #N en Drive](https://drive.google.com/drive/folders/<FOLDER>)
*   **Brief de producción V1 (Google Doc, dd-mm):** [BRIEF · BATCH #N · …](https://docs.google.com/document/d/<DOC>/edit) — ficha, hook, logline, storyboard, specs, estructura por beat (k beats, n tomas), tomas que cambian de contenido, anclas A–G, tabla de VO + subtítulos, prompts (K01–Kn), notas de edición
*   **Letra para Suno V1 (Google Doc):** [LETRA SUNO · BATCH #N · TÍTULO · v1](…)   ← solo cantados
*   **Lista de tomas (Google Sheet):** [LISTA DE TOMAS · BATCH #N · n tomas](https://docs.google.com/spreadsheets/d/<SHEET>/edit) — entrada/salida/duración/frasco/camino/estado/qué cambia
*   **Referencia original:** [ref\_V1\_<competidor>\_<adID>.mp4](https://drive.google.com/file/d/<REF>/view) — m:ss · 720×1280 · [contact sheet](…) · [transcripción palabra a palabra](…)
*   **Análisis Pegasus:** [analisis\_pegasus\_BATCH\_N.md](…) (+ advertencia si su tabla está mal)
*   **Packshot oficial:** [PACKSHOT-OFICIAL\_vitaly-50ML.png](…)

* * *

**Producto:** … · **Awareness:** … · **Formato:** … · **Plataforma:** Meta · **Tipo:** imitación 1:1 de <competidor> `adID` — **regeneración total** (video y audio), VO nueva en chileno, …

## Concepto
<el ad adaptado en un párrafo, con flechas →, las hierbas en su lugar y la oferta real>

## Hipótesis
<la de Thomas si la tarjeta la traía; si no, por qué este ángulo/formato>

## Avatar
<el de Thomas>

**Decisiones propuestas (Thomas confirma):** … · … · …

**Pendientes de Thomas:** … · URL de destino · asignar.

**Entrega:** `Batch#N - nombre - v1.mp4` · 1080×1920 · 30 fps · −14 LUFS · + `.txt` de la VO (+ `.wav` de la canción) · en la carpeta del batch. **Nombre de archivo siempre `Batch# - nombre - v1`; cada corrección sube la versión (v2, v3…).**

## Valencia
Negativa → Positiva — <3 emociones>

Archivos: Drive (arriba) · repo `casos/<caso>/BATCH_N/` (brief, lista_de_tomas.csv, transcripción, frames, referencia)
```
**Al final de toda tarjeta madre va el bloque «✅ Antes de mover a 'listo para revisión'»** (`assets/bloque_checklist_editor.md`, 14 casillas del SOP de editores + nombre de archivo + skill `subtitulos-bbuilders`): se pega tal cual, reemplazando `{{ARCHIVO}}` por el filename de entrega entre backticks. Si la tarjeta ya lo tiene, no se duplica ni se desmarcan las casillas.

Conserva lo que Thomas escribió (Hipótesis, Avatar, Esqueleto) y reemplaza solo Drive, Concepto (adaptado), Decisiones, Pendientes, Entrega.

## Hija V1
Nombre: `V1 · BATCH #N · <nombre corto> · <estilo> <n> tomas · imitación 1:1 regenerada · ≈m:ss` (cantado: `· ad cantado «Título» ·`). Descripción: una línea con los 3 links (brief Doc · [letra] · lista de tomas · carpeta), dos líneas de qué es y "todo el detalle está en el brief; el avance toma a toma se marca en la columna Estado de la lista", y la línea de Entrega. Estado `brief creativo`.

## UGC agencia (madre)
```
## UGC AGENCIA · BATCH 1 DEL AVATAR k
**MARCA · PRODUCTO** · tanda del casting (fecha) [· brief v2 (fecha): qué cambió]
### 3 LINKS OBLIGATORIOS
1. 📁 **Carpeta Drive:** [BATCH #N](…)
2. 📄 **Brief Google Doc (plantilla UGC):** [BRIEF UGC · BATCH #N · Creadora Xk](…)
3. 🎬 **Referencia (dentro de la carpeta):** [Marca · formato · m:ss](…) · [transcripción](…) · [contact sheet](…)
### AVATAR  (perfil del casting + link al doc del casting)
### CONCEPTO  (el relato con flechas, incluido el cierre reencuadrado)
### HOOKS (3 variaciones, mismo cuerpo)  A · B · C con su ángulo
### ALCANCE  (1 video m:ss–m:ss con 3 hooks; cómo se graba; entrega; nombre; objetos sin marca; legal pendiente; avisos de dispositivo compartido)
### PENDIENTE  - [ ] Creadora confirmada + producto despachado · - [ ] Revisión legal
```

## Mover un batch de lista
`clickup_move_task(task_id, list_id)`: la hija viaja con la madre. Avisar si el nombre, la numeración o la carpeta de Drive quedan con la serie vieja.
