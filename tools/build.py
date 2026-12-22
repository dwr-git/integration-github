import re,os,json,csv,html,collections,shutil,unicodedata
from lxml import etree
S='/home/claude/src/'; O='/home/claude/archive2/'
shutil.rmtree(O,ignore_errors=True); os.makedirs(O+'texts'); os.makedirs(O+'data')
csv.field_size_limit(10**9)
G=[l.rstrip('\n').split('\t') for l in open('/home/claude/scripts/glossary.tsv',encoding='utf8')]
GR=[(re.compile(r'(?<![\w-])(?:'+g[0]+r')(?![\w]|-(?!s\b))'),g[1]) for g in G]
TR='1';LANG='en';TRANS='древний носитель'
G2=[l.rstrip('\n').split('\t') for l in open('/home/claude/scripts/glossary2.tsv',encoding='utf8') if l.strip()]
GR={'1':GR}
for k,f,n,_ in G2: GR.setdefault(k,[]).append((re.compile(r'(?<![\w-])(?:'+f+r')(?![\w])'),n))
def ru(t):
    c=[(len(r.findall(t)),n) for r,n in GR[TR]]; return [n for k,n in sorted(c,key=lambda x:-x[0]) if k][:14]
CIV={'1':'Месопотамия','2':'Египет','3':'Индия','4':'Иран','5':'Китай'}
DIR={'1':'1_mesopotamia','2':'2_egypt','3':'3_india','4':'4_iran','5':'5_china'}
CAT=[];JS={}
class _J:
    def write(self,l):
        c=json.loads(l)['collection']; k=c.split(' ')[0]
        if k not in JS: JS[k]=open(O+f'data/{DIR[k[0]]}__{SLUG[k]}.jsonl','w',encoding='utf8')
        JS[k].write(l)
J=_J()
SLUG={'1.1':'sumer_literature','1.2':'assyrian_archives','1.3':'royal_inscriptions','1.4':'tablets_cdli','1.5':'classic_translations','1.6':'classic_studies','2.1':'literature','2.2':'pyramid_texts','2.3':'book_of_the_dead','2.4':'medicine','2.5':'letters','2.6':'tomb_inscriptions','2.7':'state_and_amarna','2.8':'temple_accounts','2.9':'classic_translations','3.1':'rigveda','3.2':'atharvaveda','3.3':'yajurveda','3.4':'satapatha_brahmana','4.1':'gathas_yasna','4.2':'younger_avesta','5.1':'shujing','5.2':'shijing','5.3':'yijing'}
stats=collections.defaultdict(lambda:[0,0,0])
def sp(t):
    t=re.sub(r'\s+',' ',t).strip(); t=re.sub(r'\s+(?!\.\.\.)([,.;:!?)\]”’])',r'\1',t); t=re.sub(r'([(\[“])\s+',r'\1',t); return t
def chunks(ps,lim=1800):
    out=[];cur=''
    for p in ps:
        while len(p)>lim:
            k=max(p.rfind('. ',0,lim),p.rfind('\n',0,lim)); k=k+1 if k>300 else lim
            if cur: out.append(cur);cur=''
            out.append(p[:k].strip());p=p[k:].strip()
        if cur and len(cur)+len(p)>lim: out.append(cur);cur=''
        cur=(cur+'\n\n'+p).strip()
    if cur: out.append(cur)
    return out
def reg(id,title,coll,grade,period,genre,src,url,lic,path,ps):
    body='\n\n'.join(ps); r=ru(title+' '+body)
    CAT.append([id,CIV[TR],title,coll,grade,period,genre,len(body.split()),LANG,TRANS,src,url,lic,path])
    st=stats[coll];st[0]+=1;st[1]+=len(body.split())
    for i,c in enumerate(chunks(ps)):
        st[2]+=1
        J.write(json.dumps(dict(id=f'{id}#{i+1}',text=f'{title}\n'+(f'[рус.: {", ".join(r)}]\n' if r else '')+c,title=title,collection=coll,reliability=grade,period=period,genre=genre,lang=LANG,civilization=CIV[TR],transmission=TRANS,source=src,url=url,license=lic),ensure_ascii=False)+'\n')
    return r
def fm(**k): return '---\n'+''.join(f'{a}: {json.dumps(b,ensure_ascii=False)}\n' for a,b in k.items())+'---\n\n'
def w(p,t):
    p=O+p; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf8').write(unicodedata.normalize('NFC',t))
# ---------- ETCSL
E=S+'cdli-gh_ETCSL2conll/data/ota/extracted/etcsl/'
ENT={'c':'š','C':'Š','g':'ĝ','G':'Ĝ','h':'ḫ','H':'Ḫ','s':'ṣ','S':'Ṣ','t':'ṭ','T':'Ṭ','X':'…','aleph':'ʾ','hr':'','damb':'','dame':'','suppb':'','suppe':'','qryb':'','qrye':'','subb':'','sube':''}
def load(f):
    s=open(f,encoding='latin-1').read()
    s=re.sub(r'^\s*<\?xml.*?\?>|<!DOCTYPE.*?(\]>|>)','',s,flags=re.S)
    def e(m):
        k=m[1]
        if k in('amp','lt','gt','quot','apos'): return m[0]
        if k in ENT: return ENT[k]
        if re.fullmatch(r's\d',k): return '₀₁₂₃₄₅₆₇₈₉'[int(k[1])]
        r=html.unescape(m[0]); 
        if r==m[0]: r='{'+k.replace('c','š').replace('j','ĝ')+'}'
        return r
    s=re.sub(r'&([A-Za-z0-9.]+);',e,s)
    p=etree.XMLParser(recover=True,huge_tree=True); r=etree.fromstring(s.encode('utf8'),p)
    for x in p.error_log[:1]: print('XML',f[-20:],x.message)
    return r
def tx(e,d=0):
    t=e.text or ''; tag=e.tag
    for c in e:
        if isinstance(c.tag,str): t+=tx(c,d+(tag=='q'))
        t+=c.tail or ''
    if tag=='q': t=('“'+t.strip()+'”') if d%2==0 else ('‘'+t.strip()+'’')
    if tag=='note': t=' {'+t.strip()+'} '
    if tag=='gap': t=' ['+(e.get('extent') or 'gap')+'] '
    if tag in('linkGrp','altGrp'): t=''
    return t
CR={'0':('0_catalogues','древние каталоги сочинений'),'1':('1_myths_epics','мифы и эпос'),'2':('2_kings_history','исторические сочинения, плачи о городах, царские гимны'),'3':('3_letters_laws','литературные письма'),'4':('4_hymns','гимны богам и храмам'),'5':('5_school_wisdom','школа, диспуты, поучения, мудрость'),'6':('6_proverbs','пословицы')}
def key(n): return [int(re.match(r'\d+',x)[0]) if re.match(r'\d+',x) else 999 for x in n.split('.')]
def clean(t):
    t=re.sub(r'…(\s*…)+','…',t); return sp(t)
srcE='ETCSL, University of Oxford (Black, Cunningham, Ebeling, Flückiger-Hawker, Robson, Taylor, Zólyomi), 1998–2006'
LE='CC BY-NC-SA 3.0'
have=set()
for f in sorted(os.listdir(E+'translations')):
    r=load(E+'translations/'+f); n=f[2:-4]; have.add(n)
    title=clean(r.find('.//titleStmt/title').itertext().__next__().replace('-- an English prose translation','')).strip(' -')
    ps=[];done=set()
    for el in r.find('text').iter():
        if not isinstance(el.tag,str) or el in done: continue
        if el.tag in('head','trailer'): ps.append('### '+clean(tx(el))); done.update(el.iter())
        elif el.tag=='lg' and el.get('n'): ps.append(f"**№ {el.get('n')}**")
        elif el.tag=='p':
            done.update(el.iter()); t=clean(tx(el))
            if t: ps.append((f"[строки {el.get('n')}] " if el.get('n') else '')+t)
        elif el.tag=='note': ps.append('{'+clean(''.join(el.itertext()))+'}'); done.update(el.iter())
        elif el.tag=='gap' : ps.append(clean(tx(el)))
    m=[]
    for p in ps:
        if m and m[-1].startswith('**№') and not p.startswith(('**','#')): m[-1]+=' '+p
        else: m.append(p)
    d,g=CR[n[0]]; slug=re.sub(r'[^a-z0-9]+','_',unicodedata.normalize('NFD',title).encode('ascii','ignore').decode().lower()).strip('_')[:60]
    path=f'texts/1_mesopotamia/01_sumer_literature/{d}/{n}_{slug}.md'; url='https://etcsl.orinst.ox.ac.uk/cgi-bin/etcsl.cgi?text=t.'+n
    r2=reg('ETCSL-'+n,title,'1.1 Шумерская литература','A','копии в основном ок. 2100–1700 до н.э.',g,srcE,url,LE,path,m)
    w(path,fm(id='ETCSL-'+n,title=title,genre=g,period='копии в основном ок. 2100–1700 до н.э.',original_language='шумерский',translation='английский, научный перевод',reliability='A',names_ru=r2,source=srcE,url=url,license=LE)+f'# {title}\n\n'+'\n\n'.join(m)+'\n')
# originals
for f in sorted(os.listdir(E+'transliterations')):
    r=load(E+'transliterations/'+f);n=f[2:-4];L=[]
    for l in r.iter('l'):
        ws=[(x.get('form') or '') for x in l.iter('w')]
        L.append((l.get('n') or '')+'. '+' '.join(ws).replace('c','š').replace('C','Š').replace('j','ĝ').replace('J','Ĝ').replace('X','…'))
    title=clean(r.find('.//titleStmt/title').itertext().__next__())
    w(f'originals/sumerian/{n}.txt',f'{title}\nETCSL c.{n} | {LE}\n\n'+'\n'.join(L)+'\n')
# ---------- Oracc
NS='{http://www.tei-c.org/ns/1.0}'
def br(t):
    # скобки реставрации переносятся к границам слова
    def f(m):
        x=m[0]
        if len(x)<2: return x
        core=re.sub(r'[\[\]⸢⸣]','',x)
        o=x.count('[');c=x.count(']')
        if not(o or c): return core
        pre='[' if o>c or (o and o==c) else ''; post=']' if c>o or (o and o==c) else ''
        k=re.match(r'^(.*\.\.\.|.*?)([.,;:!?"”)]*)$',core); return pre+k[1]+post+k[2]
    return re.sub(r'\S+',f,t)
V={'saa01':'The Correspondence of Sargon II, Part I: Letters from Assyria and the West|письма','saa02':'Neo-Assyrian Treaties and Loyalty Oaths|договоры и клятвы','saa03':'Court Poetry and Literary Miscellanea|гимны, поэзия, мистические тексты','saa04':'Queries to the Sungod|запросы к оракулу Шамаша, гадание','saa05':'The Correspondence of Sargon II, Part II|письма','saa06':'Legal Transactions of the Royal Court of Nineveh, Part I|сделки и суд','saa07':'Imperial Administrative Records, Part I|хозяйство двора','saa08':'Astrological Reports to Assyrian Kings|астрология и знамения','saa09':'Assyrian Prophecies|пророчества','saa10':'Letters from Assyrian and Babylonian Scholars|письма учёных, магов, врачей, астрологов','saa11':'Imperial Administrative Records, Part II|администрация','saa12':'Grants, Decrees and Gifts|указы и пожалования','saa13':'Letters from Assyrian and Babylonian Priests|письма жрецов, храмы','saa14':'Legal Transactions of the Royal Court of Nineveh, Part II|сделки и суд','saa15':'The Correspondence of Sargon II, Part III|письма','saa16':'The Political Correspondence of Esarhaddon|письма','saa17':'The Neo-Babylonian Correspondence of Sargon and Sennacherib|письма','saa18':'The Babylonian Correspondence of Esarhaddon|письма','saa19':'The Correspondence of Tiglath-pileser III and Sargon II from Calah|письма','saa20':'Assyrian Royal Rituals and Cultic Texts|ритуалы и культ','saa21':'The Correspondence of Assurbanipal, Part I|письма','saas2':'The Eponyms of the Assyrian Empire|хроники и списки эпонимов',
'riao':'Royal Inscriptions of Assyria online|царские надписи, анналы','rinap1':'Tiglath-pileser III and Shalmaneser V|царские надписи, анналы','rinap2':'Sargon II|царские надписи, анналы','rinap3':'Sennacherib|царские надписи, анналы','rinap4':'Esarhaddon|царские надписи, анналы','rinap5':'Ashurbanipal and successors|царские надписи, анналы','babylon2':'Second Dynasty of Isin|царские надписи','babylon3':'Second Dynasty of the Sealand|царские надписи','babylon4':'Bazi Dynasty|царские надписи','babylon5':'Elamite Dynasty|царские надписи','babylon6':'Babylonia: uncertain dynasties and Assyrian domination|царские надписи','babylon7':'Neo-Babylonian Dynasty|царские надписи','babylon8':'Persian Dynasty|царские надписи','babylon10':'Macedonian Dynasty|царские надписи','suhu':'Rulers of Suḫu|царские надписи'}
import glob
P0={'saa':'Новоассирийский период, VIII–VII вв. до н.э.','rin':'Новоассирийский период, 744–612 до н.э.','ria':'Ассирия, II – начало I тыс. до н.э.','bab':'Вавилония, XII–III вв. до н.э.','suh':'Суху, VIII в. до н.э.'}
seen=set()
for f in sorted(glob.glob(S+'gaigutherz_Akkademia/raw_data/tei/**/*.xml',recursive=True)):
    k=re.search(r'(saas?\d+|rinap\d|babylon\d+|riao|suhu)-teiCorpus',f)[1]; vt,g=V[k].split('|')
    proj=f.split('/raw_data/tei/')[1].split('/')[0]
    pj=proj if proj in('riao','suhu') else f'{proj}/{k}'
    coll='1.2 Ассирийские архивы (SAA)' if proj=='saao' else '1.3 Царские надписи Ассирии и Вавилонии'
    sub='02_assyrian_archives' if proj=='saao' else '03_royal_inscriptions'
    name=(k.upper() if proj=='saao' else k)+' '+vt; path=f"texts/1_mesopotamia/{sub}/{k}_{re.sub(r'[^a-z0-9]+','_',vt.lower()).strip('_')[:55]}.md"
    if proj=='saao': src=f'State Archives of Assyria online ({k.upper()}), Oracc'
    else: src=f'Oracc {pj} (Munich Open-access Cuneiform Corpus Initiative / RINAP)'
    LO='CC BY-SA 3.0'; out=[]
    for _,t in etree.iterparse(f,tag=NS+'TEI',huge_tree=True,recover=True):
        nm={x.get('type'):''.join(x.itertext()) for x in t.iter(NS+'name')}
        id=nm.get('cdlicat:id_text'); ti=nm.get('cdlicat:primary_publication') or nm.get('cdlicat:designation') or id
        dv=[d for d in t.iter(NS+'div1') if d.get('type')=='translation' and d.get('{http://www.w3.org/XML/1998/namespace}lang')=='en']
        if id and dv and (k,id) not in seen:
            seen.add((k,id)); ps=[]
            for d in dv[0].iter(NS+'div3'):
                for n in list(d.iter(NS+'note')):
                    pass
                x=br(sp(''.join(d.itertext())))
                x=re.sub(r'\.\.\.(\s*\.\.\.)+','...',x)
                if x and x!='...':
                    lab=(d.get('n') or '').strip('() ')
                    if d.get('subtype')=='dollar': x='('+x.strip('()')+')'
                    ps.append((f'[стк. {lab}] ' if lab else '')+x)
            if len(re.findall(r'[A-Za-z]{3,}',' '.join(ps)))>=8:
                url=f'http://oracc.org/{pj}/{id}'; r2=reg(f'{k}-{id}',f'{ti} ({vt})',coll,'A',P0[k[:3]],g,src,url,LO,path,ps)
                out.append(f'## {ti} [{id}]\n\nИсточник: {url}\n'+(f'Имена и темы (рус.): {", ".join(r2)}\n' if r2 else '')+'\n'+'\n\n'.join(ps))
        t.clear()
        while t.getprevious() is not None: del t.getparent()[0]
    if out: w(path,fm(title=name,genre=g,period=P0[k[:3]],original_language='аккадский / шумерский',translation='английский, научный перевод',reliability='A',texts=len(out),source=src,license=LO)+f'# {name}\n\n'+'\n\n'.join(out)+'\n')
# ---------- CDLI
need=set();T={}
cur=None
for l in open(S+'cdli/cdli_all.atf',encoding='utf8',errors='replace'):
    if l[0]=='&': m=re.match(r'&P(\d+)',l); cur=m[1].lstrip('0') if m else None; pos='';ln=''
    elif cur is None: pass
    elif l[0]=='@':
        a=l[1:].strip().lower()
        if a.startswith(('obverse','reverse','column','left','right','top','bottom','seal','surface','envelope')): T.setdefault(cur,[]).append(('@',a)) if cur in T else None
    elif re.match(r'\d+[^ ]*\. ',l): ln=l.split('.')[0]
    elif l.startswith('#tr.en'):
        x=sp(l.split(':',1)[1] if ':' in l else l[6:])
        if x: T.setdefault(cur,[]).append((ln,x))
cat={}
for r in csv.DictReader(open(S+'cdli/cdli_cat.csv',encoding='utf8',errors='replace')):
    if r['artifact_id'] in T: cat[r['artifact_id']]=r
GE=[('literary|wisdom|prayer|hymn|myth|divination|astral|ritual|incant|medical|mathem|scient|omen|liturg','literature_science','литература, мудрость, молитвы, магия, медицина'),('official|royal|monument|votive','royal_official','царские и посвятительные надписи'),('letter','letters','письма'),('legal|judicial|contract|sale|inherit|dowr|loan|marriage|adoption|court','legal','право, договоры, суд'),('lexical|school','lexical','словари и школьные тексты'),('','administrative_other','хозяйственные и прочие документы')]
B=collections.defaultdict(list);sk=collections.Counter();sig=set()
for a,ls in T.items():
    if a=='480701': continue  # перевод Спайзера (ANET), авторское право
    r=cat.get(a)
    if not r: sk['нет в каталоге']+=1;continue
    if r['is_artifact_fake'].strip().lower() in('1','true','t','yes'): sk['помечены как подделка']+=1;continue
    if r['retired'].strip().lower() in('1','true','t','yes'): sk['списанные записи']+=1;continue
    tr=[x for x in ls if x[0]!='@']
    body=' '.join(x[1] for x in tr); s=re.sub(r'\W+','',body.lower())
    if len(re.findall(r'[A-Za-z]{3,}',body))<12: sk['слишком короткие']+=1;continue
    if s in sig: sk['дубликаты']+=1;continue
    sig.add(s);B[next(i for i,x in enumerate(GE) if re.search(x[0],(r['genres'] or '').lower()))].append((a,r,ls))
def pk(p):
    m=re.search(r'ca?\.?\s*(\d{3,4})',p or '') ;return -int(m[1]) if m else 0
srcC='CDLI (Cuneiform Digital Library Initiative), cdli.earth; выгрузка из cdli-gh/ETCSL2conll'
LC='CDLI terms of use: свободно с указанием источника'
for gi,items in sorted(B.items()):
    per=collections.defaultdict(list)
    for a,r,ls in items: per[r['period'] or 'период не указан'].append((a,r,ls))
    for p,its in per.items():
        ps_=re.sub(r'[^a-z0-9]+','_',p.split('(')[0].lower()).strip('_') or 'unknown'
        path=f"texts/1_mesopotamia/04_tablets_cdli/{GE[gi][1]}/{ps_}.md"; out=[]
        for a,r,ls in sorted(its,key=lambda x:int(x[0])):
            pid='P'+a.zfill(6); t='';ps=[]
            for ln,x in ls:
                if ln=='@':
                    if t: ps.append(t);t=''
                    if ps and ps[-1].startswith('('): ps[-1]=f'({x})'
                    else: ps.append(f'({x})')
                else: t+=(' ' if t else '')+x
            if t: ps.append(t)
            elif ps and ps[-1].startswith('('): ps.pop()
            url='https://cdli.earth/'+pid; ti=r['designation'] or pid
            r2=reg('CDLI-'+pid,f"{ti} ({GE[gi][2]}, {p})",'1.4 Таблички CDLI','B',p,(r['genres'] or GE[gi][2]),srcC,url,LC,path,ps)
            out.append(f"## {ti} [{pid}]\n\nПериод: {p}. Место находки: {r['provenience'] or 'неизвестно'}. Жанр: {r['genres'] or '—'}. Источник: {url}\n"+(f'Имена и темы (рус.): {", ".join(r2)}\n' if r2 else '')+'\n'+'\n\n'.join(ps))
        w(path,fm(title=f'{GE[gi][2]} — {p}',period=p,reliability='B',texts=len(out),translation='английский, переводы сотрудников и участников CDLI',source=srcC,license=LC)+'\n\n'.join(out)+'\n')
print('CDLI пропущено',dict(sk))
# ---------- Gutenberg
GB=[('9914','05','Budge — The Babylonian Legends of the Creation (Enuma Elish), 1921','Энума элиш: перевод и комментарий','C'),
('7096','05','Budge — The Babylonian Story of the Deluge (Gilgamesh), 1920','Эпос о Гильгамеше, потоп','C'),
('11000','05','Jastrow, Clay — An Old Babylonian Version of the Gilgamesh Epic, 1920','Гильгамеш, старовавилонская версия','C'),
('18897','05','Langdon — The Epic of Gilgamish (Philadelphia tablet), 1917','Гильгамеш, филадельфийская табличка','C'),
('17150','05','Johns — The Oldest Code of Laws in the World (Hammurabi), 1903','Законы Хаммурапи','C'),
('28674','05','Johns — Babylonian and Assyrian Laws, Contracts and Letters, 1904','законы, договоры, письма','C'),
('31935','05','Langdon — Sumerian Liturgies and Psalms, 1919','шумерские литургии','C'),
('48094','05','Vanderburgh — Sumerian Hymns from the British Museum, 1908','шумерские гимны','C'),
('35791','06','Jastrow — Babylonian-Assyrian Birth-Omens, 1914','исследование: знамения','C'),
('20758','06','Jastrow — The Religion of Babylonia and Assyria, 1898','исследование: религия','C'),
('25080','06','Sayce — Babylonians and Assyrians: Life and Customs, 1899','исследование: быт и обычаи','C'),
('49345','06','King — A History of Sumer and Akkad, 1910','исследование: история','C'),
('6559','06','Olmstead — Assyrian Historiography, 1916','исследование: источники','C'),
('9411','07','Budge — Legends of the Gods: The Egyptian Texts, 1912','египетские мифы','C'),
('30508','07','Gunn — The Instruction of Ptah-Hotep and Ke-Gemni, 1906','египетские поучения','C'),
('7386','07','Petrie, Griffith — Egyptian Tales, First Series, 1895','египетские сказки','C'),
('7413','07','Petrie, Griffith — Egyptian Tales, Second Series, 1895','египетские сказки','C')]
SN={'05':'05_classic_translations','06':'06_classic_studies','07':'09_classic_translations'}
CN={'05':'1.5 Классические переводы (1903–1928)','06':'1.6 Классические исследования (1898–1916)','07':'2.9 Египет: классические переводы'}
for no,c,ti,g,gr in GB:
    d=glob.glob(S+f'gut/*_{no}')[0]; fs=[f'{d}/{no}{x}.txt' for x in('-0','-8','')]; f=next(x for x in fs if os.path.exists(x))
    b=open(f,'rb').read()
    try: t=b.decode('utf-8-sig')
    except UnicodeDecodeError: t=b.decode('cp1252',errors='replace')
    t=t.replace('\r\n','\n'); a=re.search(r'\*\*\*\s*START OF.*?\*\*\*[^\n]*\n',t,re.S); z=re.search(r'\*\*\*\s*END OF|End of (the )?Project Gutenberg',t)
    if not a or not z: print('MARK?',no,bool(a),bool(z))
    t=t[a.end() if a else 0:z.start() if z else len(t)]
    t=re.sub(r'\n\s*(E-text prepared|Produced by|Transcribed)[^\n]*(\n[^\n]+)*','\n',t,count=1)
    ps=[p.strip('\n') for p in re.split(r'\n\s*\n',t) if p.strip()]
    ps=[re.sub(r'\s*\n\s*',' ',p).strip() if sum(len(x)>50 for x in p.split('\n'))>=len(p.split('\n'))*0.5 else '\n'.join(x.strip() for x in p.split('\n')) for p in ps]
    slug=re.sub(r'[^a-z0-9]+','_',ti.lower()).strip('_')[:60]; TR='2' if c=='07' else '1'; path=f'texts/{DIR[TR]}/{SN[c]}/{slug}.md'
    per='источники III–I тыс. до н.э.'; url=f'https://www.gutenberg.org/ebooks/{no}'; src='Оцифровка Project Gutenberg'
    r2=reg('PG-'+no,ti,CN[c],gr,per,g,src,url,'общественное достояние',path,ps)
    w(path,fm(id='PG-'+no,title=ti,genre=g,reliability=gr,note='Старый академический труд: чтения имён и часть выводов устарели, сверять с A',names_ru=r2,source=src,url=url,license='общественное достояние')+f'# {ti}\n\n'+'\n\n'.join(ps)+'\n')

exec(open('/home/claude/scripts/build_other.py',encoding='utf8').read())
[x.close() for x in JS.values()]
with open(O+'CATALOG.csv','w',encoding='utf-8-sig',newline='') as f:
    c=csv.writer(f);c.writerow('id,цивилизация,название,раздел,достоверность,период,жанр,слов,язык_перевода,передача,источник,ссылка,лицензия,файл'.split(','));c.writerows(CAT)
with open(O+'texts/00_glossary_ru.md','w',encoding='utf8') as f:
    f.write('# Словарь имён: английские и шумеро-аккадские формы → русские\n\nСправочник составлен для этого архива (не древний источник).\n\n')
    for g in G: f.write(f"- **{g[1]}** — {re.sub(r'\(\?!.*?\)','',g[0]).replace('|',', ')}"+(f'. {g[2]}' if g[2] else '')+'\n')
with open(O+'texts/00_glossary_ru.md','a',encoding='utf8') as f:
    for k in '2345':
        f.write(f'\n## {CIV[k]}\n\n')
        for a,b,c,d in G2:
            if a==k: f.write(f"- **{c}** — {b.replace('|',', ')}"+(f'. {d}' if d else '')+'\n')
json.dump(stats,open('/home/claude/scripts/stats.json','w'),ensure_ascii=False,indent=1)
for k,v in stats.items(): print(k,v)
print(len(CAT))
