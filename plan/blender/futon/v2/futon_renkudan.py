# Fūton: Renkūdan v2 (Fūton rehberi kart 047, palet H): ağızdan fırlayan dev sıkışık hava güllesi.
# on      : dolgun ön yüz = eğik basınç merceği (önü şişkin, arkası basık; oyunda yalnız arkasını kırar + açık kenar)
# halka_a/b: ön yüzü saran iki KALIN halka bant (birbirine ~50° eğik; oyunda ters yönlere döner), alt kenarı koyu
# iz      : halka çevresinden geriye uzanan dört ince basınç çizgisi (ayrı kök)
# cek     : ağza doğru çekilen altı ince akım (nefes; kök uzakta, uç ağızda)
# supurme : temasta her yana açılan yassı süpürme halkası + 12 dışa ışın (yarıçap 1)
# Eksen: +Y uçuş yönü. Çıkış: godot/data/fx_futon_renkudan.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f41_yardim import *

basla(47)
ID = "futon_renkudan"

# ---------------------------------------------------------------- ön mercek: yarıçap 1, önde 0.45 şişkin, arkada 0.12 basık (kapalı, yumuşak)
y = Yap()
M, Nr = 24, 6
halkalar = []
for i in range(Nr + 1):            # ön yüz: merkezden kenara
    u = i / Nr
    r = math.sin(u * math.pi / 2)
    yy = 0.45 * math.cos(u * math.pi / 2)
    halkalar.append([(r, yy, u * 0.5)])
for i in range(1, Nr + 1):         # arka yüz: kenardan merkeze
    u = i / Nr
    r = math.cos(u * math.pi / 2)
    yy = -0.12 * math.sin(u * math.pi / 2)
    halkalar.append([(r, yy, 0.5 + u * 0.5)])
idx = []
for hk in halkalar:
    r, yy, v = hk[0]
    sr = []
    for j in range(M):
        a = j / M * math.tau
        sr.append(y.nokta(Vector((math.cos(a) * r, yy, math.sin(a) * r)), 0.1, 0.5, 0.5, (j / M, v)))
    idx.append(sr)
for i in range(len(idx) - 1):
    for j in range(M):
        y.F.append((idx[i][j], idx[i][(j + 1) % M], idx[i + 1][(j + 1) % M], idx[i + 1][j]))
kur(y, "on")

# ---------------------------------------------------------------- iki kalın halka bant (radyal normal; genişlik uçuş ekseni boyunca)
for ad, egim, ofs in (("halka_a", 24, 0.0), ("halka_b", -26, 0.9)):
    y = Yap()
    Rm = Matrix.Rotation(math.radians(egim), 3, 'X') @ Matrix.Rotation(math.radians(egim * 0.4), 3, 'Z')
    pts = []
    for i in range(49):
        a = i / 48 * math.tau + ofs
        pts.append(Rm @ Vector((math.cos(a) * 1.08, 0.08 * math.sin(a * 3), math.sin(a) * 1.08)))
    nrm = lambda u, p, t: (p.x, p.y * 0.0, p.z)
    serit(y, pts, lambda u: 0.34 + 0.1 * math.sin(u * math.tau * 2 + ofs), lambda u, p, t: (Rm @ Vector((math.cos(u * math.tau + ofs), 0, math.sin(u * math.tau + ofs)))),
          G=lambda u, v: 0.2 + 0.7 * max(0.0, math.sin(u * math.tau * 2)), B=0.3 if ad == "halka_a" else 0.7, sirt=0.18, kesit=5, r0=0.1, r1=0.1)
    kur(y, ad)

# ---------------------------------------------------------------- iz: halkanın dört yanından geriye (0 → -1) incelen çizgiler
y = Yap()
for k in range(4):
    a = k / 4 * math.tau + 0.4
    p0 = Vector((math.cos(a) * 0.95, 0, math.sin(a) * 0.95))
    pts = [p0 * (1 - 0.25 * i / 11) + Vector((0, -i / 11, 0)) for i in range(12)]
    serit(y, pts, lambda u: 0.07 * (1 - 0.8 * u), lambda u, p, t: (p.x, 0, p.z), G=lambda u, v: 0.6 * (1 - u), B=k / 4, sirt=0.1, kesit=3)
kur(y, "iz")

# ---------------------------------------------------------------- nefes: önde dağınık, ağızda (0,0,0) birleşen altı çizgi
y = Yap()
for k in range(6):
    a = k / 6 * math.tau
    p0 = Vector((math.cos(a) * 1.1, 1.6, math.sin(a) * 1.1))
    pts = []
    for i in range(14):
        u = i / 13
        q = p0.lerp(Vector((0, 0.05, 0)), u ** 0.8)
        q += Vector((-math.sin(a), 0, math.cos(a))) * 0.25 * math.sin(u * math.pi)
        pts.append(q)
    serit(y, pts, lambda u: 0.05 * (1 - 0.6 * u), lambda u, p, t: (0, 1, 0), G=lambda u, v: 0.3 + 0.5 * u, B=k / 6, sirt=0.1, kesit=3)
kur(y, "cek")

# ---------------------------------------------------------------- süpürme: yassı halka + dışa ışınlar (XY düzlemi, yarıçap 1)
y = Yap()
pts = [Vector((math.cos(a), math.sin(a), 0.0)) for a in [i / 36 * math.tau for i in range(37)]]
serit(y, pts, lambda u: 0.16, lambda u, p, t: (0, 0, 1), G=0.7, B=0.5, sirt=0.15, kesit=4, r0=0.1, r1=0.1)
for k in range(12):
    a = k / 12 * math.tau + 0.13
    pts = [Vector((math.cos(a), math.sin(a), 0)) * (0.55 + 0.6 * i / 9) for i in range(10)]
    serit(y, pts, lambda u: 0.07 * (1 - 0.8 * u), lambda u, p, t: (0, 0, 1), G=lambda u, v: 0.6 * (1 - u), B=k / 12, sirt=0.1, kesit=3)
kur(y, "supurme")

disa_aktar(ID)
if "--onizle" in sys.argv:
    onizle2(ID, "fH", yerlesim={"iz": (0, -0.2, 0), "cek": (4, -1, 0), "supurme": (4, 3, 0)},
            acilar=[("capraz", (-5, 5, 3), (1.5, 0.5, 0), 7.5), ("yan", (10, 0, 0.5), (0, 0.5, 0), 6.0), ("on", (0, 8, 0.3), (0, 0, 0), 3.4)])
