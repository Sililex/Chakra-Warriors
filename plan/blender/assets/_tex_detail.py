"""_tmp/assets/tex/<kaynak>.png -> _tmp/assets/tex/detail/D_<kaynak>.png : gri, düşük kontrastlı ayrıntı dokusu.
Bina malzemelerinde doku x mevcut renk çarpılır (glTF baseColorTexture x baseColorFactor); doku gri ve ortalaması sabit
olduğundan onaylı renk tonu değişmez, yalnız ayrıntı (derz, damar, kiremit sırası) eklenir.
Doğrusal ortalama MEAN_LIN; sapma kategoriye göre (anime: düşük kontrast). Normal Python (PIL + numpy) ile çalışır:
    python plan/blender/assets/_tex_detail.py
"""
import os, json
import numpy as np
from PIL import Image, ImageFilter

ROOT = r"D:\Naruto 3D Game"
SRC = os.path.join(ROOT, "_tmp", "assets", "tex")
DST = os.path.join(SRC, "detail")
MEAN_LIN = 0.80          # doğrusal ortalama (taban rengi çarpanı = renk / MEAN_LIN)
MEAN_HI = 0.93           # _hi sürümü: doğrusal rengi 0,80'den açık malzemeler (çarpan 1'i aşmasın)
# kaynak -> hedef bağıl sapma (std / ortalama), bulanıklık yarıçapı (foto gürültüsü yok)
SPEC = {
    "M_wood": (0.10, 0.6), "M_plaster": (0.025, 4.0), "M_roof_tile": (0.12, 0.6), "M_stone": (0.10, 0.6),
    "flora_rock": (0.06, 1.5), "M_concrete": (0.045, 2.0), "M_metal_dark": (0.08, 0.8), "M_cloth_noren": (0.045, 2.0),
    "M_paper": (0.04, 1.0), "M_tatami": (0.08, 0.5), "flora_bark_smooth": (0.09, 0.6), "bark_broadleaf": (0.10, 0.6),
    "ground_dirt": (0.05, 1.5), "ground_cobble": (0.11, 0.6), "ground_paving": (0.09, 0.6), "ground_rock": (0.10, 0.6),
    "ground_sand": (0.07, 0.8), "ground_snow": (0.02, 3.0), "ground_grass": (0.08, 0.8),
}


def to_lin(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def to_srgb(a):
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - 0.055)


def make(name, rel_std, blur, mean=MEAN_LIN, suffix=""):
    im = Image.open(os.path.join(SRC, name + ".png")).convert("RGB")
    if blur > 0:   # dikişsizlik korunur: 3x3 döşeyip bulanıklaştır, ortayı kes
        w, h = im.size
        big = Image.new("RGB", (w * 3, h * 3))
        for i in range(3):
            for j in range(3):
                big.paste(im, (i * w, j * h))
        im = big.filter(ImageFilter.GaussianBlur(blur)).crop((w, h, 2 * w, 2 * h))
    a = to_lin(np.asarray(im, dtype=np.float64) / 255.0)
    lum = a @ np.array([0.2126, 0.7152, 0.0722])
    r = lum / lum.mean()                       # ortalaması 1
    s = r.std()
    r = 1.0 + (r - 1.0) * (rel_std / max(s, 1e-6))
    for _ in range(4):                         # derzler çok koyulaşmasın; üst sınır doğrusal 1; ortalama tekrar 1
        r = np.clip(r, 0.72, 1.0 / mean)
        r = r / r.mean()
    lin = np.clip(r * mean, 0, 1)
    out = (to_srgb(lin) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(out, "L").save(os.path.join(DST, "D_" + name + suffix + ".png"), optimize=True)
    return float(lin.mean()), float(lin.std()), float(lin.min()), float(lin.max())


if __name__ == "__main__":
    os.makedirs(DST, exist_ok=True)
    stats = {}
    for n, (st, bl) in SPEC.items():
        stats[n] = make(n, st, bl)
        print("D_%s mean=%.3f std=%.3f min=%.3f max=%.3f" % ((n,) + stats[n]))
        stats[n + "_hi"] = make(n, st, bl, MEAN_HI, "_hi")   # çok açık renkler (kar, beyaz sıva) için
        print("D_%s_hi mean=%.3f std=%.3f min=%.3f max=%.3f" % ((n,) + stats[n + "_hi"]))
    with open(os.path.join(DST, "stats.json"), "w") as fh:
        json.dump(stats, fh, indent=1)
