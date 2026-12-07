"""letra_build.py — arma el Doc de letra (comentada + limpia para Suno) desde una lista de versos.
build(out_md, head_md, verses, mapa_md) ; verses = [(header, suno_tag, [lines]), ...]"""
import re
def clean(l): return re.sub(r"\s+"," ",l.replace(" — "," ").replace("…","...")).strip()
def build(out_md, head_md, verses, mapa_md=""):
    commented="\n\n".join(f"**[{h}]**\n"+"\n".join(ls) for h,_,ls in verses)
    suno="[Intro]\n\n"+"\n\n".join(f"[{tag}]\n"+"\n".join(clean(l) for l in ls) for _,tag,ls in verses)
    words=len(re.findall(r"\w+",suno,flags=re.U))
    md=head_md.replace("{{WORDS}}",str(words))+"**[Intro]** (≤ 2 s instrumental)\n\n"+commented+"\n\n## Letra para pegar en Suno (limpia)\n\n"+suno+"\n"+mapa_md
    open(out_md,"w").write(md); return words
