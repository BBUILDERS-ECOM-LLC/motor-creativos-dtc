"""cbconfig.py — config y utilidades comunes de la skill cargar-batch.

La config hereda de ../brief-batch/config.local.json (si la skill hermana está al lado) y se pisa con la propia.
Uso en scripts:  from cbconfig import cfg, secreto, leer_carga, dir_batch, ...
CLI:             python3 cbconfig.py [clave.subclave]     (imprime la config resuelta; nunca imprime llaves)
"""
import json, os, pathlib, re, sys, unicodedata

HERE = pathlib.Path(__file__).resolve().parent.parent


def _read(p):
    try:
        return json.loads(pathlib.Path(p).read_text())
    except FileNotFoundError:
        return None


def _merge(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def _load():
    base, fuentes = {}, []
    hermana = HERE.parent / "brief-batch"
    for name in ("config.local.json", "config.local.example.json"):
        c = _read(hermana / name)
        if c:
            base = c; fuentes.append(str(hermana / name)); break
    propia = None
    for name in ("config.local.json", "config.local.example.json"):
        c = _read(HERE / name)
        if c:
            propia = c; fuentes.append(str(HERE / name)); break
    if propia is None and not base:
        sys.exit("cargar-batch: falta config.local.json (copia config.local.example.json y revisa rutas e IDs)")
    c = _merge(base, propia or {})
    c.pop("_comment", None)
    c["_source"] = fuentes
    for k in ("repo_root", "service_account_json", "secrets_env", "scratch_dir"):
        if k in c:
            c[k] = os.path.expanduser(c[k])
    c["caso_dir"] = str(pathlib.Path(c["repo_root"]) / c["caso"])
    if os.environ.get("CB_CASO_DIR"):            # ensayos y pruebas: trabajar fuera del repo sin tocar la config
        c["caso_dir"] = os.path.expanduser(os.environ["CB_CASO_DIR"])
    c["skill_dir"] = str(HERE)
    return c


cfg = _load()


def secreto(nombre):
    """Lee una llave del entorno o del archivo de secretos. Nunca se imprime. None si no está."""
    if not nombre:
        return None
    if os.environ.get(nombre):
        return os.environ[nombre]
    p = cfg.get("secrets_env")
    if not p or not os.path.exists(p):
        return None
    for line in open(p):
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.replace("export ", "", 1).split("=", 1)
            if k.strip() == nombre:
                return v.strip().strip('"').strip("'")
    return None


# ---------- la carga (carga.json) ----------

def leer_carga(path):
    p = pathlib.Path(path).expanduser()
    c = json.loads(p.read_text())
    c["_path"] = str(p.resolve())
    if not c.get("batches"):
        sys.exit("carga.json: falta la lista «batches»")
    for b in c["batches"]:
        if not isinstance(b.get("numero"), int):
            sys.exit("carga.json: cada batch necesita «numero» (entero). Córrelo después de numero.py")
        if b.get("producto") not in cfg.get("productos", {}):
            sys.exit(f"carga.json: batch #{b.get('numero')}: producto «{b.get('producto')}» no está en config.productos "
                     f"({', '.join(cfg.get('productos', {}))})")
    nums = [b["numero"] for b in c["batches"]]
    if len(nums) != len(set(nums)):
        sys.exit("carga.json: hay números de batch repetidos dentro de la misma carga")
    return c


def dir_batch(n):
    d = pathlib.Path(cfg["caso_dir"]) / f"BATCH_{n}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def producto(b):
    return cfg["productos"][b["producto"]]


# ---------- nombres ----------

def sin_tildes(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(ch for ch in s if not unicodedata.combining(ch)).replace("ñ", "n").replace("Ñ", "N")


def limpiar_nombre(s):
    """Nombre seguro para archivo y para el nombre del ad en Meta: sin tildes (si la config lo pide) ni caracteres de ruta."""
    if cfg.get("nombres_sin_tildes", True):
        s = sin_tildes(s)
    s = re.sub(r'[\\/:*?"<>|«»¿¡]', "", s)
    return re.sub(r"\s+", " ", s).strip()


def tipo_de(path):
    ext = pathlib.Path(path).suffix.lower()
    if ext in (".png", ".jpg", ".jpeg", ".webp"):
        return "imagen"
    if ext in (".mp4", ".mov", ".m4v"):
        return "video"
    if ext in (".wav", ".mp3", ".txt", ".srt", ".pdf"):
        return "anexo"
    sys.exit(f"no sé qué tipo de pieza es {path} (extensiones: png/jpg/webp · mp4/mov · wav/mp3/txt/srt/pdf)")


def codigo_pieza(b, i, pieza):
    """E1, E2… para estáticas (siempre); V1, V2… para videos solo si el batch trae más de una pieza de video."""
    if pieza.get("codigo") is not None:
        return pieza["codigo"]
    t = tipo_de(pieza["archivo"])
    del_tipo = [p for p in b["piezas"] if tipo_de(p["archivo"]) == t]
    k = del_tipo.index(pieza) + 1
    if t == "imagen":
        return f"E{k}"
    if t == "video":
        return f"V{k}" if len(del_tipo) > 1 else ""
    return ""


def nombre_base(b, i, pieza):
    cod = codigo_pieza(b, i, pieza)
    nombre = limpiar_nombre(pieza["nombre"])
    v = pieza.get("version", 1)
    return f"Batch#{b['numero']} - {cod + ' ' if cod else ''}{nombre} - v{v}"


def nombre_carpeta(c, b):
    partes = [f"BATCH #{b['numero']}", producto(b)["nombre"], b["concepto"].upper(), b["formato"].upper(), b["origen"].upper()]
    if c.get("campana"):
        partes.append(c["campana"].upper())
    return " · ".join(p for p in partes if p)


def nombre_tarjeta(c, b):
    cola = " · ".join(p for p in (b["formato"].upper(), b["origen"].upper(), (c.get("campana") or "").upper()) if p)
    nota = f" ({b['titular_nota'].upper()})" if b.get("titular_nota") else ""
    return f"BATCH #{b['numero']} · {producto(b)['nombre']} | {b['awareness'].upper()} | «{b['titular']}»{nota} | {cola} | {b.get('plataforma_corta', 'META')}"


# ---------- Drive ----------

def drive_cliente():
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    sa = cfg.get("service_account_json")
    if not sa or not os.path.exists(sa):
        sys.exit(f"cargar-batch: no encuentro el service account de Google ({sa}). Sin él no hay carpeta ni links de Drive.")
    creds = service_account.Credentials.from_service_account_file(sa, scopes=["https://www.googleapis.com/auth/drive"])
    return build("drive", "v3", credentials=creds, cache_discovery=False)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        v = cfg
        for part in sys.argv[1].split("."):
            v = v[part]
        print(v if not isinstance(v, (dict, list)) else json.dumps(v, ensure_ascii=False))
    else:
        print(json.dumps(cfg, indent=1, ensure_ascii=False))
