"""语音播报的录音。页面多说一句新话、多一样物品或一座城市，就在这里补录。
缺哪几句不用猜：跑 source/tests/voice.py，缺的会列出来。

    pip install onnxruntime numpy                 # 还要装 ffmpeg
    python3 source/tools/voice.py                 # 名单里新加的补录，录过的一个字节都不动
    python3 source/tools/voice.py --check         # 只查，不录
    python3 source/tools/voice.py --try 折叠伞     # 换几种念法，放进 .cache/voice 给人听
    python3 source/tools/voice.py --pick 折叠伞 3  # 第 3 种最清楚，换成它
    python3 source/tools/voice.py --all           # 照 voice-picks.json 全部重录

录完再跑 source/build.py。第一次用会自动下载 148 MB 的语音模型，放在 .cache/voice。

怎么录的：单独念一个词，字头字尾容易糊。所以把词放进一句真会说的话里念，逗号处有停顿，照着停顿剪开。
声音是合成的，模型是 matcha-icefall-zh-en（作者 dengcunqin）配 vocos，都是 Apache-2.0。
"""
import base64, hashlib, json, os, re, subprocess, sys, tarfile, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
CACHE = HERE + '/.cache/voice'; PICKS = HERE + '/voice-picks.json'; INDEX = ROOT + '/source/js/03a-voice.js'
# 录音分两个文件：voice-*.mp3 人人都用，voice-near-*.mp3 只有短途才用

# ---------- 名单：加新词就加在这里 ----------
CITY = '迪拜 巴塞罗那 新加坡 东京 曼谷 首尔 伦敦 巴黎 纽约 香港 北京 上海 成都 哈尔滨 三亚'.split()
ITEM = '''转换插头 长袖衬衫 薄针织衫 针织开衫 西装外套 过膝长裙 西裤 内衣袜子 乐福鞋 运动鞋 大丝巾 防晒霜 牙刷牙膏 护肤品 护照 电脑 充电器 充电宝 颈枕 空水杯 常用药 口罩湿巾 墨镜 名片 中性笔 身份证 手机 钥匙 钱包
连衣裙 薄长裤 凉鞋 遮阳帽 折叠伞 大衣 毛衣 保暖内衣 围巾 手套 毛线帽 羽绒服 加绒裤 雪地靴 暖宝宝 T恤 泳衣 长裤 短裤 通行证 隐形眼镜 耳机 相机 平板 文件资料 化妆包 剃须刀 眼罩耳塞 帽子 小礼物 手表 牙刷'''.split()
TODO = '护照有效期 旅行保险 境外流量 英文处方 会议资料 订单截图 签证 景点门票 入境卡 入境信息 电子签证 签证登记 打印回程票 港澳签注 故宫预约 核对机场 熊猫基地预约 冰雪大世界门票 免税店证件 港澳漫游 去机场的车'.split()
SPOT = '插座 浴室 衣柜 保险柜'.split(); SPOT2 = '插座上 浴室里 衣柜里 保险柜里'.split()
SPOT3 = '开会的桌上 椅背上'.split()   # 当天来回，走之前看的四处；吃饭的桌上、身上的口袋和短途共用
# 一行一句，空格是停顿。前面有 + 的要留用（后面还有话），= 的也留用（一句话说完了）
SAY = '''
前往迪拜的旅客 +提前要办的事 六件
提前要办的事 六件 =还没开始办
提前要办的事 六件 +已经办好 两件 签证 保险
前往迪拜的旅客 六件 +都办好了 签证 保险 流量
都办好了 =没有要办的了
没有要办的了 +行李前一晚再装 =不用急
不用急 +提醒还没写进手机日历 =写进去才会响
前往迪拜的旅客 =行李正在登箱
行李正在登箱 =一样都还没放
行李正在登箱 +已经放好 六样 护照 手机
还差 十四样 +必带的 两样 护照 手机
还差 十四样 +推荐的 十二样 毛衣 长裤
推荐的 十二样 =也都在
已经放好 =能提前装的都装好了
能提前装的都装好了 +拉上箱子 =早点休息
还差 两样 +都是必带的 护照 手机
还差 两样 +都是推荐的 毛衣 长裤
已经放好 六样 +还差 十四样 护照 手机
毛衣 手机 +还有 九样 +明早再装 牙刷 手机
还有 九样 +出门前再装 牙刷 手机
还有 九样 +明天再装 牙刷 手机
毛衣 手机 +要办的还差 一件 =签证
毛衣 手机 +天气有变 +还要多带 两样 毛衣 手套
毛衣 手机 +充电宝不能托运 =要放进随身包
毛衣 手机 =没有别的了
前往迪拜的旅客 =最后召集
最后召集 +已经带上 六样 护照 手机
最后召集 =一样都还没装
最后召集 二十九样 =都带齐了
都带齐了 =没有落下的
毛衣 手机 +最晚出门时间 十点 二十分
毛衣 手机 =该出门了
最晚出门时间 十点 二十分 +走之前 =过一遍安检
都带齐了 =路上慢点
=退房前请看四个地方
退房前请看四个地方 =还没开始看
退房前请看四个地方 +已经看过 两处 插座上 浴室里
退房前请看四个地方 =四处都看过了
没有落下的 +口袋里再摸一遍 手机 钱包
四处都看过了 =回家吧
毛衣 手机 +自己加的 两样
毛衣 手机 =放好了
签证 保险 =办好了
插座上 浴室里 =看过了
签证 保险 +还没办 =今天办还来得及
要办的都办好了 =今晚早点休息
前往迪拜的旅客 +请注意 +要办的都办好了 今晚早点休息
前往迪拜的旅客 请注意 =行李现在开始登箱
牙刷 充电器 =明早再来
牙刷 充电器 =出门前再来
牙刷 充电器 =明天再来
行李现在开始登箱 +留到最后的 明早再来
手机 充电器 牙刷 =请马上登箱
最后召集 +最后几样 请马上登箱
插座 浴室 保险柜 =充电器最爱留在墙上
还差 三处 +插座上有 充电器 充电宝
还差 三处 +浴室里有 牙刷 护肤品
还差 三处 +衣柜里有 大衣 毛衣
还差 三处 +保险柜里有 护照 钱包
'''.strip().split('\n')
# ---------- 短途才用的 ----------
N_PLACE = '梧桐山 大南山 梅沙尖 西涌 深圳湾草地 大梅沙 小梅沙 深圳湾 莲花山公园 仙湖植物园 潮州 沙湾古镇 白云山 火炉山 佛山 麓湖公园 南沙滨海公园 生物岛 华南国家植物园 长隆野生动物世界 佘山 苏州 世纪公园 东平国家森林公园 金山城市沙滩 南汇嘴观海公园 浦东滨江 上海动物园 共青森林公园'.split()
N_ITEM = '''水 路餐 头灯 冲锋衣 速干衣 急救包 登山杖 毛巾 垃圾袋 纸巾湿巾 口哨 驱蚊液 登山鞋 抓绒衣 外套 上衣 帐篷 睡袋 防潮垫 营灯 炉头气罐 套锅 折叠椅 保温箱 大桶水 厚外套 野餐垫 防水袋 换的衣服 泳镜 车灯 薄风衣 头盔 车锁 补胎工具 打气筒
奶瓶 尿不湿 孩子衣服 湿巾 零食 小玩具 创可贴 孩子外套 大人的水 儿童水杯 吃的 票 便当 鱼竿 充电线 耳塞 资料 驾照 车载充电线 路上吃的'''.split()
N_TODO = '接驳车 离线路线 告诉家人 头灯充电 高铁票 住处 预约 营位 试搭帐篷 营灯充电 冻冰袋 潮水时间 开放水域 租车点 检查车子 母婴室 午觉时间 停车预约 祖庙门票 门票 入园预约'.split()
N_SPOT = '坐过的石头上 靠过的树旁边 吃东西的地方 身上的口袋 高铁座位上 饭馆椅背上 住的地方 帐篷底下 桌椅旁边 绳子和树上 营地一圈 坐过的沙滩 冲水的地方 防水袋里 车筐和车架上 歇脚的长椅 还车的地方 推车和座椅下面 吃饭的桌上 厕所和母婴室 孩子身上 坐过的地方 放包的地方'.split()
N_WHY = '多半要下雨 多半有小雨 可能有小雨 要下大雨 多半要下雪 多半有小雪 可能下雪 要下大雪 多半要打雷 可能打雷 风太大 风有点大 太热 有点热 太冷 有点冷 夜里太冷 夜里冷'.split()
N_SAY = '''
没有要办的了 +东西前一晚再装 不用急
去梧桐山 =正在装包
去白云山 =最后看一遍
能提前装的都装好了 +拉上背包 早点休息
十点 二十分 走之前 =清点一遍
=走之前请看四个地方
最晚出门时间 九点 四十分 +最晚往回走 十四点 五十分
+出门时间 七点 三十分
毛巾 手机 +天黑时间 十七点 五十分
毛巾 手机 +那天最低 八度 +最高 十六度
去梧桐山 +这天别去 多半要下雨
去梧桐山 +这天凑合能去 可能有小雨
+明天 去梧桐山 +先把包装好
先把包装好 充电宝 登山鞋 =明早再拿
先把包装好 充电宝 登山鞋 =明天再拿
先把包装好 充电宝 登山鞋 =出门前再拿
手机 钥匙 身份证 =拿上就能出门
=该往回走了
该往回走了 +没到山顶也往回走 =天黑前要下到山脚
+到家了 =报个平安
到家了 报个平安 =还有人在等你消息
'''.strip().split('\n')
# 词表念错的、要变调的，写明读音
FIX = {
    '西涌': 'xi1 chong1', '佘山': 'she2 shan1', '长隆': 'chang2 long2', '麓湖': 'lu4 hu2', '南汇嘴': 'nan2 hui4 zui3', '还车': 'huan2 che1', '尿不湿': 'niao4 bu4 shi1', '创可贴': 'chuang1 ke3 tie1', '奶瓶': 'nai3 ping2', '口哨': 'kou3 shao4',
    '石头上': 'shi2 tou5 shang5', '树上': 'shu4 shang5', '座位上': 'zuo4 wei4 shang5', '椅背上': 'yi3 bei4 shang5', '车架上': 'che1 jia4 shang5', '桌上': 'zhuo1 shang5', '身上': 'shen1 shang5', '袋里': 'dai4 li5', '夜里': 'ye4 li5', '衣服': 'yi1 fu5', '地方': 'di4 fang5', '孩子': 'hai2 zi5', '绳子': 'sheng2 zi5', '车子': 'che1 zi5', '一圈': 'yi4 quan1', '别去': 'bie2 qu4', '路上': 'lu4 shang5', '水': 'shui3', '炉头气罐': 'lu2 tou2 qi4 guan4', '消息': 'xiao1 xi5',
    '长裙': 'chang2 qun2', '行李': 'xing2 li5', '口袋里': 'kou3 dai4 li5', '浴室里': 'yu4 shi4 li5', '衣柜里': 'yi1 gui4 li5', '保险柜里': 'bao2 xian3 gui4 li5',
    '保险柜': 'bao2 xian3 gui4', '保险': 'bao2 xian3', '插座上': 'cha1 zuo4 shang5', '墙上': 'qiang2 shang5', '四个地方': 'si4 ge5 di4 fang5', '看过': 'kan4 guo5',
    '过一遍': 'guo4 yi2 bian4', '一遍': 'yi2 bian4', '一样': 'yi2 yang4', '一件': 'yi2 jian4', '一处': 'yi2 chu4', '一共': 'yi2 gong4', '一晚': 'yi4 wan3',
    '不用急': 'bu2 yong4 ji2', '休息': 'xiu1 xi5', '早点': 'zao2 dian3', '手表': 'shou2 biao3', '小礼物': 'xiao2 li3 wu4', '暖宝宝': 'nuan3 bao2 bao3',
    '颈枕': 'jing2 zhen3', '首尔': 'shou2 er3', '景点': 'jing2 dian3', '请马上': 'qing2 ma3 shang4', '两点': 'liang2 dian3', '五点': 'wu2 dian3',
    '九点': 'jiu2 dian3', 'T恤': 'ti1 xu4', '落下': 'la4 xia4', '处方': 'chu3 fang1'}

D = '零一二三四五六七八九'
def cn(n): return D[n] if n < 10 else ('' if n < 20 else D[n // 10]) + '十' + (D[n % 10] if n % 10 else '')
def cnt(n, u): return ('两' if n == 2 else cn(n)) + u
def jobs():
    """要念的整句：[(分成几段, {第几段: 页面上叫什么})]"""
    J = []
    def names(G, head):   # 四个一组，每个词换两种前后各念一遍
        for H in (G, G[1::2] + G[0::2]):
            for i in range(0, len(G), 4):
                c = [H[(i + k) % len(G)] for k in range(4)]; J.append((head + c + [H[(i + 5) % len(G)]], {len(head) + k: w for k, w in enumerate(c)}))
    names(ITEM, ['还差', '四样']); names(TODO, ['还差', '四件']); names(SPOT, ['请看四个地方']); names(SPOT2, ['已经看过']); names(SPOT3, ['走之前请看四个地方'])
    for c in CITY:
        for t in (['行李正在登箱'], ['最后召集'], ['请注意', '行李现在开始登箱']): J.append((['前往' + c + '的旅客'] + t, {0: '前往' + c + '的旅客'}))
    for u, h, t, N in (('样', '已经放好', ['护照', '手机'], 40), ('样', '还差', ['都是推荐的', '毛衣'], 40), ('件', '已经办好', ['签证', '保险'], 12), ('件', '还差', ['签证', '保险'], 12), ('处', '已经看过', ['插座上', '浴室里'], 4), ('处', '还差', ['浴室里有', '牙刷'], 4)):
        for n in range(1, N + 1): J.append(([h, cnt(n, u)] + t, {1: f'{n}{u}'}))
    J.append((['已经放好', '四十多样', '护照'], {1: '四十多样'}))
    for h in range(24): J.append((['最晚出门时间', cnt(h, '点'), '二十分'], {1: f'{h}点'}))
    for h in (6, 10):
        for m in range(5, 60, 5): J.append((['最晚出门时间', cnt(h, '点'), ('零' if m < 10 else '') + cn(m) + '分'], {2: f'{m}分'}))
    for s in SAY + N_SAY: p = s.split(); J.append(([w.lstrip('+=') for w in p], {i: w[1:] for i, w in enumerate(p) if w[0] in '+='}))
    # 短途
    for c in N_PLACE:
        for t in (['正在装包'], ['最后看一遍'], ['提前要办的事', '五件']): J.append((['去' + c] + t, {0: '去' + c}))
    names(N_ITEM, ['还差', '四样']); names(N_TODO, ['还差', '四件']); names(N_SPOT, ['走之前请看四个地方'])
    for w in N_WHY:
        for h in ('这天别去', '这天凑合能去'): J.append(([h, w], {1: w}))
    for d in '一二三四五六日': J.append((['周' + d, '去梧桐山', '接驳车', '还没办'], {0: '周' + d})); J.append((['周' + d, '去白云山', '要办的都办好了'], {0: '周' + d}))
    for n in range(-20, 43):
        z, k = ('零下' if n < 0 else '') + ('零' if n == 0 else cnt(abs(n), '')) + '度', f"{'零下' if n < 0 else ''}{abs(n)}度"
        J.append((['那天最低', z, '最高', '二十度'], {1: k})); J.append((['那天最低', '五度', '最高', z], {3: k}))
    return J
# 哪些只有短途才用，放进第二个文件
NEAR = lambda k: k in N_ONLY
N_ONLY = {'去' + c for c in N_PLACE} | set(N_ITEM) | set(N_TODO) | set(N_SPOT) | set(N_WHY) | {'周' + d for d in '一二三四五六日'} | {f"{'零下' if n < 0 else ''}{abs(n)}度" for n in range(-20, 43)} | {w[1:] for s in N_SAY for w in s.split() if w[0] in '+='}
WHERE = {}
for _p, _w in jobs():
    for _i, _k in _w.items(): WHERE.setdefault(_k, []).append((_p, _i))

# ---------- 把字念出来 ----------
NPM = {'ptmaker-tts-zh-en-1.1.0': 'zumwofo7IgIHRAksR/Tl0DqUItDAItqU8GB3C9KrJx5HqC3XIInwxXgAoQLW2CJtRLIlSDGb5XMdphmLrene+g==',
       'ptmaker-tts-vocos-16k-1.1.0': 'MFJ5CRz/r4lq9zPH1w7QaBQo5MhXsRhMBcVTZtNDgsNrNRipRtNGox7NJ1xsAPQQCjgeiX1AxJHyg8mqYHYONg=='}
def fetch(name):
    """下载模型，核对指纹，只解出普通文件"""
    d = f'{CACHE}/{name}'
    if os.path.isdir(d): return d
    f = d + '.tgz'; os.makedirs(CACHE, exist_ok=True); pkg = name.rsplit('-', 1)[0]
    if not os.path.exists(f): print('下载', name); urllib.request.urlretrieve(f'https://registry.npmjs.org/{pkg}/-/{name}.tgz', f + '.part'); os.replace(f + '.part', f)
    if base64.b64encode(hashlib.sha512(open(f, 'rb').read()).digest()).decode() != NPM[name]: os.remove(f); sys.exit('模型文件对不上，再试一次')
    os.makedirs(d + '.part', exist_ok=True)
    with tarfile.open(f) as t:
        for m in t:
            if m.isfile(): open(f'{d}.part/{os.path.basename(m.name)}', 'wb').write(t.extractfile(m).read())
    os.replace(d + '.part', d); os.remove(f); return d
SR = 16000; HOP = 256
class Voice:
    def __init__(s):
        import numpy, onnxruntime as ort
        global np; np = numpy; a, v = (fetch(n) for n in NPM); go = lambda f: ort.InferenceSession(f, providers=['CPUExecutionProvider'])
        s.J = json.load(open(a + '/split.json')); s.enc, s.est, s.voc = go(a + '/encoder.onnx'), go(a + '/estimator.onnx'), go(b''.join(open(f'{v}/vocos.onnx.part{i}', 'rb').read() for i in (1, 2)))   # 作者切成两块，拼起来就是原文件
        s.tok = {}; s.lex = {}
        for l in open(a + '/tokens.txt', encoding='utf8'): l = l.rstrip('\n'); k = l.rfind(' '); s.tok[l[:k]] = int(l[k + 1:])
        for l in open(a + '/lexicon.txt', encoding='utf8'):
            p = l.split()
            if len(p) > 1: s.lex.setdefault(p[0], p[1:])
        s.mx = max(map(len, s.lex)); s.fix = sorted(FIX, key=len, reverse=True)
    def pinyin(s, t):
        o = []; i = 0
        while i < len(t):
            k = next((k for k in s.fix if t.startswith(k, i)), None)
            if k: o += FIX[k].split(); i += len(k); continue
            if t[i] in '，。': o.append(',.'['，。'.index(t[i])]); i += 1; continue
            stop = next((j for j in range(i + 1, len(t)) if t[j] in '，。' or any(t.startswith(k, j) for k in s.fix)), len(t))
            for n in range(min(s.mx, stop - i), 0, -1):
                if t[i:i + n] in s.lex: o += s.lex[t[i:i + n]]; i += n; break
            else: sys.exit(f'不会念「{t[i]}」，在 FIX 里写明读音')
        return o
    def say(s, t, seed=1, speed=1.):
        x = [s.tok[p] for p in s.pinyin(t)]
        mu, cum, fr = s.enc.run(None, {'x': np.array([x], np.int64), 'x_length': np.array([len(x)], np.int64), 'length_scale': np.array([1 / speed], np.float32)})
        n = int(fr[0]); T = -(-n // s.J['bucket']) * s.J['bucket']; q = np.zeros((1, 80, T), np.float32)
        q[:, :, :n] = mu[:, :, np.minimum(np.searchsorted(cum[0], np.arange(n) + .5), mu.shape[2] - 1)]; m = np.zeros((1, 1, T), np.float32); m[:, :, :n] = 1
        z = np.random.default_rng(seed).standard_normal(q.shape).astype(np.float32) * .667
        for k in range(s.J['steps']): z = z + np.float32(s.J['dts'][k]) * s.est.run(None, {'x': z, 'mu': q, 'mask': m, 'temb': np.array([s.J['timeEmb'][k]], np.float32)})[0]
        a, b, c = s.voc.run(None, {'mels': (z * s.J['melMul'][0] + s.J['melAdd'][0])[:, :, :n].astype(np.float32)}); S = a[0] * (b[0] + 1j * c[0])
        N = 1024; w = np.hanning(N + 1)[:-1]; y = np.zeros(N + HOP * (n - 1)); W = y.copy(); F = np.fft.irfft(S.T, n=N, axis=1) * w
        for t in range(n): y[t * HOP:t * HOP + N] += F[t]; W[t * HOP:t * HOP + N] += w * w
        return (y / np.maximum(W, 1e-8))[N // 2:len(y) - N // 2].astype(np.float32)
    def cut(s, parts, seed, speed):
        """念一整句，按停顿剪开。停顿的数目对不上就返回 None，换一种念法"""
        x = np.concatenate([s.say('，'.join(parts) + '。', seed, speed), np.zeros(int(.12 * SR), np.float32)]); v = x[abs(x) > .02 * abs(x).max()]; x = x * (.115 / np.sqrt(np.mean(v ** 2)))
        n = 80; k = len(x) // n; E = np.convolve(np.sqrt(np.mean(x[:k * n].reshape(-1, n) ** 2, 1)), np.ones(3) / 3, 'same'); q = E < E.max() * 10 ** -2; gap = []; i = 0
        while i < k:   # 安静 160 毫秒以上才算停顿，f 这种轻的字头不算
            if not q[i]: i += 1; continue
            j = i
            while j < k and q[j]: j += 1
            if j - i >= 32 or i == 0 or j == k: gap.append((i, j))
            i = j
        C = []; p = 0
        for a, b in gap + [(k, k)]:
            if a - p > 12: C.append((p, a))
            p = b
        if len(C) != len(parts): return None
        lo = E.max() * 10 ** -2.7; o = []
        for i, (a0, b0) in enumerate(C):   # 两边再放宽到真的没声音，剪早了会听成别的字
            a, b, A, B = a0, b0, C[i - 1][1] if i else 0, C[i + 1][0] if i + 1 < len(C) else k
            while a > max(A + (a0 - A) // 2, a0 - 18) and E[a - 1] > lo: a -= 1
            while b < min(B - (B - b0) // 3, b0 + 26) and E[b] > lo: b += 1
            y = x[max(0, a * n - int(.010 * SR)):min(len(x), b * n + int(.016 * SR))].copy(); f, g = int(.008 * SR), int(.024 * SR); y[:f] *= np.linspace(0, 1, f); y[-g:] *= np.linspace(1, 0, g); o.append(y)
        return o

# ---------- 存成 mp3 ----------
def even(y):
    """调到差不多响：轻的抬一点，重的压一点，还留四成起伏，不然听着像机器。太尖的峰顶压圆，不破音"""
    v = y[abs(y) > .02 * abs(y).max()]; r = 20 * np.log10(np.sqrt(np.mean(v ** 2))); y = y * 10 ** ((-14.5 + .4 * (r + 18.8) - r) / 20)
    a = abs(y); return np.where(a > .8, np.sign(y) * (.8 + .17 * np.tanh((a - .8) / .17)), y).astype(np.float32)
def mp3(y):
    """每一句是自己一段完整的 mp3，页面上可以只解开要用的那几句"""
    y = even(y)
    return subprocess.run('ffmpeg -v error -f f32le -ar 16000 -ac 1 -i - -c:a libmp3lame -b:a 32k -compression_level 0 -write_xing 0 -id3v2_version 0 -write_id3v1 0 -f mp3 -'.split(), input=y.tobytes(), stdout=subprocess.PIPE, check=True).stdout, round(len(y) * 1000 / SR)
def load():
    """现在有的录音：{词: (mp3, 毫秒)}"""
    if not os.path.exists(INDEX): return {}
    s = open(INDEX, encoding='utf8').read(); H = {}
    for f, v in ((r"VF='([^']+)'", r'VC=(\{.*?\});'), (r"VFN='([^']+)'", r'VCN=(\{.*?\});')):
        f, v = re.search(f, s), re.search(v, s)
        if f and v: b = open(ROOT + '/' + f.group(1), 'rb').read(); H.update({k: (b[o:o + n], ms) for k, (o, n, ms) in json.loads(v.group(1)).items()})
    return H
def pack(H, name):
    out = b''; V = {}
    for k in sorted(H): V[k] = [len(out), len(H[k][0]), H[k][1]]; out += H[k][0]
    f = f'{name}{hashlib.sha256(out).hexdigest()[:8]}.mp3'
    for o in os.listdir(ROOT):
        if re.fullmatch(name + r'[0-9a-f]{8}\.mp3', o) and o != f: os.remove(f'{ROOT}/{o}')
    open(f'{ROOT}/{f}', 'wb').write(out); print(f, len(V), '句', round(sum(v[2] for v in V.values()) / 1000), '秒', len(out) // 1024, 'KB'); return f, json.dumps(V, ensure_ascii=False, separators=(',', ':'))
def save(H):
    f, V = pack({k: v for k, v in H.items() if not NEAR(k)}, 'voice-'); g, W = pack({k: v for k, v in H.items() if NEAR(k)}, 'voice-near-')
    open(INDEX, 'w', encoding='utf8').write(f"/* 语音播报的录音，source/tools/voice.py 生成，不要手改。每一句：从第几个字节开始、多少个字节、多少毫秒 */\nconst VF='{f}',VC={V};\n/* 只有短途才用的，放在另一个文件里。最后多记一个 1 */\nconst VFN='{g}',VCN={W};for(const k in VCN)VC[k]=[...VCN[k],1];\n")
def picks(P=None):
    """每一句用的是哪种念法：{词: [整句, 第几段, 随机数, 快慢]}"""
    if P is None: return json.load(open(PICKS, encoding='utf8')) if os.path.exists(PICKS) else {}
    open(PICKS, 'w', encoding='utf8').write('{\n' + ',\n'.join(json.dumps(k, ensure_ascii=False) + ':' + json.dumps(P[k], ensure_ascii=False, separators=(',', ':')) for k in sorted(P)) + '\n}\n')
def ways(k):
    """一个词的几种念法。数字念慢一点"""
    for sd, sp in ((1, .94), (2, .9), (3, .98), (4, .86), (5, .92)) if k[0].isdigit() or k == '四十多样' else ((1, 1.04), (2, 1.0), (3, .96), (4, 1.06), (5, .92)):
        for p, i in WHERE[k][:2]: yield ['，'.join(p), i, sd, sp]

if __name__ == '__main__':
    a = sys.argv[1:]; H = load(); P = picks(); miss = [k for k in WHERE if k not in H]; old = [k for k in H if k not in WHERE]
    print('名单', len(WHERE), '句，缺', len(miss), '句', ' '.join(miss)); old and print('用不上了', ' '.join(old))
    if '--check' in a or not a and not miss and not old: sys.exit(bool(miss))
    if a[:1] in (['--try'], ['--pick']) and a[1] not in WHERE: sys.exit(f'名单里没有「{a[1]}」')
    V = Voice()
    def record(w): o = V.cut(w[0].split('，'), w[2], w[3]); return o and o[w[1]]
    good = lambda W: ((w, y) for w in W for y in [record(w)] if y is not None)
    if a[:1] == ['--try']:
        import wave
        for n, (w, y) in enumerate(good(ways(a[1])), 1):
            f = f'{CACHE}/{a[1]}-{n}.wav'
            with wave.open(f, 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((even(y) * 32767).astype('<i2').tobytes())
            print(n, f, '　整句：' + w[0])
        sys.exit()
    if a[:1] == ['--pick']: P[a[1]] = list(good(ways(a[1])))[int(a[2]) - 1][0]; todo = [a[1]]
    else: todo = list(WHERE) if '--all' in a else miss
    for k in todo:
        w, y = next(good(([P[k]] if k in P else []) + list(ways(k))), (0, 0))
        if not w: sys.exit(f'「{k}」念不清停顿，换一种说法')
        P[k] = w; H[k] = mp3(y); '--all' in a or print('录好', k)
    picks({k: v for k, v in P.items() if k in WHERE}); save({k: v for k, v in H.items() if k in WHERE}); print('接着跑 source/build.py')
