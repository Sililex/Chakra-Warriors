# Kamp / meşale ateşi (2026-12-25): gövdesi olan, yükselirken incelip kopan alev dilleri + kor + kıvılcım. Çıkış: data/fx_kampates.bin
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from klan_kit import *
basla(77)
R = random.uniform
# alev dili: şişkin dip, burularak incelen uç; kapalı hacim (kart değil). B = dilin evresi, R = yükseklik
def dil(merkez, boy, en, faz, bur):
    def f(u, v):
        a = v * math.tau; r = en * (math.sin(math.pi * min(1, .12 + u * .88) ** .62) ** .9) * (1 - .15 * u) * (1 + .22 * math.sin(3 * a + faz * 9 + u * 4))
        k = .16 * boy * u * u
        return (Vector((merkez[0] * (1 - .55 * u) + k * math.sin(faz * 6.28 + u * bur) + r * math.cos(a), merkez[1] * (1 - .55 * u) + k * math.cos(faz * 6.28 + u * bur) + r * math.sin(a), boy * u)), u, .5, faz, 1)
    return yuzey(f, 14, 12, kapali_v=True)
al = YA()
for i, (x, y, b, e) in enumerate([(0, 0, 1.15, .2), (.17, .05, .82, .15), (-.15, .1, .9, .15), (.03, -.17, .76, .15), (-.1, -.12, .62, .13), (.12, .17, .66, .13)]):
    al.ekle(dil((x, y), b, e, i / 6, 2.2 + i * .3))
al.kur("alev")
# ayrılan küçük alev yalımı
dil((0, 0), .3, .07, .3, 2).kur("yalim")
# kor yatağı: odunların arasında kızaran topaklar
ko = YA()
for k in range(26):
    a = k * 2.4; r = .3 * math.sqrt(k / 26); s = R(.03, .06); o = Vector((math.cos(a) * r, math.sin(a) * r, .07 + .03 * (1 - r * 3)))
    ko.ekle(yuzey(lambda u, v, o=o, s=s, k=k: (o + Vector((math.sin(u * math.pi) * math.cos(v * math.tau) * s * (1 + .3 * math.sin(v * 13 + k)), math.sin(u * math.pi) * math.sin(v * math.tau) * s, math.cos(u * math.pi) * s * .7)), u, 0, k / 26, 1), 4, 6, kapali_v=True))
ko.kur("sert_kor")
disa_aktar("kampates", seviye=1); onizle("kampates")
