# Katon: Homura Ryūsei v2 (Katon rehberi kart 53): tek yükselişten ayrılan, uzun izli meteor sağanağı.
# Parçalar: yukselis (ağızdan göğe çıkan tek alev kütlesi, +Y önde), ayrisma (gökte büyükten küçüğe ayrışan kırık parçalar; aşağı açılan yelpaze),
# meteor_bas (koyu taş alın, kor çatlaklı), meteor_kuyruk (uzun akkor kuyruk, 0..-1 Y), carpma (yere yatık alev tacı), toz (gidiş yönüne savrulan
# toz lobları), krater + krater_kor dokuları (iz kademeli soğur). Çıkış: godot/data/fx_katon_homura_ryusei.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(53)

# ---------------------------------------------------------------- 1) yükseliş: ağızdan göğe çıkan tek kütle (+Y = gidiş), arkasında kısa diller
y = Yap()
y.ekle(kutle("_", 0.45, -0.7, 0.42, 0.85, loblar=5, kivrim=7, lob_guc=0.3, kiv_guc=0.07, gurultu=0.06, evre=0.3, m=12, n=9))
for i in range(5):
    a = i / 5 * math.tau + random.uniform(-0.2, 0.2)
    p0 = Vector((math.cos(a) * 0.3, -0.2, math.sin(a) * 0.3))
    yol = egri(p0, Vector((math.cos(a) * 0.5, -0.3, math.sin(a) * 0.5)).normalized(), random.uniform(0.8, 1.3), 3.0, n=7, dalga=0.3, evre=random.random())
    y.ekle(tup(yol, lambda u: (0.15 * (1 - u) ** 0.8 + 0.01, 0.15 * (1 - u) ** 0.8 + 0.01), m=5, bas=0.5, ton=0.5))
y.kur("yukselis")

# ---------------------------------------------------------------- 2) ayrışma: merkezden aşağı (-Z) ve dışa açılan, büyükten küçüğe kopan parçalar
a_ = Yap()
a_.ekle(kutle("_", 0.5, -0.5, 0.6, 0.95, loblar=6, kivrim=8, lob_guc=0.35, kiv_guc=0.1, gurultu=0.08, evre=0.6, m=12, n=8))
for i in range(9):
    a = i / 9 * math.tau + random.uniform(-0.2, 0.2)
    boy = 2.6 - i * 0.2                       # büyükten küçüğe
    kal = 0.34 - i * 0.025
    dr = Vector((math.cos(a), math.sin(a), -0.9)).normalized()
    pts = [dr * (0.4 + boy * u) + Vector((0, 0, -0.5 * u * u)) for u in [j / 8 for j in range(9)]]
    a_.ekle(tup(pts, lambda u, kal=kal: (kal * (1 - u) ** 0.7 + 0.01, kal * (1 - u) ** 0.7 + 0.01), m=6, bas=0.6, ton=0.66, evre=i / 9))
    # ucunda koparak ayrılan küçük kor parçası
    q = pts[-1] + dr * 0.35
    a_.ekle(kutle("_", 0.12 * kal / 0.34 + 0.05, -0.12, 0.12 * kal / 0.34 + 0.04, 0.5, loblar=3, kivrim=4, lob_guc=0.3, gurultu=0.02, m=6, n=4,
                  evre=random.random()))
    for k in range(len(a_.V) - 6 * 5 - 2, len(a_.V)):
        a_.V[k] = a_.V[k] + q
a_.kur("ayrisma")

# ---------------------------------------------------------------- 3) meteor başı: koyu taş alın; kor çatlakları köşe tonunda (B yüksek = parlak çatlak)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.5)
tas = bpy.context.active_object
tas.name = "meteor_bas"
vc = tas.data.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
uvl = tas.data.uv_layers.new(name="UV")
for v in tas.data.vertices:
    p = v.co.copy()
    v.co *= 1.0 + 0.28 * noise.noise(p * 2.6 + Vector((3, 1, 2))) + 0.1 * noise.noise(p * 7.0)
    v.co.y *= 1.25 if v.co.y > 0 else 0.9          # alın (+Y) sivri
for i, v in enumerate(tas.data.vertices):
    cr = abs(noise.noise(v.co * 3.2 + Vector((7, 7, 7))))
    arka = max(0.0, -v.co.y) * 0.8                  # arka yüz kuyruğa bakar: daha sıcak
    vc.data[i].color = (0.0, 0.3, 0.92 if cr < 0.07 else min(0.62, 0.12 + arka), 1.0)
for lp in tas.data.loops:
    co = tas.data.vertices[lp.vertex_index].co
    uvl.data[lp.index].uv = (co.y + 0.5, math.atan2(co.z, co.x) / math.tau + 0.5)
for p in tas.data.polygons:
    p.use_smooth = False

# ---------------------------------------------------------------- 4) meteor kuyruğu: uzun akkor kuyruk (kök Y=0, uç Y=-1); dolanan dört dil
k_ = Yap()
for s in range(4):
    a0 = s / 4 * math.tau + random.uniform(-0.3, 0.3)
    ev = random.random()
    pts = []
    for i in range(12):
        u = i / 11
        a = a0 + u * 2.2
        r = 0.22 * (1 - u) ** 0.5 + 0.05 * math.sin(u * 9 + ev * 6)
        pts.append(Vector((math.cos(a) * r, -u * (0.85 + 0.15 * s / 3), math.sin(a) * r)))
    kal = 0.2 if s < 2 else 0.13
    k_.ekle(tup(pts, lambda u, kal=kal: (kal * (1 - u) ** 0.8 + 0.006, kal * (1 - u) ** 0.8 + 0.006), m=5, bas=0.7, ton=0.78 - s * 0.08, evre=ev))
k_.kur("meteor_kuyruk")

# ---------------------------------------------------------------- 5) çarpma tacı: yere yatık alev dilleri, +Y (gidiş yönü) tarafı uzun
random.seed(530)
c_ = Yap()
for i in range(9):
    a = i / 9 * math.tau + random.uniform(-0.15, 0.15)
    dr = Vector((math.cos(a), math.sin(a), 0))
    on = max(0.0, dr.y)                              # gidiş yönüne bakan diller uzun ve yatık
    boy = 0.7 + 1.0 * on + random.uniform(-0.1, 0.1)
    pts = [dr * (0.2 + boy * u) + Vector((0, 0, (0.9 - 0.6 * on) * math.sin(u * math.pi * 0.7))) for u in [j / 8 for j in range(9)]]
    c_.ekle(tup(pts, lambda u: (0.22 * (1 - u) ** 0.6 + 0.01, 0.22 * (1 - u) ** 0.6 + 0.01), m=6, bas=0.5, ton=0.62, evre=i / 9))
cember = [Vector((math.cos(i / 24 * math.tau) * 0.45, math.sin(i / 24 * math.tau) * 0.45, 0.06)) for i in range(26)]
c_.ekle(tup(cember, lambda u: (0.18, 0.18), m=5, bas=0.5, ton=0.75))
c_.kur("carpma")

# ---------------------------------------------------------------- 6) toz: gidiş yönüne (+Y) savrulan, kesik kenarlı toz lobları (K paleti)
t_ = Yap()
for i in range(5):
    a = math.pi * 0.5 + random.uniform(-0.8, 0.8)
    rr = random.uniform(0.5, 1.4)
    lob = kutle("_", 0.25, -0.25, random.uniform(0.25, 0.4), 0.6, loblar=4, kivrim=5, lob_guc=0.3, kiv_guc=0.1, gurultu=0.06, basik=0.7, evre=random.random(), m=9, n=6)
    o = Vector((math.cos(a) * rr, math.sin(a) * rr, 0.25 + 0.15 * rr))
    for k in range(len(lob.V)):
        p = lob.V[k]
        lob.V[k] = Vector((p.x * 1.1, p.y * 1.5, p.z * 0.75)) + o
    t_.ekle(lob)
t_.kur("toz")

# ---------------------------------------------------------------- dokular: krater (koyu, çatlaklı) + krater_kor (yalnız çatlaklar ışır; oyunda kademeli söner)
S = 256
px = [0.0] * (S * S * 4)
pk = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.75 + 0.12 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 0.2))) + 0.05 * math.sin(a * 9)
        i = (yy * S + xx) * 4
        if r < sinir:
            k = r / sinir
            ton = 0.04 if k < 0.45 else (0.09 if k < 0.8 else 0.16)
            px[i:i + 4] = [ton * 1.2, ton * 0.85, ton * 0.65, 0.95 if k < 0.85 else 0.65]
            # ışınsal çatlaklar
            cat = abs(math.sin(a * 6 + 2.0 * noise.noise(Vector((x * 3, z * 3, 0.5))))) < 0.06 + 0.04 * (1 - k)
            if (cat and k < 0.9) or k < 0.18:
                g = 1.0 - k
                pk[i:i + 4] = [1.0 * g + 0.2, 0.45 * g, 0.08 * g, 1.0]
                px[i:i + 4] = [0.3, 0.12, 0.05, 0.95]
disa_aktar("katon_homura_ryusei", {"krater": (S, px), "krater_kor": (S, pk)})
if "--onizle" in sys.argv:
    onizle("katon_homura_ryusei", "F", yerlesim={"yukselis": (-4, 0, 0), "ayrisma": (0, 0, 2), "meteor_bas": (4, 0, 0), "meteor_kuyruk": (4, -0.2, 0),
                                                 "carpma": (0, -4, 0), "toz": (4, -4, 0)},
           renkler={"toz": "K", "meteor_bas": "K"},
           acilar=[("ust", (0, -2, 14), (0, -1, 0), 12.0), ("capraz", (-7, 6, 4), (0, -1, 0.5), 11.0)])
