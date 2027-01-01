# Suiton: Suiryūdan v2 (Suiton rehberi kart 003): yerden yükselen uzun boynuzlu su ejderi; kaynak açıkça yerde kalır.
# Parçalar: kafa (kafatası + üst çene + kaş sırtı + burun + dişler + gözler), cene (alt çene, menteşe başlangıçta), koyu (açık çenenin içi),
#   boynuz (iki uzun geriye kıvrık boynuz), yele (sağ yarı; sol Godot'ta aynalı; pivot başlangıçta), biyik (sağ bıyık; pivot burun yanında),
#   govde (düz omurga: Godot +Z boyunca 0..22 m; oyunda gölgelendirici merminin gerçek son konumlarından geçen yola büker),
#   kaynak (yerde çalkanan kaynak: dışa açılan dilli halka), tac (çarpma tacı, yarıçap 1; Godot'ta ölçeklenir), iz dokusu (uzun ıslak iz).
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import basla, disa_aktar
from s001_yardim import *
import bpy
from mathutils import Vector, Matrix, noise

basla(31)
UZ = 22.0
MENTESE = Vector((0.0, 0.15, -0.28))       # alt çene menteşesi (Blender)  → Godot (0, -0.28, -0.15)
YELE_P = Vector((0.42, -0.25, 0.25))       # yele pivotu (sağ)            → Godot (0.42, 0.25, 0.25)
BIYIK_P = Vector((0.3, 2.05, -0.12))       # bıyık kökü (sağ)             → Godot (0.3, -0.12, -2.05)


def kafa_kesit(u):
    """u: 0 kafa arkası (y=-0.45) → 1 burun ucu (y=2.45). genişlik, üst, alt"""
    w = 0.72 * (1 - 0.55 * u ** 1.3) if u > 0.25 else 0.62 + 0.4 * u
    ust = 0.62 * (1 - 0.6 * u ** 1.2) + 0.1 * math.exp(-((u - 0.38) / 0.08) ** 2)     # kaş sırtı kabarıklığı
    ust += 0.12 * math.exp(-((u - 0.93) / 0.05) ** 2)                                 # kalkık burun
    alt = -0.3 * (1 - 0.5 * u)
    return w, ust, alt


# ---------------------------------------------------------------- kafa
hk = []
NK, MK = 22, 16
for i in range(NK + 1):
    u = i / NK
    y = -0.45 + 2.9 * u
    w, ust, alt = kafa_kesit(u)
    if u > 0.97:
        w *= 0.5; ust *= 0.7
    row = []
    for j in range(MK):
        a = j / MK * math.tau
        ca, sa = math.cos(a), math.sin(a)
        x = w * math.copysign(abs(ca) ** 0.8, ca)
        z = (ust if sa > 0 else -alt) * math.copysign(abs(sa) ** 0.9, sa)
        if sa > 0 and 0.28 < u < 0.48 and abs(ca) > 0.35:   # kaş sırtları (iki yanda dışa çıkıntı)
            x += math.copysign(0.12, ca) * math.sin((u - 0.28) / 0.2 * math.pi)
            z += 0.1 * math.sin((u - 0.28) / 0.2 * math.pi)
        row.append(Vector((x, y, z)))
    hk.append(row)
kafa = halkali(hk, lambda i, j, p: (0.05, 0.75 if i >= NK - 1 else 0.0, 0.3, 0.3 + 0.7 * (1 - i / NK)))
for s in (1, -1):   # gözler: kaş altında beyaz köpük (G=1), sırt boyunca yassı mercek
    g = []
    for i in range(5):
        u = i / 4
        g.append([Vector((s * (0.53 + 0.07 * math.sin(u * math.pi)), 0.55 + 0.32 * u, 0.3 + 0.07 * math.sin(j / 8 * math.tau) * math.sin(u * math.pi)))
                  + Vector((s * 0.03 * math.cos(j / 8 * math.tau) * math.sin(u * math.pi), 0, 0)) for j in range(8)])
    kafa.ekle(halkali(g, lambda i, j, p: (0.05, 1.0, 0.9, 1.0)))
for k in range(8):   # üst sivri dişler (iki yanda)
    for s in (1, -1):
        y = 0.6 + k * 0.22
        u = (y + 0.45) / 2.9
        w, ust, alt = kafa_kesit(u)
        x = s * w * 0.82
        z0 = -0.3 * (1 - 0.5 * u) * 0.9
        d = Y2(); L_ = 0.34 if k in (5, 6) else 0.2
        b0 = d.n((x - 0.08, y - 0.07, z0), 0.05, 1.0, 0.9, 1.0, (0, 0)); b1 = d.n((x + 0.08, y - 0.07, z0), 0.05, 1.0, 0.9, 1.0, (1, 0))
        b2 = d.n((x, y + 0.08, z0), 0.05, 1.0, 0.9, 1.0, (0.5, 1)); t_ = d.n((x * 0.95, y - 0.02, z0 - L_), 0.05, 1.0, 0.9, 1.0, (0.5, 0.5))
        d.F += [(b0, b1, t_), (b1, b2, t_), (b2, b0, t_), (b0, b2, b1)]
        kafa.ekle(d)
kafa.kur("kafa")

# ---------------------------------------------------------------- alt çene (menteşe başlangıçta, +Y ileri)
cn = []
for i in range(13):
    u = i / 12
    y = u * 2.05
    w = 0.55 * (1 - 0.55 * u ** 1.4)
    h = 0.17 * (1 - 0.5 * u)
    cn.append([Vector((math.cos(j / 12 * math.tau) * w, y, math.sin(j / 12 * math.tau) * h * (0.6 if math.sin(j / 12 * math.tau) > 0 else 1.0) - 0.05 * u)) for j in range(12)])
cene = halkali(cn, lambda i, j, p: (0.05, 0.7 if i >= 11 else 0.0, 0.4, 0.3))
for k in range(6):
    for s in (1, -1):
        y = 0.7 + k * 0.22
        x = s * 0.55 * (1 - 0.55 * (y / 2.05) ** 1.4) * 0.8
        d = Y2()
        b0 = d.n((x - 0.07, y, 0.06), 0.05, 1.0, 0.9, 1.0, (0, 0)); b1 = d.n((x + 0.07, y, 0.06), 0.05, 1.0, 0.9, 1.0, (1, 0))
        b2 = d.n((x, y - 0.06, 0.06), 0.05, 1.0, 0.9, 1.0, (0.5, 1)); t_ = d.n((x, y, 0.3), 0.05, 1.0, 0.9, 1.0, (0.5, 0.5))
        d.F += [(b0, b1, t_), (b1, b2, t_), (b2, b0, t_), (b0, b2, b1)]
        cene.ekle(d)
cene.kur("cene")

# ---------------------------------------------------------------- koyu ağız içi: üst çene altı ile 30° açık çene arasındaki kama (gırtlak)
ACI = math.radians(-30)
ko = []
for i in range(8):
    u = i / 7
    y = 0.05 + u * 1.85
    w = 0.5 * (1 - 0.5 * u ** 1.4)
    z_ust = -0.27 * (1 - 0.5 * ((y + 0.45) / 2.9)) + 0.02
    # açık çenenin üst yüzü
    zc = MENTESE.z + math.sin(ACI) * (y - MENTESE.y) * 1.0 + 0.08
    row = []
    for j in range(10):
        a = j / 10 * math.tau
        x = math.cos(a) * w
        z = (z_ust + zc) / 2 + math.sin(a) * (z_ust - zc) / 2 * 0.95
        row.append(Vector((x, y, z)))
    ko.append(row)
halkali(ko, lambda i, j, p: (0.05, 0.0, 0.2, 0.3)).kur("koyu")

# ---------------------------------------------------------------- boynuzlar: alından geriye ve yukarı kıvrılan, uca sivrilen
by = Y2()
for s in (1, -1):
    yol = cr([(s * 0.32, 0.25, 0.55), (s * 0.45, -0.4, 0.95), (s * 0.55, -1.3, 1.25), (s * 0.5, -2.1, 1.65)], 14)
    by.ekle(serit_tup(yol, lambda u: (0.15 * (1 - u) ** 0.8 + 0.015, 0.15 * (1 - u) ** 0.8 + 0.015), m=8,
                      kanal=lambda u, j, p: (0.1 + 0.2 * u, 0.8 if u > 0.8 else 0.0, 0.5, 1.0 - 0.6 * u)))
by.kur("boynuz")

# ---------------------------------------------------------------- yele (sağ yarı; pivot başta): geriye savrulan, kesik uçlu su perçemleri
random.seed(7)
yl = Y2()
for k in range(7):
    a = -0.3 + k * 0.32
    boy = random.uniform(1.4, 2.4)
    kok = Vector((0.05, -0.1 * k, 0.25 * math.sin(a + 1.2)))
    yol = cr([kok, kok + Vector((0.35, -0.5, 0.15 * math.cos(a))), kok + Vector((0.75, -boy * 0.6, 0.35 * math.cos(a) - 0.1)),
              kok + Vector((0.95 + 0.2 * random.random(), -boy, 0.2 * math.cos(a) - 0.25))], 10)
    gen = random.uniform(0.22, 0.3)
    yl.ekle(serit_tup(yol, lambda u, gen=gen: (gen * (1 - u) ** 0.7 + 0.02, 0.07 * (1 - u) + 0.02), m=6,
                      kanal=lambda u, j, p: (0.2 + 0.8 * u, 0.8 if (u > 0.7 and j in (0, 1, 5)) else 0.05, 0.6, 1.0 - 0.8 * u)))
yl.kur("yele")

# ---------------------------------------------------------------- bıyık (sağ; kök burun yanında): uzun, ince, dışa ve geriye kıvrık
yol = cr([(0, 0, 0), (0.6, 0.1, -0.1), (1.3, -0.4, -0.2), (1.8, -1.3, -0.1), (2.1, -2.3, 0.15)], 18)
serit_tup(yol, lambda u: (0.07 * (1 - u) ** 0.6 + 0.012, 0.07 * (1 - u) ** 0.6 + 0.012), m=6,
          kanal=lambda u, j, p: (0.3 + 0.7 * u, 0.85 if u > 0.85 else 0.0, 0.5, 1.0 - 0.7 * u)).kur("biyik")

# ---------------------------------------------------------------- gövde: düz omurga Blender -Y boyunca (Godot +Z, 0 boyun → 22 m kuyruk)
gh = []
NG, MG = 56, 14
for i in range(NG + 1):
    u = i / NG
    y = -UZ * u
    r = 0.82 * (1 - 0.88 * u ** 1.25) + 0.04
    if u < 0.03:
        r *= 0.85 + 5 * u
    row = []
    for j in range(MG):
        a = j / MG * math.tau
        ca, sa = math.cos(a), math.sin(a)
        x = r * ca * 0.95
        z = r * sa * (1.05 if sa > 0 else 0.85)
        # pullu yüzey değil: geniş, yavaş dalgalanan kas bantları
        k = 1.0 + 0.05 * math.sin(u * 60 + a * 2)
        row.append(Vector((x * k, y, z * k)))
    gh.append(row)
govde = halkali(gh, lambda i, j, p: (i / NG, 0.0, (i % 5) / 5, 1.0))
for k in range(15):   # sırt yüzgeçleri: geriye yatık kesik uçlu kanatçıklar (gövde ile birlikte bükülür)
    u = 0.05 + k * 0.058
    y = -UZ * u
    r = 0.82 * (1 - 0.88 * u ** 1.25) + 0.04
    h = 0.75 * (1 - u * 0.8)
    govde.ekle(yaprak((0, y + 0.45, r * 0.95), (0, y - 0.35, r * 0.95), (0, y - 0.6, r + h), kal=0.08, n=6, m=8, yan=(1, 0, 0),
                      kanal=lambda uu, v, p, u=u: (u, 0.75 if (uu > 0.7 and v < 0.35) else 0.0, 0.5, max(0.0, 1.0 - 0.9 * v ** 3 * uu))))
govde.kur("govde")

# ---------------------------------------------------------------- yerdeki kaynak: kabaran halka + dışa / yukarı açılan diller (eksen +Z)
random.seed(41)
ky = Y2()
for k in range(13):
    a = k / 13 * math.tau + random.uniform(-0.12, 0.12)
    d = Vector((math.cos(a), math.sin(a), 0)); yan = Vector((-math.sin(a), math.cos(a), 0))
    boy = random.uniform(0.6, 1.4)
    ky.ekle(yaprak(d * 1.3 + yan * 0.35, d * 1.3 - yan * 0.35, d * (1.9 + 0.3 * boy) + Vector((0, 0, boy)), kal=0.12, n=5, m=6,
                   kivir=d * 0.4 - Vector((0, 0, 0.2)), kanal=lambda u, v, p: (u, 0.8 if u > 0.7 else 0.1, 0.5, 1.0 - 0.8 * u)))
cem = [[Vector((math.cos(i / 20 * math.tau) * (1.45 + 0.35 * math.cos(j / 8 * math.tau)), math.sin(i / 20 * math.tau) * (1.45 + 0.35 * math.cos(j / 8 * math.tau)),
                max(-0.1, 0.25 + 0.3 * math.sin(j / 8 * math.tau)))) for j in range(8)] for i in range(21)]
ky.ekle(halkali(cem, lambda i, j, p: (0.1, 0.7 if j in (1, 2) else 0.05, 0.4, 0.95), kapa_on=False, kapa_arka=False))
ky.kur("kaynak")

# ---------------------------------------------------------------- çarpma tacı (yarıçap 1): geniş, alçak taç + yana devrilen kalın dudak
random.seed(55)
tc = Y2()
for k in range(14):
    a = k / 14 * math.tau + random.uniform(-0.1, 0.1)
    d = Vector((math.cos(a), math.sin(a), 0)); yan = Vector((-math.sin(a), math.cos(a), 0))
    boy = random.uniform(0.5, 1.0)
    tc.ekle(yaprak(d * 0.7 + yan * 0.2, d * 0.7 - yan * 0.2, d * (1.1 + 0.3 * boy) + Vector((0, 0, boy)), kal=0.07, n=6, m=6,
                   kivir=d * 0.45 - Vector((0, 0, 0.25)), kanal=lambda u, v, p: (u, 0.85 if u > 0.7 else 0.1, 0.5, 1.0 - 0.8 * u)))
cem = [[Vector((math.cos(i / 20 * math.tau) * (0.85 + 0.14 * math.cos(j / 8 * math.tau)), math.sin(i / 20 * math.tau) * (0.85 + 0.14 * math.cos(j / 8 * math.tau)),
                0.1 + 0.12 * math.sin(j / 8 * math.tau))) for j in range(8)] for i in range(21)]
tc.ekle(halkali(cem, lambda i, j, p: (0.1, 0.65 if j in (1, 2) else 0.0, 0.4, 0.95), kapa_on=False, kapa_arka=False))
tc.kur("tac")

# ---------------------------------------------------------------- ıslak iz dokusu (uzun leke; ejderin çöktüğü yol boyunca)
S = 128
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z * 0.55); a = math.atan2(z, x)
        sinir = 0.72 + 0.14 * noise.noise(Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, 9.1))) + 0.05 * math.sin(a * 7)
        n2 = noise.noise(Vector((x * 6, z * 3, 5.3)))
        i = (yy * S + xx) * 4
        if r < sinir + 0.05 * n2:
            px[i:i + 4] = [0.05, 0.075, 0.1, 0.6 if r / sinir < 0.6 + 0.15 * n2 else 0.4]
        elif r < sinir + 0.13 and n2 > 0.15:
            px[i:i + 4] = [0.06, 0.08, 0.1, 0.33]
disa_aktar("suiton_suiryuudan", {"iz": (S, px)})


# ================================================================ önizleme
def yol_bukum(taban, yol, olcek=1.0, kes=0.0):
    """oyundaki gölgelendiricinin aynısı: yerel (x, y, z=-Y) → yol noktası + yan * x + üst * y. yol: [(p, T, U)] 33 nokta, aralık UZ/32"""
    out = []
    for b in taban:
        z = -b.y * olcek
        f = max(0.0, min(31.999, z / (UZ * olcek) * 32.0))
        i = int(f); w = f - i
        p = yol[i][0].lerp(yol[i + 1][0], w)
        T = yol[i][1].lerp(yol[i + 1][1], w).normalized()
        U = yol[i][2].lerp(yol[i + 1][2], w).normalized()
        B = U.cross(T).normalized()
        out.append(p + B * b.x * olcek + U * b.z * olcek)
    return out


def yol_kur(gecmis, ds):
    """geçmiş: baştan geriye nokta listesi (Blender koordinatı). 33 nokta, eşit aralık; geçmiş biterse dümdüz aşağı (yerin içine) uzar"""
    pts = [gecmis[0]]
    kalan = ds
    k = 0
    cur = Vector(gecmis[0])
    while len(pts) < 33:
        if k + 1 < len(gecmis):
            seg = gecmis[k + 1] - cur
            L = seg.length
            if L >= kalan:
                cur = cur + seg.normalized() * kalan
                pts.append(cur.copy()); kalan = ds
            else:
                kalan -= L; cur = Vector(gecmis[k + 1]); k += 1
        else:
            cur = cur + Vector((0, 0, -kalan)); pts.append(cur.copy()); kalan = ds
    yol = []
    U = None
    for i in range(33):
        T = (pts[min(i + 1, 32)] - pts[max(i - 1, 0)]).normalized()
        if U is None:
            U = Vector((0, 0, 1)) - T * T.z
            U = U.normalized() if U.length > 1e-3 else Vector((0, 1, 0))
        U = (U - T * U.dot(T)).normalized()
        yol.append((pts[i], T, U))
    return yol


if "--onizle" in sys.argv:
    sc = bpy.context.scene
    ob = {o.name: o for o in sc.objects}
    taban = {k: [v.co.copy() for v in ob[k].data.vertices] for k in ("govde",)}
    for k, src in (("yele", "yele_sol"), ("biyik", "biyik_sol")):
        o2 = ob[k].copy(); o2.data = ob[k].data.copy(); sc.collection.objects.link(o2); o2.name = src; ob[src] = o2
    KAF = ["kafa", "cene", "koyu", "boynuz", "yele", "yele_sol", "biyik", "biyik_sol"]
    KOK = Vector((0, 2.5, 0))   # kaynak (yapanın 2.5 m önü)

    def bas_yolu(t):
        """kaynaktan yükselip yanda kıvrılarak tırmanan, sonra hedefe dalan baş yolu (oyundaki ilk 0.55 sn hareketinin eşi)"""
        pts = []
        n = max(2, int(t / (1 / 60)))
        p = KOK + Vector((0, 0, 2.6))
        hist = [KOK + Vector((0, 0, -0.5)), KOK + Vector((0, 0, 2.6))]
        for f in range(n):
            tt = f / 60
            if tt < 0.55:
                v = Vector((math.cos(tt * 8) * 12 * 0.6, 6, 14))
            else:
                v = (Vector((0, 26, 1.0)) - p).normalized() * min(30, 18 + (tt - 0.55) * 36)
            p = p + v / 60
            hist.append(p.copy())
        return list(reversed(hist))

    def bas_koy(hist, kes=0.0, yassi=0.0, yele_ac=0.0):
        p = hist[0]
        d = (hist[0] - hist[min(3, len(hist) - 1)])
        d = d.normalized() if d.length > 1e-3 else Vector((0, 1, 0))
        q = d.to_track_quat('Y', 'Z')
        M = q.to_matrix().to_4x4()
        M.translation = p
        S = Matrix.Diagonal((1 + 0.3 * yassi, 1 - 0.3 * yassi, 1 - 0.45 * yassi, 1))
        for k in KAF:
            o = ob[k]
            loc = {"cene": MENTESE, "yele": YELE_P, "yele_sol": Vector((-YELE_P.x, YELE_P.y, YELE_P.z)),
                   "biyik": BIYIK_P, "biyik_sol": Vector((-BIYIK_P.x, BIYIK_P.y, BIYIK_P.z))}.get(k, Vector())
            L = Matrix.Translation(loc)
            R = Matrix.Identity(4)
            if k == "cene":
                R = Matrix.Rotation(ACI, 4, 'X')
            if k.startswith("yele"):
                R = Matrix.Rotation(math.radians(-50 * yele_ac), 4, 'Y')
            if k.endswith("_sol"):
                R = R @ Matrix.Diagonal((-1, 1, 1, 1))
                if k.startswith("yele"):
                    R = Matrix.Rotation(math.radians(50 * yele_ac), 4, 'Y') @ Matrix.Diagonal((-1, 1, 1, 1))
            o.matrix_world = M @ S @ L @ R
        yol = yol_kur(hist, UZ / 32)
        # gövde baş yönüne bakar: yerel -Y (Blender) = geriye. yol_bukum Blender: z (geri) = -b.y
        yeni = yol_bukum(taban["govde"], yol)
        me = ob["govde"].data
        for v, p2 in zip(me.vertices, yeni):
            v.co = p2
        me.update()
        ob["govde"].matrix_world = Matrix.Identity(4)

    def poz(t):
        for o in sc.objects:
            if o.type == 'MESH' and o.data.materials:
                sonum_ayarla(o, 0.0)
        ob["kaynak"].location = KOK
        ob["kaynak"].scale = (1, 1, 1)
        ob["tac"].hide_render = True
        if t is None:
            bas_koy(bas_yolu(0.62))
            ob["tac"].hide_render = False
            ob["tac"].location = (9, 14, 0); ob["tac"].scale = (4.0, 4.0, 3.0)
            return
        if t < 1.5:
            bas_koy(bas_yolu(t))
        else:   # çarpma (t=1.5): burun yassılaşır, yele iki yana dökülür, gövde sırayla çöker
            tt = t - 1.5
            h = bas_yolu(1.5)
            # çöküş: baştan geriye sırayla iner (oyundaki yol noktası düşürme)
            hh = []
            for i, p in enumerate(h):
                gec = max(0.0, tt - i * 0.004)
                hh.append(p - Vector((0, 0, min(p.z, 9.0 * gec * gec))))
            bas_koy(hh, yassi=min(1.0, tt / 0.1), yele_ac=min(1.0, tt / 0.15))
            for k in KAF:
                sonum_ayarla(ob[k], max(0.0, (tt - 0.08) / 0.4))
            ob["tac"].hide_render = False
            ob["tac"].location = hh[0] * Vector((1, 1, 0))
            s = 4.5 * (0.25 + 0.75 * min(1.0, tt / 0.18) ** 0.6)
            ob["tac"].scale = (s, s, s * 0.8)
            sonum_ayarla(ob["tac"], max(0.0, (tt - 0.25) / 0.45))

    renk = {k: "D" for k in ("kafa", "cene", "boynuz", "yele", "yele_sol", "biyik", "biyik_sol", "govde", "kaynak", "tac")}
    renk["koyu"] = "Dk"
    acilar = [("on", (2.0, 24.0, 7.0), (0, 6, 6.5), 35, None), ("yan", (26.0, 6.0, 6.0), (0, 6, 5.0), 30, None),
              ("omuz", (0.8, -4.0, 2.2), (0, 6, 4.5), 35, None), ("tepe", (0, 6, 40), (0, 6, 0), None, 30.0),
              ("bas", (7.0, 9.0, 11.5), (0, 6.5, 9.0), 45, None)]
    onizle_tam("suiton_suiryuudan", renk, acilar, poz=poz,
               seridler=[("yukselis", 0.0, ((24.0, 2.0, 8.0), (0, 8, 6.0), 30, None)),
                         ("carpma", 1.48, ((20.0, 6.0, 8.0), (0, 18, 3.0), 30, None))],
               olcek=[(0, 0, 0)])
