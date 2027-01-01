"""Sekiz Kapı'nın enerji örgüleri. blender -b --factory-startup -P kapi_enerji.py -- [resim]
Kaynak: refs/kapi/mod (g1 = 6. kapı yeşil hat + mavi şeritler, g2 = 8. kapı yana ve yukarı açılan kızıl alev), Narutopedia Eight Gates.
Her dil kapalı, mercimek kesitli bir gövde; kökü bedende, ucu dünya yukarısına. Uzay: kemik kökenli, +Z ön, y yukarı, birim m.
Köşe: yer, kök (dilin çıktığı nokta), uv = (çevre, boy), renk = (evre, boy payı, kalınlık payı, tür)."""
import bpy, math, random, json, sys, os
from mathutils import Vector, Quaternion
KOK = "D:/Naruto 3D Game/"; R = random.Random(8)
P = {}
def dil(par, kok, yon, uz, gen, kiv=.0, siv=1.5, tur=0., nj=11, m=8, yas=.42):
    """kok: çıkış, yon: gövdeden dışa yön, uz: boy, gen: yarı en, kiv: yana dolanma"""
    kok = Vector(kok); d = Vector(yon).normalized(); up = Vector((0, 1, 0)); ev = R.random(); don = R.choice((-1, 1)); q = P.setdefault(par, dict(v=[], k=[], uv=[], c=[], i=[])); b0 = len(q["v"])
    orta = []
    for j in range(nj):
        s = j / (nj - 1); a = d.lerp(up, min(1, s * 1.6)).normalized()
        yan = d.cross(up); yan = yan.normalized() if yan.length > .05 else Vector((1, 0, 0))
        orta.append(kok + d * uz * .34 * math.sin(min(1, s * 1.25) * math.pi * .5) + up * uz * (s ** 1.35) * .94 + yan * don * kiv * uz * math.sin(s * 4.4 + ev * 6) * s)
    for j, o in enumerate(orta):
        s = j / (nj - 1); t = (orta[min(nj - 1, j + 1)] - orta[max(0, j - 1)]).normalized(); e = t.cross(d); e = e.normalized() if e.length > .05 else Vector((1, 0, 0)); n = e.cross(t).normalized()
        w = gen * (math.sin(math.pi * min(1, (s * .92 + .10)) ** .62) ** .9) * (1 - s ** siv * .25) if j < nj - 1 else .0008
        for i in range(m + 1):
            f = i / m * 2 * math.pi; q["v"].append(o + e * math.cos(f) * w + n * math.sin(f) * w * yas); q["k"].append(kok); q["uv"].append((i / m, s)); q["c"].append((ev, min(1, uz / 1.6), abs(math.sin(f)), tur))
    for j in range(nj - 1):
        for i in range(m): a = b0 + j * (m + 1) + i; q["i"] += [a, a + m + 1, a + 1, a + 1, a + m + 1, a + m + 2]
def serit(par, r0, r1, y0, y1, tur_say, gen, faz, tur=1., nj=90):   # bedeni dolanan ince chakra şeridi: üstte açılıp savrulur
    q = P.setdefault(par, dict(v=[], k=[], uv=[], c=[], i=[])); b0 = len(q["v"]); m = 6
    L = []
    for j in range(nj):
        s = j / (nj - 1); a = faz + s * tur_say * 2 * math.pi; r = r0 + (r1 - r0) * s ** 1.7 + .05 * math.sin(s * 11 + faz); L.append(Vector((math.sin(a) * r, y0 + (y1 - y0) * s + .06 * math.sin(a * 1.7), math.cos(a) * r)))
    for j, o in enumerate(L):
        s = j / (nj - 1); t = (L[min(nj - 1, j + 1)] - L[max(0, j - 1)]).normalized(); d = Vector((o.x, 0, o.z)).normalized(); e = t.cross(d).normalized(); w = gen * (math.sin(math.pi * s) ** .55) * (1 + .35 * math.sin(s * 23 + faz)) + .0008
        for i in range(m + 1): f = i / m * 2 * math.pi; q["v"].append(o + e * math.cos(f) * w + d * math.sin(f) * w * .38); q["k"].append(o); q["uv"].append((i / m, s)); q["c"].append((faz % 1, 1., abs(math.sin(f)), tur))
    for j in range(nj - 1):
        for i in range(m): a = b0 + j * (m + 1) + i; q["i"] += [a, a + m + 1, a + 1, a + 1, a + m + 1, a + m + 2]
u = lambda a, b: R.uniform(a, b)
def halka(par, n, y, ry, rx, rz, uz, gen, dis=(.6, 1.2), kiv=.05, arka=0., siv=1.5):
    for i in range(n):
        a = (i + u(-.35, .35)) / n * 2 * math.pi; x, z = math.sin(a), math.cos(a)
        if arka and z > arka: continue   # göğsün / yüzün önü açık kalır
        dil(par, (x * rx, y + u(-ry, ry), z * rz), (x, u(*dis) * .5, z), u(*uz), u(*gen), kiv, siv)
def kol(par, n, uz, gen, dis=(.0, .7), kiv=.08, siv=1.5):   # ön kol dinlenmede yana uzanır (x ekseni): kökler kolun çevresinde
    sg = 1 if "Left" in par else -1
    for i in range(n): a = (i + u(-.3, .3)) * 2.4; dil(par, (sg * u(.0, .27), math.cos(a) * .036, math.sin(a) * .036), (sg * u(-.2, .5), math.cos(a), math.sin(a)), u(*uz), u(*gen), kiv, siv)
# ---- 3-5: yalnız ince buhar telleri (aura değil): omuz, sırt, ön kol
halka("k3_UpperChest", 9, .05, .06, .15, .10, (.28, .55), (.018, .034), kiv=.16, arka=.35); halka("k3_Hips", 5, .05, .05, .13, .11, (.22, .40), (.016, .030), kiv=.16, arka=.3); halka("k3_Head", 6, .14, .03, .07, .08, (.22, .42), (.014, .026), kiv=.18, arka=.2)
for s in "Left", "Right": kol("k3_%sLowerArm" % s, 5, (.16, .30), (.012, .020), kiv=.15)
# ---- 6: bedene yapışık yeşil hat (kısa, sık) + iki mavi şerit
halka("k6_UpperChest", 17, .03, .10, .165, .115, (.30, .56), (.045, .075), arka=.55); halka("k6_Hips", 15, .0, .09, .15, .12, (.26, .48), (.045, .070), arka=.6); halka("k6_Head", 12, .10, .05, .09, .10, (.30, .52), (.036, .058), arka=.25)
for s in "Left", "Right": kol("k6_%sLowerArm" % s, 10, (.18, .32), (.026, .042)); halka("k6_%sLowerLeg" % s, 8, -.12, .14, .06, .06, (.22, .38), (.032, .052)); halka("k6_%sUpperLeg" % s, 7, -.16, .12, .085, .085, (.22, .36), (.036, .056))
serit("k6s_Hips", .42, .95, -.75, 1.35, 1.35, .030, .4); serit("k6s_Hips", .50, 1.10, -.55, 1.60, 1.10, .024, 3.5)
# ---- 7: ter buharı; geniş, yuvarlak, ağır dalgalar
halka("k7_UpperChest", 15, .03, .12, .17, .13, (.55, .95), (.085, .135), dis=(.3, .9), kiv=.09, arka=.45, siv=2.4); halka("k7_Hips", 13, .0, .10, .16, .13, (.45, .80), (.080, .125), dis=(.2, .8), kiv=.09, arka=.5, siv=2.4); halka("k7_Head", 10, .10, .05, .09, .10, (.50, .85), (.060, .095), kiv=.10, arka=.15, siv=2.4)
for s in "Left", "Right": kol("k7_%sLowerArm" % s, 9, (.32, .60), (.045, .072), kiv=.10, siv=2.4); halka("k7_%sLowerLeg" % s, 8, -.14, .14, .065, .065, (.32, .58), (.050, .080), kiv=.10, siv=2.4)
# ---- 8: kan buharı; sivri, uzun, omuzdan yana açılan büyük diller (g2) + saç
halka("k8_UpperChest", 20, .04, .12, .17, .13, (.75, 1.45), (.080, .135), dis=(.1, .9), kiv=.08, arka=.45, siv=1.2); halka("k8_Hips", 15, .0, .11, .16, .13, (.55, 1.00), (.075, .115), dis=(.0, .6), kiv=.08, arka=.55, siv=1.2); halka("k8_Head", 15, .12, .05, .085, .095, (.50, .95), (.048, .080), dis=(.8, 1.8), kiv=.07, arka=.2, siv=1.2)
for sg, s in ((1, "Left"), (-1, "Right")):
    for i in range(5): dil("k8_UpperChest", (sg * (.13 + .02 * i), .06 - .03 * i, -.03 - .02 * i), (sg * 1.5, .15 + .12 * i, -.35), u(1.05, 1.55), u(.10, .15), .06, 1.2)
    kol("k8_%sLowerArm" % s, 12, (.45, .85), (.048, .078), siv=1.2); halka("k8_%sLowerLeg" % s, 10, -.14, .15, .065, .065, (.40, .75), (.050, .080), dis=(.0, .7), kiv=.08, siv=1.2)
# ---- basınç sütunu (7 ve 8'in bitirişi, g7'deki saydam direk): ağzı dar, ucu açılan, burgulu yivli içi boş boru; +Z boyunca 1 m
q = P["basinc"] = dict(v=[], k=[], uv=[], c=[], i=[]); NJ, M_ = 28, 40
for j in range(NJ):
    s = j / (NJ - 1); r = .10 + .30 * s ** .55
    for i in range(M_ + 1):
        f = i / M_ * 2 * math.pi; yv = .5 + .5 * math.sin(f * 7 + s * 5.0); rr = r * (1 + .10 * yv * (1 - .4 * s)); q["v"].append(Vector((math.cos(f) * rr, math.sin(f) * rr, s))); q["k"].append(Vector((0, 0, s))); q["uv"].append((i / M_, s)); q["c"].append((yv, 1., 1., 2.))
for j in range(NJ - 1):
    for i in range(M_): a = j * (M_ + 1) + i; q["i"] += [a, a + M_ + 1, a + 1, a + 1, a + M_ + 1, a + M_ + 2]
D = KOK + "_tmp/mod/kapi/"
for ad, q in P.items():
    json.dump(dict(v=[round(x, 4) for p in q["v"] for x in p], k=[round(x, 4) for p in q["k"] for x in p], uv=[round(x, 4) for p in q["uv"] for x in p], c=[round(x, 3) for p in q["c"] for x in p], i=q["i"]), open(D + ad + ".json", "w"))
    me = bpy.data.meshes.new(ad); me.from_pydata([(p.x, -p.z, p.y) for p in q["v"]], [], [q["i"][k:k + 3] for k in range(0, len(q["i"]), 3)]); ob = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(ob)
    print("KAPI %-20s köşe %5d üçgen %5d" % (ad, len(q["v"]), len(q["i"]) // 3))
bpy.ops.wm.save_as_mainfile(filepath=KOK + "plan/blender/kapi/kapi_enerji.blend"); print("KAPI_OK")
