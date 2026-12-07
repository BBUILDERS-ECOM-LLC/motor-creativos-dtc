"""upload_batch.py — sube un batch completo a su carpeta de Drive y deja drive_ids.json en el repo.
uso: python3 upload_batch.py <upload.json>   (ejemplo: assets/upload.example.json)
Reanudable: si Drive falla a mitad, vuelve a correrlo; reutiliza lo que ya subió (busca por nombre)."""
import csv,json,sys,pathlib
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from bbconfig import cfg
import md2html
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
C=json.load(open(sys.argv[1])); d=pathlib.Path(C["dir"]).expanduser()
if not d.is_absolute(): d=pathlib.Path(cfg["caso_dir"])/C["dir"]
creds=service_account.Credentials.from_service_account_file(cfg["service_account_json"],scopes=["https://www.googleapis.com/auth/drive","https://www.googleapis.com/auth/spreadsheets"])
drive=build("drive","v3",credentials=creds); sheets=build("sheets","v4",credentials=creds)
F=C["folder"]; B=C["batch"]; ids={"folder":F,"ref":C["ref"],"pegasus":C.get("pegasus")}
PACK=cfg["drive"]["packshot_file_id"]; PACKNAME=cfg["drive"]["packshot_name"]
def _find(name):
    r=drive.files().list(q=f"'{F}' in parents and trashed=false and name='{name}'",fields="files(id)",supportsAllDrives=True,includeItemsFromAllDrives=True).execute()["files"]
    return r[0]["id"] if r else None
def up(path,name,mime):
    e=_find(name)
    if e: return e
    return drive.files().create(body={"name":name,"parents":[F]},media_body=MediaFileUpload(str(path),mimetype=mime),supportsAllDrives=True,fields="id").execute()["id"]
def mkdoc(html,name):
    e=_find(name)
    if e: return e
    return drive.files().create(body={"name":name,"mimeType":"application/vnd.google-apps.document","parents":[F]},media_body=MediaFileUpload(str(html),mimetype="text/html"),supportsAllDrives=True,fields="id").execute()["id"]
ids["packshot"]=(_find(PACKNAME) or drive.files().copy(fileId=PACK,body={"name":PACKNAME,"parents":[F]},supportsAllDrives=True,fields="id").execute()["id"]) if PACK else None
ugc=C.get("ugc",False)
md_name=C.get("brief_md","brief_ugc.md" if ugc else "brief_produccion.md")
md=(d/md_name).read_text()
if not ugc:
    ids["storyboard"]=up(d/"frames/storyboard.jpg",f"storyboard_BATCH_{B}.jpg","image/jpeg")
    ids["tomas_grid"]=up(d/"frames/tomas_a_regenerar.jpg",f"tomas_que_cambian_BATCH_{B}.jpg","image/jpeg")
if C.get("cs_file") and (d/C["cs_file"]).exists(): ids["contact_sheet"]=up(d/C["cs_file"],C["cs_name"],"image/jpeg")
if (d/"transcripcion_original.txt").exists(): ids["transcripcion"]=up(d/"transcripcion_original.txt",f"transcripcion_original_BATCH_{B}.txt","text/plain")
if C.get("sung"):
    (d/"letra_suno_v1.html").write_text(md2html.convert((d/"letra_suno_v1.md").read_text(),d))
    ids["letra_doc"]=mkdoc(d/"letra_suno_v1.html",C["letra_name"])
if not ugc and (d/"lista_de_tomas.csv").exists():
    allrows=list(csv.reader(open(d/"lista_de_tomas.csv")))
    sid=_find(C["sheet_name"]) or drive.files().create(body={"name":C["sheet_name"],"mimeType":"application/vnd.google-apps.spreadsheet","parents":[F]},supportsAllDrives=True,fields="id").execute()["id"]
    sheets.spreadsheets().values().update(spreadsheetId=sid,range="A1",valueInputOption="RAW",body={"values":allrows}).execute()
    gid=sheets.spreadsheets().get(spreadsheetId=sid).execute()["sheets"][0]["properties"]["sheetId"]; nr=len(allrows)
    estados=["Pendiente","Generada","Aprobada","Rehacer"]+(["Fuera (no entra en la canción)"] if C.get("sung") else [])
    sheets.spreadsheets().batchUpdate(spreadsheetId=sid,body={"requests":[
     {"updateSheetProperties":{"properties":{"sheetId":gid,"title":"Tomas","gridProperties":{"frozenRowCount":1}},"fields":"title,gridProperties.frozenRowCount"}},
     {"repeatCell":{"range":{"sheetId":gid,"startRowIndex":0,"endRowIndex":1},"cell":{"userEnteredFormat":{"textFormat":{"bold":True},"backgroundColor":{"red":0.93,"green":0.93,"blue":0.93}}},"fields":"userEnteredFormat(textFormat,backgroundColor)"}},
     {"setDataValidation":{"range":{"sheetId":gid,"startRowIndex":1,"endRowIndex":nr,"startColumnIndex":7,"endColumnIndex":8},"rule":{"condition":{"type":"ONE_OF_LIST","values":[{"userEnteredValue":v} for v in estados]},"showCustomUi":True,"strict":False}}},
     {"setDataValidation":{"range":{"sheetId":gid,"startRowIndex":1,"endRowIndex":nr,"startColumnIndex":6,"endColumnIndex":7},"rule":{"condition":{"type":"ONE_OF_LIST","values":[{"userEnteredValue":v} for v in ["Re-render","Keyframe → i2v","Toma nueva"]]},"showCustomUi":True,"strict":False}}},
     {"autoResizeDimensions":{"dimensions":{"sheetId":gid,"dimension":"COLUMNS","startIndex":0,"endIndex":9}}}]}).execute()
    ids["lista_tomas"]=sid
L={"REF":f"https://drive.google.com/file/d/{ids['ref']}/view"}
if ids.get("packshot"): L["PACKSHOT"]=f"https://drive.google.com/file/d/{ids['packshot']}/view"
if ids.get("pegasus"): L["PEGASUS"]=f"https://drive.google.com/file/d/{ids['pegasus']}/view"
if ids.get("transcripcion"): L["TX"]=f"https://drive.google.com/file/d/{ids['transcripcion']}/view"
if ids.get("contact_sheet"): L["CS"]=f"https://drive.google.com/file/d/{ids['contact_sheet']}/view"
if ids.get("lista_tomas"): L["SHEET"]=f"https://docs.google.com/spreadsheets/d/{ids['lista_tomas']}/edit"
if ids.get("letra_doc"): L["LETRA"]=f"https://docs.google.com/document/d/{ids['letra_doc']}/edit"
for k,v in L.items(): md=md.replace("{{"+k+"}}",v)
assert "{{" not in md, "placeholder sin reemplazar en el brief: "+md[md.index("{{"):md.index("{{")+30]
(d/md_name).write_text(md); html=d/md_name.replace(".md",".html"); html.write_text(md2html.convert(md,d))
ids["brief_doc"]=mkdoc(html,C["brief_name"])
if C.get("ref_name"): drive.files().update(fileId=C["ref"],body={"name":C["ref_name"]},supportsAllDrives=True).execute()
if C.get("folder_name"): drive.files().update(fileId=F,body={"name":C["folder_name"]},supportsAllDrives=True).execute()
ids={k:v for k,v in ids.items() if v}
json.dump(ids,open(d/"drive_ids.json","w"),indent=1)
h=drive.files().export(fileId=ids["brief_doc"],mimeType="text/html").execute().decode()
print(B,"brief imgs:",h.count("<img"),"links:",h.count("<a "),json.dumps(ids))
