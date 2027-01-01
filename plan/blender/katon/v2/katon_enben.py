# Katon: Enben v2 (Katon rehberi kart 69, palet F): elden çıkan tek, uca doğru incelen esnek ateş kırbacı.
#   kirbac  düz kırbaç gövdesi +Y boyunca 0..1 (Godot'ta her karede savrulma eğrisine giydirilir: gölgelendirici, burulmasız çerçeve).
#           48 eşit aralıklı halka; kök kalın (0.17), uç incecik ve parlak; gövdeden geriye yatık kısa alev dilleri (uç çevresinde sık).
#           Köşe rengi R = kökten uca (u), B = ton (uç parlak). Kesit: hafif yassı (savrulma düzleminde geniş).
#   sak     ara temas / boşta şaklama: yana açılan altı sivri kıvılcım dili (eksen +Y = darbe yönü)
#   sarim   uç hedefe dolanınca: yukarı sarmal iki tur alev halkası (yarıçap 1, boy 0.5)
#   (doku) yay  savrulma yayının yanık izi
# Çıkış godot/data/fx_katon_enben.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(69)

# ---------------------------------------------------------------- 1) kırbaç gövdesi
K = Yap()
NS, M = 48, 7
halka = []
for i in range(NS + 1):
    u = i / NS
    r = 0.17 * (1 - u) ** 0.85 + 0.012
    hk = []
    for j in range(M):
        a = j / M * math.tau
        x = math.cos(a) * r * 1.25
        z = math.sin(a) * r * 0.8
        ton = 0.42 + 0.62 * u ** 1.3 + 0.12 * max(0.0, math.sin(a))     # uç parlak, üst yüz biraz açık
        hk.append(K.nokta(Vector((x, u, z)), u, 0.2, ton, (u * 6.0, j / M)))
    halka.append(hk)
for i in range(NS):
    for j in range(M):
        K.F.append((halka[i][j], halka[i][(j + 1) % M], halka[i + 1][(j + 1) % M], halka[i + 1][j]))
uc = K.nokta(Vector((0, 1.012, 0)), 1.0, 0.2, 1.1, (6.0, 0.5))
for j in range(M):
    K.F.append((halka[-1][j], halka[-1][(j + 1) % M], uc))
kb = K.nokta(Vector((0, -0.01, 0)), 0.0, 0.2, 0.5, (0.0, 0.5))
for j in range(M):
    K.F.append((halka[0][(j + 1) % M], halka[0][j], kb))
# geriye yatık diller: gövdeden dışa çıkıp köke doğru (−Y) kıvrılır; uzunlukları y aralığında kısa (gövde eğrisine oturur)
random.seed(691)
for k in range(16):
    u0 = 0.06 + 0.88 * (k / 15) ** 0.8
    a = random.uniform(0, math.tau)
    r0 = 0.17 * (1 - u0) ** 0.85 + 0.012
    boy = 0.05 + 0.05 * (1 - u0)
    pts = [Vector((math.cos(a) * (r0 * 1.1 + 0.9 * boy * w), u0 - boy * 0.6 * w, math.sin(a) * (r0 * 0.8 + 0.7 * boy * w))) for w in [i / 4 for i in range(5)]]
    sc = r0 * 0.7 + 0.01
    lick = tup(pts, lambda w, sc=sc: (sc * (1 - w) + 0.003, sc * 0.6 * (1 - w) + 0.003), m=4, bas=1.0, ton=0.5 + 0.4 * u0, evre=random.random())
    lick.R = [u0 for _ in lick.R]
    K.ekle(lick)
K.kur("kirbac")

# ---------------------------------------------------------------- 2) şaklama / ara temas kıvılcımı
s = Yap()
for k in range(6):
    a = k / 6 * math.tau + random.uniform(-0.2, 0.2)
    yon = Vector((math.cos(a) * 0.8, 0.6, math.sin(a) * 0.8)).normalized()
    boy = random.uniform(0.5, 0.85)
    pts = [yon * boy * w + Vector((0, 0, 0.1 * w * w)) for w in [i / 5 for i in range(6)]]
    s.ekle(tup(pts, lambda w: (0.09 * (1 - w) ** 0.7 + 0.004, 0.09 * (1 - w) ** 0.7 + 0.004), m=4, bas=0.6, ton=0.75, evre=random.random()))
s.ekle(kutle("_", 0.12, -0.12, 0.15, 1.05, loblar=3, kivrim=4, m=8, n=5, evre=0.2))
s.kur("sak")

# ---------------------------------------------------------------- 3) dolanan uç: iki tur sarmal
sr = Yap()
pts = []
for i in range(25):
    u = i / 24
    a = u * math.tau * 2.0
    pts.append(Vector((math.cos(a) * (1.0 - 0.15 * u), math.sin(a) * (1.0 - 0.15 * u), 0.5 * u)))
sr.ekle(tup(pts, lambda u: (0.14 * (1 - 0.7 * u) + 0.01, 0.1 * (1 - 0.7 * u) + 0.01), m=5, bas=1.0, ton=0.7))
sr.kur("sarim")

# ---------------------------------------------------------------- yanık yay dokusu: önde yarım halka (doku üstü = ileri)
S = 256
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1       # z: -1 arka (yapan), +1 ön
        r = math.hypot(x * 1.0, (z + 1.0) * 0.5 * 1.9)
        a = math.atan2(x, z + 1.0)
        n = noise.noise(Vector((x * 4, z * 4, 0.7)))
        i = (yy_ * S + xx) * 4
        bant = 0.16 + 0.05 * n
        if abs(r - 0.82) < bant and abs(a) < 1.15 + 0.1 * n:
            k = abs(r - 0.82) / bant
            ton = 0.06 if k < 0.45 else 0.14
            px[i:i + 4] = [ton * 1.3, ton * 0.85, ton * 0.6, 0.85 if k < 0.45 else 0.55]
disa_aktar("katon_enben", {"yay": (S, px)})
if "--onizle" in sys.argv:
    import k65_onizle
    # önizleme için gövdeyi savrulmuş S eğrisine giydir (oyundaki gölgelendiricinin eşi)
    ob = bpy.data.objects["kirbac"]
    L = 6.0
    for vx in ob.data.vertices:
        u = max(0.0, min(1.0, vx.co.y))
        cx = L * u
        cy = 0.9 * math.sin(u * math.pi * 1.6) * u
        tx, ty = L, 0.9 * (math.pi * 1.6 * math.cos(u * math.pi * 1.6) * u + math.sin(u * math.pi * 1.6))
        ln = math.hypot(tx, ty); nx, ny = -ty / ln, tx / ln
        vx.co = Vector((cx + nx * vx.co.x, cy + ny * vx.co.x, vx.co.z * 1.0))
    k65_onizle.onizle("katon_enben", "F", yerlesim={"kirbac": (-3, 0, 0), "sak": (4.2, 0, 0), "sarim": (4.4, 0, -1.6)},
                      acilar=[("ust", (0.8, 0, 9), (0.8, 0.01, 0), 9.0), ("capraz", (-5, -5, 3), (0.5, 0, 0), 9.0)])
