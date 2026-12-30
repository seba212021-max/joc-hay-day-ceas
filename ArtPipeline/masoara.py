"""Cifrele din STIL.md: nuanță, luminozitate și micro-contrast pe zone. Utilizare: masoara.py imagine.png zona=x0,y0,x1,y1 ..."""
import sys, colorsys, numpy as np
from PIL import Image, ImageFilter
def masoara(im, box):
    a = np.asarray(im.crop(box).convert('RGB'), np.float32); m = a.reshape(-1, 3).mean(0) / 255; h, s, v = colorsys.rgb_to_hsv(*m); L = Image.fromarray((a @ np.array([.299, .587, .114])).clip(0, 255).astype(np.uint8)); f = np.asarray(im.convert('L'), np.float32); g = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(4)), np.float32); x0, y0, x1, y1 = box
    px = np.array([colorsys.rgb_to_hsv(*p) for p in a.reshape(-1, 3)[::3] / 255]); return dict(nuanta=round(h * 360, 1), S=round(s, 2), V=round(v, 2), V_median=round(float(np.median(px[:, 2])), 2), micro=round(float((f - g)[y0:y1, x0:x1].std()), 1))
if __name__ == '__main__':
    im = Image.open(sys.argv[1]).convert('RGB')
    for z in sys.argv[2:]: n, b = z.split('='); print(n, masoara(im, tuple(int(v) for v in b.split(','))))
