# -*- coding: utf-8 -*-
"""subtitular.py — subtítulos estilo Bbuilders (Montserrat ExtraBold, palabra por palabra, ~58 % de alto).

Uso básico (desde cualquier carpeta):
  python subtitular.py "mi video.mp4"
  python subtitular.py "mi video.mp4" --guion guion.txt          # usa el texto exacto del guion (recomendado)
  python subtitular.py "mi video.mp4" --gritos "cállate" "no puede ser"   # esas frases van EN MAYÚSCULAS
  python subtitular.py "mi video.mp4" --sin-subs 12.5-16 40-44   # tramos (segundos) sin subtítulos
  python subtitular.py "mi video.mp4" --muestra 5                # solo un cuadro de prueba en el segundo 5

Paso 1 crea "<video>.subs.txt" (una palabra por línea: inicio fin palabra). Se puede corregir a mano y volver a
correr: si el .txt existe NO se vuelve a transcribir (usar --rehacer para forzar).
Salida: "<video> - subs.mp4" al lado del original. El audio se copia sin tocar.

Transcripción: faster-whisper local (gratis). Con --scribe usa ElevenLabs Scribe (necesita ELEVENLABS_API_KEY).
"""
import argparse, difflib, io, json, os, re, shutil, subprocess, sys, tempfile, unicodedata

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(os.path.dirname(AQUI), 'fuentes')

# ---- el estilo (medidas para 1080×1920; se escalan solas a otros tamaños) ----
TAM = 76           # cuerpo en px
BORDE = 5.5        # borde negro
ESPACIO = -3       # interletra cerrada
ALTO = 0.58        # centro del texto al 58 % de la altura (apenas bajo el centro)
MIN_PAL = 0.16     # palabra que duraría menos que esto se junta con la siguiente (máx. 3 juntas)
COLA = 0.25        # cuánto queda en pantalla una palabra después de dicha si viene silencio


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *a], check=True)


def tamano(p):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                        '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')
    return int(o[0]), int(o[1])


def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    return re.sub(r'[^a-zñ0-9]', '', ''.join(c for c in s if unicodedata.category(c) != 'Mn'))


def limpia(x):
    """sin signos al inicio ni puntos/comas al final"""
    return re.sub(r'^[¿¡"«“(\-–—]+|[.,;:!?¡¿"»”)…\-–—]+$', '', x.strip())


# ---------------------------------------------------------------- transcripción
def whisper(video, idioma, modelo):
    import numpy as np
    from faster_whisper import WhisperModel
    # el audio lo decodifica ffmpeg (el lector interno de faster-whisper falla con algunas versiones de PyAV)
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    def corre(dev, tipo):
        m = WhisperModel(modelo, device=dev, compute_type=tipo)
        segs, _ = m.transcribe(audio, language=idioma, word_timestamps=True, vad_filter=True)
        return list(segs)
    try:
        segs = corre('cuda', 'float16')
    except Exception as e:
        print('  (sin GPU: %s) transcribiendo en CPU, puede tardar un poco' % str(e)[:80])
        segs = corre('cpu', 'int8')
    return [(w.word.strip(), w.start, w.end) for s in segs for w in s.words if w.word.strip()]


def scribe(video, idioma):
    import requests
    k = os.environ.get('ELEVENLABS_API_KEY', '').strip()
    if not k:
        raise SystemExit('Falta ELEVENLABS_API_KEY (o correr sin --scribe para usar whisper gratis).')
    wav = os.path.join(tempfile.gettempdir(), 'subt_scribe.wav')
    ff('-i', video, '-vn', '-ac', '1', '-ar', '22050', wav)
    r = requests.post('https://api.elevenlabs.io/v1/speech-to-text', headers={'xi-api-key': k},
                      files={'file': open(wav, 'rb')},
                      data={'model_id': 'scribe_v1', 'timestamps_granularity': 'word', 'language_code': idioma}, timeout=300)
    r.raise_for_status()
    return [(w['text'].strip(), w['start'], w['end']) for w in r.json()['words']
            if w.get('type') == 'word' and w['text'].strip()]


def con_guion(ws, texto):
    """pone las palabras EXACTAS del guion sobre los tiempos de la transcripción"""
    g = texto.split()
    gn, wn = [norm(x) for x in g], [norm(x[0]) for x in ws]
    tt = [None] * len(g)
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, gn, wn, autojunk=False).get_opcodes():
        if op == 'equal' or (op == 'replace' and i1 - i0 == j1 - j0):
            for k in range(i1 - i0):
                tt[i0 + k] = (ws[j0 + k][1], ws[j0 + k][2])
        elif op == 'replace':
            s0, s1 = ws[j0][1], ws[j1 - 1][2]
            for k in range(i1 - i0):
                tt[i0 + k] = (s0 + (s1 - s0) * k / (i1 - i0), s0 + (s1 - s0) * (k + 1) / (i1 - i0))
    i = 0
    while i < len(g):
        if tt[i] is None:
            j = i
            while j < len(g) and tt[j] is None:
                j += 1
            s0 = tt[i - 1][1] if i else ws[0][1]
            s1 = tt[j][0] if j < len(g) else ws[-1][2]
            for k in range(i, j):
                tt[k] = (s0 + (s1 - s0) * (k - i) / (j - i), s0 + (s1 - s0) * (k - i + 1) / (j - i))
            print('  ojo, no se oyó en el audio:', ' '.join(g[i:j]), '→ tiempos repartidos, revisar')
            i = j
        else:
            i += 1
    return [(x, a, b) for x, (a, b) in zip(g, tt)]


# ---------------------------------------------------------------- texto
def aplica_gritos(ws, gritos):
    """frases de --gritos → MAYÚSCULAS (solo se grita cuando gritan o regañan)"""
    n = [norm(w[0]) for w in ws]
    for fr in gritos:
        f = [norm(x) for x in fr.split() if norm(x)]
        for i in range(len(n) - len(f) + 1):
            if f and n[i:i + len(f)] == f:
                for k in range(i, i + len(f)):
                    ws[k] = (ws[k][0].upper(), ws[k][1], ws[k][2])
    return ws


def guarda_txt(ruta, ws):
    with io.open(ruta, 'w', encoding='utf-8') as f:
        f.write('# inicio  fin  palabra   (se puede corregir la palabra o los tiempos; borrar la línea quita la palabra)\n')
        for x, a, b in ws:
            f.write('%7.2f %7.2f  %s\n' % (a, b, x))


def lee_txt(ruta):
    out = []
    for l in io.open(ruta, encoding='utf-8'):
        m = re.match(r'\s*([\d.]+)\s+([\d.]+)\s+(.+?)\s*$', l)
        if m and not l.lstrip().startswith('#'):
            out.append((m.group(3), float(m.group(1)), float(m.group(2))))
    return out


# ---------------------------------------------------------------- ASS
def t(s):
    h, s = divmod(max(s, 0), 3600)
    m, s = divmod(s, 60)
    return '%d:%02d:%05.2f' % (h, m, s)


def ass(ws, W, H, sin_subs, ruta):
    f = min(W / 1080, H / 1920) if W < H else H / 1920 * 1.4   # horizontal: un poco más grande en proporción
    ws = [(limpia(x), a, b) for x, a, b in ws if limpia(x)]
    ws = [w for w in ws if not any(a - .05 <= (w[1] + w[2]) / 2 <= b for a, b in sin_subs)]
    agr = []
    for i, (x, a, e) in enumerate(ws):
        if agr and agr[-1][3]:
            agr[-1] = [agr[-1][0], e, agr[-1][2] + ' ' + x, False]
        else:
            agr.append([a, e, x, False])
        if i + 1 < len(ws) and ws[i + 1][1] - agr[-1][0] < MIN_PAL and agr[-1][2].count(' ') < 2:
            agr[-1][3] = True
    ev = []
    for i, (a, e, x, _) in enumerate(agr):
        sig = agr[i + 1][0] if i + 1 < len(agr) else e + 0.3
        b = max(min(sig, e + COLA), a + 0.12)
        if ev and a < ev[-1][1]:
            ev[-1][1] = a
        ev.append([a, b, x])
    y = round(H * ALTO)
    L = ['Dialogue: 1,%s,%s,P,,0,0,0,,{\\an5\\pos(%d,%d)}%s' % (t(a), t(b), W // 2, y, x) for a, b, x in ev if b - a > .03]
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
            "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
            "MarginR, MarginV, Encoding\n"
            "Style: P,Montserrat ExtraBold,%d,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,%.1f,0,1,%.1f,0,5,"
            "60,60,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
            % (W, H, round(TAM * f), ESPACIO * f, BORDE * f))
    io.open(ruta, 'w', encoding='utf-8').write(head + '\n'.join(L) + '\n')
    return len(L)


# ---------------------------------------------------------------- main
def main():
    p = argparse.ArgumentParser(description='Subtítulos estilo Bbuilders')
    p.add_argument('video')
    p.add_argument('--guion', help='.txt con el texto exacto que se dice (corrige lo que whisper oye mal)')
    p.add_argument('--gritos', nargs='*', default=[], help='frases que van EN MAYÚSCULAS')
    p.add_argument('--sin-subs', nargs='*', default=[], help='tramos sin subtítulos, ej. 12.5-16')
    p.add_argument('--idioma', default='es')
    p.add_argument('--modelo', default='large-v3', help='modelo de whisper (large-v3, medium, small)')
    p.add_argument('--scribe', action='store_true', help='transcribir con ElevenLabs Scribe en vez de whisper')
    p.add_argument('--rehacer', action='store_true', help='volver a transcribir aunque exista el .subs.txt')
    p.add_argument('--muestra', type=float, help='solo sacar un cuadro PNG de prueba en ese segundo')
    p.add_argument('--salida', help='ruta del mp4 de salida')
    a = p.parse_args()

    video = os.path.abspath(a.video)
    if not os.path.exists(video):
        raise SystemExit('No existe ' + video)
    base = os.path.splitext(video)[0]
    txt = base + '.subs.txt'

    if os.path.exists(txt) and not a.rehacer:
        print('usando', os.path.basename(txt), '(ya existe; --rehacer para transcribir de nuevo)')
        ws = lee_txt(txt)
    else:
        print('transcribiendo con', 'Scribe' if a.scribe else 'whisper ' + a.modelo, '...')
        ws = scribe(video, a.idioma) if a.scribe else whisper(video, a.idioma, a.modelo)
        if a.guion:
            ws = con_guion(ws, io.open(a.guion, encoding='utf-8').read())
        guarda_txt(txt, ws)
        print('palabras guardadas en', txt)
    ws = aplica_gritos(ws, a.gritos)
    sin = [tuple(float(v) for v in s.split('-')) for s in a.sin_subs]

    W, H = tamano(video)
    tmp = tempfile.mkdtemp(prefix='subt_')
    try:
        # libass en Windows: rutas relativas y sin «:» → se trabaja dentro de la carpeta temporal
        shutil.copytree(FUENTES, os.path.join(tmp, 'fuentes'))
        n = ass(ws, W, H, sin, os.path.join(tmp, 'subs.ass'))
        shutil.copy(os.path.join(tmp, 'subs.ass'), base + '.subs.ass')
        vf = 'ass=subs.ass:fontsdir=fuentes'
        if a.muestra is not None:
            png = base + ' - muestra %.1fs.png' % a.muestra
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(a.muestra), '-copyts', '-i', video, '-vf', vf,
                            '-frames:v', '1', 'm.png'], cwd=tmp, check=True)
            shutil.move(os.path.join(tmp, 'm.png'), png)
            print('muestra:', png)
            return
        sal = os.path.abspath(a.salida) if a.salida else base + ' - subs.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', video, '-vf', vf + ',format=yuv420p', '-map', '0:v:0',
                        '-map', '0:a?', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'copy',
                        '-movflags', '+faststart', 'out.mp4'], cwd=tmp, check=True)
        shutil.move(os.path.join(tmp, 'out.mp4'), sal)
        print('listo:', sal, '·', n, 'subtítulos')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
