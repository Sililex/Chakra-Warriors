"""Grup 1: ten (Toneri, Tenseigan), rik (Naruto Altı Yol Bilge), rsj (Hagoromo / Madara cübbesi), yot (Rōshi lav modu). Kaynak: refs/modlar, refs/rikudo
blender -b --factory-startup -P grup1.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
R = random.Random(4); u = R.uniform
# ---- ten: belden dört yana savrulan manto eteği (iki kat), çan yenler, alev saç, dik yaka
etek("ten_Hips", .06, .92, .155, .125, .34, on=.10, dal=(4, .13), yirtik=.10, arka=.20, tohum=.2)
etek("ten_Hips", .04, .52, .165, .135, .30, on=.24, dal=(6, .08), yirtik=.14, arka=.10, tohum=.7, nu=72, nv=14)
for sg, s in ((1, "Left"), (-1, "Right")): manset("ten_%sLowerArm" % s, sg, .02, .27, .052, .150, .12, tohum=.4)
# ---- rik: parlak cübbe (diz altı, önü açık), kısa yen, yakada altı kara magatama, alnın üstünde iki alev tutam, dik saç
etek("rik_Hips", .05, .74, .158, .128, .20, on=.17, dal=(5, .05), yirtik=.03, arka=.06, tohum=.5)
for sg, s in ((1, "Left"), (-1, "Right")):
    manset("rik_%sLowerArm" % s, sg, .0, .16, .054, .098, .03, tohum=.2)
def tomoe(ad, o, dn, n, r, tur=1.):   # hacimli magatama: baş + kıvrılan kuyruk; dn: aşağı yön, n: dışa yön
    o, dn, n = V(o), V(dn).normalized(), V(n).normalized(); y = dn.cross(n); N = [o - dn * r * .2, o + dn * r * .15, o + dn * r * 1.0 + y * r * .55, o + dn * r * 1.75 + y * r * .35, o + dn * r * 2.1 - y * r * .25]
    boru(ad, N, lambda s: r * (.55 + .45 * S(min(1, s * 3.2) * PI / 2)) * (1 - s) ** .55 if s < .999 else .0004, 16, 12, .45, n, tur, lambda s: 0.)
for i in range(6): a = (-1.05 + 2.1 * i / 5); tomoe("rik_UpperChest", (S(a) * .108, .085 + .020 * abs(S(a)), C(a) * .088 + .012), (S(a) * .25, -1, .20), (S(a), .3, C(a)), .0155)
# ---- arayış topu ve halkası (rik, rsj, ten): tek pürüzsüz küre; yerini oyun verir
kure("top", (0, 0, 0), 1., n=18)
# ---- rsj: yere yakın beyaz cübbe, geniş yen, kara dik yaka + göğüste magatama sırası, sırtta şakujō (halkalı asa), alında iki boynuz
etek("rsj_Hips", .07, .93, .160, .130, .17, on=.07, dal=(7, .035), yirtik=.02, arka=.10, tohum=.9, nv=24)
for sg, s in ((1, "Left"), (-1, "Right")): manset("rsj_%sLowerArm" % s, sg, -.02, .26, .060, .165, .15, tohum=.6)
izgara("rsj_UpperChest", 40, 7, lambda q, s: V((S(PI * .2 + q * 1.6 * PI) * (.098 + .034 * s ** 1.4), .075 + .115 * s * (1 - .25 * abs(C(PI * .2 + q * 1.6 * PI)) * (C(PI * .2 + q * 1.6 * PI) > 0)), C(PI * .2 + q * 1.6 * PI) * (.085 + .036 * s ** 1.4) - .012)), lambda q, s: (.1, 0., s, 1.))
for i in range(6): a = (-1.1 + 2.2 * i / 5); tomoe("rsj_UpperChest", (S(a) * .118, .055 - .030 * C(a), C(a) * .112 + .008), (S(a) * .2, -1, .1), (S(a), .2, C(a)), .0165)
for sg in (1, -1): boru("rsj_Head", [(sg * .038, .205, .082), (sg * .046, .262, .098), (sg * .054, .315, .088), (sg * .058, .352, .066)], [.0155, .0125, .0075, .0006], 16, 12, tur=0., sal=lambda s: 0.)
boru("rsj_asa", [(0, -.95, 0), (0, 0, 0), (0, .70, 0)], lambda s: .0125, 6, 12, tur=1., sal=lambda s: 0.)
for r_, y_ in ((.115, .84), (.070, .80)): boru("rsj_asa", [(r_ * S(i / 12 * 2 * PI), y_ - r_ * C(i / 12 * 2 * PI) + .02, 0) for i in range(13)], lambda s: .0105, 40, 10, tur=1., sal=lambda s: 0.)
for sg in (1, -1):
    for k in range(3): boru("rsj_asa", [(sg * (.110 + .030 * S(i / 8 * 2 * PI)), .80 - k * .035 - .030 * C(i / 8 * 2 * PI), .014 * k - .014) for i in range(9)], lambda s: .0042, 20, 8, tur=1., sal=lambda s: 0.)
# ---- yot: maymun kuyruğu (kalın, ucu kıvrık, yivli lav kabuk), dirsek / omuz lav dikenleri, alev taç
boru("yot_Hips", [(0, -.02, -.10), (.02, -.10, -.32), (.05, -.10, -.62), (.08, .10, -.92), (.10, .42, -1.08), (.09, .72, -1.02), (.07, .86, -.82), (.06, .78, -.66), (.05, .66, -.72)], [.062, .074, .078, .074, .068, .060, .050, .038, .004], 72, 18, tohum=.3, yiv=lambda a, s: .10 * noise.noise(V((C(a * 2 * PI) * 2, S(a * 2 * PI) * 2, s * 22))))
for sg, s in ((1, "Left"), (-1, "Right")):
    for i in range(4): t = i / 3; boru("yot_%sLowerArm" % s, [(sg * (.03 + .06 * i), .034, -.012), (sg * (.015 + .06 * i), .075, -.030), (sg * (-.02 + .06 * i), .115 - .012 * i, -.055)], [.026 - .003 * i, .015, .0006], 8, 9, tohum=i * .2, sal=lambda s: 0.)
    for i in range(3): boru("yot_%sUpperArm" % s, [(sg * (.0 + .055 * i), .045, -.01), (sg * (.005 + .055 * i), .100, -.030), (sg * (-.015 + .055 * i), .150 - .02 * i, -.060)], [.032 - .004 * i, .019, .0006], 8, 9, tohum=i * .3, sal=lambda s: 0.)
yaz("grup1")
