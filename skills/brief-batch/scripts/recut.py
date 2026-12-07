"""recut.py — inserta cortes manuales en shots.txt y regenera fr/mid_NNN.jpg + grilla.
uso: python3 recut.py <scratch_dir> <t1> <t2> ..."""
import sys,os,subprocess,shutil
from PIL import Image,ImageDraw,ImageFont
S=sys.argv[1]; cuts=sorted(float(x) for x in sys.argv[2:])
shots=[tuple(map(float,l.split())) for l in open(f"{S}/shots.txt")]
b=sorted(set([s for s,_ in shots]+[shots[-1][1]]+cuts))
shots=[(b[i],b[i+1]) for i in range(len(b)-1)]
open(f"{S}/shots.txt","w").write("\n".join(f"{s:.2f} {e:.2f}" for s,e in shots))
shutil.rmtree(f"{S}/fr",ignore_errors=True); os.makedirs(f"{S}/fr")
F=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",15); tiles=[]
for i,(s,e) in enumerate(shots,1):
    p=f"{S}/fr/mid_{i:03d}.jpg"
    subprocess.run(["ffmpeg","-y","-v","error","-ss",f"{(s+e)/2:.2f}","-i",f"{S}/ref.mp4","-frames:v","1","-q:v","4",p],check=True)
    im=Image.open(p).convert("RGB").resize((150,267)); d=ImageDraw.Draw(im); d.rectangle((0,0,150,18),fill="black"); d.text((2,1),f"#{i} {int(s//60)}:{s%60:04.1f} {e-s:.1f}",fill="yellow",font=F); tiles.append(im)
cols=10; rows=(len(tiles)+cols-1)//cols
G=Image.new("RGB",(cols*150,rows*267),"white")
for i,t in enumerate(tiles): G.paste(t,((i%cols)*150,(i//cols)*267))
n=max(1,(rows+12)//13); per=(rows+n-1)//n
for k in range(n):
    y0=k*per*267; y1=min((k+1)*per*267,rows*267)
    if y0<y1: G.crop((0,y0,cols*150,y1)).save(f"{S}/shots_part{k+1}.jpg",quality=85)
print("shots",len(shots))
