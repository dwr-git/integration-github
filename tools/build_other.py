# ---------- Египет: корпус AED/TLA
TR='2';LANG='de';TRANS='древний носитель'
A=S+'new/simondschweitzer_aed-tei/'
srcA='Берлинский корпус египетских текстов: S. D. Schweitzer, AED-TEI (doi 10.5281/zenodo.3580939), по данным Thesaurus Linguae Aegyptiae, BBAW, январь 2018'
LA='CC BY-SA 4.0'
MP={'sawlit':('2.1 Египет: литература, поучения, гимны','01_literature','литература, поучения, гимны, магия'),'bbawpyramidentexte':('2.2 Египет: Тексты пирамид','02_pyramid_texts','заупокойные изречения царей'),'tb':('2.3 Египет: Книга мёртвых (рукописи)','03_book_of_the_dead','заупокойные изречения'),'sawmedizin':('2.4 Египет: медицина','04_medicine','медицина, лечебная магия'),'bbawbriefe':('2.5 Египет: письма','05_letters','письма'),
'bbawgrabinschriften':('2.6 Египет: надписи гробниц','06_tomb_inscriptions','надписи гробниц, жертвенные формулы, сцены быта'),'bbawamarna':('2.7 Египет: государственные надписи и Амарна','07_state_and_amarna','Амарна, культ Атона'),'bbawramessiden':('2.7 Египет: государственные надписи и Амарна','07_state_and_amarna','царские надписи Рамессидов'),'bbawfelsinschriften':('2.7 Египет: государственные надписи и Амарна','07_state_and_amarna','наскальные надписи'),'tuebingerstelen':('2.7 Египет: государственные надписи и Амарна','07_state_and_amarna','стелы'),'smaek':('2.7 Египет: государственные надписи и Амарна','07_state_and_amarna','статуи'),'bbawarchive':('2.8 Египет: храмовые архивы','08_temple_accounts','хозяйство храмов при пирамидах')}
sk=collections.Counter();EB=collections.defaultdict(list);sg={}
def g1(p,s,d=''):
    m=re.search(p,s,re.S); return html.unescape(re.sub(r'<[^>]+>',' ',m[1])).strip() if m else d
rows=[l.rstrip('\n').split('\t') for l in open(A+'concordance_name_text_id.csv',encoding='utf8')]
for name,i in rows:
    k,rest=html.unescape(name).split(':',1)
    if k not in MP: sk['поздние разделы (моложе 3000 лет)']+=1;continue
    f=A+'files/'+i
    if not os.path.exists(f+'_st.xml') or 'Test Köhler' in rest: sk['нет перевода']+=1;continue
    st=open(f+'_st.xml',encoding='utf8').read(); base=open(f+'.xml',encoding='utf8').read()
    nb=re.search(r'notBefore="(-?\d+)"',st);na=re.search(r'notAfter="(-?\d+)"',st)
    nb=int(nb[1]) if nb else None;na=int(na[1]) if na else None
    if nb is not None and nb>-1000: sk['моложе 3000 лет']+=1;continue
    b=st[st.index('<text'):]
    line={};cur=''
    for m in re.finditer(r'<s xml:id="([^"]+)"|<lb n="([^"]*)"',base[base.index('<text'):]):
        if m[1]: sid=m[1]; line.setdefault(sid,None)
        else:
            cur=m[2].strip('[] ')
            if line.get(sid) is None: line[sid]=cur
    sen=[]
    for m in re.finditer(r'<s xml:lang="(\w+)" corresp="src:([^"]+)">(.*?)</s>',b,re.S):
        t=sp(html.unescape(html.unescape(re.sub(r'<[^>]+>','',m[3]))).replace('$',''))
        if t: sen.append((line.get(m[2]) or '',t))
    body=' '.join(x[1] for x in sen)
    if len(re.findall(r'[A-Za-zÄÖÜäöüß]{3,}',body))<8: sk['слишком короткие']+=1;continue
    s0=(k,re.sub(r'\W+','',body.lower()))
    if s0 in sg: sk['дубликаты']+=1;continue
    sg[s0]=1
    ps=[]
    for j in range(0,len(sen),6):
        c=sen[j:j+6]; l=next((x[0] for x in c if x[0]),''); ps.append((f'[стк. {l}] ' if l else '')+' '.join(x[1] for x in c))
    a,_,z=rest.partition('//'); a=a.strip('〈〉 ');z=z.strip('〈〉 ')
    title=z if (z==a or not a) else (a if z in('TEXT','') else f'{z} — {a}')
    ms=sp(g1(r'<msName>(.*?)</msName>',st)); place=sp(re.sub(r'<note>.*?</note>','',g1(r'<origPlace[^>]*>(.*?)(?:<note>|</origPlace>)',st)))
    dy=sp(g1(r'<date type="earliest"[^>]*>(.*?)</date>',st))
    if ms and ms not in title: title+=f' ({ms})'
    per=(f'ок. {-nb}–{-na} до н.э.' if nb is not None and na is not None and na<0 else (f'не ранее ок. {-nb} до н.э.' if nb is not None else 'датировка не указана'))+(f' ({dy})' if dy else '')
    EB[k].append((title,i,per,place,ps,nb or 0))
def nat(x): return [int(y) if y.isdigit() else y for y in re.split(r'(\d+)',x)]
for k,its in EB.items():
    col,d,g=MP[k]; its.sort(key=lambda x:[(0,y,'') if isinstance(y,int) else (1,0,y) for y in nat(x[0])]) if k!='bbawgrabinschriften' else its.sort(key=lambda x:(x[5],x[3],x[1]))
    out=[];part=1;size=0
    def flush():
        global out,part,size
        if out:
            n=f"{k.replace('bbaw','').replace('saw','')}"+(f'_{part:02d}' if len(its)>350 else '')
            w(f'texts/2_egypt/{d}/{n}.md',fm(title=f'{g} — {k}, часть {part}',genre=g,original_language='египетский',translation='НЕМЕЦКИЙ, научный перевод',reliability='A',transmission=TRANS,texts=len(out),source=srcA,license=LA)+'\n\n'.join(out)+'\n'); part+=1;out=[];size=0
    for title,i,per,place,ps,_ in its:
        url='https://thesaurus-linguae-aegyptiae.de/text/'+i
        n=f"{k.replace('bbaw','').replace('saw','')}"+(f'_{part:02d}' if len(its)>350 else '')
        r2=reg('AED-'+i,title,col,'A',per,g,srcA,url,LA,f'texts/2_egypt/{d}/{n}.md',ps)
        e=f'## {title} [{i}]\n\nДатировка: {per}. '+(f'Место: {place}. ' if place else '')+f'Источник: {url}\n'+(f'Имена и темы (рус.): {", ".join(r2)}\n' if r2 else '')+'\n'+'\n\n'.join(ps)
        out.append(e);size+=len(e)
        if size>700000: flush()
    flush()
print('AED пропущено',dict(sk))
# ---------- Старые переводы из зеркала sacred-texts
LANG='en'; M=S+'maha/sacred_obsidian_vault/'; PD='общественное достояние'
def page(f):
    s=open(f,encoding='utf8').read()
    if s.count('\ufffd')>20: return None
    s=''.join(c.encode('latin-1').decode('cp1252','ignore') if '\x80'<=c<='\x9f' else c for c in s)
    m=re.search(r'at sacred-texts\.com.*?<hr[^>]*>',s,re.S|re.I)
    if m: s=s[m.end():]
    else:
        h=re.search(r'<hr[^>]*>',s); s=s[h.end():] if h else s
    s=re.sub(r'<hr[^>]*>\s*<center>\s*(<div[^>]*>\s*)?<a [^>]*>\s*Next.*$','',s,flags=re.S|re.I)
    s=re.sub(r'<a [^>]*href="#fn_[^"]*"[^>]*>.*?</a>','',s,flags=re.S|re.I)
    s=re.sub(r'<a [^>]*name="page_[^"]*"[^>]*>.*?</a>','\x01',s,flags=re.S|re.I)
    s=re.sub(r'<p[^>]*>\s*\{p\. [^}]*\}\s*</p>','\x01',s,flags=re.I)
    s=re.sub(r'<span class="margnote">\s*(.*?)\s*</span>',lambda m:' ['+re.sub(r'<[^>]+>','',m[1]).strip(' .')+'] ',s,flags=re.S)
    s=re.sub(r'<(script|style)\b.*?</\1>','',s,flags=re.S|re.I)
    fn=re.split(r'<h\d[^>]*>\s*(?:<[^>]+>\s*)*Footnotes.*?</h\d>',s,maxsplit=1,flags=re.S|re.I)
    def paras(x):
        x=re.sub(r'<br\s*/?>','\n',x,flags=re.I)
        x=re.sub(r'<h(\d)[^>]*>(.*?)</h\1>',lambda m:'\x02### '+re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',m[2]))+'\x02',x,flags=re.S|re.I)
        x=re.sub(r'</?(p|div|table|tr|center|blockquote|ul|li|hr|body)\b[^>]*>','\x02',x,flags=re.I)
        x=html.unescape(re.sub(r'<[^>]+>','',x)).replace('\xa0',' ')
        o=[];brk=False
        for p in x.split('\x02'):
            pg='\x01' in p; p='\n'.join(re.sub(r'[ \t]+',' ',l).strip() for l in p.replace('\x01',' ').split('\n')); p=re.sub(r'\n{2,}','\n',p).strip()
            p=re.sub(r'^\[\]\s*','',p)
            if not p or p=='###': brk=brk or pg; continue
            if brk and o and not p.startswith('###') and not o[-1].startswith('###') and re.search(r'[a-zâîûñ,;-]$',o[-1]) and re.match(r'[a-zâîû(\'"‘]',p): o[-1]+=' '+p
            else: o.append(p)
            brk=False
        return o
    a=paras(fn[0]); n=paras(fn[1]) if len(fn)>1 else []
    return a,n
SKT=re.compile(r'^(title page|contents|table of contents|index|errata|page index|transliteration|frontispiece|advertisement|plates?|list of|works? (of|by)|bibliography|abbreviations)',re.I)
INTRO=re.compile(r'introduct|preface|prefatory|chapter [ivx]+[.:]? .*(history|chronolog|credib|discover|interpret|zend-avesta)|additions and corrections',re.I)
FORGED=re.compile(r'Counsels of the Great Y|Songs of the Five Sons|Punitive Expedition of|Announcement of Kung-hui|Announcement of Thang|Instructions of Î|Thâi Ki|Common Possession|Charge to Yüeh|Great Declaration|Completion of the War|Hounds of L|Charge to the Count of Wei|Charge to .*of 3?.*h[âa]i|Officers of K|K[uü]n-[ck]h|Charge to the Duke of P|K[uü]n-y|Charge to Khiung|Charge to K[uü]ng',re.I)
def book(tr,glb,pre,col,file,title,genre,per,trans,old='',flt=None,split=None,g='C'):
    global TR,TRANS
    TR=tr;TRANS=trans; fs=sorted(glob.glob(M+glb)); F=collections.OrderedDict(); src=f'{title}; электронный текст sacred-texts.com (зеркало jonnyg23/mahabrain)'
    for f in fs:
        b=os.path.basename(f)[:-3]
        if b in('index','pageidx','errata') or (flt and not flt(b)): continue
        r=page(f)
        if r is None: print('повреждён',f[-40:]);continue
        ps,nt=r
        heads=[p[4:] for p in ps if p.startswith('### ')]; hd=heads[0] if heads else ''
        for h in heads[1:4]:
            if len(hd)<60 and h not in hd: hd+=' '+h
        hd=hd[:110].strip() or b
        if SKT.match(hd) or sum(len(p) for p in ps)<120: sk['служебные страницы']+=1;continue
        gg='введение и исследование переводчика' if (INTRO.search(' '.join(heads[:2])) or (pre in('SHU','SHI3') and nn(b) in(2,4,5,6,7,59,60,61,62))) else genre
        warn=''
        if pre=='SHU' and gg==genre and FORGED.search(' '.join(heads[:5])):
            warn='[Внимание: глава из «древних писем» Шуцзина; большинство учёных считает её подделкой III–IV вв. н.э.]'
        if nt: ps=ps+['### Примечания переводчика']+nt
        if warn: ps=[warn]+ps
        rel=f[len(M):-3]; url='https://sacred-texts.com/'+rel+'.htm'
        id=pre+'-'+(f'{int(b[2:4])}.{int(b[4:7])}' if pre=='RV' else b)
        fl=split(b) if split else file; path=f'texts/{DIR[tr]}/{fl}.md'
        tt=f'{old or title.split(",")[0]}: {hd}' if pre!='RV' else f'Ригведа {id[3:]}: {hd}'
        r2=reg(id,tt,col,g,per,gg,src,url,PD,path,ps)
        F.setdefault(path,[]).append(f'## {tt} [{id}]\n\nИсточник: {url}\n'+(f'Имена и темы (рус.): {", ".join(r2)}\n' if r2 else '')+'\n'+'\n\n'.join(ps))
    for p,o in F.items(): w(p,fm(title=title,genre=genre,period=per,reliability=g,transmission=trans,translation='английский, старый академический перевод',texts=len(o),source=src,license=PD)+'\n\n'.join(o)+'\n')
O1='устная передача, рукописи средневековые';O2='поздние копии и печатные издания';O0='древний носитель'
C5='1.5 Классические переводы (1903–1928)';D5='05_classic_translations/'
book('1','ane/stc/*.md','KING',C5,D5+'king_seven_tablets_of_creation_1902','L. W. King, The Seven Tablets of Creation, 1902','Энума элиш, полный перевод','рукописи I тыс. до н.э., сложен в конце II тыс. до н.э.',O0,'Энума элиш')
book('1','ane/eog/*.md','THOMPSON',C5,D5+'thompson_epic_of_gilgamish_1928','R. Campbell Thompson, The Epic of Gilgamish, 1928','Эпос о Гильгамеше, 12 таблиц','ниневийские таблички VII в. до н.э., сложен во II тыс. до н.э.',O0,'Эпос о Гильгамеше')
for f,t,ti in (('ishtar','jastrow_descent_of_ishtar_1915','M. Jastrow, Descent of the Goddess Ishtar, 1915|Нисхождение Иштар'),('adapa','rogers_adapa_1912','R. W. Rogers, Adapa and the Food of Life, 1912|Адапа'),('seven','thompson_seven_evil_spirits_1903','R. C. Thompson, The Seven Evil Spirits, 1903|Семь злых духов')):
    a,b=ti.split('|'); book('1',f'ane/{f}.md','ANE',C5,D5+t,a,'миф, заклинания','копии II–I тыс. до н.э.',O0,b)
book('1','ane/ham/*.md','KINGHAM',C5,D5+'king_code_of_hammurabi','L. W. King, The Code of Hammurabi','Законы Хаммурапи','ок. 1750 до н.э.',O0,'Законы Хаммурапи')
CE='2.9 Египет: классические переводы';DE='09_classic_translations/'
for d,p,t,a,o,pr in (('ebod','ANI','budge_papyrus_of_ani_1895','E. A. W. Budge, The Book of the Dead: The Papyrus of Ani, 1895','Книга мёртвых, папирус Ани','папирус ок. 1250 до н.э.'),('lfo','LFO','budge_liturgy_of_funerary_offerings_1909','E. A. W. Budge, The Liturgy of Funerary Offerings, 1909','Литургия погребальных приношений','III–I тыс. до н.э.'),('bat','AMTUAT','budge_book_of_am_tuat_1905','E. A. W. Budge, The Book of Am-Tuat, 1905','Амдуат','ок. 1500–1100 до н.э.'),('gate','GATES','budge_book_of_gates_1905','E. A. W. Budge, The Book of Gates, 1905','Книга врат','ок. 1300 до н.э.'),('rtae','BREASTED','breasted_religion_and_thought_1912','J. H. Breasted, Development of Religion and Thought in Ancient Egypt, 1912','Брэстед, религия Египта','исследование'),('tut','TUT','budge_atenism_1923','E. A. W. Budge, Tutankhamen: Amenism, Atenism and Egyptian Monotheism, 1923','Бадж, атонизм','исследование и гимны ок. 1350 до н.э.')):
    book('2',f'egy/{d}/*.md',p,CE,DE+t,a,'исследование' if 'исслед' in pr else 'заупокойные и культовые тексты',pr,O0,o)
book('3','hin/rigveda/rv[0-9]*.md','RV','3.1 Индия: Ригведа','', 'R. T. H. Griffith, The Hymns of the Rigveda, 1896','гимны богам','сложена ок. 1500–1000 до н.э.',O1,split=lambda b:f'01_rigveda/mandala_{b[2:4]}')
book('3','hin/sbe32/*.md','SBE32','3.1 Индия: Ригведа','01_rigveda/mueller_hymns_to_maruts_sbe32_1891','F. Max Müller, Vedic Hymns, Part I (SBE 32), 1891','гимны, перевод с комментарием','сложена ок. 1500–1000 до н.э.',O1,'Гимны Марутам (Мюллер)')
book('3','hin/sbe46/*.md','SBE46','3.1 Индия: Ригведа','01_rigveda/oldenberg_hymns_to_agni_sbe46_1897','H. Oldenberg, Vedic Hymns, Part II (SBE 46), 1897','гимны, перевод с комментарием','сложена ок. 1500–1000 до н.э.',O1,'Гимны Агни (Ольденберг)')
book('3','hin/av/*.md','AV','3.2 Индия: Атхарваведа','02_atharvaveda/griffith_1895','R. T. H. Griffith, The Hymns of the Atharvaveda, 1895–1896','заговоры, гимны, магия','ок. 1200–900 до н.э.',O1,'Атхарваведа')
book('3','hin/sbe42/*.md','SBE42','3.2 Индия: Атхарваведа','02_atharvaveda/bloomfield_sbe42_1897','M. Bloomfield, Hymns of the Atharva-Veda (SBE 42), 1897','заговоры, перевод с комментарием','ок. 1200–900 до н.э.',O1,'Атхарваведа (Блумфилд)')
book('3','hin/yv/*.md','TS','3.3 Индия: Яджурведа','03_yajurveda/keith_taittiriya_sanhita_1914','A. B. Keith, The Yajur Veda (Taittiriya Sanhita), 1914','жертвенные формулы и ритуал','ок. 1200–800 до н.э.',O1,'Чёрная Яджурведа')
book('3','hin/wyv/*.md','WYV','3.3 Индия: Яджурведа','03_yajurveda/griffith_white_yajurveda_1899','R. T. H. Griffith, The Texts of the White Yajurveda, 1899','жертвенные формулы и ритуал','ок. 1200–800 до н.э.',O1,'Белая Яджурведа')
book('3','hin/sbr/sbe*/*.md','SB','3.4 Индия: Шатапатха-брахмана','', 'J. Eggeling, The Satapatha-Brahmana (SBE 12, 26, 41, 43, 44), 1882–1900','объяснение ритуалов, мифы','ок. 900–600 до н.э. (моложе 3000 лет)',O1,'Шатапатха-брахмана',split=lambda b:f'04_satapatha_brahmana/{b[:5]}')
book('4','zor/sbe31/*.md','SBE31','4.1 Иран: Гаты и Ясна','01_gathas_and_yasna_sbe31_1887','L. H. Mills, The Zend-Avesta, Part III (SBE 31), 1887','Гаты Заратуштры, Ясна, молитвы','Гаты: ок. 1500–1000 до н.э. (спорно); остальная Ясна моложе',O1,'Авеста, Ясна')
book('4','zor/sbe04/*.md','SBE04','4.2 Иран: Младшая Авеста','02_younger_avesta/vendidad_sbe04_1880','J. Darmesteter, The Zend-Avesta, Part I: Vendidad (SBE 4), 1880','ритуальная чистота, законы','I тыс. до н.э. (моложе 3000 лет)',O1,'Авеста, Вендидад')
book('4','zor/sbe23/*.md','SBE23','4.2 Иран: Младшая Авеста','02_younger_avesta/yasts_sbe23_1882','J. Darmesteter, The Zend-Avesta, Part II: Sirozahs, Yasts, Nyayis (SBE 23), 1882','гимны божествам','I тыс. до н.э., отдельные слои древнее',O1,'Авеста, Яшты')
nn=lambda b:int(b[5:]) if re.fullmatch(r'sbe03\d+',b) else -1
book('5','cfu/sbe03/*.md','SHU','5.1 Китай: Шуцзин','01_shujing_sbe03_1879','J. Legge, The Shû King (SBE 3), 1879','речи царей, указы, хроника','старейшие главы ок. 1050–950 до н.э., многие позднее',O2,'Шуцзин (Книга документов)',flt=lambda b:2<=nn(b)<=57)
book('5','cfu/sbe03/*.md','SHI3','5.2 Китай: Шицзин','02_shijing/legge_religious_odes_sbe03_1879','J. Legge, The Religious Portions of the Shih King (SBE 3), 1879','обрядовые оды, прозаический перевод с комментарием','ок. 1050–600 до н.э.',O2,'Шицзин, обрядовые оды',flt=lambda b:59<=nn(b)<=175)
book('5','cfu/bop/*.md','SHI','5.2 Китай: Шицзин','02_shijing/legge_1876','J. Legge, The Book of Poetry, 1876','песни, оды, храмовые гимны','ок. 1050–600 до н.э.',O2,'Шицзин (Книга песен)')
book('5','ich/*.md','YI','5.3 Китай: Ицзин','03_yijing_sbe16_1882','J. Legge, The Yî King (SBE 16), 1882','гадательная книга и комментарии','основа ок. 1000–800 до н.э., комментарии («Десять крыльев») ок. 400–200 до н.э.',O2,'Ицзин (Книга перемен)')
print('всего пропущено',dict(sk))
