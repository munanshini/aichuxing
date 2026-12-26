"""画物品图：先画厚度，再按材质吸收算出安检 X 光的颜色。每样出三张：带上的、还没带的、必带还没带的。

    pip install skia-python numpy opencv-python pillow
    python3 source/tools/items.py                 # 列出所有物品
    python3 source/tools/items.py umbrella towel  # 重画这几样，写进 s/，大小记进 00-data.js
    python3 source/tools/items.py --all

加一样新东西：在下面的 ITEMS 里照着写一条，画出来以后，到 js/02-trip.js 的 CAT 里起名字、分类，
要默认放进箱子的，再到 00-data.js 的 POS 里给它一个位置。
"""
import skia,numpy as np,cv2,sys,math,os,io
import _data
from PIL import Image
S=3;OUT=os.path.join(_data.ROOT,'s')
MU={'C':(.371,.213,.028),'O':(.03,.337,1.041),'P':(.754,.175,.243),'M':(1.293,.674,.04),'D':(2.14,1.63,.84)}
rng=np.random.default_rng(7)
def mask(svg,w,h):
    s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="#fff" stroke-linecap="round" stroke-linejoin="round">{svg}</svg>'
    d=skia.SVGDOM.MakeFromStream(skia.MemoryStream.MakeCopy(s.encode()));sf=skia.Surface(int(w*S),int(h*S));c=sf.getCanvas();c.scale(S,S);d.render(c)
    return sf.toarray()[...,3].astype(np.float32)/255
def smooth(h,w,sig):
    n=rng.standard_normal((h,w)).astype(np.float32);n=cv2.GaussianBlur(n,(0,0),sig);return n/(n.std()+1e-6)
# 图层：材质, 模式, 厚度, SVG, 参数
def flat(m,c,s,**k):return(m,'flat',c,s,k)
def rnd(m,c,s,r=8,**k):return(m,'round',c,s,{'r':r,**k})
def shell(m,c,s,e=1,w=2.2,**k):return(m,'shell',c,s,{'e':e,'w':w,**k})
def cloth(c,s,e=.5,w=2,m='C',**k):return(m,'cloth',c,s,{'e':e,'w':w,**k})
def ln(m,c,d,w=1,**k):return(m,'flat',c,f'<g fill="none" stroke="#fff" stroke-width="{w}">{d}</g>',k)
def p(d):return f'<path d="{d}"/>'
def r(x,y,w,h,q=3,t=''):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{q}" {t}/>'
def ci(x,y,q):return f'<circle cx="{x}" cy="{y}" r="{q}"/>'
def dots(a,q=1.4):return ''.join(ci(x,y,q) for x,y in a)
def thick(L,w,h):
    H,W=int(h*S),int(w*S);T=np.zeros((H,W,3),np.float32);U=np.zeros((H,W),np.float32)
    for m,mode,c,s,k in L:
        a=mask(s,w,h)
        if mode=='flat':t=a*c
        else:
            d=cv2.distanceTransform((a>.5).astype(np.uint8),cv2.DIST_L2,5)/S
            if mode=='round':q=np.clip(d/k['r'],0,1);t=a*c*np.sqrt(np.clip(1-(1-q)**2,.05,1))
            else:t=a*(c+k['e']*np.exp(-d/k['w']))
            if mode=='cloth':t=t*(1+.13*smooth(H,W,5*S)+.05*smooth(H,W,1.1*S))
        t=np.maximum(t,0)
        T+=t[...,None]*np.array(MU[m],np.float32)
        if not k.get('ghost'):U=np.maximum(U,a)
    return T,U
def finish(T):
    H,W=T.shape[:2];T=cv2.GaussianBlur(T,(0,0),.55*S/3+.35);T=np.maximum(T+.22*(T-cv2.GaussianBlur(T,(0,0),2.6*S)),0)
    T=T*(1+.035*smooth(H,W,.8))[...,None];return np.exp(-np.maximum(T,0))
def rgba(I):
    a=1-I.min(-1);a2=np.maximum(a,1e-4)[...,None];c=np.clip((I-(1-a2))/a2,0,1);return (np.dstack([c,a])*255+.5).astype(np.uint8)
def ghost(I,U,ink=(92,122,162),wash=(0,101,245,10),col=(.36,.48,.64),lw=1.35):
    H,W=U.shape;g=1-(I@np.array([.3,.59,.11],np.float32));m=(cv2.dilate(U,np.ones((3,3)))>.35).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(4*S+1,4*S+1)))
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);sf=skia.Surface(W,H);c=sf.getCanvas()
    for q in cs:
        q=q[:,0].astype(np.float32)
        if len(q)<20*S:continue
        n=len(q);z=5;q=np.stack([np.convolve(np.r_[q[-z:,i],q[:,i],q[:z,i]],np.ones(2*z+1)/(2*z+1),'same')[z:-z] for i in(0,1)],1)
        pa=skia.Path();pa.moveTo(*map(float,q[0]));[pa.lineTo(*map(float,v)) for v in q[1::2]];pa.close()
        c.drawPath(pa,skia.Paint(Color=skia.Color(*wash),AntiAlias=True))
        c.drawPath(pa,skia.Paint(Color=skia.Color(*ink,255),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=lw*S,PathEffect=skia.DashPathEffect.Make([4.2*S,3.4*S],0),StrokeCap=skia.Paint.kRound_Cap))
    o=sf.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32)/255  # 直通 alpha
    ga=np.clip(g*.34,0,.24);col=np.array(col,np.float32);oa=o[...,3];A=oa+ga*(1-oa);C=(o[...,:3]*oa[...,None]+col*(ga*(1-oa))[...,None])/np.maximum(A,1e-4)[...,None]
    return (np.dstack([np.clip(C,0,1),A])*255+.5).astype(np.uint8)
ITEMS={}
PAD=4
def item(n,w,h,*L):
    q=0 if n in('case','pack') else PAD;ITEMS[n]=(w+2*q,h+2*q,[(m,mode,c,f'<g transform="translate({q} {q})">{s}</g>',k) for m,mode,c,s,k in L])
# ---------- 衣服 ----------
def folded(x,y,w,h,q=7):return p(f'M{x+q} {y+3}Q{x} {y+2} {x} {y+q+3}L{x+1} {y+h-q}Q{x+1} {y+h} {x+q} {y+h}L{x+w-q} {y+h}Q{x+w} {y+h} {x+w-1} {y+h-q}L{x+w} {y+q+3}Q{x+w} {y+2} {x+w-q} {y+3}Z')
item('shirt',100,104,*[cloth(.55,folded(3+i*3,12-i*3+3,86,86-i),e=.55) for i in range(4)],
 cloth(.9,p('M30 6L50 20L43 32L24 14Z')+p('M72 6L52 20L59 32L78 14Z'),e=.8,w=1.5),shell('C',.4,p('M32 7Q51 0 70 7L52 20Z'),e=.6),ln('C',1.2,'<path d="M51 22V98"/><path d="M57 24V98"/>',1),
 rnd('M',1.7,dots([(54,34),(54,49),(54,64),(54,79)],2.1),r=2),ln('C',.9,'<path d="M12 30Q22 58 14 94M90 26Q82 56 90 92M22 40Q28 70 24 96"/>',1.4),shell('C',.5,r(62,40,18,20,2),e=.7,w=1.2))
item('knit',98,76,cloth(1.15,folded(3,5,92,68,9),e=.7),cloth(.8,p('M12 12L38 70H8Z')+p('M86 12L60 70H90Z'),e=.5),shell('C',.9,p('M33 6Q49 24 65 6L71 9Q49 36 27 9Z'),e=.8,w=1.4),
 ln('C',.8,''.join(f'<path d="M{8+i*4.1} 64V72"/>' for i in range(21)),1.1),ln('C',.55,''.join(f'<path d="M8 {22+i*5}Q49 {28+i*5} 90 {22+i*5}"/>' for i in range(8)),.8))
item('cardigan',98,76,cloth(1.35,folded(3,5,92,68,9),e=.8),cloth(.7,p('M10 14L36 71H6Z')+p('M88 14L62 71H92Z'),e=.5),shell('C',1.1,p('M34 6L47 42V73H41V44L28 9ZM64 6L51 42V73H57V44L70 9Z'),e=.8,w=1.2),
 rnd('M',1.8,dots([(49,47),(49,56),(49,65)],2.4),r=2.2),ln('C',.6,''.join(f'<path d="M{8+i*5.4} 24V70"/>' for i in range(5))+''.join(f'<path d="M{68+i*5.4} 24V70"/>' for i in range(5)),1.6),ln('C',.9,'<path d="M8 66H40M58 66H90"/>',1.2))
item('blazer',98,122,cloth(1.5,p('M12 14Q30 2 49 5Q68 2 86 14Q95 20 94 40L92 116Q70 121 49 119Q28 121 6 116L4 40Q3 20 12 14Z'),e=.9,w=2.4),rnd('C',1.6,p('M9 16Q22 6 34 7L30 22Q18 22 7 32Z')+p('M89 16Q76 6 64 7L68 22Q80 22 91 32Z'),r=6),
 shell('C',1.1,p('M35 6L49 62L42 66L22 40L32 34L25 28Z')+p('M63 6L49 62L56 66L76 40L66 34L73 28Z'),e=.9,w=1.3),ln('C',1.3,'<path d="M49 62V118M14 44Q22 80 16 116M84 44Q76 80 82 116"/>',1.5),
 rnd('M',2,dots([(45,72),(45,88)],3)+dots([(13,98),(13,104),(13,110),(85,98),(85,104),(85,110)],1.5),r=2.4),shell('C',.7,r(18,80,22,20,2)+r(60,80,22,20,2),e=1,w=1.1),ln('C',1,'<path d="M62 52L78 50"/>',2.4))
item('skirt',74,100,cloth(1.1,p('M18 8H56L70 90Q37 100 4 90Z'),e=.7),cloth(1,r(16,5,42,9,2),e=.8,w=1.2),ln('C',.9,'<path d="M28 15L20 93M37 15V96M46 15L54 93"/>',1.5),ln('M',1.9,'<path d="M55 8L60 44" stroke-dasharray=".6 2.2"/>',2.6),rnd('M',2,ci(55,9,2.2),r=2),ln('C',.8,'<path d="M6 85Q37 95 68 85"/>',1.1))
item('trousers',72,122,cloth(1.25,p('M8 8H58Q66 60 64 114Q50 119 36 117Q22 119 10 114Q12 60 8 8Z'),e=.8),cloth(.9,p('M12 10H50Q58 60 56 112H22Q22 60 12 10Z'),e=.6),cloth(1,r(7,5,52,9,2),e=.8,w=1.2),ln('C',1.2,'<path d="M34 16Q38 70 38 116"/>',1.4),
 ln('M',1.9,'<path d="M20 14Q22 28 28 34" stroke-dasharray=".6 2.2"/>',2.6),rnd('M',2.1,ci(20,9.5,2.4)+r(46,7.5,6,4,1),r=2),ln('C',.9,'<path d="M48 16L56 34M10 106H64"/>',1.2))
def roll(x,y,q):
    pts=[];n=60
    for i in range(n):a=i/n*math.pi*6.2;k=1.5+(q-3.2)*i/n;pts.append(f'{x+math.cos(a)*k:.1f} {y+math.sin(a)*k:.1f}')
    return 'M'+'L'.join(pts)
RO=[(17,18),(49,17),(81,18),(17,52),(49,53),(81,52)]
item('under',98,72,*[cloth(.8,ci(x,y,15.5),e=.6,w=1.8,m='C' if i%2 else 'C') for i,(x,y) in enumerate(RO)],ln('C',1.5,''.join(f'<path d="{roll(x,y,15.5)}"/>' for x,y in RO),1.5))
item('scarf',74,50,cloth(.7,p('M4 10Q20 4 37 9T70 7L68 38Q52 44 36 39T5 41Z'),e=.5),cloth(.6,p('M10 6Q30 12 64 5L60 30Q36 34 13 28Z'),e=.5),ln('C',.9,'<path d="M8 18Q24 12 38 18T68 16M8 26Q24 20 38 26T68 24M8 34Q24 28 38 34T67 32"/>',1.2),ln('C',1.1,''.join(f'<path d="M{8+i*4.3} {41-(i%2)}V46"/>' for i in range(14)),1))
# ---------- 鞋 ----------
def shoe(x,y,f=1):return f'<g transform="translate({x} {y}) scale({f} 1)">%s</g>'
SO='M3 17Q2 5 16 4Q30 3 42 8Q58 2 72 4Q86 7 86 17Q86 28 72 30Q58 32 42 26Q30 31 16 30Q3 29 3 17Z'
def pair(d,a,b):return f'<g transform="translate({a[0]} {a[1]})">{d}</g><g transform="translate({b[0]} {b[1]}) scale(-1 1)">{d}</g>'
A,B=(4,3),(94,39)
item('sneaker',98,76,shell('P',.55,pair(p(SO),A,B),e=1.1,w=2.4),cloth(.8,pair(p('M8 17Q8 8 18 8Q30 7 42 12Q56 6 70 8Q80 10 80 17Q80 25 70 26Q56 28 42 22Q30 27 18 26Q8 26 8 17Z'),A,B),e=.6),
 rnd('P',1,pair(''.join(ci(12+i*7,11+(i%2)*12,2) for i in range(10)),A,B),r=2),ln('C',1.5,pair('<path d="M36 12L52 22M36 22L52 12M45 11L60 23M45 23L60 11"/>',A,B),1.7),rnd('M',1.8,pair(dots([(36,12),(36,22),(45,11),(45,23),(53,11),(53,23),(60,11),(60,23)],1.5),A,B),r=1.6),shell('C',.9,pair('<ellipse cx="21" cy="17" rx="11" ry="7"/>',A,B),e=.8,w=1.4))
SL='M3 16Q2 5 16 5Q30 5 42 9Q58 3 72 5Q87 8 87 16Q87 25 72 28Q58 30 42 24Q30 28 16 28Q3 28 3 16Z'
item('loafer',98,72,shell('C',1,pair(p(SL),(4,2),(94,38)),e=1.1,w=2.2),rnd('P',1.4,pair(r(5,8,19,17,6),(4,2),(94,38)),r=4),ln('M',1.5,pair('<path d="M22 16Q36 14 50 16"/>',(4,2),(94,38)),4.5),cloth(1,pair(p('M44 7Q50 16 44 26L56 27Q60 16 56 5Z'),(4,2),(94,38)),e=.8),rnd('M',2.2,pair(r(47,13,8,6,1.5),(4,2),(94,38)),r=1.6),rnd('M',1.6,pair(dots([(9,12),(9,21),(20,12),(20,21)],1.1),(4,2),(94,38)),r=1),shell('C',.6,pair('<ellipse cx="24" cy="16.500" rx="15" ry="7.500"/>',(4,2),(94,38)),e=.9,w=1.3))
# ---------- 小件 ----------
LENS='M6 14Q5 8 13 8H26Q32 8 32 15Q31 30 20 31Q8 31 6 14Z'
item('glasses',76,44,shell('M',.55,p(LENS)+f'<g transform="translate(76 0) scale(-1 1)">{p(LENS)}</g>',e=1.7,w=1.5),ln('M',1.4,'<path d="M32 13Q38 9 44 13"/>',3.2),ln('P',1.6,'<path d="M8 9Q40 40 66 38M68 9Q36 40 10 38"/>',2.6),rnd('D',1.3,r(4,6.5,5,5,1)+r(67,6.5,5,5,1),r=1.6))
item('sunscreen',42,78,shell('O',.5,p('M6 24Q6 18 12 18H30Q36 18 36 24V66Q36 74 28 74H14Q6 74 6 66Z'),e=.7,w=2),rnd('O',1.25,p('M8 34Q21 31 34 34V66Q34 72 28 72H14Q8 72 8 66Z'),r=9),shell('P',1.1,r(11,4,20,15,3),e=1,w=1.6),ln('P',1,''.join(f'<path d="M{14+i*3.5} 7V16"/>' for i in range(5)),1),ln('O',1.2,ci(21,52,8),1.4))
item('adapter',50,52,shell('P',.85,r(5,8,40,40,9),e=1.1,w=2.4),rnd('M',2.6,r(21.5,2,7,17,1.5)+r(10,28,14,6,1.5)+r(26,28,14,6,1.5),r=2.4),ln('M',1.5,'<path d="M12 38V44H22M38 38V44H28M25 20V26"/>',2.2),rnd('D',1.1,r(20,38,10,7,1.5),r=2),ln('P',.9,ci(25,28,17),1.2))
item('masks',76,52,shell('O',.55,r(4,5,44,42,5),e=.7,w=1.8),shell('P',1,r(13,12,26,14,4),e=1,w=1.4),ln('O',.7,'<path d="M8 34H44M8 38H44M8 42H44"/>',1),cloth(.8,r(34,13,38,30,5),e=.7,w=1.5),ln('C',1.1,'<path d="M37 22H69M37 28H69M37 34H69"/>',1.1),ln('M',2,'<path d="M42 16.500H64M43 19H65"/>',1.4),ln('C',1,'<path d="M35 18Q24 28 35 38"/>',1.3))
item('brush',50,100,rnd('P',1.3,p('M10 6Q10 3 14 3Q18 3 18 6L19 34Q21 60 18 92Q17 97 14 97Q11 97 10 92Q7 60 9 34Z'),r=4),ln('O',1.3,''.join(f'<path d="M4.500 {8+i*3.1}H10"/>' for i in range(8)),1.7),shell('O',.6,p('M27 18H45Q46 60 47 88H25Q26 60 27 18Z'),e=.6,w=1.6),rnd('O',1.5,p('M28 34Q36 30 44 34L45.500 84H26.500Z'),r=7),shell('P',1.2,r(30,5,12,14,2.5),e=1,w=1.4),rnd('M',1.5,r(24,87,24,7,1),r=2),ln('M',1,'<path d="M26 90.500H46"/>',1))
item('care',78,80,shell('O',.45,r(5,26,24,50,6),e=.9,w=1.8),rnd('O',1.3,r(7,44,20,30,5),r=8),shell('P',1.1,r(10,10,14,17,3),e=1,w=1.4),ln('P',1.2,'<path d="M17 27V68"/>',1.8),shell('P',.7,r(34,42,39,34,8),e=1.2,w=2.2),rnd('O',1.5,r(39,52,29,20,5),r=7),shell('P',1.3,r(33,34,41,11,3),e=.9,w=1.4),shell('O',.5,r(40,5,24,26,5),e=.8,w=1.6),rnd('O',1.2,r(42,14,20,15,4),r=5),rnd('M',1.6,r(48,1.500,8,5,1),r=1.6))
item('laptop',138,100,shell('M',.42,r(4,4,130,90,8),e=1.5,w=1.6),ln('M',.95,''.join(r(14+c*9.2,14+j*7.2,7.2,5.2,1.2) for j in range(5) for c in range(12)).replace('/>',' stroke="none" fill="#fff"/>'),0),shell('M',.35,r(46,54,46,22,3),e=.9,w=1.1),*[rnd('M',1.25,r(10+i*30.5,56 if i in(0,3) else 78,27,32 if i in(0,3) else 12,2.5),r=5) for i in range(4)],
 rnd('D',1.15,r(60,30,18,12,1.5),r=2.5),ln('M',1.4,ci(27,33,10),2),ln('M',1.1,'<path d="M27 25V41M19 33H35M21 27L33 39M33 27L21 39"/>',1.2),ln('M',1.6,'<path d="M6 8.500H132"/>',2.6),ln('M',1.1,'<path d="M78 36H104V22M60 36H40"/>',1.6),rnd('M',1.7,dots([(10,10),(128,10),(10,88),(128,88),(69,90)],1.7),r=1.5))
item('power',50,88,shell('P',.45,r(4,4,42,80,9),e=1,w=1.8),rnd('M',2.1,r(8,26,15.500,53,4)+r(26.500,26,15.500,53,4),r=7),rnd('D',.9,r(11,23,9,4,1)+r(30,23,9,4,1),r=1.6),shell('P',1.1,r(9,8,32,13,2),e=.6,w=1),rnd('D',1.2,r(13,10.500,7,6,1)+r(24,10.500,5,4,1),r=1.6),rnd('M',2,r(32,5,9,7,1.5),r=1.6),ln('M',1.2,'<path d="M15 21V24M34 21V24M11 18.500H39"/>',1.2),rnd('M',1.6,dots([(24,19),(27.500,19),(31,19)],1),r=1))
def loops(x,y,q,n=4):return ''.join(f'<ellipse cx="{x+i*1.6}" cy="{y+(i%2)*1.8}" rx="{q-i*1.7}" ry="{q-i*1.3}"/>' for i in range(n))
item('charger',78,76,shell('P',.6,r(5,6,34,34,7),e=1,w=1.8),rnd('M',1.9,r(12,14,13,17,2),r=4),ln('O',1.4,'<path d="M12 18H25M12 21.500H25M12 25H25M12 28.500H25"/>',1.7),rnd('D',1.1,r(28,12,7,9,1)+r(28,25,6,8,1),r=1.8),rnd('M',2.2,r(12,0.500,3.500,8,1)+r(27,.5,3.500,8,1),r=1.4),ln('M',1.25,loops(49,48,24),2.3),ln('P',.8,loops(49,48,24),3.8,ghost=1),rnd('M',2.3,r(9,58,14,6.500,1.5)+r(60,10,6.500,14,1.5),r=2),ln('M',1.2,'<path d="M23 61Q30 62 32 64M63 24Q64 30 66 34"/>',2.4))
item('cards',60,44,shell('P',.7,r(3,5,54,35,3),e=1,w=1.5),rnd('O',1.1,r(7,9,46,27,1.5),r=3),ln('O',.9,''.join(f'<path d="M7 {12+i*3}H53"/>' for i in range(8)),1),ln('P',1.1,'<path d="M3 15H57"/>',1.4))
item('pen',22,102,shell('P',.7,p('M7 14Q7 6 11 6Q15 6 15 14V82L11.800 97H10.200L7 82Z'),e=1,w=1.3),ln('O',1.8,'<path d="M11 18V84"/>',2.4),ln('M',1.7,'<path d="M8.500 72L13.500 74L8.500 76.500L13.500 79L8.500 81.500L13.500 84L9.500 86"/>',1),rnd('M',2.2,p('M10 86H12L11.400 98H10.600Z')+r(9.500,1.500,3,6,1),r=1),ln('M',1.5,'<path d="M17 12V38"/>',2))
item('pillow',112,98,cloth(1.15,p('M18 92Q4 88 4 56Q4 5 56 5Q108 5 108 56Q108 88 94 92Q80 95 78 78Q80 40 56 40Q32 40 34 78Q32 95 18 92Z'),e=.7,w=3),rnd('C',.9,p('M19 87Q9 82 10 56Q11 12 56 11Q101 12 102 56Q103 82 93 87Q85 88 84 76Q86 34 56 34Q26 34 28 76Q27 88 19 87Z'),r=14),ln('M',1.5,'<path d="M30 14Q56 4 82 14" stroke-dasharray=".7 2.4"/>',2.4),ln('C',.9,'<path d="M20 90Q24 96 36 94M92 90Q88 96 76 94"/>',2.4),rnd('M',2,ci(37,93.500,2.600)+ci(75,93.500,2.600),r=2))
item('bottle',44,112,shell('M',.32,p('M8 28Q8 22 14 20V17H30V20Q36 22 36 28V98Q36 107 27 107H17Q8 107 8 98Z'),e=1.6,w=1.3),shell('M',.18,p('M12.500 30Q12.500 26 17 24V21H27V24Q31.500 26 31.500 30V96Q31.500 102 25 102H19Q12.500 102 12.500 96Z'),e=1.3,w=1.1),shell('P',1.2,r(11,4,22,14,4),e=1.1,w=1.6),ln('P',1.1,'<path d="M13 9H31M13 12.500H31"/>',1.1),ln('P',1.2,'<path d="M15 4Q22 -2 29 4"/>',2.4))
item('pills',64,48,shell('O',.4,r(3,3,52,36,3),e=.6,w=1.4),shell('M',.35,r(9,10,51,34,4),e=.6,w=1),rnd('O',2,''.join(f'<ellipse cx="{15.500+i*9.600}" cy="{19+j*15}" rx="3.700" ry="5"/>' for i in range(5) for j in range(2)),r=3.6),ln('M',.7,'<path d="M34.500 11V43" stroke-dasharray="1.5 2"/>',1))
# ---------- 身上 ----------
item('passport',60,82,shell('P',.75,r(4,4,52,74,4),e=1,w=1.8),rnd('O',.7,r(7,7,46,68,2),r=4),ln('M',1.1,'<rect x="11" y="11" width="38" height="60" rx="3"/><rect x="13.500" y="13.500" width="33" height="55" rx="2.500"/><rect x="16" y="16" width="28" height="50" rx="2"/>',1),rnd('D',1.2,r(25,56,10,8,1.5),r=2),ln('P',1.6,ci(30,33,10.500),1.7),ln('P',1.4,'<path d="M30 24.500L32.600 30.500L39 31L34 35L35.700 41.500L30 38L24.300 41.500L26 35L21 31L27.400 30.500Z"/>',1.2),ln('P',1.1,'<path d="M4 41H56"/>',.9))
item('phone',44,86,shell('M',.45,r(3,3,38,80,8),e=1.7,w=1.5),rnd('M',1.5,r(8,30,17,46,2.500),r=5),rnd('D',1.1,r(28,30,9,12,1)+r(28,45,9,8,1),r=2),ln('M',1.4,'<path d="M28 58H37M28 62H37M28 66H33"/>',1.6),ln('M',1.9,ci(13,14,5)+ci(26,14,5),2),rnd('D',1,ci(13,14,2.600)+ci(26,14,2.600),r=2),rnd('M',2,r(17,78,10,3.500,1),r=1.4),ln('M',.9,'<path d="M10 26H38"/>',1))
KEY='<path d="M0 0V26M0 14H5M0 19H6M0 24H4"/>'
item('keys',64,68,ln('M',1.9,ci(26,17,12.500),2.6),rnd('M',1.9,'<g transform="translate(20 29) rotate(18)"><path fill-rule="evenodd" d="M-8 0A8 8 0 1 1 8 0A8 8 0 1 1 -8 0ZM-2.500 -3.500A2.500 2.500 0 1 0 2.500 -3.500A2.500 2.500 0 1 0 -2.500 -3.500Z"/><path d="M-2.200 7H2.200V32L0 35L-2.200 32ZM2 16H6V19H2ZM2 23H5.500V26H2Z"/></g>',r=3),rnd('M',1.9,'<g transform="translate(38 27) rotate(-28)"><path fill-rule="evenodd" d="M-7.500 -7H7.500V7H-7.500ZM-2 -4.500V-1H2V-4.500Z"/><path d="M-2 7H2V31L0 33.500L-2 31ZM2 15H5.500V18H2ZM2 22H5V25H2Z"/></g>',r=2.6),rnd('P',1.4,'<g transform="translate(52 12)"><rect x="-9" y="-9" width="18" height="18" rx="6"/></g>',r=6),rnd('D',1,r(49,9,6,6,1),r=2))
item('wallet',78,60,shell('O',.62,r(4,5,70,50,6),e=.9,w=2),ln('O',.9,'<path d="M39 6V54"/>',2),*[shell('P',.4,r(9,10+i*7,27,18,2),e=.8,w=1.1) for i in range(3)],rnd('M',2,r(13,30,6,5,1),r=1.4),ln('M',1.1,'<path d="M9 14.500H36"/>',2.6),rnd('M',1.8,ci(52,38,7),r=4),rnd('M',1.7,ci(62,30,5.500),r=3.4),ln('O',.9,'<path d="M43 13H70M43 17H70M43 21H70"/>',1.2))
# ---------- 备用 ----------
RB=''.join(f'<path d="M20 16L{20+dx} 74"/>' for dx in(-9,-5.500,-2,2,5.500,9))
item('umbrella',40,112,cloth(.95,p('M20 10Q31 14 32 26L31 78Q20 84 9 78L8 26Q9 14 20 10Z'),e=.7,w=1.8),ln('M',1.5,RB,1.3),ln('M',1.9,'<path d="M20 5V88"/>',2.6),rnd('P',1.5,r(13,84,14,24,5),r=5),rnd('M',1.8,r(17.500,1.500,5,7,1.500),r=1.8),ln('C',1.1,'<path d="M8 50Q20 56 32 50"/>',2.6))
item('lighter',32,68,shell('P',.7,r(5,20,22,44,4),e=1,w=1.6),rnd('O',1.7,r(8,34,16,27,2),r=5),ln('P',1.1,'<path d="M16 22V58"/>',1.6),rnd('M',2,r(6,8,20,13,2),r=3),ln('M',2,ci(21,8,4.500),2),rnd('D',1,r(9,3,6,7,1),r=1.6))
item('pouch',68,58,shell('C',.55,p('M8 14Q34 8 60 14L64 48Q34 56 4 48Z'),e=.9,w=1.8),ln('M',1.8,'<path d="M9 17Q34 11 59 17" stroke-dasharray=".7 2.4"/>',2.8),rnd('M',2,r(56,14,5,9,1.500),r=1.6),ln('C',.7,'<path d="M12 28Q30 34 56 28M14 38Q34 42 54 38"/>',1.2))
# ---------- 1.5 新增 ----------
item('idcard',86,56,shell('P',.72,r(3,3,80,50,6),e=1,w=1.6),rnd('O',.95,p('M58 40Q58 30 66.500 29Q75 30 75 40V43H58Z')+ci(66.500,20.500,7.500),r=5),ln('O',1,'<path d="M10 12H40M10 19H32M10 26H44M10 33H38"/>',2.2),ln('O',1.1,'<path d="M10 44H52"/>',2.600),ln('M',.55,''.join(f'<rect x="{6+i*1.7}" y="{6+i*1.7}" width="{74-i*3.4}" height="{44-i*3.4}" rx="4"/>' for i in range(3)),.7),rnd('D',1.1,r(46,17,7,7,1),r=2))
item('camera',96,70,shell('M',.55,p('M6 20Q6 14 12 14H30L35 6H61L66 14H84Q90 14 90 20V58Q90 64 84 64H12Q6 64 6 58Z'),e=1.4,w=1.6),rnd('M',1.2,r(10,20,17,36,3),r=5),ln('M',1.5,ci(54,38,20)+ci(54,38,14.500),2.6),rnd('O',1.1,ci(54,38,12.500),r=11),ln('M',1.1,ci(54,38,6.500),1.4),rnd('D',1.1,r(30,18,8,10,1)+r(76,44,9,12,1),r=2),rnd('M',1.9,r(40,3,16,4,1)+ci(20,12,4.500)+ci(80,12,4),r=2),ln('M',1.6,ci(4,24,3)+ci(92,24,3),1.8))
item('lenses',78,44,shell('P',.7,p('M22 22H56V28H22Z'),e=.6,w=1.2),shell('P',.8,ci(21,22,17.500)+ci(57,22,17.500),e=1.1,w=1.9),ln('P',.75,''.join(f'<path d="M{21+16*math.cos(a):.1f} {22+16*math.sin(a):.1f}L{21+12.5*math.cos(a):.1f} {22+12.5*math.sin(a):.1f}M{57+16*math.cos(a):.1f} {22+16*math.sin(a):.1f}L{57+12.5*math.cos(a):.1f} {22+12.5*math.sin(a):.1f}"/>' for a in [i*math.pi/8 for i in range(16)]),1.2),rnd('O',1.15,ci(21,22,10)+ci(57,22,10),r=9),ln('P',1.6,'<path d="M18.500 17V27H24M54.500 27V17H58Q61 17 61 20T58 23H54.500M58 23L61 27"/>',1.8))
item('headset',84,88,ln('P',1.3,'<path d="M13 52V40Q13 7 42 7Q71 7 71 40V52"/>',7),ln('M',1.5,'<path d="M13 50V40Q13 7 42 7Q71 7 71 40V50"/>',1.8),shell('C',.7,p('M20 12Q30 4 42 4Q54 4 64 12L60 18Q51 11 42 11Q33 11 24 18Z'),e=.5,w=1.5),shell('P',.9,r(4,46,22,36,10)+r(58,46,22,36,10),e=1,w=2),rnd('M',1.8,ci(15,64,8)+ci(69,64,8),r=7),rnd('D',.9,ci(15,64,4)+ci(69,64,4),r=3),ln('M',1,'<path d="M15 46V54M69 46V54"/>',1.6),cloth(.7,r(22,47,7,34,3.500)+r(55,47,7,34,3.500),e=.5,w=1.2))
item('tablet',84,112,shell('M',.4,r(4,4,76,104,8),e=1.6,w=1.5),rnd('M',1.3,r(11,32,29,62,3)+r(44,32,29,62,3),r=6),rnd('D',1.05,r(14,12,24,14,1.500),r=2.4),ln('M',1.1,'<path d="M42 14H72M42 19H64M42 24H72"/>',1.6),ln('M',1.6,ci(70,13,3.400),1.6),rnd('M',1.7,r(33,101,18,3.500,1),r=1.6),ln('M',.9,'<path d="M42 30V98"/>',1))
item('razor',46,96,shell('P',.75,p('M12 30Q11 24 23 24Q35 24 34 30L36 78Q36 92 23 92Q10 92 10 78Z'),e=1,w=1.9),shell('M',.6,p('M6 20Q5 5 23 5Q41 5 40 20Q38 28 23 28Q8 28 6 20Z'),e=1.1,w=1.4),ln('M',1.7,ci(14.500,14.500,6)+ci(31.500,14.500,6)+ci(23,22,5),1.9),rnd('M',1.2,ci(14.500,14.500,3)+ci(31.500,14.500,3)+ci(23,22,2.500),r=2.4),rnd('M',2.1,r(17,34,12,14,3),r=5),rnd('M',1.9,r(16,54,14,30,5),r=6),rnd('D',.9,r(19,49,8,4,1),r=1.6),ln('M',1.1,'<path d="M20 48V54M26 48V54"/>',1.2))
item('hat',104,64,cloth(1,p('M14 46Q12 12 46 8Q80 8 82 44Q46 36 14 46Z'),e=.8,w=2.2),cloth(1.35,p('M78 40Q100 42 101 53Q86 58 60 48Q36 42 14 48Q16 40 40 38Q62 36 78 40Z'),e=.8,w=1.8),ln('C',1,'<path d="M47 8Q32 22 30 40M47 8Q60 22 64 38M47 8V38"/>',1.3),rnd('M',1.8,ci(47,8,3),r=2.4),ln('C',.9,'<path d="M20 45Q50 37 92 52"/>',1.2),rnd('M',1.6,dots([(34,22),(58,22)],1.500),r=1.4))
item('swim',74,92,cloth(.95,p('M14 6L22 5Q24 26 37 27Q50 26 52 5L60 6Q62 24 57 40Q60 56 68 66Q50 68 45 86H29Q24 68 6 66Q14 56 17 40Q12 24 14 6Z'),e=.9,w=1.9),cloth(.6,p('M17 30Q26 38 37 34Q48 38 57 30L56 44Q46 50 37 45Q28 50 18 44Z'),e=.5),ln('C',1.1,'<path d="M9 66Q26 66 31 84M65 66Q48 66 43 84"/>',1.6),ln('C',.6,'<path d="M20 52Q37 58 54 52M18 58Q37 64 56 58"/>',1.1))
item('folder',80,104,shell('P',.38,r(4,8,70,92,4),e=1,w=1.7),rnd('O',1.05,r(9,15,60,80,2),r=3.5),rnd('O',.5,r(13,12,60,80,2),r=3),ln('O',.9,''.join(f'<path d="M17 {30+i*7}H{61 if i%3 else 48}"/>' for i in range(8)),1.5),rnd('M',2.1,r(27,4,24,9,2),r=3),ln('M',1.7,'<path d="M31 13V20H47V13"/>',2))
item('makeup',92,68,shell('C',.5,p('M9 18Q46 8 83 18L88 56Q46 68 4 56Z'),e=.9,w=1.8),ln('M',1.8,'<path d="M10 21Q46 12 82 21" stroke-dasharray=".7 2.4"/>',2.8),rnd('M',2,r(76,18,5,10,1.500),r=1.6),rnd('M',1.9,r(14,30,9,24,2),r=3.4),rnd('O',1.8,r(15.500,26,6,9,2.500),r=2.6),ln('M',1.4,ci(43,42,12.500),2.4),rnd('O',1.3,ci(43,42,9.500),r=8),ln('P',1.4,'<path d="M62 54L72 34"/>',3.4),rnd('C',1.6,p('M70 36Q70 28 77 26Q79 33 74 38Z'),r=3),ln('M',1.6,'<path d="M69 41L73 33"/>',3.6))
item('eyemask',96,50,cloth(1.05,p('M8 18Q10 8 28 7Q42 6 48 11Q54 6 68 7Q86 8 88 18Q90 34 72 36Q58 38 52 27Q48 23 44 27Q38 38 24 36Q6 34 8 18Z'),e=.8,w=2.2),ln('C',1,'<path d="M8 16Q0 24 10 34Q48 48 86 34Q96 24 88 16"/>',3),ln('C',.9,'<path d="M20 22Q28 28 36 22M60 22Q68 28 76 22"/>',1.8),rnd('O',1.9,r(34,39,14,7,3.500)+r(52,40,14,7,3.500),r=3.4))
item('gift',76,78,shell('O',.55,r(6,24,64,50,3),e=.9,w=1.8),shell('O',.7,r(3,18,70,13,3),e=.8,w=1.5),rnd('C',1.5,r(33,18,10,56,1),r=4),ln('C',1.5,'<path d="M38 18Q20 16 21 8Q24 1 32 7Q37 11 38 18Q39 11 44 7Q52 1 55 8Q56 16 38 18"/>',3.4),rnd('O',1.1,r(14,38,15,26,3)+ci(56,52,9),r=6))
item('watch',44,98,cloth(1,p('M13 4H31L33 30H11Z')+p('M11 68H33L30 94Q22 97 14 94Z'),e=.7,w=1.8,m='O'),shell('M',.8,ci(22,49,20),e=1.500,w=2),rnd('M',1.7,ci(22,49,13),r=8),ln('D',.7,ci(18,46,5)+ci(27,53,4),1.6),ln('M',1.500,'<path d="M22 38V49L29 53"/>',1.8),rnd('M',2,r(41,46,3,6,1),r=1.4),ln('M',1.800,'<path d="M15 91H29"/>',2.4),rnd('O',.8,dots([(22,76),(22,82),(22,88)],1.300),r=1.200))
def glove(x,y,f):return f'<g transform="translate({x} {y}) scale({f} 1)"><path d="M8 72V44Q0 38 -5 26Q-7 19 -2 18Q3 18 6 26L9 31V9Q9 4 13 4Q17 4 17 9V6Q17 1 21.500 1Q26 1 26 6V9Q26 5 30 5Q34 5 34 10V16Q35 13 38 13Q42 14 42 19L40 46L38 72Z"/></g>'
item('gloves',98,78,cloth(1.1,glove(9,2,1)+glove(89,2,-1),e=.7,w=1.9),ln('C',.9,'<path d="M18 60H46M18 65H46M52 60H80M52 65H80"/>',2),ln('C',.7,'<path d="M26 14V34M35 14V34M63 14V34M72 14V34"/>',1.1))
# ---------- 1.6 新增：冷热天气的衣物 ----------
item('tee',100,82,cloth(.62,p('M28 7L12 12L3 33L19 40L23 33V72Q23 76 27 76H73Q77 76 77 72V33L81 40L97 33L88 12L72 7Q50 21 28 7Z'),e=.6,w=1.9),cloth(.42,p('M27 30H73V74H27Z'),e=.4),shell('C',.7,p('M31 7Q50 26 69 7L65 5Q50 17 35 5Z'),e=.7,w=1.2),ln('C',.8,'<path d="M24 71H76M7 30L20 36M93 30L80 36"/>',1.5),ln('C',.55,'<path d="M34 34Q38 52 33 70M66 34Q62 52 67 70"/>',1.4))
item('coat',106,134,cloth(1.7,p('M14 14Q32 2 53 5Q74 2 92 14Q102 22 101 46L97 128Q76 133 53 131Q30 133 9 128L5 46Q4 22 14 14Z'),e=1,w=2.6),rnd('C',1.7,p('M10 17Q24 5 38 7L34 26Q20 24 7 36Z')+p('M96 17Q82 5 68 7L72 26Q86 24 99 36Z'),r=6),shell('C',1.2,p('M38 6L53 56L43 64L19 42L31 34L24 26Z')+p('M68 6L53 56L63 64L87 42L75 34L82 26Z'),e=1,w=1.5),ln('C',1.5,'<path d="M53 56V130M15 48Q23 88 16 127M91 48Q83 88 90 127"/>',1.6),shell('C',.9,r(6,82,94,10,3),e=.9,w=1.4),rnd('M',1.9,r(45,81,14,12,2.500),r=2),rnd('M',2,dots([(45,70),(61,70),(45,103),(61,103),(45,117),(61,117)],3),r=2.4),shell('C',.7,r(17,98,22,20,2)+r(67,98,22,20,2),e=1,w=1.1))
item('down',112,116,cloth(.9,p('M18 18Q34 6 56 8Q78 6 94 18Q107 28 107 50L104 104Q104 110 98 110H14Q8 110 8 104L5 50Q5 28 18 18Z'),e=.7,w=2.4),*[rnd('C',1.35,r(26,24+i*17.2,28.500,15.600,7)+r(57.500,24+i*17.2,28.500,15.600,7),r=8) for i in range(5)],*[rnd('C',1.2,f'<g transform="translate({x} {y}) rotate({a})">{r(-8,-8,16,16.500,7)}</g>',r=8) for x,y,a in[(17,34,16),(14,51,6),(13.500,68,2),(14,85,0),(95,34,-16),(98,51,-6),(98.500,68,-2),(98,85,0)]],shell('C',1.1,p('M34 9Q56 0 78 9L74 22Q56 14 38 22Z'),e=.9,w=1.6),ln('M',1.9,'<path d="M56 16V108" stroke-dasharray=".7 2.4"/>',3),rnd('M',2,r(53.800,14,4.400,9,1.400),r=1.6),ln('C',1.1,'<path d="M10 105H102"/>',2.4))
item('thermal',96,88,*[cloth(.42,folded(4+i*4,18-i*5+3,84,64,8),e=.5) for i in range(3)],cloth(.5,p('M12 14L34 78H8Z')+p('M84 14L62 78H88Z'),e=.5),shell('C',.6,p('M34 8Q48 24 62 8L68 11Q48 34 28 11Z'),e=.7,w=1.2),ln('C',.6,''.join(f'<path d="M{10+i*4} 74V82"/>' for i in range(20)),1.2),ln('C',.4,''.join(f'<path d="M12 {28+i*4.500}H84"/>' for i in range(10)),.8))
item('shorts',88,70,cloth(1,p('M10 7H78L86 60Q68 66 50 62L44 34L38 62Q20 66 2 60Z'),e=.8,w=2.2),cloth(.9,r(9,5,70,9,2.500),e=.8,w=1.2),ln('C',1.1,'<path d="M44 14V34M6 55Q22 60 38 56M50 56Q66 60 82 55"/>',1.5),ln('C',.8,'<path d="M16 15Q17 26 10 31M72 15Q71 26 78 31"/>',1.4),rnd('M',2.1,ci(44,9.500,2.500),r=2),ln('M',1.8,'<path d="M46 16Q48 24 45 32" stroke-dasharray=".6 2.200"/>',2.4),ln('C',1,'<path d="M36 10Q30 22 34 26M52 10Q58 22 54 26"/>',1.500))
item('dress',88,126,cloth(.7,p('M27 5L36 4Q38 18 44 19Q50 18 52 4L61 5Q63 22 59 36L58 48L82 114Q44 128 6 114L30 48L29 36Q25 22 27 5Z'),e=.7,w=2.1),cloth(.45,p('M30 50L16 116Q44 123 72 116L58 50Z'),e=.4),shell('C',.9,r(29,43,30,8,2.500),e=.7,w=1.2),ln('C',.8,'<path d="M36 52L26 118M44 52V120M52 52L62 118"/>',1.500),ln('M',1.8,'<path d="M57 12L58 42" stroke-dasharray=".6 2.200"/>',2.4),ln('C',.9,'<path d="M8 110Q44 122 80 110"/>',1.3))
SD='M4 17Q3 6 16 5Q30 4 44 9Q58 4 72 6Q86 9 86 17Q86 26 72 28Q58 30 44 25Q30 30 16 29Q4 28 4 17Z'
item('sandals',98,72,shell('P',.6,pair(p(SD),(4,2),(94,38)),e=1,w=2.2),rnd('P',.9,pair(''.join(ci(12+i*8,13+(i%2)*8,1.900) for i in range(9)),(4,2),(94,38)),r=2),cloth(1.2,pair(p('M52 5Q60 17 52 29L62 30Q70 17 62 4Z')+p('M16 4Q22 17 15 30L24 30Q31 17 25 4Z'),(4,2),(94,38)),e=.8,w=1.4,m='O'),ln('O',1.2,pair('<path d="M27 17H56"/>',(4,2),(94,38)),4),rnd('M',2.1,pair(r(17,3,8,6,1.500),(4,2),(94,38)),r=1.6))
BO='M14 4H46Q48 4 48 7L49 40Q62 44 74 48Q86 52 86 64V74Q86 78 82 78H16Q11 78 11 73L12 7Q12 4 14 4Z'
item('boots',108,96,*[x for q in((0,0),(18,10)) for x in(shell('O',.62,f'<g transform="translate({q[0]} {q[1]})">{p(BO)}</g>',e=1,w=2.200),rnd('P',1.35,f'<g transform="translate({q[0]} {q[1]})">{r(10,71,77,9,3)}</g>',r=4),cloth(.8,f'<g transform="translate({q[0]} {q[1]})">{r(12,3,36,12,5)}</g>',e=.7,w=1.600),ln('C',1.4,f'<g transform="translate({q[0]} {q[1]})"><path d="M36 20L48 26M36 29L49 35M37 38L52 43M46 20L36 28M47 29L37 37"/></g>',1.700),rnd('M',1.9,f'<g transform="translate({q[0]} {q[1]})">{dots([(36,20),(36,29),(37,38),(47,20),(48,29),(50,38)],1.700)}</g>',r=1.6))])
item('beanie',84,76,cloth(1.1,p('M8 56Q6 18 42 16Q78 18 76 56Z'),e=.8,w=2.200),cloth(1.25,r(5,50,74,20,7),e=.8,w=1.800),rnd('C',1.6,ci(42,11,9),r=9),ln('C',.9,''.join(f'<path d="M{12+i*6} 53V67"/>' for i in range(11)),1.700),ln('C',.7,''.join(f'<path d="M{42+(i-4)*7.500:.1f} 50Q{42+(i-4)*6:.1f} 32 {42+(i-4)*1.500:.1f} 18"/>' for i in range(9)),1.200))
# ---------- 箱子和包 ----------
def zips(x,y,w,h,q):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{q}" stroke-dasharray="1.1 2.9"/>'
item('case',348,404,shell('P',.05,r(8,30,332,356,30),e=.5,w=3.4),shell('C',.05,r(14,36,320,344,25),e=.5,w=2.2),ln('M',1.05,zips(11,33,326,350,27),2.6),
 ln('M',.2,'<path d="M112 14V356M236 14V356"/>',7),ln('M',.3,'<path d="M108.500 14V356M115.500 14V356M232.500 14V356M239.500 14V356"/>',1.1),shell('P',.9,r(100,3,148,16,8),e=.8,w=2.4),
 ln('C',.22,''.join(f'<path d="M{x} 44V372"/>' for x in(46,79,145,174,203,269,302)),2.2),
 *[x for q in((44,392),(304,392)) for x in(rnd('P',1.4,r(q[0]-13,q[1]-13,26,22,7),r=7),rnd('M',1.8,ci(q[0],q[1],3.4),r=3))],
 rnd('M',1.7,dots([(24,46),(324,46),(24,370),(324,370)],2.6),r=2.2),rnd('D',.9,r(331,196,11,26,3),r=3),rnd('M',1.7,ci(336.500,203,2)+ci(336.500,209,2)+ci(336.500,215,2),r=1.6))
item('pack',312,404,shell('C',.08,p('M52 60Q56 22 156 20Q256 22 260 60Q290 90 292 180V340Q292 384 248 386H64Q20 384 20 340V180Q22 90 52 60Z'),e=.75,w=3.2),ln('P',.8,'<path d="M126 21Q128 4 156 4Q184 4 186 21"/>',6),ln('M',1.1,'<path d="M42 116Q60 44 156 42Q252 44 270 116" stroke-dasharray="1.1 2.9"/>',2.8),ln('M',1,'<path d="M44 288Q44 272 60 272H252Q268 272 268 288" stroke-dasharray="1.1 2.9"/>',2.4),shell('C',.06,r(40,268,232,104,18),e=.5,w=2),
 ln('C',.45,'<path d="M34 150Q12 230 30 330M278 150Q300 230 282 330"/>',8),rnd('M',1.8,r(24,226,12,9,2)+r(276,226,12,9,2)+r(38,112,7,12,2)+r(267,112,7,12,2),r=2.4),rnd('M',1.7,dots([(64,378),(248,378)],2.4),r=2))
def out(a,n,q,k):
    b=io.BytesIO();Image.fromarray(a).save(b,'webp',quality=q[0],method=6,alpha_quality=q[1]);b.seek(0);Image.open(b).save(f'{OUT}/{n}.webp',quality=k,method=6,alpha_quality=80)
def build(names):
    os.makedirs(OUT,exist_ok=True)
    for n in names:
        w,h,L=ITEMS[n];T,U=thick(L,w,h);I=finish(T);out(rgba(I),n,(86,90),72)
        if n not in('case','pack'):out(ghost(I,U),n+'-0',(80,88),60);out(ghost(I,U,(214,72,8),(255,122,26,30),(.84,.36,.08),1.9),n+'-1',(80,88),60)
if __name__=='__main__':
    ns=list(ITEMS) if '--all' in sys.argv else sys.argv[1:]
    if not ns:sys.exit('、'.join(ITEMS))
    if [n for n in ns if n not in ITEMS]:sys.exit('没有这样东西：'+'、'.join(n for n in ns if n not in ITEMS))
    build(ns);d,rest=_data.load()
    for n in ns:
        if n not in('case','pack'):d['SZ'][n]=[ITEMS[n][0],ITEMS[n][1]]
    _data.save(d,rest);print('画好',len(ns),'样')
