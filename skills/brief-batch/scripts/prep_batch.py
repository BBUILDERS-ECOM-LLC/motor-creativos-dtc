"""prep_batch.py — crea la carpeta de Drive de un batch nuevo, sube la referencia y (opcional) el análisis Pegasus.
uso: python3 prep_batch.py --num 240 --adid 1234567890 --ref ~/Downloads/ad-facebook_1234567890-media.mp4 [--competidor lymphoria] [--pegasus] [--prompt assets/pegasus_prompt_imitacion.txt]
Escribe casos/<caso>/BATCH_N/drive_ids.json (folder, ref, pegasus) y analisis_pegasus.md. Pegasus cuesta ~$0.06/min: pide OK si son varios."""
import argparse,json,os,pathlib,shutil,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from bbconfig import cfg
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
a=argparse.ArgumentParser(); a.add_argument("--num",required=True); a.add_argument("--adid",required=True); a.add_argument("--ref",required=True)
a.add_argument("--competidor",default=cfg.get("competidor_default","lymphoria")); a.add_argument("--pegasus",action="store_true"); a.add_argument("--prompt",default=str(HERE.parent/"assets/pegasus_prompt_imitacion.txt")); a.add_argument("--name")
o=a.parse_args(); n=o.num; d=pathlib.Path(cfg["caso_dir"])/f"BATCH_{n}"; (d/"referencias").mkdir(parents=True,exist_ok=True)
ref=pathlib.Path(o.ref).expanduser(); local=d/"referencias"/f"ref_V1_{o.competidor}_{o.adid}.mp4"
if not local.exists(): shutil.copy(ref,local)
creds=service_account.Credentials.from_service_account_file(cfg["service_account_json"],scopes=["https://www.googleapis.com/auth/drive"])
drive=build("drive","v3",credentials=creds); parent=cfg["drive"]["creativos_folder_id"]
fname=o.name or f"BATCH #{n} · DRENAJE LINFÁTICO | IMITACIÓN (referencia pendiente de análisis)"
r=drive.files().list(q=f"'{parent}' in parents and trashed=false and name='{fname}'",fields="files(id)",supportsAllDrives=True,includeItemsFromAllDrives=True).execute()["files"]
F=r[0]["id"] if r else drive.files().create(body={"name":fname,"mimeType":"application/vnd.google-apps.folder","parents":[parent]},supportsAllDrives=True,fields="id").execute()["id"]
ids={"folder":F}
rname=ref.name
r=drive.files().list(q=f"'{F}' in parents and trashed=false and name='{rname}'",fields="files(id)",supportsAllDrives=True,includeItemsFromAllDrives=True).execute()["files"]
ids["ref"]=r[0]["id"] if r else drive.files().create(body={"name":rname,"parents":[F]},media_body=MediaFileUpload(str(local),mimetype="video/mp4",resumable=True),supportsAllDrives=True,fields="id").execute()["id"]
if o.pegasus:
    out=subprocess.run([sys.executable,str(HERE/"pegasus.py"),str(local),o.prompt],capture_output=True,text=True)
    if out.returncode!=0: sys.exit("pegasus: "+out.stderr[-400:]+out.stdout[-400:])
    body=out.stdout.split("===== ANALISIS =====",1)[-1].strip()
    md=f"# BATCH #{n} · Análisis del ad de referencia ({o.competidor} · facebook_{o.adid})\n\n- Archivo: `{rname}`\n\n## Análisis Pegasus 1.5 (TwelveLabs) — transcripción, texto en pantalla, PLANOS DE FRASCO, escenas, estructura, estilo\n\n{body}\n"
    (d/"analisis_pegasus.md").write_text(md)
    pname=f"analisis_pegasus_BATCH_{n}.md"
    r=drive.files().list(q=f"'{F}' in parents and trashed=false and name='{pname}'",fields="files(id)",supportsAllDrives=True,includeItemsFromAllDrives=True).execute()["files"]
    ids["pegasus"]=r[0]["id"] if r else drive.files().create(body={"name":pname,"parents":[F]},media_body=MediaFileUpload(str(d/"analisis_pegasus.md"),mimetype="text/markdown"),supportsAllDrives=True,fields="id").execute()["id"]
json.dump(ids,open(d/"drive_ids.json","w"),indent=1); print(json.dumps(ids))
