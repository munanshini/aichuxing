"""短途在正式版里：真预报、改日子、天气变坏、发给 TA、二维码、日历、搬手机、断网。python3 nearlive.py [网址]
天气用假的返回，不真的去取。断网那段自己起一个网站，再把它关掉。
要装：pip install playwright pillow zxing-cpp"""
import sys,io,json,re,os,base64,shutil,tempfile,threading,functools,datetime as d,http.server
from playwright.sync_api import sync_playwright
from PIL import Image
import zxingcpp
U=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8000/';ok=no=0
WXI='Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.64(0x18004034) NetType/WIFI Language/zh_CN'
def ck(n,c,x=''):
    global ok,no
    if c:ok+=1
    else:no+=1;print('✗',n,str(x)[:600])
Z=lambda s:(d.datetime.fromisoformat(s)-d.timedelta(hours=8)).replace(tzinfo=d.timezone.utc);ms=lambda s:int(Z(s).timestamp()*1000)
day=lambda s,n:(d.date.fromisoformat(s)+d.timedelta(n)).isoformat()
NWK=[]
# 画图时盯着每一句话，看有没有画到图外面、画到二维码上
SPY="""(()=>{const f=CanvasRenderingContext2D.prototype.fillText;window.CDX=[];CanvasRenderingContext2D.prototype.fillText=function(s,x,y){if(this.canvas.width==1080){const m=this.measureText(s),t=this.getTransform();if(!t.b)window.CDX.push([s,x-m.actualBoundingBoxLeft,x+m.actualBoundingBoxRight,y])}return f.apply(this,arguments)}})()"""
def fc(start,chg={},base=(20,12,5,2,0,10,22),n=12,keys=None):
    """假预报：每天是 (高,低,降水%,天气码,毫米,风,阵风)；chg={去处:{日期:(...)}}，去处写 * 就是全部"""
    T=[day(start,i) for i in range(n)];out=[]
    for k in keys or NWK:
        V=[chg.get(k,{}).get(t,chg.get('*',{}).get(t,base)) for t in T];f=lambda j:[v[j] for v in V]
        out.append({'daily':{'time':T,'temperature_2m_max':f(0),'temperature_2m_min':f(1),'precipitation_probability_max':f(2),'weather_code':f(3),'precipitation_sum':f(4),'wind_speed_10m_max':f(5),'wind_gusts_10m_max':f(6)}})
    return out
site=lambda at,**k:json.dumps({'at':ms(at),'order':k.get('keys') or NWK,'data':fc(at[:10],**k)})
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    def ctx(sw='block',**k):
        k={'viewport':{'width':390,'height':844},**k};c=b.new_context(service_workers=sw,has_touch=True,is_mobile=True,reduced_motion='reduce',locale='zh-CN',timezone_id='Asia/Shanghai',permissions=['clipboard-read','clipboard-write'],**k);c.site=None;c.om=None;c.sh=[];c.hits=[]
        J=lambda r,x:r.fulfill(status=200,content_type='application/json',headers={'access-control-allow-origin':'*'},body=x if isinstance(x,str) else json.dumps(x))
        def st(r):c.sh.append(1);J(r,c.site) if c.site is not None else r.fulfill(status=404)
        def om(r):
            if 'wind_gusts' not in r.request.url:return r.abort()
            c.hits.append(r.request.url);J(r,c.om) if c.om is not None else r.abort()
        c.route('https://zhangnanai.com/**/weather.json',lambda r:r.abort());c.route('https://zhangnanai.com/**/weather-near.json',st);c.route('https://api.open-meteo.com/**',om);return c
    def at(c,cst,h='',u=U):
        g=c.new_page();g.set_default_timeout(6000);g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:400]));g.clock.set_fixed_time(Z(cst));g.goto(u+h);g.wait_for_timeout(450);return g
    T=lambda g,s:g.locator(s).first.inner_text().replace('\n',' ');E=lambda g,s:g.evaluate(s);N=lambda g,s:g.locator(s).count();w8=lambda g,t=120:g.wait_for_timeout(t)
    def enter(g,go=('hike',)):# 第一次打开：开始、点一个目的，先不建；要选好几个的，用「改常用」那一页
        g.click('[data-act=hi]');g.wait_for_selector('.sp');g.click(f'.sp [data-v={go[0]}]');w8(g);g.click('.sheet .x')
        if len(go)>1:
            E(g,"(scPick(false),null)")
            for k in go[1:]:g.click(f'.sp [data-v={k}]')
            g.click('.sp footer .wide')
        w8(g)
    card=lambda g,i:g.locator(f'.tb[data-v="{i}"]').get_attribute('aria-label') or ''# 首页大图里这一趟写了什么
    lab=lambda g,q:' '.join(e.get_attribute('aria-label') for e in g.locator(q).all())
    more=lambda g,v:(g.click('#shb'),g.click(f'.mor [data-v={v}]'),w8(g))
    bell=lambda g,q='#rem':(E(g,'(popAll(),bellS(),null)'),T(g,q),E(g,'(popAll(),null)'))[1]# 到点叫你里写了什么
    def new(g,s,pl='',a='',f='',x=''):
        E(g,"(()=>{popAll();nearB(null,'%s','%s'||undefined);%s;if('%s')NB.a='%s';if('%s')NB.f='%s';nbOk()})()"%(s,pl,x,a,a,f,f));w8(g);return E(g,'TR.id')
    c=ctx();g=at(c,'2026-12-28T10:00');NWK=E(g,'NWK');ck('名单：7 座城市加 30 个去处',len(NWK)==37 and NWK[0]=='shenzhen',NWK);c.close()
    # ---- 1 真预报 ----
    c=ctx();c.site=site('2026-12-28T06:17',chg={'wutong':{'2027-01-02':(9,4,10,3,0,20,45)},'shenzhen':{'2027-01-02':(18,11,10,3,0,10,20)}});g=at(c,'2026-12-28T10:00');ck('先读网站存的那份，不去找 Open-Meteo',c.sh and not c.hits,(c.sh,c.hits));enter(g)
    ck('选了爬山，先推荐爬山，挑合适的日子和去处',T(g,'.tc.on').startswith('推荐，') and '去爬山' in T(g,'.tc.on') and '适合去' in T(g,'.tc.on'),T(g,'.tc.on'));g.click('.scs [data-v=hike]');w8(g);r=T(g,'#nbr');g.click('#nbd [data-v="2027-01-02"]');r=T(g,'#nbr');ck('山上和市区分开','4 到 9 度' in r and '山上比市区低 9 度' in r and '阵风 6 级' in r,r);ck('今天也能选','今天' in T(g,'#nbd') and N(g,'#nbd button')==11,T(g,'#nbd'));ck('每天适不适合，念屏幕的也听得到',lab(g,'#nbd button').count('适合')+lab(g,'#nbd button').count('凑合')+lab(g,'#nbd button').count('别去')>=11,lab(g,'#nbd button'))
    g.click('.sheet .x');g.click('.scs .hc2');g.click('.hcl [data-v="@shanghai"]');w8(g);ck('换城市，推荐也换过去','佘山' in T(g,'.tc.on') and '去爬山' in T(g,'.tc.on'),T(g,'.tc.on'));g.click('.scs .hc2');g.click('.hcl [data-v="@hangzhou"]');w8(g);ck('那座城市没有整理好的去处，只推荐去干嘛',T(g,'.tc.on b')=='去爬山' and '选地方' in T(g,'.tc.on'),T(g,'.tc.on'));g.click('.scs .hc2');g.click('.hcl [data-v=shenzhen]');w8(g);ck('换回来也对',E(g,"plOf(SCN.hike,'shenzhen').map(k=>NPL[k].n)").count(T(g,'.tc.on b'))==1,T(g,'.tc.on'));g.click('.scs [data-v=hike]');g.click('#nbd [data-v="2027-01-02"]')
    g.click('[data-act=nbok]');w8(g);ck('清单按山上的天气配',E(g,"!!BASE.beanie===false&&!!BASE.gloves&&!!BASE.fleece&&BASE.shell.must==1"),E(g,'Object.keys(BASE).join()'));ck('为什么带写得对','山顶' in E(g,'BASE.shell.w') and '6 级' in E(g,'BASE.shell.w'),E(g,'BASE.shell.w'));ck('示例收起来了',E(g,"TRIPS.length==1&&!isD(TRIPS[0])"));g.click('#tt');w8(g);x=T(g,'.sheet .wxs p');ck('写明来源、授权和几点更新','Open-Meteo 的预报（CC BY 4.0）' in x and '12月28日 06:17 更新' in x,x);g.click('.sheet .x')
    # 自己写的去处用住的城市那份
    new(g,'hike',x="NB.to='';NB.pn='凤凰山'",a='2027-01-02');ck('自己写的去处，用市区的预报',E(g,"wx(TR.to,TR.a).hi")==18);E(g,"(nearB(TR.id),null)");w8(g);ck('写明是市区的','这是深圳市区的天气，山上还要冷几度' in T(g,'#nbr'),T(g,'#nbr'));g.click('.sheet .x');ck('没报错1',not g.er,g.er);g.close()
    g=at(c,'2026-12-28T12:30');n=len(c.sh);g.close();ck('3 小时内不重复看',n==1,n);g=at(c,'2026-12-28T14:00');ck('过了 3 小时再看',len(c.sh)==2);ck('重开还在，天气也在',E(g,"TRIPS.length==2&&wx('wutong','2027-01-02').hi==9&&wx('wutong','2027-01-02').live==1"));g.close();c.close()
    # 网站那份没有、太旧、坏的，就直接找 Open-Meteo；都没有就写还没有预报
    for n,s in(('没有',None),('放了三天',site('2026-12-25T06:17')),('不是 JSON','<html>'),('空的','null'),('顺序和条数对不上',json.dumps({'at':ms('2026-12-28T06:17'),'order':NWK[:5],'data':fc('2026-12-28')})),('时间是代码',site('2026-12-28T06:17').replace('2026-12-2','<img src=x>').replace('2027-0','<b>'))):
        c=ctx();c.site=s;c.om=fc('2026-12-28',base=(25,15,5,2,0,10,20));g=at(c,'2026-12-28T10:00');ck('网站那份'+n+'，直接找 Open-Meteo',len(c.hits)==1 and E(g,"wx('wutong','2027-01-02').hi")==25 and not g.er,(len(c.hits),g.er));c.close()
    q=None;c=ctx();c.om=fc('2026-12-28');g=at(c,'2026-12-28T10:00');q=c.hits[0];ck('一次取全部去处，山按高度取',q.split('elevation=')[1].split('&')[0].count(',')==36 and '944' in q.split('elevation=')[1].split('&')[0] and 'forecast_days=12' in q and '%2F' in q,q);c.close()
    c=ctx();c.site=site('2026-12-28T06:17',keys=NWK[:9]+['newplace']);g=at(c,'2026-12-28T10:00');ck('网站那份多几处少几处，认得的照用',E(g,"wx('%s','2027-01-02').live"%NWK[8])==1 and not E(g,"wx('%s','2027-01-02').live"%NWK[20]) and not g.er,g.er);c.close()
    c=ctx();g=at(c,'2026-12-28T10:00');enter(g,('hike','sea'));t=g.locator('.scs .sq small').all_inner_texts();ck('没连上天气，不瞎说合不合适',not any(w in x for x in t for w in('适合','凑合','别去')),t);ck('首页大图也写还没有预报','还没有预报' in T(g,'.tc.on') and '往年' in T(g,'.tc.on'),T(g,'.tc.on'));g.click('.scs [data-v=hike]');w8(g);r=T(g,'#nbr');ck('建的时候写天气还没取到','天气还没取到' in T(g,'#nbh') and '没预报' in r and '往年这时候' in r and '联网后再看' in r,(T(g,'#nbh'),r));ck('还是能建',N(g,'#nbd button')==11);g.click('[data-act=nbok]');w8(g);ck('按往年的配','清单按梧桐山往年' in T(g,'.toast'),T(g,'.toast'));tid=E(g,'TR.id');ck('城市名下面写还没有预报','还没有预报' in T(g,'#tt'),T(g,'#tt'));g.click('#tt');w8(g);ck('天气页也说没连上','没连上天气服务' in T(g,'.sheet'),T(g,'.sheet .wxs p'));ck('没报错2',not g.er,g.er);g.close()
    c.site=site('2026-12-28T12:17',base=(9,3,5,2,0,10,30));g=at(c,'2026-12-28T16:00');E(g,f"(openTrip('{tid}'),null)");w8(g);ck('后来连上了，没动过手的清单按预报重新配',E(g,"!!BASE.fleece&&TR.nw.d[0][8]==1&&TR.nw.d[0][0]==9"),E(g,'JSON.stringify(TR.nw)'));c.close()
    # 首页等到天气，格子自己换
    c=ctx();c.site=None;g=at(c,'2026-12-28T10:00');enter(g,('hike',));c.site=site('2026-12-28T06:17');E(g,"(wxTry=0,NE=0,getWx())");w8(g,500);t=g.locator('.scs .sq small').all_inner_texts();ck('天气到了，首页的格子跟着变',sum('适合' in x for x in t)>=4,t);c.close()
    # ---- 2 挑日子 ----
    c=ctx();c.site=site('2026-12-28T06:17',chg={'*':{'2026-12-30':(20,14,90,95,8,20,45),'2026-12-31':(20,14,40,95,.6,10,20),'2027-01-01':(18,14,80,63,12,10,20),'2027-01-02':(36,28,5,1,0,10,20),'2027-01-03':(20,12,5,2,0,30,66)}});g=at(c,'2026-12-28T10:00');enter(g);E(g,"(nearB(null,'hike','wutong'),null)")
    V=lambda s:(g.click(f'#nbd [data-v="{s}"]'),T(g,'#nbr'))[1]
    r=V('2026-12-30');ck('多半打雷，别去','别去' in r and '多半要打雷' in r and '先看当地气象台的预警' in r,r);r=V('2026-12-31');ck('可能打雷，凑合','凑合' in r and '可能打雷' in r,r);r=V('2027-01-01');ck('下雨，别去','别去' in r and '多半要下雨' in r,r);r=V('2027-01-02');ck('太热，别去','36 度，太热' in r,r);r=V('2027-01-03');ck('风太大，别去','阵风 8 级' in r and '别去' in r,r)
    g.fill('#nbo','2027-02-06');g.dispatch_event('#nbo','change');w8(g);r=T(g,'#nbr');ck('更远的日子自己挑，写往年和哪天换成预报','2月6日周六' in r and '往年这时候' in r and '离出发 11 天内会换成预报' in r and '没预报' in r,r);ck('挑的那天排在最后面，是选中的',E(g,"document.querySelector('#nbd [aria-checked=true]').dataset.v")=='2027-02-06');g.fill('#nbo','2026-12-20');g.dispatch_event('#nbo','change');w8(g);ck('过去的日子不认',E(g,'NB.a')=='2027-02-06');g.click('[data-act=nbok]');w8(g);ck('远的也能建','2/6' in T(g,'#tt') and '还没有预报' in T(g,'#tt'),T(g,'#tt'));g.click('#tt');w8(g);x=T(g,'.sheet .wxs p');ck('远的写明什么时候换成预报','离出发 11 天内换成预报' in x,x);ck('没报错3',not g.er,g.er);g.close()
    # 一点小雨：不会一边写适合、一边写有雨
    c2=ctx();c2.site=site('2026-12-28T06:17',chg={'*':{'2026-12-30':(20,14,20,51,.4,10,20),'2026-12-31':(20,14,20,61,2,10,20),'2027-01-01':(20,14,45,61,.6,10,20)}});h=at(c2,'2026-12-28T10:00');enter(h);E(h,"(nearB(null,'hike','wutong'),null)");X=[]
    for s in('2026-12-30','2026-12-31','2027-01-01'):h.click(f'#nbd [data-v="{s}"]');X.append(T(h,'#nbr'))
    ck('毛毛雨算阴天，下得到一毫米就算凑合','适合' in X[0] and '阴' in X[0] and '雨' not in X[0] and all('凑合' in x and '可能有小雨' in x for x in X[1:]),X);E(h,"(popAll(),nearB(null,'city','chaozhou'),null)");X=[]
    for s in('2026-12-30','2027-01-01'):h.click(f'#nbd [data-v="{s}"]');X.append(T(h,'#nbr'))
    ck('出游遇到小雨，照去，带把伞','带把伞' in X[1] and '适合' in X[1],X);h.click('[data-act=nbok]');w8(h);E(h,"(home(),null)");w8(h);ck('首页也这么说','带把伞' in T(h,'.tc.on'),T(h,'.tc.on'));h.click('.tb');w8(h);h.click('#tt');w8(h);ck('天气页不说不下雨','不下雨' not in T(h,'.sheet') and '带把伞' in T(h,'.sheet'),T(h,'.sheet'));ck('没报错3b',not h.er,h.er);c2.close()
    # 今天说走就走
    g=at(c,'2026-12-28T13:10');E(g,"(home(),nearB(null,'kids','lianhua'),null)");g.click('#nbd [data-v="2026-12-28"]');ck('今天去，出门时间往后挪到来得及',T(g,'#nbt')=='13:30',T(g,'#nbt'));g.click('#nbd [data-v="2026-12-29"]');ck('换到明天，回到平常的时间',T(g,'#nbt')==E(g,'NPL.lianhua.leave'),T(g,'#nbt'));g.click('#nbd [data-v="2026-12-28"]');g.click('[data-act=nbok]');w8(g);ck('今天的行程，直接从出门前开始',E(g,'S.k')=='door' and T(g,'#hb').replace(' ','')=='13:30出门' and '还有 20 分钟' in T(g,'#hs'),(E(g,'S.k'),T(g,'#hb'),T(g,'#hs')));ck('不会怪你昨晚漏了','昨晚' not in T(g,'#belt'),T(g,'#belt'));ck('过去的提醒不写进日历',E(g,"rems().every(k=>remAt(k)>nowH())&&rems().length>0"),E(g,'rems()'));E(g,"(home(),nearB(null,'hike','wutong'),null)");g.click('#nbd [data-v="2026-12-28"]');ck('今天太晚了，爬山说换一天','来不及' in T(g,'#nbl') and '今天太晚了，换一天' in T(g,'#nbl'),T(g,'#nbl'));g.close()
    g=at(c,'2026-12-28T18:20');E(g,"(home(),nearB(null,'kids'),null)");ck('傍晚以后不给选今天','今天' not in T(g,'#nbd') and N(g,'#nbd button')==10,T(g,'#nbd'));g.close();c.close()
    # 这天这里不行，同一个目的里别处行
    c=ctx();c.site=site('2026-12-28T06:17',chg={'wutong':{'2027-01-02':(12,8,90,63,9,10,20)}});g=at(c,'2026-12-28T10:00');enter(g);E(g,"(nearB(null,'hike','wutong'),null)");g.click('#nbd [data-v="2027-01-02"]');ck('给一个能去的地方','换成' in T(g,'#nbr .alt') and '这天适合' in T(g,'#nbr .alt'),T(g,'#nbr'));g.click('#nbr .alt');w8(g);ck('点一下就换过去，日子不变',E(g,"NB.to!='wutong'&&NB.a")=='2027-01-02',E(g,'NB.to+NB.a'));c.close()
    # ---- 3 天气变坏了 ----
    c=ctx();c.site=site('2026-12-28T06:17');g=at(c,'2026-12-28T10:00');enter(g);tid=new(g,'hike','wutong','2026-12-31');ck('建的时候没提',not E(g,'VD()'));E(g,"(stage('prep'),S.todo.map=true,hit(),save(),null)");g.close()
    c.site=site('2026-12-29T18:17',chg={'wutong':{'2026-12-31':(14,10,90,95,30,30,70)}});g=at(c,'2026-12-29T20:00');E(g,f"(openTrip('{tid}'),null)");w8(g);x=T(g,'#belt');ck('天气变坏了，先说一声','周四别去了，天气变了' in x and '要下大雨' in x and '换一天' in x,x);ck('三样都写上','打雷' in x and '阵风 8 级' in x,x);g.click('#belt [data-act=vdno]');w8(g);ck('还是去，就不再拦','别去了' not in T(g,'#belt') and '气象台' in T(g,'.toast'),T(g,'#belt'));g.close();g=at(c,'2026-12-29T20:30');E(g,f"(openTrip('{tid}'),null)");w8(g);ck('重开也不再拦','别去了' not in T(g,'#belt'),T(g,'#belt'));g.close()
    c.site=site('2026-12-30T06:17',chg={'wutong':{'2026-12-31':(38,30,0,1,0,10,20)}});g=at(c,'2026-12-30T09:00');E(g,f"(openTrip('{tid}'),null)");w8(g);x=T(g,'#belt');ck('换了个原因，再说一次','太热' in x and '别去了' in x,x);g.click('#belt [data-act=editrip]');w8(g);g.click('#nbd [data-v="2027-01-02"]');g.click('[data-act=nbok]');w8(g);ck('换了一天就好了','别去了' not in T(g,'#belt') and '1/2' in T(g,'#tt'),(T(g,'#belt'),T(g,'#tt')));ck('没报错4',not g.er,g.er);c.close()
    # 变冷：多出来的一样样问
    c=ctx();c.site=site('2026-12-28T06:17');g=at(c,'2026-12-28T10:00');enter(g);tid=new(g,'hike','wutong','2027-01-02');E(g,"(stage('night'),put('snack'),put('towel'),null)");w8(g,300);A=set(E(g,'all().map(i=>i.id)'));g.close();c.site=site('2027-01-01T06:17',chg={'wutong':{'2027-01-02':(5,0,5,3,0,20,45)}});g=at(c,'2027-01-01T20:30');E(g,f"(openTrip('{tid}'),null)");w8(g);x=T(g,'#belt');ck('变冷了，几样一起问','临时广播' in x and '也带上' in x and '登箱' not in x,x);g.click('#belt .go');w8(g,300);B=set(E(g,'all().map(i=>i.id)'));ck('都加进来，原来的都在',A<B and {'gloves','beanie'}<=B,B-A);ck('装好的没动',E(g,"on('snack')&&on('towel')&&!on('gloves')"));ck('没报错5',not g.er,g.er);c.close()
    # 出门以后：首页、首屏、发给对方的那张，都跟着真实的时间走
    c=ctx();c.site=site('2026-12-28T06:17');g=at(c,'2026-12-28T10:00');enter(g);i1=new(g,'hike','wutong','2027-01-02','07:30');i2=new(g,'camp','xichong','2027-01-09');g.close()
    for now,i,wh,hd,al,td in(('2027-01-02T07:00',i1,'今天 7:30 出门','去哪、几点回','我去梧桐山了','7:30出门 还有 30 分钟'),('2027-01-02T08:10',i1,'已经出门','去哪、几点回','我去梧桐山了','最晚14:50往回走 按计划 12:40，天黑 17:50'),('2027-01-02T13:00',i1,'已经出门','几点到家','往回走了','最晚14:50往回走 天黑 17:50，下山要 2 小时 30 分'),('2027-01-02T14:55',i1,'已经出门','几点到家','往回走了','16:10到家 离天黑还有'),('2027-01-02T16:40',i1,'该到家了','到家了','从梧桐山回来了','该到家了'),('2027-01-09T20:00',i2,'明天回来','去哪、几点回','周日 12:05 左右到家','10:30往回走 明天，12:05 左右到家'),('2027-01-10T10:20',i2,'今天回来','几点到家','往回走了','10:30往回走 天黑'),('2027-01-10T13:00',i2,'该到家了','到家了','从西涌回来了','该到家了')):
        c.site=site(now[:10]+'T06:17');g=at(c,now);x=card(g,i);ck(f'{now[5:]} 首页写着{wh}',wh in x,x);E(g,f"(openTrip('{i}'),cardW(),null)");g.wait_for_selector('.cdi.on');y=T(g,'.shc h2');z=g.locator('.cdi').get_attribute('alt');ck(f'{now[5:]} 卡片说的是{hd}',hd in y and al in z,(y,z));hh=T(g,'#hb')+' '+T(g,'#hs');ck(f'{now[5:]} 大字写着{td}',td in hh,hh);ck(f'{now[5:]} 没报错',not g.er,g.er);g.close()
    c.close()
    # 每座山走在路上：往回走的时间不能比到家还晚，最晚时间旁边写着照计划几点
    c=ctx();c.site=site('2026-12-28T06:17');g=at(c,'2026-12-28T10:00');enter(g);H=E(g,"Object.keys(NPL).filter(k=>NPL[k].turn).map(k=>[k,NPL[k].leave])");I=[(k,l,new(g,'hike',k,'2027-01-02',l)) for k,l in H];g.close();mn=lambda s:int(s[:-3])*60+int(s[-2:])
    for k,l,i in I:
        h=mn(l)+40;c.site=site('2027-01-02T06:17');g=at(c,f'2027-01-02T{h//60:02d}:{h%60:02d}');E(g,f"(openTrip('{i}'),null)");w8(g);hb,hs=T(g,'#hb').replace(' ',''),T(g,'#hs');P=E(g,"(()=>{const P=planOf(TR);return{by:tBy(P)&&hm(tBy(P)),go:hm(nGo(P)),home:hm(P.home)}})()");y=re.search(r'[\d:]+',hb).group(0);ck(f'{k} 走在路上，时间对得上',(hb==f"最晚{P['by']}往回走" and f"按计划 {P['go']}，天黑" in hs) if P['by'] else (hb==f"{P['go']}往回走" and f"{P['home']} 左右到家" in hs and mn(y)<mn(P['home'])),(hb,hs,P))
        E(g,"(summit(),null)");g.wait_for_timeout(120);q=T(g,'.np2 dl');z=re.findall(r'\d+:\d\d',q);ck(f'{k} 出发那张，往回走早于到家',len(z)==3 and mn(z[0])<mn(z[1])<mn(z[2]) or P['by'] and '最晚往回走' in q,q);ck(f'{k} 没报错',not g.er,g.er);g.close()
    c.close()
    # ---- 4 发给 TA ----
    c=ctx();c.site=site('2026-12-28T06:17',chg={'wutong':{'2027-01-02':(12,6,5,2,0,20,42)}});g=at(c,'2026-12-28T10:00');enter(g);new(g,'hike','wutong','2027-01-02','07:00',"NB.q='1.25'")
    E(g,"""(()=>{stage('night');C.own.push({id:'o'+Date.now(),n:'猫条<b>x</b>',s:'猫条<b>x</b>',w:'自己加的',bag:'pack',t:'night',img:'pouch',must:false});S.no.whistle=1;C.must.towel=true;C.t.trash='door';S.q.masks=2;C.note.aid='<img src=x onerror=window.XSS=1>';C.note.shell='在玄关柜"上"';(TR.todo||=[]).push(['t'+Date.now(),'喂<i>猫</i>','自己加的','喂<i>猫</i>']);S.hit=1;save();openTrip(TR.id);cardW()})()""");g.wait_for_selector('.cdi.on');x=T(g,'.shc');ck('说清楚带了几样',all(w in x for w in('加的 1 样','去掉的 1 样','改过的 3 样','2 张小纸条','1 件要办的事')),x);g.click('[data-act=cps]');w8(g);u=E(g,'navigator.clipboard.readText()').split('\n')[-1];print('  短途链接',len(u),'字');ck('链接是短途的，不长','#n=' in u and len(u)<900 and re.fullmatch(r'[\x21-\x7e]+',u) and u[-1].isalnum(),u);A=E(g,"JSON.stringify([TR.s,TR.to,TR.a,TR.b,TR.f,TR.q,all().map(i=>[i.n,i.q,i.must,i.t,i.bag].join()).sort(),TODO.map(t=>t[1]).sort()])")
    r=ctx();r.site=site('2026-12-28T06:17',base=(28,20,5,2,0,10,20));h=at(r,'2026-12-28T11:00','#'+u.split('#')[1]);w8(h);B=E(h,"JSON.stringify([TR.s,TR.to,TR.a,TR.b,TR.f,TR.q,all().map(i=>[i.n,i.q,i.must,i.t,i.bag].join()).sort(),TODO.map(t=>t[1]).sort()])");ck('对方点开，直接是同一趟、同一份清单',A==B,(A,B));ck('没去别的页',h.locator('#vt').is_visible() and not N(h,'.fs') and '一起到了' in T(h,'.toast'),T(h,'.toast'));ck('小纸条也在',E(h,"item('shell').note")=='在玄关柜"上"');E(h,"(stage('night'),S.sel='aid',rAll(),null)");w8(h);ck('外来的字不当代码跑',not E(h,'window.XSS') and not N(h,'#vt img[src=x]') and not N(h,'#vt b b'));ck('示例没留下',E(h,'TRIPS.length')==1);ck('选过爬山了，首页先摆爬山',E(h,'U.go.join()')=='hike');ck('没报错6',not h.er,h.er)
    E(h,"(put('snack'),null)");w8(h,300);h.close();h=at(r,'2026-12-28T12:00','#'+u.split('#')[1]);w8(h);ck('再点一次还是那一趟，装好的不动',E(h,'TRIPS.length')==1 and E(h,"on('snack')"));ck('网址上不留尾巴',E(h,'location.hash')=='');h.close();r.close()
    ck('自己点自己的链接，不当成 TA 的',(h:=at(c,'2026-12-28T12:00','#'+u.split('#')[1])) and E(h,'!TR.x') and '一起到了' not in T(h,'.toast'));h.close()
    # 自己定的目的、自己写的去处
    E(g,"""(()=>{popAll();U.hc='@hangzhou';SE={...JSON.parse(JSON.stringify(TPL.fish)),n:'夜钓',w:{rain:1,wind:1,sun:0,cold:1}};SE.it.push(['pouch','夜光漂',1,,,'cxx1']);SE.rm.push(['1n','给猫添水<b>']);seOk();NB.pn='千岛湖';NB.go=120;nbOk()})()""");w8(g);ck('自己定的建好了',T(g,'#tt b')=='千岛湖' and E(g,"TR.hc")=='@hangzhou');E(g,"(cardW(),null)");g.wait_for_selector('.cdi.on');g.click('[data-act=cps]');w8(g);u2=E(g,'navigator.clipboard.readText()').split('\n')[-1];A=E(g,"JSON.stringify([TR.pn,TR.go,TR.len,TR.hc,TR.f,scn(TR.s).n,all().map(i=>[i.n,i.must,i.t].join()).sort(),TODO.map(t=>t[1]),Object.values(STG).filter(s=>s.me).map(s=>s.n)])");g.click('.shc .x')
    r=ctx();r.site=site('2026-12-28T06:17');h=at(r,'2026-12-28T11:00','#'+u2.split('#')[1]);w8(h);B=E(h,"JSON.stringify([TR.pn,TR.go,TR.len,TR.hc,TR.f,scn(TR.s).n,all().map(i=>[i.n,i.must,i.t].join()).sort(),TODO.map(t=>t[1]),Object.values(STG).filter(s=>s.me).map(s=>s.n)])");ck('自己定的目的、去处、提醒都过去了',A==B,(A,B));ck('那边首页也有夜钓',(E(h,'(home(),null)'),w8(h),'夜钓' in T(h,'.scs'))[-1]);ck('没报错7',not h.er and not E(h,'window.XSS'),h.er);r.close()
    # 坏链接
    for n,s in(('截断了',u.split('#')[1][:-9]),('乱写的','n=abcdefgh0'),('空的','n='),('中间改了一个字',u.split('#')[1][:40]+'A'+u.split('#')[1][41:])):
        r=ctx();h=at(r,'2026-12-28T11:00','#'+s);w8(h,300);ck('坏链接不进清单：'+n,E(h,'TRIPS.every(isD)') and not h.er,(E(h,'TRIPS.length'),h.er));r.close()
    bad=E(g,"""[['s','<b>'],['s','work'],['a','2027-13-01'],['f','25:00'],['a','2026-12-01']].map(([k,v])=>{const j=ntag(TRIPS.find(t=>t.to=='wutong'));j[k]=v;return zip2(j)})""")
    for i,s in enumerate(bad):
        r=ctx();h=at(r,'2026-12-28T11:00','#n='+s);w8(h,300);ck(f'链接里的值不对就不建 {i}',E(h,'TRIPS.every(isD)') and not h.er,h.er);r.close()
    # ---- 5 卡片：每个目的、每种都画一遍，二维码读得出 ----
    g.close();g=c.new_page();g.set_default_timeout(8000);g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:400]));g.add_init_script(SPY);g.clock.set_fixed_time(Z('2026-12-28T10:00'));g.goto(U);w8(g,400)
    img=lambda:Image.open(io.BytesIO(base64.b64decode(E(g,"document.querySelector('.cdi').src").split(',')[1])))
    def small(im):im=im.convert('RGB').resize((640,960),Image.LANCZOS);o=io.BytesIO();im.save(o,'JPEG',quality=70);return Image.open(o)
    read=lambda im:[r.text for r in zxingcpp.read_barcodes(im)];bad=[];qb=[];wd=[];pk=E(g,"SCO.filter(k=>!SCN[k].far).flatMap(k=>Object.values(SCN[k].pl).flat().map(p=>[k,p]))");ck('30 个去处都有目的',len({x[1] for x in pk})==30,len(pk))
    E(g,"(U.hc='shenzhen',window.NC0=U.nc,U.nc={},window.T0=[...TRIPS],save(),null)");mine=E(g,"U.sc[0].id")
    for s,pl in pk+[(mine,'')]:
        E(g,"(home(),null)");new(g,s,pl,x="NB.hc=NPL[NB.to]?.hc||'shenzhen'" if pl else "NB.pn='千岛湖千岛湖千岛湖千岛'",f='' if pl!='nanshan' else '10:30')
        for k,w,pre in(('prep','',''),('prep','help',''),('door','peace',''),('door','peace','all().forEach(i=>S.st[i.id]=1),TODO.forEach(t=>S.todo[t[0]]=true),'),('back','','S.spot={0:1,1:1,2:1,3:1},')):
            E(g,f"(stage('{k}'),{pre}CDX=[],cardW('{w}'),null)");g.wait_for_selector('.cdi.on')
            for i in range(3):
                t=E(g,'CDX');n0=f'{pl or "自己定"} {E(g,"CD.k")}';qx=1080-48-44-226;bad+=[(n0,x) for x in t if x[1]<40 or x[2]>1040 or(1306<x[3]<1530 and x[1]<qx+4 and x[2]>qx-4)];al=''.join(x[0] for x in t)+T(g,'.shc')
                if re.search('undefined|NaN|null|登箱|起飞|安检|退房|护照',al):wd.append((n0,al))
                if k=='door' and pre=='' and('齐了' in al or '0/' in al.replace(' ','')):wd.append((n0,'没装完却说齐了',al))
                if i==0:
                    r=read(small(img()));u0=E(g,"CD.L.url||link(TR)")
                    if not r or not(r[0]==u0 or not pl and r[0].startswith(U+'#n=')):qb.append((n0,len(u0),r and r[0][:40]))
                E(g,'(CDX=[],cdNext(),null)');g.wait_for_function(f'CD.n=={i+2}&&CDX.length>12');w8(g,60)
            g.click('.shc .x')
        E(g,"(TRIPS=[...T0],null)")
    E(g,"(U.nc=NC0,TRIPS=T0,home(),save(),null)")
    ck('短途的卡片：字都在框里',not bad,bad[:8]);ck('短途的卡片：没有出差的话，没有坏字',not wd,wd[:4]);ck('压缩过的图，二维码也认得出',not qb,qb[:8])
    E(g,"(openTrip(TRIPS.find(t=>t.to=='wutong').id),stage('door'),CDX=[],cardW('peace'),null)");g.wait_for_selector('.cdi.on');t=E(g,'CDX.map(x=>x[0])');P0=E(g,"hm(planOf(TR).S.find(s=>s[1]=='往回走')[0])");ck('卡片上的往回走，和行程页写的一样',t[t.index('往回走')+1]==P0,(t,P0));g.click('.shc .x');ck('大冷天不提防晒霜',not E(g,"Object.keys(nkit({s:'kids',to:'shzoo',a:'2027-01-02',b:'2027-01-02',f:'09:00',q:'1',nw:{d:[[3,-4,5,'cloudy',0,10,20,3,1]],c:[3,-4]}})).includes('sunscreen')"));ck('没报错8',not g.er,g.er)
    # ---- 6 写进日历 ----
    tid=E(g,"(openTrip(TRIPS.find(t=>t.to=='wutong').id),TR.id)");w8(g);I=E(g,'ics(rems())');I1=I.replace('\r\n ','');L=I.split('\r\n');ck('每行不超过 75 字节',max(len(l.encode()) for l in L)<=75);ck('短途六条都写进去',I.count('BEGIN:VEVENT')==6 and I.count('BEGIN:VALARM')==6,I.count('BEGIN:VEVENT'));ck('该往回走了、报平安',all(w in I1 for w in('该往回走了（梧桐山）','到家了，给家里报个平安','没到山顶也往回走','今晚装背包，明天去梧桐山','7:00 出门去梧桐山')),re.findall('SUMMARY:.*',I1));ck('没有出差的话',not re.search('退房|装箱|保险柜|起飞|undefined|NaN',I1),re.findall('SUMMARY:.*',I1));tt=re.findall(r'DTSTART:(\w+)',I1);P0=E(g,"(()=>{const P=planOf(TR);return hm(P.turn-8)})()");ck('往回走的那条，时刻对得上',f"20270102T{P0.replace(':','')}00Z" in tt,(P0,tt));ck('链接是短途的',I1.count('#n=')>=12)
    E(g,"(openTrip(TRIPS.find(t=>t.pn=='千岛湖').id),null)");w8(g);I1=E(g,'ics(rems())').replace('\r\n ','');ck('自己定的提醒也写进日历','给猫添水' in I1 and '鱼饵放冰箱' in I1,re.findall('SUMMARY:.*',I1))
    # ---- 7 搬到另一台手机 ----
    E(g,"(openTrip(TRIPS.find(t=>t.to=='wutong').id),stage('night'),put('snack'),null)");w8(g,300);m=E(g,'mvL()');print('  搬家链接',len(m['url']),'字，',m['cut'],m['lost']);A=E(g,"JSON.stringify([TRIPS.filter(t=>!isD(t)).map(t=>[t.s,NPL[t.to]?t.to:t.pn,t.a,t.f]).sort(),U.sc.map(o=>o.n),U.hc,Object.keys(U.nc.hike.must).sort()])")
    r=ctx();r.site=site('2026-12-28T06:17');h=at(r,'2026-12-28T12:00','#m='+m['url'].split('#m=')[1]);w8(h,300);x=T(h,'.sheet');ck('先问一声，列出短途的名字','梧桐山' in x and '千岛湖' in x and '自己定的目的' in x,x);h.click('[data-act=mvy]');w8(h,400);B=E(h,"JSON.stringify([TRIPS.filter(t=>!isD(t)).map(t=>[t.s,NPL[t.to]?t.to:t.pn,t.a,t.f]).sort(),U.sc.map(o=>o.n),U.hc,Object.keys(U.nc.hike.must).sort()])");ck('行程、目的、城市、按目的记的清单都过去了',A==B,(A,B));ck('装到哪了也过去了',E(h,"(use(TRIPS.find(t=>t.to=='wutong')),on('snack'))"));ck('没报错9',not h.er,h.er);h.close();h=at(r,'2026-12-28T12:10');ck('重开还在',E(h,'TRIPS.length')==E(g,'TRIPS.filter(t=>!isD(t)).length') and not h.er,(E(h,'TRIPS.length'),h.er));r.close();ck('没报错10',not g.er,g.er);c.close()
    # ---- 8 微信里 ----
    c=ctx(user_agent=WXI);c.site=site('2026-12-28T06:17');g=at(c,'2026-12-28T10:00');enter(g,('camp',));new(g,'camp','xichong');E(g,"(calW(),null)");w8(g);u=E(g,'location.href');ck('微信里换浏览器写日历，短途跟着走','#n=' in u and u.endswith('.cal') and '在浏览器打开' in T(g,'.sheet'),u);E(g,'(popAll(),cardW(),null)');g.wait_for_selector('.cdi.on');ck('微信里长按图片','长按上面的图' in T(g,'.shc') and not N(g,'[data-act=cdsend]'));c2=ctx();c2.site=site('2026-12-28T06:17');h=at(c2,'2026-12-28T10:05','#'+u.split('#')[1]);w8(h,300);ck('浏览器里打开，直接到写日历',T(h,'#tt b')=='西涌' and '写进手机日历' in T(h,'.sheet h2'),T(h,'#tt'));ck('没报错11',not g.er and not h.er,(g.er,h.er));c2.close();c.close()
    # ---- 9 从 1.7 升上来 ----
    c=ctx();c.site=site('2026-12-28T06:17');g=c.new_page();g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:400]));g.add_init_script("""if(!localStorage.getItem('aichuxing-1.6'))localStorage.setItem('aichuxing-1.6',JSON.stringify({C:{must:{towel:1},no:{pen:'a'},bag:{},t:{},n:{},note:{pills:'自己写的'},own:[]},U:{in:'微信',seen:true,cities:['tokyo','dubai'],hotel:{},snd:true,va:false,vo:true,un:{},st:{tokyo:'2026-11-02'},me:'abcde'},TRIPS:[{id:'t1',to:'tokyo',a:'2027-01-04',b:'2027-01-07',k:'work',f:'10:00',w:[9,2,20,0]}],P:{t1:{k:'prep',st:{},todo:{visa:true},no:{},own:[],late:{},q:{},pos:{},tab:'todo',lid:false,sel:null,umb:2,n:0,run:0,last:0,spot:{},ph:0,un:{},pass:false,mdone:false,fin:false,hit:1,al:[],wno:{},rem:{prep:1,night:1,door:1,back:1},tm:{}}}}))""");g.clock.set_fixed_time(Z('2026-12-28T10:00'));g.goto(U);w8(g,500);ck('1.7 的数据接着用',E(g,"TRIPS.length==1&&C.note.pills=='自己写的'&&U.st.tokyo&&U.vo") and '东京' in T(g,'.tc.on'),T(g,'#vh')[:200]);ck('有自己的行程，再建一趟摆一排',N(g,'.sc4 .sm1')==4 and '适合' in T(g,'.scs'),T(g,'.scs'));g.click('.scs [data-act=scall]');w8(g);ck('点全部，九格都在',N(g,'.sct.in .sq')==9 and '适合' in T(g,'.sct.in'),T(g,'.sct.in'));g.click('.sct.in [data-v=kids]');w8(g);g.click('[data-act=nbok]');w8(g);ck('老用户也能建短途',E(g,'TRIPS.length')==2 and T(g,'#tt b')=='莲花山公园',T(g,'#tt'));g.reload();w8(g,500);ck('重开两趟都在',E(g,"TRIPS.length==2&&(use(TRIPS[0]),S.todo.visa)") and not g.er,g.er);c.close()
    # ---- 10 没网：这段用的是真的时间，假预报也从今天起 ----
    D=tempfile.mkdtemp();R=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
    for f in os.listdir(R):
        if f not in('.git','source','node_modules'):(shutil.copytree if os.path.isdir(f'{R}/{f}') else shutil.copy)(f'{R}/{f}',f'{D}/{f}')
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D));threading.Thread(target=s.serve_forever,daemon=True).start();u=f'http://localhost:{s.server_port}/'
    c=ctx('allow');c.site=site((d.datetime.now(d.timezone.utc)+d.timedelta(hours=7)).strftime('%Y-%m-%dT%H:%M'));g=c.new_page();g.set_default_timeout(9000);g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:400]));g.goto(u);w8(g,400);E(g,"document.querySelectorAll('.fs').length");g.click('[data-act=hi]');g.wait_for_selector('.sp');g.click('.sp [data-v=hike]');w8(g,200);g.click('.sheet .x');w8(g,200);E(g,"(U.hc='@guangzhou',save(),nearB(null,'hike','baiyun'),nbOk(),null)")
    for _ in range(120):
        w8(g,500)
        if E(g,"oflKeys().then(()=>oflOk()&&oflN())"):break
    F=E(g,'nearF()');ck('短途要用的都存好了',E(g,'oflN()'),E(g,'nearF().filter(f=>!OFF0.has(f))'));ck('只存用得上的：住的城市的小图、去的那一处的大图','n/baiyun.webp' in F and 'n/huolu-s.webp' in F and 'n/huolu.webp' not in F and 'n/wutong.webp' not in F and any(x.startswith('voice-near') for x in F),F);E(g,'oflSize()');w8(g,300);E(g,'(oflS2(),null)');w8(g,300);x=T(g,'.sheet');ck('没网也能用那页写着短途','短途' in x and '照片和户外用品图存好了' in x,x);print('  占',x[x.find('一共'):x.find('一共')+16]);tid=E(g,'TR.id');g.close();s.shutdown();s.server_close()
    g=c.new_page();g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:400]));c.site=None;g.goto(u);w8(g,900);ck('断网能打开',g.locator('#vh').is_visible() and '白云山' in T(g,'#vh'),T(g,'body')[:100]);E(g,f"(openTrip('{tid}','night'),null)");w8(g,500);im=E(g,"[...document.querySelectorAll('#vt img')].filter(i=>i.complete&&!i.naturalWidth).map(i=>i.src)");ck('断网时户外用品图都在',not im,im);ck('大图也在',E(g,"fetch(BG.baiyun[0][0]+'.webp').then(r=>r.ok,()=>false)"));ck('短途的录音也在',E(g,"fetch(VFN).then(r=>r.ok,()=>false)"));E(g,"(put('snack'),null)");w8(g,300);ck('断网照样能装',E(g,"on('snack')"));ck('天气用存下来的那份',E(g,"wx('baiyun',TR.a).live")==1);ck('没报错12',not g.er,g.er);c.close();shutil.rmtree(D,ignore_errors=True)
    b.close()
print(f'{ok} 项通过，{no} 项没过');sys.exit(1 if no else 0)
