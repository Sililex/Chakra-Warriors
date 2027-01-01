# Fūton rehberi 062 · Kujaku Senpū — tavus tüyleri gibi ayrı dilimli yelpaze (palet D + turkuaz / mor göz).
# Her tüy (3 çeşit, kök orijinde, +Y ileri 14 m, ortası 1.5 m kabarık yay):
#   tuyK_sap      : uzun ince damar (sap), uca doğru incelir
#   tuyK_sol/_sag : iki yanın seyrek ince lifleri (uca doğru uzar) + göz çevresinde ışınsal saçak — temasta ikiye ayrılan yarılar
#   tuyK_goz_sol/_sag : uçta göz deseni yarıları (köşe rengi = gerçek renk: altın-yeşil kenar, turkuaz, mor, koyu göbek)
# Köşe alfası A = 0.55 + 0.45 R: çözülme kökten uca ilerler (temasta tüy uca doğru silinir).
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f61_70_yardim import *
from v2_kit import basla, disa_aktar

ID = "kujaku_senpu"
EG = Matrix.Rotation(math.radians(50), 3, 'X')   # göz yüzü geriye-yukarı bakar (omuz kamerası ve üstten okunur)
basla(62)
L = 14.0


def lin(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def omurga(q, kab):
    return V(0, q * L, math.sin(q * math.pi) * kab)


def tuy(k, kab, lif_say, egim):
    UC = 0.86
    yol = [omurga(i / 27, kab) for i in range(28)]
    A = lambda u: 0.55 + 0.45 * u
    sap = serit(yol, lambda u: 0.24 * (1 - u) + 0.06, yukari=V(0, 0, 1), kama=0.5, G=0.95, B=0.2 + k * 0.2, uvx=2.0, A=A)
    kur(sap, "tuy%d_sap" % k)
    for yon, ad in [(-1, "sol"), (1, "sag")]:
        par = []
        # seyrek ince lifler: köke yakın kısa, uca doğru uzun; ileri eğik, hafif kıvrık
        for j in range(lif_say):
            u0 = 0.22 + 0.6 * j / (lif_say - 1) + random.uniform(-0.015, 0.015)
            if abs(u0 - UC) < 0.07:
                continue
            p0 = omurga(u0, kab)
            boy = 0.35 + 1.0 * u0 ** 1.5
            pts = []
            for i in range(8):
                s = i / 7
                pts.append(p0 + V(yon * boy * s, boy * s * egim + 0.25 * boy * s * s, -0.08 * s * s))
            par.append(serit(pts, lambda s: 0.15 * (1 - s) + 0.03, yukari=V(0, 0, 1), kama=0.35, G=0.45, B=u0,
                             uvx=0.6, A=lambda s, u0=u0: 0.55 + 0.45 * u0, R=lambda s, u0=u0: min(1.0, u0 * 0.6 + s * 0.4)))
        # göz çevresinde ışınsal saçak
        c = omurga(UC, kab)
        for j in range(9):
            a = math.radians(-60 + 120 * j / 8)
            dirv = V(yon * math.cos(a), math.sin(a) * 0.9 + 0.25, 0)
            pts = [c + dirv * (0.48 + 1.15 * i / 5) + V(0, 0, 0.03 * i / 5) for i in range(6)]
            par.append(serit(pts, lambda s: 0.10 * (1 - s) + 0.02, yukari=V(0, 0, 1), kama=0.35, G=0.6, B=0.7,
                             uvx=0.5, A=lambda s: 0.55 + 0.45 * UC, R=lambda s: min(1.0, UC * 0.6 + s * 0.4)))
        ob = kur(birles(*par), "tuy%d_%s" % (k, ad))
        ob["sert"] = 1   # ince düz lifler: bölünmeden de pürüzsüz (bütçe)
        # göz yarısı: iç içe ovaller (keskin bantlar, köşe rengi gerçek renk)
        bantlar = [(0.0, 0.2, "1E1A3C"), (0.2, 0.42, "5A3C8E"), (0.42, 0.7, "2FB3AE"), (0.7, 0.86, "9ED8B6"), (0.86, 1.0, "C9B66A")]
        y = Yap()
        rx, ry = 0.36, 0.55   # kart: KÜÇÜK turkuaz-mor göz (yüzeyi kaplayan gökkuşağı değil)
        n = 24
        a0 = -math.pi / 2 if yon > 0 else math.pi / 2
        for (r0, r1, hx) in bantlar:
            col = lin(hx)
            iki = []
            for rr in (r0, r1):
                sat = []
                for i in range(n + 1):
                    a = a0 + math.pi * i / n
                    p = c + EG @ V(math.cos(a) * rx * rr, math.sin(a) * ry * rr, 0.06 + 0.04 * (1 - rr))
                    sat.append(y.nokta(p, col[0], col[1], col[2], (rr, rr)))
                iki.append(sat)
            for i in range(n):
                y.F.append((iki[0][i], iki[0][i + 1], iki[1][i + 1], iki[1][i]))
        ob = nesne("tuy%d_goz_%s" % (k, ad), y.V, y.F, y.R, y.G, y.B, y.UV)
        ob["sert"] = 1   # renk bantları keskin kalsın (bölünmez; kenarlar yeterince sık)


tuy(0, 1.5, 9, 0.9)
tuy(1, 1.3, 11, 1.1)
tuy(2, 1.7, 8, 0.75)

disa_aktar(ID)
if "--onizle" in sys.argv:
    D = ["4B8589", "A6DFCF", "E4FFF5"]
    md = {}
    for k in range(3):
        for p in ("sap", "sol", "sag"):
            md["tuy%d_%s" % (k, p)] = ("akim", D)
        md["tuy%d_goz_sol" % k] = ("renk",)
        md["tuy%d_goz_sag" % k] = ("renk",)
    yer = {}
    for k in range(3):
        for p in ("sap", "sol", "sag", "goz_sol", "goz_sag"):
            yer["tuy%d_%s" % (k, p)] = ((k - 1) * 5.0, 0, 0)
    onizle(ID, md, yerlesim=yer, acilar=[("ust", (0, 8, 20), (0, 8, 0), 17.0), ("goz", (0, 12, 10), (0, 12, 0), 6.0),
                                          ("yan", (18, 7, 1), (0, 7, 1), 16.0)])
