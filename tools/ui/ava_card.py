"""头像排版：把 ava.py 拍的透明头像 raw_<id>.png 做成圆头像用的 168×168 卡片（浅底 + 深一点的小山坡 + 白色剪边）。
用法：python3 tools/ui/ava_card.py raw 图目录 id:颜色:放大:左移:上移 …   例：oudi:58b36b:1.16:0:0"""
import colorsys, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = sys.argv[1]; OUT = os.path.join(os.path.dirname(__file__), '../../src/ui2/ava'); S = 504
def tone(h, l, smin=0.36): r, g, b = (int(h[i:i+2], 16) / 255 for i in (0, 2, 4)); a, _, s = colorsys.rgb_to_hls(r, g, b); return tuple(round(v * 255) for v in colorsys.hls_to_rgb(a, l, max(s, smin)))
for spec in sys.argv[2:]:
    k, c, z, dx, dy = spec.split(':'); z, dx, dy = float(z), float(dx), float(dy); r = Image.open(f'{D}/raw_{k}.png').convert('RGBA'); w = 384 / z; x0, y0 = (384 - w) / 2 + dx, dy
    r = r.crop((round(x0), round(y0), round(x0 + w), round(y0 + w))).resize((S, S), Image.LANCZOS); a = np.asarray(r).astype(np.float32); x = a[..., :3] / 255 * 1.30; y = x.mean(-1, keepdims=True); x = (y + (x - y) * 1.22).clip(0, None); rgb = 255 * np.where(x > .75, .75 + .25 * np.tanh((x - .75) / .25), x) ** 0.96; al = r.getchannel('A')
    bg = Image.new('RGB', (S, S), tone(c, .80)); ImageDraw.Draw(bg).ellipse((-S * .18, S * .69, S * 1.18, S * 1.9), fill=tone(c, .68))
    ed = al.point(lambda v: 255 if v > 90 else 0).filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(1.5)); bg.paste((255, 254, 248), (0, 0), ed); bg.paste(Image.fromarray(rgb.clip(0, 255).astype(np.uint8)), (0, 0), al)
    bg.resize((168, 168), Image.LANCZOS).save(f'{OUT}/{k}.webp', quality=88); print(k)
