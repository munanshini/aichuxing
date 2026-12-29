"""网不好时的检查：前几次故意让图下不来，看它会不会自己补上。python3 network.py [网址]"""
import sys,re
from playwright.sync_api import sync_playwright
U=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8000/';ok=no=0
def ck(n,c,x=''):
    global ok,no
    if c:ok+=1
    else:no+=1;print('✗',n,str(x)[:300])
with sync_playwright() as p:
    b=p.chromium.launch()
    def run(name,pat,times,how='failed'):
        c=b.new_context(service_workers='block',viewport={'width':390,'height':700},has_touch=True,is_mobile=True,reduced_motion='reduce',locale='zh-CN');c.route(re.compile('api.open-meteo.com|weather[a-z-]*.json'),lambda r:r.abort());g=c.new_page();g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:200]));N={}
        def h(r):
            k=r.request.url.split(U)[-1].split('?')[0];N[k]=N.get(k,0)+1
            if N[k]<=times:r.abort('connectionreset') if how=='failed' else r.fulfill(status=503,body='x')
            else:r.continue_()
        g.route(re.compile(pat),h);g.goto(U);g.wait_for_timeout(300);return c,g,N
    BAD="[...document.querySelectorAll('.phone img')].filter(i=>i.getAttribute('src')&&i.offsetParent&&i.complete&&!i.naturalWidth).map(i=>i.getAttribute('src'))"
    # 选城市那页：每张小图先断两次
    c,g,N=run('小图',r'/t/.*\.webp',2);g.click('[data-act=hi]');g.click('[data-act=spno]');g.click('.cw:not(.scs) .lk3');g.wait_for_timeout(500);ck('一开始确实没下来',len(g.evaluate(BAD))>=6,g.evaluate(BAD));g.wait_for_timeout(2800);ck('断两次以后都补上了',g.evaluate(BAD)==[] and g.evaluate("[...document.querySelectorAll('.pw img')].every(i=>i.naturalWidth>0)"),(g.evaluate(BAD),N));ck('没报错1',not g.er,g.er);c.close()
    # 选目的那页：八张照片也先断两次
    c,g,N=run('目的',r'/(n|t)/.*\.webp',2);g.click('[data-act=hi]');g.wait_for_timeout(500);ck('选目的那页一开始没下来',len(g.evaluate(BAD))>=4,g.evaluate(BAD));g.wait_for_timeout(2800);ck('选目的那页断两次以后都补上了',g.evaluate(BAD)==[],(g.evaluate(BAD),N));ck('没报错0',not g.er,g.er);c.close()
    # 首页和行程页：大照片、飞机、物品各断一次，服务器报 503 也一样
    for how in('failed','503'):
        c,g,N=run('大图',r'/(c|p|s|m|n)/.*\.webp|/plane\.webp|/bg\.webp',1,how);g.click('[data-act=hi]');g.click('[data-act=spno]');g.wait_for_timeout(1300);ck(how+' 首页的图都补上了',g.evaluate(BAD)==[] and g.evaluate("document.querySelector('.tc.on .ph img').naturalWidth")>0,(g.evaluate(BAD)));g.click('[data-act=demo]');g.wait_for_timeout(1600);ck(how+' 行程页的图都补上了',g.evaluate(BAD)==[],g.evaluate(BAD))
        px=g.evaluate("(()=>{const c=document.querySelector('#sky'),d=c.getContext('2d').getImageData(0,c.height*.55|0,c.width,1).data,s=new Set;for(let i=0;i<d.length;i+=4)s.add(d[i]>>3);return s.size})()");ck(how+' 顶上的城市照片画出来了',px>6,px);ck(how+' 没报错',not g.er,g.er);c.close()
    # 一直下不来：试几次就停，不会没完没了
    c,g,N=run('坏图',r'/t/beijing-0\.webp',99);g.click('[data-act=hi]');g.click('[data-act=spno]');g.click('.cw:not(.scs) .lk3');g.wait_for_timeout(7000);ck('最多再试三次',N.get('t/beijing-0.webp')==4,N);ck('其他图不受影响',g.evaluate(BAD)==['t/beijing-0.webp?r=3'],g.evaluate(BAD));ck('没报错2',not g.er,g.er);c.close()
    b.close()
print(ok,'项通过，',no,'项没过')
