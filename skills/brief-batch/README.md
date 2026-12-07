# brief-batch · instalación para el equipo

Esta skill replica el sistema de briefs de Thomas. Vive versionada en el repo `motor-creativos-dtc` (`skills/brief-batch/`); los casos (`casos/*`) no se versionan, así que cada persona necesita el caso local con sus `BATCH_N/`.

## 1. Instalar la skill en Claude Code

```bash
ln -s "$HOME/Documents/CLAUDE/motor-creativos-dtc/skills/brief-batch" "$HOME/.claude/skills/brief-batch"
```

(o copia la carpeta a `~/.claude/skills/brief-batch`). Al abrir Claude Code, `/brief-batch` aparece en las skills.

## 2. Config local (no se versiona)

```bash
cp config.local.example.json config.local.json
```

Edita rutas e IDs. Nada de llaves ahí: solo rutas e identificadores de carpetas/listas.

## 3. Dependencias

- **ffmpeg / ffprobe** en el PATH (cortes, frames, contact sheet).
- **Python 3.9+** con `Pillow`, `google-api-python-client`, `google-auth` (`pip3 install --user pillow google-api-python-client google-auth`).
- **faster-whisper** en un venv: el pipeline lo crea solo en `<scratch>/wvenv` si no existe (`python3 -m venv wvenv && pip install faster-whisper`); el modelo `large-v3` se descarga la primera vez (~3 GB) a `~/.cache/huggingface`.
- **Service account de Google** con acceso de editor al Shared Drive de CREATIVOS: el JSON va fuera del repo (p. ej. `~/.config/sheets-mcp/service-account.json`) y su ruta en `config.local.json`. Las APIs de Drive y Sheets deben estar habilitadas en su proyecto GCP; la de Docs es opcional (solo para `chips.py`).
- **MCP de ClickUp** conectado en Claude Code (leer y actualizar tarjetas).
- **TwelveLabs** (`TWELVELABS_API_KEY` en `~/research_secrets.env`) solo para `prep_batch.py --pegasus` cuando el batch no trae análisis.

## 4. Probar

```bash
python3 scripts/bbconfig.py           # imprime la config resuelta
python3 scripts/check_brief.py ../../casos/vitaly-linfatico/BATCH_199/brief_produccion.md   # lint de un brief existente
```

## 5. Qué hay en la carpeta

- `SKILL.md` — el flujo (lo que Claude sigue).
- `references/` — reglas del producto, formatos por tipo, tarjetas de ClickUp, pipeline técnico, errores ya corregidos.
- `assets/` — plantillas de brief (VO, cantado, UGC), de letra, de tarjetas, prompt de Pegasus, ejemplos de `spec.json` y `upload.json`.
- `scripts/` — `pipeline.sh`, `recut.py`, `build_batch.py`, `letra_build.py`, `md2html.py`, `upload_batch.py`, `update_doc.py`, `chips.py`, `prep_batch.py`, `pegasus.py`, `check_brief.py`, `bbconfig.py`.
