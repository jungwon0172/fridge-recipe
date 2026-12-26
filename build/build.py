#!/usr/bin/env python3
"""냉장고 파먹기 정적 사이트 생성기. 사용법: python3 build/build.py"""
import json,re,os,sys,html,glob,shutil
from pathlib import Path
B=Path(__file__).resolve().parent; ROOT=B.parent; C=B/'content'
sys.path.insert(0,str(B)); sys.path.insert(0,str(C)); sys.dont_write_bytecode=True
import art
from tables import *
SITE='https://fridge-recipe-mauve.vercel.app'; NAME='냉장고 파먹기'; TODAY='2026-12-26'; TODAYK='2026년 12월 26일'
PUB='ca-pub-2557338953436433'; NAVER='23b9ac1472114a856a77b4255ea2abcaf3480e8a'; VER='20261226a'
CATS=[('밥','rice'),('면','noodles'),('국찌개','soup'),('반찬','side-dish'),('안주','anju'),('간식','snack')]
CATN={'국찌개':'국·찌개'}
GCOL={'채소':'#5E8367','육류':'#C2453B','냉동·간편식':'#9C84B8','수산물':'#4B86AE','달걀·유제품':'#D9A441','밥·면·빵':'#B07B3E','두부·버섯·기타':'#8A8F86','양념·소스':'#E1795F'}
PANTRY=['소금','식용유','간장','설탕']
e=lambda s:html.escape(str(s),quote=True)
def w(path,s):
    f=ROOT/path; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(s,encoding='utf-8')

# ── 자료 읽기 ──
ING={};
for l in (C/'ings.txt').read_text().splitlines():
    if l.startswith('#') or not l: continue
    n,g,al,d,k,na,u=(l.split('|')+['']*7)[:7]
    ING[n]=dict(n=n,g=g,al=[a for a in al.split(',') if a],d=int(d),k=float(k),na=float(na),u={x.split('=')[0]:float(x.split('=')[1]) for x in u.split(';') if x},i=len(ING))
old=json.loads((C/'oldpages.json').read_text())
R=[];BY={}
def items(s):
    out=[]
    for m in re.finditer(r'([가-힣]+):(.+?)(?= [가-힣]+:|$)',s): out.append([m[1],m[2].strip()])
    return out
for r in json.loads((C/'base.json').read_text()):
    r['cats']=[r['category']]+[c for c,s in CATS if c!=r['category'] and r['slug'] in old[f'category/{s}.html'][2]]
    r['old']=1; BY[r['slug']]=r; R.append(r)
for fn in sorted(C.glob('old*.txt'))+sorted(C.glob('new*.txt'))+[C/'more.txt']:
    r=None
    for l in fn.read_text().splitlines():
        if not l: continue
        k,v=l[0],l[2:]
        if k=='@':
            a=l[1:].split('|')
            if len(a)==1: r=BY[a[0]]; continue
            if len(a)==5: r=BY[a[0]]; r['prep'],r['cook'],r['tags'],r['art']=int(a[1]),int(a[2]),a[3],a[4]
            else:
                r=dict(slug=a[0],title=a[1],cats=a[2].split(','),difficulty=a[3],yield_=a[4],prep=int(a[5]),cook=int(a[6]),tags=a[7],art=a[8],core=[],optional=[],steps=[],tip='',pub=TODAY)
                BY[a[0]]=r;R.append(r)
            r.update(heat='',fail=[],keep='',skip=[],sub=[],qa=[],next=None,var=[],side='')
        elif k=='C':
            for it in items(v):
                r['optional']=[o for o in r['optional'] if o[0]!=it[0]]; r['core'].append(it)
        elif k=='O': r['optional']+=items(v)
        elif k=='-' and r.get('old'): r['core']=[c for c in r['core'] if c[0]!=v]
        elif k=='-': r['steps'].append(v)
        elif k=='S': n,t=v.split('=',1); r['steps'][int(n)-1]=t
        elif k=='I': r['intro']=v
        elif k=='T': r['tip']=v
        elif k=='H': r['heat']=v
        elif k=='K': r['keep']=v
        elif k=='F': r['fail'].append(v.split('=>'))
        elif k=='X': r['skip'].append(v.split('=>'))
        elif k=='R': r['sub'].append(v.split('=>'))
        elif k=='Q': r['qa'].append(v.split('=>'))
        elif k=='V': r['var'].append(v.split('=>'))
        elif k=='G': r['side']=v
        elif k=='N': r['next']=v.split('=>')
for r in R:
    r['cat']=r['cats'][0]; r['time']=r['prep']+r['cook']
    for n,_ in r['core']+r['optional']: assert n in ING,(r['slug'],n)
    assert r['next'][0] in BY and len(r['var'])==2 and r['side'],r['slug']
    core=[c[0] for c in r['core']]
    for n,_ in r['skip']: assert n in core,(r['slug'],'skip',n)
    for n,_ in r['sub']: assert n in core+[o[0] for o in r['optional']],(r['slug'],'sub',n)

# ── 영양 어림값 ──
def num(s):
    s=s.strip()
    m=re.match(r'(\d+(?:\.\d+)?)과 (\d+)/(\d+)',s)
    if m: return float(m[1])+int(m[2])/int(m[3])
    m=re.match(r'(\d+)/(\d+)',s)
    if m: return int(m[1])/int(m[2])
    m=re.match(r'(\d+(?:\.\d+)?)~(\d+)',s)
    if m: return (float(m[1])+float(m[2]))/2
    m=re.match(r'\d+(?:\.\d+)?',s); return float(m[0]) if m else 0
def grams(n,q):
    u=ING[n]['u']; m=re.search(r'(\d+)g',q)
    if m and n not in('쌀',): return float(m[1])
    x=num(q)
    m=re.search(r'(큰술|작은술|공기|컵|개|대|캔|장|줄|쪽|모|봉|팩|마리|단|줌|송이|인분|ml|cm)',q)
    un=m[1] if m else ''
    if un in u: return x*u[un]
    if un=='큰술': return x*15
    if un=='작은술': return x*5
    if un=='컵': return x*200
    return x*(next(iter(u.values())) if u else 10)
WATER={'bacon-mushroom-pasta','tuna-pasta','shrimp-garlic-pasta','tomato-pasta','spinach-namul'}
def nutri(r):
    k=na=0
    for n,q in r['core']:
        g=grams(n,q); fk=fn=1
        if n=='소금' and r['slug'] in WATER: fn=.15 if r['slug']!='spinach-namul' else .3
        if n in('소면','미역'): fn=.35
        if n=='김치' and r['cat']=='국찌개': fn=1
        if n=='식용유' and num(q)>=3: fk=.5
        if n=='라면' and r['slug']=='fried-ramen': fn=.6
        k+=ING[n]['k']*g/100*fk; na+=ING[n]['na']*g/100*fn
    y=num(re.match(r'[\d~]+',r['yield_'])[0]); 
    return int(round(k/y,-1)),int(round(na/y/50)*50)
for r in R: r['kcal'],r['na']=nutri(r)

# ── 공통 틀 ──
def ico(n,cls='ic'): return f'<svg class="{cls}" aria-hidden="true"><use href="/icons.svg#i{ING[n]["i"]}"/></svg>'
FOOT='''<footer class="site"><div class="wrap">
<div class="fcols"><div><b>레시피</b>'''+''.join(f'<a href="/category/{s}.html">{CATN.get(c,c)}</a>' for c,s in CATS)+'''</div>
<div><b>재료 비우기</b><a href="/ingredients.html">재료별 레시피</a><a href="/combo/">재료 조합</a><a href="/leftover.html">남은 재료 처리법</a><a href="/plan.html">3일 식단 짜기</a></div>
<div><b>보관과 기본기</b><a href="/storage.html">보관 기간표</a><a href="/spoiled.html">상했는지 확인하는 법</a><a href="/freezing.html">냉동 가이드</a><a href="/glossary.html">요리 용어</a><a href="/read/">읽을거리</a></div>
<div><b>사이트</b><a href="/about.html">사이트 소개</a><a href="/contact.html">문의</a><a href="/privacy.html">개인정보처리방침</a><a href="/terms.html">이용약관</a></div></div>
<p>&copy; 2026 냉장고 파먹기. 자취생을 위한 냉장고 재료 레시피 매칭 서비스.</p></div></footer>'''
def sv(d): return f'<svg viewBox="0 0 24 24" aria-hidden="true">{d}</svg>'
I_F=sv('<rect x="5" y="2.500" width="14" height="19" rx="2.500"/><path d="M5 10h14M8.500 6v1.500M8.500 13v3"/>')
I_R=sv('<path d="M4 5.500q4-2 8 .5 4-2.500 8-.5v13q-4-2-8 .5-4-2.500-8-.5ZM12 6v13"/>')
I_S=sv('<path d="M3 4h2.500l2.200 11h10l2.300-8H6.500"/><circle cx="9" cy="19.500" r="1.300"/><circle cx="16.500" cy="19.500" r="1.300"/>')
I_H=sv('<path d="M12 20.500 4.500 13Q2 9.500 4.500 6.500q3.500-3 7.500 1.500 4-4.500 7.500-1.500 2.500 3 0 6.500Z"/>')
def page(path,title,desc,body,*,ld=None,ad=True,index=True,og='default',css='',js=(),typ='website',nav='',h=''):
    url=SITE+'/'+('' if path=='index.html' else path.replace('index.html',''))
    lds=''.join('<script type="application/ld+json">'+json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>\n' for x in (ld or []))
    navs=[('/recipes.html','레시피','recipes'),('/ingredients.html','재료별','ing'),('/read/','읽을거리','read'),('/about.html','소개','about')]
    tabs=[('/','냉장고','home',I_F),('/recipes.html','레시피','recipes',I_R),('/shopping.html','장보기','shop',I_S),('/saved.html','저장','saved',I_H)]
    cur=lambda k:' aria-current="page"' if k==nav else ''
    w(path,f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{e(desc)}">
{f'<link rel="canonical" href="{url}">' if index else ''}
<meta property="og:title" content="{title}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="{typ}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:locale" content="ko_KR">
<meta property="og:image" content="{SITE}/og/{og}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE}/og/{og}.jpg">
<meta name="naver-site-verification" content="{NAVER}">
{f'<meta name="google-adsense-account" content="{PUB}">' if ad else ''}
<meta name="robots" content="{'index,follow,max-image-preview:large,max-snippet:-1' if index else 'noindex,follow'}">
<meta name="author" content="{NAME}">
<meta name="theme-color" content="#F1F3ED">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Black+Han+Sans&amp;display=swap">
<link rel="stylesheet" href="/style.css?v={VER}">
<script>try{{var d=document.documentElement,t=localStorage.getItem('fridge.theme');if(t==='dark'||(!t&&matchMedia('(prefers-color-scheme:dark)').matches))d.dataset.theme='dark';if(localStorage.getItem('fridge.big')==='1')d.dataset.big='1'}}catch(e){{}}</script>
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="냉장고 파먹기 레시피" href="{SITE}/rss.xml">
<link rel="alternate" type="text/plain" href="{SITE}/llms.txt" title="LLM-friendly site summary">
{lds}{h}</head>
<body{' data-ad="1"' if ad else ''}>
<a class="skip" href="#main">본문으로 건너뛰기</a>
<header class="site"><div class="bar"><a class="logo" href="/"><span class="dot"></span>냉장고 파먹기</a>
<nav class="main" aria-label="주요 메뉴">{''.join(f'<a href="{a}"{cur(k)}>{t}</a>' for a,t,k in navs)}</nav>
<div class="tools"><button type="button" id="btn-big" aria-pressed="false" aria-label="큰 글씨">가<sup>+</sup></button><button type="button" id="btn-theme" aria-label="어두운 화면 켜고 끄기">{sv('<path d="M20 14.500A8.500 8.500 0 0 1 9.500 4a8.500 8.500 0 1 0 10.500 10.500Z"/>')}</button></div></div></header>
<main id="main">
{body}
</main>
{FOOT}
<nav class="tabbar" aria-label="아래쪽 메뉴">{''.join(f'<a href="{a}"{cur(k)}>{i}<span>{t}</span></a>' for a,t,k,i in tabs)}</nav>
<div id="cookie-banner" role="region" aria-label="쿠키 안내"><span>광고에 쿠키를 써요. <a href="/privacy.html">자세히</a></span><button type="button" class="decline">거부</button><button type="button" class="accept">동의</button></div>
<script src="/common.js?v={VER}"></script>
{''.join(f'<script src="/{j}?v={VER}"></script>' for j in js)}
</body>
</html>
''')
    if index: PAGES.append((url,TODAY))
PAGES=[]
ORG={'@type':'Organization','@id':SITE+'/#org','name':NAME,'url':SITE+'/','email':'yjw2172@naver.com','logo':SITE+'/icon-512.png'}
def crumbs(*a):
    ld={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':SITE+u} for i,(n,u) in enumerate([('홈','/')]+list(a))]}
    h='<nav class="crumbs" aria-label="현재 위치"><a href="/">홈</a>'+''.join(f' › <a href="{u}">{e(n)}</a>' if i<len(a)-1 else f' › <span>{e(n)}</span>' for i,(n,u) in enumerate(a))+'</nav>'
    return h,ld
TAGN={'m':'전자레인지','n':'불 없이','o':'설거지 적게'}
def card(r,extra=''):
    return f'<a class="rcard" href="/recipe/{r["slug"]}.html"><img src="/dish/{r["slug"]}.svg" alt="" width="400" height="300" loading="lazy"><div class="rc"><span class="cat">{CATN.get(r["cat"],r["cat"])}</span><h3>{r["title"]}</h3><p class="meta">{r["time"]}분 · {r["difficulty"]}</p>{extra}</div></a>'
def cards(rs,ex=lambda r:''): return '<div class="card-grid">'+''.join(card(r,ex(r)) for r in rs)+'</div>'
def cnt(s,n): return re.sub(r'\d+가지',f'{n}가지',s)
def updated(): return f'<p class="updated">최종 업데이트: <time datetime="{TODAY}">{TODAYK}</time></p>'
def jo(s,a,b):
    ch=ord(s[-1]); return s+(a if 0xAC00<=ch<=0xD7A3 and (ch-0xAC00)%28 else b)
def ro(s):
    ch=ord(s[-1]); j=(ch-0xAC00)%28 if 0xAC00<=ch<=0xD7A3 else 0
    return s+('으로' if j and j!=8 else '로')

# ── 그림과 아이콘 ──
for r in R: w(f'dish/{r["slug"]}.svg',f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300">{art.dish(r["slug"],r["art"],r["cat"])}</svg>')
w('icons.svg','<svg xmlns="http://www.w3.org/2000/svg">'+''.join(f'<symbol id="i{v["i"]}" viewBox="0 0 32 32">{art.ICON[n]}</symbol>' for n,v in ING.items())+'</svg>')
photo=lambda s:next((f'photos/{s}.{x}' for x in('jpg','webp','png') if (ROOT/f'photos/{s}.{x}').exists()),None)

# ── 레시피 ──
GL=[(n,re.compile(rx),d) for n,rx,d in GLOSS]
def terms(t,used,seen):
    """단계 글에 용어 풀이와 타이머 버튼을 붙인다."""
    marks=[]
    for i,(n,rx,d) in enumerate(GL):
        if i in seen: continue
        m=rx.search(t)
        if m and not any(a<m.end() and m.start()<b for a,b,_ in marks): marks.append((m.start(),m.end(),f'<button type="button" class="term" data-t="{i}">{m[0]}</button>'));seen.add(i);used.add(i)
    for m in re.finditer(r'(\d+)(?:~(\d+))?(분|초)(?: (30)초)?(?!의)',t):
        if any(a<m.end() and m.start()<b for a,b,_ in marks): continue
        s=int(m[2] or m[1])*(60 if m[3]=='분' else 1)+int(m[4] or 0)
        if s>=20: marks.append((m.start(),m.end(),f'<button type="button" class="tm" data-s="{s}">{m[0]}</button>'))
    out='';p=0
    for a,b,h in sorted(marks): out+=e(t[p:a])+h;p=b
    return out+e(t[p:])
def leftline(r):
    names=[c[0] for c in r['core']]
    return [l for l in LEFT if l[0] in names][:3]
def serv(y):
    m=re.match(r'(\d)인분',y); b=[(k/int(m[1]),f'{k}인분') for k in (1,2,3)] if m else [(1,'기본'),(2,'2배'),(3,'3배')]
    return ''.join(f'<button type="button" data-m="{v:.4g}" aria-pressed="{str(v==1).lower()}">{t}</button>' for v,t in b)
for r in R:
    s=r['slug'];core=[c[0] for c in r['core']];sk=dict(r['skip']);used=set();seen=set()
    stepsh=''.join(f'<li><p>{terms(t,used,seen)}</p></li>' for t in r['steps'])
    PG={'계란':'egg','두부':'tofu','김치':'kimchi','대파':'green-onion','양파':'onion','감자':'potato','당근':'carrot','밥':'rice','치즈':'cheese','참치캔':'canned-tuna','스팸':'spam','어묵':'fish-cake','식빵':'bread','우유':'milk','버섯':'mushroom','소시지':'sausage','만두':'dumpling','라면':'ramen','닭고기':'chicken','돼지고기':'pork','콩나물':'bean-sprout','양배추':'cabbage','새우':'shrimp','애호박':'zucchini'}
    def li(n,q,opt=False):
        nm=f'<a href="/ingredient/{PG[n]}.html">{n}</a>' if n in PG else n
        tag='' if opt else ('<em class="ok">빼도 돼요</em>' if n in sk else ('<em class="pan">기본 양념</em>' if n in PANTRY else '<em class="must">꼭 필요</em>'))
        return f'<li data-n="{n}">{ico(n)}<span class="nm">{nm}</span>{tag}<span class="q">{e(q)}</span></li>'
    rel=sorted([x for x in R if x is not r],key=lambda x:-(2*len(set(core)-set(PANTRY)-{'대파'}&set(c[0] for c in x['core']))+0)) if False else sorted([x for x in R if x is not r],key=lambda x:-(3*len((set(core)-set(PANTRY)-{'대파'})&set(c[0] for c in x['core']))+(x['cat']==r['cat'])))[:6]
    cr,crl=crumbs((CATN.get(r['cat'],r['cat']),f'/category/{dict(CATS)[r["cat"]]}.html'),(r['title'],f'/recipe/{s}.html'))
    title=f'{r["title"]} 레시피 · 만드는 법 ({r["time"]}분·{r["yield_"]}) | {NAME}'
    desc=f'{r["title"]} 레시피: {r["yield_"]} 기준 준비 {r["prep"]}분, 조리 {r["cook"]}분. 필수 재료 {", ".join(core[:5])}. 실패하는 이유, 대체 재료, 보관법까지 정리했어요.'
    ph=photo(s);img=f'<img class="dish" src="/{ph}" alt="{r["title"]} 완성 사진" width="800" height="600">' if ph else f'<img class="dish" src="/dish/{s}.svg" alt="{r["title"]} 완성 모습 그림" width="400" height="300">'
    ld={'@context':'https://schema.org','@type':'Recipe','@id':f'{SITE}/recipe/{s}.html#recipe','name':r['title'],'description':r['intro'],'inLanguage':'ko-KR','image':[f'{SITE}/{ph}' if ph else f'{SITE}/dish/{s}.jpg'],'author':{'@type':'Organization','name':NAME,'url':SITE+'/'},'publisher':ORG,'datePublished':r['pub'],'dateModified':TODAY,'recipeCategory':CATN.get(r['cat'],r['cat']),'recipeCuisine':'Korean','keywords':f'{r["title"]}, {r["title"]} 만드는 법, 자취 레시피, 냉장고 파먹기','prepTime':f'PT{r["prep"]}M','cookTime':f'PT{r["cook"]}M','totalTime':f'PT{r["time"]}M','recipeYield':r['yield_'],'recipeIngredient':[f'{n} {q}' for n,q in r['core']]+[f'{n} {q} (선택)' for n,q in r['optional']],'recipeInstructions':[{'@type':'HowToStep','position':i+1,'text':t,'url':f'{SITE}/recipe/{s}.html#step{i+1}'} for i,t in enumerate(r['steps'])],'mainEntityOfPage':f'{SITE}/recipe/{s}.html'}
    if r['cook']==0: ld.pop('cookTime');ld.pop('prepTime')
    stepsh=re.sub('<li>',lambda m,c=iter(range(1,99)):f'<li id="step{next(c)}">',stepsh)
    fq={'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in r['qa']]}
    lf=leftline(r); nx=BY[r['next'][0]]
    salt='하루 기준치 2,000mg의 절반이 넘어요. 국물이나 양념을 남기면 줄일 수 있어요.' if r['na']>=1000 else '하루 기준치 2,000mg의 절반이 안 돼요.'
    data=dict(slug=s,title=r['title'],core=r['core'],opt=r['optional'],y=r['yield_'],terms={i:[GL[i][0],GL[i][2]] for i in used},steps=r['steps'])
    page(f'recipe/{s}.html',title,desc,f'''<article class="wrap-narrow recipe">
{cr}
<div class="rhead"><div class="rh-t"><h1>{r["title"]}</h1><p class="intro">{e(r["intro"])}</p>
<ul class="facts"><li><b>{r["prep"]}분</b>준비</li><li><b>{r["cook"]}분</b>{"조리" if r["cook"] else "불 사용 없음"}</li><li><b>{r["difficulty"]}</b>난이도</li><li><b>{r["yield_"]}</b>분량</li></ul></div>{img}</div>
<div class="acts"><button type="button" class="btn pri" id="cook-go">요리 시작</button><button type="button" class="btn" id="fav" aria-pressed="false">저장</button><button type="button" class="btn" id="to-shop">부족한 재료 담기</button><button type="button" class="btn" id="share">공유</button></div>
<section class="box" id="ings"><div class="bh"><h2>필요한 재료</h2><div class="serv" role="group" aria-label="인분 조절">{serv(r["yield_"])}</div></div>
<p class="note" id="serv-note">{r["yield_"]} 기준이에요.</p>
<ul class="ing-list">{''.join(li(*c) for c in r['core'])}</ul>
{'<h3>있으면 더 좋은 재료</h3><ul class="ing-list opt">'+''.join(li(*c,opt=True) for c in r['optional'])+'</ul>' if r['optional'] else ''}
<button type="button" class="linkbtn" id="spoon" aria-pressed="false">숟가락과 종이컵으로 보기</button>
<div class="spoons" id="spoons" hidden><div><svg viewBox="0 0 90 40" aria-hidden="true"><path d="M34 22H86" stroke="#8FA5B2" stroke-width="6" stroke-linecap="round"/><ellipse cx="22" cy="22" rx="19" ry="12" fill="#C3D0D8"/><path d="M6 20Q22 4 38 20Z" fill="#E1795F"/></svg><p><b>1큰술</b> 가루와 장은 밥숟가락에 볼록하게, 액체는 가득 담고 조금 더</p></div><div><svg viewBox="0 0 90 40" aria-hidden="true"><path d="M28 24H78" stroke="#8FA5B2" stroke-width="4" stroke-linecap="round"/><ellipse cx="19" cy="24" rx="12" ry="7.500" fill="#C3D0D8"/><path d="M9 23Q19 12 29 23Z" fill="#E1795F"/></svg><p><b>1작은술</b> 티스푼 하나</p></div><div><svg viewBox="0 0 90 40" aria-hidden="true"><path d="M26 4H62L57 37H31Z" fill="#fff" stroke="#8FA5B2" stroke-width="2.500"/><path d="M27.500 10H60.500L56.500 35H31.500Z" fill="#6F97B8" opacity=".5"/></svg><p><b>1컵(200ml)</b> 작은 종이컵 가득보다 조금 더</p></div></div></section>
<section id="make"><h2>만드는 법</h2><p class="note">시간을 누르면 타이머가 시작돼요. 점선이 그어진 말을 누르면 뜻이 나와요.</p><ol class="steps">{stepsh}</ol><p class="tip"><b>한 가지 더</b> {e(r['tip'])}</p></section>
<section><h2>불 조절</h2><p>{e(r['heat'])}</p></section>
<section><h2>이럴 때 이렇게 고쳐요</h2><dl class="fix">{''.join(f'<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for a,b in r['fail'])}</dl></section>
<section><h2>없으면 이걸로</h2><table class="tb"><thead><tr><th>없는 재료</th><th>대신 쓸 것</th></tr></thead><tbody>{''.join(f'<tr><th>{ico(a)}{a}</th><td>{e(b)}</td></tr>' for a,b in r['sub'])}</tbody></table>
{'<h3>빼도 되는 재료</h3><ul class="plain">'+''.join(f'<li><b>{a}</b> {e(b)}</li>' for a,b in r['skip'])+'</ul>' if r['skip'] else '<p class="note">필수 재료가 모두 맛의 중심이라 빼지 않는 게 좋아요. 없는 것은 위 재료로 바꿔 보세요.</p>'}</section>
<section><h2>이렇게 바꿔도 맛있어요</h2><dl class="fix">{''.join(f'<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for a,b in r['var'])}</dl><h3>같이 먹으면 좋은 것</h3><p>{e(r['side'])}</p></section>
<section><h2>남았을 때 보관하기</h2><p>{e(r['keep'])}</p>{'<h3>쓰고 남은 재료</h3><ul class="plain">'+''.join(f'<li><b>{a} {b}</b> {c}. <a href="/leftover.html#{ING[a]["i"]}">더 보기</a></li>' for a,b,c,_ in lf)+'</ul>' if lf else ''}</section>
<section class="nextb"><h2>이어 먹기</h2><p>{e(r['next'][1])}</p><a class="nx" href="/recipe/{nx['slug']}.html"><img src="/dish/{nx['slug']}.svg" alt="" width="120" height="90" loading="lazy"><span><b>{nx['title']}</b>{nx['time']}분 · {nx['difficulty']}</span></a></section>
<section><h2>영양 어림값</h2><p>1인분에 약 <b>{r['kcal']:,}kcal</b>, 나트륨은 약 <b>{r['na']:,}mg</b>이에요. {salt}</p><p class="note">필수 재료의 일반적인 열량과 나트륨으로 계산한 값이에요. 제품과 양에 따라 달라지니 참고로만 봐 주세요.</p></section>
<section class="faq"><h2>자주 묻는 질문</h2>{''.join(f'<div class="faq-item"><h3>{e(q)}</h3><p>{e(a)}</p></div>' for q,a in r['qa'])}</section>
<section class="box done" id="log"><h2>만들어 봤나요?</h2><p class="note">별점과 메모는 이 기기에만 저장돼요.</p><div class="stars" role="group" aria-label="별점">{''.join(f'<button type="button" data-v="{i}" aria-label="{i}점">★</button>' for i in range(1,6))}</div><label for="memo">메모</label><input id="memo" maxlength="80" placeholder="예: 간장을 반만 넣기"><fieldset id="used"><legend>다 쓴 재료</legend></fieldset><button type="button" class="btn pri" id="made">만들었어요</button></section>
{updated()}
</article>
<section class="wrap related"><h2>비슷한 재료로 만드는 다른 요리</h2>{cards(rel)}<p class="more"><a href="/category/{dict(CATS)[r['cat']]}.html">{CATN.get(r['cat'],r['cat'])} 레시피 전체 보기</a><a href="/">내 재료로 찾기</a></p></section>
<script type="application/json" id="rdata">{json.dumps(data,ensure_ascii=False).replace('</','<\\/')}</script>''',ld=[ld,crl,fq],og=s,js=('recipe.js',),typ='article',nav='recipes')

# ── 데이터 파일 ──
w('data.js','window.RECIPES='+json.dumps([dict(s=r['slug'],t=r['title'],c=r['cats'],m=r['time'],p=r['prep'],d=r['difficulty'],g=r['tags'],r=[c[0] for c in r['core']],q=[c[1] for c in r['core']],o=[c[0] for c in r['optional']],x=[a for a,_ in r['skip'] if a!=r['core'][0][0]]) for r in R],ensure_ascii=False,separators=(',',':'))+';\nwindow.INGS='+json.dumps([[n,v['g'],v['d'],v['al']] for n,v in ING.items()],ensure_ascii=False,separators=(',',':'))+f';\nwindow.PANTRY={json.dumps(PANTRY,ensure_ascii=False)};\nwindow.GCOL={json.dumps(GCOL,ensure_ascii=False)};\nwindow.CATN={json.dumps(CATN,ensure_ascii=False)};')

# ── 첫 화면 ──
freq={n:sum(n in [c[0] for c in r['core']] for r in R) for n in ING}
top=['계란','김치','대파','밥','양파','두부','참치캔','라면','스팸','감자']
def chip(n): return f'<button type="button" class="chip" data-ing="{n}" aria-pressed="false" style="--g:{GCOL[ING[n]["g"]]}">{ico(n)}<span>{n}</span></button>'
groups=''.join(f'<div class="ing-cat-group" style="--g:{GCOL[g]}"><h3 class="ing-cat-title">{g}</h3><div class="chip-grid">{"".join(chip(n) for n,v in ING.items() if v["g"]==g)}</div></div>' for g in GCOL)
fast=min(R,key=lambda r:r['time']);five=[r['title'] for r in R if r['time']==5]
tops=sorted(freq,key=lambda n:-freq[n]);tops=[n for n in tops if n not in PANTRY][:5]
hq=[('냉장고 파먹기는 어떤 사이트인가요?',f'냉장고에 있는 재료를 선택하면 그 재료로 만들 수 있는 자취생 레시피를 추천해주는 서비스입니다. 현재 {len(R)}개의 레시피를 밥·면·국찌개·반찬·안주·간식 6개 카테고리로 제공하며, 재료 {len(ING)}종을 선택할 수 있습니다.'),
('재료가 일부만 있어도 추천받을 수 있나요?','네. 바로 만들 수 있는 레시피를 먼저 보여주고, 재료가 부족한 레시피는 무엇이 몇 개 모자란지 막대로 함께 보여줍니다.'),
('소금이나 식용유도 골라야 하나요?','아니요. 소금, 식용유, 간장, 설탕은 집에 있다고 보고 계산합니다. 없다면 "기본 양념은 있다고 치기"를 끄면 됩니다.'),
('고른 재료는 저장되나요?','이 기기의 브라우저에만 저장됩니다. 서버로 보내지 않으며, "전체 초기화"를 누르면 바로 지워집니다.'),
('레시피 계량 기준은 무엇인가요?','1큰술은 15ml, 1작은술은 5ml, 1컵은 200ml, 밥 1공기는 210g 기준입니다. 레시피 화면에서 밥숟가락과 종이컵 기준으로 바꿔 볼 수 있습니다.'),
('어떤 재료를 갖춰 두면 좋나요?',f'필수 재료로 가장 자주 쓰이는 것은 {", ".join(f"{n}({freq[n]}개)" for n in tops)} 순입니다. 이 재료들이 있으면 만들 수 있는 레시피가 크게 늘어납니다.')]
READ=[]
for blk in (C/'read.txt').read_text().split('\n@'):
    ls=blk.lstrip('@').strip().split('\n'); a=ls[0].split('|'); READ.append(dict(slug=a[0],title=a[1],desc=a[2],rel=a[3].split(','),body=ls[1:]))
rcard=lambda a:f'<a class="acard" href="/read/{a["slug"]}.html"><h3>{e(a["title"])}</h3><p>{e(a["desc"])}</p></a>'
dirh=''.join(f'<h3 class="dir-cat">{CATN.get(c,c)} ({sum(c in r["cats"] for r in R)})</h3><ul class="dir-list">'+''.join(f'<li><a href="/recipe/{r["slug"]}.html">{r["title"]}</a><span>{r["time"]}분</span></li>' for r in R if c in r['cats'])+'</ul>' for c,_ in CATS)
filt='<div class="filters" id="filters" role="group" aria-label="조건"><button type="button" data-f="q" aria-pressed="false">10분 이하</button><button type="button" data-f="m" aria-pressed="false">전자레인지</button><button type="button" data-f="n" aria-pressed="false">불 없이</button><button type="button" data-f="o" aria-pressed="false">설거지 적게</button></div>'
tabsh='<div class="tabs" id="tabs" role="group" aria-label="종류"><button type="button" class="tab" data-cat="all" aria-pressed="true">전체</button>'+''.join(f'<button type="button" class="tab" data-cat="{c}" aria-pressed="false">{CATN.get(c,c)}</button>' for c,_ in CATS)+'</div>'
page('index.html',f'냉장고 파먹기 | 냉장고 재료로 만드는 자취 레시피 {len(R)}가지',f'냉장고에 있는 재료를 고르면 바로 만들 수 있는 자취 요리를 찾아줘요. 레시피 {len(R)}개, 유통기한 메모, 장보기 목록, 남은 재료 처리법까지 한곳에 모았어요.',f'''<section class="hero wrap"><h1>오늘 냉장고에<br>뭐 있어?</h1><p class="sub">가진 재료를 눌러보세요. 자취 레시피 {len(R)}개 중에서 지금 바로 만들 수 있는 요리부터 보여드려요.</p>
<div class="guide" id="guide" hidden><ol><li><b>고르기</b>냉장고에 있는 재료를 눌러요</li><li><b>보기</b>바로 되는 요리부터 나와요</li><li><b>비우기</b>만든 뒤 다 쓴 재료를 지워요</li></ol><button type="button" class="linkbtn" id="guide-x">알겠어요</button></div>
<div class="fridge" id="fridge"><div class="doors" aria-hidden="true"><i></i><i></i></div>
<div class="fridge-head"><h2>냉장고 안을 골라주세요</h2><span class="match-count" aria-live="polite">고른 재료 <b id="match-count-num">0</b>개</span></div>
<div class="quick"><button type="button" class="btn sm" id="set-basic">자취 기본 세트 넣기</button><button type="button" class="btn sm" id="pick-any">아무거나 추천</button><label class="sw"><input type="checkbox" id="pantry" checked> 기본 양념은 있다고 치기</label></div>
<div class="search-box"><label class="vh" for="ingredient-search">재료 검색</label><input type="search" id="ingredient-search" placeholder="재료 검색 (예: 달걀, 햇반, 대파)" autocomplete="off" enterkeyhint="done"></div>
<div class="no-result-add" id="no-result-add" hidden>목록에 없는 재료예요. <button type="button" class="btn sm" id="no-result-add-btn"></button></div>
<div id="ingredient-groups"><div class="shelf first"><h3 class="ing-cat-title" style="--g:#D9A441">자주 있는 재료</h3><div class="chip-grid">{''.join(chip(n) for n in top)}</div></div>
<div id="more-ings" hidden>{groups}</div><button type="button" class="more-toggle" id="more-toggle" aria-expanded="false" aria-controls="more-ings">재료 {len(ING)}가지 모두 보기</button></div></div>
<section class="mine" id="mine" hidden><div class="bh"><h2>내 냉장고</h2><button type="button" class="linkbtn" id="clear-btn">전체 초기화</button></div><p class="note">산 날짜를 적으면 빨리 써야 할 재료가 앞으로 와요. "먼저"를 누르면 그 재료가 든 요리만 나와요.</p><ul id="mine-list"></ul></section>
<section class="onemore" id="onemore" hidden><h2>하나만 더 사면</h2><div id="onemore-list"></div></section></section>
<section class="wrap" id="find"><div class="bh"><h2 id="res-title">이런 요리는 어때요?</h2><a class="linkbtn" href="/plan.html">3일 식단 짜기</a></div>{tabsh}{filt}<div id="results" class="results" aria-live="polite">{cards(R[:12])}</div><button type="button" class="btn wide" id="more-res" hidden>더 보기</button></section>
<button type="button" class="float" id="float" hidden></button>
<section class="wrap about-sec"><h2>냉장고 파먹기란?</h2><p>냉장고 파먹기는 자취생과 1인 가구를 위한 냉장고 재료 기반 레시피 매칭 사이트입니다. 장을 새로 보지 않고 지금 있는 재료만으로 한 끼를 해결할 수 있도록, 보유 재료를 선택하면 만들 수 있는 요리를 바로 보여줍니다.</p><p>모든 레시피에는 계량과 만드는 순서뿐 아니라 불 조절, 자주 하는 실수, 없는 재료를 대신할 방법, 남은 음식을 보관하는 법까지 적었습니다.</p></section>
<section class="wrap about-sec"><h2>남은 재료부터 비워요</h2><div class="agrid"><a class="acard" href="/leftover.html"><h3>애매하게 남은 재료</h3><p>대파 반 단, 두부 반 모를 끝까지 쓰는 방법</p></a><a class="acard" href="/storage.html"><h3>보관 기간표</h3><p>냉장과 냉동에서 며칠까지 괜찮은지</p></a><a class="acard" href="/spoiled.html"><h3>상했는지 확인하기</h3><p>재료마다 버려야 할 신호</p></a><a class="acard" href="/freezing.html"><h3>냉동 가이드</h3><p>얼려도 되는 재료와 안 되는 재료</p></a></div>
<h3 class="dir-cat">잘 어울리는 재료 조합</h3><div class="chip-links">@@COMBO@@</div></section>
<section class="wrap about-sec"><h2>읽을거리</h2><div class="agrid">{''.join(rcard(a) for a in READ[:4])}</div><p class="more"><a href="/read/">읽을거리 {len(READ)}편 모두 보기</a></p></section>
<section class="wrap about-sec faq"><h2>자주 묻는 질문</h2>{''.join(f'<div class="faq-item"><h3>{e(q)}</h3><p>{e(a)}</p></div>' for q,a in hq)}</section>
<section class="wrap about-sec"><h2>전체 레시피 {len(R)}개</h2><details><summary>종류별 목록 펼치기</summary>{dirh}</details>{updated()}</section>''',
ld=[{'@context':'https://schema.org','@graph':[{'@type':'WebSite','@id':SITE+'/#website','url':SITE+'/','name':NAME,'description':'자취생 냉장고 재료로 오늘 뭐 해먹지','inLanguage':'ko-KR','publisher':{'@id':SITE+'/#org'}},ORG]},{'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in hq]}],js=('data.js','core.js','home.js'),nav='home')

# ── 조합 ──
CO=[]
for l in (C/'combos.txt').read_text().splitlines():
    a=l.split('|');ns=a[1].split(',');rs=[r for r in R if all(n in [c[0] for c in r['core']+r['optional']] for n in ns)]
    rs.sort(key=lambda r:(-sum(n in [c[0] for c in r['core']] for n in ns),r['time'])); CO.append(dict(slug=a[0],ns=ns,why=a[2],how=a[3],rs=rs)); assert len(rs)>=3,(a[0],len(rs))
clink=lambda c:f'<a href="/combo/{c["slug"]}.html">{ico(c["ns"][0])}{ico(c["ns"][1])}{"+".join(c["ns"])} <small>{len(c["rs"])}</small></a>'
f=ROOT/'index.html';f.write_text(f.read_text().replace('@@COMBO@@',''.join(map(clink,CO))))
for c in CO:
    a,b=c['ns'];cr,crl=crumbs(('재료 조합','/combo/'),(f'{a}+{b}',f'/combo/{c["slug"]}.html'))
    both=[r for r in c['rs'] if all(n in [x[0] for x in r['core']] for n in c['ns'])];oth=[r for r in c['rs'] if r not in both]
    q=c['rs'];f0=min(q,key=lambda r:r['time'])
    ex=lambda r:'<p class="amt">'+' · '.join(f'{n} {dict(map(tuple,r["core"]+r["optional"]))[n]}' for n in c['ns'])+'</p>'
    page(f'combo/{c["slug"]}.html',f'{a} {b} 요리 {len(q)}가지 · 둘 다 있을 때 | {NAME}',f'{jo(a,"과","와")} {ro(b)} 만드는 자취 요리 {len(q)}가지. 두 재료가 어울리는 이유와 순서, 필요한 양을 함께 정리했어요.',f'''<div class="wrap">{cr}<h1>{jo(a,"과","와")} {ro(b)} 만드는 요리</h1><p class="lead">{e(c['why'])}</p>
<p>모두 {len(q)}가지이고, 가장 빨리 되는 것은 {f0['title']}({f0['time']}분)이에요.</p><div class="box"><h2>함께 쓸 때 순서</h2><p>{e(c['how'])}</p></div>
{f'<section><h2>두 재료가 꼭 들어가는 요리</h2>{cards(both,ex)}</section>' if both else ''}{f'<section><h2>함께 넣으면 더 좋은 요리</h2>{cards(oth,ex)}</section>' if oth else ''}
<section><h2>다른 조합</h2><div class="chip-links">{''.join(clink(x) for x in CO if x is not c)}</div></section>{updated()}</div>''',ld=[crl],nav='ing')
cr,crl=crumbs(('재료 조합','/combo/'))
page('combo/index.html',f'재료 두 가지로 찾는 자취 요리 조합 {len(CO)}가지 | {NAME}','김치와 두부, 계란과 양파처럼 냉장고에 자주 함께 남는 재료 두 가지로 만들 수 있는 요리를 모았어요.',f'''<div class="wrap">{cr}<h1>재료 두 가지로 찾기</h1><p class="lead">냉장고에 자주 함께 남는 재료끼리 묶었어요. 두 가지만 있어도 시작할 수 있어요.</p><div class="agrid">{''.join(f'<a class="acard" href="/combo/{c["slug"]}.html"><h3>{ico(c["ns"][0])}{ico(c["ns"][1])} {"+".join(c["ns"])}</h3><p>{e(c["why"])}</p><p class="meta">레시피 {len(c["rs"])}개</p></a>' for c in CO)}</div></div>''',ld=[crl],nav='ing')

# ── 종류별 ──
CI={'밥':'찬밥 한 공기로 시작하는 요리예요. 볶음밥에는 식은 밥, 덮밥에는 뜨거운 밥, 죽에는 남은 반 공기가 어울려요. 밥이 모자라면 계란이나 두부를 더해 양을 채우세요.',
'면':'면은 불기 전에 먹는 것이 가장 중요해요. 소스나 국물을 먼저 끝내고 면을 마지막에 삶으세요. 파스타면과 소면은 상온에 오래 두어도 되니 비상식량으로도 좋아요.',
'국찌개':'국물 요리는 냉장고 자투리를 가장 많이 비울 수 있어요. 단단한 재료부터 넣고 두부와 대파는 마지막에 넣으세요. 남으면 식혀서 냉장하고 사나흘 안에 드세요.',
'반찬':'한 번 만들면 두세 끼를 책임져요. 물기가 적은 조림과 볶음은 오래가고, 나물과 무침은 이틀 안에 먹는 게 좋아요. 만든 날짜를 통에 적어 두세요.',
'안주':'집에 있는 재료로 15분 안팎이면 되는 안주예요. 짠 재료가 많으니 두부, 양배추, 계란처럼 담백한 재료를 곁들이면 덜 부담스러워요.',
'간식':'식빵, 떡, 냉동만두, 고구마로 만드는 가벼운 한 접시예요. 전자레인지나 팬 하나면 충분해서 설거지도 적어요.'}
for c,s in CATS:
    rs=sorted([r for r in R if c in r['cats']],key=lambda r:r['time']);o=old[f'category/{s}.html'];cn=CATN.get(c,c)
    cr,crl=crumbs(('레시피','/recipes.html'),(cn,f'/category/{s}.html')); q10=[r for r in rs if r['time']<=10]; from collections import Counter
    com=[n for n,_ in Counter(x[0] for r in rs for x in r['core'] if x[0] not in PANTRY).most_common(5)]
    page(f'category/{s}.html',cnt(o[0],len(rs)),f'자취생을 위한 {cn} 레시피 {len(rs)}가지. 가장 빠른 요리는 {rs[0]["title"]}({rs[0]["time"]}분)이고, 자주 쓰는 재료는 {", ".join(com[:3])}이에요.',f'''<div class="wrap">{cr}<h1>{cnt(o[1],len(rs))}</h1><p class="lead">{CI[c]}</p><p>10분 안에 되는 요리는 {len(q10)}개예요. 가장 많이 쓰는 재료는 {', '.join(com)}이에요. 조리 시간이 짧은 순서로 늘어놓았어요.</p>
{cards(rs)}<section><h2>다른 종류</h2><div class="chip-links">{''.join(f'<a href="/category/{t}.html">{CATN.get(d,d)} <small>{sum(d in r["cats"] for r in R)}</small></a>' for d,t in CATS if d!=c)}</div></section>{updated()}</div>''',ld=[crl,{'@context':'https://schema.org','@type':'ItemList','numberOfItems':len(rs),'itemListElement':[{'@type':'ListItem','position':i+1,'url':f'{SITE}/recipe/{r["slug"]}.html','name':r['title']} for i,r in enumerate(rs)]}],og=f'category-{s}',nav='recipes')
cr,crl=crumbs(('레시피','/recipes.html'))
page('recipes.html',f'자취 레시피 {len(R)}가지 전체 보기 · 시간과 조건으로 찾기 | {NAME}',f'자취 요리 {len(R)}가지를 이름으로 검색하고 10분 이하, 전자레인지, 불 없이, 설거지 적게 조건으로 골라 보세요.',f'''<div class="wrap" id="find">{cr}<h1>전체 레시피</h1><p class="lead">{len(R)}가지를 이름이나 조건으로 찾아보세요. 내 냉장고에 고른 재료가 있으면 얼마나 갖췄는지도 보여드려요.</p><div class="search-box"><label class="vh" for="rq">요리 이름 검색</label><input type="search" id="rq" placeholder="요리나 재료 이름 (예: 볶음밥)" autocomplete="off"></div>{tabsh}{filt}<p class="note" id="res-title" aria-live="polite"></p><div id="results">{cards(R)}</div><button type="button" class="btn wide" id="more-res" hidden>더 보기</button></div>''',ld=[crl],js=('data.js','core.js','list.js'),nav='recipes')

# ── 재료 ──
IP=[]
for blk in (C/'ingpages.txt').read_text().split('\n@'):
    ls=blk.lstrip('@').strip().split('\n');a=ls[0].split('|');IP.append(dict(slug=a[0],n=a[1],p=[l[2:].split('|') for l in ls[1:] if l[0]=='P'],l=[l[2:].split('|') for l in ls[1:] if l[0]=='L'][0]))
ST={k:v for k,v in {'계란':'계란(껍질째)','닭고기':'닭고기','돼지고기':'돼지고기·소고기 덩어리','베이컨':'베이컨','소시지':'익힌 소시지(뜯은 뒤)','스팸':'캔 햄(뜯은 뒤)','새우':'새우','두부':'두부(뜯은 뒤)','어묵':'어묵(뜯은 뒤)','우유':'우유(뜯은 뒤)','밥':'밥','콩나물':'콩나물·숙주','대파':'대파','버섯':'버섯','애호박':'애호박·오이','양배추':'양배추','당근':'당근','양파':'양파(껍질째)','감자':'감자','식빵':'식빵'}.items()}
def sig(n): return next((x for x in SPOIL if n in x[0]),None)
for i in IP:
    n=i['n'];co=sorted([r for r in R if n in [c[0] for c in r['core']]],key=lambda r:r['time']);op=sorted([r for r in R if n in [c[0] for c in r['optional']]],key=lambda r:r['time']);al=co+op;i['cnt']=len(al)
    o=old.get(f'ingredient/{i["slug"]}.html',[f'{ro(n)} 만드는 자취 요리 1가지 | {NAME}',f'{ro(n)} 만드는 자취 요리'])
    cr,crl=crumbs(('재료별 레시피','/ingredients.html'),(n,f'/ingredient/{i["slug"]}.html'))
    ex=lambda r:f'<p class="amt">{n} {dict(map(tuple,r["core"]+r["optional"]))[n]}</p>'
    s=next((x for x in STORAGE if x[0]==ST.get(n)),None);g=sig(n);cs=[c for c in CO if n in c['ns']]
    page(f'ingredient/{i["slug"]}.html',cnt(o[0],len(al)),f'{n} 요리 {len(al)}가지와 고르는 법, 보관법, 손질법. 애매하게 남았을 때 쓰는 방법도 정리했어요.',f'''<div class="wrap">{cr}<div class="ihead">{ico(n,'ibig')}<div><h1>{o[1]}</h1><p class="lead">필수 재료로 쓰는 요리가 {len(co)}개, 있으면 더 좋은 요리가 {len(op)}개예요. 가장 빠른 것은 {al[0]['title']}({al[0]['time']}분)이에요.</p></div></div>
<div class="agrid three">{''.join(f'<section class="acard"><h2>{a}</h2><p>{e(b)}</p></section>' for a,b in i['p'])}</div>
{f'<table class="tb"><thead><tr><th>냉장</th><th>냉동</th><th>메모</th></tr></thead><tbody><tr><td>{s[1]}</td><td>{s[2]}</td><td>{s[3]}</td></tr></tbody></table><p class="note">{"미국 정부 식품안전 포털의 보관 기간표를 따랐어요." if s[4]=="O" else "흔히 쓰는 어림값이에요."} 전체는 <a href="/storage.html">보관 기간표</a>에서 볼 수 있어요.</p>' if s else ''}
<div class="box"><h2>{i['l'][0]}</h2><p>{e(i['l'][1])}</p></div>{f'<section><h2>이러면 버려요</h2><p>{g[1]}. {g[2]}.</p></section>' if g else ''}
<section><h2>{jo(n,"이","가")} 꼭 필요한 요리 {len(co)}개</h2>{cards(co,ex)}</section>{f'<section><h2>넣으면 더 맛있는 요리 {len(op)}개</h2>{cards(op,ex)}</section>' if op else ''}
{f'<section><h2>잘 어울리는 조합</h2><div class="chip-links">{"".join(map(clink,cs))}</div></section>' if cs else ''}{updated()}</div>''',ld=[crl],og=f'ingredient-{i["slug"]}' if (ROOT/f'og/ingredient-{i["slug"]}.jpg').exists() else 'ingredients',nav='ing')
cr,crl=crumbs(('재료별 레시피','/ingredients.html'))
page('ingredients.html',f'냉장고 재료별 자취 요리 모음 ({len(IP)}종) | {NAME}',f'계란, 두부, 김치, 대파처럼 자주 남는 재료 {len(IP)}종의 요리와 고르는 법, 보관법을 모았어요.',f'''<div class="wrap">{cr}<h1>재료별 자취 레시피</h1><p class="lead">재료를 누르면 만들 수 있는 요리와 함께 고르는 법, 보관법, 손질법을 볼 수 있어요.</p><div class="igrid">{''.join(f'<a class="icard" href="/ingredient/{i["slug"]}.html" style="--g:{GCOL[ING[i["n"]]["g"]]}">{ico(i["n"],"ibig")}<b>{i["n"]}</b><span>{i["cnt"]}가지</span></a>' for i in sorted(IP,key=lambda x:-x['cnt']))}</div><section><h2>두 가지로 찾기</h2><div class="chip-links">{''.join(map(clink,CO))}</div></section>
<section><h2>보관이 궁금하다면</h2><div class="agrid"><a class="acard" href="/storage.html"><h3>보관 기간표</h3><p>냉장과 냉동 기간을 한눈에</p></a><a class="acard" href="/leftover.html"><h3>남은 재료 처리법</h3><p>반 단, 반 모, 한 줌을 쓰는 방법</p></a></div></section></div>''',ld=[crl],og='ingredients',nav='ing')

# ── 보관·냉동·상함·남은 재료·용어 ──
SRCS='<div class="src"><h2>참고한 자료</h2><ul><li><a href="https://www.foodsafety.gov/food-safety-charts/cold-food-storage-charts" rel="noopener">미국 정부 식품안전 포털 냉장·냉동 보관 기간표</a></li><li><a href="https://www.mfds.go.kr/brd/m_827/view.do?seq=3609" rel="noopener">식품의약품안전처 식중독 예방 요령</a></li><li><a href="https://www.korea.kr/news/policyNewsView.do?newsId=148909080" rel="noopener">정책브리핑 식품유형별 소비기한 참고값</a></li></ul></div>'
def tb(h,rows): return '<div class="tw"><table class="tb"><thead><tr>'+''.join(f'<th>{x}</th>' for x in h)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<{"th" if j==0 else "td"}>{x}</{"th" if j==0 else "td"}>' for j,x in enumerate(r))+'</tr>' for r in rows)+'</tbody></table></div>'
def simple(path,name,title,desc,body,nav='ing',**k):
    cr,crl=crumbs((name,'/'+path)); page(path,title,desc,f'<div class="wrap-narrow">{cr}{body}{updated()}</div>',ld=[crl],nav=nav,**k)
simple('storage.html','보관 기간표',f'자취 식재료 보관 기간표 · 냉장 냉동 며칠까지 | {NAME}','계란, 고기, 두부, 국과 반찬을 냉장고와 냉동실에 며칠까지 둘 수 있는지 한 표에 정리했어요.',f'''<h1>식재료 보관 기간표</h1><p class="lead">냉장은 5도 이하, 냉동은 영하 18도 이하로 유지할 때 기준이에요. 포장에 적힌 날짜가 있으면 그 날짜를 먼저 따르세요.</p>
<h2>공식 자료를 따른 기간</h2>{tb(['식품','냉장','냉동','메모'],[x[:4] for x in STORAGE if x[4]=='O'])}<p class="note">미국 정부 식품안전 포털의 표를 옮겼어요. 냉동 기간은 맛을 기준으로 한 것이고, 영하 18도 이하로 계속 얼려 두면 안전 면에서는 더 오래가요.</p>
<h2>흔히 쓰는 어림값</h2>{tb(['식품','냉장','냉동','메모'],[x[:4] for x in STORAGE if x[4]=='G'])}<p class="note">채소와 뜯은 가공식품은 상태에 따라 차이가 커서 공식 기준 대신 흔히 쓰는 값을 적었어요. 날짜보다 냄새와 겉모습을 먼저 보세요.</p>
<h2>표보다 먼저 지킬 세 가지</h2><ul class="plain"><li><b>빨리 식히기</b> 조리한 음식은 되도록 2시간 안에 먹거나 냉장해요. 얕은 통에 나누면 빨리 식어요.</li><li><b>날짜 적기</b> 뜯은 날과 만든 날을 테이프에 적어 붙여요.</li><li><b>애매하면 버리기</b> 언제 만들었는지 기억나지 않는 음식은 맛보지 말고 버려요.</li></ul><p class="more"><a href="/spoiled.html">상했는지 확인하는 법</a><a href="/freezing.html">냉동 가이드</a></p>{SRCS}''')
simple('spoiled.html','상했는지 확인하는 법',f'상한 음식 구별법 · 재료별 버려야 할 신호 {len(SPOIL)}가지 | {NAME}','계란, 고기, 두부, 우유, 김치가 상했는지 냄새와 겉모습으로 확인하는 법과 아직 먹을 수 있는 경우를 정리했어요.',f'''<h1>상했는지 확인하는 법</h1><p class="lead">버려야 할 신호와 헷갈리기 쉬운 경우를 함께 적었어요. 맛을 봐서 확인하는 것은 피하세요. 아주 적은 양으로도 탈이 날 수 있어요.</p>{tb(['재료','버려야 할 신호','헷갈리는 경우'],SPOIL)}
<h2>멀쩡해 보여도 조심할 때</h2><p>식중독을 일으키는 균은 냄새나 색을 바꾸지 않을 때가 많아요. 상온에 2시간 넘게 둔 고기와 밥, 정전으로 녹았던 냉동식품은 겉이 괜찮아도 먹지 않는 게 안전해요.</p><p>먹고 나서 심한 구토나 설사, 열이 나면 참지 말고 병원에 가세요.</p><p class="more"><a href="/storage.html">보관 기간표</a><a href="/read/date-labels.html">유통기한과 소비기한</a></p>{SRCS}''')
simple('freezing.html','냉동 가이드',f'얼려도 되는 재료, 안 되는 재료 · 냉동과 해동 가이드 | {NAME}','대파, 고기, 밥, 식빵은 어떻게 얼리고 감자, 두부, 우유는 왜 얼리면 안 되는지 해동법과 함께 정리했어요.',f'''<h1>냉동 가이드</h1><p class="lead">냉동실은 남은 재료를 살리는 가장 쉬운 방법이에요. 납작하게, 한 번 쓸 만큼, 날짜를 적어서. 이 세 가지만 기억하세요.</p><h2>얼려도 좋은 재료</h2>{tb(['재료','얼리는 법','꺼내 쓰는 법'],FREEZE_OK)}<h2>얼리지 않는 게 나은 재료</h2>{tb(['재료','이유','대신 이렇게'],FREEZE_NO)}<p class="note">두부는 얼리면 구멍이 생겨 쫄깃해져요. 부침보다 조림과 찌개에 어울려요.</p>
<h2>해동은 냉장실에서</h2><p>고기와 생선은 전날 냉장실로 옮겨 녹이는 게 가장 안전해요. 급하면 봉지째 찬물에 담그고 30분마다 물을 갈아요. 싱크대에 꺼내 두는 해동은 겉부터 따뜻해져 균이 늘기 쉬워요.</p><p class="more"><a href="/read/safe-thawing.html">안전하게 녹이는 세 가지 방법</a><a href="/read/frozen-rice.html">냉동밥 맛있게 데우는 법</a></p>{SRCS}''')
simple('leftover.html','남은 재료 처리법',f'애매하게 남은 재료 처리법 · 대파 반 단부터 식빵 두 장까지 | {NAME}','대파 반 단, 두부 반 모, 콩나물 반 봉처럼 애매하게 남은 재료를 양에 맞춰 끝까지 쓰는 방법과 레시피예요.','<h1>애매하게 남은 재료 처리법</h1><p class="lead">얼마나 남았는지에 맞춰 골랐어요. 오늘 할 일 하나와 바로 만들 수 있는 요리 세 가지를 적었어요.</p><div class="lefts">'+''.join(f'<section class="box" id="{ING[a]["i"]}"><h2>{ico(a)}{a} {b}</h2><p>{c}.</p><div class="chip-links">{"".join(f"""<a href="/recipe/{x}.html">{BY[x]["title"]} <small>{BY[x]["time"]}분</small></a>""" for x in rs)}</div></section>' for a,b,c,rs in LEFT)+'</div><h2>그래도 남는다면</h2><p>서로 다른 재료가 조금씩 남았다면 비빔밥, 볶음밥, 된장찌개 세 가지 중 하나로 모아 보세요. 물기가 적은 것은 비비거나 볶고, 물기가 많거나 시든 것은 끓이면 돼요.</p><p class="more"><a href="/read/leftover-remix.html">남은 반찬을 새 메뉴로 바꾸기</a><a href="/">내 재료로 찾기</a></p>')
simple('glossary.html','요리 용어',f'자취 요리 용어 {len(GLOSS)}가지 쉬운 풀이 | {NAME}','중불, 송송, 숨이 죽다, 자작하다처럼 레시피에 자주 나오는 말을 눈으로 확인할 수 있는 기준으로 풀었어요.',f'<h1>요리 용어 쉬운 풀이</h1><p class="lead">레시피에서 점선이 그어진 말을 누르면 같은 설명이 나와요. 여기서는 한꺼번에 볼 수 있어요.</p><dl class="fix">{"".join(f"<div><dt>{n}</dt><dd>{d}</dd></div>" for n,_,d in GLOSS)}</dl><p class="more"><a href="/read/heat-level.html">불 세기 구분하는 법</a><a href="/read/measuring.html">숟가락으로 계량하는 법</a></p>')

# ── 읽을거리 ──
for k,a in enumerate(READ):
    h='';ul=False;src=[]
    for l in a['body']:
        if l.startswith('- '):
            if not ul: h+='<ul>';ul=True
            t=l[2:];m=re.match(r'([^:]{1,40}): (.+)',t);h+=f'<li><b>{e(m[1])}</b> {e(m[2])}</li>' if m else f'<li>{e(t)}</li>';continue
        if ul: h+='</ul>';ul=False
        if l.startswith('## '): h+=f'<h2>{e(l[3:])}</h2>'
        elif l.startswith('SRC '): src.append(l[4:].split('|'))
        elif l: h+=f'<p>{e(l)}</p>'
    if ul: h+='</ul>'
    if src: h+='<div class="src"><h2>참고한 자료</h2><ul>'+''.join(f'<li><a href="{u}" rel="noopener">{e(n)}</a></li>' for n,u in src)+'</ul></div>'
    cr,crl=crumbs(('읽을거리','/read/'),(a['title'],f'/read/{a["slug"]}.html'));o=[READ[(k+j)%len(READ)] for j in(1,2)]
    page(f'read/{a["slug"]}.html',f'{e(a["title"])} | {NAME}',a['desc'],f'<article class="wrap-narrow prose">{cr}<h1>{e(a["title"])}</h1><p class="lead">{e(a["desc"])}</p>{h}<h2>바로 해 볼 요리</h2>{cards([BY[x] for x in a["rel"]])}<h2>이어서 읽기</h2><div class="agrid">{"".join(map(rcard,o))}</div>{updated()}</article>',ld=[{'@context':'https://schema.org','@type':'Article','headline':a['title'],'description':a['desc'],'inLanguage':'ko-KR','datePublished':TODAY,'dateModified':TODAY,'author':{'@type':'Organization','name':NAME,'url':SITE+'/about.html'},'publisher':ORG,'mainEntityOfPage':f'{SITE}/read/{a["slug"]}.html','image':f'{SITE}/og/default.jpg'},crl],typ='article',nav='read')
cr,crl=crumbs(('읽을거리','/read/'))
page('read/index.html',f'자취 요리 읽을거리 {len(READ)}편 · 보관, 계량, 장보기 | {NAME}','재료 보관법, 불 조절, 계량, 1인분 장보기, 도시락 안전까지 혼자 요리할 때 필요한 이야기를 모았어요.',f'<div class="wrap">{cr}<h1>읽을거리</h1><p class="lead">레시피에 다 담지 못한 보관, 계량, 장보기 이야기예요.</p><div class="agrid">{"".join(map(rcard,READ))}</div><section><h2>표로 찾아보기</h2><div class="chip-links"><a href="/storage.html">보관 기간표</a><a href="/spoiled.html">상했는지 확인하는 법</a><a href="/freezing.html">냉동 가이드</a><a href="/leftover.html">남은 재료 처리법</a><a href="/glossary.html">요리 용어</a></div></section></div>',ld=[crl],nav='read')

# ── 내 화면(색인·광고 제외) ──
app=dict(ad=False,index=False)
page('shopping.html',f'장보기 목록 | {NAME}','부족한 재료를 모아 두고 카카오톡으로 보내는 장보기 목록이에요.','''<div class="wrap-narrow"><h1>장보기 목록</h1><p class="lead">레시피에서 "부족한 재료 담기"를 누르면 여기에 모여요. 이 기기에만 저장돼요.</p><form class="addrow" id="sadd"><label class="vh" for="sname">살 것</label><input id="sname" placeholder="살 것 직접 적기" maxlength="30" autocomplete="off"><button class="btn pri">담기</button></form><ul class="shop" id="slist"></ul><div class="empty" id="sempty" hidden><p>아직 담은 재료가 없어요.</p><a class="btn pri" href="/">냉장고에서 요리 고르기</a></div><div class="acts" id="sacts" hidden><button type="button" class="btn pri" id="sshare">카톡으로 보내기</button><button type="button" class="btn" id="sdone">산 것 냉장고에 넣기</button><button type="button" class="btn" id="sclear">모두 지우기</button></div><p class="note" id="snote" hidden>공유 창에서 카카오톡을 고르세요. 컴퓨터에서는 목록이 복사돼요.</p></div>''',js=('data.js','core.js','my.js'),nav='shop',**app)
page('saved.html',f'저장한 레시피와 기록 | {NAME}','즐겨찾기한 레시피와 만든 기록, 이번 달에 비운 재료를 볼 수 있어요.','''<div class="wrap"><h1>저장</h1><section class="box stat" id="stat"></section><section><h2>저장한 레시피</h2><div id="favs"></div></section><section><h2>만든 기록</h2><ul class="logs" id="logs"></ul></section><section><h2>기록 옮기기</h2><p class="note">기록은 이 기기에만 있어요. 휴대폰을 바꾸거나 브라우저 기록을 지우기 전에 파일로 내려받아 두세요.</p><div class="acts"><button type="button" class="btn" id="bk">파일로 내려받기</button><label class="btn" for="rs">파일 불러오기</label><input class="vh" type="file" id="rs" accept="application/json,.json"></div></section></div>''',js=('data.js','core.js','my.js'),nav='saved',**app)
page('plan.html',f'3일 식단 짜기 | {NAME}','고른 재료를 겹치지 않게 나눠 쓰는 3일 식단을 짜 줘요.','''<div class="wrap"><h1>3일 식단 짜기</h1><p class="lead">내 냉장고에 고른 재료를 빨리 상하는 순서로, 되도록 겹치지 않게 나눠요.</p><div class="acts"><div class="serv" role="group" aria-label="하루 끼니"><button type="button" data-n="1" aria-pressed="true">하루 1끼</button><button type="button" data-n="2" aria-pressed="false">하루 2끼</button></div><button type="button" class="btn pri" id="replan">다시 짜기</button><button type="button" class="btn" id="planshop">부족한 재료 담기</button></div><div id="plan"></div></div>''',js=('data.js','core.js','my.js'),nav='home',**app)

# ── 소개·문의·약관 ──
info=dict(ad=False)
page('about.html',f'사이트 소개 | {NAME}','냉장고 파먹기를 만든 이유, 레시피를 쓰고 고치는 방법, AI 도움을 받은 부분을 알려드려요.',f'''<div class="wrap-narrow prose"><h1>냉장고 파먹기 소개</h1><p class="lead">냉장고 파먹기는 자취생과 1인 가구를 위한 냉장고 재료 기반 레시피 매칭 서비스입니다.</p>
<h2>왜 만들었나요</h2><p>요리 이름을 알아야 찾을 수 있는 레시피는 많지만, "대파 반 단과 두부 반 모가 남았는데 뭘 하지?"에 답해 주는 곳은 드물어요. 그래서 요리가 아니라 재료에서 시작하는 사이트를 만들었습니다. 장을 새로 보지 않고 지금 있는 것으로 한 끼를 해결하고, 버리는 재료를 줄이는 것이 목표예요.</p>
<h2>누가 운영하나요</h2><p>개인 운영자가 혼자 만들고 고칩니다. 식품 회사나 유통사와 관계가 없고, 특정 제품을 권하는 대가를 받지 않습니다. 오류 제보와 제안은 <a href="/contact.html">문의</a>로 보내 주세요.</p>
<h2>레시피를 쓰는 기준</h2><ul><li>프라이팬, 냄비, 전자레인지처럼 자취방에 있는 도구만 씁니다.</li><li>계량은 1큰술 15ml, 1작은술 5ml, 1컵 200ml, 밥 1공기 210g으로 맞춥니다.</li><li>만드는 법에 나오는 재료가 재료 목록에 빠지지 않았는지 대조합니다.</li><li>준비 시간과 불을 쓰는 시간을 나눠 적습니다.</li><li>고기와 해산물은 식품의약품안전처가 안내하는 가열 온도를 기준으로 설명합니다.</li></ul>
<h2>AI 도움을 받은 부분</h2><p>레시피 설명과 읽을거리의 초안, 요리 그림은 AI 도구의 도움을 받아 만들었습니다. 모든 레시피를 직접 조리해 확인한 것은 아니어서, 불 세기와 시간은 집마다 다를 수 있습니다. 틀린 내용을 알려 주시면 확인하고 고치겠습니다. 요리 그림은 실제 사진이 아니라 완성 모습을 그린 것입니다.</p>
<h2>보관 기간과 영양 정보의 출처</h2><p>보관 기간은 미국 정부 식품안전 포털의 표와 식품의약품안전처의 안내를 참고했고, 공식 기준을 찾지 못한 채소는 어림값이라고 따로 표시했습니다. 열량과 나트륨은 재료별 일반적인 값으로 계산한 어림값이라 질병 관리에 쓰기에는 알맞지 않습니다.</p>
<h2>광고와 개인정보</h2><p>운영비를 마련하기 위해 광고를 실을 수 있습니다. 광고는 레시피 내용에 영향을 주지 않습니다. 고른 재료와 기록은 이용자의 기기에만 저장되며, 자세한 내용은 <a href="/privacy.html">개인정보처리방침</a>에 있습니다.</p>{updated()}</div>''',nav='about',**info)
page('contact.html',f'문의하기 | {NAME}','레시피 오류 제보, 재료와 요리 제안, 광고와 제휴 문의를 받는 이메일 주소예요.','''<div class="wrap-narrow prose"><h1>문의하기</h1><p>레시피 오류 제보, 광고 및 제휴 문의, 기타 서비스 관련 문의는 아래 이메일로 연락 주세요.</p><p class="mail"><a href="mailto:yjw2172@naver.com">yjw2172@naver.com</a></p><p>영업일 기준 2~3일 이내에 답변드리도록 하겠습니다.</p><h2>이렇게 적어 주시면 빨라요</h2><ul><li><b>레시피 오류</b> 요리 이름과 몇 번째 단계인지, 어떤 점이 달랐는지</li><li><b>빠진 재료</b> 찾으셨던 재료 이름과 만들고 싶은 요리</li><li><b>화면 문제</b> 쓰시는 휴대폰이나 브라우저, 문제가 생긴 화면의 주소</li></ul></div>''',**info)
page('privacy.html',f'개인정보처리방침 | {NAME}','냉장고 파먹기가 저장하는 정보와 쿠키, 광고, 문의 처리 방법을 안내해요.','''<div class="wrap-narrow prose"><h1>개인정보처리방침</h1><h2>1. 수집하는 정보</h2><p>사이트는 회원가입이 없으며, 이용자의 이름이나 연락처를 수집하지 않습니다. 이메일로 문의하시면 답변을 위해 이메일 주소와 문의 내용을 확인하고, 처리가 끝나면 필요한 기간이 지난 뒤 지웁니다.</p>
<h2>2. 이용자의 기기에 저장하는 정보</h2><p>아래 정보는 브라우저의 로컬 스토리지에만 저장되고 서버로 전송되지 않습니다.</p><ul><li>내 냉장고에 고른 재료와 산 날짜</li><li>장보기 목록, 저장한 레시피, 만든 기록과 별점, 메모, 다 쓴 재료</li><li>화면 설정(어두운 화면, 큰 글씨, 안내를 본 여부)과 쿠키 선택</li></ul><p>냉장고 화면의 "전체 초기화"나 브라우저의 사이트 데이터 삭제로 지울 수 있습니다. 한 번 본 페이지는 인터넷 없이 볼 수 있도록 기기에 임시 저장됩니다.</p>
<h2>3. 쿠키 및 광고</h2><p>사이트는 Google AdSense를 통해 광고를 게재할 수 있습니다. Google을 비롯한 제3자 광고 사업자는 쿠키를 사용해 이용자가 이 사이트나 다른 사이트를 방문한 기록을 바탕으로 광고를 게재합니다.</p><ul><li><b>동의</b> 맞춤형 광고가 나올 수 있습니다.</li><li><b>거부</b> 광고 코드를 불러오지 않습니다.</li><li><b>선택하지 않음</b> 맞춤형이 아닌 광고만 요청합니다.</li></ul><p><a href="https://adssettings.google.com" rel="noopener">Google 광고 설정</a>에서 맞춤형 광고를 끌 수 있고, <a href="https://policies.google.com/technologies/partner-sites?hl=ko" rel="noopener">Google이 파트너 사이트의 정보를 쓰는 방식</a>도 확인할 수 있습니다. 선택을 바꾸려면 아래 버튼을 누르세요.</p><p><button type="button" class="btn" id="consent-reset">쿠키 선택 다시 하기</button></p>
<h2>4. 외부 서비스</h2><p>글꼴을 보여주기 위해 Google Fonts를, 사이트를 제공하기 위해 Vercel을 이용합니다. 이 과정에서 접속 주소(IP) 같은 기본 접속 정보가 각 회사의 서버에 전달될 수 있습니다.</p><h2>5. 제3자 제공</h2><p>사이트는 이용자의 정보를 제3자에게 판매하거나 제공하지 않습니다. 단, 법령에 의해 요구되는 경우는 예외로 합니다.</p><h2>6. 문의</h2><p>개인정보 관련 문의는 yjw2172@naver.com로 연락 주시기 바랍니다.</p><p class="updated">시행일자: 2026년 8월 10일 · 변경일자: 2026년 12월 26일</p></div>''',**info)
page('terms.html',f'이용약관 | {NAME}','냉장고 파먹기 서비스 이용 조건과 레시피 정보의 책임 범위를 안내해요.','''<div class="wrap-narrow prose"><h1>이용약관</h1><h2>1. 목적</h2><p>본 약관은 냉장고 파먹기(이하 '사이트')가 제공하는 서비스 이용과 관련해 사이트와 이용자 간의 권리, 의무 및 책임사항을 규정함을 목적으로 합니다.</p><h2>2. 서비스의 내용</h2><p>사이트는 이용자가 보유한 재료를 기반으로 레시피를 추천하는 정보 제공 서비스입니다. 레시피 정보는 참고용으로 제공되며, 조리 결과에 대한 책임은 이용자에게 있습니다.</p><h2>3. 면책조항</h2><p>사이트는 레시피 정보의 정확성을 위해 노력하지만, 재료 특성이나 조리 환경에 따라 결과가 달라질 수 있으며 이에 대한 책임을 지지 않습니다. 보관 기간과 영양 정보는 일반적인 참고값입니다. 알레르기 등 개인 건강 정보를 고려하지 않으므로, 알레르기가 있는 경우 재료를 반드시 직접 확인하시기 바랍니다.</p><h2>4. 기기에 저장되는 기록</h2><p>내 냉장고, 장보기 목록, 만든 기록은 이용자의 기기에만 저장됩니다. 브라우저 데이터를 지우거나 기기를 바꾸면 사라질 수 있으며, 사이트는 이를 복구할 수 없습니다.</p><h2>5. 저작권</h2><p>사이트에 게재된 콘텐츠의 저작권은 사이트에 있으며, 무단 복제 및 배포를 금지합니다.</p><h2>6. 약관의 변경</h2><p>본 약관은 사이트 사정에 따라 변경될 수 있으며, 변경 시 사이트 내 공지를 통해 안내합니다.</p><p class="updated">시행일자: 2026년 8월 10일 · 변경일자: 2026년 12월 26일</p></div>''',**info)
page('404.html',f'페이지를 찾을 수 없어요 | {NAME}','주소가 바뀌었거나 없는 페이지예요.',f'<div class="wrap-narrow"><h1>페이지를 찾을 수 없어요</h1><p class="lead">주소가 바뀌었거나 없는 페이지예요. 대신 10분이면 되는 요리를 골라 보세요.</p>{cards([BY[x] for x in("soy-sauce-egg-rice","tuna-mayo-rice","egg-soup")])}<p class="more"><a href="/">냉장고로 돌아가기</a><a href="/recipes.html">전체 레시피</a></p></div>',ad=False,index=False)

# ── 부속 파일 ──
w('manifest.webmanifest',json.dumps(dict(name=NAME,short_name=NAME,description='냉장고 재료로 찾는 자취 레시피',lang='ko',start_url='/?from=app',scope='/',display='standalone',background_color='#F1F3ED',theme_color='#F1F3ED',icons=[dict(src='/icon-192.png',sizes='192x192',type='image/png'),dict(src='/icon-512.png',sizes='512x512',type='image/png'),dict(src='/icon-mask.png',sizes='512x512',type='image/png',purpose='maskable')],shortcuts=[dict(name='장보기 목록',url='/shopping.html'),dict(name='저장한 레시피',url='/saved.html')]),ensure_ascii=False,indent=1))
w('sw.js',(B/'sw.tpl.js').read_text().replace('@@VER@@',VER))
w('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u,d in PAGES)+'</urlset>\n')
it=lambda t,u,d:f'<item><title>{e(t)}</title><link>{u}</link><guid isPermaLink="true">{u}</guid><description>{e(d)}</description><pubDate>Sat, 26 Dec 2026 09:00:00 +0900</pubDate></item>'
w('rss.xml',f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>{NAME}</title><link>{SITE}/</link><description>냉장고 재료로 만드는 자취 레시피 {len(R)}가지</description><language>ko</language><lastBuildDate>Sat, 26 Dec 2026 09:00:00 +0900</lastBuildDate><atom:link href="{SITE}/rss.xml" rel="self" type="application/rss+xml"/>'+''.join(it(a['title'],f'{SITE}/read/{a["slug"]}.html',a['desc']) for a in READ)+''.join(it(r['title']+' 만드는 법',f'{SITE}/recipe/{r["slug"]}.html',r['intro']) for r in reversed(R))+'</channel></rss>\n')
L=f'# {NAME}\n\n> 냉장고에 있는 재료를 선택하면 만들 수 있는 자취생 레시피를 추천하는 한국어 사이트. 레시피 {len(R)}개, 재료 {len(ING)}종.\n\n계량 기준: 1큰술=15ml, 1작은술=5ml, 1컵=200ml, 밥 1공기=210g.\n\n## 주요 페이지\n\n- [홈]({SITE}/)\n- [전체 레시피]({SITE}/recipes.html)\n- [재료별]({SITE}/ingredients.html)\n- [보관 기간표]({SITE}/storage.html)\n- [상했는지 확인하는 법]({SITE}/spoiled.html)\n- [냉동 가이드]({SITE}/freezing.html)\n- [남은 재료 처리법]({SITE}/leftover.html)\n- [사이트 소개]({SITE}/about.html)\n- [전체 레시피 상세 텍스트]({SITE}/llms-full.txt)\n\n## 읽을거리\n\n'+''.join(f'- [{a["title"]}]({SITE}/read/{a["slug"]}.html): {a["desc"]}\n' for a in READ)
F=f'# {NAME} 전체 레시피\n\n'
for c,_ in CATS:
    L+=f'\n## {CATN.get(c,c)}\n\n'
    for r in R:
        if r['cat']!=c: continue
        L+=f'- [{r["title"]}]({SITE}/recipe/{r["slug"]}.html): {r["time"]}분, {r["difficulty"]}, 필수 재료 {", ".join(x[0] for x in r["core"])}\n'
        F+=f'## {r["title"]}\n\nURL: {SITE}/recipe/{r["slug"]}.html\n{r["yield_"]} · 준비 {r["prep"]}분 · 조리 {r["cook"]}분 · {r["difficulty"]}\n필수: {", ".join(" ".join(x) for x in r["core"])}\n선택: {", ".join(" ".join(x) for x in r["optional"])}\n'+''.join(f'{i+1}. {t}\n' for i,t in enumerate(r['steps']))+f'불 조절: {r["heat"]}\n보관: {r["keep"]}\n\n'
w('llms.txt',L);w('llms-full.txt',F)
for f in('style.css','common.js','core.js','home.js','list.js','recipe.js','my.js'): shutil.copy(B/'static'/f,ROOT/f)
(ROOT/'matcher.js').unlink(missing_ok=True)
json.dump([dict(slug=r['slug'],title=r['title'],cat=CATN.get(r['cat'],r['cat']),meta=f'{r["time"]}분 · {r["difficulty"]} · {r["yield_"]}') for r in R],open(B/'og.json','w'),ensure_ascii=False)
print(len(R),'레시피',len(ING),'재료',len(PAGES),'sitemap')
