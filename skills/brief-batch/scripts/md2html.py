import re, base64, pathlib, html as H
def inline(s):
    s=H.escape(s, quote=False)
    s=re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s=re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s=re.sub(r'(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)', r'<i>\1</i>', s)
    s=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'<a href="\2">\1</a>', s)
    s=re.sub(r'(?<![">])(https?://[^\s<)]+)', r'<a href="\1">\1</a>', s)
    return s
def convert(md, base):
    out=[]; lines=md.split('\n'); i=0; inlist=False; incode=False; inol=False
    def closelist():
        nonlocal inlist, inol
        if inlist: out.append('</ul>'); inlist=False
        if inol: out.append('</ol>'); inol=False
    while i<len(lines):
        l=lines[i]
        if l.startswith('```'):
            if incode: out.append('</pre>'); incode=False
            else: closelist(); out.append('<pre style="font-family:Arial;font-size:10pt;background:#f4f4f4;padding:8px;white-space:pre-wrap;">'); incode=True
            i+=1; continue
        if incode: out.append(H.escape(l)); i+=1; continue
        m=re.match(r'^(#{1,3}) (.*)',l)
        if m:
            closelist(); lvl=len(m.group(1)); size={1:'16pt',2:'13pt',3:'11.5pt'}[lvl]
            out.append(f'<h{lvl} style="font-size:{size};">{inline(m.group(2))}</h{lvl}>'); i+=1; continue
        m=re.match(r'^!\[([^\]]*)\]\(([^)]+)\)',l)
        if m:
            closelist(); p=base/m.group(2)
            b=base64.b64encode(p.read_bytes()).decode()
            out.append(f'<p><img src="data:image/jpeg;base64,{b}" style="width:100%"></p>'); i+=1; continue
        if l.startswith('|'):
            closelist(); rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                rows.append(lines[i]); i+=1
            rows=[r for r in rows if not re.match(r'^\|[\s\-|:]+\|$',r)]
            out.append('<table border="1" cellpadding="4" cellspacing="0" style="border-collapse:collapse;font-size:9.5pt;width:100%;">')
            for k,r in enumerate(rows):
                cells=[c.strip() for c in r.strip().strip('|').split('|')]
                tag='th' if k==0 else 'td'
                out.append('<tr>'+''.join(f'<{tag} style="vertical-align:top;{"background:#eee;" if k==0 else ""}">{inline(c)}</{tag}>' for c in cells)+'</tr>')
            out.append('</table>'); continue
        m=re.match(r'^\s*[-*] (.*)',l)
        if m:
            if inol: out.append('</ol>'); inol=False
            if not inlist: out.append('<ul>'); inlist=True
            out.append(f'<li>{inline(m.group(1))}</li>'); i+=1; continue
        m=re.match(r'^(\d+)\. (.*)',l)
        if m:
            if inlist: out.append('</ul>'); inlist=False
            if not inol: out.append('<ol>'); inol=True
            out.append(f'<li>{inline(m.group(2))}</li>'); i+=1; continue
        if l.strip()=='' : closelist(); i+=1; continue
        closelist(); out.append(f'<p>{inline(l)}</p>'); i+=1
    closelist()
    return '<html><body style="font-family:Arial,sans-serif;font-size:10.5pt;line-height:1.4;">'+'\n'.join(out)+'</body></html>'
if __name__=='__main__':
    import sys
    src=pathlib.Path(sys.argv[1]); pathlib.Path(sys.argv[2]).write_text(convert(src.read_text(), src.parent))
