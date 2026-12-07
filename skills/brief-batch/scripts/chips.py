"""chips.py — convierte los hyperlinks a Drive/Docs/Sheets de un Google Doc en smart chips (RichLink).
Uso: python3 chips.py <docId> [<docId> ...]
Requiere la Docs API habilitada en el proyecto de la service account (scopes documents + drive)."""
import re, sys, time, warnings; warnings.filterwarnings("ignore")
from google.oauth2 import service_account
from googleapiclient.discovery import build
import pathlib,sys as _s; _s.path.insert(0,str(pathlib.Path(__file__).resolve().parent)); from bbconfig import cfg; SA=cfg["service_account_json"]
SCOPES=["https://www.googleapis.com/auth/documents","https://www.googleapis.com/auth/drive"]
GOOGLE=re.compile(r"https://(docs|drive)\.google\.com/")
def links_in(doc):
    out=[]
    def walk(content):
        for el in content:
            if "paragraph" in el:
                cur=None
                for pe in el["paragraph"]["elements"]:
                    tr=pe.get("textRun"); url=(tr or {}).get("textStyle",{}).get("link",{}).get("url") if tr else None
                    if url and GOOGLE.match(url):
                        if cur and cur[2]==url and cur[1]==pe["startIndex"]: cur[1]=pe["endIndex"]
                        else:
                            if cur: out.append(tuple(cur))
                            cur=[pe["startIndex"],pe["endIndex"],url]
                    else:
                        if cur: out.append(tuple(cur)); cur=None
                if cur: out.append(tuple(cur))
            if "table" in el:
                for row in el["table"]["tableRows"]:
                    for cell in row["tableCells"]: walk(cell["content"])
    walk(doc["body"]["content"]); return out
def canonical(url):
    m=re.search(r"/d/([A-Za-z0-9_-]{20,})",url) or re.search(r"/folders/([A-Za-z0-9_-]{20,})",url)
    if not m: return url
    fid=m.group(1)
    if "/document/" in url: return f"https://docs.google.com/document/d/{fid}/edit"
    if "/spreadsheets/" in url: return f"https://docs.google.com/spreadsheets/d/{fid}/edit"
    if "/folders/" in url: return f"https://drive.google.com/drive/folders/{fid}"
    return f"https://drive.google.com/file/d/{fid}/view"
def chipify(docs,doc_id):
    doc=docs.documents().get(documentId=doc_id).execute()
    links=links_in(doc)
    if not links: return 0
    reqs=[]
    for s,e,url in sorted(links,key=lambda x:-x[0]):
        # keep a trailing newline out of the deletion (links never include it, but be safe)
        reqs.append({"deleteContentRange":{"range":{"startIndex":s,"endIndex":e}}})
        reqs.append({"insertRichLink":{"location":{"index":s},"richLinkProperties":{"uri":canonical(url)}}})
    docs.documents().batchUpdate(documentId=doc_id,body={"requests":reqs}).execute()
    return len(links)
if __name__=="__main__":
    creds=service_account.Credentials.from_service_account_file(SA,scopes=SCOPES)
    docs=build("docs","v1",credentials=creds)
    for d in sys.argv[1:]:
        print(d,"chips:",chipify(docs,d))
