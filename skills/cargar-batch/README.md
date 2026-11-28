# cargar-batch · instalación para el equipo

Esta skill carga piezas terminadas a ClickUp como batches listos para lanzar, con el mismo sistema que usa Thomas: número libre (ClickUp + Meta), carpeta de Drive por batch, tarjeta madre con el molde de la casa. Vive versionada en el repo `motor-creativos-dtc` (`skills/cargar-batch/`), al lado de `brief-batch`. Los casos (`casos/*`) no se versionan: cada persona tiene los suyos en local.

## 1. Instalar la skill en Claude Code

```bash
ln -s "$HOME/Documents/CLAUDE/motor-creativos-dtc/skills/cargar-batch" "$HOME/.claude/skills/cargar-batch"
```

(o copia la carpeta a `~/.claude/skills/cargar-batch`). Al abrir Claude Code, `/cargar-batch` aparece en las skills.

## 2. Config local (no se versiona)

```bash
cp config.local.example.json config.local.json
```

Revisa rutas e IDs. Nada de llaves ahí: solo rutas e identificadores. Si `brief-batch` está instalada al lado, lo que falte aquí se hereda de su `config.local.json`.

Lo que conviene mirar en la config:

- `clickup.list_id` y `clickup.estados`: la lista de la marca y los nombres exactos de sus estados.
- `drive.creativos_folder_id` y el packshot oficial.
- `productos`: un producto por clave, con su PDP y su CTA. **Las PDP cambian**: `python3 scripts/destino.py --meta` muestra las que están vivas; actualiza la config y `destinos_verificados_el` cuando cambien.
- `meta.ad_account` y `meta.campana_referencia_destinos` (la campaña de la que se leen los destinos en uso).

## 3. Dependencias

- **Python 3.9+** con `Pillow`, `google-api-python-client` y `google-auth` (`pip3 install --user pillow google-api-python-client google-auth`).
- **ffmpeg / ffprobe** en el PATH, para medir los videos y sacar su hoja de cuadros.
- **Service account de Google** con acceso de editor al Shared Drive de CREATIVOS. El JSON va fuera del repo y su ruta en la config.
- **MCP de ClickUp** conectado en Claude Code: con él se crean y se verifican las tarjetas.
- **Opcionales, en el archivo de secretos** (`secrets_env`, fuera del repo): `CLICKUP_TOKEN` y `FB_TOKEN`. Con ellas `numero.py` y `destino.py` leen solos la numeración y los destinos. Sin ellas la skill funciona igual, pero esos dos datos hay que pasarlos a mano (el número más alto de la lista se mira con el MCP; el último `Batch#N` de Meta se le pregunta al media buyer).

## 4. Probar

```bash
python3 scripts/cbconfig.py                 # imprime la config resuelta (nunca imprime llaves)
python3 scripts/numero.py --cuantos 2       # próximo número libre, mirando ClickUp y Meta
python3 scripts/destino.py                  # PDP por producto y si responden
```

Un ensayo completo sin tocar Drive ni ClickUp (los archivos de trabajo quedan en una carpeta temporal):

```bash
export CB_CASO_DIR=/tmp/ensayo-carga
python3 scripts/preparar.py mi_carga.json && python3 scripts/subir.py mi_carga.json --dry-run && python3 scripts/tarjeta.py mi_carga.json --ensayo
```

## 5. Qué hay en la carpeta

- `SKILL.md` — el flujo (lo que Claude sigue).
- `references/` — reglas de carga (numeración, nombres, agrupación, errores ya cometidos), el molde de la tarjeta con un ejemplo real, los campos de `carga.json`, y cómo cargar una referencia sin pieza.
- `assets/` — plantillas de la tarjeta (lista para lanzar e idea) y un `carga.json` de ejemplo.
- `scripts/` — `numero.py`, `preparar.py`, `subir.py`, `tarjeta.py`, `destino.py`, `cbconfig.py`.
- `evals/` — casos de prueba en modo ensayo (no crean nada).

## 6. Qué no hace

No escribe briefs (`/brief-batch`), no lanza en Meta, no llena la Growth Guide, no cambia permisos de Drive y no arregla piezas con errores: las reporta.
