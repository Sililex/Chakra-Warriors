# Doton: Ressenga v2 (Doton rehberi kart 019, palet A): kol ekseninde dönen matkap yumruk.
# Takım (Blender +Z = kemik ekseni (Godot kemik +Y): bilekten parmaklara / dirsekten bileğe):
#   sert_matkap : yumruğu saran sivri taş matkap (0 → 0.62 m), üç sarmal oluk; yalnız bu parça kemik ekseninde döner.
#                 G = oluk sırtı (ışık alan çizgi), R = taban koyu bant. Pürüzsüz (yüksek çözünürlük, yumuşak normal), köşeli değil.
#   tas_kol     : önkolda üst üste binen eğimli taş çıkıntılar (dirsekten bileğe 4 sıra, kiremit gibi; dönmez)
#   sarmal      : temasta zeminde açılan kısa iki kollu sarmal çatlak (A = 1 merkez → 0 uç; zemine yatırılır)
#   tas_kirinti_0-1 : dönüş yönünde savrulan küçük parçalar
# Çıkış: godot/data/fx_doton_ressenga.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/doton/v2")
from d17_24_ortak import *

ID = "doton_ressenga"
basla(19)

# ---------------------------------------------------------------- matkap: lathe + sarmal oluk (3 kanal, 1.4 tur)
M, N = 42, 26
UZ = 0.62
V, F, R, G, B, UV = [], [], [], [], [], []


def yaricap(u):
    # taban yakası (yumruğu sarar) → en geniş 0.15 → sivri uç
    if u < 0.12:
        return 0.115 + 0.035 * (u / 0.12) ** 0.5
    return 0.15 * (1 - (u - 0.12) / 0.88) ** 0.85 + 0.004


for i in range(N + 1):
    u = i / N
    z = -0.03 + u * UZ
    for j in range(M):
        a = j / M * math.tau
        faz = a * 3 - u * 2.0 * math.tau            # sarmal
        s = 0.5 + 0.5 * math.cos(faz)
        oluk = s ** 3                               # sırt keskin, oluk geniş
        r = yaricap(u) * (0.66 + 0.42 * oluk) if u > 0.1 else yaricap(u)
        V.append(Vector((math.cos(a) * r, math.sin(a) * r, z)))
        R.append(0.08 if u < 0.06 else (0.5 + 0.5 * oluk))
        G.append(0.9 if (oluk > 0.7 and u > 0.1) else 0.3)
        B.append(u)
        UV.append((u, j / M))
for i in range(N):
    for j in range(M):
        a, b = i * M + j, i * M + (j + 1) % M
        F.append((a, b, b + M, a + M))
uc = len(V); V.append(Vector((0, 0, -0.03 + UZ + 0.03))); R.append(1.0); G.append(0.9); B.append(1.0); UV.append((1, 0.5))
for j in range(M):
    F.append((N * M + j, N * M + (j + 1) % M, uc))
ta = len(V); V.append(Vector((0, 0, -0.03))); R.append(0.05); G.append(0.3); B.append(0.0); UV.append((0, 0.5))
for j in range(M):
    F.append(((j + 1) % M, j, ta))
nesne("sert_matkap", V, F, R, G, B, UV, A=[0.3 + 0.7 * (1 - v.z / UZ) for v in V])

# ---------------------------------------------------------------- önkol: üst üste eğimli taş çıkıntılar (kiremit)
parcalar = []
for sira in range(4):
    z0 = 0.02 + sira * 0.06
    for j in range(5):
        a = j / 5 * math.tau + sira * 0.63
        b = (0.095, 0.022, 0.11)
        ad = "tk_%d_%d" % (sira, j)
        blok(ad, b, [((0.045, 0, 0.05), (0.6, 0, 1)), ((-0.045, 0, 0.05), (-0.6, 0, 1))], pah=0.008,
             R=lambda p: 0.5 + 6 * max(0, p.z), A=lambda p, sira=sira: 0.2 + 0.2 * sira)
        ob = bpy.data.objects[ad]
        # kemiğe teğet, alt ucu bileğe doğru dışa kalkık (eğimli çıkıntı)
        mt = Matrix.Translation((math.cos(a) * 0.078, math.sin(a) * 0.078, z0 + 0.045)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.radians(34), 4, 'X')
        ob.data.transform(mt)
        parcalar.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in parcalar:
    ob.select_set(True)
bpy.context.view_layer.objects.active = parcalar[0]
bpy.ops.object.join()
parcalar[0].name = "tas_kol"

# ---------------------------------------------------------------- sarmal çatlak (iki kol, merkezden dışa)
for kol in range(2):
    pts = []
    for i in range(22):
        u = i / 21
        a = kol * math.pi + u * 1.25 * math.pi
        r = 0.15 + u * 1.5
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, 0)))
    serit("sarmal_%d" % kol, pts, lambda u: 0.16 * (1 - u * 0.7), R=0.04, G=0.3, A=lambda u: 1.0 - u, kal=0.025, yuk=0.015)
bpy.ops.object.select_all(action='DESELECT')
bpy.data.objects["sarmal_0"].select_set(True); bpy.data.objects["sarmal_1"].select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects["sarmal_0"]
bpy.ops.object.join()
bpy.data.objects["sarmal_0"].name = "sarmal"

for k in range(2):
    b = (0.16 + 0.04 * k, 0.12, 0.1)
    blok("tas_kirinti_%d" % k, b, kesim_rastgele(3, b, (0.15, 0.35), 190 + k), pah=0.012,
         R=lambda p: 0.3 + 0.7 * min(1, max(0, p.z + 0.05) / 0.1), A=lambda p: 0.5)

yaz_say(ID)
disa_aktar(ID)

if "--onizle" in sys.argv:
    bpy.data.objects["tas_kol"].location = (0, 0, 0.9)
    bpy.data.objects["sert_matkap"].location = (0, 0, 0.9 + 0.28)
    bpy.data.objects["sarmal"].location = (0, 0, 0)
    for k in range(2):
        bpy.data.objects["tas_kirinti_%d" % k].location = (0.5 + 0.3 * k, -0.5, 0.2)
    onizle_d(ID, "dA", acilar=[("yan", (2.5, 0, 1.3), (0, 0, 1.25), 1.4), ("capraz", (1.6, -1.6, 1.9), (0, 0, 1.2), 1.4),
                               ("ust", (0, 0, 9), (0, 0.01, 0), 4.0)], renkler={"sarmal": "dT"})
