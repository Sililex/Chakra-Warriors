# Raiton: Kuropansā v2 (Raiton rehberi kart 029, palet B): keskin kürek kemikli kara panter.
# Mat koyu kapalı gövde (kısa burun, yüksek kürek kemikleri, ince bel, uzun kuyruk) + tek taraflı soğuk kenar damarları + iki göz yarığı.
# Bacaklar ve kuyruk ayrı parça (kök noktası ekleme oturur, Godot her karede koşu döngüsünü çevirir: ön patiler uzanır, arka ayaklar göğüs altına
# toplanır, kuyruk kalçayı gecikmeli izler). Temasta ön pençelerden hedefe yayılan siyah damarlar.
# Eksen: +Y burun (Godot -Z), +Z yukarı, kök zemin (Godot'ta mermi yerden 0.9 m'de; gövde -0.9 m kaydırılır).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r21_yardim import *

ID = "raiton_kuropansa"
basla(29)
rng = random.Random(29)

OMUZ = (0.2, 0.5, 0.86)    # ön bacak kökü (x yansır)
KALCA = (0.19, -0.6, 0.84)
KUYRUK = (0.0, -0.86, 0.88)

# ---------------------------------------------------------------- 1) gövde + boyun + baş (tek kapalı form)
#            y      z     w     h    üst kabarık
PRF = [(-0.92, 0.86, 0.05, 0.05, 0.0), (-0.82, 0.86, 0.17, 0.2, 0.0), (-0.62, 0.84, 0.22, 0.26, 0.03), (-0.38, 0.8, 0.2, 0.23, 0.0),
       (-0.12, 0.78, 0.18, 0.2, 0.0), (0.12, 0.8, 0.21, 0.25, 0.0), (0.34, 0.84, 0.25, 0.31, 0.04), (0.5, 0.9, 0.24, 0.3, 0.12),
       (0.64, 0.95, 0.19, 0.24, 0.06), (0.78, 1.0, 0.13, 0.16, 0.0), (0.92, 1.04, 0.15, 0.15, 0.02), (1.04, 1.04, 0.16, 0.15, 0.02),
       (1.14, 1.0, 0.12, 0.11, 0.0), (1.22, 0.96, 0.085, 0.08, 0.0), (1.27, 0.94, 0.04, 0.04, 0.0)]
hk = []
for y_, z_, w, hh, kab in PRF:
    def boz(a, kab=kab):
        s = math.sin(a)
        k = 1.0 + (kab / 0.3) * max(0.0, s) ** 3 * 1.2          # kürek kemikleri: üst kabarık
        k *= 0.9 if s < -0.4 else 1.0                            # karın düz
        return k
    hk.append(elips_halka((0, y_, z_), w, hh, M=16, bozul=boz))
gv = loft(hk, True, r_fn=lambda u, v, p: 0.3 + 0.7 * min(1.0, (p.z - 0.6) / 0.4) if p.z > 0.6 else 0.3,
          g_fn=lambda u, v, p: 1.0 if (0.15 < v < 0.35 and 0.3 < u < 0.6) else 0.0)
# kulaklar: kısa, geriye yatık sivri
for s in (-1, 1):
    gv.ekle(loft([elips_halka((0.08 * s, 0.98, 1.16), 0.05, 0.035, M=8, yon=Vector((0.2 * s, -0.5, 1))),
                  elips_halka((0.1 * s, 0.94, 1.24), 0.025, 0.018, M=8, yon=Vector((0.2 * s, -0.5, 1))),
                  elips_halka((0.11 * s, 0.9, 1.3), 0.004, 0.004, M=8, yon=Vector((0.2 * s, -0.5, 1)))], True))
gv.kur("pars_govde")

# ---------------------------------------------------------------- 2) bacaklar: kök (0,0,0), aşağı uzanır; ön düz + iri pati, arka dizli
def bacak(yol, r_fn, ad):
    from importlib import import_module
    P = import_module("k16_22_yardim").puruzsuz([Vector(p) for p in yol], 12)
    hk = []
    for i, p in enumerate(P):
        u = i / (len(P) - 1)
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        r = r_fn(u)
        hk.append(elips_halka(p, r[0], r[1], M=10, yon=t, ust=Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((0, 0, 1))))
    loft(hk, True, r_fn=lambda u, v, p: 1.0).kur(ad)

bacak([(0, 0, 0.06), (0, 0.02, -0.3), (0, -0.02, -0.62), (0, 0.06, -0.8), (0, 0.13, -0.84)],
      lambda u: (0.075 * (1 - 0.4 * u) + 0.03 * math.exp(-((u - 0.95) / 0.08) ** 2), 0.095 * (1 - 0.5 * u) + 0.02), "pars_on")
bacak([(0, 0, 0.06), (0, 0.16, -0.3), (0, -0.14, -0.55), (0, -0.06, -0.8), (0, 0.06, -0.84)],
      lambda u: (0.095 * (1 - 0.55 * u) + 0.02, 0.15 * (1 - 0.65 * u) + 0.02), "pars_arka")
# kuyruk: kalçadan geriye uzun, ucu yukarı kıvrık
from importlib import import_module
KY = import_module("k16_22_yardim").puruzsuz([Vector(p) for p in ((0, 0, 0), (0, -0.4, -0.12), (0, -0.85, -0.18), (0, -1.25, -0.05), (0, -1.5, 0.18))], 14)
hk = []
for i, p in enumerate(KY):
    u = i / (len(KY) - 1)
    t = (KY[min(i + 1, len(KY) - 1)] - KY[max(i - 1, 0)]).normalized()
    r = 0.065 * (1 - 0.7 * u) + 0.012
    hk.append(elips_halka(p, r, r, M=8, yon=t))
loft(hk, True, r_fn=lambda u, v, p: 1.0).kur("pars_kuyruk")

# ---------------------------------------------------------------- 3) kenar damarları (tek taraflı soğuk kenar): sırt, kürek, yan hatlar
dm = Y()
sirt = [Vector((0, y_, z_ + hh * (1.0 + (kab / 0.3) * 1.2) * 0.9)) for y_, z_, w, hh, kab in PRF[1:-2]]
dm.ekle(kontur := kanal(zikzak_list := sirt, 0.035, g=1.0, uc=0.4, kok=0.6, r0=0.0, r1=1.0, a_fn=lambda t: 0.9))
for s in (-1, 1):
    yan = []
    for y_, z_, w, hh, kab in PRF[1:-3]:
        a = math.radians(35)
        yan.append(Vector((s * w * math.cos(a) * 0.97, y_, z_ + hh * math.sin(a) * 0.97)))
    p2 = [yan[0]]
    for i in range(1, len(yan)):
        p2 += zikzak(yan[i - 1], yan[i], n=2, sap=0.08, rng=rng)[1:]
    dm.ekle(kanal(p2, 0.022, g=0.45, faz=0.3 + 0.2 * s, uc=0.3, r0=0.1, r1=0.9, a_fn=lambda t: 0.6))
    # kürek kemiğinden ön bacağa inen kısa damar
    q0 = Vector((s * 0.2, 0.52, 1.12)); q1 = Vector((s * 0.25, 0.56, 0.72))
    dm.ekle(kanal(zikzak(q0, q1, n=4, sap=0.12, rng=rng), 0.02, g=0.45, uc=0.3, r0=0.2, r1=0.4, a_fn=lambda t: 0.5))
dm.kur("sert_damar", True)

# ---------------------------------------------------------------- 4) göz yarıkları (açık çekirdek)
gz = Y()
for s in (-1, 1):
    c0 = Vector((0.1 * s, 1.1, 1.07))
    pts = [c0 + Vector((0.035 * s, 0.05, 0.012)), c0 + Vector((0.0, 0.0, 0.028)), c0 + Vector((-0.03 * s, -0.04, 0.0)), c0 + Vector((0.0, 0.0, -0.01))]
    i0 = len(gz.V)
    for p in pts:
        gz.n(p, 0.0, 1.0, 0.0, 1.0, (0.5, 0.5))
    gz.F += [(i0, i0 + 1, i0 + 2), (i0, i0 + 2, i0 + 3)] if s > 0 else [(i0 + 2, i0 + 1, i0), (i0 + 3, i0 + 2, i0)]
gz.kur("sert_goz", True)

# ---------------------------------------------------------------- 5) temas: ön pençelerden hedefe yayılan siyah damarlar (+Y ileri, yerden)
kk = Y()
for j in range(7):
    a = (j / 6 - 0.5) * 1.3
    p0 = Vector((0.2 * math.sin(a), 0.0, 0.9))
    p1 = Vector((math.sin(a) * 1.1, math.cos(a) * 1.4, 0.9 + rng.uniform(-0.5, 0.6)))
    pts = zikzak(p0, p1, n=6, sap=0.12, rng=rng)
    kk.ekle(kanal(pts, 0.06, g=1.0, faz=j / 7, uc=0.15, a_fn=lambda t: 0.9 - 0.6 * t))
    kk.ekle(dallar(pts, 1, 0.4, 0.06, rng=rng))
kk.kur("sert_kok", True)

disa_aktar(ID, {"yanik": doku_yanik(128, 29, cizgi=8, koyu=(0.03, 0.05, 0.1))}, seviye=1)
if "--onizle" in sys.argv:
    def ek():
        for s, ad in ((1, "pars_on"), (1, "pars_arka")):
            pass
        on = bpy.data.objects["pars_on"]; on.location = OMUZ; on.rotation_euler = (math.radians(-40), 0, 0)
        o2 = on.copy(); o2.data = on.data; bpy.context.scene.collection.objects.link(o2); o2.location = (-OMUZ[0], OMUZ[1], OMUZ[2]); o2.rotation_euler = (math.radians(25), 0, 0)
        ar = bpy.data.objects["pars_arka"]; ar.location = KALCA; ar.rotation_euler = (math.radians(30), 0, 0)
        a2 = ar.copy(); a2.data = ar.data; bpy.context.scene.collection.objects.link(a2); a2.location = (-KALCA[0], KALCA[1], KALCA[2]); a2.rotation_euler = (math.radians(-20), 0, 0)
        bpy.data.objects["pars_kuyruk"].location = KUYRUK
        bpy.data.objects["sert_kok"].location = (0, 2.4, 0)
    B3 = ("3A4170", "202344", "090B16")
    hizli_onizle(ID, "B", kati={"pars_govde": B3, "pars_on": B3, "pars_arka": B3, "pars_kuyruk": B3},
                 acilar=[("yan", (3.2, 0.3, 1.1), (0, 0.3, 0.75), 32), ("on", (1.2, 3.4, 1.3), (0, 0.4, 0.8), 32)], ek=ek)
