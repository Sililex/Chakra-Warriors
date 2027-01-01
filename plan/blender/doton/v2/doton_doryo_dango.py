# Doton: Doryō Dango (Doton rehberi kart 010, palet T): ellerle koparılan iri toprak kütlesi.
# Kütle dört iri lobdan (lob0..3) kurulur: üstü eski zemin yüzü (düz, ışık alan), yanlar tabakalı kırık, altı koyu kök tabanı.
# Lob araları ince koyu yarık: çarpınca gövde bu yarıklardan dört iri loba ayrılır (kart: "gövde iri loplara ayrılsın").
#   lob0..3 : kütle çeyrekleri (ortak merkez 0,0,0; toplam ~5.6 x 5.0 x 3.6 m, oyundaki eski kütleyle aynı boy)
#   kokler  : alttan sarkan kopmuş kökler (yumuşak, sarkar / sallanır)
#   cukur   : kopma yeri / çarpma çukuru: koyu çanak + kırık dudak (yere yatık, r = 2.6 m)
#   parca0..2: çarpmada saçılan iri parça
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d0916_yardim import *

basla(1010)


def r_kutle(co, pah, n, fi):
    r = max(0.0, min(1.0, (co.z + 0.7) / 1.6 + 0.18))
    g = 0.85 if (pah and n.z > 0.2) else (0.4 if n.z > 0.8 else 0.3)
    return (r, g, (fi % 5) / 5.0, 0.1 + 0.9 * ((fi * 0.618) % 1.0))


for q, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
    rng = random.Random(70 + q)
    bm = bm_bos()
    ust = 1.6 + rng.uniform(-0.12, 0.1)
    # yalnız dışa / aşağı bakan düzlemlerle kesilir: iç yüzler (lob araları) düz kalır, dış silüet yuvarlak iri topak
    dis = lambda r, sx=sx, sy=sy: Vector((sx * r.uniform(0.25, 1.0), sy * r.uniform(0.25, 1.0), r.uniform(-1.0, 0.55)))
    gx, gy = 2.8 + rng.uniform(-0.15, 0.1), 2.5 + rng.uniform(-0.15, 0.1)
    k = kaya_bm((gx * 2, gy * 2, ust + 1.9), kesik=14, pah=0.08, tohum=300 + q, kes_min=0.30, kes_max=0.40, yon_fn=dis)
    # çeyrek: iç düzlemlerle kes (x = 0, y = 0 tarafını at)
    for nrm in (Vector((-sx, 0, 0)), Vector((0, -sy, 0))):
        r = bmesh.ops.bisect_plane(k, geom=k.verts[:] + k.edges[:] + k.faces[:], plane_co=nrm * 0.03, plane_no=nrm, clear_outer=True)
        kes = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if kes:
            bmesh.ops.holes_fill(k, edges=kes, sides=0)
    bm_tasi(k, kay=(0, 0, (ust - 1.9) * 0.5))
    bm_ekle(bm, k); k.free()
    # dış yüzde dışa taşan tortu basamağı
    k = kaya_bm((gx * 0.75, gy * 0.7, 0.55), kesik=4, pah=0.06, tohum=320 + q, kes_min=0.38, kes_max=0.46, yon_fn=dis)
    bm_tasi(k, kay=(sx * gx * 0.5, sy * gy * 0.45, -0.35), don=(rng.uniform(-4, 4), rng.uniform(-4, 4), 0))
    bm_ekle(bm, k); k.free()
    kaya_nesne("lob%d" % q, bm, r_kutle)

# kökler: alttan sarkan ince kıvrık kökler
ky = Yap()
for i in range(9):
    a = i / 9 * math.tau + random.uniform(-0.3, 0.3)
    r0 = random.uniform(0.5, 1.9)
    p0 = Vector((math.cos(a) * r0, math.sin(a) * r0, -1.45 - random.uniform(0, 0.3)))
    boy = random.uniform(0.6, 1.3)
    yol = [p0 + Vector((math.cos(a) * 0.25 * u + 0.12 * math.sin(u * 5 + i), math.sin(a) * 0.25 * u, -boy * u)) for u in [j / 7 for j in range(8)]]
    t = tup(yol, lambda u: (0.07 * (1 - u * 0.85), 0.07 * (1 - u * 0.85)), m=6, ton=0.2)
    t.R = [0.04 + r * 0.12 for r in t.R]   # R kökten uca: sarkma ucu artar ama koyu bantta kalır
    t.G = [0.2] * len(t.G)
    ky.ekle(t)
ob = yap_nesne("kokler", ky)

# çukur: koyu çanak + kırık dudak
cy = Yap()
m, n = 28, 7
halka = []
for i in range(n + 1):
    u = i / n                     # 0 merkez → 1 dış
    hk = []
    for j in range(m):
        a = j / m * math.tau
        rr = 2.6 * u * (1.0 + 0.12 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.3))))
        if u < 0.72:
            z = 0.03 + 0.04 * (u / 0.72) ** 2       # oyunda zeminin üstünde kalır: koyu çanak, dudak onu çukur gösterir
        else:
            w = (u - 0.72) / 0.28
            z = 0.32 * math.sin(w * math.pi) * (0.6 + 0.5 * max(0.0, noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, 1.7)))))
        r = 0.02 if u < 0.6 else min(1.0, 0.18 + (u - 0.6) * 2.5)
        hk.append(cy.nokta(Vector((math.cos(a) * rr, math.sin(a) * rr, z)), r, 0.3, 0.0, (u, j / m)))
    halka.append(hk)
for i in range(n):
    for j in range(m):
        cy.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
cA = [1.0 if cy.R[i] < 0.5 else 0.3 + 0.7 * random.random() for i in range(len(cy.V))]
yap_nesne("cukur", cy, A=cA)

for i, (bx, tz) in enumerate([((0.7, 0.55, 0.5), 1), ((0.5, 0.8, 0.45), 2), ((0.6, 0.5, 0.65), 3)]):
    kaya_nesne("parca%d" % i, kaya_bm(bx, kesik=5, pah=0.04, tohum=500 + tz, alt_duz=False), r_kutle)

disa_aktar("doton_doryo_dango")

if "--onizle" in sys.argv:
    for q in range(4):
        bpy.data.objects["lob%d" % q].location = (0, 0, 3.4)
    bpy.data.objects["kokler"].location = (0, 0, 3.4)
    bpy.data.objects["cukur"].location = (9, 0, 0)
    for i in range(3):
        bpy.data.objects["parca%d" % i].location = (7 + i * 1.3, -3.5, 0.3)
    onizle_d("doton_doryo_dango", "T", [
        ("on", (0, -16, 3.0), (2, 0, 2.5), -30),
        ("yan", (16, 0, 3.0), (2, 0, 2.5), 13.0),
        ("omuz", (-2.5, -9, 1.6), (2, 0, 3.0), -20),
        ("ust", (3, 0, 20), (3, 0, 0), 15.0)])
