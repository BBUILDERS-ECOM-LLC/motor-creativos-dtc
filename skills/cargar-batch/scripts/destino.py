"""destino.py — a qué URL se mandan los anuncios hoy. Solo lee; no cambia nada.

uso:  python3 destino.py [--meta] [--campana ID]

Sin opciones: muestra la PDP configurada por producto (config.productos) y comprueba que responda.
--meta: lee los anuncios de la campaña de referencia (config meta.campana_referencia_destinos, o --campana) y cuenta
        a qué URL apunta cada uno según su estado. Es UNA llamada: la cuenta se bloquea si se la bombardea.

Para qué sirve: la tarjeta lleva la URL exacta de destino y el media buyer no la cambia. Si la PDP de la config
quedó vieja (página nueva, campaña con su propia landing), aquí se ve antes de escribirla en cinco tarjetas.
La decisión de PDP vs advertorial es del usuario; esto solo dice qué URL está viva.
"""
import argparse, collections, json, pathlib, re, sys, urllib.parse, urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cbconfig import cfg, secreto


def responde(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        return urllib.request.urlopen(req, timeout=25).getcode()
    except Exception as e:
        return f"no responde ({str(e)[:60]})"


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--meta", action="store_true"); a.add_argument("--campana")
    o = a.parse_args()
    print(f"Destinos de la config (verificados el {cfg.get('destinos_verificados_el', '¿?')}):")
    for k, p in cfg.get("productos", {}).items():
        print(f"  {k:16} {p.get('pdp', '—')}   → {responde(p['pdp']) if p.get('pdp') else 'sin PDP en la config'}   · CTA {p.get('cta', 'Comprar')}")
    if not o.meta:
        return
    m = cfg.get("meta", {})
    tok = secreto(m.get("token_env", "FB_TOKEN"))
    camp = o.campana or m.get("campana_referencia_destinos")
    if not tok or not camp:
        print("\nMeta: sin llave o sin campaña de referencia en la config. Pregúntale al media buyer qué URL están usando los ads activos.")
        sys.exit(2)
    url = f"https://graph.facebook.com/{m.get('api_version', 'v21.0')}/{camp}/ads?" + urllib.parse.urlencode({
        "fields": "name,effective_status,creative{object_story_spec,asset_feed_spec{link_urls}}", "limit": 50, "access_token": tok})
    try:
        d = json.load(urllib.request.urlopen(url, timeout=90))
    except Exception as e:
        print(f"\nMeta: no se pudo leer ({str(e)[:120]}). Si es «demasiadas llamadas», espera unos minutos: no reintentes en ráfaga.")
        sys.exit(2)
    cuenta = collections.Counter()
    for ad in d.get("data", []):
        s = json.dumps(ad.get("creative", {}))
        for u in {x.split("?")[0] for x in re.findall(r'https?://[^"\\ ]+', s) if "facebook.com" not in x and "fbcdn" not in x}:
            cuenta[(u, ad.get("effective_status"))] += 1
    print(f"\nMeta · campaña {camp} · {len(d.get('data', []))} anuncios leídos:")
    for (u, st), k in cuenta.most_common(15):
        print(f"  {k:3} × {st:16} {u}")


if __name__ == "__main__":
    main()
