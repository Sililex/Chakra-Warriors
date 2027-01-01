# Fırça darbesi: eğri boyunca eni değişen, enine kavisli yüzey (tüp / küre değil). Basınca genişler, kalkarken incelir.
from v2_kit import *


def darbe(yol, en, yon, kavis=0.25, m=5, ton=0.5, evre=0.0, r_us=1.4, r0=0.0, kat=1.0):
    """yol: Vector listesi; en(u): yarı en; yon(u): enin yönü (Vector); kavis: enine bombe; R kökten uca yırtılma"""
    y = Yap(); n = len(yol); H = []
    for i in range(n):
        u = i / (n - 1)
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        w = yon(u); w = (w - t * w.dot(t)).normalized(); nr = w.cross(t).normalized(); e = en(u)
        H.append([y.nokta(yol[i] + w * e * (2 * j / m - 1) + nr * kavis * e * (1 - (2 * j / m - 1) ** 2),
                          min(1.0, r0 + (1 - r0) * u ** r_us + 0.12 * abs(2 * j / m - 1) ** 3), evre, ton + 0.18 * (j / m - 0.5), (u * kat, j / m)) for j in range(m + 1)])
    for i in range(n - 1):
        for j in range(m):
            y.F.append((H[i][j], H[i + 1][j], H[i + 1][j + 1], H[i][j + 1]))
    return y
