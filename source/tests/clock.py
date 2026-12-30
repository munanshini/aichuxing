"""真实日期和时钟下的检查：每次都用一个假的「现在」，看页面说得对不对。python3 clock.py [网址]"""
import re,sys,json
from playwright.sync_api import sync_playwright
U=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8000/'
ok=no=0
def ck(n,c,x=''):
    global ok,no
    if c:ok+=1
    else:no+=1;print('✗',n,str(x)[:300])
def utc(cst):  # 深圳时间 → 毫秒
    import datetime as d;return (d.datetime.fromisoformat(cst)-d.timedelta(hours=8)).replace(tzinfo=d.timezone.utc)
with sync_playwright() as p:
    b=p.chromium.launch()
    def ctx(ua=None,**k):
        c=b.new_context(service_workers='block',viewport={'width':390,'height':700},has_touch=True,is_mobile=True,reduced_motion='reduce',locale='zh-CN',permissions=['clipboard-read','clipboard-write'],**({'user_agent':ua} if ua else {}),**k);c.route(re.compile('api.open-meteo.com|weather[a-z-]*.json'),lambda r:r.abort());return c
    def at(c,cst,ins=False):
        g=c.new_page();g.set_default_timeout(5000);g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:300]));g.on('response',lambda r:g.er.append(f'{r.status} {r.url}') if r.status>=400 else None)
        g.clock.install(time=utc(cst)) if ins else g.clock.set_fixed_time(utc(cst));g.goto(U);g.wait_for_timeout(500);return g
    T=lambda g,s:g.locator(s).first.inner_text().replace('\n',' ')
    def guest(g):g.click('[data-act=hi]');g.click('[data-act=spno]');g.wait_for_timeout(200)
    demo=lambda g:g.click('[data-act=demo]')# 示例不上首页，从「先看一趟示例」点进去
    card=lambda g,i:g.locator(f'.tb[data-v="{i}"]').get_attribute('aria-label') or ''# 首页大图里这一趟写了什么，读屏念的也是这句
    def bell(g):g.click('#shb');t=T(g,'.mor [data-v=bell]');g.click('.sheet .x');return t
    def nxt(g):g.click('#shb');g.click('.mor [data-v=bell]');g.wait_for_timeout(60);t=g.evaluate("[...document.querySelectorAll('#rem li')].map(e=>+e.innerText.includes('下一次')).join('')");g.click('.sheet .x');return t# 几条提醒里哪条写着「下一次」（示例填了返程几点走，有五条）
    # 第一次打开
    c=ctx();g=at(c,'2026-12-25T14:46');ck('不登录也能用写在前面','不用登录也能用' in T(g,'.lgn') and '只存在这台手机上' in T(g,'.lgn'),T(g,'.lgn'));g.click('[data-act=relogin]');ck('登录页写明只是体验流程','体验流程' in T(g,'.lgn') and '只在这台手机上' in T(g,'.lgn'));g.close();g=at(c,'2026-12-25T14:46');guest(g);ck('还没有行程，大图推荐一处',T(g,'.tc.on').startswith('推荐，明天去爬山') and '还没有预报' in T(g,'.tc.on'),T(g,'.tc.on'));ck('示例行程是明天出发',g.evaluate("within(TRIPS.find(isD),()=>STG.night.fly)")=='明天 14:20 起飞' and g.evaluate("(t=>t.a+t.b)(TRIPS.find(isD))")=='2026-12-262026-12-30')
    demo(g);g.wait_for_timeout(300);ck('当地时间是现在',T(g,'#tt')=='迪拜 当地 10:46，慢 4 小时',T(g,'#tt'));ck('下次提醒是今晚','今晚 21:00 叫你' in bell(g),bell(g));ck('「下一次」标在今晚那条',nxt(g)=='01000',nxt(g));ck('停在前一晚',g.evaluate('S.k')=='night');ck('大字说还差几样必带','样必带' in T(g,'#hb') and '明天 10:20 出门' in T(g,'#hs'),(T(g,'#hb'),T(g,'#hs')))
    n0=g.evaluate('cnt().in')
    for _ in range(3):g.click('#belt .go');g.wait_for_timeout(60)
    g.wait_for_timeout(400);n1=g.evaluate('cnt().in');ck('装了三样',n1==n0+3,(n0,n1))
    g.click('.tbt[data-v=back]');g.wait_for_timeout(200);ck('看返程时换成家里的时间',T(g,'#tt')=='迪拜 深圳 14:46，快 4 小时' and T(g,'#hb')=='退房前看4处' and '16:10 起飞' in T(g,'#hs'),T(g,'#tt')+T(g,'#hs'))
    g.wait_for_timeout(300);g.close();g=at(c,'2026-12-25T22:30');ck('关掉再开，直接到首页',g.locator('.fs.lg').count()==0 and T(g,'.tc.on').startswith('推荐，'),T(g,'.tc.on'));demo(g);g.wait_for_timeout(200);ck('关掉再开，进度还在',g.locator('#wins i.on').count()==n1,g.locator('#wins i.on').count());g.wait_for_timeout(200);ck('回到真实的那一步',g.evaluate('S.k')=='night' and g.evaluate('cnt().in')==n1);ck('过了 21 点，提醒说明早','明早 9:20 叫你' in bell(g),bell(g));ck('「下一次」挪到明早那条',nxt(g)=='00100',nxt(g));ck('没报错1',not g.er,g.er)
    # 建一趟真的
    g.click('#bk1');g.click('.hub');g.click('.sct.in [data-v=work]');g.click('.sm .wn[data-v=barcelona]') if g.locator('.sm .wn[data-v=barcelona]').count() else None
    g.evaluate("(NT.a='2027-01-04',NT.b='2027-01-07',NT.f='14:00',rCal(),null)");g.click('[data-act=ntok]');g.wait_for_timeout(400);tid=g.evaluate('TR.id');ck('新行程从零开始',g.evaluate("[S.k,todoLeft()==TODO.length,cnt().in].join()")=='prep,true,0',g.evaluate("[S.k,todoLeft(),TODO.length,cnt().in].join()"));ck('写着哪天几点出门',T(g,'#hs')=='1月4日 10:00 出门',T(g,'#hs'));ck('下次提醒写日期','1/1 20:00 叫你' in bell(g),bell(g));ck('还早，「下一次」标在第一条',nxt(g)=='1000',nxt(g));print('  新行程',T(g,'#tt'),'|',T(g,'#hb'),'|',bell(g));g.click('#bk1');ck('首页写着几天后','10 天后起飞' in card(g,tid) and '10 天后起飞' in T(g,'.tc.on'),card(g,tid));ck('大图只放自己的这一趟',g.evaluate('TL.join()')==tid and not g.locator('.pgs').count(),g.evaluate('TL.join()'));g.click(f'.tb[data-v="{tid}"]')
    g.click('.mon [data-act=todo]');g.click('.tbt[data-v=night]');g.wait_for_timeout(200);ck('前一晚也是空箱子',g.evaluate('cnt().in')==0);ck('还早，不说明早','明早' not in T(g,'#belt') and '出门前' in T(g,'#belt'),T(g,'#belt'));g.click('#belt .go');g.wait_for_timeout(500);g.close()
    # 大字跟着时间换：要办的、还差的、几点出门、家里几点、退房前
    for cst,k,w,hb,hs in(('2026-12-31T10:00','prep','4 天后起飞','件事要办','周一 10:00 出门'),('2027-01-03T19:00','night','明天 14:00 起飞','样必带','明天 10:00 出门'),('2027-01-04T08:00','door','今天 14:00 起飞','10:00出门','还有 2 小时'),('2027-01-04T10:20','door','今天 14:00 起飞','该出门了','原定 10:00'),('2027-01-04T16:00','back','3 天后返程','深圳16:00','比这边快 7 小时'),('2027-01-06T03:00','back','2 天后返程','深圳03:00','家里正在睡觉'),('2027-01-07T09:00','back','今天返程','退房前看4处','今天')):
        g=at(c,cst);ck(f'{cst} 首页写着 {w}',w in card(g,tid) and w in T(g,'.tc.on'),(card(g,tid),T(g,'.tc.on')));g.evaluate(f"(openTrip('{tid}'),null)");g.wait_for_timeout(200);ck(f'{cst} 停在 {k}',g.evaluate('S.k')==k,g.evaluate('S.k'));ck(f'{cst} 大字 {hb}',hb in T(g,'#hb').replace(' ',''),T(g,'#hb'));ck(f'{cst} 小字 {hs}',hs in T(g,'#hs'),T(g,'#hs'));ck(f'{cst} 装过的还在',g.evaluate('cnt().in')==1,g.evaluate('cnt().in'));ck(f'{cst} 没报错',not g.er,g.er);g.close()
    # 在当地：先看附近，想看返程四处再点
    g=at(c,'2027-01-05T12:00');g.evaluate(f"(openTrip('{tid}'),null)");g.wait_for_timeout(200);ck('在当地先摆附近四处',g.locator('.lcs button').count()==g.evaluate('Math.min(4,PL.barcelona.length)') and '四处看看' in T(g,'#belt') and '往年这时候' in T(g,'#belt'),T(g,'#belt'));g.click('.lcs button >> nth=1');g.wait_for_timeout(200);ck('点一处就到那一处',g.locator('#vp:visible').count()==1 and g.locator('#vp .pc.on').get_attribute('data-i')=='1',g.locator('#vp .pc.on').get_attribute('data-i'));g.click('#vp .bk0');g.click('#mon [data-act=spots]');g.wait_for_timeout(100);ck('也能提前看返程四处',g.locator('.spots button').count()==4);g.click('#bk1');ck('首页说到当地看看','看' in card(g,tid),card(g,tid));ck('没报错2',not g.er,g.er);g.close()
    g=at(c,'2027-01-09T09:00');ck('回来以后首页收起这趟，换成推荐',g.locator(f'.tb[data-v="{tid}"]').count()==0 and T(g,'.tc.on').startswith('推荐，') and '巴塞罗那' not in T(g,'.tc.on'),T(g,'.tc.on'));ck('刚回来的城市先不推荐','巴塞罗那' not in ' '.join(e.get_attribute('aria-label') for e in g.locator('.tb').all()));ck('用过的人不再摆示例那一行',not g.locator('[data-act=demo]').count());g.close()
    # 国内行程：必带的都是当天才拿的，前一晚不能一样没装就说必带齐了
    c5=ctx();g=at(c5,'2026-12-28T10:00');guest(g);g.evaluate("(home(),trip(null,'shanghai'),NT.a='2027-01-04',NT.b='2027-01-07',NT.f='07:30',ntOk(),null)");g.wait_for_timeout(200);tid2=g.evaluate('TR.id');g.wait_for_timeout(300);g.close();g=at(c5,'2027-01-03T20:30');g.evaluate(f"(openTrip('{tid2}'),null)");g.wait_for_timeout(200);x=T(g,'#hb').replace(' ','')+' '+T(g,'#hs');ck('国内行程前一晚说还差几样','还差' in x and '必带的' in x and '装' in x and '齐了' not in x,x);ck('没有时差，写日期',T(g,'#tt')=='上海 1/4 到 1/7',T(g,'#tt'));g.close()
    g=at(c5,'2027-01-05T12:00');g.evaluate(f"(openTrip('{tid2}'),null)");g.wait_for_timeout(200);ck('没有时差的，在当地说还有几天回来',T(g,'#hb').replace(' ','')=='还有2天回来' and '返程' in T(g,'#hs'),T(g,'#hb'));ck('没报错3',not g.er,g.er);c5.close()
    # 换季、跨年、零点。迪拜一年到头慢 4 小时
    for cst,lo in(('2027-04-18T00:03','20:03'),('2027-07-05T12:00','08:00'),('2027-10-31T23:58','19:58'),('2028-02-28T08:00','04:00')):
        c2=ctx();g=at(c2,cst);guest(g);demo(g);g.wait_for_timeout(200);ta=T(g,'#tt small');ck(cst+' 时间对',ta==f'当地 {lo}，慢 4 小时',ta)
        for k in('prep','door','back','night'):
            g.click(f'.tbt[data-v={k}]');g.wait_for_timeout(120);x=g.evaluate("document.querySelector('#vt').innerText");ck(f'{cst} {k} 没有坏字',not any(w in x for w in('undefined','NaN','null','Invalid')))
        g.click('#tt');g.wait_for_timeout(200);g.click('.ov .x');g.click('.tbt[data-v=night]');g.evaluate("(there(),null)");g.wait_for_timeout(150);x=T(g,'#vp');ck(cst+' 到当地没有坏字',not any(w in x for w in('undefined','NaN','null','Invalid')));ck(cst+' 没报错',not g.er,g.er);c2.close()
    # 钟在走
    c3=ctx();g=at(c3,'2026-12-25T14:46',True);g.clock.run_for(2000);guest(g);demo(g);t0=T(g,'#tt small');g.clock.run_for(65000);t1=T(g,'#tt small');ck('行程页的钟在走',t0!=t1 and t1.split('，')[0][-5:] in('10:47','10:48'),(t0,t1));g.evaluate("(there(),null)");g.clock.run_for(65000);ck('到当地那页的钟也在走',T(g,'#vp .ch .num') in('10:48','10:49'),T(g,'#vp .ch .num'));c3.close()
    # 微信里新剪贴板接口被拦
    WX='Mozilla/5.0 (Linux; Android 15; 23127PN0CC Build/AQ3A; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/130.0.6723.103 Mobile Safari/537.36 XWEB/1300333 MMWEBSDK/20260901 MicroMessenger/8.0.64.2900 WeChat/arm64 Weixin NetType/WIFI Language/zh_CN ABI/arm64'
    c4=ctx(WX);c4.add_init_script("if(navigator.clipboard)navigator.clipboard.writeText=()=>Promise.reject(new Error('blocked'));delete window.speechSynthesis");g=at(c4,'2026-12-25T20:00');guest(g);g.evaluate("(drv('shanghai',0),null)");g.wait_for_timeout(200);ck('微信里能复制地名',g.evaluate('navigator.clipboard.readText()')=='外滩' and '复制好了' in T(g,'.toast'),T(g,'.toast'))
    demo(g);g.evaluate("(lock('door'),null)");g.wait_for_timeout(100);g.click('.lk [data-act=say]');g.wait_for_timeout(300);ck('没有朗读功能也不报错',not g.er,g.er);c4.close()
    b.close()
print(ok,'项通过，',no,'项没过')
