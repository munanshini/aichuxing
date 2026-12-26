"""裁照片。原图用 Unsplash 上能免费用的，编号记到 照片出处.md。

    pip install pillow
    python3 source/tools/photos.py place 原图.jpg barcelona-4            # 去处的照片，写进 p/
    python3 source/tools/photos.py city 原图.jpg lisbon 0,34,800,567     # 城市大图，写进 c/，后面是裁切框，可不写
    python3 source/tools/photos.py windows                              # 按 js/05-hero.js 里的 BG 重裁舷窗小图，写进 t/，要装 node
"""
import json, os, re, subprocess, sys
from PIL import Image
import _data
R = _data.ROOT

def crop(f, box):
    im = Image.open(f).convert('RGB')
    return im.crop(tuple(int(v) for v in box.split(','))) if box else im

def place(f, name, box=None):
    im = crop(f, box); im.thumbnail((900, 900) if im.width > im.height else (720, 960), Image.LANCZOS); im.save(f'{R}/p/{name}.webp', quality=70, method=6)
    print('p/' + name + '.webp', im.size)

def city(f, name, box=None):
    im = crop(f, box); im.thumbnail((1600, 1600), Image.LANCZOS); im.save(f'{R}/c/{name}.webp', quality=70, method=6)
    print('c/' + name + '.webp', im.size)

def windows():
    s = open(_data.SRC + '/js/05-hero.js', encoding='utf8').read(); m = re.search(r'const BG=(\{.*?\});\n', s, re.S).group(1)
    bg = json.loads(subprocess.run(['node', '-e', 'console.log(JSON.stringify(' + m + '))'], capture_output=True, text=True, check=True).stdout); n = 0
    for k, L in bg.items():
        if k == 'shenzhen': continue
        for i, e in enumerate(L):
            if not e: continue
            im = Image.open(f'{R}/{e[0]}.webp').convert('RGB'); W, H = im.size; w = min(W, H * 3 / 4 * .96); h = w * 4 / 3; x = min(max(W * e[1] - w / 2, 0), W - w); y = min(max(H * e[2] - h * .55, 0), H - h)
            im.crop((round(x), round(y), round(x + w), round(y + h))).resize((258, 344), Image.LANCZOS).save(f'{R}/t/{k}-{i}.webp', quality=70, method=6); n += 1
    print('t/ 重裁', n, '张')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['windows']: windows()
    elif a[:1] in (['place'], ['city']) and len(a) in (3, 4): {'place': place, 'city': city}[a[0]](*a[1:])
    else: sys.exit(__doc__)
