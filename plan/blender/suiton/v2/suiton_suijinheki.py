# Suiton: Suijinheki v2 (Suiton rehberi kart 002): dik yükselen, üstü geri (dışa) kıvrık koruma perdesi; yapanın çevresinde tam çember
# (oynanış her yönden gelen atışı 4 m içinde kesiyor; görünen perde de her yönü korur).
# Parçalar: sed (perde: kalın taban eteği, göğüs hizasında aralıklı dikey damarlar = görüş bandı, üstte dışa kıvrılan dudak),
#           taban (hazırlık: ince taban çizgisi, önden iki yana koşar), cukur (yutulan atışın açtığı beyaz kenarlı çukur),
#           islak dokusu (çöküşte toprakta ıslak halka).
# UV.x = yükseklik (su aşağı akar), UV.y = çevre. R = yükseklik, G = köpük (dudak, taban çalkantısı), A = çözülme (üstten).
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import basla, disa_aktar
from s001_yardim import *
import s001_yardim
import bpy
from mathutils import Vector, noise

basla(23)
R0 = 3.0
# perde kesitinin orta çizgisi (r, h) ve kalınlığı
ORTA = cr([(3.22, 0.0), (3.05, 0.5), (3.0, 1.2), (3.0, 2.2), (3.05, 2.85), (3.22, 3.3), (3.5, 3.58), (3.78, 3.5), (3.9, 3.22)], 14)
KAL = [0.42, 0.33, 0.25, 0.21, 0.19, 0.18, 0.17, 0.16, 0.15, 0.13, 0.11, 0.09, 0.07, 0.05]
UZ = [0.0]
for a, b in zip(ORTA[:-1], ORTA[1:]):
    UZ.append(UZ[-1] + (b - a).length)
TOP = UZ[-1]


def s_of(h):
    for k in range(len(ORTA) - 1):
        if ORTA[k].y <= h <= ORTA[k + 1].y:
            w = (h - ORTA[k].y) / (ORTA[k + 1].y - ORTA[k].y)
            return (UZ[k] + w * (UZ[k + 1] - UZ[k])) / TOP
    return 0.0


BANT_S = (s_of(1.05), s_of(1.8))   # göğüs hizası görüş bandı (oyunda bu UV.x aralığında damar araları kesilir)
print("BANT_S", BANT_S)

NA = 72           # çevre bölümü
DAMAR = 32        # dikey damar sayısı
y = Y2()
idx = []
for i in range(NA + 1):
    th = i / NA * math.tau
    ca, sa = math.cos(th), math.sin(th)
    row = []
    K = len(ORTA)
    # kesit halkası: iç yüz yukarı, dış yüz aşağı
    pts = []
    for k in range(K):
        t = (ORTA[min(k + 1, K - 1)] - ORTA[max(k - 1, 0)]).normalized()
        nr = Vector((t.y, -t.x))   # dışa normal (r, h düzleminde)
        pts.append((k, -1, ORTA[k] - nr * KAL[k] * 0.5))
    for k in range(K - 1, -1, -1):
        t = (ORTA[min(k + 1, K - 1)] - ORTA[max(k - 1, 0)]).normalized()
        nr = Vector((t.y, -t.x))
        pts.append((k, 1, ORTA[k] + nr * KAL[k] * 0.5))
    for (k, yz, p) in pts:
        s = UZ[k] / TOP
        h = p.y
        # damarlar: çevre boyunca oluk / sırt; dudağa doğru geriye katlanan (biraz burulan) damar
        faz = th * DAMAR + s * 1.4
        dam = 0.1 * math.sin(faz) * (0.4 + 0.6 * math.sin(min(1.0, s * 1.6) * math.pi / 2))
        r = p.x + dam + 0.04 * noise.noise(Vector((ca * 2, sa * 2, h * 1.3)))
        if s > 0.62:   # dudak: dalga tepeleri gibi taraklı, yer yer daha uzun devrilen dil
            q = (s - 0.62) / 0.38
            dal = math.sin(th * 11 + 0.7 * math.sin(th * 3)) * 0.5 + 0.5
            r += q * q * (0.12 + 0.45 * dal ** 3)
            h += 0.18 * math.sin(th * 7 + 1.0) * q - 0.35 * q * q * dal ** 3
        g = 0.0
        if s > 0.8:
            g = 0.7 + 0.2 * (s - 0.8) / 0.2          # kıvrık dudak: kesik beyaz
        elif h < 0.35:
            g = 0.62 if yz > 0 else 0.3              # tabanda çalkantı
        a = max(0.04, 1.0 - 0.9 * s)                 # üstten çözülür (çöküş)
        row.append(y.n((ca * r, sa * r, h), s, g, (i % 7) / 7.0, a, (s, i / NA)))
    idx.append(row)
m = len(idx[0])
for i in range(NA):
    for j in range(m - 1):
        y.F.append((idx[i][j], idx[i + 1][j], idx[i + 1][j + 1], idx[i][j + 1]))
y.kur("sed")

# ---------------------------------------------------------------- taban çizgisi (hazırlık): A = öne yakınlık (önce önde belirir, iki yana koşar)
tb = Y2()
ti = []
for i in range(NA + 1):
    th = i / NA * math.tau
    on = 1.0 - abs(((th - math.pi / 2 + math.pi) % math.tau) - math.pi) / math.pi   # +Y (ön) = 1, arka = 0
    row = []
    for j in range(6):
        b = j / 6 * math.tau
        rr = R0 + 0.13 * math.cos(b)
        hh = 0.05 + 0.07 * math.sin(b) + 0.03 * math.sin(th * 9)
        row.append(tb.n((math.cos(th) * rr, math.sin(th) * rr, max(0.0, hh)), 0.1, 0.75 if math.sin(b) > 0.3 else 0.2, 0.5, 0.05 + 0.95 * on, (i / NA, j / 6)))
    ti.append(row)
for i in range(NA):
    for j in range(6):
        tb.F.append((ti[i][j], ti[i + 1][j], ti[i + 1][(j + 1) % 6], ti[i][(j + 1) % 6]))
tb.kur("taban")

# ---------------------------------------------------------------- çukur: sığ çanak + beyaz kesik kenar (eksen +Z = perdenin dış normali)
ck = []
for i in range(7):
    u = i / 6
    hk = []
    for j in range(16):
        a = j / 16 * math.tau
        rr = 0.06 + 0.46 * u
        z = -0.2 * (1 - u * u) + (0.09 * math.sin(math.pi * (u - 0.75) / 0.25) if u > 0.75 else 0.0)
        hk.append(Vector((math.cos(a) * rr * (1 + 0.08 * math.sin(a * 5)), math.sin(a) * rr * (1 + 0.08 * math.sin(a * 5)), z)))
    ck.append(hk)
halkali(ck, lambda i, j, p: (i / 6, 0.85 if i >= 5 else 0.0, 0.4, 1.0 - 0.6 * i / 6), kapa_on=True, kapa_arka=False).kur("cukur")

# ---------------------------------------------------------------- ıslak halka dokusu (çöken perdenin bıraktığı halka leke)
S = 128
px = [0.0] * (S * S * 4)
for yy in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        n1 = noise.noise(Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, 1.3)))
        ic = 0.62 + 0.07 * n1; dis = 0.9 + 0.07 * noise.noise(Vector((math.cos(a) * 2.5, math.sin(a) * 2.5, 7.1)))
        i = (yy * S + xx) * 4
        if ic < r < dis:
            k = (r - ic) / (dis - ic)
            px[i:i + 4] = [0.05, 0.075, 0.1, 0.6 if 0.25 < k < 0.75 else 0.42]
        elif r < ic and noise.noise(Vector((x * 7, z * 7, 3.3))) > 0.35:
            px[i:i + 4] = [0.06, 0.08, 0.1, 0.3]
disa_aktar("suiton_suijinheki", {"islak": (S, px)})

# ================================================================ önizleme
if "--onizle" in sys.argv:
    s001_yardim.BANT["sed"] = (BANT_S[0], BANT_S[1], DAMAR)
    s001_yardim.KESIK_AD.add("sed")
    sc = bpy.context.scene
    ob = {o.name: o for o in sc.objects}
    taban = {k: [v.co.copy() for v in ob[k].data.vertices] for k in ("sed",)}
    ob["cukur"].location = (0, 3.05, 1.9)
    ob["cukur"].rotation_euler = (math.radians(-90), 0, 0)

    def sed_poz(yuk, cok):
        """oyundaki gölgelendiricinin aynısı: yükselme (h × yuk, dudak geç açılır) + çöküş (üst kenar dışa devrilip iner)"""
        me = ob["sed"].data
        for v, b in zip(me.vertices, taban["sed"]):
            h = b.z
            hn = h / 3.6
            yy = h * yuk
            r = math.hypot(b.x, b.y)
            dr = 0.0
            if cok > 0:
                yy -= cok * h * (0.55 + 0.45 * hn)
                dr = cok * 1.6 * hn * hn
            k = (r + dr) / max(r, 1e-4)
            v.co = Vector((b.x * k, b.y * k, max(-0.05, yy)))
        me.update()

    def poz(t):
        for o in sc.objects:
            if o.type == 'MESH' and o.data.materials:
                sonum_ayarla(o, 0.0)
        if t is None:
            sed_poz(1.0, 0.0)
            ob["taban"].hide_render = True
            ob["cukur"].scale = (1.6, 1.6, 1.6)
            return
        ob["cukur"].scale = (0.01, 0.01, 0.01)
        if t < 0.0:   # hazırlık: taban çizgisi önden iki yana koşar
            ob["taban"].hide_render = False
            sed_poz(0.0, 0.0)
            sonum_ayarla(ob["taban"], 1.0 + t / 0.3)
            ob["sed"].hide_render = True
            return
        ob["sed"].hide_render = False
        ob["taban"].hide_render = t > 0.2
        if t < 2.4:
            u = min(1.0, t / 0.25)
            yk = 1.0 - (1.0 - u) ** 3 + 0.06 * math.sin(min(1.0, t / 0.4) * math.pi)
            sed_poz(yk, 0.0)
        else:
            c = min(1.0, (t - 2.4) / 0.6)
            sed_poz(1.0, c * c)
            sonum_ayarla(ob["sed"], min(1.0, max(0.0, (t - 2.5) / 0.6)))

    renk = {"sed": "W", "taban": "W", "cukur": "W"}
    acilar = [("on", (0.0, 13.0, 3.0), (0, 0, 1.6), 35, None), ("yan", (13.0, 0.0, 3.0), (0, 0, 1.6), 35, None),
              ("omuz", (0.6, -5.2, 2.1), (0, 4, 1.4), 35, None), ("tepe", (0, 0, 20), (0, 0, 0), None, 10.0)]
    onizle_tam("suiton_suijinheki", renk, acilar, poz=poz,
               seridler=[("yukselis", -0.3, ((9.0, 9.0, 4.0), (0, 0, 1.6), 35, None)),
                         ("cokus", 2.4, ((9.0, 9.0, 4.0), (0, 0, 1.6), 35, None))],
               olcek=(0, 0, 0))
