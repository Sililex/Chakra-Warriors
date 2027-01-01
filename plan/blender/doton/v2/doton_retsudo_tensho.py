# Doton: Retsudo Tenshō v2 (Doton rehberi kart 023, palet T): avuç merkezli basamaklı çöküş.
# Takım (Blender XY = zemin, +Z yukarı; merkez = avucun değdiği yer, etki yarıçapı 7 m):
#   tas_plaka_NN : merkezden dışa dört halka büyük çokgen (Voronoi) plaka; her biri kendi ağırlık merkezi çevresinde döner (Godot'ta
#                  AABB merkezi = mil). Üst yüz geniş düz, kenar pahı açık sırt, kalın yan yüzlerin dibi koyu kök (çöktükçe görünür).
#                  NN: 00 merkez, sonra halka halka. Köşe B = halka (0, 0.33, 0.66, 1).
#   taban        : plakaların altında zemin üstüne serili koyu derinlik diski (boşluklar koyu okunur)
#   damar        : avuç temasında merkezden ışınsal açılan ince damarlar (A = 1 merkez → 0 uç; zemine yatırılır)
# Çıkış: godot/data/fx_doton_retsudo_tensho.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d17_24_ortak import *

ID = "doton_retsudo_tensho"
basla(23)
RMAX = 7.0
HALKA = [(0, 0.0, 0.0), (6, 2.1, 0.5), (9, 4.2, 0.35), (13, 6.1, 0.2)]   # (adet, yarıçap, açı kayması)

tohum = []
for hi, (n, r, kay) in enumerate(HALKA):
    if n == 0:
        tohum.append((Vector((0, 0, 0)), 0))
        continue
    for i in range(n):
        a = (i + kay + random.uniform(-0.18, 0.18)) / n * math.tau
        rr = r * random.uniform(0.93, 1.07)
        tohum.append((Vector((math.cos(a) * rr, math.sin(a) * rr, 0)), hi))


def sinir_r(a):
    return RMAX + 0.35 * math.sin(a * 5 + 1.3) + 0.2 * math.sin(a * 11)


def hucre(i, n=20):
    s = tohum[i][0]
    out = []
    for j in range(n):
        a = j / n * math.tau
        d = Vector((math.cos(a), math.sin(a), 0))
        t = 20.0
        for k, (q, _) in enumerate(tohum):
            if k == i:
                continue
            m = q - s
            den = d.dot(m)
            if den > 1e-6:
                t = min(t, (m.length_squared * 0.5) / den)
        lo, hi = 0.0, t
        for _ in range(24):
            md = (lo + hi) / 2
            p = s + d * md
            if p.length > sinir_r(math.atan2(p.y, p.x)):
                hi = md
            else:
                lo = md
        out.append(s + d * lo)
    return out


BOS = 0.07     # plaka arası boşluk (yarısı)
KAL = 0.55
for i, (s, hi) in enumerate(tohum):
    pl = hucre(i)
    mrk = sum(pl, Vector()) / len(pl)
    ust, alt = [], []
    for p in pl:
        d = p - mrk
        L = d.length
        k = max(0.0, L - BOS) / max(L, 1e-6)
        q = mrk + d * k
        ust.append(Vector((q.x, q.y, 0.04)))
        k2 = max(0.0, L - BOS - 0.12) / max(L, 1e-6)
        q2 = mrk + d * k2
        alt.append(Vector((q2.x, q2.y, -KAL)))
    # üst yüzde merkeze doğru çok hafif eğim yok: düz geniş yüz (temiz düzlem)
    kaya("tas_plaka_%02d" % i, ust + alt, pah=0.07, birlestir=6.0, B=hi / 3.0,
         R=lambda p: max(0.05, min(1.0, (p.z + KAL) / (KAL * 0.6))),
         A=lambda p, mrk=mrk: 0.4 + 0.6 * min(1.0, (p - Vector((mrk.x, mrk.y, p.z))).length / 1.6))

# ---------------------------------------------------------------- damarlar: merkezden ışınsal kırık ince çizgiler
dam = []
for i in range(11):
    a0 = i / 11 * math.tau + random.uniform(-0.12, 0.12)
    pts = []
    r = 0.25
    a = a0
    while r < RMAX + 0.3:
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0)))
        r += random.uniform(0.45, 0.7)
        a += random.uniform(-0.09, 0.09)
    ad = "dm_%d" % i
    serit(ad, pts, lambda u: 0.09 * (1 - 0.6 * u), R=0.04, G=0.3, A=lambda u: 1.0 - u, kal=0.02, yuk=0.06)
    dam.append(ad)
bpy.ops.object.select_all(action='DESELECT')
for ad in dam:
    bpy.data.objects[ad].select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects[dam[0]]
bpy.ops.object.join()
bpy.data.objects[dam[0]].name = "damar"

# ---------------------------------------------------------------- taban: plakaların altındaki koyu derinlik (zemin üstünde düz koyu disk;
# plakalar arasındaki boşluklar ve aşağı dönen iç kenarlar buna gömülür)
def taban_fn(u, v):
    a = u * math.tau
    r = v * (sinir_r(a) + 0.15)
    return Vector((math.cos(a) * r, math.sin(a) * r, 0.02))


izgara_yuzey("taban", 40, 6, taban_fn, lambda u, v, p: (0.02, 0.3, 0.5, 1.0 - v), kapali_u=True)

yaz_say(ID)
disa_aktar(ID)

if "--onizle" in sys.argv:
    # çökmüş an: iç kenarlar aşağı, dış kenarlar kalkık; iç halkalar daha derin (basamak)
    for ob in list(bpy.context.scene.objects):
        if not ob.name.startswith("tas_plaka_"):
            continue
        i = int(ob.name[-2:])
        s, hi = tohum[i]
        me = ob.data
        c = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
        c.z = 0
        dr = Vector((c.x, c.y, 0)).normalized() if c.length > 0.1 else Vector((1, 0, 0))
        ax = Vector((-dr.y, dr.x, 0))
        eg = math.radians([0, 16, 12, 8][hi])
        dz = -[0.22, 0.12, 0.06, 0.02][hi]
        M = Matrix.Translation(c + Vector((0, 0, dz))) @ Matrix.Rotation(-eg, 4, ax) @ Matrix.Translation(-c)
        me.transform(M)
    bpy.data.objects["damar"].location = (40, 0, 0)
    bpy.data.objects["taban"].location = (0, 0, 0.0)
    onizle_d(ID, "dT", acilar=[("capraz", (10, -11, 8), (0, 0, -0.3), 16.0), ("omuz", (0.8, -14, 2.8), (0, 0, -0.3), 15.0),
                               ("ust", (0, 0, 20), (0, 0.01, 0), 16.0)], zemin_boy=40.0)
