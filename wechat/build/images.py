"""小程序用的图。微信的代码包不收 webp，这里从网页版的图里挑出用得上的，缩小、减色，存成 png 和 jpg。

    pip install pillow imagequant
    python3 wechat/build/images.py

物品图放在装箱那个分包里（pack/i），城市照片和交通工具放在主包里（img）。两个包各自不能超过 2 MB。"""
import glob,io,os,re,sys
from PIL import Image
import imagequant
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));R=os.path.dirname(W);M=W+'/miniprogram'
rd=lambda f:open(f'{R}/source/js/{f}',encoding='utf8').read()
def items():
    """清单、物品库、常带的里会出现的每一样"""
    t,d,m,h=rd('02-trip.js'),rd('03-data.js'),rd('11h-my.js'),rd('11d-habit.js');c=t[t.index('const CAT='):t.index('const PLUG')]
    K=set(re.findall(r"[ ,{\n](\w+):\{n:'",c))|set(re.findall(r"img:'(\w+)'",c))|set(re.findall(r"\['(\w+)','[^']+','(?:case|pack)',/",d))|set(re.findall(r"'(\w+)'",m[m.index('MYL=['):m.index('MYD=')]))|set(re.findall(r"im:'(\w+)'",h))|{'pouch'}
    return sorted(k for k in K if os.path.exists(f'{R}/s/{k}.webp') and k not in('case','pack','hpack','trunk'))
def png(im,p,n,d=.6):
    os.makedirs(os.path.dirname(p),exist_ok=True);imagequant.quantize_pil_image(im,dithering_level=d,max_colors=n).save(p,'PNG',optimize=True);return os.path.getsize(p)
def fit(im,r):return im.resize((max(1,round(im.width*r)),max(1,round(im.height*r))),Image.LANCZOS)
if __name__=='__main__':
    T={}
    for f in glob.glob(M+'/pack/i/*.png'):
        if not re.search(r'(case|pack)-(zz|ok|eye)\.png$',f):os.remove(f)# 合上的那几张是 lids.py 画的
    for k in items():
        for sf,n in(('',64),('-0',12),('-1',12)):
            f=f'{R}/s/{k}{sf}.webp'
            if os.path.exists(f):T['物品'+sf]=T.get('物品'+sf,0)+png(fit(Image.open(f).convert('RGBA'),.6),f'{M}/pack/i/{k}{sf}.png',n)
    for k in('case','pack'):T['箱子和包']=T.get('箱子和包',0)+png(fit(Image.open(f'{R}/s/{k}.webp').convert('RGBA'),.62),f'{M}/pack/i/{k}.png',96)
    for k in('plane','train','bus'):
        im=Image.open(f'{R}/{k}.webp').convert('RGBA');T['飞机高铁大巴']=T.get('飞机高铁大巴',0)+png(fit(im,min(1,1000/im.width)),f'{M}/img/{k}.png',128)
    for k in('c1','c2','c3'):
        im=Image.open(f'{R}/{k}.webp').convert('RGBA');T['云']=T.get('云',0)+png(fit(im,min(1,560/im.width)),f'{M}/img/{k}.png',96)
    os.makedirs(M+'/img/c',exist_ok=True)
    for f in sorted(glob.glob(R+'/c/*.webp'))+[R+'/sky.webp']:
        im=Image.open(f).convert('RGB');w=900;im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS);p=f"{M}/img/c/{os.path.basename(f)[:-5]}.jpg";im.save(p,'JPEG',quality=58,optimize=True,progressive=True);T['城市']=T.get('城市',0)+os.path.getsize(p)
    # 舷窗里的小图：按地标的位置裁成竖的
    os.makedirs(M+'/img/t',exist_ok=True);F=dict((a,(float(x),float(y))) for a,x,y in re.findall(r"\['c/(\w+)',([\d.]+),([\d.]+)",rd('05-hero.js')))
    def cut(im,w,h,x,y):
        r=max(w/im.width,h/im.height);a,b=w/r,h/r;l,t=(im.width-a)*x,(im.height-b)*y;return im.crop((round(l),round(t),round(l+a),round(t+b))).resize((w,h),Image.LANCZOS)
    def jpg(im,p,q):im.save(p,'JPEG',quality=q,optimize=True,progressive=True);return os.path.getsize(p)
    for f in sorted(glob.glob(R+'/c/*.webp'))+[R+'/sky.webp']:
        k=os.path.basename(f)[:-5];T['舷窗']=T.get('舷窗',0)+jpg(cut(Image.open(f).convert('RGB'),216,288,*F.get(k,(.5,.5))),f'{M}/img/t/{k}.jpg',64)
    T['首页空着的时候']=jpg(cut(Image.open(R+'/bg.webp').convert('RGB'),720,960,.62,.5),M+'/img/bg.jpg',60)
    for k,v in T.items():print(k,v//1024,'KB')
    for d in('img','pack/i'):print(d,sum(os.path.getsize(f) for f in glob.glob(f'{M}/{d}/**/*',recursive=True) if os.path.isfile(f))//1024,'KB')
