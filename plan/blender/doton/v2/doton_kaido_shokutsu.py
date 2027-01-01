# Doton: Kaido Shōkutsu v2 (Doton rehberi kart 017, palet T): derin kırık ve yukarı savrulan zemin katları.
# Takım (Blender +Y = yarığın boyu / tekniğin önü, +Z yukarı; Godot'ta hedefin altına yatırılır):
#   zikzak       : hazırlıkta merkezden iki uca açılan zikzak kırık çizgisi (A = 1 merkez → 0 uç: sonum 1→0 ile merkezden açılır; zemine yatırılır)
#   yarik        : derin koyu yarık (zemin üstünde düz koyu bant, yarık boyunca zikzak); Godot'ta eni açılır
#   tas_levha_0-2: yarığın iki yanındaki kalın zemin katları; menteşe (dış alt kenar) = başlangıç noktası, iç kenar -X yönünde.
#                  Godot'ta menteşeden döner: iç kenar kalkar (iki yanda ters eğim), kırık iç yüzde yatay tortu çizgileri.
#   tas_parca_0-2: fırlatma dalında yukarı savrulan iri taşlar (temiz pahlı)
# Çıkış: godot/data/fx_doton_kaido_shokutsu.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d17_24_ortak import *

ID = "doton_kaido_shokutsu"
basla(17)

# ---------------------------------------------------------------- zikzak yolu (yarığın orta çizgisi)
ZZ = [Vector((0.0, -4.2, 0)), Vector((0.32, -3.1, 0)), Vector((-0.28, -1.9, 0)), Vector((0.36, -0.6, 0)), Vector((-0.3, 0.7, 0)),
      Vector((0.3, 1.9, 0)), Vector((-0.26, 3.1, 0)), Vector((0.05, 4.2, 0))]


def zz_ince(n=4):
    out = []
    for i in range(len(ZZ) - 1):
        for k in range(n):
            out.append(ZZ[i].lerp(ZZ[i + 1], k / n))
    out.append(ZZ[-1])
    return out


yol = zz_ince(4)
serit("zikzak", yol, lambda u: 0.10 + 0.14 * math.sin(math.pi * u), R=0.04, G=0.3, A=lambda u: 1.0 - abs(u - 0.5) * 2.0, kal=0.03, yuk=0.02)
# ince yan kılcallar (ana zikzaktan çatallanan kısa kırıklar) aynı nesneye değil, ayrı: açılış sırası dışa doğru
kil = []
for i, (p, s) in enumerate([(ZZ[2], 1), (ZZ[3], -1), (ZZ[4], 1), (ZZ[5], -1), (ZZ[1], -1), (ZZ[6], 1)]):
    a0 = abs(p.y) / 4.2
    q1 = p + Vector((s * 0.6, 0.25 * (1 if i % 2 else -1), 0))
    q2 = q1 + Vector((s * 0.5, 0.35 * (1 if i % 2 else -1), 0))
    kil += [(i, [p, p.lerp(q1, 0.5), q1, q1.lerp(q2, 0.5), q2], a0)]
for i, pts, a0 in kil:
    serit("kilcal_%d" % i, pts, 0.07, R=0.04, G=0.3, A=lambda u, a0=a0: 1.0 - min(1.0, a0 + 0.15 + u * 0.3), kal=0.02, yuk=0.02)
# kılcalları zikzağa kat (tek nesne: bir çizim)
bpy.ops.object.select_all(action='DESELECT')
for ob in bpy.context.scene.objects:
    if ob.name.startswith("kilcal") or ob.name == "zikzak":
        ob.select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects["zikzak"]
bpy.ops.object.join()
bpy.data.objects["zikzak"].name = "zikzak"

# ---------------------------------------------------------------- yarık: koyu derinlik (zemin üstünde düz koyu bant: arazi opak olduğundan
# çukur yerin altına inemez; katlar kalkınca aralarında dipsiz koyu yarık okunur). Godot'ta eni açılır.
serit("yarik", zz_ince(3), lambda u: 1.75 * (0.75 + 0.25 * noise.noise(Vector((u * 9, 1.3, 0)))), R=0.02, G=0.3, A=lambda u: 1.0, kal=0.0, yuk=0.03)

# ---------------------------------------------------------------- zemin katları (menteşe = (0,0,0), iç kenar -X)
LEV = [  # (boy, en, kalınlık, iç kenar kaçıklıkları)
    (2.7, 1.75, 0.95, (0.10, -0.12, 0.06)),
    (2.5, 1.85, 1.05, (-0.08, 0.14, -0.04)),
    (2.9, 1.65, 0.9, (0.12, 0.02, -0.14)),
]
for k, (boy, en, kal, kac) in enumerate(LEV):
    rnd = random.Random(30 + k)
    kes = [  # iç kırık yüz: üst kenar dışarı taşar, alt içeri kaçar (kesitte katlar görünür); planda hafif kırık
        ((-en + 0.05, 0, 0), (-1, 0.22 * (1 if k % 2 else -1), -0.55)),
        ((-en + 0.12 + kac[0], 0, 0), (-1, -0.3 * (1 if k % 2 else -1), 0.1)),
        ((-en * 0.5, boy * 0.5, -kal), (0, 0.45, -1)),                          # alt uçlar incelir (etek)
        ((-en * 0.5, -boy * 0.5, -kal), (0, -0.45, -1)),
        ((-en + 0.25, boy * 0.5 - 0.1, 0.05), (-0.6, 0.6, 0.5)),               # kırık köşeler
        ((-en + 0.3, -boy * 0.5 + 0.15, 0.05), (-0.5, -0.7, 0.45)),
        ((-0.15, boy * 0.5, 0.0), (0.3, 1, 0.25 * rnd.uniform(0.5, 1.5))),
    ]
    blok("tas_levha_%d" % k, (en, boy, kal + 0.05), kes, pah=0.06, merkez=(-en / 2, 0, -kal / 2 + 0.025),
         R=lambda p, kal=kal: max(0.06, min(1.0, (p.z + kal) / (kal * 0.45))),
         A=lambda p, en=en: 0.3 + 0.7 * min(1.0, -p.x / en),
         tortu=[-0.3 - 0.05 * k, -0.58], tortu_kal=0.045)

# ---------------------------------------------------------------- savrulan iri taşlar (geniş temiz yüzlü kesik bloklar)
for k in range(3):
    b = (0.5 + 0.08 * k, 0.38 + 0.05 * k, 0.32 + 0.04 * k)
    blok("tas_parca_%d" % k, b, kesim_rastgele(4, b, (0.12, 0.3), 170 + k), pah=0.03,
         R=lambda p: 0.25 + 0.75 * min(1, max(0, p.z + 0.2) / 0.35), A=lambda p: 0.5 + p.z)

yaz_say(ID)
disa_aktar(ID)

# ---------------------------------------------------------------- önizleme: açılmış an (levhalar kalkık, yarık açık)
if "--onizle" in sys.argv:
    for i, y0 in enumerate([-2.75, 0.05, 2.8]):
        k = i % 3
        for s in (1, -1):
            kopya("tas_levha_%d" % k, (2.05 * s, y0 if s > 0 else -y0, -0.15), (0, 30, 0 if s > 0 else 180), yeni="lv%d%d" % (i, s))
    bpy.data.objects["tas_levha_0"].location = (40, 0, 0)
    bpy.data.objects["tas_levha_1"].location = (40, 0, 0)
    bpy.data.objects["tas_levha_2"].location = (40, 0, 0)
    for k in range(3):
        bpy.data.objects["tas_parca_%d" % k].location = (0.4 * k - 0.4, -0.5 + k, 2.2 + k * 0.7)
    onizle_d(ID, "dT", acilar=[("capraz", (7, -8, 5), (0, 0, 0.3), 10.0), ("omuz", (0.6, -11, 2.6), (0, 0, 0.3), 9.0),
                               ("yan", (12, 0, 0.6), (0, 0, 0.3), 10.0), ("ust", (0, 0, 15), (0, 0.01, 0), 10.0)])
