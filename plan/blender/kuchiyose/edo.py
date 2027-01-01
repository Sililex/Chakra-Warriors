"""Edo Tensei (kanon, refs/kuchiyose_jutsu/edo): dik duran düz koyu ahşap kanoke; ön kapak ayrı (altta menteşe, öne devrilir),
kapağın üstünde kâğıt etiket. Kül-kâğıt pulları: yassı, köşeli, ince (bedenin çevresinde sarılır, sonra kırılır).
Blender: x en, +y ön (oyunda -Z), z yukarı."""
import sys, os, math
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B); sys.path.insert(0, os.path.join(B, '..', 'katon'))
import numpy as np
from kgrup2 import A, Teknik, calistir, sup, boru, kutu, renkli, birlestir
R = np.random.default_rng(3)
EN, DER, BOY = 1.0, .78, 2.3


def j_edo():
    T = Teknik('edo'); P = []
    P.append(renkli(kutu((0, -DER / 2 + .04, BOY / 2), (EN, .08, BOY)), '1C140F', '3E2C20', sik=4.))                      # arka
    for s in (-1, 1): P.append(renkli(kutu((s * (EN / 2 - .04), 0, BOY / 2), (.08, DER, BOY)), '1C140F', '3E2C20', tohum=3 + s, sik=4.))
    P.append(renkli(kutu((0, 0, BOY - .04), (EN, DER, .08)), '1C140F', '3E2C20', tohum=7)); P.append(renkli(kutu((0, 0, .04), (EN, DER, .08)), '1C140F', '3E2C20', tohum=8))
    P.append(renkli(kutu((0, -DER / 2 + .09, BOY / 2), (EN - .17, .02, BOY - .17)), '060405', '120C0A'))                    # iç karanlık
    for s in (-1, 1):                                                                                                       # yanlarda tahta derzleri
        for i in range(3): P.append(renkli(kutu((s * (EN / 2 + .001), -DER / 2 + DER * (i + 1) / 4, BOY / 2), (.012, .012, BOY - .1)), '0C0807', '1A120E'))
    T.kati('govde', [birlestir(*P)], 30)
    Q = [renkli(kutu((0, .04, BOY / 2), (EN - .02, .07, BOY - .02)), '231912', '4A3626', sik=4.)]                            # kapak (kökü altta, y=0)
    for i in range(3): Q.append(renkli(kutu((-EN / 2 + EN * (i + 1) / 4, .076, BOY / 2), (.012, .006, BOY - .1)), '0E0A08', '1C1410'))
    Q.append(renkli(kutu((0, .08, BOY - .55), (.36, .01, .62)), 'C8C0AE', 'F0EBDF'))                                       # kâğıt etiket
    for z0, z1, x in ((BOY - .32, BOY - .5, -.05), (BOY - .42, BOY - .42, .0), (BOY - .55, BOY - .78, .06), (BOY - .62, BOY - .7, -.08)):
        Q.append(renkli(boru([(x - .08, .09, z0), (x + .02, .09, (z0 + z1) / 2), (x + .07, .09, z1)], [.018, .022, .01], 5), '0A0808', '1E1A18'))
    T.kati('kapak', [birlestir(*Q)], 30)
    L = []
    for i in range(6):                                                                                                      # yassı kâğıt pul
        n = 5 + i % 3; a = np.sort(R.uniform(0, 2 * np.pi, n)); r = R.uniform(.05, .09, n)
        V = [(0, 0, 0)] + [(r[k] * math.cos(a[k]), .0, r[k] * math.sin(a[k]) * .8) for k in range(n)]
        V = np.array(V + [(x, y + .004, z) for x, y, z in V]); F = [[0, k + 1, (k + 1) % n + 1] for k in range(n)] + [[n + 1, n + 1 + (k + 1) % n + 1, n + 1 + k + 1] for k in range(n)]
        F += [[k + 1, n + 1 + k + 1, n + 1 + (k + 1) % n + 1, (k + 1) % n + 1] for k in range(n)]
        c = np.where(R.uniform(0, 1, len(V))[:, None] > .25, np.array([.86, .84, .80]), np.array([.55, .53, .50]))
        L.append((V, F, c))
    T.kati('pul', L, 60); T.bitir()


if __name__ == '__main__': calistir(globals())
