import re,glob,random,json
exec(open('/home/claude/scripts/build.py').read().split('# ---------- ETCSL')[1].split("have=set()")[0].replace("clean(t):","clean(t):"),{**globals(),**dict(S='/home/claude/src/',etree=__import__('lxml.etree').etree,html=__import__('html'),sp=lambda t:t)}) if 0 else None
from lxml import etree
A='/home/claude/archive/'
W=lambda t: re.findall(r'[a-z]{3,}',t.lower())
C={}
for l in open(A+'data/corpus.jsonl',encoding='utf8'):
    d=json.loads(l); t=d['text'].split('\n',1)[1]; t=re.sub(r'^\[рус\.:.*?\]\n','',t); C.setdefault(d['id'].split('#')[0],[]).append(t)
# ETCSL: слова исходника (тело) против результата
lo=[];ta=tb=0
for f in glob.glob('/home/claude/src/cdli-gh_ETCSL2conll/data/ota/extracted/etcsl/translations/*.xml'):
    s=open(f,encoding='latin-1').read(); s=s[s.index('<text'):]
    s=re.sub(r'<(linkGrp|altGrp)\b.*?</\1>','',s,flags=re.S)
    s=re.sub(r'<[^>]+>','',s); s=re.sub(r'&[^;\s]+;','é',s)
    o=re.sub(r'\[[^\]]*\]|№','',' '.join(C['ETCSL-'+f.split('/t.')[1][:-4]]))
    o=re.sub(r'[^\x00-\x7f]','é',o); a,b=len(W(s)),len(W(o)); ta+=a;tb+=b
    if abs(a-b)>max(5,a*.01): lo.append((f[-14:],a,b))
print('ETCSL слова исходник/архив',ta,tb,'расхождения',lo[:15],len(lo))
n='{http://www.tei-c.org/ns/1.0}';ta=tb=0;lo=[]
for k in('saa10','saa03','rinap4','babylon7'):
    f=glob.glob(f'/home/claude/src/gaigutherz_Akkademia/raw_data/tei/**/*-{k}-tei*.xml',recursive=True)[0]
    for t in etree.parse(f,etree.XMLParser(recover=True,huge_tree=True)).iter(n+'TEI'):
        i=next((x.text for x in t.iter(n+'name') if x.get('type')=='cdlicat:id_text'),None)
        if f'{k}-{i}' in C:
            d=[d for d in t.iter(n+'div1') if d.get('type')=='translation' and d.get('{http://www.w3.org/XML/1998/namespace}lang')=='en'][0]
            a=len(W(re.sub(r'[\[\]]','',''.join(d.itertext())))); b=len(W(re.sub(r'\[стк\.[^\]]*\]|[\[\]]','',' '.join(C[f'{k}-{i}'])))); ta+=a;tb+=b
            if abs(a-b)>5: lo.append((k,i,a,b))
print('Oracc выборка',ta,tb,lo[:8],len(lo))
