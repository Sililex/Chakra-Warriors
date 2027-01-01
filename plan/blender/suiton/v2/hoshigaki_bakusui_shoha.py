# Suiton: Bakusui Shōha (Hoshigaki) v2 (Suiton rehberi kart 069, palet W): ağızdan taşan su geniş bir yay çizip zemine yük bindirir;
# ilk dev halka dalganın arkasında kalıcı su seviyesi yükselir (sığ deniz); yüzen yapanın ardında uzun yarık; su altındaki hedeflerden
# yüzeye kabarcık; alan bitince kıyı geri çekilir. Nesneler: dokul (ağız → yer yayı), dalga (dışa kırılan halka, yarıçap 1),
# deniz (yarıçap 1 kutupsal ızgara; Godot'ta zemine oturtulur), tac (kıyı sıçraması), kabarcik, yarik. Çıkış: godot/data/fx_hoshigaki_bakusui_shoha.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s6170_yardim import *

basla(69)

# ---------------------------------------------------------------- 1) dökülme: ağızdan (z 1.45) öne kavis çizip yere (y 3) inen, aşağıda genişleyen kalın akış
pts = []
for i in range(14):
    u = i / 13
    pts.append(Vector((0.05 * math.sin(u * 5), 3.0 * math.sin(u * math.pi / 2) ** 0.9, 1.45 * (1 - u ** 1.7) + 0.2 * math.sin(u * math.pi))))
supur(pts, lambda u, a: (math.cos(a) * (0.12 + 0.7 * u ** 1.6) * (1 + 0.1 * math.sin(a * 3 + u * 9)), math.sin(a) * (0.12 + 0.35 * u ** 1.6)), m=10,
      renk=lambda u, a, p: (0.8 if (u > 0.85 or math.sin(a * 4 + u * 17) > 0.85) else 0.0, 1.0 - 0.4 * u), b=0.1, kapa=(True, False)).kur("dokul")

# ---------------------------------------------------------------- 2) halka dalga: kesiti dışa kıvrılan dudak (r dışa, z yukarı), yarıçap 1 çember (Godot'ta 1 → 20 m)
PR = [(-0.06, 0.0), (-0.035, 0.05), (0.0, 0.085), (0.04, 0.08), (0.065, 0.055), (0.06, 0.035), (0.035, 0.05), (0.03, 0.02), (0.045, -0.01), (0.0, -0.012)]
KP = {2: 0.5, 3: 0.85, 4: 0.9, 5: 0.9, 6: 0.6, 8: 0.85}
M = len(PR)


def kes(a):
    f = a / math.tau * M
    i = int(f) % M; t = f - int(f)
    p0, p1 = PR[i], PR[(i + 1) % M]
    return (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t), i


cem = [Vector((math.cos(b), math.sin(b), 0)) for b in [i / 36 * math.tau for i in range(37)]]
dg = supur(cem, lambda u, a: (kes(a)[0][1] * (1 + 0.25 * math.sin(u * 50)), kes(a)[0][0]), m=15, kapa=(False, False),
           nrm_fn=lambda u, p: Vector((0, 0, 1)),
           renk=lambda u, a, p: (KP.get(kes(a)[1], 0.0) if math.sin(u * 90 + kes(a)[1]) > -0.5 else 0.0, 1.0), b=0.3)
dg.kur("dalga")

# ---------------------------------------------------------------- 3) deniz: kutupsal ızgara (yarıçap 1), yumuşak kabarma; kıyıda düzensiz köpük bandı; A: kıyı önce çekilir
dn = S()
NR, NA = 12, 40
idx = []
c0 = dn.n((0, 0, 0.0), 0.0, 0.0, 0.5, 1.0, (0.5, 0.5))
for r_i in range(1, NR + 1):
    w = r_i / NR
    row = []
    for j in range(NA):
        a = j / NA * math.tau
        kenar = 1.0 + 0.06 * math.sin(a * 5 + 1) + 0.04 * math.sin(a * 11)
        r = w * kenar
        z = 0.015 * math.sin(r * 9 + a * 2) * w
        g = 0.85 if (w > 0.9 and math.sin(a * 23 + w * 9) > -0.4) else (0.65 if (w > 0.55 and math.sin(a * 7 + r * 13) > 0.93) else 0.0)
        row.append(dn.n((math.cos(a) * r, math.sin(a) * r, z), 0.0, g, 0.5, 1.0 - 0.75 * w ** 2, (0.5 + 0.5 * math.cos(a) * r, 0.5 + 0.5 * math.sin(a) * r)))
    idx.append(row)
for j in range(NA):
    dn.F.append((c0, idx[0][j], idx[0][(j + 1) % NA]))
for r_i in range(NR - 1):
    for j in range(NA):
        dn.F.append((idx[r_i][j], idx[r_i + 1][j], idx[r_i + 1][(j + 1) % NA], idx[r_i][(j + 1) % NA]))
dn.kur("deniz", sert=True)   # ızgara Godot'ta zemine göre köşe köşe oturtulur: bölünmez (yoğunluk elle)

# ---------------------------------------------------------------- 4) kıyı tacı: dik kalkıp dışa açılan beş dil (1.6 m)
tc = S()
for k in range(5):
    yp = levha(0.32, 0.02, random.uniform(1.1, 1.7), 0.08, nu=5, nv=2, kivir=0.35, sivri=0.9,
               renk=lambda u, v, p: (0.85 if u > 0.5 else 0.0, 1.0 - 0.7 * u), b=random.random())
    a = (k - 2) * 0.4
    yp.don(lambda q, a=a: Matrix.Rotation(a, 3, 'Y') @ (Matrix.Rotation(-1.3, 3, 'X') @ q))
    tc.ekle(yp)
for i in range(len(tc.V)):
    tc.R[i] = min(1.0, max(0.0, tc.V[i].z / 1.6))
tc.kur("tac")

# ---------------------------------------------------------------- 5) kabarcık öbeği: suyun altından yükselen 5 opak kabarcık (dikey dizi, farklı boy)
kb = S()
for k in range(5):
    r = random.uniform(0.05, 0.11)
    c = Vector((random.uniform(-0.12, 0.12), random.uniform(-0.12, 0.12), 0.25 * k))
    kb.ekle(donel([(0.0, r), (r * 0.7, r * 0.7), (r, 0.0), (r * 0.7, -r * 0.7), (0.0, -r)], m=8,
                  renk=lambda w, a, p: (0.0, 0.85 if (w < 0.3 and math.cos(a) > 0.3) else 0.0, 1.0), b=k / 5, kapa_ust=False).don(lambda p, c=c: p + c))
kb.kur("kabarcik")

# ---------------------------------------------------------------- 6) yarık: yüzen yapanın ardında açılan uzun kanal (iki köpüklü sırt + aralarında koyu çukur), arka = -Y
yr = S()
for sx in (-1, 1):
    pts = [Vector((sx * (0.35 + 0.9 * u ** 1.3), 0.3 - 5.0 * u, 0.1 * (1 - u))) for u in [i / 10 for i in range(11)]]
    yr.ekle(supur(pts, lambda u, a: (math.cos(a) * (0.13 * (1 - 0.6 * u)), math.sin(a) * (0.2 * (1 - 0.5 * u))), m=6, nrm_fn=lambda u, p: Vector((0, 0, 1)),
                  renk=lambda u, a, p: (0.85 if math.cos(a) > 0.2 else 0.0, 1.0 - 0.85 * u), b=0.5 + 0.2 * sx))
yr.kur("yarik")

disa_aktar("hoshigaki_bakusui_shoha", {"islak": islak_doku(128, 15.3)})
if "--onizle" in sys.argv:
    onizle_su("hoshigaki_bakusui_shoha", "sW", yerlesim={"dokul": (-3, -1, 0), "dalga": (0, 0, 0), "deniz": (2.6, 0, 0), "tac": (0, 0, 0), "kabarcik": (2.6, 0, 0.1), "yarik": (2.6, 0, 0.05)},
              acilar=[("capraz", (-5, -6, 4), (0.5, 0, 0.5), 7.0), ("ust", (0.5, -0.3, 10), (0.5, 0, 0), 7.0)])
