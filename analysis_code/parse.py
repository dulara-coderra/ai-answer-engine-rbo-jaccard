import re,unicodedata
from load import load
MODELS=['chatgpt','gemini','perplexity','claude']
RUNS=['A1','A2','B1','B2']
COLS={'A1':5,'A2':6,'B1':7,'B2':8}
ROWS=list(range(2,12))
TARGET={2:'fix dental',3:'fix dental',4:'corinda',5:'pure dentistry',6:'42 advisory',7:'42 advisory',8:'42 advisory',9:'5th element',10:'5th element',11:'exhibition'}
TNAME={'fix dental':'Fix Dental','corinda':'Corinda Dental','pure dentistry':'Pure Dentistry','42 advisory':'42 Advisory','5th element':'5th Element Wellness','exhibition':'Exhibition'}
TOPIC={2:"Dental fillings, Brisbane",3:"Emergency dentist, Brisbane",4:"Clear aligners, Brisbane",5:"IV sedation, Melbourne",6:"ATO compliance accountants, Melbourne",7:"BAS support accountants, Melbourne",8:"BAS and GST accountants, Melbourne",9:"Back pain coaching, Melbourne",10:"Beginner personal trainer, Melbourne",11:"Beverage pairing restaurants, Brisbane"}
def demoji(t):
    t=t.replace('\u00ac\u2020',' ').replace('¬†',' ')
    return t.replace('\xa0',' ')
GENERIC={'restaurant','gym','wine','bar','group','the','co','pty','ltd','accountants','accounting','accountant','dental','clinic','centre','center','practice','advisors','consultants','consultant','&','+','and','agent'}
CITY={'melbourne','brisbane','cbd','australia'}
def keyof(name):
    n=unicodedata.normalize('NFKD',name).encode('ascii','ignore').decode().lower()
    n=re.sub(r"[^a-z0-9&+ ]",' ',n); w=n.split()
    while w and w[0]=='the': w=w[1:]
    while len(w)>1 and w[-1] in GENERIC: w=w[:-1]
    while len(w)>2 and (w[-1] in CITY or w[-1] in GENERIC): w=w[:-1]
    k=' '.join(w)
    if re.match(r'(y&s|y s|y and s)\b',k): return 'y&s'
    for a,c in (('5ew','5th element wellness'),('kieser','kieser'),('functional patterns','functional patterns'),('central brisbane','central brisbane')):
        if k.startswith(a): return c
    if k=='exercise physiology':
        for suf in ('centre','group'):
            if suf in n.split(): return k+' '+suf
    return k
EXCL=re.compile(r"\b(options|public oral health services|clinics)\b|^directory|specifically",re.I)
def clean(raw):
    s=raw.strip().strip('*').strip()
    s=re.split(r'(?<!\bMr)(?<!\bDr)(?<!\bSt)(?<!\bMt)(?<!\bMs)\.\s',s)[0]
    s=re.split(r'\s+[-–—]\s+',s)[0]
    s=re.split(r'\s*\|\s*|\s+:\s+',s)[0]
    s=re.sub(r'\s+and$','',s).strip(' .:*')
    return s
def parse(text):
    t=demoji(text)
    t=re.sub(r'\s+and\s+(?=\**\(?\d{1,2}[.)])',', ',t)
    items=[]
    for m in re.finditer(r'(?:^|[\s,(;:*])(\d{1,2})\.(?!\d)\s*([^(,—–;]+?)\s*(?:\(|,|—|–|;|$)',t):
        items.append((m.start(),int(m.group(1)),m.group(2)))
    for m in re.finditer(r'\(([1-9]\d?)\)\s*([^(,—–;]+?)\s*(?:\(|,|—|–|;|$)',t):
        items.append((m.start(),int(m.group(1)),m.group(2)))
    items.sort()
    seqs=[];cur=[]
    for _,n,x in items:
        if n==1:
            if cur: seqs.append(cur)
            cur=[x]
        elif cur and n==len(cur)+1: cur.append(x)
    if cur: seqs.append(cur)
    best=max(seqs,key=len) if seqs else []
    out=[];seen=set()
    for x in best:
        for part in re.split(r'\s+/\s+',clean(x)):
            part=part.strip()
            if not part or EXCL.search(part): continue
            k=keyof(part)
            if k and k not in seen: seen.add(k); out.append((k,part))
    return out
def build():
    d=load()
    data={}
    for m in MODELS:
        data[m]={}
        for r in ROWS:
            row=d[m].get(r,{})
            for run in RUNS:
                txt=(row.get(COLS[run]) or '').strip()
                data[m][(r,run)]={'text':txt,'names':parse(txt) if txt else [],'valid':bool(txt)}
    # invalidate identical A2/B2 copy-paste
    for m in MODELS:
        for r in ROWS:
            a=data[m][(r,'A2')]['text']; b=data[m][(r,'B2')]['text']
            for x,y in (('A1','B1'),('A2','B2'),('A1','A2'),('B1','B2'),('A1','B2'),('A2','B1')):
                tx=data[m][(r,x)]['text'];ty=data[m][(r,y)]['text']
                if tx and tx==ty:
                    data[m][(r,x)]['valid']=False; data[m][(r,y)]['valid']=False
                    data[m][(r,x)]['why']=data[m][(r,y)]['why']='identical to %s'%(x if x!='' else y) if False else 'copy error: %s and %s identical'%(x,y)
    return d,data
if __name__=='__main__':
    d,data=build()
    for m in MODELS:
        print('#####',m)
        for r in ROWS:
            for run in RUNS:
                c=data[m][(r,run)]
                print(r,run,'V' if c['valid'] else 'X',len(c['names']),[n for _,n in c['names']])
