# Собирает из data/*.jsonl тома для RAG с двумя уровнями: база -> книга
import json,glob,re,os,csv,collections,shutil,sys
R=sys.argv[1].rstrip('/')+'/'; B=R+'books/'; shutil.rmtree(B,ignore_errors=True)
CAT={r['id']:r for r in csv.DictReader(open(R+'CATALOG.csv',encoding='utf-8-sig'))}
T=collections.OrderedDict()
for f in sorted(glob.glob(R+'data/*.jsonl')):
    for l in open(f,encoding='utf8'):
        d=json.loads(l); i=d['id'].rsplit('#',1)[0]; b=d['text'].split('\n',1)[1]; ru=''
        m=re.match(r'\[рус\.: (.*?)\]\n',b)
        if m: ru=m[1]; b=b[m.end():]
        x=T.setdefault(i,dict(d,id=i,ru=ru,body=[])); x['body'].append(b)
PER={'uruk iv':'Урук IV','uruk iii':'Урук III','proto-elamite':'Протоэламский','ed i-ii':'Раннединастический I–II','ed iiia':'Раннединастический IIIa','ed iiib':'Раннединастический IIIb','ebla':'Эбла','old akkadian':'Староаккадский','lagash ii':'Лагаш II (Гудеа)','ur iii':'III династия Ура','early old babylonian':'Исин-Ларса','old babylonian':'Старовавилонский','old assyrian':'Староассирийский','middle babylonian':'Средневавилонский','middle assyrian':'Среднеассирийский','middle hittite':'Среднехеттский','middle elamite':'Среднеэламский','early neo-babylonian':'Ранний нововавилонский','neo-assyrian':'Новоассирийский','neo-babylonian':'Нововавилонский','achaemenid':'Ахеменидский','hellenistic':'Эллинистический'}
def era(p):
    k=p.split('(')[0].strip().lower(); m=re.search(r'\(ca?\.? *([^)]*)\)',p)
    y=m[1].replace('BC','до н.э.').replace('-','–') if m else ''
    return (PER.get(k,'Период не указан' if 'не указан' in p or 'uncertain' in k or not k or 'unknown' in k else p.split('(')[0].strip())+(f' ({y})' if y else ''))
def yr(p):
    m=re.search(r'(\d{3,4})',p); return -int(m[1]) if m else 0
LT={'ludlul bēl nēmeqi) composite':'Невинный страдалец (Лудлуль бел немеки)','Descent of Ishtar (composite)':'Нисхождение Иштар','Poor Man of Nippur) composite':'Бедняк из Ниппура','Gilgamesh and Aga) composite':'Гильгамеш и Ага','Enkidu and the Netherworld) composite':'Гильгамеш, Энкиду и подземный мир','Why do you curse me?) composite':'Врач из Исина («Зачем ты меня бранишь?»)','Laws of Hammurapi':'Законы Хаммурапи','Laws of Ur-Namma':'Законы Ур-Намму','Laws of Lipit-Ishtar':'Законы Липит-Иштара','Laws of Eshnunna':'Законы Эшнунны','MA Laws':'Среднеассирийские законы'}
for x in T.values():
    if x['id'].startswith('CDLI-'):
        x['title']=x['title'].rsplit(' (',1)[0] if x['title'].count(' (')==1 else re.split(r' \((?=[а-я])',x['title'])[0]
        for a,b in LT.items():
            if a in x['title']: x['title']=b+' — '+x['title']
P=lambda x:CAT[x['id']]['файл']
def saa(x): return re.search(r'/(saas?\d+)_',P(x))
SEC_SAA={'saa01':'Письма Саргона II: Ассирия и запад','saa02':'Договоры и клятвы верности','saa03':'Придворная поэзия, гимны и мистические тексты','saa04':'Запросы к богу солнца (гадание)','saa05':'Письма Саргона II: север и северо-восток','saa06':'Сделки двора Ниневии, часть 1','saa07':'Хозяйственные записи двора, часть 1','saa08':'Астрологические отчёты царям','saa09':'Пророчества','saa10':'Письма учёных: астрологи, заклинатели, врачи','saa11':'Хозяйственные записи двора, часть 2','saa12':'Указы, пожалования и дары','saa13':'Письма жрецов','saa14':'Сделки двора Ниневии, часть 2','saa15':'Письма Саргона II: Вавилония и восток','saa16':'Политическая переписка Асархаддона','saa17':'Вавилонские письма Саргону и Синаххерибу','saa18':'Вавилонские письма Асархаддону','saa19':'Письма Тиглатпаласара III и Саргона II из Кальху','saa20':'Царские ритуалы и культ','saa21':'Переписка Ашшурбанапала','saas2':'Списки эпонимов'}
SEC_RI=[('riao','Ранние и средние цари Ассирии'),('rinap1','Тиглатпаласар III и Салманасар V'),('rinap2','Саргон II'),('rinap3','Синаххериб'),('rinap4','Асархаддон'),('rinap5','Ашшурбанапал и преемники'),('babylon2','II династия Исина'),('babylon6','Разные династии и ассирийское господство'),('babylon7','Нововавилонская династия: Навуходоносор II, Набонид'),('babylon8','Персидские цари'),('babylon10','Македонские и селевкидские цари'),('suhu','Правители Суху')]
def ri(x): return next((n,s) for n,(k,s) in enumerate(SEC_RI) if f'/{k}_' in P(x))
C1={'0':'Древние каталоги','1':'Мифы и эпос','2':'','3':'Литературные письма','4':'','5':'Школа, диспуты, поучения','6':'Пословицы'}
M11={'1.1':'Энки','1.2':'Энлиль и Нинлиль','1.3':'Инанна','1.4':'Инанна и Думузи','1.5':'Нанна','1.6':'Нинурта','1.7':'Прочие боги, потоп, изгнание Марту','1.8':'Герои: Гильгамеш, Лугальбанда, Энмеркар'}
def ets(x):
    n=x['id'][6:]; a=n[0]
    if a=='1': return (n[:3],M11.get(n[:3],'Мифы'))
    if a=='2': return (n[:3],{'2.1':'Царский список и история','2.2':'Плачи о городах'}.get(n[:3],'Царские гимны и сказания: '+{'2.3':'','2.4':''}.get(n[:3],'')).strip(': ') if n[:3] in('2.1','2.2') else 'Гимны и сказания о царях')
    return (a,C1[a] or 'Гимны богам и храмам')
LAW=re.compile(r'\b(laws?|codex|code)\b',re.I)
def base(x): return x['title'].split(': ')[0]
def one(s): return lambda x:(0,s)
def mand(x): n=int(x['id'][3:].split('.')[0]); return (n,f'Мандала {n}')
def cd(x): return P(x).split('04_tablets_cdli/')[1].split('/')[0] if '04_tablets' in P(x) else ''
CG={'literature_science':'Литература, молитвы, заклинания','lexical':'Словари и школьные тексты','letters':'Письма','legal':'Сделки и суд','administrative_other':'Хозяйство','royal_official':'Царские надписи'}
KN={'amarna':(1,'Амарна: Эхнатон и культ Атона'),'ramessiden':(2,'Рамессиды'),'felsinschriften':(3,'Наскальные надписи'),'tuebingerstelen':(4,'Стелы'),'smaek':(5,'Статуи')}
def tomb(x):
    y=yr(x['period'])
    return (4,'Датировка не указана') if y==0 else (0,'Древнее царство: III–IV династии и широкие датировки') if y<-2520 else (1,'Древнее царство: V династия') if y<-2363 else (2,'Древнее царство: VI династия') if y<-2235 else (3,'После Древнего царства')
def pf(x): return os.path.basename(P(x))[:-3]
def cl(x): return (0,{'05_china':''}.get('','')+CAT[x['id']]['источник'].split(';')[0]) if not x['id'].startswith('PG-') else (0,x['title'])
def is_(c): return x_c(c)
def col(c): return lambda x:x['collection'].startswith(c+' ')
def ids(*p): return lambda x:x['id'].split('-')[0] in p or x['id'] in p
law=lambda x:cd(x)=='royal_official' and bool(LAW.search(x['title'])) 
# имя, подзаголовок, отбор, раздел внутри тома, база
V=[
('Шумер Мифы и эпос','Энки, Инанна, Думузи, Гильгамеш, потоп',lambda x:col('1.1')(x) and x['id'][6] in'01',ets,1),
('Шумер Цари и плачи','Царский список, плачи о городах, гимны царям, письма',lambda x:col('1.1')(x) and x['id'][6] in'23',ets,1),
('Шумер Гимны богам','Гимны богам и храмам',lambda x:col('1.1')(x) and x['id'][6]=='4',ets,1),
('Шумер Мудрость','Поучения, диспуты, школа, пословицы',lambda x:col('1.1')(x) and x['id'][6] in'56',ets,1),
('Вавилон Законы и сделки','Законы Хаммурапи, Ур-Намму и другие; договоры и суд',lambda x:law(x) or cd(x)=='legal',lambda x:(0,'Своды законов') if law(x) else (1,'Сделки и суд'),1),
('Вавилон Магия и молитвы','Таблички CDLI: заклинания, молитвы, поэмы, словари',lambda x:cd(x) in('literature_science','lexical'),lambda x:(cd(x)=='lexical',CG[cd(x)]+' — '+era(x['period'])),1),
('Вавилон Письма и быт','Таблички CDLI: письма, хозяйство, учёт',lambda x:cd(x) in('letters','administrative_other'),lambda x:(cd(x)!='letters',yr(x['period']),CG[cd(x)]+' — '+era(x['period'])),1),
('Вавилон Цари','Царские надписи Вавилонии I тыс. до н.э.',lambda x:col('1.3')(x) and ri(x)[0]>5,ri,1),
('Шумер Надписи царей','Царские и посвятительные надписи: Лагаш, Аккад, Ур, Исин, Ларса',lambda x:cd(x)=='royal_official' and not law(x),lambda x:(yr(x['period']),era(x['period'])),1),
('Ассирия Цари','Анналы и надписи ассирийских царей',lambda x:col('1.3')(x) and ri(x)[0]<=5,ri,1),
('Ассирия Вера и магия','Гадания, астрология, пророчества, ритуалы, письма учёных и жрецов',lambda x:col('1.2')(x) and saa(x)[1] in('saa03','saa04','saa08','saa09','saa10','saa13','saa20'),lambda x:(saa(x)[1],SEC_SAA[saa(x)[1]]),1),
('Ассирия Письма','Государственная переписка',lambda x:col('1.2')(x) and saa(x)[1] in('saa01','saa05','saa15','saa16','saa17','saa18','saa19','saa21'),lambda x:(saa(x)[1],SEC_SAA[saa(x)[1]]),1),
('Ассирия Право и двор','Договоры, сделки, указы, хозяйство, эпонимы',lambda x:col('1.2')(x) and saa(x)[1] in('saa02','saa06','saa07','saa11','saa12','saa14','saas2'),lambda x:(saa(x)[1],SEC_SAA[saa(x)[1]]),1),
('Гильгамеш Старые переводы','Томпсон 1928, Бадж 1920, Ястров и Клей 1920, Лэнгдон 1917',ids('THOMPSON','PG-7096','PG-11000','PG-18897'),cl,1),
('Энума элиш и мифы','Старые переводы: Кинг 1902, Бадж 1921; Иштар, Адапа, злые духи',ids('KING','PG-9914','ANE'),cl,1),
('Хаммурапи Старые переводы','Законы и письма: Кинг, Джонс 1903–1904',ids('KINGHAM','PG-17150','PG-28674'),cl,1),
('Шумер Литургии 1908-1919','Старые переводы: Лэнгдон, Вандербург',ids('PG-31935','PG-48094'),cl,1),
('История Месопотамии','Старые исследования 1898–1916: религия, быт, история',col('1.6'),cl,1),
('Египет Литература','Повести, поучения, гимны, магия',col('2.1'),one('Литература, поучения, гимны, магия'),2),
('Египет Тексты пирамид','Заупокойные изречения царей Древнего царства',col('2.2'),one('Тексты пирамид'),2),
('Египет Книга мёртвых','Рукописи Нового царства',col('2.3'),one('Книга мёртвых'),2),
('Египет Медицина','Папирусы Эберса, Эдвина Смита и др.',col('2.4'),one('Медицина'),2),
('Египет Письма','Частные и служебные письма',col('2.5'),one('Письма'),2),
('Египет Гробницы','Надписи гробниц, жертвенные формулы, сцены быта',col('2.6'),tomb,2),
('Египет Фараоны и Амарна','Царские и наскальные надписи, Эхнатон, храмовые архивы',lambda x:col('2.7')(x) or col('2.8')(x),lambda x:(9,'Храмовые архивы') if col('2.8')(x) else next(v for k,v in KN.items() if k in pf(x)),2),
('Египет Старые переводы','Бадж, Питри, Ганн: Книга мёртвых, Амдуат, Книга врат, сказки',lambda x:col('2.9')(x) and x['id'].split('-')[0] not in('BREASTED','TUT'),cl,2),
('Египет Исследования','Брэстед 1912, Бадж 1923',ids('BREASTED','TUT'),cl,2),
('Ригведа','Все 1028 гимнов, перевод Гриффита',ids('RV'),mand,3),
('Ригведа Комментарии','Мюллер 1891, Ольденберг 1897',ids('SBE32','SBE46'),cl,3),
('Атхарваведа','Заговоры и гимны: Гриффит (книги 10–20), Блумфилд (подборка)',col('3.2'),cl,3),
('Яджурведа','Жертвенные формулы: Кейт, Гриффит',col('3.3'),cl,3),
('Шатапатха-брахмана','Объяснение ведийских ритуалов (моложе 3000 лет)',col('3.4'),lambda x:(x['id'],'Том SBE '+x['id'][6:8]) ,3),
('Авеста Гаты и Ясна','Гаты Заратуштры, Ясна, перевод Миллза',col('4.1'),cl,4),
('Авеста Младшая','Вендидад и Яшты, перевод Дармстетера (моложе 3000 лет)',col('4.2'),cl,4),
('Китай Шуцзин','Книга документов, перевод Легга',col('5.1'),cl,5),
('Китай Шицзин','Книга песен, переводы Легга',col('5.2'),cl,5),
('Китай Ицзин','Книга перемен, перевод Легга',col('5.3'),cl,5)]
CV={1:'Месопотамия',2:'Египет',3:'Индия',4:'Иран',5:'Китай'}
OLD={'Гильгамеш Старые переводы','Энума элиш и мифы','Хаммурапи Старые переводы','Шумер Литургии 1908-1919','История Месопотамии','Египет Старые переводы','Египет Исследования'}
FD={**CV,6:'Старые переводы'}
CORE=['Шумер Мифы и эпос','Шумер Гимны богам','Шумер Мудрость','Вавилон Законы и сделки','Вавилон Магия и молитвы','Ассирия Вера и магия','Гильгамеш Старые переводы','Энума элиш и мифы','Египет Литература','Египет Тексты пирамид','Ригведа','Авеста Гаты и Ясна','Китай Шуцзин']
GR={'A':'A — современное научное издание','B':'B — научная база CDLI, переводы разного качества','C':'C — академический перевод или труд конца XIX – начала XX века, местами устарел'}
L={'en':'английский','de':'немецкий'}
W=lambda t:len(t.split()); flat=lambda s:re.sub(r'\s+',' ',s).strip()
def esc(t): # внутренние заголовки -> жирный текст; строка не должна стать заголовком или линией
    o=[]
    for l in t.split('\n'):
        m=re.match(r'#{1,6}\s+(.*)',l); l=f'**{m[1].strip()}**' if m else l
        if re.match(r'^(\s*[-=_*]\s*){3,}$',l): l='\\'+l.strip()
        o.append(l)
    return '\n'.join(o)
used=collections.Counter();IDX=[]
for name,sub,sel,sec,civ in V:
    X=[x for x in T.values() if sel(x)]; assert X,name
    for x in X: used[x['id']]+=1
    S=collections.OrderedDict()
    for x in X: S.setdefault(sec(x),[]).append(x)
    ks=list(S) if name.startswith(('Гильг','Энума','Хамм','Истор','Авест','Атхар','Яджур','Египет Ст','Египет Ис','Ригведа К','Шумер Л','Китай')) else sorted(S,key=lambda k:tuple((isinstance(v,str),v) for v in k))
    if name=='Шатапатха-брахмана':
        Q=collections.OrderedDict()
        for k in ks: Q.setdefault((0,k[1]),[]).extend(S[k])
        S=Q;ks=list(Q)
    langs=sorted({L[x['lang']] for x in X}); gr=sorted({x['reliability'] for x in X})
    o=[f'# {name}',f'*{sub}*','## О книге']
    src=list(collections.OrderedDict.fromkeys(x['source'].split('; электронный')[0] for x in X)); pers=collections.Counter(x['period'] for x in X)
    n=sum(W(b) for x in X for b in x['body'])
    p=[f'- **Цивилизация:** {CV[civ]}',f'- **Содержание:** {sub}',f'- **Текстов:** {len(X)}, слов: около {round(n,-3) or n}',f'- **Язык перевода:** {", ".join(langs)}',f'- **Достоверность:** {"; ".join(GR[g] for g in gr)}',f'- **Как дошёл текст:** {"; ".join(sorted({x["transmission"] for x in X}))}',f'- **Лицензия:** {"; ".join(sorted({x["license"] for x in X}))}']
    if len(pers)<=6: p.append(f'- **Датировка:** {"; ".join(pers)}')
    p.append('- **Источники:**'); p+=[f'  - {s}' for s in src[:40]]
    o.append('\n'.join(p))
    o.append('**Обозначения:** [слово] — восстановлено издателем; ... — утрачено; (слово) — добавлено переводчиком; (?) — перевод неуверенный; {…} — примечание издателя; [стк. 4] — номер строки. Код вида ETCSL-1.4.1 рядом с заголовком — идентификатор текста, по нему нужно ссылаться.')
    if any(x['id'].startswith('AED-') for x in X): o.append('Адрес текста в интернете: https://thesaurus-linguae-aegyptiae.de/text/ и далее код после «AED-».')
    if any(x['id'].startswith('CDLI-') for x in X): o.append('Адрес текста в интернете: https://cdli.earth/ и далее код после «CDLI-».')
    for k in ks:
        o.append('## '+flat(k[-1])); buf=[]
        def flush():
            global buf_n
            if not buf: return
            if len(buf)==1: full(buf[0])
            else:
                o.append(f'### {flat(k[-1])[:70]}: короткие тексты, {buf[0]["id"]} – {buf[-1]["id"]}')
                for x in buf: o.append(f'**{flat(x["title"])}** ({x["id"]}; {flat(x["period"])}'+(f'; {x["ru"]}' if x['ru'] else '')+') '+esc('\n\n'.join(x['body'])))
            buf.clear()
        def full(x):
            t=flat(x['title']); o.append(f'### {t} ({x["id"]})')
            a=x['id'].split('-')[0]
            m=f'Датировка: {flat(x["period"]).rstrip(".")}. Достоверность: {x["reliability"]}. Перевод: {L[x["lang"]]}.'
            if a not in('AED','CDLI'): m+=f' Ссылка: {x["url"]}'
            if x['ru']: m+=f'\nИмена и темы: {x["ru"]}.'
            o.append(m); ps=[q for b in x['body'] for q in b.split('\n\n')]; cur=0;part=1;tot=sum(map(W,ps)); short=(t[:60]+'…') if len(t)>61 else t
            for q in ps:
                if cur>=400 and tot>650:
                    part+=1;cur=0;o.append(f'#### {short} ({x["id"]}), часть {part}')
                o.append(esc(q));cur+=W(q)
        for x in S[k]:
            w=sum(map(W,x['body']))
            if w<40:
                buf.append(x)
                if sum(W(b) for y in buf for b in y['body'])+12*len(buf)>300: flush()
            else: flush(); full(x)
        flush()
    g=6 if name in OLD else civ; d=f'{B}{g}_{FD[g]}'; os.makedirs(d,exist_ok=True); txt='\n\n'.join(o)+'\n'; open(f'{d}/{name}.md','w',encoding='utf8').write(txt)
    IDX.append((g,name,sub,len(X),n,'/'.join(gr),', '.join(langs),len(txt.encode())/1e6))
bad=[i for i in T if used[i]!=1]; print('тексты не ровно в одном томе:',len(bad),bad[:8],[ (T[i]['title'],used[i]) for i in bad[:4]])
print('своды законов:',[x['title'][:60] for x in T.values() if law(x)])
s="""# Тома для загрузки в RAG

В RAG два уровня: база и книга внутри неё. Поэтому каждая папка здесь — готовая база, а каждый файл — книга. Имена книг начинаются с темы, чтобы их было видно на узкой карточке.

## Какие базы создать

1. **Древности** — общая база для вопросов обо всём сразу и для сравнения традиций. В неё положить 13 главных книг:
"""+''.join(f'   - {c}\n' for c in CORE)+"""2. **Месопотамия, Египет, Индия, Иран, Китай** — по базе на папку, для глубоких вопросов по одной традиции.
3. **Старые переводы** — папка 6. Работы 1895–1928 годов отдельно, чтобы не вытесняли современные издания.

Книги из базы «Древности» есть и в базах по традициям. Это сделано нарочно; дубли не мешают, пока вопрос задаётся одной базе.

## Настройки

- Резать по заголовкам `###` (один текст) и `####` (часть длинного текста, 400–650 слов). Перекрытие 10–15 %.
- Заголовок `###` нужно сохранять в каждом чанке: в нём название и код источника.
- Модель эмбеддингов многоязычная: вопросы русские, тексты английские и немецкие.
- Файл `SYSTEM_PROMPT.md` вставить в инструкцию ассистента.

"""
for c in FD:
    s+=f'## База «{FD[c]}»\n\n| Книга | Содержание | Текстов | Слов, тыс. | Уровень | Язык перевода |\n|---|---|---|---|---|---|\n'+''.join(f'| {n} | {u} | {t} | {round(w/1000)} | {g} | {l} |\n' for a,n,u,t,w,g,l,_ in IDX if a==c)+'\n'
open(B+'СПИСОК ТОМОВ.md','w',encoding='utf8').write(s)
assert all(c in [i[1] for i in IDX] for c in CORE)
print(len(IDX),'томов;',sum(i[3] for i in IDX),'текстов;',sum(i[4] for i in IDX),'слов')
# полнота: каждый абзац каждого текста есть в его томе
have=collections.Counter()
for f in glob.glob(B+'*/*.md'):
    for q in open(f,encoding='utf8').read().rstrip('\n').split('\n\n'):
        have[q]+=1; m=re.match(r'\*\*.*?\*\* \((?:ETCSL|AED|CDLI|saa|rinap|riao|babylon|suhu|RV|AV|[A-Z]+\d*)[^\n]*?\) (.*)$',q,re.S)
        if m: have[q]+=0
short=[k for k in have if k.startswith('**')]; bye={}
for k in short:
    m=re.search(r'\(([A-Za-z0-9]+-[^;()\s]+); ',k)
    if m: bye[m[1]]=k
miss=[]
for x in T.values():
    for b in x['body']:
        for q in b.split('\n\n'):
            e=esc(q).strip('\n')
            if e and e not in have and esc(q) not in have and not bye.get(x['id'],'').endswith(e): miss.append((x['id'],q[:80]))
print('потеряно абзацев:',len(miss),miss[:6])
