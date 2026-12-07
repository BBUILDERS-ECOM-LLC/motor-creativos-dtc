"""build_batch.py — lista_de_tomas.csv + storyboard + grilla de tomas que cambian, desde shots.txt y fr/mid_NNN.jpg
uso: python3 build_batch.py <scratch_dir> <repo_batch_dir> <spec.json>
spec: {"beats":[["H1",1,1],...], "bottle":[2,38,...], "ritual":[39,41], "herbs":{13:"...",...}, "notes":{"default":"...","bottle":"...","ritual":"...","avatar":"..."}, "storyboard":[[1,"H1 · 0:00"],...], "grid":[2,13,...]}"""
import csv,json,os,sys
from PIL import Image,ImageDraw,ImageFont
S,R,spec=sys.argv[1],sys.argv[2],json.load(open(sys.argv[3]))
os.makedirs(f"{R}/frames",exist_ok=True)
shots=[tuple(map(float,l.split())) for l in open(f"{S}/shots.txt")]
def _mid(i): s,e=shots[i-1]; return (s+e)/2
def _in_ranges(i,ranges): return any(a<=_mid(i)<b for a,b in ranges)
def beat(i):
    if "beats_by_time" in spec:
        m=_mid(i)
        for b,a,z in spec["beats_by_time"]:
            if a<=m<z: return b
        return spec["beats_by_time"][-1][0]
    for b,a,z in spec["beats"]:
        if a<=i<=z: return b
    return "?"
# time-range helpers: expand ranges into shot index sets
if "bottle_ranges" in spec: spec["bottle"]=sorted(set(spec.get("bottle",[]))|{i for i in range(1,len(shots)+1) if _in_ranges(i,spec["bottle_ranges"])})
if "ritual_ranges" in spec: spec["ritual"]=sorted(set(spec.get("ritual",[]))|{i for i in range(1,len(shots)+1) if _in_ranges(i,spec["ritual_ranges"])})
if "extra_ranges" in spec:
    spec.setdefault("extra",{})
    for a,b,note in spec["extra_ranges"]:
        for i in range(1,len(shots)+1):
            if a<=_mid(i)<b and str(i) not in spec["extra"]: spec["extra"][str(i)]=note
if "beats_by_time" in spec and "beats" not in spec:
    spec["beats"]=[]
    cur=None
    for i in range(1,len(shots)+1):
        b=beat(i)
        if cur and cur[0]==b: cur[2]=i
        else:
            cur=[b,i,i]; spec["beats"].append(cur)
if "storyboard_times" in spec:
    def near(t): return min(range(1,len(shots)+1),key=lambda i:abs(_mid(i)-t))
    spec["storyboard"]=[[near(t),lab] for t,lab in spec["storyboard_times"]]
if "grid_times" in spec:
    def near2(t): return min(range(1,len(shots)+1),key=lambda i:abs(_mid(i)-t))
    spec["grid"]=sorted(set(near2(t) for t in spec["grid_times"]))
def tc(t): return f"{int(t//60)}:{t%60:04.1f}"
bottle=set(spec["bottle"]); ritual=set(spec.get("ritual",[])); herbs={int(k):v for k,v in spec.get("herbs",{}).items()}; extra={int(k):v for k,v in spec.get("extra",{}).items()}
N=spec["notes"]
rows=[["#","Beat","Entrada","Salida","Dur (s)","Frasco","Camino (sugerido)","Estado","Qué cambia"]]
count={}
for i,(s,e) in enumerate(shots,1):
    b=beat(i); count[b]=count.get(b,0)+1
    if i in ritual: cam,qc="Toma nueva",N["ritual"]
    elif i in herbs: cam,qc="Keyframe → i2v",herbs[i]
    elif i in extra: cam,qc="Keyframe → i2v",extra[i]
    elif i in bottle: cam,qc="Keyframe → i2v",N["bottle"]
    else: cam,qc="Re-render",N["default"]
    rows.append([i,b,tc(s),tc(e),round(e-s,2),"sí" if (i in bottle or i in ritual) else "",cam,"Pendiente",qc])
csv.writer(open(f"{R}/lista_de_tomas.csv","w",newline="")).writerows(rows)
print("tomas",len(shots),"frasco",len(bottle|ritual),{b:count.get(b,0) for b,_,_ in spec["beats"]})
for b,a,z in spec["beats"]: print(b,tc(shots[a-1][0]),tc(shots[z-1][1]),z-a+1)
F=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",22)
def mid(i): return Image.open(f"{S}/fr/mid_{i:03d}.jpg").convert("RGB")
def lab(im,t,w):
    im=im.resize((w,int(im.size[1]*w/im.size[0]))); d=ImageDraw.Draw(im); d.rectangle((0,0,w,32),fill="black"); d.text((6,5),t,fill="yellow",font=F); return im
sb=[lab(mid(i),t,300) for i,t in spec["storyboard"]]; th=sb[0].size[1]
G=Image.new("RGB",(len(sb)*306-6,th),"white")
for k,t in enumerate(sb): G.paste(t,(k*306,0))
G.save(f"{R}/frames/storyboard.jpg",quality=88)
g=[lab(mid(i),f"#{i} · {tc(shots[i-1][0])}",240) for i in spec["grid"]]; th=g[0].size[1]; cols=min(10,len(g)); rows_=(len(g)+cols-1)//cols
G=Image.new("RGB",(cols*246-6,rows_*(th+6)-6),"white")
for k,t in enumerate(g): G.paste(t,((k%cols)*246,(k//cols)*(th+6)))
G.save(f"{R}/frames/tomas_a_regenerar.jpg",quality=88); print("frames ok")
