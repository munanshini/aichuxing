"""把 source 里的文件拼成上一层的 index.html。改完源码运行：python3 source/build.py"""
import os
B = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://munanshini.github.io/aichuxing/'          # 这份网页自己的网址
LAB = 'https://zhangnanai.com/words/vibe-coding/'         # 「返回实验室」去哪；留空就不显示
TITLE = '爱出行 1.6 演示版'
DESC = '出门前，该带的都带上。装一样亮一扇窗，两地时间、到点提醒、15 座城市的行李清单。'
ICON = "<link rel=\"icon\" href=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 48 48'%3E%3Cpath d='M48 0V34A14 14 0 0 1 20 34V28L19.5 27.5L47 0Z' fill='%2303C8FF'/%3E%3Cpath d='M48 0H14A14 14 0 0 0 14 28H20Z' fill='%230065F5'/%3E%3C/svg%3E\">"

read = lambda f: open(os.path.join(B, f), encoding='utf8').read()
js = ''.join(read('js/' + f) for f in sorted(os.listdir(B + '/js')) if f.endswith('.js'))   # 按文件名前面的数字排先后
meta = lambda k, v, a='name': f'<meta {a}="{k}" content="{v}">\n'
head = (meta('description', DESC) + (meta('lab', LAB) if LAB else '') + f'<link rel="canonical" href="{SITE}">\n'
        + meta('apple-mobile-web-app-title', '爱出行') + meta('theme-color', '#0B1B44')
        + ''.join(meta('og:' + k, v, 'property') for k, v in [('type', 'website'), ('site_name', '爱出行'), ('title', TITLE), ('description', DESC),
                  ('url', SITE), ('image', SITE + 'share.jpg'), ('image:width', '1200'), ('image:height', '630')]))
html = f'''<!DOCTYPE html>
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
open(os.path.join(B, '..', 'index.html'), 'w', encoding='utf8').write(html)
print('index.html', len(html.encode()) // 1024, 'KB')
