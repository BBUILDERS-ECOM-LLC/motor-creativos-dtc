# -*- coding: utf-8 -*-
"""Analiza un video-ad con TwelveLabs Pegasus 1.5 (POST /analyze, sin index).
Uso: pegasus.py <video_url | archivo.mp4> [prompt_file]
Un archivo local se manda en base64 (limite 30 MB); para mas, pasar una URL publica.
Nunca imprime la llave."""
import base64, json, os, re, sys
import requests

BASE = "https://api.twelvelabs.io/v1.3"

def key():
    p = os.path.expanduser("~/research_secrets.env")
    m = re.search(r'^TWELVELABS_API_KEY=(.+)$', open(p, encoding="utf-8").read(), re.M)
    if not m:
        sys.exit("falta TWELVELABS_API_KEY")
    return m.group(1).strip()

def video_source(arg):
    if re.match(r'^https?://', arg):
        return {"type": "url", "url": arg}
    size = os.path.getsize(arg)
    if size > 30 * 1024 * 1024:
        sys.exit(f"archivo de {size/1e6:.0f} MB supera los 30 MB del modo base64; usa una URL publica")
    with open(arg, "rb") as f:
        return {"type": "base64_string", "base64_string": base64.b64encode(f.read()).decode()}

if __name__ == "__main__":
    src = sys.argv[1]
    prompt = open(sys.argv[2], encoding="utf-8").read() if len(sys.argv) > 2 else \
        "Transcribe the ad verbatim, then break it down scene by scene with timestamps."
    body = {"video": video_source(src), "model_name": "pegasus1.5", "prompt": prompt,
            "temperature": 0.2, "stream": False, "max_tokens": 8000}
    r = requests.post(f"{BASE}/analyze", headers={"x-api-key": key(), "Content-Type": "application/json"},
                      json=body, timeout=900)
    if r.status_code >= 400:
        sys.exit(f"analyze: {r.status_code} {r.text[:400]}")
    out = r.json()
    if out.get("error"):
        sys.exit(f"analyze error: {json.dumps(out['error'])[:400]}")
    print(f"usage: {json.dumps(out.get('usage'))}  finish: {out.get('finish_reason')}")
    print("\n===== ANALISIS =====\n")
    print(out.get("data", ""))
