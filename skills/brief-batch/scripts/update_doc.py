"""update_doc.py — reemplaza el contenido de un Doc ya subido (mismo link) con el md actual del repo.
uso: python3 update_doc.py <BATCH_N | ruta> brief|letra|ugc [--name "nuevo nombre del Doc"]"""
import json,sys,pathlib
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from bbconfig import cfg
import md2html
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
d=pathlib.Path(sys.argv[1]).expanduser()
if not d.is_absolute(): d=pathlib.Path(cfg["caso_dir"])/sys.argv[1]
kind=sys.argv[2]; name=sys.argv[sys.argv.index("--name")+1] if "--name" in sys.argv else None
md={"brief":"brief_produccion.md","letra":"letra_suno_v1.md","ugc":"brief_ugc.md"}[kind]; key={"brief":"brief_doc","letra":"letra_doc","ugc":"brief_doc"}[kind]
ids=json.load(open(d/"drive_ids.json")); html=d/md.replace(".md",".html")
text=(d/md).read_text(); assert "{{" not in text, "hay placeholders sin reemplazar"
html.write_text(md2html.convert(text,d))
creds=service_account.Credentials.from_service_account_file(cfg["service_account_json"],scopes=["https://www.googleapis.com/auth/drive"])
drive=build("drive","v3",credentials=creds)
body={"name":name} if name else {}
drive.files().update(fileId=ids[key],body=body,media_body=MediaFileUpload(str(html),mimetype="text/html"),supportsAllDrives=True).execute()
h=drive.files().export(fileId=ids[key],mimeType="text/html").execute().decode()
print(kind,"actualizado:",ids[key],"imgs",h.count("<img"),"links",h.count("<a "))
