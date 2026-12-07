#!/bin/zsh
# pipeline.sh <num> <adid> <paso_sheet_s> [scratch_dir]
# Transcribe (Whisper), detecta cortes, saca frames medios, grillas y contact sheet del original de un batch.
set -o nonomatch 2>/dev/null
HERE=$(cd "$(dirname "$0")" && pwd)
n=$1; adid=$2; step=${3:-1}
R=$(/usr/bin/python3 "$HERE/bbconfig.py" caso_dir); COMP=$(/usr/bin/python3 "$HERE/bbconfig.py" competidor_default); WM=$(/usr/bin/python3 "$HERE/bbconfig.py" whisper_model)
S=${4:-${S:-$(/usr/bin/python3 "$HERE/bbconfig.py" scratch_dir)}}; mkdir -p "$S"; B="$S/b$n"; mkdir -p "$B"
REF="$R/BATCH_$n/referencias/ref_V1_${COMP}_$adid.mp4"
SRC=$(find ~/Downloads -iname "*$adid*.mp4" 2>/dev/null | head -1)
if [ -L "$REF" ]; then mv "$REF" "$B/old_symlink"; echo "$n symlink apartado"; fi
if [ ! -f "$REF" ] && [ -n "$SRC" ]; then mkdir -p "$R/BATCH_$n/referencias"; cp "$SRC" "$REF"; echo "$n copiado desde Downloads"; fi
[ -f "$REF" ] || { echo "NO REF $n: falta $REF (bájalo a ~/Downloads con el adID en el nombre)"; exit 1; }
if [ ! -x "$S/wvenv/bin/python" ]; then echo "creando wvenv…"; /usr/bin/python3 -m venv "$S/wvenv" && "$S/wvenv/bin/pip" -q install faster-whisper; fi
cp "$REF" "$B/ref.mp4"; cd "$B"
ffprobe -v error -show_entries format=duration:stream=width,height -of default=nw=1 ref.mp4
ffmpeg -y -v error -i ref.mp4 -vn -ac 1 -ar 16000 audio.wav
cat > tx.py <<PY
import json
from faster_whisper import WhisperModel
m=WhisperModel("$WM",device="cpu",compute_type="int8")
segs,info=m.transcribe("audio.wav",beam_size=5,vad_filter=True,word_timestamps=True)
out=[]
with open("tx.txt","w") as f:
    for s in segs:
        out.append({"start":s.start,"end":s.end,"text":s.text,"words":[{"w":w.word,"s":w.start,"e":w.end} for w in (s.words or [])]})
        f.write(f"[{int(s.start//60)}:{s.start%60:04.1f}-{int(s.end//60)}:{s.end%60:04.1f}] {s.text.strip()}\n")
json.dump(out,open("tx.json","w"),ensure_ascii=False)
print("lang",info.language,"segments",len(out),"duration",info.duration)
PY
"$S/wvenv/bin/python" tx.py 2>&1 | grep -v -i -E "warning|mel"
ffmpeg -v info -i ref.mp4 -vf "select='gt(scene,0.12)',showinfo" -an -f null - 2> showinfo.log
grep -o "pts_time:[0-9.]*" showinfo.log | cut -d: -f2 > cuts_raw.txt
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ref.mp4); N=$(python3 -c "import math;print(math.ceil($D/$step))"); ROWS=$(python3 -c "import math;print(math.ceil($N/10))")
ffmpeg -y -v error -i ref.mp4 -vf "fps=1/$step,scale=180:-1,drawtext=fontfile=/System/Library/Fonts/Helvetica.ttc:text='%{pts\:hms}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.7,tile=10x${ROWS}" sheet.jpg
/usr/bin/python3 - <<'PY'
import subprocess,os,statistics
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",15)
cuts=[float(x) for x in open("cuts_raw.txt") if x.strip()]
D=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0","ref.mp4"],capture_output=True,text=True).stdout.strip())
m=[]
for c in cuts:
    if not m or c-m[-1]>=0.4: m.append(c)
if m and D-m[-1]<0.3: m.pop()   # una cola < 0,3 s se funde con la toma anterior
b=[0.0]+m+[D]; shots=[(b[i],b[i+1]) for i in range(len(b)-1)]
open("shots.txt","w").write("\n".join(f"{s:.2f} {e:.2f}" for s,e in shots))
print("raw",len(cuts),"shots",len(shots),"median",round(statistics.median(e-s for s,e in shots),2))
os.makedirs("fr",exist_ok=True); tiles=[]
for i,(s,e) in enumerate(shots,1):
    p=f"fr/mid_{i:03d}.jpg"
    if not os.path.exists(p): subprocess.run(["ffmpeg","-y","-v","error","-ss",f"{(s+e)/2:.2f}","-i","ref.mp4","-frames:v","1","-q:v","4",p],check=True)
    im=Image.open(p).convert("RGB").resize((150,267)); d=ImageDraw.Draw(im); d.rectangle((0,0,150,18),fill="black"); d.text((2,1),f"#{i} {int(s//60)}:{s%60:04.1f} {e-s:.1f}",fill="yellow",font=F); tiles.append(im)
cols=10; rows=(len(tiles)+cols-1)//cols
G=Image.new("RGB",(cols*150,rows*267),"white")
for i,t in enumerate(tiles): G.paste(t,((i%cols)*150,(i//cols)*267))
n=max(1,(rows+12)//13); per=(rows+n-1)//n
for k in range(n):
    y0=k*per*267; y1=min((k+1)*per*267,rows*267)
    if y0<y1: G.crop((0,y0,cols*150,y1)).save(f"shots_part{k+1}.jpg",quality=85)
im=Image.open("sheet.jpg"); w,h=im.size; srows=h//320; m_=max(1,(srows+5)//6); per=(srows+m_-1)//m_
for k in range(m_):
    y0=k*per*320; y1=min((k+1)*per*320,h)
    if y0<y1: im.crop((0,y0,w,y1)).save(f"sheet_part{k+1}.jpg",quality=85)
print("grid rows",rows,"sheet rows",srows,"parts",n,m_)
PY
echo "done $n"
