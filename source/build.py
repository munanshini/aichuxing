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
TITLE = '爱出行 1.7'
PDESC = '「爱出行」1.8 的可点原型：在长途出差、旅行之外，加上爬山、周末出游、露营、去海边、骑行、带娃出门这些一两天的短途。先选去干嘛，再选去哪、哪天，按天气和天黑的时间配好清单、提醒和那天的走法，也能自己定一个目的。手机画面在左，右边是目录和每一屏的规则。蓝色为主，有一个会走路的小背包。'
DESC = '出门前，该带的都带上。装一样亮一扇窗，带了什么、还差什么能念给你听，两地时间、到点提醒、15 座城市的行李清单。'
ICON = "<link rel=\"icon\" href=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 48 48'%3E%3Cpath d='M48 0V34A14 14 0 0 1 20 34V28L19.5 27.5L47 0Z' fill='%2303C8FF'/%3E%3Cpath d='M48 0H14A14 14 0 0 0 14 28H20Z' fill='%230065F5'/%3E%3C/svg%3E\">"

read = lambda f: open(os.path.join(B, f), encoding='utf8').read()
js = ''.join(read('js/' + f) for f in sorted(os.listdir(B + '/js')) if f.endswith('.js'))   # 按文件名前面的数字排先后
meta = lambda k, v, a='name': f'<meta {a}="{k}" content="{v}">\n'
def page(site, sim=''):
    head = (meta('claude:search', PDESC) + meta('sim', sim) + meta('color-scheme', 'light') if sim else meta('description', DESC) + (meta('robots', 'noindex') if site == WEB else '') + (meta('lab', LAB) if LAB else '') + f'<link rel="canonical" href="{site}">\n'
            + meta('apple-mobile-web-app-title', '爱出行') + meta('theme-color', '#0B1B44')
            + ''.join(meta('og:' + k, v, 'property') for k, v in [('type', 'website'), ('site_name', '爱出行'), ('title', TITLE), ('description', DESC),
                      ('url', site), ('image', site + 'share.jpg'), ('image:width', '1200'), ('image:height', '630')]))
    return f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{TITLE}</title>
{head}{ICON}
<link rel="preload" as="image" href="plane.webp">
<style>
{read('style.css')}</style></head><body>
{read('body.html')}
<script>
{js}</script></body></html>
'''

R = os.path.dirname(B)
# 没网也能用：每个文件记一个指纹，写进 sw.js。c、m、p 是各城市的照片和地图，常去才存；其余的第一次打开就存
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
SHELL = [f for f in names if f[:2] not in ('c/', 'm/', 'n/', 'p/') and not f.endswith('.mp3')] + ['c/shenzhen.webp']   # 播报的声音跟着城市照片一起存，不拦着网页先能用
open(os.path.join(R, 'sw.js'), 'w', encoding='utf8').write(read('sw.js').replace('__FILES__', json.dumps(FILES, separators=(',', ':'))).replace('__SHELL__', json.dumps(SHELL, separators=(',', ':'))))
print('sw.js', len(FILES), '个文件，先存', len(SHELL), '个')
save = lambda d, s: open(os.path.join(d, 'index.html'), 'w', encoding='utf8').write(s)
save(R, page(SITE)); print('index.html', len(page(SITE).encode()) // 1024, 'KB')
# 交互原型：把「今天」定在某一天，登录后先选目的，示例行程换成短途。整份放进一个文件夹
if '--proto' in sys.argv:
    W, day = sys.argv[sys.argv.index('--proto') + 1:][:2]; TITLE = '爱出行 1.8 交互原型'
    shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
    for f in sorted(os.listdir(R)):
        p = os.path.join(R, f)
        if os.path.isdir(p) and f in DIRS: shutil.copytree(p, W + '/' + f)
        elif f.endswith(('.webp', '.woff2', '.mp3')): shutil.copy(p, W)
    save(W, page('', day).replace('爱出行 1.7 交互原型', TITLE)); print('原型', W, sum(len(f) for _, _, f in os.walk(W)), '个文件')
if '--website' in sys.argv:
    W = os.path.join(sys.argv[sys.argv.index('--website') + 1], 'public/words/vibe-coding')
    if not os.path.isdir(W): sys.exit('没找到 ' + W)
    W += '/aichuxing-next'; shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
    for f in sorted(os.listdir(R)):
        p = os.path.join(R, f)
        if os.path.isdir(p) and f in DIRS: shutil.copytree(p, W + '/' + f)
        elif f.endswith(('.webp', '.woff2', '.jpg', '.js', '.mp3', '.webmanifest')): shutil.copy(p, W)
    json.dump(WXC, open(W + '/weather-cities.json', 'w'), separators=(',', ':'))
    save(W, page(WEB)); print('个人网站', W, sum(len(f) for _, _, f in os.walk(W)), '个文件')
