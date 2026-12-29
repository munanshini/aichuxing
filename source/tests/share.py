"""分享页的检查：行程链接、日历文件、微信里的替代办法、说话实不实在。python3 share.py [网址]"""
import re,sys,datetime as d,urllib.parse as up
from icalendar import Calendar
from playwright.sync_api import sync_playwright
U=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8000/';ok=no=0
SAF='Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.1 Mobile/15E148 Safari/604.1'
AND='Mozilla/5.0 (Linux; Android 16; Pixel 10) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Mobile Safari/537.36'
WXA='Mozilla/5.0 (Linux; Android 15; 23127PN0CC Build/AQ3A; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/130.0.6723.103 Mobile Safari/537.36 XWEB/1300333 MMWEBSDK/20260901 MicroMessenger/8.0.64.2900 WeChat/arm64 Weixin NetType/WIFI Language/zh_CN ABI/arm64'
WXI='Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.64(0x18004034) NetType/WIFI Language/zh_CN'
def ck(n,c,x=''):
    global ok,no
    if c:ok+=1
    else:no+=1;print('✗',n,str(x)[:400])
Z=lambda s:(d.datetime.fromisoformat(s)-d.timedelta(hours=8)).replace(tzinfo=d.timezone.utc)
with sync_playwright() as p:
    b=p.chromium.launch()
    def ctx(ua=AND):
        c=b.new_context(service_workers='block',viewport={'width':390,'height':700},has_touch=True,is_mobile=True,reduced_motion='reduce',locale='zh-CN',user_agent=ua,permissions=['clipboard-read','clipboard-write'],accept_downloads=True);c.route(re.compile('api.open-meteo.com|weather[a-z-]*.json'),lambda r:r.abort());return c
    def at(c,cst,h=''):
        g=c.new_page();g.set_default_timeout(6000);g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:300]));g.on('response',lambda r:g.er.append(f'{r.status} {r.url}') if r.status>=400 else None)
        g.clock.set_fixed_time(Z(cst));g.goto(U+h);g.wait_for_timeout(450);return g
    T=lambda g,s:g.locator(s).first.inner_text().replace('\n',' ')
    def cal(g):
        g.evaluate("(A.cal(),null)");g.wait_for_timeout(200)
        with g.expect_download() as w:g.click('.sheet [data-act=calgo]')
        f=w.value;raw=open(f.path(),'rb').read();return f.suggested_filename,raw,{str(e['uid']).split('-')[-1].split('@')[0]:e for e in Calendar.from_ical(raw).walk('VEVENT')}
    utc=lambda s:d.datetime.fromisoformat(s).replace(tzinfo=d.timezone.utc)
    # 收到链接的人：第一次打开，直接就是这一趟
    c=ctx();g=at(c,'2026-12-26T10:00','#t=barcelona.2027-01-04.2027-01-07.work.1400')
    ck('不用登录，直接打开这趟',g.locator('.fs').count()==0 and T(g,'#tt').startswith('巴塞罗那') and T(g,'#hs')=='1月4日 10:00 出门',T(g,'#tt')+T(g,'#hs'));ck('没有别人的示例行程',g.evaluate("TRIPS.length==1&&TRIPS[0].f=='14:00'"),g.evaluate('JSON.stringify(TRIPS)'));ck('从零开始',g.evaluate('cnt().in')==0 and g.evaluate('S.k')=='prep');ck('网址里的行程用完就清掉','#' not in g.url,g.url)
    g.click('#shb');g.click('.mor [data-v=bell]');ck('到点叫你里说清楚','关掉就叫不了你，写进手机日历才会响' in T(g,'#clh'),T(g,'#clh'));g.click('#calb');g.wait_for_timeout(120);ck('从到点叫你能写日历',g.locator('.sheet [data-act=calgo]').count()==1);g.click('.sheet .x >> nth=-1');g.click('.sheet .x');n,raw,E=cal(g);print('  文件名',n,len(raw),'字节')
    ck('四条都写进去',set(E)=={'prep','night','door','back'},E.keys())
    for k,t in(('prep','2027-01-01T12:00'),('night','2027-01-03T13:00'),('door','2027-01-04T01:00'),('back','2027-01-07T07:00')):ck(k+' 时刻对',E[k]['dtstart'].dt==utc(t),E[k]['dtstart'].dt)
    ck('每条都带到点提醒',all(len(e.walk('VALARM'))==1 and e.walk('VALARM')[0]['trigger'].dt==d.timedelta(0) for e in E.values()));ck('一行不超过 75 字节',max(len(l) for l in raw.split(b'\r\n'))<=75,max(len(l) for l in raw.split(b'\r\n')));ck('换行都是 CRLF',raw.count(b'\n')==raw.count(b'\r\n'))
    for e in E.values():print('   ',(e['dtstart'].dt+d.timedelta(hours=8)).strftime('%m-%d %H:%M'),e['summary'],'|',str(e['description']).replace('\n',' ⏎ ')[:150])
    ck('10:00 出门',str(E['door']['summary']).startswith('10:00 出门去巴塞罗那'),E['door']['summary']);ck('提醒里的链接能打开同一趟',str(E['door']['url']).endswith('#t=barcelona.2027-01-04.2027-01-07.work.1400'),E['door']['url'])
    # 关掉一条、改一个时间，文件跟着变
    g.evaluate("(S.rem.prep=0,S.tm.night='20:30',null)");_,_,E=cal(g);ck('关掉的不写','prep' not in E and len(E)==3);ck('改过的时间跟着变',E['night']['dtstart'].dt==utc('2027-01-03T12:30'),E['night']['dtstart'].dt)
    ck('没报错1',not g.er,g.er);tid=g.evaluate('TR.id')
    # 对方改了航班再发一次：还是这一趟，不会多出一个
    g.evaluate("(put(queue()[0]?.id||all()[0].id),null)");g.evaluate("(S.st[all()[0].id]=1,hit(),save(),location.hash='#t=barcelona.2027-01-04.2027-01-08.work.0730',null)");g.wait_for_timeout(300);ck('同一趟只更新，不重复',g.evaluate("TRIPS.length==1&&TRIPS[0].f=='07:30'&&TRIPS[0].b=='2027-01-08'") and g.evaluate('TR.id')==tid,g.evaluate('JSON.stringify(TRIPS)'));ck('装过的还在',g.evaluate('cnt().in')>=1)
    g.click('#bk1');g.wait_for_timeout(200);ck('首页只有这一趟',g.locator('.tb').count()==1 and '巴塞罗那' in T(g,'.tc.on'),T(g,'.stg'));ck('首页说清楚存在哪','只存在这台手机上' in T(g,'#vh .fine'),T(g,'#vh .fine'));c.close()
    # 夏令时、零点前后的航班、没有时差、香港
    for h,now,want in(('#t=london.2027-03-26.2027-03-30.fun.1030','2027-03-20T09:00',{'door':'2027-03-25T22:00','back':'2027-03-30T07:00'}),('#t=dubai.2027-02-10.2027-02-14.work.0100','2027-02-01T09:00',{'night':'2027-02-08T13:00','door':'2027-02-09T12:00','back':'2027-02-14T04:00'}),('#t=shanghai.2027-03-01.2027-03-02.work.0900','2027-02-20T09:00',{'door':'2027-02-28T21:30','back':'2027-03-02T00:00'}),('#t=newyork.2027-11-05.2027-11-09.work.1500','2027-10-30T09:00',{'back':'2027-11-09T13:00'})):
        c=ctx();g=at(c,now,h);_,_,E=cal(g)
        for k,t in want.items():ck(f'{h[3:]} {k}',E[k]['dtstart'].dt==utc(t),(E[k]['dtstart'].dt,str(E[k]['summary'])))
        print('  ',h[3:],'|',str(E['door']['summary']) if 'door' in E else '');ck(h+' 没报错',not g.er,g.er);c.close()
    # 只写还没到点的
    c=ctx();g=at(c,'2027-01-03T22:00','#t=barcelona.2027-01-04.2027-01-07.work.1400');_,_,E=cal(g);ck('过了点的不写',set(E)=={'door','back'},E.keys());c.close()
    c=ctx();g=at(c,'2027-01-07T20:00','#t=barcelona.2027-01-04.2027-01-07.work.1400');g.evaluate("(A.cal(),null)");g.wait_for_timeout(150);ck('全过了就直说','都过去了' in T(g,'.toast'),T(g,'.toast'));c.close()
    # 苹果手机上用 Safari 认的方式
    c=ctx(SAF);g=at(c,'2026-12-26T10:00','#t=tokyo.2027-01-04.2027-01-07.fun.1000');g.evaluate("(HTMLAnchorElement.prototype.click=function(){window.LAST=[this.href,this.download]},A.cal(),null)");g.wait_for_timeout(150);g.click('.sheet [data-act=calgo]');h,n=g.evaluate('LAST');ck('苹果手机走 data 地址',h.startswith('data:text/calendar;charset=utf-8,') and len(Calendar.from_ical(up.unquote(h.split(',',1)[1])).walk('VEVENT'))==4,h[:80]);ck('没报错 Safari',not g.er,g.er);c.close()
    # 微信里：说清楚怎么办，网址带着行程，换到浏览器接着写
    for n,ua in(('安卓',WXA),('苹果',WXI)):
        c=ctx(ua);g=at(c,'2026-12-26T10:00','#t=tokyo.2027-01-04.2027-01-07.fun.1000');g.evaluate("(A.cal(),null)");g.wait_for_timeout(200);x=T(g,'.sheet');ck(n+'微信里不给假按钮',g.locator('[data-act=calgo]').count()==0 and '在浏览器打开' in x,x);u=g.url;ck(n+'微信网址带着行程',u.endswith('#t=tokyo.2027-01-04.2027-01-07.fun.1000.cal'),u);g.click('[data-act=cpb]');g.wait_for_timeout(100);ck(n+'微信复制的是同一个链接',g.evaluate('navigator.clipboard.readText()')==u,g.evaluate('navigator.clipboard.readText()'))
        c2=ctx();g2=at(c2,'2026-12-26T10:00',u[len(U):]);ck(n+'换到浏览器，日历那页已经打开',g2.locator('.sheet [data-act=calgo]').count()==1 and '东京' in T(g2,'#tt'));ck('没报错',not g2.er,g2.er);c2.close()
        g.click('.sheet .x');g.wait_for_timeout(100);ck(n+'微信关掉后网址复原','#' not in g.url,g.url);ck(n+'微信没报错',not g.er,g.er);c.close()
    # 发给 TA：复制出来的就是能打开的链接
    c=ctx(WXA);g=at(c,'2026-12-25T20:00');g.click('[data-act=hi]');g.click('[data-act=spno]');g.wait_for_timeout(200);g.click('[data-act=demo]');g.wait_for_timeout(200);g.click('#shb');g.click('.mor [data-v=share]');g.wait_for_timeout(150);x=T(g,'.shc');ck('说清楚带了什么','带过去的是这趟配好的这一份' in x and '装了哪几样不会带过去' in x,x);g.click('.shc [data-act=cps]');g.wait_for_timeout(100);m=g.evaluate('navigator.clipboard.readText()');print('  复制的内容',m.replace('\n',' ⏎ '));u=m.split('\n')[-1];ck('有能用的链接',u.startswith(U+'#t=dubai.2026-12-26'),u)
    c2=ctx();g2=at(c2,'2026-12-25T21:30',u[len(U):]);ck('TA 打开就是迪拜这趟',T(g2,'#tt').startswith('迪拜') and g2.evaluate("TRIPS.length==1&&TRIPS[0].id!='demo'&&cnt().in==0"),g2.evaluate('JSON.stringify(TRIPS)'));c2.close();c.close()
    # 坏链接、过期链接：当没有，照常打开首页
    for h in('#t=constructor.2027-01-04.2027-01-07.work.1400','#t=dubai.2027-02-31.2027-03-02.work.1400','#t=dubai.2027-01-09.2027-01-07.work.1400','#t=dubai.2027-01-04.2028-01-07.work.1400','#t=dubai.2027-01-04.2027-01-07.work.2500','#t=%3Cimg%20src=x%20onerror=alert(1)%3E','#t=','#x','#t=dubai.2026-11-01.2026-11-05.work.1400'):
        c=ctx();g=at(c,'2026-12-26T10:00',h);ck('坏链接照常打开 '+h,g.locator('.fs.lg').count()==1 and g.evaluate("TRIPS.length==1&&TRIPS[0].id=='demo'") and not g.er,(g.evaluate('JSON.stringify(TRIPS)'),g.er));c.close()
    # 自己建一趟以后，示例收起来；说的话都是真的
    c=ctx();g=at(c,'2026-12-30T10:00');g.click('[data-act=hi]');g.click('[data-act=spno]');g.wait_for_timeout(200);g.click('[data-act=demo]');g.wait_for_timeout(200);g.evaluate("(there(),null)");g.wait_for_timeout(150);x=g.evaluate("document.querySelector('#inf').textContent");ck('旧预报不当预报用','按往年同期估的' in x,x[:200]);ck('不说没网也能看','没网' not in g.evaluate("document.querySelector('.phone').textContent"));ck('示例的说明写明是示例',T(g,'#vp > .fine').startswith('示例'),T(g,'#vp > .fine'));g.click('#vp .bk0');g.click('#bk1');g.wait_for_timeout(150);g.click('.hub');g.wait_for_timeout(200);g.click('.sct.in [data-v=work]');g.wait_for_timeout(200);g.click('[data-act=ntok]');g.wait_for_timeout(300);ck('有了自己的，示例收起来',g.evaluate("TRIPS.length==1&&TRIPS[0].id!='demo'"),g.evaluate('JSON.stringify(TRIPS)'));g.evaluate("(there(),null)");g.wait_for_timeout(120);ck('底下的说明换掉',not T(g,'#vp > .fine').startswith('示例'),T(g,'#vp > .fine'));g.click('#vp .bk0')
    g.click('#bk1');g.wait_for_timeout(150);g.click('.dkb[data-v=me]');g.wait_for_timeout(150);g.click('.mnv [data-act=set]');g.wait_for_timeout(150);ck('没存好就不说大话','还没存好' in T(g,'#vs') or '正在存' in T(g,'#vs'),T(g,'#vs'));ck('页面上不再写原型和演示版',not any(w in g.evaluate("document.body.innerText+document.title") for w in('原型','演示版','正式版')));ck('没报错2',not g.er,g.er);c.close()
    # 窄屏上新弹层放得下
    for w,h in((320,568),(360,664),(390,700),(430,932)):
        for ua in(AND,WXI):
            c=b.new_context(service_workers='block',viewport={'width':w,'height':h},has_touch=True,is_mobile=True,reduced_motion='reduce',locale='zh-CN',user_agent=ua);c.route(re.compile('api.open-meteo.com|weather[a-z-]*.json'),lambda r:r.abort());g=at(c,'2026-12-26T10:00','#t=barcelona.2027-01-04.2027-01-07.work.1400')
            for s in('日历','到点叫你'):
                g.evaluate("(A.cal(),null)") if s=='日历' else g.evaluate("(bellS(),null)");g.wait_for_timeout(120);r=g.evaluate("(()=>{const s=document.querySelector('.sheet .sh'),b=s.querySelector('.wide').getBoundingClientRect(),q=s.getBoundingClientRect();return[s.scrollWidth<=s.clientWidth+1,b.bottom<=innerHeight+1,b.left>=0&&b.right<=innerWidth,q.top>=0]})()");ck(f'{w}×{h} {s} 放得下',all(r),r);g.click('.sheet .x');g.wait_for_timeout(80)
            c.close()
    b.close()
print(ok,'项通过，',no,'项没过')
