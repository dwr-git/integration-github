import json,glob,re,html,collections
C=collections.defaultdict(list)
for f in glob.glob('/home/claude/archive2/data/*.jsonl'):
    for l in open(f,encoding='utf8'):
        d=json.loads(l); t=d['text'].split('\n',1)[1]; C[d['id'].split('#')[0]].append(re.sub(r'^\[рус\.:.*?\]\n','',t))
W=lambda t: re.findall(r'[A-Za-zÀ-ÿ]{3,}',t)
# Египет
A='/home/claude/src/new/simondschweitzer_aed-tei/files/'; a=b=0;bad=[]
for k,v in C.items():
    if k.startswith('AED-'):
        s=open(A+k[4:]+'_st.xml',encoding='utf8').read(); s=s[s.index('<text>'):]; x=len(W(html.unescape(html.unescape(re.sub('<[^>]+>','',s))).replace('$',''))); y=len(W(re.sub(r'\[стк\.[^\]]*\]','',' '.join(v)))); a+=x;b+=y
        if abs(x-y)>3: bad.append((k,x,y))
print('Египет',a,b,len(bad),bad[:5])
# зеркало: слова страниц
M='/home/claude/src/maha/sacred_obsidian_vault/'
P={'RV':('hin/rigveda/rv',lambda i:'%02d%03d'%tuple(map(int,i.split('.')))),'SB':('hin/sbr/',lambda i:i[:5]+'/'+i),'SBE31':('zor/sbe31/',str),'SHI':('cfu/bop/',str),'THOMPSON':('ane/eog/',str),'KING':('ane/stc/',str),'YI':('ich/',str),'AV':('hin/av/',str),'TS':('hin/yv/',str),'ANI':('egy/ebod/',str)}
T=collections.defaultdict(lambda:[0,0,[]])
for k,v in C.items():
    p,_,i=k.partition('-')
    if p in P:
        s=open(M+P[p][0]+P[p][1](i)+'.md',encoding='utf8').read(); s=re.sub(r'<(script|style)\b.*?</\1>','',s,flags=re.S)
        x=len(W(html.unescape(re.sub('<[^>]+>','',s)))); y=len(W(' '.join(v))); T[p][0]+=x;T[p][1]+=y
        if y<x*0.9-60: T[p][2].append((i,x,y))
for p,t in T.items(): print(p,t[0],t[1],round(t[1]/t[0],3),len(t[2]),t[2][:4])
