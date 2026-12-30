"""合上的箱子和随身包，睡着的、醒着的各一张。网页版是现画的，小程序里换成四张图。
要先在 aichuxing 文件夹里开 python3 -m http.server 8000

    pip install playwright pillow imagequant
    python3 wechat/build/lids.py"""
import io,os,sys
from PIL import Image
from playwright.sync_api import sync_playwright
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from images import png,M
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':700,'height':700},device_scale_factor=1.5);g.goto(sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8000/');g.wait_for_timeout(600)
    for k,day in(('case',0),('pack',1)):
        for n,f in(('zz','{lid:1,cap:1,mouth:.25,blush:.75}'),('ok','{joy:1,open:.7,mouth:.6}'),('eye','{mouth:.35}')):
            g.evaluate('''([day,f])=>{const t=pin({id:'t9',to:'shanghai',a:'2027-01-05',b:day?'2027-01-05':'2027-01-07',k:'work',f:'10:00',v:'p'});TRIPS.push(t);use(t);document.body.innerHTML='<style>html,body{background:none!important}</style><div id="q" style="position:absolute;left:0;top:0;width:348px;height:454px;overflow:hidden"><div style="position:absolute;left:0;top:50px;width:348px;height:404px" class="lidx">'+lidH()+'</div>'+FC+'</div>';const s=document.querySelector('.lidx>svg');s.style.cssText='position:absolute;inset:0;width:100%;height:100%';const c=document.querySelector('.face');c.style.cssText='position:absolute;left:0;top:0;width:348px;height:454px';face(c,eval('('+f+')'));TRIPS.pop()}''',[day,f]);g.wait_for_timeout(80)
            im=Image.open(io.BytesIO(g.locator('#q').screenshot(omit_background=True))).convert('RGBA');print(k,n,im.size,png(im,f'{M}/pack/i/{k}-{n}.png',128)//1024,'KB')
    b.close()
