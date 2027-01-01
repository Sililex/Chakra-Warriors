# Fūton: Fūjin no Ya v2 (Fūton rehberi kart 040, palet B): üç uzun delici hava oku.
# ok: ince düz gövde (iki çapraz kama düzlem, 1.6 m) + çift düzlemli sivri baş (uç +Y'de, kök 0'da)
# kuyruk: gövdenin arkasından ayrılan iki açık kuyruk şeridi (0.9 m, geriye hafif açılır)
# kanal: okun arkasında havayı sıkıştırdığı dar kanal (1 m, +Y; oyunda geçilen yol boyuna uzatılır, isabette silinmez)
# halka: her geçilen hedefte açılan küçük halka (birim yarıçap, oka dik)
# uc: hazırlıkta yayın önünde sırayla kurulan kama uç (0.25 m)
# Çıkış: godot/data/fx_kazahana_fujin_ya.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f31_40_yardim import *

basla(40)


def kama(boy, gen, y0, faz, Gk=0.6, n=12, uc_us=1.0):
    """+Y boyunca iki çapraz düzlemli ince kama (R kökten uca)"""
    out = YapA()
    for ax in (Vector((1, 0, 0)), Vector((0, 0, 1))):
        P = [Vector((0, y0 + boy * i / (n - 1), 0)) for i in range(n)]
        nr = Vector((0, 0, 1)) if ax.x else Vector((1, 0, 0))
        out.ekle(serit(P, lambda u: gen(u), lambda u, i, ax=ax: ax, G=lambda u, v: Gk * v, faz=faz, kalin=0.3, nrm=lambda u, i, nr=nr: nr))
    return out


y = kama(1.35, lambda u: 0.018 + 0.006 * u, 0.0, 0.1, 0.5)
h = kama(0.32, lambda u: 0.07 * (1 - u) ** 0.9 * min(1.0, u * 6 + 0.35) + 0.004, 1.3, 0.4, 1.0, n=9)
for k in range(len(h.R)):
    h.R[k] = 0.35 + 0.65 * h.R[k]
y.ekle(h)
for k in range(len(y.R)):
    y.R[k] = y.R[k] * 0.6
y.kur("ok")

y = YapA()
for sx in (-1, 1):
    n = 12
    P = [Vector((sx * 0.1 * (i / (n - 1)) ** 1.5, -0.9 * i / (n - 1) + 0.15, 0.04 * sx * math.sin(i / (n - 1) * 3))) for i in range(n)]
    y.ekle(serit(P, lambda u: 0.035 * (1 - u) ** 0.6 + 0.004, lambda u, i: Vector((0, 0, 1)) if sx > 0 else Vector((1, 0, 0)),
                 G=lambda u, v: 0.9 * v * (1 - u), A=lambda u: 1 - 0.6 * u, faz=0.5 + sx * 0.2))
y.kur("kuyruk")

n = 14
P = [Vector((0, i / (n - 1), 0)) for i in range(n)]
y = serit(P, lambda u: 0.05, lambda u, i: Vector((0, 0, 1)), G=lambda u, v: 0.2 * v, A=lambda u: 0.3 + 0.7 * u)
for k in range(len(y.R)):
    y.R[k] = 0.15
y.kur("kanal")

n = 34
P = [Vector((math.cos(i / (n - 1) * math.tau), 0, math.sin(i / (n - 1) * math.tau))) for i in range(n)]
y = serit(P, lambda u: 0.07, lambda u, i: (P[i] + Vector((0, -0.4, 0))).normalized(), G=lambda u, v: 0.7 * v,
          A=lambda u: 0.5 + 0.5 * abs(math.sin(u * 11)), kalin=0.3, nrm=lambda u, i: Vector((0, 1, 0)))
for k in range(len(y.R)):
    y.R[k] = 0.15
y.kur("halka")

y = kama(0.25, lambda u: 0.05 * (1 - u) + 0.004, 0.0, 0.7, 1.0, n=6)
y.kur("uc")

disa_aktar("kazahana_fujin_ya")
if "--onizle" in sys.argv:
    onizle2("kazahana_fujin_ya", "fB", yerlesim={"ok": (0, 0, 1), "kuyruk": (0, 0, 1), "kanal": (0.6, -1.2, 1), "halka": (-1.0, 0.5, 1), "uc": (0.8, 1.0, 1)}, acilar=[
        ("yan", (6, 0.3, 1.2), (0, 0.3, 1.0), 3.4), ("capraz", (-3, -3, 2.6), (0, 0.4, 1.0), 3.4)])
