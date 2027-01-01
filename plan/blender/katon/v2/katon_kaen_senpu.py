# Katon: Kaen Senpū v2 (Katon rehberi kart 41, palet F): kullanıcının bel hizasında hızla süpüren ALÇAK ateş eteği.
# serit: ~220° yay boyunca yassı, geniş alev şeridi (iç yarıçap ~0.9, dış ~2.6); ARKA ucu yere iner, ÖN ucu dış kenarını kaldırır;
# dış kenarında ileri yatık kısa diller. Oyunda iki şerit 180° arayla birbirini kovalar. En yüksek nokta ~1.2 m: baş ve omuz hiç örtülmez.
# kivilcim: temas yönüne savrulan küçük kıvılcım dili. iz dokusu: ayakların çevresinde halka yanık. Çıkış: godot/data/fx_katon_kaen_senpu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(41)

# ---------------------------------------------------------------- 1) yassı şerit: yay boyunca ızgara (u = yay, w = iç → dış)
s = Yap()
NU, NW = 34, 6
YAY = math.radians(220)
ham = []
for i in range(NU):
    u = i / (NU - 1)          # 0 = arka (iz), 1 = ön (süpüren kenar)
    a = -u * YAY              # saat yönünde süpürür (oyunda -Y dönüşüyle aynı)
    satir = []
    for j in range(NW):
        w = j / (NW - 1)
        gen = 1.75 * math.sin(math.pi * (0.01 + 0.96 * u)) ** 0.55            # iki uç sivri: arka iz incelir, ön kenar dil gibi
        r = 1.6 + gen * (w - 0.35)                                             # iç kenar ~1.0, dış ~2.75 (ortada)
        z = 0.85 - 0.75 * (1 - u) ** 1.6                                            # arka uç yere iner (0.1 m), ön uç bel hizası
        z += 0.32 * w * u ** 1.2                                                    # ön uçta dış kenar kalkar
        z += 0.06 * math.sin(u * 17 + w * 3)
        p = Vector((math.cos(a) * r, math.sin(a) * r, z))
        # köşe rengi: R = arkaya doğru soğuma (yay ucunda 1), B = ton (dış kenar ve ön sıcak)
        satir.append(s.nokta(p, 1.0 - u, 0.3, 0.45 + 0.35 * u - 0.15 * w, (u, w)))
    ham.append(satir)
for i in range(NU - 1):
    for j in range(NW - 1):
        s.F.append((ham[i][j], ham[i + 1][j], ham[i + 1][j + 1], ham[i][j + 1]))
# dış kenarda süpürme yönüne (ön) yatık kısa diller
for k in range(11):
    u = 0.12 + k / 10 * 0.86
    a = -u * YAY
    r = 1.6 + 1.75 * math.sin(math.pi * (0.04 + 0.92 * u)) ** 0.55 * 0.65
    z = 0.85 - 0.75 * (1 - u) ** 1.6 + 0.32 * u ** 1.2
    p0 = Vector((math.cos(a) * r * 0.97, math.sin(a) * r * 0.97, z))
    teg = Vector((math.sin(a), -math.cos(a), 0))       # süpürme yönü (ileri)
    dis = Vector((math.cos(a), math.sin(a), 0))
    boy = random.uniform(0.35, 0.7) * (0.5 + u)
    pts = [p0 + (teg * 0.8 + dis * 0.4 + Vector((0, 0, 0.5))).normalized() * boy * (q / 6) + Vector((0, 0, 0.1 * math.sin(q))) * (q / 6) for q in range(7)]
    s.ekle(tup(pts, lambda q: (0.14 * (1 - q) ** 0.8 + 0.006, 0.14 * (1 - q) ** 0.8 + 0.006), m=5, bas=0.4, ton=0.7))
# yere değen arka uçta küçük yalayan diller
for k in range(3):
    a = -random.uniform(0.0, 0.25) * YAY
    p0 = Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, 0.1))
    yol = egri(p0, Vector((math.sin(a), -math.cos(a), 0.6)).normalized(), 0.45, 0.0, n=6, evre=random.random())
    s.ekle(tup(yol, lambda q: (0.12 * (1 - q) + 0.006, 0.12 * (1 - q) + 0.006), m=5, bas=0.5, ton=0.35))
s.kur("serit")

# ---------------------------------------------------------------- 2) kıvılcım dili (+Y yönünde)
yol = egri(Vector((0, 0, 0)), Vector((0.1, 1.0, 0.25)).normalized(), 0.5, 0.6, n=6, dalga=0.3, evre=0.2)
tup(yol, lambda u: (0.06 * (1 - u) + 0.004, 0.06 * (1 - u) + 0.004), m=5, bas=0.6, ton=0.85).kur("kivilcim")

bpy.context.view_layer.update()

# ---------------------------------------------------------------- halka yanık: ayakların çevresinde süpürülmüş bant, merkez temiz
S = 256
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z)
        a = math.atan2(z, x)
        i = (yy_ * S + xx) * 4
        ic = 0.3 + 0.03 * math.sin(a * 5)
        dis = 0.88 + 0.05 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.3)))
        if ic < r < dis:
            k = (r - ic) / (dis - ic)
            cizgi = 0.5 + 0.5 * math.sin(a * 22 + r * 4)
            ton = 0.07 if cizgi > 0.55 else 0.14
            px[i:i + 4] = [ton * 1.3, ton * 0.85, ton * 0.55, 0.85 if 0.1 < k < 0.9 else 0.55]
disa_aktar("katon_kaen_senpu", {"iz": (S, px)})
if "--onizle" in sys.argv:
    from grup_onizle import grup_onizle
    grup_onizle("katon_kaen_senpu", "F", {"serit": ["serit"]}, olcek={"serit": 7.0}, yuk={"serit": 0.6}, acilar=("yan", "capraz", "ust"))
