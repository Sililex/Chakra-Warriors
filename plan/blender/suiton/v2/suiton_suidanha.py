# Suiton: Suidanha v2 (Suiton rehberi kart 043): kıl kadar ince kesici basınç çizgisi.
# jet: 20 m düz çekirdek (kökten uca düzenli kesitler; A uca doğru düşer → Godot'ta engel mesafesinde doku sıkışmadan kesilir);
# puskurtu: çekirdeğe yapışık kesik kenar püskürtüsü (kısa bıçak parçaları); kama: ağızdaki küçük beyaz kama;
# yarim_ay: temasta yüzey boyunca açılan keskin yarım ay; sis: dik, ince, kesik sis perdeleri (K); yarik: zeminde ince ıslak yarık.
# Çıkış: godot/data/fx_suiton_suidanha.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s41_yardim import *

basla(43)
L_ = 20.0

# ---------------------------------------------------------------- 1) çekirdek: 0.5 m'de bir kesit, sabit kalınlık (kıl gibi), kökte biraz kalın
def jet(u, v):
    a = v * math.tau
    y = L_ * u
    r = 0.03 + 0.03 * max(0.0, 1 - y / 0.6)
    p = Vector((math.cos(a) * r, y, math.sin(a) * r))
    g = 0.8 if (math.sin(a) > 0.55) else 0.0          # üstte ince beyaz çizgi
    return p, u, g, 0.5, 1.0 - u
yuzey(jet, 40, 6, kutup=False).kur("jet")


# ---------------------------------------------------------------- 2) kenar püskürtüsü: çekirdek boyunca kısa, geriye yatık, kesik bıçak parçaları
pk = Y()
random.seed(431)
y0 = 0.4
while y0 < L_ - 0.4:
    a = random.uniform(0, math.tau)
    boy = random.uniform(0.18, 0.45) * (1.0 + y0 / L_)
    yan = Vector((math.cos(a), 0, math.sin(a)))
    pts = [Vector((0, y0, 0)) + yan * (0.035 + 0.09 * u) + Vector((0, -boy * u, 0)) for u in [i / 4 for i in range(5)]]
    up_ = Vector((0, 1, 0)).cross(yan)
    ua = y0 / L_
    pk.ekle(serit(pts, lambda u: 0.025 * (1 - u) + 0.004, kal=0.008, ton=0.5, g_fn=lambda u, s: 0.75 if u > 0.4 else 0.0,
                  a_fn=lambda u, ua=ua: (1.0 - ua) * (1.0 - 0.3 * u), yukari=up_, m=2))
    y0 += random.uniform(0.35, 0.8)
pk.kur("puskurtu")


# ---------------------------------------------------------------- 3) ağız kaması: küçük, yassı, ileri sivri beyaz kama (0.25 m)
def kama(u, v):
    a = v * math.tau
    y = 0.25 * (1 - u) - 0.04
    r = 0.07 * math.sin(u * math.pi * 0.5 + 0.0001) ** 0.6 * (1 - u * 0.2)
    return Vector((math.cos(a) * r, y, math.sin(a) * r * 0.45)), 1 - u, 1.0, 0.5, 1.0
yuzey(kama, 8, 10).kur("kama", kapali=True)


# ---------------------------------------------------------------- 4) yarım ay: yüzeyde (+Z normal) açılan keskin hilal perde, uçları sivri, üstü köpüklü
def yarim(u, v):
    # v: yay boyunca (-90..+90 derece), u: dipten tepeye
    a = (v - 0.5) * math.pi * 1.1
    w = max(0.0, math.cos(a)) ** 0.6                                 # uçlarda alçak
    r = 0.35 + 0.55 * u
    z = 0.7 * u * w
    p = Vector((math.sin(a) * r, math.cos(a) * r * 0.9 - 0.2, z))
    g = 0.85 if u > 0.7 else 0.0
    return p, u, g, 0.5, 1.0 - 0.7 * u
yuzey(yarim, 5, 18, kutup=False, acik_v=True).kur("yarim_ay")


# ---------------------------------------------------------------- 5) dik ince sis: 3 dar, kesik kenarlı perde (yukarı inceleşir)
ss = Y()
for k in range(3):
    x0 = (k - 1) * 0.22 + random.uniform(-0.05, 0.05)
    h = random.uniform(1.2, 1.9)
    pts = [Vector((x0 + 0.06 * math.sin(i * 1.3 + k), 0.03 * math.cos(i + k), h * i / 7)) for i in range(8)]
    ss.ekle(serit(pts, lambda u: (0.12 + 0.05 * math.sin(u * 9 + k)) * (1 - 0.6 * u) + 0.01, kal=0.02, ton=0.5,
                  g_fn=lambda u, s: 0.7 if abs(s) > 0.85 else 0.0, a_fn=lambda u: 1.0 - 0.85 * u, yukari=Vector((0, 1, 0)), m=2))
ss.kur("sis")


# ---------------------------------------------------------------- 6) yarık: zeminde ince, uzun (2.8 m) kesik; iki dudak + ortada derin çizgi
def yarik(u, v):
    # u: boy (-1.4..1.4), v: kesit (dudak → dip → dudak)
    x = (v - 0.5) * 0.22 * math.sin(u * math.pi) ** 0.5
    y = (u - 0.5) * 2.8
    z = 0.02 * math.sin(v * math.tau) ** 2 - 0.035 * math.exp(-((v - 0.5) ** 2) * 60) + 0.01
    return Vector((x, y, z)), abs(u - 0.5) * 2, 0.0, 0.5, 1.0 - abs(u - 0.5) * 1.6
yuzey(yarik, 14, 8, kutup=False, acik_v=True).kur("yarik")

disa_aktar("suiton_suidanha")
if "--onizle" in sys.argv:
    onizle_su("suiton_suidanha", "J", yerlesim={"jet": (0, -12, 1.5), "puskurtu": (0, -12, 1.5), "kama": (0, -12.3, 1.5), "yarim_ay": (2.5, 1.0, 0), "sis": (4.5, 1.0, 0), "yarik": (6.5, 0, 0)},
              renkler={"sis": "K"},
              acilar=[("capraz", (-5, -5, 4), (2.5, 0, 0.8), 9.0), ("yan", (8, -10, 1.6), (0, -10, 1.5), 4.0)])
