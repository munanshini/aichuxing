"""分享卡片的检查：六种卡片、二维码认不认得出、字有没有出框、微信和浏览器各给什么按钮。python3 cards.py [网址]
要装：pip install playwright pillow zxing-cpp"""
import sys,io,base64,datetime as d
from playwright.sync_api import sync_playwright
from PIL import Image
import zxingcpp
U=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8000/';ok=no=0
WX='Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.64(0x18004034) NetType/WIFI Language/zh_CN'
def ck(n,c,x=''):
    global ok,no
    if c:ok+=1
    else:no+=1;print('✗',n,str(x)[:500])
Z=lambda s:(d.datetime.fromisoformat(s)-d.timedelta(hours=8)).replace(tzinfo=d.timezone.utc)
E=lambda g,s:g.evaluate(s)
img=lambda g:Image.open(io.BytesIO(base64.b64decode(E(g,"document.querySelector('.cdi').src").split(',')[1])))
read=lambda im:[r.text for r in zxingcpp.read_barcodes(im)]
def ready(g):g.wait_for_selector('.cdi.on');g.wait_for_timeout(60)
# 画图时盯着每一句话，看有没有画到图外面、画到二维码上
SPY="""(()=>{const f=CanvasRenderingContext2D.prototype.fillText;window.CDX=[];CanvasRenderingContext2D.prototype.fillText=function(s,x,y){if(this.canvas.width==1080){const m=this.measureText(s),t=this.getTransform();if(!t.b)window.CDX.push([s,x-m.actualBoundingBoxLeft,x+m.actualBoundingBoxRight,y])}return f.apply(this,arguments)}})()"""
with sync_playwright() as p:
    b=p.chromium.launch()
    def ctx(w=390,h=760,**k):
        c=b.new_context(service_workers='block',viewport={'width':w,'height':h},has_touch=True,is_mobile=True,reduced_motion='reduce',locale='zh-CN',permissions=['clipboard-read','clipboard-write'],accept_downloads=True,**k);c.route('https://api.open-meteo.com/**',lambda r:r.abort());c.route('https://zhangnanai.com/**/weather*.json',lambda r:r.abort());return c
    def at(c,cst,h=''):
        g=c.new_page();g.set_default_timeout(8000);g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:400]));g.add_init_script(SPY);g.clock.set_fixed_time(Z(cst));g.goto(U+h);g.wait_for_timeout(500);return g
    H=lambda to,a='2027-01-06',z='2027-01-10',k='work',f='1420':f'#t={to}.{a}.{z}.{k}.{f}'
    full="all().forEach(i=>S.st[i.id]=1),TODO.forEach(t=>S.todo[t[0]]=true),S.hit=1"
    # ---- 什么时候发哪一种，节点和话都对得上真实日期 ----
    for n,now,js,k,ws in(
      ('提前三天','2027-01-03T10:00','cardW()','send',('3 天后起飞','先办')),
      ('前一晚','2027-01-05T21:00','cardW()','send',('明天 14:20 起飞','今晚收行李')),
      ('出门前','2027-01-06T10:00','cardW()','send',('14:20 起飞','出门前')),
      ('请帮忙','2027-01-03T10:00',"cardW('help')",'help',('请你帮个忙','件要提前办')),
      ('早早装好','2027-01-02T10:00',full+",cardW('peace')",'ready',('就等出发那天','4 天后起飞')),
      ('前一晚装好','2027-01-05T22:00',full+",cardW('peace')",'ready',('今晚睡个踏实觉','一样没少')),
      ('出门了','2027-01-06T10:00',full+",cardW('peace')",'safe',('我出门了','到了给你发消息')),
      ('到了','2027-01-07T16:00','cardW()','there',('到伦敦了','比家里慢 8 小时')),
      ('返程那天','2027-01-10T18:00','cardW()','home',('收拾好了','今天从伦敦回深圳')),
      ('提前翻到返程那一页','2027-01-03T10:00',"stage('back'),cardW()",'send',('3 天后起飞',))):
        c=ctx();g=at(c,now,H('london'));E(g,f"({js},null)");ready(g);a=g.locator('.cdi').get_attribute('alt');ck('种类对：'+n,E(g,'CD.k')==k,E(g,'CD.k'));ck('话对得上：'+n,all(w in a for w in ws),a)
        im=img(g);ck('尺寸 '+n,im.size==(1080,1620));want=E(g,'CD.L.url||link(TR)');ck('二维码 '+n,read(im)==[want],(read(im),want))
        if k in('send','help'):ck('发清单的二维码带着清单 '+n,'.L' in want)
        else:ck('报平安的不带清单 '+n,'.L' not in want and '图片里只有时间和件数' in g.locator('.cdn').inner_text())
        ck('没报错 '+n,not g.er,g.er);c.close()
    # ---- 所有城市、所有种类、每一句：字不出框，二维码缩小一半也认得出 ----
    bad=[];qb=[]
    c=ctx();g=at(c,'2027-01-03T10:00',H('dubai'));CT=E(g,'ORDER')
    for to in CT:
        for now,js in(('2027-01-03T10:00','cardW()'),('2027-01-03T10:00',"cardW('help')"),('2027-01-06T10:00',full+",cardW('peace')"),('2027-01-07T16:00','cardW()'),('2027-01-10T18:00','cardW()')):
            g.clock.set_fixed_time(Z(now));E(g,"localStorage.clear()");g.goto('about:blank');g.goto(U+H(to,f='1000'));g.wait_for_timeout(120);E(g,f"(U.seen=true,{js},null)");ready(g)
            for i in range(3):
                T=E(g,'CDX');qx=1080-48-44-226
                bad+=[(to,E(g,'CD.k'),t) for t in T if t[1]<40 or t[2]>1040 or (1306<t[3]<1530 and t[1]<qx+4 and t[2]>qx-4)]
                if i==0:
                    im=img(g).convert('RGB').resize((640,960),Image.LANCZOS);o=io.BytesIO();im.save(o,'JPEG',quality=70);r=read(Image.open(o))
                    if r!=[E(g,'CD.L.url||link(TR)')]:qb.append((to,E(g,'CD.k'),r))
                E(g,'(CDX=[],cdNext(),null)');g.wait_for_function(f'CD.n=={i+2}&&CDX.length>12');g.wait_for_timeout(90)
    ck('字都在框里',not bad,bad[:6]);ck('压缩过的图，二维码也认得出',not qb,qb[:4]);ck('没报错，全部城市',not g.er,g.er);c.close()
    # ---- 自己写的内容 ----
    c=ctx();g=at(c,'2027-01-03T10:00',H('barcelona'));E(g,"(TODO.forEach(t=>S.todo[t[0]]=true),(TR.todo||=[]).push(['t1','一二三四五六七八九十一二三四五六','自己加的','x']),C.note.passport='别给外人看',S.hit=1,openTrip(TR.id),CDX=[],cardW('help'),null)");ready(g);T=E(g,'CDX');s=''.join(t[0] for t in T);ck('自己加的事折成两行，写全',"一二三四五六七八九十一二三四五六" in s,s);E(g,"(popAll(),CDX=[],cardW(),null)");ready(g);s=''.join(t[0] for t in E(g,'CDX'));ck('只说夹了纸条，不把内容印出来','夹了 1 张小纸条' in s and '外人' not in s,s)
    c2=ctx();h=at(c2,'2027-01-03T11:00',read(img(g))[0][len(U):]);ck('扫二维码打开，纸条和要办的都在',E(h,"item('passport').note=='别给外人看'&&TODO.some(t=>t[1]=='一二三四五六七八九十一二三四五六')"));c2.close()
    E(g,"(popAll(),(()=>{for(let i=0;i<30;i++)C.own.push({id:'o'+(1e12+i),n:'自己加的东西第'+i+'号呀',s:'x',w:'',bag:'case',t:'night',img:'pouch',must:false})})(),cardW(),null)");ready(g);ck('改得太多，码里只带行程，并且说出来',read(img(g))==[E(g,'link(TR)')] and '再把链接也复制给 TA' in g.locator('.cdn').inner_text(),g.locator('.cdn').inner_text());g.click('[data-act=cps]');ck('复制的链接还是带清单的','.L' in E(g,'navigator.clipboard.readText()'));ck('没报错，自己写的',not g.er,g.er);c.close()
    # ---- 按钮 ----
    c=ctx();g=at(c,'2027-01-03T10:00',H('dubai'));E(g,'(cardW(),null)');ready(g);ck('不能直接发图的浏览器，给「存图片」',g.locator('[data-act=cdsend]').inner_text()=='存图片')
    with g.expect_download() as w:g.click('[data-act=cdsend]')
    ck('存下来的是图',w.value.suggested_filename=='去迪拜-爱出行.jpg' and Image.open(w.value.path()).size==(1080,1620),w.value.suggested_filename);a0=g.locator('.cdi').get_attribute('alt');g.click('[data-act=cdnext]');
    try:g.wait_for_function("a=>document.querySelector('.cdi').alt!=a",arg=a0,timeout=5000);g.wait_for_timeout(80)# 画一张要一两秒，等它换好
    except Exception:pass
    ck('换一句',g.locator('.cdi').get_attribute('alt')!=a0);t1=g.locator('.cdi').get_attribute('alt');g.click('[data-act=cps]');m=E(g,'navigator.clipboard.readText()');ck('复制的话和图上一样，最后一行是链接',m.split('\n')[0]==t1 and m.split('\n')[-1]==E(g,'CD.L.url'),m);E(g,'(cdNext(),cdNext(),cdNext(),cdNext(),null)');g.wait_for_timeout(3500);ck('连着点，最后停在最后一句',g.locator('.cdi').get_attribute('alt')==E(g,'cdText(CD.k,CD.WD[CD.i],{})'));E(g,'(cdNext(),popAll(),null)');g.wait_for_timeout(700);ck('没画完就关掉也没事',not g.er,g.er)
    E(g,"(navigator.canShare=()=>true,navigator.share=async d=>{window.SH=[d.files[0].type,d.files[0].size,Object.keys(d).join()]},cardW(),null)");ready(g);ck('能直接发的给「发图片」',g.locator('[data-act=cdsend]').inner_text()=='发图片');g.click('[data-act=cdsend]');g.wait_for_timeout(100);x=E(g,'SH');ck('发出去的是图',x[0]=='image/jpeg' and x[1]>50000 and x[2]=='files',x);E(g,"(navigator.share=async()=>{throw new DOMException('x','AbortError')},null)");g.click('[data-act=cdsend]');g.wait_for_timeout(100);ck('点了取消，不乱下载','存下来' not in g.locator('.toast').inner_text())
    E(g,"(popAll(),HTMLCanvasElement.prototype.toBlob=function(f){f(null)},cardW(),null)");g.wait_for_timeout(900);ck('图没画出来会说，链接还能复制','先复制链接' in g.locator('.cdw').inner_text() and g.locator('[data-act=cps]').is_enabled());c.close()
    c=ctx(user_agent=WX);g=at(c,'2027-01-03T10:00',H('dubai'));E(g,'(cardW(),null)');ready(g);ck('微信里教长按，不给没用的按钮','长按上面的图' in g.locator('.cdb').inner_text() and g.locator('[data-act=cdsend]').count()==0);ck('图能长按',E(g,"(()=>{const s=getComputedStyle(document.querySelector('.cdi'));return s.pointerEvents!='none'&&document.querySelector('.cdi').src.startsWith('data:image/jpeg')&&(s.webkitTouchCallout===undefined||s.webkitTouchCallout=='default')})()"));c.close()
    # ---- 照片没下到，也画得出来 ----
    c=ctx();g=at(c,'2027-01-03T10:00',H('dubai'));c.route('**/*.webp*',lambda r:r.abort());E(g,"(Object.keys(IMG).forEach(k=>delete IMG[k]),cardW(),null)");g.wait_for_selector('.cdi.on',timeout=15000);ck('没有照片，二维码照样能用',read(img(g))==[E(g,'CD.L.url')]);c.close()
    # ---- 各种屏幕 ----
    for w,h in((320,568),(360,640),(390,664),(430,932),(1280,800)):
        c=ctx(w,h);g=at(c,'2027-01-03T10:00',H('dubai'));E(g,"(C.note.passport='x',C.must.power=true,S.no.pen=1,cardW(),null)");ready(g);r=E(g,"(()=>{const p=document.querySelector('.shc').getBoundingClientRect(),i=document.querySelector('.cdi').getBoundingClientRect(),b=document.querySelector('.cdb').getBoundingClientRect(),n=document.querySelector('.cdn').getBoundingClientRect();return[i.width/i.height,i.height,i.bottom<=n.top+1&&n.bottom<=b.top+1&&b.bottom<=p.bottom+1,i.left>=p.left&&i.right<=p.right+1]})()");ck(f'{w}×{h} 图完整、按钮不挡',abs(r[0]-2/3)<.01 and r[1]>250 and r[2] and r[3],r);c.close()
    b.close()
print(ok,'项通过，',no,'项没过')
