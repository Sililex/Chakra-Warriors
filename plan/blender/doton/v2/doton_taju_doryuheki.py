# Doton: Tajū Doryūheki v2 (Doton rehberi kart 061): derinliğe doğru yükselen üç savunma hattı. Palet S.
# Üç duvar çarpışma kutularıyla aynı ölçüde: genişlik 9 / 8 / 7, yükseklik 4.5 / 5.7 / 6.9, kalınlık 1.2 (Y ±0.6, Godot Z).
# Her duvar tortu katlarından (alttan koyu kök bandı, üstte ışık alan pah çizgileri) ve katlarda düzensiz birleşim yerli bloklardan;
# taç birkaç geniş kırıkla (en çok 0.3 m iner: üstü yürünebilir yüzeyle aynı). Etek -1.6 m'ye iner (eğimde boşluk kalmaz).
# Parçalar: tas_duvar0..2, tas_parca0..1. Çıkış: godot/data/fx_doton_taju_doryuheki.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d57_yardim import *

basla(61)


def duvar(w, h, tohum):
    random.seed(tohum)
    y = Duz()
    sinir = [-1.6, h * 0.2, h * 0.45, h * 0.72, h]
    ev = random.uniform(0, 6)

    def zf(b, x):   # tortu sınırı: eğik, geniş dalgalı (düz tuğla sırası değil)
        if b == 0:
            return -1.6
        return sinir[b] + 0.16 * math.sin(x * 0.55 + b * 1.9 + ev) + 0.07 * math.sin(x * 1.45 + b + ev) + (x / w) * 0.25 * (1 if b % 2 else -1)

    def kenar(b, x0, x1):
        n = max(1, int(abs(x1 - x0) / 1.1))
        return [(x0 + (x1 - x0) * i / n, zf(b, x0 + (x1 - x0) * i / n)) for i in range(n + 1)]

    for b in range(4):
        nblok = 2 if b == 0 else random.choice([2, 3])
        xb_ = [-w / 2] + sorted(random.uniform(-w / 2 + 1.4, w / 2 - 1.4) for _ in range(nblok - 1)) + [w / 2]
        xt_ = [xb_[0]] + [x + random.uniform(-0.35, 0.35) for x in xb_[1:-1]] + [xb_[-1]]
        for i in range(nblok):
            alt = kenar(b, xb_[i], xb_[i + 1])
            if b == 3:   # taç: birkaç geniş kırık (en çok 0.3 m)
                n = max(2, int((xt_[i + 1] - xt_[i]) / 1.3))
                ust = [(xt_[i] + (xt_[i + 1] - xt_[i]) * k / n + (random.uniform(-0.2, 0.2) if 0 < k < n else 0),
                        h - (random.choice([0.0, 0.08, 0.28, 0.15]) if 0 < k < n else random.uniform(0.0, 0.1))) for k in range(n + 1)]
            else:
                ust = kenar(b + 1, xt_[i], xt_[i + 1])
            ol = alt + list(reversed(ust))
            t = 1.2 + random.uniform(-0.04, 0.07)
            if b == 0:
                kat = [(1.0, 0.08, 0.2)]
                on = ar = (0.12, 0.2)
            else:
                kat = [(1.0, 0.62, 0.3)]
                on = ar = (0.65, 0.3)
            p = prizma(ol, t, 0.08, on, ar, kat=kat, b=(b * 3 + i) / 12.0, a_fn=lambda q: max(0.0, min(1.0, q.z / h)))
            y.ekle(p)
    return y


for k, (w, h) in enumerate([(9.0, 4.5), (8.0, 5.7), (7.0, 6.9)]):
    duvar(w, h, 610 + k).kur("tas_duvar%d" % k)

for q in range(2):
    random.seed(6150 + q)
    ol = [(math.cos(a) * random.uniform(0.16, 0.26), math.sin(a) * random.uniform(0.14, 0.22)) for a in [i / 5 * math.tau + 0.2 for i in range(5)]]
    p = prizma(ol, 0.22, 0.045, (1.0, 0.7), (0.08, 0.2), kat=[(1.0, 0.6, 0.3)])
    p.kur("tas_parca%d" % q)

disa_aktar("doton_taju_doryuheki")
if "--onizle" in sys.argv:
    # oyundaki dizilim: kullanıcıdan ileri 2.5 / 4.7 / 6.9 (Blender +Y = ileri)
    yer = {"tas_duvar0": (0, 2.5, 0), "tas_duvar1": (0, 4.7, 0), "tas_duvar2": (0, 6.9, 0), "tas_parca0": (6, 0, 0.3), "tas_parca1": (6.6, 0, 0.3)}
    onizle_d("doton_taju_doryuheki", "S", yerlesim=yer, acilar=[
        ("yan", (25, 4.7, 3.0), (0, 4.7, 3.0), 14.0),
        ("omuz", (1.5, -8, 3.2), (0, 4, 3.0), 13.0),
        ("capraz", (-14, -10, 10), (0, 4.7, 2.5), 17.0),
        ("ust", (0, 4.7, 25), (0, 4.701, 0), 14.0),
    ])
