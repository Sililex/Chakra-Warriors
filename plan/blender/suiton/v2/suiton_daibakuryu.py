# Suiton: Daibakuryū no Jutsu v2 (Suiton rehberi kart 073): daralan vadiden koşar gibi hızlanan ileri sel. Palet W.
# Parçalar (Blender +Y = Godot -Z = ileri):
#   yatak     : sel gövdesi, +Y boyunca 0..1 (oyunda cephe uzaklığına ölçeklenir). Arkada 10 m, önde 7.6 m geniş (daralan vadi);
#               iki yanda içe devrilen sırt (köpüklü), ortada alçak hızlı akış çizgileri. A arkada düşük (sel arkadan çekilir).
#   lob0..1   : her basınç atışının cephesi: öne eğik kabaran baş (2.8 m geniş, 1.9 m yüksek), önde kıvrılan köpüklü dudak, arkası yatağa iner
#   girdap    : yan duvarlarda geri dönen kısa girdap (yassı sarmal, yarıçap 1)
#   tirmanis  : gerçek duvar temasında duvara tırmanıp üstünden aşan su perdesi (+Y = duvar yönü, 3.6 m)
#   tac       : açık alanda cephe sönerken kısa alçak taç (yarıçap 1)
#   islak     : (doku) uzun ıslak iz
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s71_80_yardim import *

basla(73)


# ---------------------------------------------------------------- yatak
def yt_p(u, v):
    # u: arkadan öne (0..1), v: soldan sağa (0..1)
    gen = 5.0 - 1.2 * u
    x = (v - 0.5) * 2 * gen
    s = abs(v - 0.5) * 2          # 0 orta, 1 kenar
    # kesit: kenarda yere iner, kenara yakın sırt (içe devrik), ortada alçak
    if s > 0.93:
        z = 0.75 * (1 - (s - 0.93) / 0.07) - 0.12
    else:
        sirt = 0.78 * math.exp(-((s - 0.8) / 0.11) ** 2)
        z = 0.38 + sirt + 0.05 * math.sin(u * 40 + v * 9) * (1 - s)
    if u < 0.05:
        z *= u / 0.05
    if u > 0.97:
        z *= 1 - (u - 0.97) / 0.03 * 0.6
    return Vector((x, u, max(z, -0.12)))


def yt_c(u, v, p):
    s = abs(v - 0.5) * 2
    g = 0.0
    if 0.7 < s < 0.88:
        g = 0.72 + 0.15 * nz(p * Vector((1, 14, 1)), 1.0)
    elif s < 0.6 and math.sin(v * 70 + 2 * math.sin(u * 30)) > 0.93:
        g = 0.68                     # ortadaki hız çizgileri
    return (0.05, g, 0.3 + 0.4 * s, 0.15 + 0.8 * u)


izgara(20, 40, yt_p, yt_c).kur("yatak")

# ---------------------------------------------------------------- cephe başı (kesit Y-Z, X boyunca süpürülür)
BAS = [(-2.4, -0.1), (-1.6, 0.45), (-0.8, 1.05), (-0.1, 1.6), (0.45, 1.9), (0.95, 1.85), (1.35, 1.55), (1.5, 1.2), (1.3, 1.05),
       (1.0, 1.15), (0.85, 0.85), (1.0, 0.4), (1.25, 0.05), (0.6, -0.12), (-1.0, -0.15)]
B_TEPE = set(range(4, 10))
for v in range(2):
    random.seed(40 + v)
    ph = [random.uniform(0, 6) for _ in range(4)]

    def prof(u, ph=ph):
        x = (u - 0.5) * 2.8
        kenar = math.sin(math.pi * u) ** 0.6        # yanlarda alçalır, yatağa karışır
        dud = 1.0 + 0.25 * math.sin(u * 6 + ph[0]) + 0.1 * math.sin(u * 15 + ph[1])
        tep = 1.0 + 0.15 * math.sin(u * 5 + ph[2])
        pts = []
        for k, (yy, zz) in enumerate(BAS):
            if yy > 0.6:
                yy = 0.6 + (yy - 0.6) * dud
            zz = zz * kenar * tep if zz > 0 else zz
            yy = yy * (0.55 + 0.45 * kenar)
            pts.append(Vector((x, yy, zz)))
        return pts

    def renk(u, k, p):
        i = round(k * len(BAS)) % len(BAS)
        g = 0.85 if i in B_TEPE else (0.65 if i in (11, 12) else 0.0)
        return (0.8 if i in B_TEPE else 0.1, g, random.random() * 0.3 + 0.3, 0.3 if i in B_TEPE else 0.8)
    supur(12, prof, renk).kur("lob%d" % v)

# ---------------------------------------------------------------- girdap: yassı sarmal şerit (2 tur), dış kenar köpüklü
gd = YapA()
N = 60
idx = []
for i in range(N + 1):
    u = i / N
    a = u * math.tau * 2
    r = 0.15 + 0.85 * u
    w = 0.12 + 0.2 * u
    row = []
    for j in range(4):
        k = j / 3
        rr = r - w / 2 + w * k
        z = 0.12 * math.sin(k * math.pi) + 0.08 * u
        row.append(gd.nokta(Vector((math.cos(a) * rr, math.sin(a) * rr, z)), u, 0.8 if k > 0.6 else 0.0, 0.5, 1.0 - 0.7 * u, (u, k)))
    idx.append(row)
for i in range(N):
    for j in range(3):
        gd.F.append((idx[i][j], idx[i + 1][j], idx[i + 1][j + 1], idx[i][j + 1]))
gd.kur("girdap")


# ---------------------------------------------------------------- duvara tırmanış: yerden kalkan, duvar yüzünde yükselen ve üstten öne devrilen perde
def tr_p(u, v):
    # u: yukarı akış (0 yer, 1 uç), v: genişlik
    x = (v - 0.5) * 3.2 * (1 - 0.25 * u)
    if u < 0.65:
        k = u / 0.65
        yy = -0.6 + 0.55 * k ** 0.5
        zz = 3.6 * k
    else:
        k = (u - 0.65) / 0.35
        a = k * math.pi * 0.9
        yy = -0.05 + 0.7 * math.sin(a)
        zz = 3.6 + 0.6 * math.sin(a) - 0.9 * (1 - math.cos(a)) * k
    zz += 0.12 * math.sin(v * 17 + u * 5)
    return Vector((x, yy, zz))


izgara(16, 18, tr_p, lambda u, v, p: (u, 0.8 if u > 0.72 or abs(v - 0.5) > 0.44 else 0.0, 0.4, 1.0 - 0.75 * u)).kur("tirmanis")


# ---------------------------------------------------------------- açık alanda alçak taç
def tc_p(u, v):
    a = v * math.tau
    lip = 0.45 + 0.35 * max(0.0, math.sin(a * 6 + 0.4)) + 0.15 * nz((math.cos(a) * 2, math.sin(a) * 2, 5.0))
    r = 0.6 + 0.5 * u
    z = lip * math.sin(u * math.pi * 0.9)
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


izgara(6, 36, tc_p, lambda u, v, p: (u, 0.85 if u > 0.55 else 0.0, 0.3, 1.0 - 0.6 * u), kapali_v=True).kur("tac")

# ---------------------------------------------------------------- uzun ıslak iz dokusu
S = 128
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        sinir = 0.82 + 0.12 * noise.noise(Vector((z * 3.0, 0.5, 1.1)))
        i = (yy_ * S + xx) * 4
        if abs(x) < sinir and abs(z) < 0.95 + 0.05 * noise.noise(Vector((x * 3, 2.0, 0.0))):
            px[i:i + 4] = [0.05, 0.09, 0.12, 0.5 if abs(x) > sinir - 0.1 else 0.38]
disa_aktar("suiton_daibakuryu", {"islak": (S, px)})

if "--onizle" in sys.argv:
    bpy.data.objects["yatak"].scale = (1, 20, 1)
    onizle("suiton_daibakuryu", "sW", yerlesim={"lob0": (-1.6, 20.0, 0), "lob1": (1.6, 19.2, 0), "girdap": (-3.6, 8, 0.3), "tirmanis": (9, 10, 0), "tac": (9, 2, 0)},
           acilar=[("omuz", (-3, -9, 6), (0, 10, 0.5), 18.0), ("ust", (0, 6, 30), (0, 10, 0), 26.0), ("yan", (16, 12, 2.5), (0, 12, 1.0), 14.0)])
