#!/usr/bin/env python3
"""링크·메타·구조 데이터 점검: python3 build/check.py"""
import re,json,sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent;bad=[];ids={};T={};D={}
H=[f for f in R.rglob('*.html') if 'build' not in f.parts and not f.name.startswith('google')]
for f in H: ids[f]=set(re.findall(r'\bid="([^"]+)"',f.read_text()))
for f in H:
    s=f.read_text();n=str(f.relative_to(R))
    if s.count('naver-site-verification')!=1 or '23b9ac1472114a856a77b4255ea2abcaf3480e8a' not in s: bad.append((n,'naver'))
    t=re.search('<title>(.*?)</title>',s)[1];d=re.search('name="description" content="(.*?)"',s)[1]
    if t in T: bad.append((n,'같은 제목',T[t]))
    if d in D: bad.append((n,'같은 설명',D[d]))
    T[t]=D[d]=n
    if len(re.findall('<h1[ >]',s))!=1: bad.append((n,'h1'))
    if '@@' in s: bad.append((n,'@@'))
    for j in re.findall(r'<script type="application/(?:ld\+)?json"[^>]*>(.*?)</script>',s,re.S): json.loads(j)
    l=ids[f]; x=re.findall(r'\bid="([^"]+)"',s)
    if len(x)!=len(l): bad.append((n,'id 중복',[i for i in l if x.count(i)>1]))
    for u in re.findall(r'(?:href|src)="([^"]+)"',s):
        u=u.replace('https://fridge-recipe-mauve.vercel.app','')
        if re.match(r'(https?:|mailto:|data:)',u): continue
        p,_,h=u.partition('#');p=p.split('?')[0];g=f if not p else R/(p.lstrip('/')+('index.html' if p.endswith('/') else ''))
        if not g.exists(): bad.append((n,'링크 없음',u))
        elif h and g.suffix=='.html' and h not in ids[g]: bad.append((n,'위치 없음',u))
    for u in re.findall(r'content="https://fridge-recipe-mauve.vercel.app/(og/[^"]+)"',s):
        if not (R/u).exists(): bad.append((n,'og 없음',u))
for u in re.findall('<loc>https://fridge-recipe-mauve.vercel.app/(.*?)</loc>',(R/'sitemap.xml').read_text()):
    if not (R/(u+('index.html' if u=='' or u.endswith('/') else ''))).exists(): bad.append(('sitemap',u))
for b in bad[:40]: print(*b)
def txt(s): s=re.sub(r'<(script|style).*?</\1>','',re.search('<main.*?</main>',s,re.S)[0],flags=re.S);return len(re.sub(r'\s+','',re.sub('<[^>]+>','',s)))
L=[txt(re.sub(r'<section class="wrap related".*?</section>','',f.read_text(),flags=re.S)) for f in (R/'recipe').glob('*.html')]
print(len(H),'쪽, 문제',len(bad),'· 레시피 글자 수 평균',sum(L)//len(L),'최소',min(L))
