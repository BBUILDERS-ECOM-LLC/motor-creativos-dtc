---
name: subtitulos-bbuilders
description: Subtítulos de video al estilo Bbuilders (el que aprobó Juan) — Montserrat ExtraBold, UNA palabra a la vez, blanco con borde negro, apenas bajo el centro (~58 % del alto), sin rebote, sin colores, interletra cerrada. Úsala SIEMPRE que un editor pida subtitular un video, «ponerle subtítulos», «subs palabra por palabra», «captions», quemar subtítulos en un reel/anuncio/UGC, o corregir subtítulos ya puestos, aunque no nombre la skill.
---

# Subtítulos estilo Bbuilders

## El estilo (no cambiarlo sin que lo pida el editor)

| Qué | Cómo |
|---|---|
| Fuente | **Montserrat ExtraBold** (viene en `fuentes/`) |
| Ritmo | **Una palabra a la vez**. Nada de frases enteras ni karaoke. Si una palabra dura < 0,16 s se junta con la siguiente (máx. 3) para que se alcance a leer |
| Tamaño | **76 px** en 1080×1920 (se escala solo en otros formatos) |
| Posición | Centrada, **al 58 % del alto** (y ≈ 1110 en 1920): apenas bajo el centro, NUNCA abajo del todo |
| Color | **Todo blanco**, borde negro ~5,5 px, sin sombra. Nunca marcar palabras clave en color, aunque el brief lo pida |
| Mayúsculas | Normal, como se escribe. **TODO EN MAYÚSCULAS solo cuando gritan o regañan** (`--gritos`) |
| Interletra | Cerrada (Spacing −3) |
| Puntuación | Sin puntos ni comas pegados a la palabra; sin ¿ ¡ al inicio |
| Animación | **Ninguna**: sin rebote, sin pop, sin zoom. Aparece y desaparece |
| Marca | No poner letrero grande con el nombre de la marca encima. Los recuadros de oferta sí |
| Números | Precios y cifras en número (`$34.990`, `2x1`), no en palabras |

Cuidar además: que el subtítulo no tape la cara (si la cara está a esa altura, avisar y proponer subir/bajar con
`ALTO` en el script) y que no choque con textos o tarjetas que ya dicen lo mismo (`--sin-subs`).

## Cómo hacerlo (con el script)

Requisitos una sola vez: Python 3.10+, ffmpeg en el PATH y `pip install faster-whisper`. Si falta algo, instalarlo.

```powershell
python "$env:USERPROFILE\.claude\skills\subtitulos-bbuilders\scripts\subtitular.py" "C:\ruta\video.mp4" --guion guion.txt
```

1. **Si hay guion, pasarlo con `--guion`** (un .txt con lo que se dice). El script pone las palabras exactas del
   guion sobre los tiempos de la voz; sin guion usa lo que oye whisper y hay que revisar la ortografía.
2. Primero sacar **una muestra** y mostrársela al editor antes del render completo:
   `--muestra 3` → crea `<video> - muestra 3.0s.png`.
3. Revisar `<video>.subs.txt` (una palabra por línea con su inicio y fin). Ahí se corrige cualquier palabra o tiempo
   a mano; al volver a correr el script usa ese .txt y no transcribe de nuevo (`--rehacer` para forzar).
4. Render: sale `<video> - subs.mp4` al lado del original, con el audio intacto. Mostrarlo al editor.

Opciones útiles:
- `--gritos "cállate" "no puede ser"` → esas frases en MAYÚSCULAS.
- `--sin-subs 12.5-16 40-44` → tramos (segundos) sin subtítulos (tarjetas, reseñas en pantalla, logo final).
- `--scribe` → transcribir con ElevenLabs Scribe (pide `ELEVENLABS_API_KEY`); por defecto whisper local, gratis.
- `--modelo small` si la PC es lenta y no tiene GPU (menos preciso).
- `--idioma en` para videos en inglés.

## Revisión antes de entregar

- Leer el `.subs.txt` completo contra el guion: tildes, ñ, nombres de marca y producto bien escritos.
- Mirar el video entero: ninguna palabra queda pegada de más sobre un silencio largo, ninguna tapa una cara.
- Si el editor pide un cambio de estilo, probarlo en una muestra primero.

## Si el video se arma en Remotion o en otro montaje propio

Usar las mismas medidas: Montserrat ExtraBold 76 px, blanco, `WebkitTextStroke`/borde negro 5,5 px,
`letterSpacing` ≈ −3 px, centro en y = 58 % del alto, una palabra por vez, sin animación de entrada.
