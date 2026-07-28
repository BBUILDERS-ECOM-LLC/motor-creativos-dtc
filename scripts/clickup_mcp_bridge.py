# -*- coding: utf-8 -*-
"""
clickup_mcp_bridge.py — Permite montar los BATCH en ClickUp usando el CONECTOR MCP
en vez de la API REST, sin perder el formato ni la protección anti-duplicados.

Por qué existe: clickup_upload.py exige CLICKUP_TOKEN. Si trabajas dentro de Claude
Code con el conector de ClickUp ya autenticado, no hace falta ese token — pero al
crear las tareas "a mano" por MCP se pierden dos cosas que el script sí hacía:
el ledger de idempotencia (uploaded.json) y el finalize_<n>.json con los IDs reales.
Este puente las conserva, respetando la arquitectura del motor:

    Python renderiza  ->  el agente crea por MCP  ->  Python registra

Uso:
    # 1) Renderizar los payloads exactos (mismo formato que clickup_upload.py)
    python3 scripts/clickup_mcp_bridge.py render --bundle casos/<slug>/bundle.json \
        --start-num 153 [--only 1] [--carpeta LINK] [--cta LINK] > payloads.json

    # 2) El agente crea cada tarea con mcp__...__clickup_create_task
    #    madre: name + markdown_description + list_id + status
    #    subs : lo mismo + parent=<id de la madre>

    # 3) Registrar los IDs devueltos (idempotencia + insumo de clickup_finalize.py)
    python3 scripts/clickup_mcp_bridge.py record --bundle casos/<slug>/bundle.json \
        --start-num 153 --ids ids.json

    ids.json = [{"n":153,"mother_id":"abc","url":"https://...","subtasks":{"1":"id1","2":"id2"}}]
"""
import argparse
import json
import os
import sys

from clickup_upload import madre_desc, sub_desc, _load_ledger, _save_ledger
from clickup_export import val, FORMATO_LETRA
from motor_config import store, case_paths, ensure_dirs

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

LINKPH = "[LINK]"


def _selected(bundle, start_num, only):
    """Devuelve [(n, batch)] aplicando --only, con la misma numeración que clickup_upload."""
    out = []
    for i, b in enumerate(bundle.get("batches", [])):
        if only and (i + 1) != only:
            continue
        out.append((start_num + i, b))
    return out


def cmd_render(args):
    bundle = json.load(open(args.bundle, encoding="utf-8"))
    producto = bundle.get("producto") or "caso"
    plataforma = bundle.get("plataforma")
    sp = store()
    list_id = args.list or sp.get("clickup_list_id")
    status = args.status or sp.get("clickup_status")
    if not list_id:
        sys.exit("ERROR: falta list_id (--list o clickup_list_id en config.local.json).")

    ledger = _load_ledger(producto)
    out = {"list_id": list_id, "status": status, "producto": producto, "batches": []}

    for n, b in _selected(bundle, args.start_num, args.only):
        ya = ledger.get(str(n))
        entry = {
            "n": n,
            "skip": bool(ya) and not args.force,
            "ya_subido_url": (ya or {}).get("url", ""),
            "madre": {
                "name": f"BATCH #{n} — {b.get('concept', '')}",
                "markdown_description": madre_desc(
                    b, args.carpeta, args.cta, n=n, producto=producto, plataforma=plataforma
                ),
            },
            "subs": [],
        }
        counters = {"V": 0, "G": 0}
        batch_trigger = b.get("trigger_batch")
        for k, ad in enumerate(b.get("ads", []), 1):
            letra = FORMATO_LETRA.get(ad.get("ad_format", "Video"), "V")
            counters[letra] += 1
            entry["subs"].append({
                "key": str(k),
                "name": f"{letra}{counters[letra]} BATCH #{n} - {val(ad.get('concepto_corto'))}",
                "markdown_description": sub_desc(ad, args.carpeta, args.cta, batch_trigger),
            })
        out["batches"].append(entry)

    json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
    print()
    pend = [e["n"] for e in out["batches"] if not e["skip"]]
    omit = [e["n"] for e in out["batches"] if e["skip"]]
    print(f"\n# por crear: {pend or 'ninguno'}", file=sys.stderr)
    if omit:
        print(f"# ya subidos, se OMITEN (usa --force para duplicar a propósito): {omit}", file=sys.stderr)


def cmd_record(args):
    bundle = json.load(open(args.bundle, encoding="utf-8"))
    producto = bundle.get("producto") or "caso"
    ids = json.load(open(args.ids, encoding="utf-8"))
    if isinstance(ids, dict):
        ids = [ids]

    ledger = _load_ledger(producto)
    mount_cfg = []
    for rec in ids:
        n = int(rec["n"])
        mother_id = rec.get("mother_id") or ""
        if not mother_id:
            sys.exit(f"ERROR: al BATCH #{n} le falta mother_id.")
        subtasks = {str(k): v for k, v in (rec.get("subtasks") or {}).items()}
        ledger[str(n)] = {
            "mother_id": mother_id,
            "url": rec.get("url", ""),
            "name": rec.get("name", f"BATCH #{n}"),
            "subtasks": subtasks,
        }
        mount_cfg.append({
            "n": n,
            "mother_id": mother_id,
            "folder_url": "",
            "subtasks": subtasks,
            "docs": {k: "" for k in subtasks},
        })
    _save_ledger(producto, ledger)

    paths = ensure_dirs(case_paths(producto))
    outdir = os.path.join(paths["base"], "clickup")
    os.makedirs(outdir, exist_ok=True)
    ns = [c["n"] for c in mount_cfg]
    lo, hi = min(ns), max(ns)
    suffix = f"{lo}" if lo == hi else f"{lo}-{hi}"
    cfgpath = os.path.join(outdir, f"finalize_{suffix}.json")
    with open(cfgpath, "w", encoding="utf-8") as f:
        json.dump(mount_cfg, f, ensure_ascii=False, indent=2)

    print(f"Registrados {len(mount_cfg)} BATCH en el ledger (no se duplicarán en un reintento).")
    print(f"Estado de montaje -> {cfgpath}")
    print("Siguiente: sube los briefs a Drive, completa folder_url + docs en ese JSON y corre clickup_finalize.py.")


def main():
    ap = argparse.ArgumentParser(description="Puente MCP para montar BATCH en ClickUp sin CLICKUP_TOKEN.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("render", help="Emite los payloads que el agente creará por MCP.")
    r.add_argument("--bundle", required=True)
    r.add_argument("--start-num", type=int, required=True)
    r.add_argument("--only", type=int, default=None)
    r.add_argument("--list", default=None)
    r.add_argument("--status", default=None)
    r.add_argument("--carpeta", default=LINKPH)
    r.add_argument("--cta", default=LINKPH)
    r.add_argument("--force", action="store_true", help="No omitir los que ya figuran subidos.")
    r.set_defaults(func=cmd_render)

    c = sub.add_parser("record", help="Registra los IDs devueltos por MCP (ledger + finalize).")
    c.add_argument("--bundle", required=True)
    c.add_argument("--start-num", type=int, required=True)
    c.add_argument("--ids", required=True, help="JSON con [{n, mother_id, url, subtasks{k:id}}]")
    c.set_defaults(func=cmd_record)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
