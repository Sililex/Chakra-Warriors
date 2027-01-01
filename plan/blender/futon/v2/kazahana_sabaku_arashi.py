# Fūton: Sabaku Arashi v2 (Fūton rehberi kart 039, palet S): içeride hız kazandıran kum fırtınası (alan yarıçapı 14 m).
# sirt: çeper boyunca alçak toz sırtı parçası (birim çemberin 15°'lik yayı; oyunda her parça kendi zemin yüksekliğine oturur)
# perde: dış bantlar = çeperde dönen yoğun kum perdesi (birim yarıçap, 3 katlı 55° yaylar, yükseklik 0-1)
# cizgi: kullanıcının yanındaki ince hız çizgisi (1 m, +Y)
# pus: etkilenen hedefin başını saran küçük kum halkası (birim yarıçap, kesik)
# Çıkış: godot/data/fx_kazahana_sabaku_arashi.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f31_40_yardim import *

basla(39)

# ---------------------------------------------------------------- sırt (15° yay, dışa yatık alçak kama)
Q = yay_noktalari(1.0, -math.radians(8.5), math.radians(8.5), 10)
y = serit(Q, lambda u: 0.012, lambda u, i: (Vector((0, 0, 1)) * 0.6 + Vector((Q[i].x, Q[i].y, 0)).normalized() * 0.8).normalized(),
          G=lambda u, v: 0.25 * v, kalin=0.5, nrm=lambda u, i: Vector((0, 0, 1)), faz=0.2)
for j in range(len(y.R)):
    y.R[j] = 0.1
y.kur("sirt")

# ---------------------------------------------------------------- perde
y = YapA()
for k, (h, gen, uz) in enumerate(((0.14, 0.11, 0.95), (0.45, 0.085, 1.0), (0.78, 0.06, 0.8))):
    a0 = k * 0.35
    Q = yay_noktalari(1.0 - 0.03 * k, a0, a0 + uz, 18, z=h, dalga=0.03, evre=k * 0.3)
    s = serit(Q, lambda u, gen=gen: gen * (1 - 0.6 * u) + 0.006, lambda u, i, Q=Q: (Vector((0, 0, 1)) + Vector((Q[i].x, Q[i].y, 0)).normalized() * 0.25).normalized(),
              G=lambda u, v: (1 - u) * v * 0.6, A=lambda u: 1 - 0.6 * u, faz=k / 3, kalin=0.15, nrm=lambda u, i, Q=Q: Vector((Q[i].x, Q[i].y, 0)).normalized())
    y.ekle(s)
y.kur("perde")

# ---------------------------------------------------------------- hız çizgisi
n = 10
P = [Vector((0, i / (n - 1), 0)) for i in range(n)]
y = serit(P, lambda u: 0.012 * (1 - u) + 0.002, lambda u, i: Vector((0, 0, 1)), G=lambda u, v: v * 0.8)
y.kur("cizgi")

# ---------------------------------------------------------------- pus (baş çevresi kum halkası, iki tur hafif eğik)
n = 40
P = []
for i in range(n):
    u = i / (n - 1)
    a = u * math.tau * 1.6
    P.append(Vector((math.cos(a), math.sin(a), 0.12 * math.sin(a * 0.5) + 0.25 * u)))
y = serit(P, lambda u: 0.07 * (1 - 0.5 * u) + 0.01, lambda u, i: Vector((0, 0, 1)), G=lambda u, v: 0.3 * v * (1 - u),
          A=lambda u: 1 - 0.6 * u, kalin=0.2, nrm=lambda u, i: Vector((P[i].x, P[i].y, 0)).normalized())
y.kur("pus")

disa_aktar("kazahana_sabaku_arashi")
if "--onizle" in sys.argv:
    bpy.data.objects["perde"].scale = (5, 5, 3)
    bpy.data.objects["sirt"].scale = (5, 5, 5)
    onizle2("kazahana_sabaku_arashi", "fS", yerlesim={"cizgi": (0, 0, 1), "pus": (-3, -2, 1.5)}, acilar=[
        ("capraz", (-7, -9, 6), (0, 0, 1.2), 9.0), ("ust", (0, 0, 12), (0, 0, 0), 12.0)])
