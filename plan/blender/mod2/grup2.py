"""Grup 2: rai (Raikage yayları), rgk (Raiga: bedeni saran fırtına halkaları), iwa (kaya zırh), hak (Kabuto: dört boynuz + belden beyaz yılan),
gyo (Kisame: yüzgeç, kuyruk), jug (Jūgo: kat kat ön kol plakası, dikenli omuz). Kaynak: refs/modlar
blender -b --factory-startup -P grup2.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
R = random.Random(11); u = R.uniform
# ---- rai: belden dolanıp arkaya kanat gibi açılan kalın akıcı yaylar; hepsi ayrı zamanda parlar (renk.r = sıra)
def yay(ad, N, r, toh, nj=40): boru(ad, N, lambda s: r * (S(PI * min(1, s * .96 + .03)) ** .55) * (.75 + .25 * S(s * 19 + toh * 9)) if .001 < s < .999 else .0004, nj, 7, 1., tur=0., sal=lambda s: s, tohum=toh)
for i in range(8):
    sg = 1 if i % 2 else -1; a0 = u(-.5, .5); h = u(-.10, .10)
    yay("rai_UpperChest", [(sg * .05, h, .16), (sg * .24, h + .05, .12), (sg * .36, h + .12, -.10), (sg * u(.42, .60), h + .16, -.28), (sg * u(.55, .85), h + u(.25, .50), -.34), (sg * u(.50, .75), h + u(.50, .72), -.40)], u(.022, .032), (i + .5) / 8)
for i in range(8):
    sg = 1 if i % 2 else -1; f0 = u(0, 6.28); y0 = u(-.65, -.10); r0 = u(.30, .42); dn = u(3.4, 5.2)
    yay("rai_Hips", [((r0 + .10 * S(t * 2.2)) * S(f0 + sg * dn * t), y0 + .22 * t + .06 * S(t * 7), (r0 + .06) * C(f0 + sg * dn * t)) for t in (0, .14, .28, .42, .56, .70, .85, 1.)], u(.020, .029), (i + .1) / 8, 54)
for sg, s in ((1, "Left"), (-1, "Right")):
    for i in range(4): f0 = u(0, 6.28); yay("rai_%sLowerArm" % s, [(sg * (-.04 + .30 * t), .085 * S(f0 + 7 * t), .085 * C(f0 + 7 * t)) for t in (0, .2, .4, .6, .8, 1.)], .014, i / 4 + .12, 26)
# ---- rgk: gövdeyi yatay kuşaklar hâlinde saran, eğik, yıldırım kırıklı halkalar
for k_, (ad, y0, r0) in enumerate((("rgk_UpperChest", .02, .27), ("rgk_UpperChest", -.16, .30), ("rgk_Hips", -.02, .33), ("rgk_Hips", -.36, .30), ("rgk_Hips", -.66, .26))):
    for j in range(2):
        N = []
        for i in range(23): a = i / 22 * 2 * PI * .93 + j * 2.6 + k_; q = r0 * (1 + .13 * (1 if i % 2 else -1) * u(.3, 1)); N.append((S(a) * q, y0 + .07 * S(a + j * 2) + .035 * (1 if (i // 2) % 2 else -1) * u(.2, 1), C(a) * q))
        yay(ad, N, .015, ((k_ * 2 + j) % 10) / 10 + .04, 110)
# ---- iwa: köşeli, düz yüzlü kaya plakaları; üst üste biner
def plaka(ad, o, n, t, w, h, d):   # o merkez, n dışa, t boy yönü
    q = par(ad); q["duz"] = 1; n = V(n).normalized(); t = V(t); t = (t - n * t.dot(n)).normalized(); y = n.cross(t); o = V(o); m = R.randint(5, 6); b = len(q["v"]); toh = u(0, 1); halka = []
    a = [(i + u(-.28, .28)) / m * 2 * PI for i in range(m)]; rr = [u(.86, 1.12) for _ in a]
    for kat, (kk, dd) in enumerate(((1., -.35), (1.03, .30), (.70, 1.))):
        for i in range(m): p = o + y * C(a[i]) * w * kk * rr[i] + t * S(a[i]) * h * kk * rr[i] + n * d * (dd + (u(-.18, .18) if kat else 0)); q["v"].append(p); q["k"].append(o); q["uv"].append((C(a[i]) * .5 + .5, S(a[i]) * .5 + .5)); q["c"].append((toh, 0, (0, .55, 1)[kat], 0))
    q["v"].append(o + n * d * u(.98, 1.2)); q["k"].append(o); q["uv"].append((.5, .5)); q["c"].append((toh, 0, 1, 0)); c = b + 3 * m
    for kat in range(2):
        for i in range(m): i2 = (i + 1) % m; p0, p1, p2, p3 = b + kat * m + i, b + kat * m + i2, b + (kat + 1) * m + i, b + (kat + 1) * m + i2; q["i"] += [p0, p2, p1, p1, p2, p3]
    for i in range(m): q["i"] += [b + 2 * m + i, c, b + 2 * m + (i + 1) % m]
def uzuv(ad, o, d, L, r0, r1, sira, adet, kal, ek=1.):   # uzvu saran plaka sıraları
    d = V(d); o = V(o); e = d.orthogonal().normalized(); g = d.cross(e)
    for i in range(sira):
        s = (i + .5) / sira; r = r0 + (r1 - r0) * s
        for j in range(adet): a = (j + .5 * (i % 2)) / adet * 2 * PI; n = e * C(a) + g * S(a); plaka(ad, o + d * L * s + n * r, n + d * .10, d, PI * r / adet * 1.22 * ek, L / sira * .66, kal * u(.8, 1.3))
for sg, s in ((1, "Left"), (-1, "Right")):
    uzuv("iwa_%sLowerArm" % s, (0, 0, 0), (sg, 0, 0), .22, .062, .054, 2, 4, .034, 1.25); uzuv("iwa_%sUpperArm" % s, (sg * .07, 0, 0), (sg, 0, 0), .16, .066, .060, 1, 4, .030, 1.2)
    for q_, n_, w_ in (((sg * .0, .075, .0), (sg * .35, 1, 0), .125), ((sg * .05, .040, .070), (sg * .5, .5, 1), .070), ((sg * .05, .040, -.070), (sg * .5, .5, -1), .070), ((sg * .075, .100, .0), (sg * 1., .9, 0), .062)): plaka("iwa_%sUpperArm" % s, q_, n_, (sg, 0, 0), w_, w_ * .85, .052)
    for q_, n_, w_ in (((sg * .055, .030, .0), (0, 1, 0), .050), ((sg * .055, -.024, .0), (0, -1, 0), .044), ((sg * .100, .0, .0), (sg, .1, 0), .046), ((sg * .05, 0, .046), (0, 0, 1), .036), ((sg * .05, 0, -.046), (0, 0, -1), .036)): plaka("iwa_%sHand" % s, q_, n_, (sg, 0, .01), w_, w_ * .9, .034)
    uzuv("iwa_%sUpperLeg" % s, (0, -.06, 0), (0, -1, 0), .28, .096, .080, 2, 4, .034, 1.2); uzuv("iwa_%sLowerLeg" % s, (0, -.05, -.008), (0, -1, 0), .28, .076, .062, 2, 4, .034, 1.2); plaka("iwa_%sLowerLeg" % s, (0, .01, .075), (0, .1, 1), (0, 1, 0), .062, .070, .040)
for y_, w_, z_, m_ in ((.060, .148, .100, 5), (-.085, .140, .104, 6)):
    for j in range(m_): a = (j + .5 * (y_ > 0)) / m_ * 2 * PI; plaka("iwa_UpperChest", (S(a) * w_, y_, C(a) * z_), (S(a) * z_, .06, C(a) * w_), (0, 1, 0), .112, .098, .044 * u(.85, 1.3))
for y_ in (.05, -.05):
    for j in range(5): a = (j + .5 * (y_ > 0)) / 5 * 2 * PI; plaka("iwa_Hips", (S(a) * .150, y_, C(a) * .118), (S(a), -.12, C(a)), (0, 1, 0), .098, .076, .038)
# ---- hak: başın arkasına yatan dört boynuz; göbekten çıkıp ayak hizasında bedeni dolanan, arkadan yükselen beyaz yılan
for sg in (1, -1):
    boru("hak_Head", [(sg * .062, .155, .020), (sg * .100, .205, -.020), (sg * .135, .255, -.075), (sg * .150, .315, -.115)], [.021, .018, .011, .0006], 18, 12, sal=lambda s: 0., tur=1., tohum=.2)
    boru("hak_Head", [(sg * .078, .105, -.020), (sg * .130, .125, -.065), (sg * .180, .140, -.120), (sg * .222, .165, -.150)], [.018, .015, .009, .0006], 18, 12, sal=lambda s: 0., tur=1., tohum=.4)
Y = [(0, .02, .06), (.02, -.02, .22), (.16, -.22, .42), (.44, -.52, .34), (.56, -.70, -.04), (.34, -.76, -.42), (-.08, -.74, -.52), (-.46, -.66, -.36), (-.58, -.46, -.10), (-.60, -.14, -.12), (-.56, .22, -.26), (-.46, .50, -.28), (-.38, .64, -.14), (-.36, .66, .04)]
boru("hak_Hips", Y, [.030, .046, .058, .066, .070, .070, .068, .064, .060, .055, .048, .042, .038, .040], 170, 20, .92, yon=(0, 1, 0), tur=0., sal=lambda s: s)
boru("hak_Hips", [(-.36, .665, .015), (-.355, .672, .07), (-.35, .668, .13), (-.345, .652, .185), (-.343, .643, .205)], [.036, .056, .058, .034, .003], 22, 18, .62, yon=(0, 1, 0), sal=lambda s: 1., tur=0.)   # baş
boru("hak_Hips", [(-.358, .630, .03), (-.352, .615, .10), (-.346, .606, .16), (-.344, .604, .185)], [.030, .040, .026, .002], 14, 14, .34, yon=(0, 1, 0), sal=lambda s: 1., tur=0.)   # alt çene
for sg in (1, -1): kure("hak_Hips", (-.350 + sg * .043, .690, .115), .0095, 1., 6)
q = P["hak_Hips"]; nk = 7 * 13 * 2
for i in range(len(q["c"]) - nk, len(q["c"])): q["c"][i] = (0, 1., 1, 1.)
# ---- gyo: sırt yüzgeci (3), ön kol yüzgeci, kalın kuyruk + dikey kuyruk yüzgeci
def yuzgec(ad, o, uc, en, kal=.13, yan=(1, 0, 0), sal=None, tur=.5): o, uc = V(o), V(uc); boru(ad, [o - (uc - o) * .12, o + (uc - o) * .35, o + (uc - o) * .72 + V((0, -.02, 0)), uc], lambda s: en * (1 - s) ** .72 + .0006, 18, 20, kal, yon=yan, tur=tur, sal=sal or (lambda s: 0.), tohum=en)
yuzgec("gyo_UpperChest", (0, .06, -.085), (0, .20, -.36), .125); yuzgec("gyo_UpperChest", (0, -.13, -.085), (0, -.10, -.24), .075); yuzgec("gyo_Hips", (0, .03, -.09), (0, .06, -.20), .055)
for sg, s in ((1, "Left"), (-1, "Right")): yuzgec("gyo_%sLowerArm" % s, (sg * .07, .012, -.030), (sg * -.06, .035, -.245), .105, .10, (0, 1, 0)); yuzgec("gyo_%sLowerLeg" % s, (0, -.18, -.045), (sg * .02, -.08, -.20), .075, .12)
K = [(0, -.02, -.06), (0, -.10, -.22), (0, -.22, -.42), (0, -.34, -.66), (0, -.38, -.92), (0, -.30, -1.16)]
boru("gyo_Hips", K, [.085, .080, .062, .044, .030, .018], 46, 18, .92, tur=0., sal=lambda s: s, tohum=.5)
yuzgec("gyo_Hips", (0, -.30, -1.13), (0, .02, -1.36), .080, .12, sal=lambda s: 1.); yuzgec("gyo_Hips", (0, -.32, -1.12), (0, -.50, -1.30), .055, .14, sal=lambda s: 1.); yuzgec("gyo_Hips", (0, -.17, -.44), (0, -.06, -.58), .050, .14, sal=lambda s: .4)
# ---- jug: ön kolda dirseğe doğru açılan üst üste beş plaka, dikenli dev omuz, pençe; sırtta iki egzoz çıkıntısı
def yaprak(ad, o, d, n, L, w, kiv, toh):   # et-kemik plaka: kökte dar, ortada geniş, sivri uç, dışbükey
    d, n = V(d).normalized(), V(n); n = (n - d * n.dot(d)).normalized(); y = d.cross(n); o = V(o)
    for yuz in (0., .016):
        izgara(ad, 12, 14, lambda q, s: o + d * L * s + y * (q - .5) * 2 * w * (S(PI * min(1, s * .86 + .14)) ** .7) + n * (kiv * s * s + yuz * (1 - s) - (q - .5) ** 2 * 1.5 * w), lambda q, s: (toh, 0., .35 + .65 * s, .5 if yuz else 0.), kok=o)
for sg, s in ((1, "Left"), (-1, "Right")):
    ad = "jug_%sLowerArm" % s; boru(ad, [(sg * -.02, 0, 0), (sg * .08, 0, 0), (sg * .18, 0, 0), (sg * .25, 0, 0)], [.062, .078, .070, .050], 14, 18, tohum=.1)
    for i in range(5):
        for a in (-1.15, -.38, .38, 1.15): n = V((0, C(a * 1.25), S(a * 1.25))); yaprak(ad, V((sg * (.24 - .042 * i), 0, 0)) + n * .058, (-sg, .16 * n.y, .16 * n.z), n, .165 + .012 * i, .062, .075, i * .19 + a)
    ad = "jug_%sUpperArm" % s; boru(ad, [(sg * -.07, .02, 0), (sg * .0, .03, 0), (sg * .09, .015, 0), (sg * .17, 0, 0)], [.03, .108, .098, .050], 16, 20, tohum=.3)
    for b_, d_, L_, r_ in (((sg * .0, .10, .01), (sg * .25, 1, -.10), .25, .052), ((sg * .07, .085, .03), (sg * .8, .9, .15), .20, .044), ((sg * .03, .06, -.08), (sg * .4, .7, -.9), .22, .046), ((sg * .10, .03, -.06), (sg * 1, .3, -.7), .15, .036)): b_, d_ = V(b_), V(d_).normalized(); boru(ad, [b_ - d_ * .03, b_ + d_ * L_ * .4, b_ + d_ * L_ * .8 + V((0, .015, 0)), b_ + d_ * L_ + V((0, .035, 0))], [r_, r_ * .72, r_ * .25, .0006], 14, 12, tohum=L_, tur=.5, sal=lambda s: 0.)
    for j in range(4): boru("jug_%sHand" % s, [(sg * .055, .006, -.036 + .024 * j), (sg * .100, .012, -.044 + .029 * j), (sg * .150, -.004, -.050 + .033 * j), (sg * .185, -.036, -.052 + .034 * j)], [.016, .015, .010, .0006], 14, 10, tohum=j * .2, tur=.5, sal=lambda s: 0.)
    boru("jug_UpperChest", [(sg * .070, -.02, -.06), (sg * .100, .03, -.15), (sg * .130, .06, -.24), (sg * .145, .07, -.29)], [.050, .062, .056, .046], 14, 16, tohum=.6, sal=lambda s: 0.)
    boru("jug_UpperChest", [(sg * .145, .07, -.292), (sg * .135, .062, -.25), (sg * .125, .055, -.20)], [.046, .036, .004], 8, 16, tohum=.6, tur=1., sal=lambda s: 0.)
yaz("grup2")
