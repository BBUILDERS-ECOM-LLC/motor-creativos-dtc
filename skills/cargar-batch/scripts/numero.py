"""numero.py — el próximo número de batch libre, mirando ClickUp Y Meta.

uso:  python3 numero.py [--cuantos K] [--clickup-max N] [--meta-max N] [--lista ID] [--paginas-meta P]

Por qué los dos: el número se quema cuando el conjunto se crea en Meta, y en Meta se lanzan batches que no
siempre tienen tarjeta. El 28-11-2026 ClickUp llegaba a #282 y Meta ya iba en #297. Numerar mirando solo ClickUp
pisa números que ya están gastando plata.

Lee cada fuente por API si su llave está en el archivo de secretos (config: clickup.token_env / meta.token_env).
Lo que no pueda leer se le pasa a mano: --clickup-max (míralo con el MCP: clickup_filter_tasks, order_by created)
y --meta-max (pregúntale al media buyer el último «Batch#N» de los conjuntos). Si falta una fuente, sale con
código 2 y NO propone número.
"""
import argparse, collections, json, re, sys, urllib.parse, urllib.request, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cbconfig import cfg, secreto

RX = re.compile(r"BATCH\s*#\s*(\d+)", re.I)


def _get(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def clickup(lista):
    tok = secreto(cfg.get("clickup", {}).get("token_env", "CLICKUP_TOKEN"))
    if not tok:
        return None
    nums, leidas = collections.Counter(), 0
    for archived in ("false", "true"):
        page = 0
        while True:
            q = urllib.parse.urlencode({"page": page, "include_closed": "true", "subtasks": "false", "archived": archived})
            d = _get(f"https://api.clickup.com/api/v2/list/{lista}/task?{q}", {"Authorization": tok})
            for t in d.get("tasks", []):
                leidas += 1
                m = RX.search(t.get("name", ""))
                if m and not t.get("parent"):
                    nums[int(m.group(1))] += 1
            if d.get("last_page", True) or not d.get("tasks"):
                break
            page += 1
    return nums, leidas


def meta(paginas):
    m = cfg.get("meta", {})
    tok = secreto(m.get("token_env", "FB_TOKEN"))
    if not tok or not m.get("ad_account"):
        return None
    url = f"https://graph.facebook.com/{m.get('api_version', 'v21.0')}/{m['ad_account']}/adsets?" + urllib.parse.urlencode(
        {"fields": "name", "limit": 200, "access_token": tok})
    nums, leidos = collections.Counter(), 0
    for _ in range(paginas):
        d = _get(url)
        for a in d.get("data", []):
            leidos += 1
            mm = RX.search(a.get("name", ""))
            if mm:
                nums[int(mm.group(1))] += 1
        url = d.get("paging", {}).get("next")
        if not url:
            break
    return nums, leidos


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--cuantos", type=int, default=1, help="cuántos números seguidos necesitas")
    a.add_argument("--clickup-max", type=int)
    a.add_argument("--meta-max", type=int)
    a.add_argument("--lista", default=cfg.get("clickup", {}).get("list_id"))
    a.add_argument("--paginas-meta", type=int, default=1, help="páginas de 200 conjuntos (los más nuevos llegan primero)")
    o = a.parse_args()
    falta = []

    cu_max = o.clickup_max
    if cu_max is None:
        try:
            r = clickup(o.lista)
        except Exception as e:
            r = None; print(f"ClickUp: no se pudo leer por API ({str(e)[:120]})")
        if r is None:
            falta.append("ClickUp (pásalo con --clickup-max: el más alto de la lista, mirado con el MCP)")
        else:
            nums, leidas = r
            cu_max = max(nums) if nums else 0
            print(f"ClickUp · lista {o.lista}: máximo #{cu_max} ({leidas} tarjetas leídas, archivadas incluidas)")
            rep = sorted(n for n, k in nums.items() if k > 1)
            if rep:
                print("  ojo, números con más de una tarjeta madre: " + ", ".join(f"#{n}×{nums[n]}" for n in rep[-12:]))
    else:
        print(f"ClickUp: máximo #{cu_max} (dato pasado a mano)")

    me_max = o.meta_max
    if me_max is None:
        try:
            r = meta(o.paginas_meta)
        except Exception as e:
            r = None; print(f"Meta: no se pudo leer por API ({str(e)[:120]})")
        if r is None:
            falta.append("Meta (pásalo con --meta-max: el último «Batch#N» de los conjuntos; pregúntale al media buyer)")
        else:
            nums, leidos = r
            me_max = max(nums) if nums else 0
            print(f"Meta · {cfg['meta']['ad_account']}: máximo Batch#{me_max} ({leidos} conjuntos más recientes)")
    else:
        print(f"Meta: máximo Batch#{me_max} (dato pasado a mano)")

    if falta:
        print("\nNO PROPONGO NÚMERO: falta leer " + " y ".join(falta) + ".")
        sys.exit(2)
    sig = max(cu_max, me_max) + 1
    if me_max > cu_max:
        print(f"  Meta va adelante de ClickUp por {me_max - cu_max}: hay batches lanzados sin tarjeta en esta lista.")
    fin = sig + o.cuantos - 1
    print(f"\nSIGUIENTE LIBRE: #{sig}" + (f"  (para {o.cuantos}: #{sig}–#{fin})" if o.cuantos > 1 else ""))


if __name__ == "__main__":
    main()
