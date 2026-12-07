"""check_brief.py — lint de un brief antes de subirlo. uso: python3 check_brief.py <brief.md> [--ugc]"""
import re,sys,pathlib
p=pathlib.Path(sys.argv[1]); t=p.read_text(); ugc="--ugc" in sys.argv or "brief_ugc" in p.name; w=[]
if "{{" in t: w.append("placeholders sin reemplazar (ok antes de upload_batch; no ok en update_doc)")
if ugc:
    for s in ["Descripción general del contenido","DE QUÉ SE TRATA ESTE VIDEO","MODELO (CÓMO SE GRABA)","TOMAS COMPLEMENTARIAS","SCRIPT","VARIANTE A","VARIANTE B","VARIANTE C","CUERPO UNIVERSAL"]:
        if s not in t: w.append(f"falta sección UGC: {s}")
    for s in ["fórmula natural chilena","cañerías","marca Vitaly","MercadoLibre","1+1 gratis","24 horas"]:
        if s not in t: w.append(f"falta en el cierre UGC: '{s}'")
    for bad in ["45 días","marca chilena","empresa chica","[tu experiencia","Voz de la familia","Mamá, ¿"]:
        if bad in t: w.append(f"UGC: no va '{bad}'")
else:
    for s in ["Ficha del batch","Documentos base","Decisiones de adaptación","## HOOK","## LOGLINE","## STORYBOARD DE REFERENCIA","## FORMATO Y SPECS TÉCNICOS","## ESTRUCTURA NARRATIVA","Tomas que cambian de contenido","## ANCLAS DE CONSISTENCIA","## PROMPTS PARA IA","## NOTAS DE PRODUCCIÓN Y EDICIÓN","Brief estándar ·"]:
        if s not in t: w.append(f"falta sección: {s}")
    if "## VOICEOVER + SUBTÍTULOS" not in t and "## LETRA (CANCIÓN-NARRACIÓN)" not in t: w.append("falta VOICEOVER + SUBTÍTULOS o LETRA (CANCIÓN-NARRACIÓN)")
    if "![storyboard](frames/storyboard.jpg)" not in t or "![tomas](frames/tomas_a_regenerar.jpg)" not in t: w.append("faltan las 2 imágenes (storyboard / tomas_a_regenerar)")
    if not re.search(r"compras? (1|un frasco)[^\n]*(llevas|te llevas) (2|dos)",t,re.I): w.append("falta la oferta 'compras 1 llevas 2'")
    if not re.search(r"45 d[ií]as",t): w.append("falta '45 días de garantía'")
    for n in re.findall(r"(\d{2}) d[ií]as de garant",t):
        if n!="45": w.append(f"garantía de {n} días (debe ser 45)")
    if not re.search(r"20 gotas|veinte gotas|veinte gotitas",t,re.I): w.append("falta el ritual de 20 gotas en agua tibia")
    if "Pendientes de Thomas" not in t: w.append("falta 'Pendientes de Thomas'")
for bad,msg in [(r"\bVitali\b","'Vitali' (debe ser VITALY; 'Vitáli' solo en letras Suno)"),(r"bajo la lengua(?!\)| \(| →|” →|\" →| del original|, | / |\)| →)","'bajo la lengua' fuera de una decisión/qué cambia"),(r"\b70 ?%(?! off / | off\b|\")","'70 %' fuera de una decisión"),(r"registro ISP|laboratorio certificado","aval ISP/laboratorio"),(r"\bOzempic\b(?! →| se mantiene| handling| →)","fármaco por nombre (Ozempic)")]:
    for m in re.finditer(bad,t):
        line=t[:m.start()].count("\n")+1
        ctx=t.splitlines()[line-1]
        if any(k in ctx for k in ["→","Decisi","original","fuera","Fuera","no se dice","Fuera:","regla","nunca"]): continue
        w.append(f"L{line}: {msg}: …{ctx.strip()[:90]}…")
pat=r"Batch#\d+ - [^`\n]+ - v\d" + ("" if ugc else r"\.(mp4|wav)")
if not re.search(pat,t): w.append("filename de entrega sin el patrón 'Batch#N - nombre - v1'"+("" if ugc else ".mp4"))
print(f"{p.name}: {'OK' if not w else str(len(w))+' avisos'}")
for x in w: print(" -",x)
sys.exit(1 if w else 0)
