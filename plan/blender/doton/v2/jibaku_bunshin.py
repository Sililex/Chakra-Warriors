# Jibaku Bunshin v2 (Doton rehberi kart 083, palet K): yer değiştirmeden sonra kalan patlayıcı kil kopyası.
# Parçalar: kabuk0-3 (kopyanın açılan kil kabuğu: kavisli, kalın, kırık kenarlı levhalar), kirinti0-1 (yer değiştirmede eski yerde dökülen
# kil kırıntısı), pat (beyaz kabaran kubbe), isin (dışa uzanan sivri beyaz ışınlar: kör edici çakma), halka (yere yatık ince dalga halkası),
# duman (geç kalan gri topak).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kil_yardim import *

basla(83)
ID = "jibaku_bunshin"

# ---------------------------------------------------------------- kabuk levhaları: küre diliminden kesik, kalınlıklı, kenarı kırık
for i in range(4):
    random.seed(100 + i)
    y = Yap()
    NU, NV = 7, 6
    a0, a1 = random.uniform(-0.6, -0.3), random.uniform(0.3, 0.6)
    b0, b1 = random.uniform(-0.5, -0.25), random.uniform(0.25, 0.5)
    Rr = 0.32 + 0.05 * i
    kal = 0.04
    katlar = []
    for kat in (0, 1):
        kk = []
        for a in range(NU):
            for b in range(NV):
                u, w = a / (NU - 1), b / (NV - 1)
                th = a0 + (a1 - a0) * u
                ph = b0 + (b1 - b0) * w
                kenar = (a in (0, NU - 1) or b in (0, NV - 1))
                rr = Rr - kat * kal + (random.uniform(-0.03, 0.02) if kenar else 0.0)
                p = Vector((math.sin(th) * math.cos(ph) * rr, math.cos(th) * math.cos(ph) * rr - Rr, math.sin(ph) * rr))
                kk.append(y.nokta(p, 1.0 if kat == 0 else 0.1, 0.95 if kenar else 0.25, 0.5, (u, w)))
        katlar.append(kk)
    for kat in (0, 1):
        k = katlar[kat]
        for a in range(NU - 1):
            for b in range(NV - 1):
                q = a * NV + b
                f = (k[q], k[q + NV], k[q + NV + 1], k[q + 1])
                y.F.append(f if kat == 0 else tuple(reversed(f)))
    # yan duvarlar (kalınlık)
    sinir = [a * NV for a in range(NU)] + [(NU - 1) * NV + b for b in range(1, NV)] + [a * NV + NV - 1 for a in range(NU - 2, -1, -1)] + [b for b in range(NV - 2, 0, -1)]
    for j in range(len(sinir)):
        p0, p1 = sinir[j], sinir[(j + 1) % len(sinir)]
        y.F.append((katlar[0][p1], katlar[0][p0], katlar[1][p0], katlar[1][p1]))
    nesne("sert_kabuk%d" % i, y.V, y.F, y.R, y.G, y.B, y.UV, A=[0.3 + 0.7 * random.random() for _ in y.V])

for i in range(2):
    kaya("sert_kirinti%d" % i, (0.06, 0.05, 0.04), n=8, tohum=120 + i, pah=0.01, duz_aci=12.0, sert_aci=30.0,
         colfn=lambda co, no, pm: (1.0, 0.85 if pm else 0.25, 0.5, 0.5 + 0.5 * noise.noise(co * 20)))

# ---------------------------------------------------------------- beyaz kubbe (zemine oturan, yukarı loblu)
patlama("pat", 1.0, loblar=13, basik=(1.15, 1.15, 0.85), tohum=33, yukari=0.7, lob_r=(0.3, 0.48), lob_d=(0.7, 1.0), azalt_oran=0.18)

# ---------------------------------------------------------------- ışınlar: 14 sivri koni, her yöne (yatayda yoğun), kökte kalın
y = Yap()
random.seed(44)
for i in range(14):
    yat = i < 9
    a = i / 9 * math.tau + random.uniform(-0.2, 0.2) if yat else random.uniform(0, math.tau)
    e = random.uniform(-0.2, 0.25) if yat else random.uniform(0.5, 1.2)
    d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
    boy = random.uniform(1.6, 2.4) if yat else random.uniform(1.0, 1.6)
    yan = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
    ust = d.cross(yan).normalized()
    m = 6
    base = len(y.V)
    for j in range(m):
        t = j / m * math.tau
        y.nokta(d * 0.3 + (yan * math.cos(t) + ust * math.sin(t)) * 0.1, 0.0, 0.2, 0.5, (0, j / m))
    tip = y.nokta(d * (0.3 + boy), 0.85, 0.2, 0.5, (1, 0.5))
    for j in range(m):
        y.F.append((base + j, base + (j + 1) % m, tip))
nesne("sert_isin", y.V, y.F, y.R, y.G, y.B, y.UV, A=[0.2 + 0.8 * (1 - r) for r in y.R])

# ---------------------------------------------------------------- yere yatık ince halka
random.seed(6)
el = []
for i in range(22):
    a = i / 22 * math.tau
    el.append(elips((math.cos(a), math.sin(a), 0), 0.1 + 0.03 * random.random(), (1.4, 1.4, 0.45), k=3.0))
mb("halka", el, res=0.05, colfn=lambda co, no: (max(0.0, min(1.0, abs(math.hypot(co.x, co.y) - 1.0) * 6.0)), 0.2, 0.5,
                                                 max(0.02, min(1.0, 0.5 + 0.5 * noise.noise(co * 3.0)))), azalt_oran=0.08)
mb("duman", [top((0, 0, 0), 0.55), top((0.4, 0.1, 0.2), 0.4), top((-0.38, -0.12, 0.25), 0.38), top((0.05, 0.2, 0.55), 0.35), top((0.1, -0.35, 0.3), 0.3)],
   res=0.09, colfn=lambda co, no: (0.8 + 0.2 * no.z, 0.2, 0.5, max(0.05, min(1.0, 0.4 + co.z * 0.6 + 0.3 * noise.noise(co * 3)))), azalt_oran=0.08)

disa_aktar(ID, {"kurum": kurum_dokusu(128, 23, koyu=0.05, ic=0.55, isin=9)})
if "--onizle" in sys.argv:
    onizle_isik(ID, renkler={"pat": "PAT", "sert_isin": "PAT", "halka": "PAT", "duman": "DUMAN"}, varsayilan="K",
                yerlesim={"sert_kabuk0": (-1.2, 0, 1.0), "sert_kabuk1": (-0.6, 0, 1.0), "sert_kabuk2": (0.0, 0, 1.0), "sert_kabuk3": (0.6, 0, 1.0),
                          "sert_kirinti0": (1.2, 0, 1.0), "sert_kirinti1": (1.4, 0, 1.0), "pat": (-3, 3, 1), "sert_isin": (3, 3, 1.5), "halka": (0, 5, 0), "duman": (0, -3, 1)},
                acilar=[("capraz", (-5, 7, 4), (0, 1.5, 0.8), 9.0), ("on", (0, 9, 1.5), (0, 0, 1.0), 4.0)])
