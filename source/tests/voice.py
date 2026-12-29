"""语音播报的检查：四个环节说得全不全、和画面对不对得上、每个词有没有录音、停得下来、放不出声时怎么办。python3 voice.py [网址]
声音好不好听、清不清楚，这里查不出来，要用耳朵听"""
import sys,os,threading,functools,http.server,datetime as d
from playwright.sync_api import sync_playwright
U=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8000/';ok=no=0
def ck(n,c,x=''):
    global ok,no
    if c:ok+=1
    else:no+=1;print('✗',n,str(x)[:600])
Z=lambda s:(d.datetime.fromisoformat(s)-d.timedelta(hours=8)).replace(tzinfo=d.timezone.utc)
E=lambda g,s,*a:g.evaluate(s,*a)
T=lambda g,s:g.locator(s).first.inner_text()
lb=lambda g:{'播报':'播报','停':'停下'}['停' if '停' in g.locator('#vob').get_attribute('aria-label') else '播报']
H=lambda to,a='2027-01-06',z='2027-01-10',k='work',f='1420':f'#t={to}.{a}.{z}.{k}.{f}'
# 把要念的词记下来
LOG="(()=>{const r=vRun;window.LOG=[];vRun=(t,o)=>{LOG.push(t.map(x=>x.t.trim()+x.p).join(''));return r(t,o)}})()"
# 假装手机里有中文语音
TTS="""(()=>{window.SAID=[];class U0{constructor(t){this.text=t}}window.SpeechSynthesisUtterance=U0;const s={getVoices:()=>[{lang:'zh-CN',name:'假的',localService:true}],speak(u){SAID.push(u.text);setTimeout(()=>u.onend&&u.onend(),60)},cancel(){}};Object.defineProperty(window,'speechSynthesis',{value:s,configurable:true})})()"""
with sync_playwright() as p:
    b=p.chromium.launch()
    def ctx(w=390,h=760,sw='block',**k):
        c=b.new_context(service_workers=sw,viewport={'width':w,'height':h},has_touch=True,is_mobile=True,locale='zh-CN',**k);c.route('https://api.open-meteo.com/**',lambda r:r.abort());c.route('https://zhangnanai.com/**/weather*.json',lambda r:r.abort());return c
    def pg(c,u,init='',now=''):
        g=c.new_page();g.set_default_timeout(8000);g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:400]))
        if init:g.add_init_script(init)
        if now:g.clock.install(time=Z(now));g.clock.resume()
        g.goto(U+u);g.wait_for_timeout(500);return g
    def demo(c,k='night',init=''):
        g=pg(c,'?d=2026-12-26',init);E(g,"(A.guest({dataset:{}}),A.spno({}),A.pkno(),null)");g.wait_for_timeout(350);E(g,f"(openTrip('demo','{k}'),null)");g.wait_for_timeout(350);E(g,LOG);return g
    def until(g,js,ms=9000):
        try:g.wait_for_function(js,timeout=ms);return True
        except Exception:return False
    fast="(VA.playbackRate=12,null)"

    # ---- 每座城市、出差旅行、冷热、四个环节、装到不同程度：每个词都有录音，念的和画面上的一样不多一样不少 ----
    c=ctx();g=demo(c)
    r=E(g,"""()=>{const bad=[],miss=new Set;let n=0;const nm=a=>a.map(i=>i.s).sort().join(),num=(t,u)=>parseInt(t.find(x=>x.t.endsWith(' '+u))?.t||'0');
     for(const to of ORDER)for(const k of['work','fun'])for(const m of['01','04','07','10'])for(const w of[0,1])for(const st of['prep','night','door','back'])for(const f of[0,.3,.7,1]){
      const t={id:'v'+n,to,k,a:`2027-${m}-12`,b:`2027-${m}-1${4+n%4}`,f:['07:05','14:20','23:50','00:25'][n%4]};pin(t);if(w)t.w=[t.w[0],t.w[1],80,0];use(t);S.k=st;S.hit=1;n++;
      const A=all();A.forEach((i,j)=>{if((j*7+n)%10<f*10)S.st[i.id]=1});TODO.forEach((d,j)=>S.todo[d[0]]=(j*3+n)%10<f*10);for(let j=0;j<4;j++)if(j<f*4)S.spot[j]=1;
      for(const full of[true,false]){const P=voT(full),[I,O,M]=P.map(s=>s.t),is=s=>s.filter(x=>x.r[0]=='i').map(x=>x.r.slice(1)).sort().join(),ids=a=>a.map(i=>i.id).sort().join(),tag=[to,k,m,w,st,f,full].join();
       for(const x of[...I,...O,...M]){if(!has(VC,x.k))miss.add(x.k||x.t);if(/undefined|NaN|null/.test(x.k+x.t))bad.push(tag+' 坏词 '+x.t)}
       for(const s of[I,O,M]){if(!s.length)bad.push(tag+' 有一段是空的');if(s.at(-1).p!='。')bad.push(tag+' 没说完就停 '+s.map(x=>x.t+x.p).join(''))}
       const on1=A.filter(i=>on(i.id)),lf=A.filter(i=>!on(i.id)),nt=lf.filter(i=>i.t=='night'),dr=lf.filter(i=>i.t=='door');
       if(st=='night'||st=='door'){const L=st=='night'?nt:lf;if(is(O)!=ids(L))bad.push(tag+' 还差的不对');if(P[1].n!=L.length||L.length&&num(O,'样')!=L.length)bad.push(tag+' 还差的数不对');if(P[0].n!=on1.length)bad.push(tag+' 已放的数不对');
        if(full&&is(I)!=ids(on1))bad.push(tag+' 已放的没念全 '+is(I));if(!full&&on1.length>10&&on1.length<A.length&&is(I)!=ids(on1.filter(i=>i.must)))bad.push(tag+' 简短版没念必带的');
        if(st=='night'&&is(M)!=ids(dr))bad.push(tag+' 留到最后的不对');const u=TODO.filter(d=>!S.todo[d[0]]).length;if(M.filter(x=>x.r[0]=='d').length!=u)bad.push(tag+' 要办的没提');
        const q=O.map(x=>x.t).join(''),mm=L.filter(i=>i.must).length;if(L.length&&mm&&mm<L.length&&!q.includes(`必带的 ${mm} 样`))bad.push(tag+' 没说必带的几样 '+q);
        if(st=='door'&&!M.some(x=>x.k=='最晚出门时间'))bad.push(tag+' 没说几点出门')}
       if(st=='prep'){const d=s=>s.filter(x=>x.r[0]=='d').length,y=TODO.filter(x=>S.todo[x[0]]).length;if(d(I)!=y||d(O)!=TODO.length-y)bad.push(tag+' 要办的不对')}
       if(st=='back'){const y=Object.keys(S.spot).length;if(P[0].n!=y||P[1].n!=4-y||4-y&&num(O,'处')!=4-y)bad.push(tag+' 几处不对')}}
      for(const q of['prep','night','door','back'])for(const x of voR(q))if(!has(VC,x.k))miss.add('试听 '+x.k);delete SS[t.id];delete KT[t.id]}
     use(TRIPS[0]);return{n,bad:[...new Set(bad)].slice(0,8),miss:[...miss]}}""")
    ck('%d 种情况，念的和画面对得上'%r['n'],not r['bad'],r['bad']);ck('每个词都有录音',not r['miss'],r['miss'])
    ck('物品库里的也有录音',not E(g,"LIB.map(l=>vk(l[1])).filter(k=>!has(VC,k))"),E(g,"LIB.map(l=>vk(l[1])).filter(k=>!has(VC,k))"))
    ck('数字够用',E(g,"[...Array(40)].every((_,i)=>has(VC,i+1+'样'))&&[...Array(12)].every((_,i)=>has(VC,i+1+'件'))&&[...Array(24)].every((_,i)=>has(VC,i+'点'))"))
    ck('录音都解得开、长短对得上',E(g,"(async()=>{const L=Object.keys(VC);let bad=[];for(const k of L){const x=await vGet(k),ms=x.p.length/x.R*1000;let m=0;for(const v of x.p)m=Math.max(m,Math.abs(v));if(Math.abs(ms-VC[k][2])>3||m<.1||m>1.15)bad.push([k,ms|0,m.toFixed(2)])}return bad.length?bad.slice(0,8).join(' '):''})()")=='',E(g,"(async()=>{const L=Object.keys(VC);let bad=[];for(const k of L){const x=await vGet(k);let m=0;for(const v of x.p)m=Math.max(m,Math.abs(v));if(m<.1||m>1.15)bad.push(k+m.toFixed(2))}return bad.slice(0,9).join(' ')})()"))
    ck('没报错1',not g.er,g.er);c.close()

    # ---- 短途：30 个去处和自己写的地方、冷热晴雨、四个环节、装到不同程度 ----
    c=ctx();g=demo(c);c.near=[]
    g.on('request',lambda q:c.near.append(q.url) if 'voice-near' in q.url else None)
    r=E(g,"""()=>{const bad=[],miss=new Set;let n=0;const num=(t,u)=>parseInt(t.find(x=>x.t.endsWith(' '+u))?.t||'0'),WV=[[20,12,5,'partly',0,10,20,2],[34,27,70,'rain',30,20,55,95],[16,8,40,'rain',1,15,42,61],[3,-6,10,'clear',0,20,60,0],[38,30,5,'clear',0,5,10,0],[6,-2,65,'snow',3,10,20,73]],from=dn(SNAP.from,'2027-01-01');
     const say=x=>x.map(t=>t.t.trim()+t.p).join('');
     for(const h of['shenzhen','@guangzhou','@shanghai'])for(const s of SCO.filter(k=>!SCN[k].far))for(const p of[...plOf(SCN[s],h),''])for(const q of SCN[s].ask?.[2].map(x=>x[0])||['1'])for(const v of WV){
      const t={id:'v'+n++,near:1,k:'near',s,to:p,hc:h,pn:p?'':'某地',go:60,len:4,q,a:'2027-01-02',f:p?NPL[p].leave:'09:00',two:p?0:s=='camp'||s=='city'};t.b=(p?NPL[p].two:t.two)?dd(t.a,1):t.a;regN(t);for(const k of[t.to,h])for(let i=0;i<4;i++)(SNAP.d[k]=[...SNAP.d[k]])[from+i]=v;pin(t);use(t);
      for(const st of['prep','night','door','back'])for(const f of[0,.4,1]){S.k=st;S.hit=1;S.st={};S.todo={};S.spot={};const A=all();A.forEach((i,j)=>{if((j*7+n)%10<f*10)S.st[i.id]=1});TODO.forEach((d,j)=>S.todo[d[0]]=(j*3+n)%10<f*10);for(let j=0;j<4;j++)if(j<f*4)S.spot[j]=1;const tag=[p||'自己写的',h,s,q,v[0],st,f].join();
       for(const full of[true,false]){const P=voT(full),[I,O,M]=P.map(s=>s.t),is=s=>s.filter(x=>x.r[0]=='i').map(x=>x.r.slice(1)).sort().join(),ids=a=>a.map(i=>i.id).sort().join(),tx=say(I)+say(O)+say(M);
        for(const x of[...I,...O,...M]){if(!has(VC,x.k)&&x.t!='去某地')miss.add(x.k||x.t);if(/undefined|NaN|null/.test(x.k+x.t))bad.push(tag+' 坏词 '+x.t)}
        for(const s of[I,O,M]){if(!s.length)bad.push(tag+' 有一段是空的');else if(s.at(-1).p!='。')bad.push(tag+' 没说完就停 '+say(s))}
        if(/旅客|登箱|安检|退房|箱子|航班|起飞/.test(tx.replace(/保温箱/g,'')))bad.push(tag+' 说了出差的话 '+tx);
        const lf=A.filter(i=>!on(i.id)),L=st=='night'?lf.filter(i=>i.t=='night'):lf;if(st=='night'||st=='door'){if(is(O)!=ids(L))bad.push(tag+' 还差的不对');if(P[1].n!=L.length||L.length&&num(O,'样')!=L.length)bad.push(tag+' 还差的数不对')}
        const F=nfit();if(st!='back'&&F.v==0&&!say(M).includes('这天别去'))bad.push(tag+' 该别去的没说 '+say(M));if(st!='back'&&F.v==2&&/别去|凑合/.test(say(M)))bad.push(tag+' 适合的说成别去');if(st=='night'&&!/那天最低.+最高.+天黑时间/.test(say(M)))bad.push(tag+' 没说冷热和天黑 '+say(M));if(st=='door'&&!/出门时间/.test(say(M)))bad.push(tag+' 没说几点出门')}}
      for(const k in STG)for(const x of voR(k))if(!has(VC,x.k)&&x.t!='去某地')miss.add('试听 '+x.k);delete SS[t.id];delete KT[t.id]}
     use(TRIPS[0]);return{n,bad:[...new Set(bad)].slice(0,8),miss:[...miss]}}""")
    ck('短途 %d 趟，念的和画面对得上'%r['n'],not r['bad'],r['bad']);ck('短途每个词都有录音',not r['miss'],r['miss']);ck('出差的播报不下载短途那份录音',not c.near)
    E(g,"(nearB(null,'hike','baiyun'),nbOk(),null)");g.wait_for_timeout(300);g.click('#vob');ck('短途真的在放，这时才下载那份录音',until(g,"VO&&VO.go&&!VA.paused&&VA.currentTime>.4") and len(set(c.near))==1,(c.near,T(g,'#belt')));ck('先说去哪',E(g,'LOG.at(-1)').startswith('去白云山，正在装包。') or E(g,'LOG.at(-1)').startswith('去白云山，提前要办的事'),E(g,'LOG.at(-1)'));E(g,fast);ck('短途念得完',until(g,"VO&&VO.st=='end'",15000));ck('没报错15',not g.er,g.er);c.close()

    # ---- 点一下就报，念到哪亮到哪，念完回到原来的样子 ----
    c=ctx();g=demo(c);tab=E(g,'S.tab');ck('按钮在',lb(g)=='播报',lb(g));bb=g.locator('#vob').bounding_box();ck('按钮够大',bb['height']>=44 and bb['width']>=44,bb)
    g.click('#vob');ck('马上出字幕',g.locator('#belt .vot').count()==1 and '已放 6' in T(g,'#belt .voh') and '还差 14' in T(g,'#belt .voh'),T(g,'#belt'));ck('按钮变成停下',lb(g)=='停下',lb(g))
    ck('真的在放',until(g,"VA&&!VA.paused&&VA.currentTime>.5"));ck('箱子的嘴在动',until(g,"VO.lv>.2"));t0=E(g,'VA.duration');ck('整段 25 到 50 秒',25<t0<50,t0)
    E(g,fast);seen=set();mark=set()
    for _ in range(400):
        s=E(g,"VO&&!VO.st?[VO.i,document.querySelector('.vot .on')?.textContent||'',document.querySelector('.sayn')?.dataset.id||'',S.tab]:0")
        if not s:break
        seen.add(s[0]);mark.add(s[2]);g.wait_for_timeout(16)
    ck('三段都报了',seen=={0,1,2},seen);ck('念到的在箱子里亮',len(mark)>=12,mark);ck('念完了问要不要自动报',until(g,"VO&&VO.st=='end'") and '自动报一遍' in T(g,'#belt') and '接着装' in T(g,'#belt'),T(g,'#belt'))
    ck('翻回原来的包',E(g,'S.tab')==tab and not g.locator('.sayn').count());ck('进度没被动过',E(g,"cnt().in")==6);g.click('#belt [data-act=vox]');g.wait_for_timeout(100);ck('回到传送带','转换插头' in T(g,'#belt') and not E(g,"VO"),T(g,'#belt'));ck('放完就停',E(g,'VA.paused'))
    ck('说的话完整',E(g,'LOG.at(-1)').startswith('前往迪拜的旅客，行李正在登箱。已经放好6 样：') and '必带的2 样：转换插头、护照。' in E(g,'LOG.at(-1)') and '还有9 样，明早再装：' in E(g,'LOG.at(-1)'),E(g,'LOG.at(-1)'))
    # 点着跳
    g.click('#vob');until(g,"VA.currentTime>.3&&VO.go");g.click('#belt [data-act=vog][data-v="2"]');ck('能跳到第三段',until(g,"VO&&VO.i==2&&VO.go") and E(g,'LOG.at(-1)').startswith('还有'),E(g,'LOG.at(-1)'))
    E(g,"(stage('door'),null)");g.wait_for_timeout(300);ck('换环节就停',not E(g,'VO') and E(g,'VA.paused') and g.locator('#belt .bc').count()==1);g.click('#vob');until(g,"VO&&VO.go");ck('多的先不全念','推荐的17 样，也都在。' in E(g,'LOG.at(-1)'),E(g,'LOG.at(-1)'));ck('说最晚几点出门','最晚出门时间，10:20' in E(g,'LOG.at(-1)').replace('10:20。','10:20'),E(g,'LOG.at(-1)'))
    g.click('#belt [data-act=vog][data-v="0"]');until(g,"VO&&VO.go");ck('点「已带」就一样一样念','针织开衫' in E(g,'LOG.at(-1)') and '也都在' not in E(g,'LOG.at(-1)'),E(g,'LOG.at(-1)'))
    # 各种停法
    g.click('#vob');ck('再点一下就停',not E(g,'VO') and E(g,'VA.paused') and lb(g)=='播报')
    for n,js in(('点箱子里的东西',"document.querySelector('#mon .slot').click()"),('打开清单',"document.querySelector('#mon .bh [data-act=list]').click()"),('按 Esc',"document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}))"),('切到别的应用',"(Object.defineProperty(document,'hidden',{value:true,configurable:true}),document.dispatchEvent(new Event('visibilitychange')),delete document.hidden)")):
        g.click('#vob');until(g,"VO&&VO.go");E(g,f"({js},null)");g.wait_for_timeout(120);ck('会停：'+n,not E(g,'VO') and E(g,'VA.paused'));E(g,"(popAll(),null)");g.wait_for_timeout(60)
    ck('没报错2',not g.er,g.er);c.close()

    # ---- 四个环节各报一遍 ----
    c=ctx();g=demo(c,'prep')
    for k,w in(('prep',('提前要办的事，6 件。','已经办好2 件：护照有效期、旅行保险。','还差4 件：境外流量','行李前一晚再装，不用急。','提醒还没写进手机日历')),('night',('行李正在登箱。','还差14 样。')),('door',('最后召集。','还差10 样。','走之前过一遍安检。')),('back',('退房前请看四个地方。','还没开始看。','插座上有：充电器、转换插头、充电宝。','口袋里再摸一遍：身份证、手机、钥匙、钱包。'))):
        E(g,f"(stage('{k}'),null)");g.wait_for_timeout(320);g.click('#vob');until(g,"VO&&VO.go");s=E(g,'LOG.at(-1)');ck('说得对：'+k,all(x in s for x in w),s);n0=E(g,"VO.P[1].n");bd=g.locator('.tbt[aria-selected=true]').get_attribute('aria-label');ck('还差的数和时间点上念出来的一样：'+k,f'还剩 {n0} ' in bd,(n0,bd));hb=T(g,'#hb').replace('\n','');ck('和头部那句对得上：'+k,k not in('prep','back') or str(n0) in hb,(n0,hb));E(g,fast);ck('能念完：'+k,until(g,"VO&&VO.st=='end'",15000));E(g,"(voStop(),null)")
    ck('没报错3',not g.er,g.er);c.close()

    # ---- 装完了、一样没装、天气有变、放错地方 ----
    c=ctx();g=demo(c);say=lambda:E(g,"voT().map(s=>s.t.map(t=>t.t.trim()+t.p).join('')).join('|')")
    E(g,"(S.st={},S.hit=1,null)");ck('一样没装',say().startswith('前往迪拜的旅客，行李正在登箱。一样都还没放。|还差20 样。'),say())
    E(g,"(all().forEach(i=>{if(i.t=='night')S.st[i.id]=1}),null)");ck('今晚的装完了','|能提前装的都装好了。拉上箱子，早点休息。|还有9 样，明早再装' in say(),say());E(g,"(S.lid=true,null)");ck('箱子合上了就不催','拉上箱子' not in say());E(g,"(S.lid=false,null)")
    E(g,"(S.umb=1,null)");ck('天气有变要提','天气有变，还要多带1 样：折叠伞。' in say(),say());E(g,"(S.umb=2,C.bag.power='case',S.st.power=1,null)");ck('放错地方要提','充电宝不能托运，要放进随身包。' in say(),say());E(g,"(delete C.bag.power,null)")
    E(g,"(stage('door'),all().forEach(i=>S.st[i.id]=1),TODO.forEach(t=>S.todo[t[0]]=true),null)");ck('都带齐了','29 样，都带齐了。|没有落下的。|最晚出门时间，10:20。走之前过一遍安检。' in say(),say())
    E(g,"(stage('back'),[0,1,2,3].forEach(i=>S.spot[i]=1),null)");ck('四处都看过',say()=='退房前请看四个地方。四处都看过了。|没有落下的。|口袋里再摸一遍：身份证、手机、钥匙、钱包。回家吧。',say());c.close()
    # 真实日期：几点出门跟着走
    for now,w,x in(('2027-01-06T09:00','最晚出门时间，10:20。',''),('2027-01-06T10:40','该出门了。','最晚'),('2027-01-05T21:00','最晚出门时间，10:20。','')):
        c=ctx();g=pg(c,H('london'),now=now);s=E(g,"(stage('door'),voT().map(s=>s.t.map(t=>t.t+t.p).join('')).join('|'))");ck('出门时间：'+now[5:],w in s and (not x or x not in s),s);ck('没报错4',not g.er,g.er);c.close()
    c=ctx();g=pg(c,H('tokyo'),now='2027-01-05T21:00');s=E(g,"(stage('night'),voT().map(s=>s.t.map(t=>t.t+t.p).join('')).join('|'))");ck('真行程从零开始',s.startswith('前往东京的旅客，行李正在登箱。一样都还没放。'),s);c.close()

    # ---- 自己打的名字 ----
    own="(C.own.push({id:'oa1',n:'猫粮',s:'猫粮',w:'',bag:'case',t:'night',img:'pouch'},{id:'oa2',n:'耳机',s:'耳机',w:'',bag:'pack',t:'night',img:'headset'}),TR.todo=[['tx1','给猫找寄养','自己加的','给猫找寄养']],use(TR),rAll(),null)"
    c=ctx();g=demo(c);E(g,own);g.click('#vob');until(g,"VO&&VO.go");s=E(g,'LOG.at(-1)');ck('手机不会念，就报件数、写在字幕上','自己加的1 样（猫粮）' in s and '、耳机' in s and '自己加的1 件（给猫找寄养）' in s,s);E(g,fast);ck('念得完1',until(g,"VO&&VO.st=='end'",15000));ck('没报错5',not g.er,g.er);c.close()
    c=ctx();g=demo(c,init=TTS);E(g,own);g.click('#vob');until(g,"VO&&VO.go")
    for _ in range(40):
        E(g,"(VA&&(VA.playbackRate=12),null)")
        if E(g,"VO.st=='end'"):break
        g.wait_for_timeout(250)
    ck('手机会念，就用它念名字',E(g,'SAID.map(s=>s.slice(0,-1)).join()')=='猫粮,给猫找寄养' and E(g,"VO.st=='end'"),E(g,'SAID'));ck('没报错6',not g.er,g.er);c.close()

    # ---- 放不出声音 ----
    c=ctx();c.route('**/voice-*.mp3',lambda r:r.abort());g=demo(c,'back');g.click('#vob');ck('声音没下好，字幕照走',until(g,"VO&&VO.go") and '先看字幕' in T(g,'.toast'),T(g,'.toast'));ck('字幕能走完',until(g,"VO&&VO.i==1",12000));ck('没报错7',not g.er,g.er);c.close()
    c=ctx();c.route('**/voice-*.mp3',lambda r:r.abort());g=demo(c,'back',TTS);g.click('#vob');ck('声音没下好，用手机自带的念',until(g,"VO&&VO.st=='end'",12000) and '退房前请看四个地方' in ''.join(E(g,'SAID')),E(g,'SAID'));c.close()
    c=ctx();g=demo(c,'back',"for(const C of[self.OfflineAudioContext,self.AudioContext])C.prototype.decodeAudioData=()=>Promise.reject(new DOMException('x','EncodingError'))");g.click('#vob');ck('录音解不开，字幕照走',until(g,"VO&&VO.go") and '先看字幕' in T(g,'.toast') and until(g,"VO&&VO.i==1",12000),T(g,'.toast'));ck('没报错14',not g.er,g.er);c.close()
    deny=lambda n:f"HTMLMediaElement.prototype.play=function(){{return Promise.reject(new DOMException('x','{n}'))}}"
    c=ctx();g=demo(c,init=deny('NotAllowedError'));g.click('#vob');ck('浏览器不让响，请用户点一下',until(g,"VO&&VO.st=='tap'") and '听播报' in T(g,'#belt'),T(g,'#belt'));E(g,"(delete HTMLMediaElement.prototype.play,null)");c.close()
    c=ctx();g=demo(c,'back',deny('NotSupportedError'));g.click('#vob');ck('一套接口不行换另一套',until(g,"VO&&VO.go&&VO.h.src") and until(g,"VO&&VO.i==1",12000));ck('没报错8',not g.er,g.er);c.close()

    # ---- 自动播报：默认关；打开以后换环节就报，装一样报一声 ----
    c=ctx();g=demo(c);E(g,"(stage('door'),null)");g.wait_for_timeout(700);ck('默认不出声',not E(g,'LOG.length') and not E(g,'U.va'))
    E(g,"(stage('night'),null)");g.click('#vob');until(g,"VO&&VO.go");E(g,fast);until(g,"VO&&VO.st=='end'",15000);g.click('#belt [data-act=va]');ck('能打开',E(g,'U.va') and g.locator('#belt [data-act=va]').get_attribute('aria-checked')=='true');ck('存下来',E(g,"JSON.parse(localStorage['aichuxing-1.6']).U.va")==True);g.click('#belt [data-act=vox]');E(g,'(LOG.length=0,null)')
    g.click('.tbt[data-v=door]');ck('换环节自己报',until(g,"VO&&VO.auto&&VO.go") and '最后召集' in E(g,'LOG[0]'),E(g,'LOG'));E(g,fast);ck('报完自己收起来',until(g,"!VO",15000) and g.locator('#belt .bc').count()==1)
    E(g,'(LOG.length=0,null)');g.click('#belt [data-act=put]');ck('装一样报一声',until(g,"LOG.length==1") and E(g,'LOG[0]')=='牙刷牙膏，放好了。还差9 样。',E(g,'LOG'));g.wait_for_timeout(400);ck('不挡着接着装',g.locator('#belt .bc').count()==1)
    E(g,"(VS?.stop(),stage('prep'),null)");g.wait_for_timeout(200);E(g,'(voStop(),LOG.length=0,null)');g.click('#belt [data-act=todo]') if g.locator('#belt [data-act=todo]').count() else E(g,"(S.todo[TODO[0][0]]=false,A.todo({dataset:{id:TODO[0][0]}}),null)");ck('办一件报一声',until(g,"LOG.length==1") and '办好了。' in E(g,'LOG[0]'),E(g,'LOG'))
    E(g,"(VS?.stop(),stage('back'),null)");g.wait_for_timeout(100);E(g,'(voStop(),LOG.length=0,null)');g.click('#belt [data-act=spot]');ck('看一处报一声',until(g,"LOG.length==1") and E(g,'LOG[0]')=='插座上，看过了。还差3 处。',E(g,'LOG'))
    E(g,"(A.set(),null)");g.wait_for_timeout(200);ck('「我的」的设置里能关',g.locator('.mel [data-act=va]').get_attribute('aria-checked')=='true');g.click('.mel [data-act=va]');ck('关掉了',not E(g,'U.va'));ck('没报错9',not g.er,g.er);c.close()

    # ---- 试听提醒也用这套声音 ----
    c=ctx();g=demo(c,'door');E(g,"(lock('door'),null)");g.click('.lk [data-act=say]');ck('试听最后召集',until(g,"VS&&!VA.paused&&VA.currentTime>.2") and E(g,'LOG[0]')=='最后召集，最后召集。牙刷、充电器、身份证，请马上登箱。',E(g,'LOG'));E(g,"(pop(true),null)");g.wait_for_timeout(80);ck('关掉就停',E(g,'!VS&&VA.paused'),E(g,'[!!VS,VA.paused]'));ck('没报错10',not g.er,g.er);c.close()

    # ---- 各种屏幕都放得下 ----
    for w,h in((320,568),(360,640),(375,667),(390,760),(430,932)):
        c=ctx(w,h);g=demo(c)
        for k in('prep','night','door','back'):
            E(g,f"(stage('{k}'),null)");g.wait_for_timeout(300);o=E(g,"(()=>{const a=document.querySelector('.hline');return a.scrollWidth-a.clientWidth})()");ck(f'头部那一条不出框 {w} {k}',o<=0,o)
            v=E(g,"(()=>{const r=e=>document.querySelector(e).getBoundingClientRect(),a=r('#vob'),b=r('#hb');return b.right<=a.left+1&&a.right<=innerWidth})()");ck(f'喇叭不压大字 {w} {k}',v)
        E(g,"(stage('night'),null)");g.wait_for_timeout(300);h0=g.locator('#belt').bounding_box()['height'];g.click('#vob');until(g,"VO&&VO.go")
        J="(()=>{const q=s=>document.querySelector(s),v=q('#belt .vo').getBoundingClientRect(),d={top:q('.phone').getBoundingClientRect().bottom},f=e=>e?e.scrollWidth-e.clientWidth:0;return[v.bottom-d.top,f(q('.voh')),f(q('.voe')),f(q('.vo .act')),v.right-innerWidth]})()"
        r=E(g,J);ck(f'播报卡片放得下 {w}',r[0]<=2 and max(r[1:])<=0,r);h1=g.locator('#belt').bounding_box()['height'];ck(f'不比原来的卡片高多少 {w}',h1-h0<=16,(h0,h1));E(g,fast);until(g,"VO&&VO.st=='end'",15000);r=E(g,J);ck(f'念完的样子放得下 {w}',r[0]<=2 and max(r[1:])<=0,r);c.close()

    # ---- 念到的那一样要看得见，不能藏在卡片后面 ----
    for w,h in((320,568),(360,640),(390,760)):
        c=ctx(w,h,reduced_motion='reduce');g=demo(c)
        for k in('prep','night','door','back'):
            E(g,f"(stage('{k}'),null)");g.wait_for_timeout(250);g.click('#vob');until(g,"VO&&VO.go");E(g,"(VA.pause(),null)")
            r=E(g,"(()=>{const L=[],A=document.querySelector('.phone').getBoundingClientRect().top;let n=0;for(const t of VO.P.flatMap(s=>s.t)){if(!t.r)continue;voMark(t.r);const e=document.querySelector('.sayn');if(!e)continue;n++;const a=e.getBoundingClientRect(),b=document.querySelector('#belt').getBoundingClientRect().top;if(a.bottom>b+1||a.top<A+(VO.y?50:0))L.push([t.t,a.top|0,a.bottom|0,b|0]);const c=getComputedStyle(e,'::before');if(c.display=='none'||!c.boxShadow.includes('255, 176, 31'))L.push([t.t,'没亮'])}return[n,L]})()")
            ck(f'念到的都看得见，也都亮了 {w} {k}',r[0]>=4 and not r[1],r)
            if k=='back' and h<600:
                y=E(g,'APP.scrollTop');ck('往上挪了一点',y>20,y);E(g,"(voStop(),null)");ck('停了就回到最上面',E(g,'APP.scrollTop')==0,E(g,'APP.scrollTop'))
                g.click('#vob');until(g,"VO&&VO.go");E(g,"(VA.pause(),APP.dispatchEvent(new Event('touchmove')),voMark('s3'),null)");ck('用户自己在滑，就不跟他抢',E(g,'APP.scrollTop')==0 and g.locator('.sayn').count()==1,E(g,'APP.scrollTop'))
            E(g,"(voStop(),null)")
        ck('没报错12',not g.er,g.er);c.close()

    # ---- 电脑上看，旁边的目录点一下就能听 ----
    c=b.new_context(service_workers='block',viewport={'width':1280,'height':800},locale='zh-CN');c.route('https://api.open-meteo.com/**',lambda r:r.abort());c.route('https://zhangnanai.com/**/weather*.json',lambda r:r.abort());g=pg(c,'?d=2026-12-26');g.click('#gd [data-v=talk]');ck('目录里点得到',until(g,"VO&&VO.go&&!VA.paused"));ck('没报错13',not g.er,g.er);c.close()

    # ---- 断网也能报：自己开一个小服务器，存好以后关掉 ----
    R=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    v=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=R));threading.Thread(target=v.serve_forever,daemon=True).start();u=f'http://127.0.0.1:{v.server_port}/'
    c=ctx(sw='allow');g=c.new_page();g.set_default_timeout(8000);g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:400]));g.goto(u);g.wait_for_timeout(500);E(g,"(A.guest({dataset:{}}),A.spno({}),A.pkno(),U.cities=['dubai'],save(),null)")
    ck('声音跟着城市一起存',any(E(g,"oflKeys().then(()=>OFF0.has(VF)&&oflOk())") or g.wait_for_timeout(500) for _ in range(90)),E(g,'[...OFF0].filter(f=>/voice/.test(f))'));g.wait_for_timeout(600)
    v.shutdown();v.server_close();g.reload();g.wait_for_timeout(900);E(g,"(openTrip(TRIPS[0].id,'night'),null)");g.wait_for_timeout(500);g.click('#vob');ck('断网也出声',until(g,"VO&&VO.go&&!VA.paused&&VA.currentTime>.3"),T(g,'.toast'));ck('没报错11',not g.er,g.er);c.close();b.close()
print(f'{ok} 项通过，{no} 项没过');sys.exit(no>0)
