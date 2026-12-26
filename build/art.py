"""요리 그림(위에서 본 모습)과 재료 아이콘을 SVG로 그린다."""
import math, random, hashlib

def c(x,y,r,f,e=''): return f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{f}" {e}/>'
def el(x,y,a,b,f,e=''): return f'<ellipse cx="{x:g}" cy="{y:g}" rx="{a:g}" ry="{b:g}" fill="{f}" {e}/>'
def r(x,y,w,h,f,rx=0,e=''): return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" fill="{f}" {e}/>'
def p(d,f='none',e=''): return f'<path d="{d}" fill="{f}" {e}/>'
def st(col,w=2): return f'stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'

def fishcake(a='#E9C58C',b='#C99650'): return p('M-18 12 L0 -16 L18 12Z',a,st(b,3))
def strip(col,l=34,w=6): return p(f'M{-l/2} 3 Q0 -9 {l/2} 3','none',st(col,w))
def dump(a='#F6EBD2',b='#D8C294'): return p('M-24 8 Q-20 -20 0 -20 Q20 -20 24 8 Q0 18 -24 8Z',a,st(b,2.5))+p('M-14 -12 l3 9 M-5 -17 l1 10 M5 -17 l-1 10 M14 -12 l-3 9','none',st(b,2))
def fegg(s=1): return f'<g transform="scale({s})">'+p('M-34 0 C-36 -26 -12 -34 4 -30 C26 -30 38 -14 32 4 C32 24 10 32 -8 28 C-26 28 -34 16 -34 0Z','#FFFDF6',st('#EDE3CC',2))+c(1,-1,14,'#F6B32E')+el(-4,-6,4,3,'#FCD777')+'</g>'

P={
'egg':lambda:fegg(),
'yolk':lambda:c(0,0,24,'#F4A91F')+el(-7,-8,6,4,'#FBD06C'),
'egghalf':lambda:el(0,0,17,21,'#FFFDF6',st('#EADFC6',2))+c(0,2,10,'#F3B53A'),
'eggbit':lambda:p('M-14 2 Q-12 -13 1 -10 Q15 -12 13 2 Q12 12 0 9 Q-12 13 -14 2Z','#F9CE57')+p('M-7 -3 Q0 -7 6 -3','none',st('#FBE39A',3)),
'kimchi':lambda:p('M-17 6 Q-16 -14 2 -12 Q18 -12 16 3 Q12 14 -3 11 Q-13 15 -17 6Z','#D2492F')+p('M-10 6 Q0 -4 11 -4','none',st('#F2B79C',3)),
'onion':lambda:c(0,0,6,'none',st('#69A05A',4.5)),
'onionarc':lambda:p('M-15 8 Q0 -16 15 8','none',st('#EFE3C8',6))+p('M-11 9 Q0 -8 11 9','none',st('#D9C6A0',1.5)),
'tofu':lambda:r(-18,-15,36,30,'#FBF3DF',4,st('#E4D5B2',2.5))+p('M-9 -5h7M2 5h8','none',st('#EADCBC',2)),
'tofusteak':lambda:r(-34,-22,68,44,'#E5B568',6,st('#B9803A',3))+p('M-22 -12 L-6 12 M-4 -12 L12 12 M14 -12 L26 8','none',st('#B9803A',3.5)),
'tofubit':lambda:c(0,0,8,'#FBF3DF',st('#E8DABA',1.5)),
'spam':lambda:r(-14,-12,28,24,'#EE9C90',4,st('#C96E5E',2.5)),
'mayo':lambda:p('M-70 -14 L-50 14 L-32 -14 L-12 14 L6 -14 L26 14 L44 -14 L64 14','none',st('#FFF6D8',7)),
'ketchup':lambda:p('M-56 -10 Q-42 16 -28 -8 T0 -8 T28 -8 T56 -8','none',st('#CE3F2B',7)),
'seaweed':lambda:r(-4,-15,8,30,'#2F4238',1),
'ramen':lambda:''.join(p(f'M-74 {y} '+' '.join(f'q9 {-10 if i%2 else 10} 18 0' for i in range(8)),'none',st('#F3CB6B',5)) for y in range(-48,56,13)),
'udon':lambda:''.join(p(f'M-72 {y} Q-36 {y-18} 0 {y} T72 {y}','none',st('#FBF3E0',10))+p(f'M-72 {y+6} Q-36 {y-12} 0 {y+6} T72 {y+6}','none',st('#E2D3B2',1.5)) for y in range(-40,50,19)),
'cheese':lambda:r(-34,-34,68,68,'#F9C846',7,'transform="rotate(14)" '+st('#E5A92B',2))+p('M-16 -8 Q-4 -14 8 -8','none',st('#FCE08D',4)),
'cheesemelt':lambda:p('M-66 -10 Q-70 -48 -26 -44 Q0 -62 30 -44 Q70 -44 64 -6 Q74 32 34 38 Q6 58 -22 42 Q-66 42 -66 -10Z','#FAD160','opacity=".93"')+el(-24,-14,13,8,'#E9A63C','opacity=".6"')+el(22,14,15,9,'#E9A63C','opacity=".6"')+el(20,-24,9,6,'#FDEBAA'),
'tuna':lambda:''.join(p(f'M{x-13} {y+4} Q{x} {y-13} {x+13} {y+3} Q{x} {y+11} {x-13} {y+4}Z','#D9AE8B',st('#B98865',1.5)) for x,y in((-22,-8),(4,-16),(24,2),(-8,10),(14,18),(-28,16))),
'sausage':lambda:el(0,0,15,12,'#D9694D',st('#A94732',2.5))+p('M-6 -3 L5 4','none',st('#A94732',2)),
'carrot':lambda:r(-8,-8,16,16,'#F08A33',3),
'carrotstrip':lambda:strip('#F08A33',30,5),'potatostrip':lambda:strip('#F3DB94',38,6),
'cabbagered':lambda:strip('#E98A6B',36,5),'squidstrip':lambda:strip('#E58F52',38,6),
'pepper':lambda:strip('#4E9A50',26,6),
'fishcake':lambda:fishcake(),'fishcakered':lambda:fishcake('#E08A55','#B4522C'),
'radish':lambda:r(-15,-13,30,26,'#F7F5EA',4,st('#D8D8C4',2)),
'dumpling':lambda:dump(),'mandujeon':lambda:dump('#F0C468','#BE8432'),
'potato':lambda:p('M-17 5 Q-20 -13 -3 -15 Q17 -18 18 1 Q17 16 -1 15 Q-14 16 -17 5Z','#F0D385',st('#D3AE56',2)),
'sweetpotato':lambda:r(-17,-15,34,30,'#F3BC4A',7,st('#A24C62',3.5)),
'sprout':lambda:p('M-16 9 Q-5 -12 13 -7','none',st('#E3D6A8',5))+el(15,-7,8,6,'#F2C93A'),
'sesame':lambda:el(0,0,3.6,2.2,'#FFF3CF'),
'ham':lambda:c(0,0,20,'#F2A9A0',st('#D67C72',3)),
'eggmelt':lambda:r(-58,-52,116,104,'#F9CE57',14),
'pork':lambda:p('M-20 7 Q-20 -14 0 -13 Q21 -14 20 4 Q8 15 -6 11 Q-15 15 -20 7Z','#B9482F')+p('M-13 5 Q0 -5 14 0','none',st('#E8A58C',3.5)),
'meat':lambda:p('M-17 7 Q-18 -12 0 -12 Q18 -12 16 4 Q4 14 -17 7Z','#8D5844')+p('M-9 3 Q0 -4 9 -1','none',st('#B98570',3)),
'chicken':lambda:p('M-20 6 Q-22 -14 -3 -16 Q19 -18 20 1 Q18 16 0 15 Q-15 17 -20 6Z','#DFA25E',st('#B27436',2.5))+p('M-9 -3 Q0 -9 9 -5','none',st('#F3CC95',3.5)),
'zucchini':lambda:p('M-18 8 A18 18 0 0 1 18 8Z','#E7F0B8',st('#5F9A4C',4)),
'chili':lambda:c(0,0,6,'#EAF2D0',st('#3E8A43',3.5)),
'chive':lambda:strip('#3F8A47',44,5),
'mushroom':lambda:p('M-15 1 Q-14 -16 0 -16 Q14 -16 15 1 Q8 4 5 2 L5 14 Q0 17 -5 14 L-5 2 Q-9 4 -15 1Z','#EBD8BC',st('#B38F66',2.2)),
'butter':lambda:r(-17,-13,34,26,'#FCE07A',4,'transform="rotate(-12)" '+st('#EBC04A',2)),
'bacon':lambda:p('M-22 0 q7 -9 14 0 t14 0 t14 0','none',st('#B9452F',12))+p('M-22 0 q7 -9 14 0 t14 0 t14 0','none',st('#F3C1A8',4)),
'corn':lambda:r(-6,-5,12,10,'#FBCF3F',4),
'sugar':lambda:''.join(c(x,y,2.5,'#FFF') for x,y in((-34,-20),(-12,-34),(14,-22),(34,-6),(-26,12),(4,6),(26,26),(-8,32),(-40,34))),
'garlic':lambda:p('M0 -10 Q12 -2 8 8 Q0 13 -8 8 Q-12 -2 0 -10Z','#FFF7DF',st('#DDBE7D',2)),
'cabbage':lambda:p('M-17 6 Q-12 -14 5 -12 Q20 -9 15 6 Q0 15 -17 6Z','#CFE3A1')+p('M-10 5 Q0 -5 11 -3','none',st('#F3F8DC',3)),
'smalljeon':lambda:c(0,0,31,'#F2C661',st('#C98E32',3.5))+c(-9,-8,4,'#D9AE8B')+c(9,5,5,'#FBE7A8')+c(-5,12,3,'#69A05A')+c(12,-11,3,'#F08A33'),
'bigjeon':lambda:c(0,0,92,'#F0C562',st('#C08328',6)),
'cucumber':lambda:c(0,0,12,'#E4F2C5',st('#5C9E50',4)),
'cucumberred':lambda:c(0,0,14,'#DDE9B0',st('#4F8F45',4))+p('M-7 -3 Q0 5 8 -1','none',st('#D2492F',4)),
'shrimp':lambda:p('M13 9 A14 14 0 1 1 9 -12','none',st('#F08C6C',10))+p('M13 9 l7 5','none',st('#D8603F',5))+p('M-8 -9 l5 6 M-13 1 l8 1 M-7 11 l5 -6','none',st('#FBD0BD',2)),
'squid':lambda:c(0,0,12,'#FBE5DB',st('#D3683F',6)),
'ricecake':lambda:r(-24,-9,48,18,'#F7D9C6',9,st('#D9714B',3)),
'spinach':lambda:p('M0 17 Q-16 2 -9 -11 Q0 -21 9 -11 Q16 2 0 17Z','#3F8B47')+p('M0 14 V-9','none',st('#8CC183',2)),
'tomato':lambda:p('M-19 -6 Q0 -16 19 -6 Q14 16 0 17 Q-14 16 -19 -6Z','#E4513A')+el(-5,3,4,5,'#F59A7E')+el(6,3,4,5,'#F59A7E'),
'eggplant':lambda:p('M-20 7 Q-16 -13 2 -13 Q20 -11 20 5 Q2 14 -20 7Z','#EADFC2',st('#5C3B77',4.5)),
'eggroll':lambda:r(-19,-31,38,62,'#F8CB50',15,st('#DFA32C',3))+p('M-8 -14 Q8 -16 8 0 Q8 14 -4 12 Q-9 6 -2 1','none',st('#E2A737',3))+c(-6,20,2.5,'#F08A33')+c(8,-20,2.5,'#69A05A'),
'softtofu':lambda:p('M-26 4 Q-26 -20 -2 -19 Q26 -21 25 2 Q22 20 0 18 Q-22 20 -26 4Z','#FFFAEE',st('#EBDDC4',2)),
'seaweedleaf':lambda:p('M-26 5 Q-14 -17 0 -4 Q12 -18 26 -3 Q14 15 0 7 Q-14 18 -26 5Z','#2E5A41')+p('M-16 2 Q0 -2 17 -2','none',st('#5C8A68',2)),
'crabstick':lambda:r(-26,-9,52,18,'#FBF4EC',7)+r(-26,-9,52,9,'#E0573E',6),
'broccoli':lambda:p('M-4 4 L-6 18 H6 L4 4Z','#A9CC79')+c(-9,0,10,'#4C9348')+c(9,0,10,'#4C9348')+c(0,-9,11,'#5CA655'),
'nugget':lambda:p('M-17 5 Q-20 -13 -2 -14 Q18 -15 18 1 Q15 15 0 13 Q-14 15 -17 5Z','#DE9A3E',st('#A9681E',2.5))+c(-5,-4,2,'#F3C67C')+c(6,3,2,'#F3C67C'),
'cutlet':lambda:p('M-62 6 Q-64 -34 -14 -36 Q50 -40 60 -6 Q62 32 6 34 Q-56 38 -62 6Z','#D88F36',st('#9C5E1B',4))+p('M-34 -33 L-38 32 M-8 -36 L-10 35 M20 -36 L20 33 M44 -26 L46 23','none',st('#9C5E1B',3.5)),
'omelet':lambda:p('M-92 10 Q-84 -50 0 -52 Q84 -50 92 10 Q60 48 0 48 Q-60 48 -92 10Z','#F9CC4C',st('#E0A32C',4))+p('M-58 -12 Q-10 -36 48 -20','none',st('#FCE397',7)),
'riceball':lambda:p('M0 -34 Q9 -34 33 14 Q38 27 24 28 H-24 Q-38 27 -33 14 Q-9 -34 0 -34Z','#FFFDF5',st('#DED6C0',3))+r(-13,4,26,24,'#2F4238',2),
'pizza':lambda:c(0,0,96,'#E8B668',st('#BD8236',6))+c(0,0,82,'#D8553A')+p('M-70 -8 Q-60 -62 -6 -66 Q58 -66 68 -10 Q74 40 22 64 Q-50 72 -70 -8Z','#FACF5C')+''.join(c(x,y,13,'#E98C80',st('#C7604F',2.5)) for x,y in((-32,-26),(18,-36),(38,14),(-8,18),(-42,28)))+''.join(c(x,y,5,'none',st('#4E9A50',4)) for x,y in((-4,-46),(46,-20),(14,44),(-20,-4),(16,-6))),
}
BIG={'bigjeon','mayo','ketchup','ramen','udon','cheesemelt','tuna','eggmelt','omelet','pizza','cutlet','sugar'}
SOUP={'soupred':('#D9593A','#E87B57'),'soupclear':('#EBD9A3','#F5E9C4'),'soupbrown':('#B98544','#CFA062'),'soupgreen':('#C5CB97','#DCE0B8'),
'redsauce':('#C7432C','#DB6243'),'soysauce':('#8A5630','#A67245'),'currycream':('#E3AE4A','#F0C973'),'cream':('#F7ECCB','#FFF8E3'),
'custard':('#F9D466','#FCE59A'),'porridge':('#F8F1DD','#FFFBF0'),'tomatosauce':('#D2492F','#E46B4E'),'green':('#BFD98D','#D6E9AF')}
FLECK={'rice':('#FFFDF5','#E9E3D0'),'friedrice':('#F6DDA0','#E2BD69'),'kfried':('#E78B55','#C9602F')}
BG={'밥':'#F6E7C9','면':'#F7DDD0','국찌개':'#DDE8E4','반찬':'#DFEBD5','안주':'#E8DFF0','간식':'#FBE6D8'}

def noodles(col,dark,rn):
    s=''
    for i in range(15):
        a=rn.uniform(0,360);R=rn.uniform(18,82)
        s+=f'<ellipse rx="{R:.0f}" ry="{R*rn.uniform(.55,.9):.0f}" transform="rotate({a:.0f})" fill="none" {st(col if i%3 else dark,5)}/>'
    return s

def dish(slug,spec,cat,bare=False):
    v,base,tops=spec.split(':')
    rn=random.Random(int(hashlib.md5(slug.encode()).hexdigest()[:8],16))
    o='' if bare else r(0,0,400,300,BG[cat])
    R=88
    g=''
    if v=='pan':
        g+=r(118,-13,90,26,'#4A4F4C',12)+c(0,4,122,'#000','opacity=".08"')+c(0,0,120,'#5A605C')+c(0,0,107,'#3C423F');R=98;inner=104
    elif v=='pot':
        g+=r(-146,-20,40,40,'#A9543C',14)+r(106,-20,40,40,'#A9543C',14)+c(0,4,122,'#000','opacity=".08"')+c(0,0,120,'#C56A4D')+c(0,0,106,'#8E4430');inner=102
    elif v=='plate':
        g+=c(0,5,128,'#000','opacity=".07"')+c(0,0,126,'#FFFFFF')+c(0,0,102,'#EFF0E8');R=82;inner=94
    elif v=='bowl':
        g+=c(0,5,122,'#000','opacity=".08"')+c(0,0,120,'#5E8367')+c(0,0,108,'#F9F8F2');inner=102
    else:
        g+=r(-150,-112,300,228,'#000',22,'opacity=".07"')+r(-150,-116,300,228,'#D9AE78',22)+p('M-130 -60 H130 M-130 0 H130 M-130 60 H130','none',st('#CB9C63',2));R=96;inner=0
    if base in SOUP:
        a,b=SOUP[base];g+=c(0,0,inner or 90,a)+p(f'M-70 -44 Q-30 -84 26 -78','none',st(b,9))
    elif base in FLECK:
        a,b=FLECK[base];Q=88 if v!='pan' else 96
        g+=c(0,0,Q,a)
        for _ in range(110):
            t=rn.uniform(0,6.28);q=Q*math.sqrt(rn.random())*.94
            g+=f'<ellipse cx="{q*math.cos(t):.0f}" cy="{q*math.sin(t):.0f}" rx="5.5" ry="3" transform="rotate({rn.randint(0,180)} {q*math.cos(t):.0f} {q*math.sin(t):.0f})" fill="{b}"/>'
    elif base=='ricecurry':
        g+=c(0,0,92,'#D9952F')+p('M-88 -26 Q-60 -92 6 -92 Q-14 -30 -34 86 Q-94 50 -88 -26Z','#FFFDF5')+''.join(el(rn.randint(-70,-34),rn.randint(-60,50),5,3,'#E9E3D0') for _ in range(26))
    elif base in('creampasta','oilpasta','redpasta','rednoodle','soynoodle','clearnoodle'):
        if base=='clearnoodle': g+=c(0,0,102,'#EBD9A3')
        cols={'creampasta':('#F3DC9C','#DDBB69'),'oilpasta':('#F5D477','#DDB44B'),'redpasta':('#EE9A55','#D2572F'),'rednoodle':('#E8764A','#C2442A'),'soynoodle':('#D9AC6C','#B4803F'),'clearnoodle':('#FFF9E8','#E8DABB')}[base]
        g+=noodles(*cols,rn)
    elif base=='toast':
        g+=''.join(f'<g transform="translate({x} {y}) rotate({a})">'+p('M-66 -44 Q-74 -72 -44 -72 H44 Q74 -72 66 -44 V62 Q66 72 56 72 H-56 Q-66 72 -66 62Z','#C98C45')+p('M-57 -42 Q-62 -63 -42 -63 H42 Q62 -63 57 -42 V56 Q57 63 50 63 H-50 Q-57 63 -57 56Z','#F6D9A2')+'</g>' for x,y,a in((-26,-8,-10),(24,6,7)))
    elif base=='sandwich':
        g+=''.join(f'<g transform="translate({x} {y}) rotate({a})">'+p('M-74 40 L0 -46 L74 40Z','#C98C45',st('#C98C45',12))+p('M-66 36 L0 -40 L66 36Z','#F8E2B8')+'</g>' for x,y,a in((-58,14,-8),(60,18,8)))
    elif base=='box':
        g+=r(-122,-84,244,168,'#5E8367',22)+r(-110,-72,220,144,'#F6DDA0',14)+''.join(el(rn.randint(-100,100),rn.randint(-62,62),5.5,3,'#E2BD69') for _ in range(90))
    placed=[]
    for t in [x for x in tops.split(',') if x]:
        n,_,k=t.partition('*');k=int(k or 1)
        if v=='plate' and base=='none' and k>8: k=int(k*1.45)
        if n=='eggribbon':
            for i in range(11):
                a=rn.uniform(0,6.28);q=rn.uniform(8,74)
                g+=f'<g transform="translate({q*math.cos(a):.0f} {q*math.sin(a):.0f}) rotate({rn.randint(0,180)})">'+p('M-24 0 Q-10 -13 2 0 T26 -2','none',st('#FBE08A' if i%3 else '#FFF6D9',7))+'</g>'
            continue
        if n in BIG or (k==1 and n in('egg','yolk','cheese','butter','ham')):
            x,y=(0,0)
            if n in('egg','butter'): x,y=(14,-10)
            if n=='tuna' and base in('rice',): x,y=(0,2)
            g+=f'<g transform="translate({x} {y})">'+P[n]()+'</g>'
            if n in('egg','yolk','cheese'): placed.append((x,y,34))
            continue
        small=n in('sesame','corn','onion','chili','carrot','tofubit','garlic')
        ring=n in('dumpling','mandujeon','smalljeon','riceball','eggroll','tofusteak','crabstick') 
        if ring:
            for i in range(k):
                if n=='eggroll': x,y,a=(i-(k-1)/2)*27,((i%2)*6-3),8
                elif n=='tofusteak': x,y,a=[(-36,-34),(38,-6),(-32,40)][i%3]+(-8,)
                elif n=='riceball': x,y,a=[(-62,18),(62,18),(0,-34)][i%3]+(0,)
                elif n=='crabstick': x,y,a=(-30 if i%2 else 30),(i//2-1.5)*28,rn.randint(-6,6)
                else:
                    q=0 if (i==k-1 and k>4) else 56;t2=6.283*i/max(1,k-1 if k>4 else k)-1.57
                    x,y,a=q*math.cos(t2),q*math.sin(t2),rn.randint(-14,14)
                g+=f'<g transform="translate({x:.0f} {y:.0f}) rotate({a})">'+P[n]()+'</g>'
            continue
        need=9 if small else (17 if k>9 else 22)
        lim=R-(6 if small else 16)
        for i in range(k):
            best=None
            for _ in range(60):
                t2=rn.uniform(0,6.283);q=lim*math.sqrt(rn.random());x,y=q*math.cos(t2),q*math.sin(t2)
                m=min([math.hypot(x-a,y-b)-d-need for a,b,d in placed] or [99])
                if best is None or m>best[0]: best=(m,x,y)
                if m>0: break
            _,x,y=best;placed.append((x,y,need*.8))
            g+=f'<g transform="translate({x:.0f} {y:.0f}) rotate({rn.randint(-40,40) if n!="broccoli" else 0})">'+P[n]()+'</g>'
    return o+f'<g transform="translate({184 if v=="pan" else 200} 150)">{g}</g>'

# ── 재료 아이콘(32×32) ─────────────────────────────
def bottle(col,cap,lab='#FFF6DD'): return r(13,3,6,5,cap,1)+p('M12 8h8v3q4 2 4 6v10q0 2-2 2H10q-2 0-2-2V17q0-4 4-6Z',col)+r(10,18,12,7,lab,1)
def tub(col,lid): return p('M6 12h20l-2 15q0 2-2 2H10q-2 0-2-2Z',col)+r(4,8,24,5,lid,2)+r(11,17,10,6,'#FFF6DD',1)
def bag(col,mark): return p('M8 5h16l1 4-1 18q0 2-2 2H10q-2 0-2-2L7 9Z',col)+p('M8 9h16','none',st('#fff',1.5))+mark
def can(col,mark): return r(6,8,20,19,col,3)+el(16,8,10,3.4,'#D5D9D6')+el(16,8,7,2,'#B9C0BC')+mark
def sprig(s): return s
ICON={
'감자':p('M5 18Q4 8 14 7q12-2 13 9 0 10-11 10Q6 27 5 18Z','#D9B06A')+c(12,14,1.2,'#A87F3E')+c(20,17,1.2,'#A87F3E')+c(14,21,1.2,'#A87F3E'),
'당근':p('M10 11q6-4 11 1Q20 24 9 30 5 22 10 11Z','#F08A33','transform="rotate(20 16 18)"')+p('M19 9Q18 3 22 2M20 9q4-5 7-4M19 9q-4-4-7-3','none',st('#4E9A50',2.6)),
'대파':p('M13 30V16h5v14Z','#F6F6E6')+p('M13 17Q12 8 7 3M15.500 17V2M18 17Q19 8 25 4','none',st('#4E9A50',4))+p('M13 30l-1 1M16 30v2M18 30l1 1','none',st('#C9C7A8',1.3)),
'무':p('M8 12q8-6 16 0 1 9-8 18-9-9-8-18Z','#FBFBF2',st('#D5D8C2',1.5))+p('M8 13q8-7 16 0l-1 3q-7-3-14 0Z','#B8D58A')+p('M16 9V2M15 9Q11 6 10 2M17 9q4-3 5-7','none',st('#4E9A50',2.6)),
'부추':p('M10 30Q9 14 5 4M13 30Q13 12 11 2M16 30V2M19 30q0-18 2-28M22 30q1-16 5-26','none',st('#3F8A47',2.6))+r(8,20,16,4,'#E1795F',2),
'시금치':p('M16 30V16','none',st('#D77A8A',3))+p('M16 21Q3 20 5 8q10 0 11 13ZM16 21q13-1 11-13-10 0-11 13ZM16 18Q9 9 16 2q7 7 0 16Z','#3F8B47'),
'애호박':p('M5 24Q3 18 10 14L22 6q5-2 6 3 0 4-5 8L13 25q-6 4-8-1Z','#8FBE57')+p('M10 20L23 10','none',st('#C7E08F',2))+r(24,4,5,4,'#5E7F37',1.5,'transform="rotate(35 26 6)"'),
'양배추':c(16,17,12,'#B9D98A')+p('M16 5v24M16 14Q9 12 6 14M16 14q7-2 10 0M16 21q-6-2-9 0M16 21q6-2 9 0','none',st('#EDF6D3',2)),
'양파':p('M16 6q3 3 6 5 6 4 5 9-2 8-11 8T5 20q-1-5 5-9 3-2 6-5Z','#D99A4E')+p('M16 7Q9 16 13 27M16 7q7 9 3 20','none',st('#B87832',1.5))+p('M16 7l-2-4M16 7l2-4','none',st('#B87832',1.6)),
'오이':p('M4 25Q3 21 8 18L22 6q4-3 6 0t-1 6L14 24q-6 5-10 1Z','#5C9E50')+c(12,20,1,'#BFE0A0')+c(17,15,1,'#BFE0A0')+c(22,11,1,'#BFE0A0'),
'청양고추':p('M9 9q5-2 7 2 2 9 11 14-12 4-17-5-3-6-1-11Z','#3E8A43')+p('M11 9Q9 5 11 2','none',st('#7DA24A',2.8)),
'콩나물':p('M7 28Q9 16 14 10M15 29q-1-9 6-15M23 29q-2-7 3-11','none',st('#F0E6C4',3))+el(15,8,5,3.6,'#F2D04F','transform="rotate(-30 15 8)"')+el(23,12,4.500,3.3,'#F2D04F','transform="rotate(-30 23 12)"')+el(27,17,3.500,2.6,'#F2D04F'),
'숙주':p('M6 28Q9 17 13 11M13 29q0-10 7-16M22 29q-2-8 3-13','none',st('#E9E3CB',3.4))+el(14,9,3.6,2.6,'#9BB85A')+el(21,12,3.4,2.4,'#9BB85A')+el(26,15,3,2.2,'#9BB85A'),
'가지':p('M5 23Q4 16 12 12L20 6l5 5-6 10q-4 8-10 7-4-1-4-5Z','#5C3B77')+p('M19 5l3-3 6 6-3 4q-5-1-6-7Z','#6E9A48')+p('M10 21q4-1 7-6','none',st('#9477AE',2)),
'토마토':c(16,18,11.5,'#E4513A')+p('M16 9l-6-3 3 5-5 2 7 0 1 4 1-4 7 0-5-2 3-5Z','#4E9A50')+el(11,17,2,3,'#F59A7E'),
'김치':p('M5 14h22q0 13-11 13T5 14Z','#8A5A3A')+p('M6 14q2-7 7-5 3-4 7 0 5-1 6 5Z','#D2492F')+p('M10 12q3-2 5 0M18 12q3-2 5 0','none',st('#F2B79C',1.8)),
'피망':p('M7 13q3-5 9-3 6-2 9 3 2 6-3 14-3 3-6 0-3 3-6 0-5-8-3-14Z','#4E9A50')+p('M16 10V4q0-2 3-2','none',st('#6E7F37',2.8))+p('M11 14q-1 5 1 9','none',st('#9BCB8C',2)),
'브로콜리':p('M13 17l-1 12h8l-1-12Z','#A9CC79')+c(9,14,6,'#4C9348')+c(23,14,6,'#4C9348')+c(16,9,7,'#5CA655')+c(16,16,6,'#4C9348'),
'고구마':p('M3 20Q6 10 17 9q9 0 12 5-4 10-14 11Q6 26 3 20Z','#A24C62')+p('M10 18h3M18 14h4M17 20h3','none',st('#7A3449',1.6)),
'단무지':c(16,16,12,'#FBD94B',st('#E0B520',2))+c(16,16,6,'none',st('#FCE98F',2)),
'돼지고기':p('M4 15Q5 6 16 6q12 0 12 9 0 11-12 11Q3 26 4 15Z','#F1A19A')+p('M7 15q9-6 18 0M8 20q8-4 15 0','none',st('#FCE4DF',2.8)),
'소고기':p('M4 15Q5 6 16 6q12 0 12 9 0 11-12 11Q3 26 4 15Z','#C2453B')+c(20,13,4,'#FBE9DF')+c(20,13,1.8,'#C2453B')+p('M8 19q5-3 9 1','none',st('#F0B9A8',2.2)),
'닭고기':p('M20 4q9 1 8 10-1 8-9 8l-5 2-5-5 2-5q1-9 9-10Z','#E3A565')+p('M12 21l-5 5','none',st('#FBF3E2',4))+c(6,25,2.6,'#FBF3E2')+c(8,28,2.6,'#FBF3E2'),
'베이컨':p('M4 11q4-5 8 0t8 0 8 0v5q-4 5-8 0t-8 0-8 0Z','#C24B37')+p('M4 13.5q4-5 8 0t8 0 8 0','none',st('#F5CDB8',2))+p('M4 21q4-5 8 0t8 0 8 0v4q-4 5-8 0t-8 0-8 0Z','#C24B37'),
'소시지':p('M6 21Q4 15 10 12L20 7q6-2 7 3 1 4-4 7l-9 6q-6 3-8-2Z','#D9694D')+p('M12 15l3 4M17 12l3 4','none',st('#A94732',2)),
'스팸':can('#2F5D8C',r(9,13,14,9,'#FBD24B',1)+r(11,15,10,5,'#EE9C90',1)),
'햄':c(16,16,12,'#F2A9A0',st('#D67C72',2.4))+c(12,12,2,'#FBD6D0')+c(20,18,2.6,'#FBD6D0'),
'냉동돈까스':p('M4 16Q4 7 15 7q13-1 13 9 0 9-12 9T4 16Z','#D88F36',st('#9C5E1B',2))+p('M11 8l-1 16M17 7v18M23 9v14','none',st('#9C5E1B',1.6)),
'치킨너겟':p('M4 13q0-7 8-7t7 7q-1 6-8 6t-7-6Z','#DE9A3E',st('#A9681E',1.8))+p('M13 21q0-7 8-7t7 7q-1 6-8 6t-7-6Z','#E8AA52',st('#A9681E',1.8)),
'만두':p('M3 21Q4 8 16 8t13 13q-13 7-26 0Z','#F6EBD2',st('#CDB27A',1.8))+p('M9 12l2 5M14 9l1 6M19 9l-1 6M23 12l-2 5','none',st('#CDB27A',1.6)),
'새우':p('M23 23A10 10 0 1 1 20 7','none',st('#F08C6C',7))+p('M23 23l5 3M23 23l4-2','none',st('#D8603F',2.6))+p('M8 9l4 4M6 17h5M9 24l4-4','none',st('#FBD0BD',1.6)),
'어묵':p('M4 25L16 6l12 19Z','#E9C58C',st('#C99650',2.6))+p('M12 19h8','none',st('#C99650',1.8)),
'오징어':p('M16 2l7 8v9H9v-9Z','#F3B9A2')+p('M10 19v8M14 19v10M18 19v10M22 19v8','none',st('#E59A80',2.8))+c(13,15,1.2,'#5B3A30')+c(19,15,1.2,'#5B3A30'),
'참치캔':can('#3C7FA6',p('M10 18q5-5 10 0-5 5-10 0Zm10 0l3-3v6Z','#fff')),
'맛살':r(4,8,24,7,'#FBF4EC',3)+r(4,8,24,3.500,'#E0573E',2)+r(4,18,24,7,'#FBF4EC',3)+r(4,18,24,3.500,'#E0573E',2),
'새우젓':tub('#F3D6C8','#D77A62'),'다시마':p('M8 3h15l-2 7 3 6-3 6 2 7H8l2-7-3-6 3-6Z','#35513F')+p('M15 5v22','none',st('#5C8A68',2)),
'진미채':p('M5 10q10-6 22 1M5 16q12-6 22 1M5 22q10-6 22 1M8 27q8-5 17 0','none',st('#E9B57A',3)),
'미역':p('M9 30Q5 20 10 14T10 2M17 30q-4-9 1-15T17 2M25 30q-4-10 0-15T24 3','none',st('#2E5A41',4.4)),
'계란':p('M16 4q9 6 9 15 0 9-9 9t-9-9Q7 10 16 4Z','#F3D3A8',st('#D8AE78',1.4))+el(12.500,14,2,3.4,'#FBE8CE'),
'우유':p('M9 12l3-6h8l3 6v16q0 1-1 1H10q-1 0-1-1Z','#FFFFFF',st('#BFD0DA',1.5))+r(9,16,14,7,'#6F97B8')+r(12,3,8,3.500,'#6F97B8',1),
'치즈':p('M3 20L20 7q8 2 9 11v9H3Z','#F9C846')+p('M3 20h26','none',st('#E5A92B',1.6))+c(11,24,2,'#E5A92B')+c(21,23,2.500,'#E5A92B')+c(20,14,2,'#E5A92B'),
'버터':p('M4 14l6-5h18v10l-5 6H4Z','#FCE07A')+p('M4 14h19l5-5M23 14v11','none',st('#E2B73E',1.6)),
'라면':r(5,6,22,20,'#F3CB6B',4)+''.join(p(f'M7 {y}q2.500-4 5 0t5 0 5 0 3 0','none',st('#D39B33',1.6)) for y in(11,16,21)),
'밥':p('M4 15h24q0 13-12 13T4 15Z','#5E8367')+p('M6 15q0-8 10-8t10 8Z','#FFFDF5',st('#DDD6C3',1.2))+el(12,12,1.500,.9,'#E3DCC7')+el(19,11,1.500,.9,'#E3DCC7'),
'쌀':bag('#EDE4CC',c(16,19,5,'#C9975B')+el(16,19,1.500,3,'#FFFDF5')),
'소면':r(9,3,3,26,'#F6E7BE')+r(12.500,3,3,26,'#EEDAA3')+r(16,3,3,26,'#F6E7BE')+r(19.500,3,3,26,'#EEDAA3')+r(7,13,18,6,'#6F97B8',1),
'식빵':p('M6 13Q3 5 11 5h10q8 0 5 8v13q0 2-2 2H8q-2 0-2-2Z','#C98C45')+p('M8.500 13Q6 7.500 12 7.500h8q6 0 3.500 5.500v12.500h-15Z','#F6D9A2'),
'우동면':p('M5 10q5-5 11 0t11 0M5 16q5-5 11 0t11 0M5 22q5-5 11 0t11 0','none',st('#EADCB8',4.6)),
'떡':r(3,8,26,7,'#FBF6EA',3.500,st('#D9CDAF',1.4))+r(3,18,26,7,'#FBF6EA',3.500,st('#D9CDAF',1.4)),
'파스타면':p('M10 3l3 26M14 3l1 26M18 3l-1 26M22 3l-3 26','none',st('#EFC24F',2.4))+r(9,14,14,5,'#CE3F2B',2),
'또띠아':c(16,16,13,'#EFD3A0',st('#C99C58',2))+c(11,12,2,'#D9B06A')+c(20,18,2.500,'#D9B06A')+c(14,22,1.600,'#D9B06A'),
'두부':p('M4 13l7-6h17v12l-6 7H4Z','#FBF3DF',st('#D8C69A',1.6))+p('M4 13h18l6-6M22 13v13','none',st('#D8C69A',1.6)),
'순두부':r(6,4,20,24,'#F4F0E4',9,st('#CFC4A3',1.6))+r(9,12,14,8,'#D2492F',2),
'버섯':p('M3 16Q4 5 16 5t13 11q-6 3-13 3T3 16Z','#B98A5E')+p('M12 18h8l1 9q-5 3-10 0Z','#F3E6CF')+c(11,11,1.800,'#E3C6A0')+c(19,10,2.200,'#E3C6A0'),
'옥수수캔':can('#4E9A50',c(12,17,2,'#FBCF3F')+c(16,16,2,'#FBCF3F')+c(20,17,2,'#FBCF3F')+c(14,21,2,'#FBCF3F')+c(18,21,2,'#FBCF3F')),
'김':r(5,6,22,20,'#2F4238',2)+p('M8 11h16M8 16h16M8 21h16','none',st('#48604F',1.4)),
'간장':bottle('#4B2F22','#C24B37'),'고추장':tub('#B8322A','#8A231D'),'된장':tub('#A8743A','#7A5226'),'고춧가루':bag('#CE3F2B',el(16,19,5,4,'#F6D7C2')),
'마늘':p('M16 4q2 5 7 9 5 5 2 11-3 5-9 5t-9-5q-3-6 2-11 5-4 7-9Z','#FBF6EA',st('#CDBE9C',1.6))+p('M16 11q-5 7-3 17M16 11q5 7 3 17','none',st('#DCCFB2',1.5)),
'마요네즈':bottle('#FBF0C9','#D9A441','#6F97B8'),'케찹':bottle('#D2492F','#FFFFFF'),'토마토소스':tub('#D2492F','#6E9A48'),'돈까스소스':bottle('#6B4427','#E1795F'),'굴소스':bottle('#3B2A22','#D9A441'),
'부침가루':bag('#F1E6CB',c(16,19,4.500,'#D9A441')),'카레가루':bag('#E0A032',c(16,19,4.500,'#8A5630')),'설탕':bag('#FFFFFF" stroke="#C9D3D8',r(12,16,8,6,'#6F97B8',1)),
'소금':p('M10 10h12l2 17q0 2-2 2H10q-2 0-2-2Z','#E9EFF2',st('#B8C6CE',1.4))+r(9,4,14,7,'#8FA5B2',3)+c(13,7.500,.9,'#fff')+c(16,7.500,.9,'#fff')+c(19,7.500,.9,'#fff'),
'식초':bottle('#CFE0B4','#4E9A50'),'식용유':bottle('#F6D257','#5E8367'),'참기름':bottle('#8A4B22','#D9A441'),
}
