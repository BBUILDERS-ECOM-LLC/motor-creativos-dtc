# Subtítulos Bbuilders · cómo instalar esta skill

1. Descomprime el zip y deja la carpeta `subtitulos-bbuilders` en:
   `C:\Users\<tu usuario>\.claude\skills\subtitulos-bbuilders\`
   (tiene que quedar `...\.claude\skills\subtitulos-bbuilders\SKILL.md`, no una carpeta dentro de otra).
2. Abre Claude Code y dile: **«Subtitula este video: C:\ruta\video.mp4»** (si tienes el guion, pásale también el .txt).
   La primera vez Claude revisa que estén Python, ffmpeg y faster-whisper, e instala lo que falte.
3. Claude te muestra primero un cuadro de prueba y después el video final `<nombre> - subs.mp4` junto al original.

Para corregir una palabra: abre `<nombre>.subs.txt`, cámbiala y pídele a Claude que vuelva a renderizar.

Contenido: `SKILL.md` (el estilo y los pasos) · `scripts/subtitular.py` · `fuentes/Montserrat-ExtraBold.ttf`
(licencia SIL Open Font License, se puede compartir).
