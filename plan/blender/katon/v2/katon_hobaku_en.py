# Katon: Hobaku-en v2 (Katon rehberi kart 56): ayak çevresinde kapanıp bele yükselen çift halka. Palet S (mühür).
# Parçalar: yay (180° alt yay, yarıçap 1, içe bakan küçük alev dişleri; iki tanesi karşılıklı gelip uçlarından birleşir),
# ust_yay (180° ince, gergin üst yay, içe bakan diller), kilit (uçların buluştuğu mühür düğümü: iç içe iki ilmek + püskül dili),
# muhur (yere yatık keskin çizgili mühür dairesi dokusu). Yay ekseni: merkez orijin, yay +X tarafında (a = -90°..+90°), Z yukarı.
# Çıkış: godot/data/fx_katon_hobaku_en.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(56)


def yay(ad, kal, dis_say, dis_boy, gergin):
    y = Yap()
    pts = []
    for i in range(25):
        u = i / 24
        a = -math.pi / 2 + u * math.pi
        r = 1.0 + (0.04 * math.sin(u * 13) if not gergin else 0.0)
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0.03 * math.sin(u * 9) * (0 if gergin else 1))))
    y.ekle(tup(pts, lambda u: (kal * (0.75 + 0.25 * math.sin(math.pi * u)), kal * (0.75 + 0.25 * math.sin(math.pi * u))), m=6, bas=0.55, ton=0.62, evre=0.2, kapa_bas=True))
    # içe bakan küçük alev dişleri (kısıtlamayı vurgular): içe ve hafif yukarı, ucu kıvrık
    for k in range(dis_say):
        u = (k + 0.5) / dis_say
        a = -math.pi / 2 + u * math.pi
        p0 = Vector((math.cos(a) * 0.98, math.sin(a) * 0.98, 0.02))
        ic = Vector((-math.cos(a), -math.sin(a), 0))
        boy = dis_boy * random.uniform(0.8, 1.2)
        dp = [p0 + ic * boy * t + Vector((0, 0, 0.35 * boy * math.sin(t * 2.2))) for t in [j / 5 for j in range(6)]]
        y.ekle(tup(dp, lambda t: (kal * 0.7 * (1 - t) ** 0.8 + 0.004, kal * 0.7 * (1 - t) ** 0.8 + 0.004), m=4, bas=0.5, ton=0.72, evre=random.random()))
    # dış kenarda yukarı yanan kısa diller (sürekli yanış)
    for k in range(dis_say // 2):
        u = (k + 0.2 + random.uniform(0, 0.6)) / (dis_say // 2)
        a = -math.pi / 2 + u * math.pi
        p0 = Vector((math.cos(a) * 1.02, math.sin(a) * 1.02, 0.03))
        dp = [p0 + Vector((math.cos(a) * 0.08 * t, math.sin(a) * 0.08 * t, dis_boy * 1.4 * t)) for t in [j / 5 for j in range(6)]]
        y.ekle(tup(dp, lambda t: (kal * 0.8 * (1 - t) ** 0.7 + 0.004, kal * 0.8 * (1 - t) ** 0.7 + 0.004), m=4, bas=0.5, ton=0.55, evre=random.random()))
    y.kur(ad)


yay("yay", 0.11, 10, 0.32, False)
random.seed(561)
yay("ust_yay", 0.07, 8, 0.22, True)

# ---------------------------------------------------------------- kilit: iki iç içe ilmek (mühür düğümü) + aşağı sarkan püskül dili; yüzü +Y
random.seed(562)
k_ = Yap()
for s in (-1, 1):
    pts = []
    for i in range(17):
        u = i / 16
        a = u * math.tau
        pts.append(Vector((s * 0.12 + math.cos(a) * 0.14 * s, 0.02 * math.sin(a * 2), 0.05 + math.sin(a) * 0.17)))
    k_.ekle(tup(pts, lambda u: (0.035, 0.035), m=5, bas=0.8, ton=0.85, evre=0.3 + s * 0.2, kapa_bas=False))
for s in (-1, 1):
    dp = [Vector((s * 0.04 + s * 0.08 * t, 0.03, -0.1 - 0.35 * t)) for t in [j / 5 for j in range(6)]]
    k_.ekle(tup(dp, lambda t: (0.05 * (1 - t) + 0.004, 0.05 * (1 - t) + 0.004), m=4, bas=0.5, ton=0.6))
k_.ekle(kutle("_", 0.06, -0.06, 0.07, 0.95, loblar=3, kivrim=4, lob_guc=0.1, gurultu=0.0, m=8, n=4))
k_.kur("kilit")

# ---------------------------------------------------------------- mühür dairesi dokusu: keskin çizgi maskesi (iki çember + 8 ışın + kesik yazı izleri)
S = 256
px = [0.0] * (S * S * 4)
SA, KI, KO = (1.0, 0.79, 0.39), (0.85, 0.2, 0.13), (0.32, 0.08, 0.11)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        i = (yy * S + xx) * 4
        col = None
        if abs(r - 0.9) < 0.022 or abs(r - 0.62) < 0.015:
            col = SA
        elif 0.64 < r < 0.88:
            seg = (a / math.tau * 24) % 1.0
            if 0.2 < seg < 0.75 and abs(r - 0.76) < 0.05 and int(a / math.tau * 24 + 24) % 3 != 0:
                col = KI      # kesik yazı izleri
        elif r < 0.6:
            for k in range(8):
                aa = k / 8 * math.tau
                d = abs(math.sin(a - aa)) * r
                if d < 0.012 and math.cos(a - aa) > 0 and r > 0.15:
                    col = KI
        if col:
            px[i:i + 4] = [col[0], col[1], col[2], 1.0]
        elif r < 0.92:
            px[i:i + 4] = [KO[0], KO[1], KO[2], 0.18]
disa_aktar("katon_hobaku_en", {"muhur": (S, px)})
if "--onizle" in sys.argv:
    onizle("katon_hobaku_en", "S", yerlesim={"yay": (0, 0, 0), "ust_yay": (0, 0, 0.9), "kilit": (0, 1.0, 0.9)},
           acilar=[("capraz", (-3.5, 3.0, 2.2), (0, 0, 0.5), 3.2), ("ust", (0, 0, 6), (0, 0, 0), 3.0)])
