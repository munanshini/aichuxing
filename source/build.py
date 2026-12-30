"""把 source 里的文件拼成网页。

    python3 source/build.py                                    # 更新这个仓库的 index.html
    python3 source/build.py --website ../my-personal-website   # 再把同一版整份放进个人网站的仓库
    python3 source/build.py --proto /tmp/proto 2026-12-28       # 另出一份交互原型，今天固定在那一天
"""
import hashlib, json, os, shutil, sys
B = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://munanshini.github.io/aichuxing/'          # 这份网页自己的网址
WEB = 'https://zhangnanai.com/words/vibe-coding/aichuxing-next/'   # 个人网站上那份的网址，不让搜索引擎收录
LAB = 'https://zhangnanai.com/words/vibe-coding/'         # 「返回实验室」去哪；留空就不显示
TITLE = '爱出行 1.13'
PDESC = '「爱出行」1.13 的可点原型：出门前的行李清单和提醒。先选这次去干嘛（出差、旅行、爬山、周末出游、露营、去海边、骑行、带娃出门，也能自己定），再选去哪、哪天，按天气配好清单；箱子和包左右滑着换，点一样装一样，头部一句大字说现在最要紧的事，还能念给你听。「我的」里按出差、旅行、附近分好行程，能记下自己常带的东西和出门要做的事，几点叫自己选。手机画面，蓝天、飞机和实景照片；天气是样例，今天固定在 2026 年 12 月 28 日。也叫行李清单、打包清单、出行准备应用原型。'
DESC = '出门前，该带的都带上。去哪座城市都能搜，飞机、高铁、开车各算各的出门时间，按天气配好行李清单；爬山、露营、周末出游这些短途看天气挑日子，自己常带的东西每趟自动放进清单，还差什么能念给你听，到点提醒。'
ICON = "<link rel=\"icon\" href=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 48 48'%3E%3Cpath d='M48 0V34A14 14 0 0 1 20 34V28L19.5 27.5L47 0Z' fill='%2303C8FF'/%3E%3Cpath d='M48 0H14A14 14 0 0 0 14 28H20Z' fill='%230065F5'/%3E%3C/svg%3E\">"

read = lambda f: open(os.path.join(B, f), encoding='utf8').read()
js = ''.join(read('js/' + f) for f in sorted(os.listdir(B + '/js')) if f.endswith('.js'))   # 按文件名前面的数字排先后
meta = lambda k, v, a='name': f'<meta {a}="{k}" content="{v}">\n'
# 这一版的指纹。网慢先打开了旧网页的，靠它认出有新版
VER = lambda: hashlib.sha256((TITLE + read('style.css') + read('body.html') + js).encode()).hexdigest()[:10]
def page(site, sim=''):
    head = (meta('claude:search', PDESC) + meta('sim', sim) + meta('color-scheme', 'light') if sim else meta('description', DESC) + (meta('robots', 'noindex') if site == WEB else '') + (meta('lab', LAB) if LAB else '') + f'<link rel="canonical" href="{site}">\n'
            + meta('apple-mobile-web-app-title', '爱出行') + meta('apple-mobile-web-app-capable', 'yes') + meta('mobile-web-app-capable', 'yes') + '<link rel="apple-touch-icon" href="icon-180.png">\n' + meta('theme-color', '#0B1B44')
            + ''.join(meta('og:' + k, v, 'property') for k, v in [('type', 'website'), ('site_name', '爱出行'), ('title', TITLE), ('description', DESC),
                      ('url', site), ('image', site + 'share.jpg'), ('image:width', '1200'), ('image:height', '630')]))
    return f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{TITLE}</title>
{meta('ver', VER())}{head}{ICON}
<link rel="preload" as="image" href="plane.webp">
<style>
{read('style.css')}</style></head><body>
{read('body.html')}
<script>
{js}</script></body></html>
'''

R = os.path.dirname(B)
# 没网也能用：每个文件记一个指纹，写进 sw.js。c、m、p 是各城市的照片和地图，常去才存；n 是短途的照片，只有短途才用的物品图也一样，要用才存；其余的第一次打开就存
DIRS = ('c', 'm', 'n', 'p', 's', 't'); EXT = ('.webp', '.woff2', '.mp3')
names = sorted([f for f in os.listdir(R) if f.endswith(EXT)] + [d + '/' + f for d in DIRS if os.path.isdir(os.path.join(R, d)) for f in os.listdir(os.path.join(R, d)) if f.endswith(EXT)])
FILES = {f: hashlib.sha256(open(os.path.join(R, f), 'rb').read()).hexdigest()[:10] for f in names}
# 网站定时取天气用的城市和坐标，从 00-data.js 里抄出来，只有这一个来源
import re
data = read('js/00-data.js'); CT = re.findall(r"^(\w+):\{n:'[^']+',en:.*?tz:'([^']+)',ll:\[([-\d.]+),([-\d.]+)\]", data, re.M)
order = re.findall(r"'(\w+)'", re.search(r"ORDER\s*=\s*\[([^\]]+)\]", js).group(1)) if re.search(r"ORDER\s*=\s*\[", js) else [c[0] for c in CT]
assert len(CT) == 15 and sorted(order) == sorted(c[0] for c in CT), '城市没认全'
P = {c[0]: c for c in CT}
WXC = {'order': order, 'lat': [P[k][2] for k in order], 'lon': [P[k][3] for k in order], 'tz': [P[k][1] for k in order]}
# 短途的去处和能选的居住城市，另取一份：多两列风，山上按山的高度取。也只有一个来源：02b-near.js
near = read('js/02b-near.js'); HM = re.findall(r"'?(@?\w+)'?:\['[^']+',\[([-\d.]+),([-\d.]+)\]", re.search(r"const HOME=\{(.*?)\};", near).group(1))
NP = re.findall(r"^(\w+):\{(?:hc:'@\w+',)?n:'[^']+',ll:\[([-\d.]+),([-\d.]+)\],ele:(\d+)", near, re.M); EL = {'@beijing': 44, '@chengdu': 500, '@hongkong': 30}
assert len(HM) == 7 and len(NP) == len(re.findall(r"^\w+:\{(?:hc:'@\w+',)?n:'", near[near.index('const NPL='):near.index('const WORDN=')], re.M)) >= 30, '去处没认全'
NWL = [(k, a, o, EL.get(k, 10)) for k, a, o in HM] + [(k, a, o, int(e)) for k, a, o, e in NP]
WXN = {'days': 12, 'order': [x[0] for x in NWL], 'lat': [x[1] for x in NWL], 'lon': [x[2] for x in NWL], 'ele': [x[3] for x in NWL], 'tz': ['Asia/Shanghai'] * len(NWL)}
# 更多城市：一份名单取回所有的天气，网页自己挑用得上的。国内都是一个时区，国外的一座一个。来源是 00b-cities.js
MORE = read('js/00b-cities.js'); mc = lambda k: [l.split('|') for l in re.search(k + r'=`(.*?)`', MORE, re.S).group(1).split('\n')]
C2, W2 = mc('CN2'), mc('CW2'); ll = lambda r, i: r[3].split(',')[i]
assert len(C2) > 380 and len(W2) > 140 and len({r[0] for r in C2 + W2} | set(order)) == len(C2) + len(W2) + len(order) and not {r[0] for r in C2 + W2} & {k for k, *_ in NP}, '更多城市没认全，或者编号撞了'
WXM = {'days': 10, 'order': [r[0] for r in C2 + W2], 'lat': [ll(r, 0) for r in C2 + W2], 'lon': [ll(r, 1) for r in C2 + W2], 'tz': ['Asia/Shanghai'] * len(C2) + [r[9] for r in W2]}
# 只有短途才用得上的物品图：短途的清单里有，出差旅行的清单和物品库里没有
cut = lambda s, a, b: s[s.index(a):s.index(b, s.index(a))]
key = lambda s: set(re.findall(r"[ ,{\n](\w+):\{n:'", s))
FAR = key(cut(read('js/02-trip.js'), 'const CAT=', 'const PLUG')) | set(re.findall(r"\['(\w+)','[^']+','(?:case|pack)',/", read('js/03-data.js')))
NIT = (key(cut(near, 'const NC={', '/* 清单按哪份预报配')) | set(re.findall(r"\['(\w+)','[^']+'\]", cut(read('js/11b-scene.js'), 'const SLB=', 'let SE;')))) - FAR | {'trunk', 'hpack'}
assert 30 < len(NIT) < 60, '短途的物品图没认全'
SHELL = [f for f in names if f[:2] not in ('c/', 'm/', 'n/', 'p/') and not f.endswith('.mp3') and not (f[:2] == 's/' and re.sub(r'(-[01])?\.webp$', '', f[2:]) in NIT)] + ['c/shenzhen.webp']   # 播报的声音跟着城市照片一起存，不拦着网页先能用
open(os.path.join(R, 'sw.js'), 'w', encoding='utf8').write(read('sw.js').replace('__FILES__', json.dumps(FILES, separators=(',', ':'))).replace('__SHELL__', json.dumps(SHELL, separators=(',', ':'))))
print('sw.js', len(FILES), '个文件，先存', len(SHELL), '个')
save = lambda d, s: open(os.path.join(d, 'index.html'), 'w', encoding='utf8').write(s)
save(R, page(SITE)); print('index.html', len(page(SITE).encode()) // 1024, 'KB')
# 交互原型：把「今天」定在某一天，登录后先选目的，示例行程换成短途。整份放进一个文件夹
if '--proto' in sys.argv:
    W, day = sys.argv[sys.argv.index('--proto') + 1:][:2]; TITLE = '爱出行 1.13 交互原型'
    shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
    for f in sorted(os.listdir(R)):
        p = os.path.join(R, f)
        if os.path.isdir(p) and f in DIRS: shutil.copytree(p, W + '/' + f)
        elif f.endswith(('.webp', '.woff2', '.mp3')): shutil.copy(p, W)
    save(W, page('', day)); print('原型', W, sum(len(f) for _, _, f in os.walk(W)), '个文件')
if '--website' in sys.argv:
    W = os.path.join(sys.argv[sys.argv.index('--website') + 1], 'public/words/vibe-coding')
    if not os.path.isdir(W): sys.exit('没找到 ' + W)
    W += '/aichuxing-next'; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
    for f in sorted(os.listdir(R)):
        p = os.path.join(R, f)
        if os.path.isdir(p) and f in DIRS: shutil.copytree(p, W + '/' + f)
        elif f.endswith(('.webp', '.woff2', '.jpg', '.png', '.js', '.mp3', '.webmanifest')): shutil.copy(p, W)
    json.dump(WXC, open(W + '/weather-cities.json', 'w'), separators=(',', ':')); json.dump(WXN, open(W + '/weather-near-cities.json', 'w'), separators=(',', ':')); json.dump(WXM, open(W + '/weather-more-cities.json', 'w'), separators=(',', ':'))
    save(W, page(WEB)); print('个人网站', W, sum(len(f) for _, _, f in os.walk(W)), '个文件')
