# Katon: Suyaki no Jutsu v2 (Katon rehberi kart 46, palet Y): alttan ısınarak fırınlaşan toprak plakaları.
# Zemin takımı yatay (XY, +Z yukarı), yarıçap 1 (Godot'ta etki yarıçapı 3 m; köşeler zemine yatırılır, zemin şekli değişmez):
#   plaka  : düzensiz (Voronoi) kil plakaları, aralarında ek yeri boşluğu. R = plakanın kenarından ortasına (0 ek yeri, 1 orta),
#            G = ısınma sırası (merkezden dışa + rastgele), B = ton.
#   derz   : plakaların altında, ek yerlerinden görünen kızgın katman (sırayla kızarır, soğurken EN SON kararır). R = merkezden uzaklık.
#   sinir  : etkin alanın sınırı: kenarda kalkık, kırık kil kabuğu halkası (üst kamerada alanın tamamı okunur).
#   hava   : hedefin ayağında yükselen sıcak hava çizgileri (dalgalı, katı ince şeritler; boy 1, +Z).
#   dilim / ic : Raiton kafesiyle kurulan fırın: 16 dilimden biri (birim kubbe, Godot'ta döndürülür) + içte kızgın kubbe.
#   iz dokusu  : soğumuş, pişmiş kil artığı (koyu kiremit, çatlak ağı).
# Çıkış: godot/data/fx_katon_suyaki.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

ID = "katon_suyaki"
basla(46)

# ---------------------------------------------------------------- tohumlar (merkezde biraz sık)
tohum = [Vector((0, 0, 0))]
while len(tohum) < 26:
    a = random.uniform(0, math.tau)
    r = math.sqrt(random.random()) * 1.02
    p = Vector((math.cos(a) * r, math.sin(a) * r, 0))
    if all((p - q).length > 0.24 for q in tohum):
        tohum.append(p)


def sinir_r(a):
    return 1.0 + 0.05 * math.sin(a * 5 + 1.3) + 0.03 * math.sin(a * 11)


def hucre(i, n=18):
    """i. tohumun Voronoi hücresi (diske kırpılmış), açı başına ışın"""
    s = tohum[i]
    out = []
    for j in range(n):
        a = j / n * math.tau
        d = Vector((math.cos(a), math.sin(a), 0))
        t = 3.0
        for k, q in enumerate(tohum):
            if k == i:
                continue
            m = (q - s)
            den = d.dot(m)
            if den > 1e-6:
                t = min(t, (m.length_squared * 0.5) / den)
        # disk sınırı
        lo, hi = 0.0, t
        for _ in range(20):
            md = (lo + hi) / 2
            p = s + d * md
            if p.length > sinir_r(math.atan2(p.y, p.x)):
                hi = md
            else:
                lo = md
        out.append(s + d * lo)
    return out


# ---------------------------------------------------------------- 1) plakalar: hafif kubbeli üst yüz, ek yeri boşluğu, kısa yan etek
pl = Yap()
for i in range(len(tohum)):
    cell = hucre(i)
    mrk = sum(cell, Vector((0, 0, 0))) / len(cell)
    ic = [mrk + (p - mrk) * 0.93 - (p - mrk).normalized() * 0.012 for p in cell]   # ek yeri boşluğu
    sira = min(1.0, mrk.length * 0.75 + random.uniform(0.0, 0.25))
    n = len(ic)
    hm = random.uniform(0.008, 0.016)
    # üç halka: dış kenar (R0), orta (R0.55), merkez (R1)
    dis = [pl.nokta(Vector((p.x, p.y, 0.004)), 0.0, sira, 0.45, (0, j / n)) for j, p in enumerate(ic)]
    ort = [pl.nokta(Vector((mrk.x + (p.x - mrk.x) * 0.55, mrk.y + (p.y - mrk.y) * 0.55, 0.004 + hm * 0.8)), 0.55, sira, 0.5, (0.5, j / n)) for j, p in enumerate(ic)]
    c = pl.nokta(Vector((mrk.x, mrk.y, 0.004 + hm)), 1.0, sira, 0.55, (1, 0.5))
    alt = [pl.nokta(Vector((p.x, p.y, -0.012)), 0.0, sira, 0.3, (0, j / n)) for j, p in enumerate(ic)]
    for j in range(n):
        k = (j + 1) % n
        pl.F.append((dis[j], dis[k], ort[k], ort[j]))
        pl.F.append((ort[j], ort[k], c))
        pl.F.append((alt[j], alt[k], dis[k], dis[j]))
pl.kur("plaka")

# ---------------------------------------------------------------- 2) derz: plakaların altında kızgın katman (disk, kenarı sınırla aynı)
dz = Yap()
HN, AN = 10, 40
hk = []
for i in range(1, HN + 1):
    r = i / HN
    hk.append([dz.nokta(Vector((math.cos(j / AN * math.tau) * r * sinir_r(j / AN * math.tau) * 0.99, math.sin(j / AN * math.tau) * r * sinir_r(j / AN * math.tau) * 0.99, -0.002)),
                        r * 0.75, 0.3, 0.75, (r, j / AN)) for j in range(AN)])
c0 = dz.nokta(Vector((0, 0, -0.002)), 0.0, 0.3, 0.8, (0, 0.5))
for j in range(AN):
    dz.F.append((c0, hk[0][j], hk[0][(j + 1) % AN]))
for i in range(HN - 1):
    for j in range(AN):
        k = (j + 1) % AN
        dz.F.append((hk[i][j], hk[i + 1][j], hk[i + 1][k], hk[i][k]))
dz.kur("derz")

# ---------------------------------------------------------------- 3) sınır: kenarda kalkık kırık kil kabukları (dışa yatık, düzensiz)
sn = Yap()
K = 34
for j in range(K):
    if random.random() < 0.12:
        continue
    a0 = j / K * math.tau + random.uniform(0, 0.03)
    a1 = (j + 1) / K * math.tau - random.uniform(0.01, 0.04)
    hh = random.uniform(0.025, 0.06)
    yat = random.uniform(0.02, 0.05)
    q = []
    for a in (a0, (a0 + a1) / 2, a1):
        r = sinir_r(a)
        d = Vector((math.cos(a), math.sin(a), 0))
        q.append((d * (r - 0.02), d * (r + yat) + Vector((0, 0, hh * (1.2 if a == (a0 + a1) / 2 else 0.8)))))
    ids = [(sn.nokta(Vector((p.x, p.y, -0.01)), 0.0, j / K, 0.3, (0, 0)), sn.nokta(u, 1.0, j / K, 0.5, (1, 0))) for p, u in q]
    for (a_, b_), (c_, d_) in zip(ids[:-1], ids[1:]):
        sn.F.append((a_, c_, d_, b_))
sn.kur("sinir")

# ---------------------------------------------------------------- 4) sıcak hava: dalgalı, ince, katı şeritler (boy 1)
hv = Yap()
for q in range(3):
    a = q / 3 * math.tau + random.uniform(-0.3, 0.3)
    p0 = Vector((math.cos(a) * 0.18, math.sin(a) * 0.18, 0))
    ev = random.random()
    boy = random.uniform(0.75, 1.0)
    pts = [p0 + Vector((0.06 * math.sin(t * 9 + ev * 6) * t, 0.06 * math.cos(t * 8 + ev * 3) * t, boy * t)) for t in [i / 11 for i in range(12)]]
    hv.ekle(tup(pts, lambda t: (0.022 * (1 - t) + 0.003, 0.006), m=4, bas=1.0, ton=0.8, evre=ev, dondur=1.5))
hv.kur("hava")

# ---------------------------------------------------------------- 5) fırın dilimi: birim kubbe (yarıçap 1, yükseklik 1) 1/16 dilim, ek yerinde boşluk
dl = Yap()
A = math.tau / 16
UN, VN = 9, 4
hk = []
for i in range(UN + 1):
    u = i / UN                       # 0 taban, 1 tepe
    el = u * math.pi * 0.5 * 0.92
    rr = math.cos(el)
    zz = math.sin(el)
    sat = []
    for j in range(VN + 1):
        a = (j / VN - 0.5) * A * 0.9
        o = 1.0 + 0.04 * math.sin(i * 1.7 + j * 2.3)
        sat.append(dl.nokta(Vector((math.cos(a) * rr * o, math.sin(a) * rr * o, zz)), u, 0.5, 0.45 if 0 < j < VN else 0.25, (u, j / VN)))
    hk.append(sat)
for i in range(UN):
    for j in range(VN):
        dl.F.append((hk[i][j], hk[i][j + 1], hk[i + 1][j + 1], hk[i + 1][j]))
dl.kur("dilim")
ic = Yap()
hk = []
for i in range(UN + 1):
    u = i / UN
    el = u * math.pi * 0.5 * 0.95
    hk.append([ic.nokta(Vector((math.cos(j / 24 * math.tau) * math.cos(el) * 0.93, math.sin(j / 24 * math.tau) * math.cos(el) * 0.93, math.sin(el) * 0.93)), u * 0.5, 0.2, 0.8, (u, j / 24)) for j in range(24)])
for i in range(UN):
    for j in range(24):
        k = (j + 1) % 24
        ic.F.append((hk[i][j], hk[i][k], hk[i + 1][k], hk[i + 1][j]))
ic.kur("ic")

# ---------------------------------------------------------------- artık izi dokusu: pişmiş kil (koyu kiremit plakalar, kara çatlak ağı), kenarı kesik
S = 256
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        p = Vector((x, z, 0))
        r = p.length
        a = math.atan2(z, x)
        i = (yy * S + xx) * 4
        if r > sinir_r(a) * 0.98:
            continue
        ds = sorted((p - q).length for q in tohum)
        ek = ds[1] - ds[0]
        if ek < 0.035:
            px[i:i + 4] = [0.05, 0.03, 0.025, 0.9]          # çatlak: kara
        else:
            n2 = noise.noise(Vector((x * 7, z * 7, 0.3)))
            ton = 0.24 if n2 > 0.1 else 0.19
            px[i:i + 4] = [ton * 1.45, ton * 0.78, ton * 0.5, 0.8 if r < 0.9 else 0.6]
disa_aktar(ID, {"iz": (S, px)})
if "--onizle" in sys.argv:
    for ob in bpy.context.scene.objects:
        if ob.name in ("plaka", "derz", "sinir"):
            ob.scale = (3, 3, 3)
    bpy.data.objects["derz"].location = (0, 0, -0.02)
    for k in range(16):
        if k == 0:
            continue
        o = bpy.data.objects["dilim"].copy()
        bpy.context.scene.collection.objects.link(o)
        o.rotation_euler = (0, 0, k * math.tau / 16)
        o.location = (7, 0, 0)
    onizle(ID, "Y", yerlesim={"hava": (4.2, -2.0, 0), "dilim": (7, 0, 0), "ic": (7, 0, 0)},
           acilar=[("ust", (3, 0, 14), (3, 0, 0), 11.0), ("capraz", (-4, -7, 4), (2.5, 0, 0), 11.0)])
