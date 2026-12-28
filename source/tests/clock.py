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
    def guest(g):g.click('.lgb .lk2');g.click('.sp footer .lk2');g.click('.pk:not(.sp) footer .lk2');g.wait_for_timeout(200)
    # 第一次打开
    c=ctx();g=at(c,'2026-12-25T14:46');ck('登录页写明只是体验流程','体验流程' in T(g,'.lgn') and '只在这台手机上' in T(g,'.lgn'));guest(g);ck('示例行程是明天出发','明天 14:20 起飞' in T(g,'.tc') and '12月26日到12月30日' in T(g,'.tc'),T(g,'.tc'));ck('首页是真实时间','那边 10:46' in T(g,'.tc'),T(g,'.tc'))
    g.click('.tc');g.wait_for_timeout(300);ck('两地时间是现在',T(g,'#ta')=='深圳 周五 14:46' and T(g,'#tb')=='迪拜 周五 10:46',T(g,'#ta')+T(g,'#tb'));ck('下次提醒是今晚','今晚 21:00 叫你' in T(g,'#nx'),T(g,'#nx'));ck('停在前一晚',g.evaluate('S.k')=='night')
    n0=g.evaluate('cnt().in')
    for _ in range(3):g.click('#belt .go');g.wait_for_timeout(60)
    g.wait_for_timeout(400);n1=g.evaluate('cnt().in');ck('装了三样',n1==n0+3,(n0,n1))
    g.click('.dock [data-v=back]');g.wait_for_timeout(200);ck('看返程时两边对调',T(g,'#ta')=='迪拜 周五 10:46' and T(g,'#tb')=='深圳 周五 14:46' and '5 天后返程' in T(g,'#td'),T(g,'#ta')+T(g,'#tb')+T(g,'#td'))
    g.wait_for_timeout(300);g.close();g=at(c,'2026-12-25T22:30');ck('关掉再开，进度还在',f'已带 {n1}' in T(g,'.tc .ft') and g.locator('.fs.lg').count()==0,T(g,'.tc .ft'));g.click('.tc');g.wait_for_timeout(200);ck('回到真实的那一步',g.evaluate('S.k')=='night' and g.evaluate('cnt().in')==n1);ck('过了 21 点，提醒说明早','明早 9:20 叫你' in T(g,'#nx'),T(g,'#nx'));ck('没报错1',not g.er,g.er)
    # 建一趟真的
    g.click('.hub');g.click('.hub');g.click('.sct.in [data-v=work]');g.click('.sm .wn[data-v=barcelona]') if g.locator('.sm .wn[data-v=barcelona]').count() else None
    g.evaluate("(NT.a='2027-01-04',NT.b='2027-01-07',NT.f='14:00',rCal(),null)");g.click('[data-act=ntok]');g.wait_for_timeout(400);tid=g.evaluate('TR.id');ck('新行程从零开始',g.evaluate("[S.k,todoLeft()==TODO.length,cnt().in].join()")=='prep,true,0',g.evaluate("[S.k,todoLeft(),TODO.length,cnt().in].join()"));ck('写着几天后','10 天后起飞' in T(g,'#td'),T(g,'#td'));ck('下次提醒写日期','1/1 20:00 叫你' in T(g,'#nx') or '20:00 叫你' in T(g,'#nx'),T(g,'#nx'));print('  新行程',T(g,'#tt'),'|',T(g,'#nx'))
    g.click('.mon [data-act=todo]');g.click('.dock [data-v=night]');g.wait_for_timeout(200);ck('前一晚也是空箱子',g.evaluate('cnt().in')==0);ck('还早，不说明早','明早' not in T(g,'#belt') and '出门前' in T(g,'#belt'),T(g,'#belt'));g.click('#belt .go');g.wait_for_timeout(500);g.close()
    for cst,k,w in(('2026-12-31T10:00','prep','4 天后起飞'),('2027-01-03T19:00','night','明天 14:00 起飞'),('2027-01-04T08:00','door','今天 14:00 起飞'),('2027-01-04T16:00','back','3 天后返程'),('2027-01-06T09:00','back','明天返程'),('2027-01-07T09:00','back','今天返程')):
        g=at(c,cst);g.evaluate(f"(openTrip('{tid}'),null)");g.wait_for_timeout(200);ck(f'{cst} 停在 {k}',g.evaluate('S.k')==k,g.evaluate('S.k'));ck(f'{cst} 写着 {w}',w in T(g,'#td'),T(g,'#td'));ck(f'{cst} 装过的还在',g.evaluate('cnt().in')==1,g.evaluate('cnt().in'));g.click('.hub');g.wait_for_timeout(200);ck(f'{cst} 首页有这趟',g.locator(f'.tc[data-v="{tid}"]').count()==1);ck(f'{cst} 没报错',not g.er,g.er);g.close()
    g=at(c,'2027-01-09T09:00');ck('回来以后首页收起这趟',g.locator(f'.tc[data-v="{tid}"]').count()==0 and '明天 14:20 起飞' in T(g,'.tc'),T(g,'.tc'));g.close()
    # 换季、跨年、零点
    for cst in('2027-04-18T00:03','2027-07-05T12:00','2027-10-31T23:58','2028-02-28T08:00'):
        c2=ctx();g=at(c2,cst);guest(g);g.click('.tc');g.wait_for_timeout(200);ta=T(g,'#ta');ck(cst+' 时间对',ta.endswith(cst[11:]),ta)
        for k in('prep','door','back','night'):
            g.click(f'.dock [data-v={k}]');g.wait_for_timeout(120);x=g.evaluate("document.querySelector('#vt').innerText");ck(f'{cst} {k} 没有坏字',not any(w in x for w in('undefined','NaN','null','Invalid')))
        g.click('.tz');g.wait_for_timeout(200);g.click('.ov .x');g.click('.dock [data-v=night]');g.evaluate("(document.querySelector('#vt .bd').scrollIntoView(),null)");ck(cst+' 没报错',not g.er,g.er);c2.close()
    # 钟在走
    c3=ctx();g=at(c3,'2026-12-25T14:46',True);g.clock.run_for(2000);guest(g);g.clock.run_for(65000);ck('首页的钟在走','那边 10:47' in T(g,'.tc') or '那边 10:48' in T(g,'.tc'),T(g,'.tc'));g.click('.tc');g.clock.run_for(65000);ck('行程页的钟在走',T(g,'#ta').split()[-1] in('14:48','14:49'),T(g,'#ta'));c3.close()
    # 微信里新剪贴板接口被拦
    WX='Mozilla/5.0 (Linux; Android 15; 23127PN0CC Build/AQ3A; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/130.0.6723.103 Mobile Safari/537.36 XWEB/1300333 MMWEBSDK/20260901 MicroMessenger/8.0.64.2900 WeChat/arm64 Weixin NetType/WIFI Language/zh_CN ABI/arm64'
    c4=ctx(WX);c4.add_init_script("if(navigator.clipboard)navigator.clipboard.writeText=()=>Promise.reject(new Error('blocked'));delete window.speechSynthesis");g=at(c4,'2026-12-25T20:00');guest(g);g.evaluate("(drv('shanghai',0),null)");g.wait_for_timeout(200);ck('微信里能复制地名',g.evaluate('navigator.clipboard.readText()')=='外滩' and '复制好了' in T(g,'.toast'),T(g,'.toast'))
    g.click('.tc');g.evaluate("(lock('door'),null)");g.wait_for_timeout(100);g.click('.lk [data-act=say]');g.wait_for_timeout(300);ck('没有朗读功能也不报错',not g.er,g.er);c4.close()
    b.close()
print(ok,'项通过，',no,'项没过')
