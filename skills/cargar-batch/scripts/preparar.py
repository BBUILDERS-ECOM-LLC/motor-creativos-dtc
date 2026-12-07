"""preparar.py — deja cada pieza terminada con el nombre y el tamaño de la casa, y arma el manifiesto del batch.

uso:  python3 preparar.py carga.json [--lufs]

Por batch escribe en <caso>/BATCH_N/:
  entrega/<Batch#N - [E1 ]nombre - v1.jpg|mp4>     la pieza que se sube a Meta (el nombre del ad será este mismo)
  entrega/<… (master).png>                         el original, cuando era más grande o venía en PNG
  entrega/_hoja_<nombre>.jpg                       hoja de cuadros de cada video, para mirarlo antes de cargar
  referencias/ref_<E1|V1>_<marca>_<adID>.<ext>     la referencia, con el nombre de la casa
  manifest.json                                    medidas, peso, duración y avisos

No recorta, no rellena y no recodifica video: si la proporción no calza con la declarada se detiene y lo dice,
porque un recorte silencioso se come el texto del borde y nadie lo ve hasta que el ad está al aire.
"""
import argparse, json, pathlib, shutil, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cbconfig import cfg, leer_carga, dir_batch, tipo_de, nombre_base, codigo_pieza, limpiar_nombre

FORMATOS = {k: tuple(v) for k, v in cfg.get("formatos", {"4:5": [1080, 1350], "9:16": [1080, 1920], "1:1": [1080, 1080], "16:9": [1920, 1080]}).items()}
TOL = 0.015


def aspecto_de(w, h, declarado=None):
    if declarado:
        if declarado not in FORMATOS:
            sys.exit(f"aspecto «{declarado}» no está en config.formatos ({', '.join(FORMATOS)})")
        tw, th = FORMATOS[declarado]
        if abs(w / h - tw / th) / (tw / th) > TOL:
            return None
        return declarado
    mejor = min(FORMATOS, key=lambda k: abs(w / h - FORMATOS[k][0] / FORMATOS[k][1]))
    tw, th = FORMATOS[mejor]
    return mejor if abs(w / h - tw / th) / (tw / th) <= TOL else None


def prep_imagen(src, out_dir, base, declarado):
    from PIL import Image
    im = Image.open(src)
    w, h = im.size
    asp = aspecto_de(w, h, declarado)
    if not asp:
        sys.exit(f"{src.name}: mide {w}×{h} y no calza con {declarado or 'ningún formato de la casa'} "
                 f"({', '.join(f'{k} {v[0]}×{v[1]}' for k, v in FORMATOS.items())}). No la recorto: corrige la pieza o el aspecto declarado.")
    tw, th = FORMATOS[asp]
    avisos = []
    final = out_dir / f"{base}.jpg"
    master = None
    if (w, h) == (tw, th) and src.suffix.lower() in (".jpg", ".jpeg"):
        shutil.copy2(src, final)                                    # ya está lista: no se recomprime
    else:
        rgb = im.convert("RGB")
        if w >= tw:
            rgb = rgb.resize((tw, th), Image.LANCZOS) if (w, h) != (tw, th) else rgb
        else:
            avisos.append(f"mide {w}×{h}, menos que los {tw}×{th} de la casa: se deja en su tamaño (no se agranda)")
        rgb.save(final, quality=95, subsampling=0, optimize=True)
        if w > tw or src.suffix.lower() != ".jpg":
            master = out_dir / f"{base} (master){src.suffix.lower()}"
            shutil.copy2(src, master)
    fw, fh = Image.open(final).size
    return {"final": str(final), "nombre": final.name, "ancho": fw, "alto": fh, "aspecto": asp,
            "peso_kb": round(final.stat().st_size / 1024), "master": str(master) if master else None,
            "master_medida": f"{src.suffix.lower().lstrip('.').upper()} {w}×{h}" if master else None, "avisos": avisos}


def ffprobe(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)],
                             capture_output=True, text=True, check=True).stdout
    except FileNotFoundError:
        sys.exit("falta ffprobe en el PATH (viene con ffmpeg): sin él no puedo medir los videos")
    return json.loads(out)


def prep_video(src, out_dir, base, declarado, lufs):
    info = ffprobe(src)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        sys.exit(f"{src.name}: no trae pista de video")
    w, h = int(v["width"]), int(v["height"])
    rot = str((v.get("side_data_list") or [{}])[0].get("rotation", v.get("tags", {}).get("rotate", "0")))
    if rot.lstrip("-") in ("90", "270"):
        w, h = h, w
    num, den = (v.get("avg_frame_rate") or "0/1").split("/")
    fps = round(float(num) / float(den), 2) if float(den) else 0
    dur = round(float(info["format"].get("duration", 0)), 2)
    avisos = []
    asp = aspecto_de(w, h, declarado)
    if not asp:
        sys.exit(f"{src.name}: mide {w}×{h} y no calza con {declarado or 'ningún formato de la casa'}. No recodifico: pide el export correcto.")
    tw, th = FORMATOS[asp]
    if (w, h) != (tw, th):
        avisos.append(f"mide {w}×{h}; la casa entrega {tw}×{th}")
    if not 29 <= fps <= 31:
        avisos.append(f"va a {fps} fps; la casa entrega a 30")
    if v.get("codec_name") != "h264":
        avisos.append(f"códec {v.get('codec_name')}: Meta lo acepta, pero la casa entrega H.264")
    if not a:
        avisos.append("NO TRAE AUDIO")
    peso = pathlib.Path(src).stat().st_size
    if peso > 4 * 1024 ** 3:
        avisos.append("pesa más de 4 GB: Meta lo rechaza")
    final = out_dir / f"{base}{src.suffix.lower()}"
    if not final.exists() or final.stat().st_size != peso:
        shutil.copy2(src, final)
    loud = None
    if lufs and a:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        for line in r.splitlines()[::-1]:
            if line.strip().startswith("I:"):
                loud = float(line.split("I:")[1].split("LUFS")[0]); break
        if loud is not None and abs(loud + 14) > 2:
            avisos.append(f"sonoridad {loud} LUFS; la casa entrega a −14")
    hoja = out_dir / f"_hoja_{limpiar_nombre(base)}.jpg"
    paso = max(1, int(dur // 24) or 1)
    filas = max(1, -(-int(dur // paso + 1) // 6))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf",
                    f"fps=1/{paso},scale=240:-1,tile=6x{min(filas, 8)}", "-frames:v", "1", "-q:v", "4", str(hoja)], capture_output=True)
    m, s = divmod(int(round(dur)), 60)
    return {"final": str(final), "nombre": final.name, "ancho": w, "alto": h, "aspecto": asp, "fps": fps, "duracion_s": dur,
            "duracion": f"{m}:{s:02d}", "codec": v.get("codec_name"), "audio": bool(a), "lufs": loud,
            "peso_mb": round(peso / 1024 ** 2, 1), "hoja": str(hoja) if hoja.exists() else None, "master": None, "avisos": avisos}


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("carga"); a.add_argument("--lufs", action="store_true", help="mide la sonoridad de los videos (tarda)")
    o = a.parse_args()
    c = leer_carga(o.carga)
    total_avisos = 0
    for b in c["batches"]:
        d = dir_batch(b["numero"]); ent = d / "entrega"; refd = d / "referencias"
        ent.mkdir(exist_ok=True); refd.mkdir(exist_ok=True)
        man = {"batch": b["numero"], "piezas": [], "referencias": []}
        print(f"\nBATCH #{b['numero']} · {b['concepto']}")
        if not b.get("piezas") and c.get("estado", "lanzar") != "idea":
            sys.exit(f"batch #{b['numero']}: sin «piezas». Si todavía no hay pieza terminada, la carga va con \"estado\": \"idea\" (lee references/referencia-sin-producir.md)")
        for i, p in enumerate(b.get("piezas") or []):
            src = pathlib.Path(p["archivo"]).expanduser()
            if not src.exists():
                sys.exit(f"batch #{b['numero']}: no existe {src}")
            t = tipo_de(src); base = nombre_base(b, i, p)
            if t == "imagen":
                r = prep_imagen(src, ent, base, p.get("aspecto"))
            elif t == "video":
                r = prep_video(src, ent, base, p.get("aspecto"), o.lufs)
            else:
                final = ent / f"{base}{src.suffix.lower()}"; shutil.copy2(src, final)
                r = {"final": str(final), "nombre": final.name, "master": None, "avisos": []}
            r.update({"tipo": t, "codigo": codigo_pieza(b, i, p), "fuente": str(src), "nombre_ad": pathlib.Path(r["nombre"]).stem if t != "anexo" else None})
            man["piezas"].append(r)
            medida = f"{r.get('ancho')}×{r.get('alto')}" if r.get("ancho") else ""
            extra = f" · {r['duracion']} · {r['fps']} fps · {r['peso_mb']} MB" if t == "video" else (f" · {r['peso_kb']} KB" if t == "imagen" else "")
            print(f"  {t:6} {r['nombre']}  {medida}{extra}")
            for av in r["avisos"]:
                total_avisos += 1; print(f"         ⚠ {av}")
        for j, ref in enumerate(b.get("referencias") or []):
            item = {k: ref.get(k) for k in ("marca", "ad_id", "nota", "drive_id", "url")}
            if ref.get("archivo"):
                src = pathlib.Path(ref["archivo"]).expanduser()
                if not src.exists():
                    sys.exit(f"batch #{b['numero']}: no existe la referencia {src}")
                cod = ref.get("codigo") or (("E" if tipo_de(src) == "imagen" else "V") + str(j + 1))
                nombre = f"ref_{cod}_{limpiar_nombre(ref.get('marca', 'referencia')).lower().replace(' ', '-')}_{ref.get('ad_id', j + 1)}{src.suffix.lower()}"
                dst = refd / nombre
                if not dst.exists() or dst.stat().st_size != src.stat().st_size:
                    shutil.copy2(src, dst)
                item.update({"archivo": str(dst), "nombre": nombre})
                print(f"  ref    {nombre}")
            man["referencias"].append(item)
        (d / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1))
    print(f"\nListo. {total_avisos} aviso(s). Ahora MIRA cada pieza de entrega/ (y las hojas de los videos) antes de subir nada.")


if __name__ == "__main__":
    main()
