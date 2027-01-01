# Suiton: Suika Bakusō no Jutsu (Suiton rehberi kart 021, palet W): insandan göle, gölden yukarı patlamaya dönüşüm.
# Parçalar (Blender +Y = akış yönü):
#   eri    : insan boyunda eriyen su gövdesi (ayak yayvan, diz / bel / omuz / baş boğumları); A tepeden aşağı → baş önce çözülür
#   gol    : hareketli göl — önü kabarık köpüklü dudak, arkası incelen kuyruk; A kuyruktan
#   kubbe  : hedefin altında kabaran su tümseği (halka sırtları köpüklü)
#   patla  : merkezden yükselen ters çan (dar boyun, geniş kıvrık dudak + taç dişleri); A dudaktan
#   etek   : yeniden beliren bedenin çevresinden aşağı inen su perdesi (alt kenarı dalgalı)
#   islak  : ıslak zemin izi dokusu
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s21_30_yardim import *

ID = "suiton_suika_bakuso_no_jutsu"
basla(21)


# ---- eri: eriyen gövde (dönel, boğumlu) -------------------------------------------------
def eri_fn(u, v):
    a = v * math.tau
    z = u * 1.85
    # yarıçap profili: ayakta yayvan göl kenarı, diz, bel, göğüs, boyun, baş
    prof = [(0.0, 0.62), (0.04, 0.42), (0.12, 0.22), (0.28, 0.17), (0.48, 0.2), (0.62, 0.26), (0.74, 0.24),
            (0.8, 0.1), (0.87, 0.15), (0.94, 0.13), (1.0, 0.0)]
    for k in range(len(prof) - 1):
        if prof[k][0] <= u <= prof[k + 1][0]:
            t = (u - prof[k][0]) / (prof[k + 1][0] - prof[k][0])
            t = t * t * (3 - 2 * t)
            r = prof[k][1] + (prof[k + 1][1] - prof[k][1]) * t
            break
    gen = 1.0 + 0.4 * math.exp(-((u - 0.68) / 0.08) ** 2) * math.cos(a) ** 2   # omuz eni (yumuşak)
    r *= gen * (1.0 + 0.08 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, u * 6))))
    p = Vector((math.cos(a) * r, math.sin(a) * r * 0.75, z))
    g = 0.7 if u < 0.05 else (0.62 if noise.noise(Vector((a * 2, u * 9, 1.3))) > 0.45 else 0.0)
    return p, u, g, 0.4, 1.0 - u * 0.9


eri = yuzey(eri_fn, 30, 22)
eri.kur("eri")


# ---- gol: hareketli göl -------------------------------------------------------------------
def gol_fn(u, v):
    # u = merkezden kenara (0..1), v = açı; +Y ön
    a = v * math.tau
    on = max(0.0, math.sin(a))                      # 1 = tam ön
    arka = max(0.0, -math.sin(a))
    R = 1.0 + 0.32 * on - 0.12 * arka + 0.07 * math.sin(a * 5 + 1.0)
    R *= 1.0 + 0.55 * arka ** 3                     # incelen kuyruk
    x = math.cos(a) * R * u * (1.0 - 0.35 * arka ** 2)
    y = math.sin(a) * R * u
    # yükseklik: ortası alçak sakin, önde kabarık dudak, arkada incelir; kenar yere iner
    h = 0.05 + 0.05 * (1 - u)
    h += 0.36 * on ** 1.5 * math.exp(-((u - 0.84) / 0.12) ** 2)
    h *= 1.0 - 0.7 * arka
    if u > 0.97:
        h = -0.02
    p = Vector((x, y, h))
    g = 0.72 if (on > 0.35 and 0.78 < u < 0.97) else (0.64 if (u > 0.9 and noise.noise(Vector((a * 3, 0, 2))) > 0.25) else 0.0)
    return p, u, g, 0.5, 1.0 - 0.75 * arka


gol = yuzey(gol_fn, 14, 40, kutup=False)
gol.kur("gol")


# ---- kubbe: kabaran tümsek ----------------------------------------------------------------
def kubbe_fn(u, v):
    a = v * math.tau
    r = 2.3 * u
    h = 1.25 * (1 - u * u) ** 1.4
    h += 0.07 * math.sin(u * 22) * (1 - u)          # halka sırtları
    h += 0.06 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, u * 3)))
    if u > 0.97:
        h = -0.03
    g = 0.68 if (math.sin(u * 22) > 0.8 and u > 0.25) else 0.0
    return Vector((math.cos(a) * r, math.sin(a) * r, h)), u, g, 0.5, 1.0 - 0.5 * u


kubbe = yuzey(kubbe_fn, 14, 36, kutup=False)
kubbe.kur("kubbe")


# ---- patla: ters çan ----------------------------------------------------------------------
def can_fn(u, v):
    # u: 0 taban (dar boyun) .. 1 dudak; v çevre
    a = v * math.tau
    z = 6.2 * u ** 0.9
    r = 0.9 + 0.3 * u + 2.6 * u ** 3.2
    # dudak dışa kıvrılır ve aşağı düşer
    if u > 0.86:
        k = (u - 0.86) / 0.14
        r += 0.6 * k
        z -= 0.9 * k * k
    dis = 1.0 + 0.09 * math.sin(a * 7 + u * 4) * u + 0.05 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, u * 5)))
    p = Vector((math.cos(a) * r * dis, math.sin(a) * r * dis, z))
    n = Vector((math.cos(a), math.sin(a), -0.4)).normalized()
    g = 0.75 if u > 0.93 else 0.0
    return p, n, u, g, 0.5, 1.0 - 0.85 * u


can = kalin(can_fn, 18, 44, lambda u, v: 0.22 * (1 - 0.7 * u) + 0.05, acik_v=False)
# taç dilleri: dudaktan dışarı-yukarı fırlayıp uçta aşağı kıvrılan yassı su dilleri (koni değil: geniş kök, ince yaprak)
for i in range(9):
    a0 = i / 9 * math.tau + random.uniform(-0.15, 0.15)
    gen0 = random.uniform(0.45, 0.65)
    boy = random.uniform(1.4, 2.1)

    def dil_fn(u, v, a0=a0, gen0=gen0, boy=boy):
        # u: kökten uca, v: yan (0..1)
        o = Vector((math.cos(a0), math.sin(a0), 0))
        yan = Vector((-math.sin(a0), math.cos(a0), 0))
        p = o * (3.8 + boy * 0.55 * u) + Vector((0, 0, 5.35 + boy * (0.9 * u - 0.75 * u * u)))
        w = gen0 * (1 - u) ** 0.8 * math.sin(math.pi * (0.15 + 0.85 * v)) if u < 1 else 0
        p += yan * (v - 0.5) * 2 * gen0 * (1 - u) ** 0.9
        n = (o * -0.6 + Vector((0, 0, 1))).normalized()
        return p, n, 0.85 + 0.15 * u, (0.75 if u > 0.55 else 0.0), 0.5, 0.25 - 0.2 * u
    can.ekle(kalin(dil_fn, 6, 4, lambda u, v: 0.16 * (1 - u) + 0.03))
can.kur("patla")


# ---- etek: inen su perdesi ----------------------------------------------------------------
def etek_fn(u, v):
    a = v * math.tau
    z = 2.1 * (1 - u)
    r = 0.55 + 0.18 * u + 0.05 * math.sin(a * 5 + u * 3)
    # alt kenar dalgalı sarkar
    if u > 0.8:
        z -= 0.25 * (u - 0.8) / 0.2 * (0.5 + 0.5 * math.sin(a * 6))
    n = Vector((math.cos(a), math.sin(a), 0))
    p = Vector((math.cos(a) * r, math.sin(a) * r * 0.8, z))
    g = 0.7 if u > 0.86 else 0.0
    return p, n, u, g, 0.5, 1.0 - 0.8 * u


etek = kalin(etek_fn, 12, 30, lambda u, v: 0.06, acik_v=False)
etek.kur("etek")

disa_aktar(ID, dokular={"islak": iz_dokusu(64, 2.1)})

if onizle_mi():
    onizle(ID, "W", yerlesim={"eri": (-3.2, 0, 0), "gol": (-3.2, 3.5, 0), "kubbe": (3.0, 3.5, 0), "patla": (3.0, -2.5, 0), "etek": (-3.2, -3.5, 0)},
           acilar=dort((0, 0, 2.0), 16, 15))
