import zipfile,re,xml.etree.ElementTree as ET
M='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
def _rep(m):
    try: return m.group(0).encode('mac_roman').decode('utf-8')
    except Exception: return m.group(0)
def fix(t):
    # repair UTF-8 text that was pasted as Mac Roman (mojibake), run by run
    t=t.replace('¬†',' ')
    return re.sub(r'[^\x00-\x7f]+',_rep,t)
def load(path):
    z=zipfile.ZipFile(path)
    ss=[''.join(t.text or '' for t in si.iter('{%s}t'%M)) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('{%s}si'%M)]
    wb=ET.fromstring(z.read('xl/workbook.xml'))
    names=[s.get('name') for s in wb.find('{%s}sheets'%M)]
    out={}
    for k,nm in enumerate(names,1):
        rows={}
        for c in ET.fromstring(z.read(f'xl/worksheets/sheet{k}.xml')).iter('{%s}c'%M):
            v=c.find('{%s}v'%M)
            if v is None: continue
            val=ss[int(v.text)] if c.get('t')=='s' else v.text
            ref=c.get('r'); col=0
            for ch in re.match(r'[A-Z]+',ref).group(): col=col*26+ord(ch)-64
            rows.setdefault(int(re.search(r'\d+',ref).group()),{})[col-1]=fix(val)
        out[nm]=rows
    return out
