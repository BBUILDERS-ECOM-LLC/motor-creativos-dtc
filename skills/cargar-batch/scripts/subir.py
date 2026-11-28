"""subir.py — una carpeta de Drive por batch con la pieza final, el master, la referencia y el packshot.

uso:  python3 subir.py carga.json [--dry-run]

Dónde: dentro de CREATIVOS (config drive.creativos_folder_id). Si la carga trae «lote» (nombre o folder_id),
las carpetas de batch van dentro de esa carpeta de lote. Si el batch ya tiene carpeta (la creó el editor o
ClickUp), pásala en «carpeta_drive_id» y se usa esa.

Reanudable: antes de crear o subir busca por nombre; si Drive falla a mitad, vuelve a correrlo.
Escribe <caso>/BATCH_N/drive_ids.json (de ahí salen los links de la tarjeta). No toca permisos: los archivos
heredan los de la carpeta. --dry-run solo lee Drive y dice qué haría.
"""
import argparse, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cbconfig import cfg, leer_carga, dir_batch, producto, nombre_carpeta, drive_cliente

MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp", ".mp4": "video/mp4",
        ".mov": "video/quicktime", ".m4v": "video/mp4", ".wav": "audio/wav", ".mp3": "audio/mpeg", ".txt": "text/plain",
        ".srt": "text/plain", ".pdf": "application/pdf"}
KW = dict(supportsAllDrives=True)
FOLDER = "application/vnd.google-apps.folder"


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("carga"); a.add_argument("--dry-run", action="store_true")
    o = a.parse_args()
    c = leer_carga(o.carga)
    from googleapiclient.http import MediaFileUpload
    drive = drive_cliente()
    DRY = o.dry_run

    def esc(s):
        return s.replace("\\", "\\\\").replace("'", "\\'")

    def find(parent, name, mime=None):
        if parent is None:
            return None
        q = f"'{parent}' in parents and trashed=false and name='{esc(name)}'" + (f" and mimeType='{mime}'" if mime else "")
        r = drive.files().list(q=q, fields="files(id)", includeItemsFromAllDrives=True, **KW).execute()["files"]
        return r[0]["id"] if r else None

    def carpeta(parent, name):
        f = find(parent, name, FOLDER)
        if f:
            print(f"  carpeta ya existe: {name}"); return f
        if DRY:
            print(f"  CREARÍA carpeta: {name}"); return None
        f = drive.files().create(body={"name": name, "mimeType": FOLDER, "parents": [parent]}, fields="id", **KW).execute()["id"]
        print(f"  carpeta creada: {name}"); return f

    def subir(parent, path, name=None):
        p = pathlib.Path(path); name = name or p.name
        f = find(parent, name)
        if f:
            print(f"    ya está: {name}"); return f
        if DRY:
            print(f"    SUBIRÍA: {name} ({p.stat().st_size / 1024 ** 2:.1f} MB)"); return None
        media = MediaFileUpload(str(p), mimetype=MIME.get(p.suffix.lower(), "application/octet-stream"), resumable=True)
        f = drive.files().create(body={"name": name, "parents": [parent]}, media_body=media, fields="id", **KW).execute()["id"]
        print(f"    subido: {name}"); return f

    def copiar(parent, file_id, name):
        f = find(parent, name)
        if f:
            print(f"    ya está: {name}"); return f
        if DRY:
            print(f"    COPIARÍA dentro de la carpeta: {name}"); return None
        f = drive.files().copy(fileId=file_id, body={"name": name, "parents": [parent]}, fields="id", **KW).execute()["id"]
        print(f"    copiado: {name}"); return f

    raiz = cfg["drive"]["creativos_folder_id"]
    lote = c.get("lote") or {}
    padre = lote.get("folder_id") or (carpeta(raiz, lote["nombre"]) if lote.get("nombre") else raiz)
    if padre is None and DRY:
        print("  (la carpeta de lote todavía no existe: todo lo de abajo se crearía)")

    for b in c["batches"]:
        n = b["numero"]; d = dir_batch(n)
        mp = d / "manifest.json"
        if not mp.exists():
            sys.exit(f"batch #{n}: falta manifest.json. Corre antes preparar.py")
        man = json.loads(mp.read_text())
        nombre = nombre_carpeta(c, b)
        print(f"\nBATCH #{n}")
        if b.get("carpeta_drive_id"):
            F = b["carpeta_drive_id"]
            nombre = drive.files().get(fileId=F, fields="name", **KW).execute()["name"]
            print(f"  carpeta dada en la carga: {nombre}")
        else:
            F = carpeta(padre, nombre)
        ids = {"folder": F, "folder_name": nombre, "lote": padre if padre != raiz else None, "finales": [], "masters": [], "refs": [], "packshot": None}
        for p in man["piezas"]:
            fid = subir(F, p["final"]) if F or DRY else None
            ids["finales"].append({"nombre": p["nombre"], "id": fid, "tipo": p["tipo"], "nombre_ad": p.get("nombre_ad")})
            if p.get("master"):
                ids["masters"].append({"nombre": pathlib.Path(p["master"]).name, "id": subir(F, p["master"])})
        for r in man["referencias"]:
            item = {k: r.get(k) for k in ("marca", "ad_id", "nota", "url")}
            if r.get("archivo"):
                item.update({"nombre": r["nombre"], "id": subir(F, r["archivo"], r["nombre"])})
            elif r.get("drive_id"):
                meta = drive.files().get(fileId=r["drive_id"], fields="name,parents", **KW).execute()
                if F and F in meta.get("parents", []):
                    item.update({"nombre": meta["name"], "id": r["drive_id"]}); print(f"    referencia ya vive en la carpeta: {meta['name']}")
                else:
                    item.update({"nombre": meta["name"], "id": copiar(F, r["drive_id"], meta["name"])})
            elif r.get("url"):
                print("    ⚠ la referencia es solo un link externo: la casa la quiere DENTRO de la carpeta (bájala y pásala en «archivo»)")
            ids["refs"].append(item)
        prod = producto(b)
        pid = prod.get("packshot_file_id") or cfg["drive"].get("packshot_file_id")
        pname = prod.get("packshot_name") or cfg["drive"].get("packshot_name")
        if b.get("packshot", True) and pid and pname:
            ids["packshot"] = {"nombre": pname, "id": copiar(F, pid, pname)}
        if not DRY:
            (d / "drive_ids.json").write_text(json.dumps(ids, ensure_ascii=False, indent=1))
            print(f"  → https://drive.google.com/drive/folders/{F}")
    print("\n(dry-run: no se escribió nada en Drive ni en drive_ids.json)" if DRY else "\nListo: drive_ids.json escrito en cada BATCH_N/. Sigue tarjeta.py")


if __name__ == "__main__":
    main()
