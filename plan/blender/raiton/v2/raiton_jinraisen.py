# 035 Raiton: Jinraisen v2 (Raiton rehberi kart 035, palet E): ok başlı hızlı elektrik atışı.
# ok: küçük üçgen uç + açık düz gövde (iki ince paralel çizgi, içi boş) + arka kanatlarda ince zikzak; yay / dev ok yok.
# sap: dünyada kalan düz iz (birim boy, -Z ileri); centik: darbe yüzeyinde tek sivri ışık çentiği; topla: el önünde küçük üçgen uç.
# Çıkış: godot/data/fx_raiton_jinraisen.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r3140_yardim import *

basla(35)
o = Y()
uc = [V(-0.12, -0.05, 0), V(0, 0.32, 0), V(0.12, -0.05, 0)]          # üçgen uç: iki kenar kanal (dolu değil, kesik hat)
o.ekle(kanal([uc[0], uc[1]], lambda u: 0.035, G=1.0, B=0.0, R=(0.6, 1.0)))
o.ekle(kanal([uc[2], uc[1]], lambda u: 0.035, G=1.0, B=0.1, R=(0.6, 1.0)))
o.ekle(kanal([uc[0], V(0, 0.0, 0), uc[2]], lambda u: 0.02, G=0.6, B=0.2, R=(0.6, 0.6)))
for sx in (-1, 1):   # açık düz gövde: iki ince paralel hat
    o.ekle(kanal([V(sx * 0.025, -1.4, 0), V(sx * 0.025, -0.02, 0)], lambda u: 0.014, G=0.8, B=0.3, R=(0.0, 0.6)))
for sx in (-1, 1):   # arka kanatlar: ince zikzak
    for z in (-1, 1):
        pts = [V(0, -1.05, 0)]
        for i in range(1, 6):
            pts.append(V(sx * 0.05 * i * (1.2 if i % 2 else 0.7), -1.05 - 0.08 * i, z * 0.03 * i))
        o.ekle(kanal(pts, lambda u: 0.012, G=0.2, B=0.5 + 0.2 * z, R=(0.0, 0.1)))
d2 = Y()   # aynı ok 90° döndürülmüş ikinci düzlemde (yandan da okunur)
d2.ekle(o)
d2.tasi(Matrix.Rotation(math.pi / 2, 4, 'Y'))
o.ekle(d2)
o.kur("ok", sert=True)
s = Y()
s.ekle(kanal([V(0, 0, 0), V(0, 1, 0)], lambda u: 0.02, G=0.9, B=0.0, A=lambda u: 0.3 + 0.7 * u))
s.kur("sap", sert=True)
c = Y()
c.ekle(kanal([V(0, -0.1, 0), V(0, 0.9, 0)], lambda u: 0.09 * (1 - u) + 0.004, G=1.0, B=0.0))   # tek uzun sivri çentik (gelişe doğru)
for k in range(4):
    a = k / 4 * math.tau + 0.4
    c.ekle(kanal([V(0, 0, 0), V(math.cos(a) * 0.22, -0.05, math.sin(a) * 0.22)], lambda u: 0.04 * (1 - u) + 0.003, G=0.5, B=0.3))
c.kur("centik", sert=True)
t = Y()
t.ekle(kanal([V(-0.05, 0, 0), V(0, 0.12, 0), V(0.05, 0, 0), V(-0.05, 0, 0)], lambda u: 0.012, G=0.8, B=0.0))
t.ekle(kanal(simsek_yol(V(0, 0, 0), V(0, -0.35, 0), 3, 0.25, 351), lambda u: 0.01, G=0.2, B=0.5))
t.kur("topla", sert=True)
disa_aktar("raiton_jinraisen")
if "--onizle" in sys.argv:
    onizle_sira("raiton_jinraisen", "E", yukseklik=0.0)
