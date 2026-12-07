"""bbconfig.py — config local de la skill brief-batch.
Uso en scripts: from bbconfig import cfg ; cfg["repo_root"] …   CLI: python3 bbconfig.py [clave.subclave]"""
import json, os, pathlib, sys
HERE=pathlib.Path(__file__).resolve().parent.parent
def _load():
    for name in ("config.local.json","config.local.example.json"):
        p=HERE/name
        if p.exists():
            c=json.loads(p.read_text()); c["_source"]=str(p); break
    else: sys.exit("brief-batch: falta config.local.json")
    for k in ("repo_root","service_account_json","secrets_env","scratch_dir"):
        if k in c: c[k]=os.path.expanduser(c[k])
    c["caso_dir"]=str(pathlib.Path(c["repo_root"])/c["caso"])
    c["skill_dir"]=str(HERE)
    return c
cfg=_load()
if __name__=="__main__":
    if len(sys.argv)>1:
        v=cfg
        for part in sys.argv[1].split("."): v=v[part]
        print(v if not isinstance(v,(dict,list)) else json.dumps(v,ensure_ascii=False))
    else: print(json.dumps(cfg,indent=1,ensure_ascii=False))
