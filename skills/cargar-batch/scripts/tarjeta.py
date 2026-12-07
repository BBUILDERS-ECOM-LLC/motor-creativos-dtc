"""tarjeta.py — arma el nombre y la descripción de cada tarjeta madre con el molde de la casa, y la revisa.

uso:  python3 tarjeta.py carga.json [--online] [--ensayo]

Lee la carga + <caso>/BATCH_N/manifest.json + drive_ids.json y escribe en cada BATCH_N/:
  tarjeta.md      la descripción (markdown) tal cual va a ClickUp
  tarjeta.json    {name, status, assignees, list_id, workspace_id}: los parámetros de clickup_create_task

Después la revisa. Si hay ERRORES no se carga nada: se corrige la carga y se vuelve a correr.
--online  comprueba además que la URL de destino responda.
--ensayo  permite armar la tarjeta sin haber subido a Drive (los links salen como PENDIENTE): solo para mostrar.
"""
import argparse, json, pathlib, re, sys, urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cbconfig import cfg, leer_carga, dir_batch, producto, nombre_tarjeta, HERE

ETAPAS = {"unaware", "problem", "solution", "product", "most"}
PEND = "PENDIENTE-SUBIR-A-DRIVE"


def furl(fid):
    return f"https://drive.google.com/file/d/{fid}/view" if fid else PEND


def link(url, texto=None):
    t = (texto or url).replace("_", "\\_") if texto else url
    return f"[{t}]({url})"


def render(tpl, val):
    out = []
    for line in tpl.splitlines():
        drop = False
        for k, opt in re.findall(r"\{\{(\w+)(\?)?\}\}", line):
            if not (val.get(k) or "") and not opt:
                drop = True
        if drop:
            continue
        out.append(re.sub(r"\{\{(\w+)\??\}\}", lambda m: str(val.get(m.group(1)) or ""), line))
    # un título que quedó sin contenido se va; las líneas en blanco repetidas se juntan
    limpio = []
    for i, line in enumerate(out):
        if line.startswith("#"):
            sig = next((x for x in out[i + 1:] if x.strip()), "")
            if not sig or sig.startswith("#") or sig.strip() == "* * *":
                continue
        if not line.strip() and limpio and not limpio[-1].strip():
            continue
        limpio.append(line)
    return "\n".join(limpio).strip() + "\n"


def cita(texto):
    parrafos = [p.strip() for p in texto.strip().split("\n\n") if p.strip()]
    lineas = []
    for i, p in enumerate(parrafos):
        if i:
            lineas.append(">")
        lineas += [f"> {l.strip()}" for l in p.splitlines()]
    return "\n".join(lineas)


def formato_largo(b, man):
    if b.get("formato_largo"):
        return b["formato_largo"]
    imgs = [p for p in man["piezas"] if p["tipo"] == "imagen"]; vids = [p for p in man["piezas"] if p["tipo"] == "video"]
    partes = []
    if imgs:
        partes.append(f"{len(imgs)} estática{'s' if len(imgs) > 1 else ''} {imgs[0]['aspecto']} · {imgs[0]['ancho']}×{imgs[0]['alto']}")
    if vids:
        v = vids[0]
        partes.append(f"{len(vids)} video{'s' if len(vids) > 1 else ''} {v['aspecto']} · {v['duracion']} · {v['ancho']}×{v['alto']} · {v['fps']:g} fps")
    return " + ".join(partes) or b["formato"].lower()


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("carga"); a.add_argument("--online", action="store_true"); a.add_argument("--ensayo", action="store_true")
    o = a.parse_args()
    c = leer_carga(o.carga)
    estados = cfg["clickup"].get("estados", {"lanzar": "launch ad", "revisar": "listo para revision", "idea": "idea aprobada"})
    clave = c.get("estado", "lanzar")
    if clave not in estados:
        sys.exit(f"carga.json: «estado» debe ser una de {list(estados)} (lanzar = pieza lista · revisar = falta QA · idea = solo la referencia)")
    tpl = (HERE / "assets" / ("plantilla_tarjeta_idea.md" if clave == "idea" else "plantilla_tarjeta.md")).read_text()
    garantia = cfg.get("garantia_dias")
    hay_error = False

    for b in c["batches"]:
        n = b["numero"]; d = dir_batch(n); E, W = [], []
        man = json.loads((d / "manifest.json").read_text()) if (d / "manifest.json").exists() else None
        if man is None:
            sys.exit(f"batch #{n}: falta manifest.json. Corre antes preparar.py")
        ids = json.loads((d / "drive_ids.json").read_text()) if (d / "drive_ids.json").exists() else None
        if ids is None:
            if not o.ensayo:
                sys.exit(f"batch #{n}: falta drive_ids.json. Corre antes subir.py (o usa --ensayo para solo mostrar la tarjeta)")
            ids = {"folder": None, "finales": [{"nombre": p["nombre"], "id": None, "tipo": p["tipo"], "nombre_ad": p.get("nombre_ad")} for p in man["piezas"]],
                   "masters": [{"nombre": pathlib.Path(p["master"]).name, "id": None} for p in man["piezas"] if p.get("master")],
                   "refs": [{**r, "id": None} for r in man["referencias"]], "packshot": {"nombre": "packshot", "id": None}}
        prod = producto(b); f = b.get("ficha", {})
        piezas = {p["nombre"]: p for p in man["piezas"]}

        # ---- bloque Drive ----
        L = [f"*   **Carpeta del batch:** {link('https://drive.google.com/drive/folders/' + ids['folder']) if ids.get('folder') else PEND}"]
        for fin in ids["finales"]:
            p = piezas.get(fin["nombre"], {})
            if fin["tipo"] == "imagen":
                et, spec = "Estática final (la que se sube a Meta)", f"{p.get('aspecto')} · {p.get('ancho')}×{p.get('alto')} · JPG"
            elif fin["tipo"] == "video":
                et, spec = "Video final (el que se sube a Meta)", f"{p.get('duracion')} · {p.get('ancho')}×{p.get('alto')} · {p.get('fps', 0):g} fps · {p.get('peso_mb')} MB"
            else:
                et, spec = "Anexo", ""
            L.append(f"*   **{et}:** {link(furl(fin['id']), fin['nombre'])}" + (f" · {spec}" if spec else ""))
        for m in ids.get("masters", []):
            medida = next((p.get("master_medida") for p in man["piezas"] if p.get("master") and pathlib.Path(p["master"]).name == m["nombre"]), None)
            L.append(f"*   **Master{' (' + medida + ')' if medida else ''}:** {link(furl(m['id']))}")
        for r in ids.get("refs", []):
            det = ", ".join(x for x in ((r.get("marca") or "").capitalize() + (f" `{r['ad_id']}`" if r.get("ad_id") else ""), r.get("nota")) if x)
            if r.get("id") or o.ensayo:
                L.append(f"*   **Referencia ({det}):** {link(furl(r.get('id')))}")
            elif r.get("url"):
                L.append(f"*   **Referencia ({det}):** {link(r['url'])}")
                W.append("la referencia es un link externo: la casa la quiere DENTRO de la carpeta del batch")
        for x in b.get("extras", []):
            L.append(f"*   **{x['etiqueta']}:** {link(x['url'])}")
        if ids.get("packshot"):
            L.append(f"*   **Packshot oficial:** {link(furl(ids['packshot'].get('id')))}")

        # ---- destino, copy, nombres ----
        dest = b.get("destino") or {}
        url = dest.get("url") or prod.get("pdp") or ""
        tipo_dest = dest.get("tipo", "PDP")
        copy = b.get("copy") or {}
        textos, titulos = copy.get("textos") or [], copy.get("titulos") or []
        bloque_copy = ""
        if textos or titulos:
            partes = [f"**Texto {i + 1}**\n{cita(t)}" for i, t in enumerate(textos)]
            partes.append("**Títulos:** " + " · ".join(f"«{t}»" for t in titulos))
            if copy.get("descripcion"):
                partes[-1] += f"\n**Descripción:** {copy['descripcion']}"
            bloque_copy = "\n\n".join(partes)
        ads = [fin["nombre_ad"] for fin in ids["finales"] if fin.get("nombre_ad")]
        camp = c.get("campana") or ""
        n_piezas = len([p for p in man["piezas"] if p["tipo"] != "anexo"])
        plural = n_piezas > 1
        titulo_estado = (f"{camp.title()} · " if camp else "") + (
            ("piezas TERMINADAS y revisadas · listas para lanzar" if plural else "pieza TERMINADA y revisada · lista para lanzar") if clave == "lanzar"
            else ("piezas terminadas · falta la revisión antes de lanzar" if plural else "pieza terminada · falta la revisión antes de lanzar"))
        conj = b.get("conjunto") or ((camp.title() + " · ") if camp else "") + b["concepto"]
        ojo = b.get("ojo") or []
        val = {
            "N": n, "DRIVE_LINEAS": "\n".join(L), "TITULO_ESTADO": titulo_estado,
            "OFERTA_LINEA": f"**Oferta ({c.get('oferta_fuente', 'la fijó el usuario')}):** {c['oferta']}" if c.get("oferta") else "",
            "PRODUCTO": prod.get("nombre_ficha") or prod["nombre"].title(), "AWARENESS": b["awareness"],
            "FORMATO_LARGO": formato_largo(b, man), "PLATAFORMA": b.get("plataforma", "Meta"), "TIPO": b.get("tipo", ""),
            "CONCEPTO": b["concepto"], "ANGULO": f.get("angulo"), "HIPOTESIS": f.get("hipotesis"), "AVATAR": f.get("avatar"),
            "SUB_AVATAR": f.get("sub_avatar"), "DESEO_MASIVO": f.get("deseo_masivo"), "VALENCE": f.get("valence"),
            "EMOCIONES": f.get("emociones"), "TIPO_DE_AD": f.get("tipo_de_ad"),
            "TEXTO_EN_PIEZA": b.get("texto_en_pieza"), "GUION": b.get("guion"), "QUE_CAMBIO": b.get("que_cambio"), "RELACION": b.get("relacion"),
            "OJO_BLOQUE": ("**Ojo al lanzar:**\n" + "\n".join(f"*   {x}" for x in ojo)) if ojo else "",
            "DESTINO_FUENTE": dest.get("fuente"), "DESTINO_TIPO": "directo a PDP" if tipo_dest.upper() == "PDP" else tipo_dest,
            "DESTINO_URL": url, "CTA": dest.get("cta") or prod.get("cta") or "Comprar", "DESTINO_NOTA": f" ({dest['nota']})" if dest.get("nota") else "",
            "NOMBRES_AD": " · ".join(f"`{x}`" for x in ads), "CONJUNTO": conj, "COPY_BLOQUE": bloque_copy,
            "CHECKLIST_EDITOR": (HERE / "assets" / "bloque_checklist_editor.md").read_text().strip().replace(
                "{{ARCHIVO}}", f"`Batch#{n} - nombre - v1` (el que fije el brief)") if clave == "idea" else "",
            "ARCHIVOS": "todo en la carpeta Drive del batch" + (f" · {b['archivos_extra']}" if b.get("archivos_extra") else ""),
        }
        md = render(tpl, val)
        nombre = nombre_tarjeta(c, b)
        asign = b.get("asignar") or c.get("asignar") or {}
        nombres_asig = asign.get("nombres") or []

        # ---- revisión ----
        if "{{" in md: E.append("quedó un placeholder sin reemplazar en la tarjeta")
        if not o.ensayo and PEND in md: E.append("hay archivos sin subir a Drive (corre subir.py sin --dry-run)")
        if not ids.get("folder") and not o.ensayo: E.append("sin carpeta de Drive")
        if not re.fullmatch(r"\s*((unaware|problem|solution|product|most)(\s+aware)?\s*(→|->)?\s*)+", b["awareness"].lower() + " "):
            W.append(f"awareness «{b['awareness']}»: la casa usa Unaware / Problem / Solution / Product / Most Aware (o un tramo con →)")
        for k in ("angulo", "hipotesis", "avatar"):
            if not f.get(k): E.append(f"ficha: falta «{k}»")
        for k in ("sub_avatar", "deseo_masivo", "valence", "emociones", "tipo_de_ad"):
            if clave != "idea" and not f.get(k): W.append(f"ficha: falta «{k}» (el molde lo lleva)")
        if clave != "idea":
            if not man["piezas"]: E.append("sin piezas")
            if not ids.get("refs") and "IDEACI" not in b["origen"].upper() and "PROPI" not in b["origen"].upper():
                W.append("sin referencia en la carpeta: si es imitación, la tarjeta no está completa sin el original")
            if not url: E.append("sin URL de destino")
            if not dest.get("fuente"): E.append("destino: falta «fuente» (quién lo decidió: «instrucción de X, dd-mm» o «propuesta: confirma X»). Si nadie lo decidió, pregunta antes de cargar")
            if clave == "lanzar":
                if len(textos) < 2 or len(titulos) < 2:
                    E.append(f"copy: van 2 textos + 2 títulos y hay {len(textos)} + {len(titulos)}. Sin copy el media buyer lo inventa: no puede ir a «{estados['lanzar']}»")
                if not ads: E.append("sin nombre de ad (no hay pieza de imagen o video)")
            for av in [x for p in man["piezas"] for x in p.get("avisos", [])]:
                W.append("pieza: " + av)
        if nombres_asig and not asign.get("lo_pidio"):
            E.append("asignación sin «lo_pidio»: solo se asigna cuando el usuario nombra a la persona. Si no la nombró, la tarjeta va sin asignar")
        cuerpo_copy = " ".join(textos + titulos + [copy.get("descripcion") or ""])
        todo = md + " " + nombre
        if re.search(r"\bVitali\b", todo): E.append("dice «Vitali»: se escribe Vitaly")
        for m in re.findall(r"(\d+)\s*d[ií]as de garant[ií]a", todo, re.I):
            if garantia and int(m) != int(garantia): E.append(f"garantía de {m} días: la de la casa es {garantia}")
        if re.search(r"bajo la lengua", todo, re.I): W.append("aparece «bajo la lengua»: el ritual es en un vaso de agua tibia")
        if re.search(r"\bISP\b", cuerpo_copy): W.append("el copy nombra el ISP")
        if re.search(r"\$\s?\d", cuerpo_copy): W.append("el copy lleva un precio en pesos: confirma que la oferta lo permite")
        for r in man["referencias"]:
            if r.get("marca") and re.search(re.escape(r["marca"]), cuerpo_copy, re.I): E.append(f"el copy nombra a la competencia ({r['marca']})")
        for t in titulos:
            if len(t) > 60: W.append(f"título de {len(t)} caracteres (Meta corta cerca de 40): «{t[:40]}…»")
        if len(nombre) > 300: W.append(f"el nombre de la tarjeta tiene {len(nombre)} caracteres")
        if o.online and url:
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                code = urllib.request.urlopen(req, timeout=25).getcode()
                if code != 200: E.append(f"la URL de destino responde {code}")
            except Exception as e:
                E.append(f"la URL de destino no responde ({str(e)[:80]})")

        (d / "tarjeta.md").write_text(md)
        params = {"name": nombre, "status": estados[clave], "assignees": nombres_asig, "asignar_lo_pidio": asign.get("lo_pidio"),
                  "list_id": b.get("list_id") or cfg["clickup"]["list_id"], "workspace_id": cfg["clickup"]["workspace_id"],
                  "markdown_file": str(d / "tarjeta.md")}
        (d / "tarjeta.json").write_text(json.dumps(params, ensure_ascii=False, indent=1))
        print(f"\nBATCH #{n} → {d / 'tarjeta.md'}")
        print(f"  nombre:   {nombre}")
        print(f"  estado:   {estados[clave]}   ·   asignar: {', '.join(nombres_asig) if nombres_asig else '— (sin asignar)'}")
        print(f"  destino:  {url}   ·   ads: {', '.join(ads) or '—'}")
        for x in E: print(f"  ERROR  {x}")
        for x in W: print(f"  aviso  {x}")
        hay_error = hay_error or bool(E)

    if hay_error:
        print("\nHay ERRORES: corrige la carga y vuelve a correr. No crees tarjetas con errores.")
        sys.exit(1)
    print("\nSin errores. Crea cada tarjeta con clickup_create_task usando tarjeta.json (name, status, assignees, list_id, workspace_id) "
          "y el contenido de tarjeta.md como markdown_description, tal cual.")


if __name__ == "__main__":
    main()
