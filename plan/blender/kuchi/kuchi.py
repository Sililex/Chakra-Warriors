"""KUCHIYOSE SALONLARI (2026-12-30 kullanici: "her koye bina tasarla, duzgun yerlere yerlestir; kuchiyosesi olmayan koylere de").
Ozgun tasarim. Ortak dil: kapinin iki yaninda dikili dev tomar, kapi ustunde halkali tas pano, onde tas basamak.
Her koyun govdesi / catisi ayri; doku ve malzeme o koyun kendi kitinden (tek cizim). On yuz -Y, kapi orijinde.
Kullanim: blender -b -P kuchi.py -- <koy> cikti | <koy> resim <dosya.png>"""
import sys, os, json, re, math
U = os.path.dirname(os.path.abspath(__file__)); UB = os.path.dirname(U); KOK = 'D:/Naruto 3D Game/godot/'
A = sys.argv[sys.argv.index('--') + 1:]; KOY = A[0]
# koy: on ek, klasor, malzeme, parselin yari eni ve derinligi (eski binanin tabani), kapi x
T = dict(suna=('s2', 'suna2', 'S2_tek', 5.6, 8.), kiri=('ki', 'kiri2', 'KI_tek', 5.6, 8.), kumo=('ku', 'kumo2', 'KU_tek', 6.4, 12.4), iwa=('iw', 'iwa2', 'IW_tek', 5.5, 8.), ame=('am', 'ame2', 'AM_tek', 5.4, 9.),
         kusa=('ks', 'kusa2', 'KS_tek', 7.4, 8.5), oto=('ot', 'oto2', 'OT_tek', 8., 8.4), shimo=('sm', 'shimo2', 'SM_tek', 7., 8.4), taki=('tk', 'taki2', 'TK_tek', 6.2, 8.4), yu=('yu', 'yu2', 'YU_tek', 6., 8.4),
         tani=('tn', 'tani2', 'TN_tek', 6., 8.4), nami=('nm', 'nami2', 'NM_tek', 4.6, 8.5), uzushio=('uz', 'uzushio2', 'UZ_tek', 5.4, 8.4), tetsu=('tt', 'tetsu2', 'TT_tek', 7., 8.4),
         konoha=('k2', 'konoha2', 'K2_tek', 9.4, 14.6))
ON, DIZ, _, HW, DR = T[KOY]
import bpy
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path[:0] = [os.path.join(UB, 'suna2'), os.path.join(UB, 'ortak_ev')]
import kit
kit.TEX = os.path.join(UB, DIZ, 'tex')
if KOY == 'konoha':   # Konoha kitinde kiremit dokusu 'cati' adiyla ayni sirada
    import shutil; kit.TEX = KOK + '../_tmp/kuchi/tex_konoha'; os.makedirs(kit.TEX, exist_ok=True); [shutil.copy(os.path.join(UB, 'konoha2/tex', a + '.png'), kit.TEX + '/' + b + '.png') for a, b in (('siva', 'siva'), ('cati', 'kaya'), ('beton', 'beton'), ('parca', 'parca'))]
from ahsap import *
KAG, KAGK, MRK, BAK, KOY_AHS = h('#e9dcbd'), h('#cdbb94'), h('#8f2f28'), h('#a9793f'), h('#4a362a')


def tomar(g, x, y, z0, z1, r, bant_c, uc=BAK):   # dikili kapali parsomen: kagit rulo, ip kusak, tornali uclar
    if not g.kal(x, y, z0 + .5): return
    b = z1 - z0; e = min(.55, b * .1); n = 10 if g.uzak else 18
    g.boru([(x, y, z0), (x, y, z0 + e)], r * .62, uc, n, AHSAP, PARCA, r * .8, True); g.boru([(x, y, z0 + e), (x, y, z1 - e)], r, KAG, n, BEZ, PARCA, None, True); g.boru([(x, y, z1 - e), (x, y, z1)], r * .8, uc, n, AHSAP, PARCA, r * .5, True)
    if g.uzak: return
    for t, w in ((.5, .34), (.2, .12), (.8, .12)): g.boru([(x, y, z0 + b * t - w / 2), (x, y, z0 + b * t + w / 2)], r * 1.05, bant_c, n, BEZ, PARCA)
    g.boru([(x + r * .7, y - r * .74, z0 + e), (x + r * .72, y - r * .76, z1 - e)], .05, KAGK, 5, BEZ)   # acik kenar


def pano(g, x, y, z, r, c, c2):   # halkali tas pano: ic ice iki halka + merkeze inen alti cizgi
    if g.uzak or not g.kal(x, y, z): return
    n = 24; H = lambda q, d: [V((x + q * math.cos(2 * math.pi * i / n), y - d, z + q * math.sin(2 * math.pi * i / n))) for i in range(n + 1)]
    g.boru([(x, y + .1, z), (x, y - .16, z)], r, c, n, DUZ, PARCA, None, True); g.boru(H(r * .9, .18), r * .07, c2, 6, DUZ, PARCA); g.boru(H(r * .42, .18), r * .06, c2, 6, DUZ, PARCA)
    for i in range(6): a = math.pi / 6 + i * math.pi / 3; g.boru([(x + r * .46 * math.cos(a), y - .18, z + r * .46 * math.sin(a)), (x + r * .86 * math.cos(a), y - .18, z + r * .86 * math.sin(a))], r * .045, c2, 5, DUZ, PARCA)


def basamak(g, w=3.4, c=GRI):   # kapi onu iki alcak tas basamak (parselin onunden 1 m tasar)
    g.kutu((0, -.35, .1), (w, 1.1, .2), BETON, c); g.kutu((0, -.05, .28), (w * .8, .6, .2), BETON, kat_renk(c, 1.06))


def perde(g, z, w, b, c, y=-.02):   # kapi ustu kumas
    if g.uzak: return
    n = 4
    for i in range(n): bez(g, [V((-w / 2 + w * i / n + .03, y, z)), V((-w / 2 + w * (i + 1) / n - .03, y, z))], [V((-w / 2 + w * i / n + .03, y - .05, z - b)), V((-w / 2 + w * (i + 1) / n - .03, y - .05, z - b))], c, n=2, sark=.02, alfa=(0, .5))


def on(g, w, zp, c, c2, r=.85, z0=.4, boy=5., tr=.55, tx=2.6, ty=-.1, pc=MRK, py=.45):   # ortak on yuz: iki tomar + pano + perde + fener
    basamak(g); [tomar(g, s * tx, ty, z0 * .4, z0 * .4 + boy, tr, pc) for s in (-1, 1)]; pano(g, 0, py, zp, r, c, c2); perde(g, z0 + 2.75, 2.3, .75, pc, .3); [feneri(g, s * 1.45, .1, 2.6) for s in (-1, 1)]


# ------------------------------------------------------------------ koyler
def suna(g):   # al kubbeli genis tambur, iki yaninda inen kerpic omuz, one gerilmis golgelik
    y, r, c = 4.3, 4., ACIKK_; temel(g, daire(5.2, 26, yb=y)); don(g, 0, y, [(5.1, .3), (4.9, 1.4), (4.2, 2.4)], kat_renk(c, .92), 26, SIVA); tambur(g, y, r, .35, 5., c, 8, 3.1, True, n=26); bant(g, 0, y, 5.3, r, .5, kat_renk(c, .88), .4, 26)
    tambur(g, y, 3., 5.8, 1.7, c, 7, .5, pb=.7); bant(g, 0, y, 7.5, 3., .3, kat_renk(c, .85), .3); kubbe(g, 0, y, 7.8, 3.1, 2.3, MRK_S); tomar(g, 0, y, 9.9, 12.2, .42, KIRM); on(g, 0, 4.35, c, MRK, .75, .35, 5.4, .55, 2.5, -.5, KIRM, py=.1)


def kiri(g):   # iki kademeli yuvarlak kule, aralarinda sacak; arkada ince tomar kulesi
    y, c, k = 4.3, h('#b9b0a2'), h('#46696b'); temel(g, daire(4.3, 28, yb=y)); tambur(g, y, 4.2, .35, 4.6, c, 9, 2.4, True, n=28); don(g, 0, y, [(5.3, 4.7), (4.6, 5.2), (3.3, 5.9)], k, 28, KAYA, .9, True); tambur(g, y, 3.2, 5.7, 3.4, c, 8, 1.4, n=24)
    don(g, 0, y, [(4.4, 8.9), (3.4, 9.5), (1.5, 10.6), (.5, 11.8), (0, 12.6)], k, 24, KAYA, .9, True); tomar(g, -3.7, 6.6, 0, 9.4, .7, k); on(g, 0, 3.75, h('#8f949a'), h('#2f4a4c'), .7, .35, 4.2, .5, 2.4, -.2, h('#35566b'), py=-.05)


def kumo(g):   # yukari acilan kase, ustunde halka cati ve tepesinde yatik tomar
    y, c = 6., h('#ddd8c8'); temel(g, daire(4.4, 28, yb=y - 1.3)); y -= 1.3; tambur(g, y, 4.2, .35, 3.6, c, 9, 1.5, True, n=28); don(g, 0, y, [(4.2, 3.9), (5., 5.), (5.7, 6.6), (5.9, 7.)], h('#3f6288'), 28, BETON, .92); bant(g, 0, y, 7., 5.8, .35, h('#c0a35c'), .25, 28)
    tambur(g, y, 4.6, 7.3, 1.6, c, 12, .4, pb=.8, n=28); don(g, 0, y, [(5.9, 8.8), (4.6, 9.5), (2.2, 10.3), (0, 10.6)], h('#4f7d68'), 28, KAYA, .92, True)
    if g.kal(0, y, 10.8):
        [g.boru([(s * 1.5, y, 10.), (s * 1.5, y, 11.3)], .16, h('#c0a35c'), 8, METAL) for s in (-1, 1)]; g.boru([(-2.3, y, 11.7), (2.3, y, 11.7)], .6, KAG, 16, BEZ, PARCA, None, True); [g.boru([(s * 2.3, y, 11.7), (s * 2.7, y, 11.7)], .4, BAK, 12, AHSAP, PARCA, .25, True) for s in (-1, 1)]
    g.boru([(0, -.75, 5.2), (0, .4, 5.2)], .55, h('#2b3f58'), 16, DUZ, PARCA, None, True); on(g, 0, 5.2, h('#c9b48e'), h('#2b3f58'), .9, .35, 3.5, .5, 2.4, -.1, h('#c9992a'), py=-.85)   # levha disa acilan kaseye gomulmesin: konsol ustunde onde


def iwa(g):   # alt genis tas kutle: iki kalin payanda, kalkan duvar, uzerinde basik konik cati
    y, t, k = 4.4, h('#b3a287'), h('#9c4a3c'); temel(g, daire(4.4, 12, yb=y)); P = daire(4.3, 12, x=0, yb=y); duvar(g, P, .35, 5.2, t, girisli(P, cerceve(P, 6, .8, 1.1, 2.4, 'cam')), alt=.82, ust=.95)
    for s in (-1, 1): g.kutu((s * 3.7, 1.6, 2.2), (1.5, 2.2, 4.4), SIVA, kat_renk(t, .9)); g.kutu((s * 3.7, 1.6, 4.55), (1.8, 2.5, .35), BETON, h('#d8d2c2')); g.kutu((s * 3.7, 6.9, 2.), (1.4, 1.8, 4.), SIVA, kat_renk(t, .86))
    bant(g, 0, y, 5.2, 4.3, .5, h('#d8d2c2'), .35, 12); P = daire(3.3, 12, yb=y); duvar(g, P, 5.7, 7.8, kat_renk(t, 1.05), cerceve(P, 6, .8, .9, 6.3, 'cam')); don(g, 0, y, [(4.7, 7.6), (3.4, 8.6), (1.7, 9.8), (0, 10.6)], k, 12, KAYA, .9, True); tomar(g, 0, y, 10.2, 12.4, .45, k)
    on(g, 0, 4.1, h('#d8d2c2'), h('#5d3a2c'), .8, .35, 4.6, .55, 2.35, -.35, h('#93382a'), py=.05)


def ame(g):   # dar ve yuksek uc kademe celik kule; yuzunde dev asili tomar, tepede yagmurluk sac
    y, c, m = 4.4, h('#7f868a'), h('#565c61'); temel(g, daire(4.4, 22, yb=y)); tambur(g, y, 4.2, .35, 4.6, c, 7, 2.6, True, n=22); bant(g, 0, y, 4.95, 4.2, .4, m, .5, 22); tambur(g, y, 3.5, 5.35, 3.9, kat_renk(c, .92), 7, 1.8, n=22); bant(g, 0, y, 9.2, 3.5, .35, m, .45, 22); tambur(g, y, 2.8, 9.5, 3., c, 6, 1.1, n=20)
    don(g, 0, y, [(4., 12.2), (3.2, 12.7), (1.2, 13.3), (0, 13.5)], m, 20, KAYA, .9, True); [borulu(g, y, 4.2, a, .4, 8.6, .16) for a in (1.2, 1.55, -1.4)]; [borulu(g, y, 3.5, a, 5.5, 12., .13) for a in (2.4, -2.2)]
    tomar(g, 0, .75, 5.6, 11.6, .55, h('#6b4c93')); on(g, 0, 4.2, h('#9aa1a5'), h('#3a3048'), .7, .35, 4.2, .45, 2.3, -.1, h('#6b4c93'), py=.02)


def kusa(g):   # iki kademeli yayvan yaprak cati, uc yani sundurmali acik revak
    c, k, d = h('#d6c39c'), h('#4f7057'), h('#6b4e38'); kaide(g, -7., 7., .6, 8.2); z = katman(g, -5.4, 5.4, 1.6, 7.6, .4, 3.5, c, (4, 2, 3, 2), True, d, alt_ahsap=.9); sundurma(g, -5.4, 5.4, 1.6, 7.6, z + .1, .75, 1.5, k, (0, 1, 3))
    if not g.uzak: [g.kutu((s * p, .55, 1.75), (.24, .24, 2.8), PARCA, d, AHSAP) for s in (-1, 1) for p in (3.6, 6.4)]; [korku(g, (s * 6.5, .55), (s * 3.7, .55), .4, d, .85) for s in (-1, 1)]
    z2 = katman(g, -3.6, 3.6, 2.8, 6.4, z, 2., c, (3, 1, 3, 1), False, d, w=1., wb=.8, zp=z + .9); cati(g, -3.6, 3.6, 2.8, 6.4, z2, 2.6, 1.3, k); [tomar(g, s * 2., 4.6, z2 + 2.3, z2 + 4., .26, k) for s in (0,)]
    on(g, 0, 4.55, h('#e4d6b2'), h('#2f4a38'), .6, .4, 3.4, .42, 2.1, .2, h('#4d7a42'))


def oto(g):   # alcak uzun salon; catisindan yukselen bes tomar boru (ses borulari gibi kademeli)
    c, k, d = h('#c9c8bd'), h('#4a5058'), h('#5a4436'); kaide(g, -7.6, 7.6, .6, 8.1); z = katman(g, -7.4, 7.4, 1., 7.9, .4, 3.4, c, (4, 2, 4, 2), True, d); cati(g, -7.4, 7.4, 1., 7.9, z, 2.4, .9, k)
    for i, b in enumerate((3.2, 4.4, 5.8, 4.4, 3.2)): tomar(g, (i - 2) * 1.75, 5.2, z + .6, z + 1.2 + b, .55, h('#6a4a86'))
    katman(g, -2.3, 2.3, .5, 2.4, z - .3, 1.6, c, (), False, d); cati(g, -2.3, 2.3, .5, 2.4, z + 1.3, 1.4, .7, k, 'besik'); on(g, 0, z + .5, h('#a9a89d'), h('#3d2c50'), .62, .4, 3.2, .45, 2.3, .1, h('#6a4a86'))


def shimo(g):   # dik karli cati, iki yanda kisa kanat; onunde kardan uzun tomarlar
    c, k, d = h('#80705f'), h('#4c5058'), h('#43382f'); kaide(g, -6.8, 6.8, .6, 8.1); z = katman(g, -3.8, 3.8, .7, 8., .4, 4.2, c, (2, 2, 2, 2), True, d); cati(g, -3.8, 3.8, .7, 8., z, 5.2, 1., k, 'besik', kar=.6)
    for s in (-1, 1): a, b = sorted((s * 3.8, s * 6.6)); zz = katman(g, a, b, 2.2, 7.4, .4, 2.8, c, (1, 1, 1, 1), False, d); cati(g, a, b, 2.2, 7.4, zz, 1.9, .7, k, 'kirma', kar=.6)
    on(g, 0, z - .55, h('#aeb6c0'), h('#2b3a50'), .5, .4, 6., .5, 2.5, -.15, h('#47688c'))


def taki(g):   # su icindeki gibi kaziklar ustunde yuksek salon, genis merdiven, cevre balkon
    c, k, d = h('#a8714a'), h('#1f5a5c'), h('#b98a5e'); kaide(g, -5.9, 5.9, .6, 8.2, .3)
    z = katman(g, -4.4, 4.4, 1.6, 7.4, .3, 3.3, h('#9b9184'), (2, 1, 2, 1), True, d, m=BETON); balkon(g, -4.4, 4.4, 1.6, 7.4, z + .1, 1.2, d, (0, 1, 2, 3))
    if not g.uzak: [g.boru([(s * 5.4, yy, 0), (s * 5.4, yy, z)], .17, KOY_AHS, 8, AHSAP) for s in (-1, 1) for yy in (.7, 4.5, 8.)]
    z2 = katman(g, -4., 4., 2., 7., z, 3., c, (3, 2, 3, 2), False, d); cati(g, -4., 4., 2., 7., z2, 3.2, 1.5, k); z3 = z2 + 2.2; katman(g, -1.3, 1.3, 3.2, 5.8, z3, 1.6, c, (1, 1, 1, 1), False, d, w=.8, wb=.7, zp=z3 + .7); cati(g, -1.3, 1.3, 3.2, 5.8, z3 + 1.6, 1.5, .8, k)
    on(g, 0, z + 2.1, h('#cfc4a8'), h('#143c3e'), .6, .3, 3.1, .42, 2.2, .3, h('#2f8080'))


def yu(g):   # uc kademe kiremit kat, en ustte havalandirma feneri; yan duvarda buhar bacasi
    c, k, d = h('#dccaa8'), h('#b4583a'), h('#75563c'); kaide(g, -5.7, 5.7, .6, 8.2); z = katman(g, -5.4, 5.4, .8, 8., .4, 3.3, c, (3, 2, 3, 2), True, d, alt_ahsap=1.); sundurma(g, -4.5, 4.5, 1.7, 7.1, z + .7, .95, 1.7, k, (0, 1, 2, 3))
    z2 = katman(g, -4.4, 4.4, 1.8, 7., z, 2.9, c, (3, 2, 3, 2), False, d, zp=z + 1.2); sundurma(g, -3.4, 3.4, 2.8, 6., z2 + .6, .8, 1.7, k, (0, 1, 2, 3)); z3 = katman(g, -3.3, 3.3, 2.9, 5.9, z2, 2.2, c, (2, 1, 2, 1), False, d, w=1., wb=.8, zp=z2 + .95); cati(g, -3.3, 3.3, 2.9, 5.9, z3, 2.2, 1.1, k)
    g.kutu((4.7, 6.6, 4.4), (1., 1., 7.6), BETON, h('#a89c88')); on(g, 0, z + 1.75, h('#efe3c4'), h('#27406b'), .55, .4, 3.4, .45, 2.2, .1, h('#27406b'))


def tani(g):   # tas set ustunde ice cekilen iki kat; yanlardan sarkan uzun kumas ve cephe boyu tomar
    c, t, k, d = h('#d0bf9c'), h('#8f8676'), h('#4c7a72'), h('#6b4c36'); kaide(g, -5.8, 5.8, .6, 8.2); z = katman(g, -5.6, 5.6, .8, 8., .4, 3., t, (2, 1, 2, 1), True, None, m=BETON); doseme(g, [(-5.6, .8), (5.6, .8), (5.6, 8.), (-5.6, 8.)], z, t); korkuluk(g, [(-5.6, .8), (5.6, .8), (5.6, 8.), (-5.6, 8.)], z, t, .7, .3)
    z2 = katman(g, -4., 4., 2.2, 7.6, z, 3.1, c, (3, 2, 3, 2), False, d); cati(g, -4., 4., 2.2, 7.6, z2, 2.7, 1.2, k); [sancak(g, s * 4.7, .8, z - .1, 1., 2.3, h('#9c5e2c'), None) for s in (-1, 1)]
    on(g, 0, z + 1.6, h('#e0d2b0'), h('#26453f'), .55, .4, 6.4, .5, 2.4, .1, h('#9c5e2c'))


def nami(g):   # dar parsel: ters donmus tekne sirtli cati, onde iki direk arasi ag
    c, k, d = h('#cbb894'), h('#7a5c48'), h('#5e4636'); kaide(g, -4.3, 4.3, .6, 8.2); z = katman(g, -4.1, 4.1, .8, 8., .4, 3.7, c, (2, 2, 2, 2), True, d, alt_ahsap=1.1); n = 6 if g.uzak else 12; L = 7
    if g.kal(0, 4.4, z + 1):   # govde: enine yay, uclara dogru kalkan bas
        Q = lambda i, t: V(((4.9 - .25 * abs(t) ** 3 * 4.9) * math.cos(math.pi * i / n), 4.4 + t * 4.9, z - .15 + 3.1 * math.sin(math.pi * i / n) * (1 - .18 * t * t) + .7 * abs(t) ** 3 * math.sin(math.pi * i / n))); S = [-1 + 2 * j / L for j in range(L + 1)]
        for i in range(n):
            for a, b in zip(S, S[1:]): P = [Q(i, a), Q(i, b), Q(i + 1, b), Q(i + 1, a)]; m = sum(P, V((0, 0, 0))) / 4; g.yuz(P, PARCA, g.at(AHSAP), kat_renk(k, .85 + .2 * (i % 2)), m - V((0, m.y, z - .2)))
        for t, s in ((-1, -1), (1, 1)): g.yuz([Q(i, t * .96) for i in range(n + 1)], PARCA, [(.5, .5)] * (n + 1), kat_renk(c, .8), V((0, s, 0)))
        g.boru([Q(n / 2, t) + V((0, 0, .08)) for t in S], .16, d, 6, AHSAP); tomar(g, 0, 7.4, z + 2.6, z + 5., .3, h('#2c6f86'))
    on(g, 0, z + 1.2, h('#e0d3b4'), h('#1d4a5a'), .7, .4, 3.7, .42, 2.3, -.1, h('#2c6f86'))


def uzushio(g):   # ust uste donerek daralan bes halka kat: govdeyi saran tek burgu sacak
    y, c, k = 4.5, h('#cfc4ae'), h('#a84a3c'); temel(g, daire(4.7, 24, yb=y)); tambur(g, y, 4.5, .35, 4.4, c, 8, 2.4, True, n=24); tambur(g, y, 3.5, 4.7, 2.4, c, 7, .9, n=22); tambur(g, y, 2.4, 7., 2., c, 6, .7, n=20); n = 26 if g.uzak else 78; TUR = 3.
    f = lambda t: (2 * math.pi * TUR * t + math.pi, 5.7 - 4.1 * t, 4.4 + 5.1 * t)
    for i in range(n):   # burgu sacak
        (a, r, z), (b, q, w) = f(i / n), f((i + 1) / n); p = lambda aa, rr, zz: V((rr * math.sin(aa), y - rr * math.cos(aa), zz)); m = p((a + b) / 2, r, z)
        if not g.kal(m.x, m.y, m.z): continue
        P = [p(a, r, z), p(b, q, w), p(b, max(.2, q - 1.5), w + .75), p(a, max(.2, r - 1.5), z + .75)]; u0, u1 = a * 3 / 7.5, b * 3 / 7.5; g.yuz(P, KAYA, [(u0, 0), (u1, 0), (u1, .22), (u0, .22)], [kat_renk(k, 1.02)] * 2 + [kat_renk(k, .86)] * 2, V((0, 0, 1))); e = V((0, 0, .2)); g.yuz([P[0] - e, P[1] - e, P[1], P[0]], PARCA, g.at(BOYA, 0, 0, 1, .2), kat_renk(k, .6), m - V((0, y, m.z))); g.yuz([q_ - e for q_ in P], BETON, [(0, 0), (1, 0), (1, .2), (0, .2)], h('#5b4237'), V((0, 0, -1)))
    don(g, 0, y, [(2.9, 8.9), (1.6, 9.9), (0, 11.4)], k, 20, KAYA, .92, True); on(g, 0, 3.7, h('#dcd3bf'), h('#6d2a22'), .62, .35, 4., .5, 2.4, -.15, h('#3f6f7a'), py=-.1)


def tetsu(g):   # koyu ahsap ve tas: egimli tas etek, agir iki kat cati, karli sirt
    a, k, t, d = h('#c9c8c6'), h('#3c4250'), h('#70727a'), h('#3a3536'); P0 = [(-6.8, .5), (6.8, .5), (6.8, 8.3), (-6.8, 8.3)]; kaide(g, -6.6, 6.6, .7, 8.1, .5, t); z = katman(g, -6.2, 6.2, .9, 7.9, .5, 3.5, d, (3, 2, 3, 2), True, h('#5c5e66'), alt_ahsap=0, m=SIVA)
    for s in (-1, 1): g.kutu((s * 5.9, 1.3, 1.5), (1.5, 1.6, 3.), BETON, t); g.kutu((s * 5.9, 7.5, 1.5), (1.5, 1.6, 3.), BETON, t)
    sundurma(g, -5., 5., 1.9, 6.9, z + .8, 1., 2., k, (0, 1, 2, 3)); z2 = katman(g, -4.8, 4.8, 2.1, 6.7, z, 2.7, a, (4, 2, 4, 2), False, d, zp=z + 1.3, wb=1.); cati(g, -4.8, 4.8, 2.1, 6.7, z2, 3., 1.5, k, 'kirma', kar=.6)
    on(g, 0, z + 1.95, h('#9da0a8'), h('#7d2f2a'), .55, .5, 3.8, .5, 2.4, .1, h('#7d2f2a'))


def konoha(g):   # genis krem salon, uc kademe kirmizi kiremit; onde kemerli giris evi, kapi yanlarinda boyunca dev tomar, ustte levha
    c, k, d, t = h('#e8d9b4'), h('#b8482f'), h('#7a4a30'), h('#b9b1a0'); kaide(g, -8.9, 8.9, .8, 14.2, .5, t)
    z = katman(g, -8.2, 8.2, 2.6, 13.4, .5, 4.1, c, (6, 4, 5, 4), False, d, alt_ahsap=1.); sundurma(g, -6.4, 6.4, 4.2, 11.8, z + 1.2, 1.3, 2.5, k, (0, 1, 2, 3))
    z2 = katman(g, -6.2, 6.2, 4.3, 11.7, z, 3.9, c, (5, 3, 5, 3), False, d, zp=z + 2.); sundurma(g, -3.9, 3.9, 5.7, 10.3, z2 + 1.1, 1.1, 2.9, k, (0, 1, 2, 3))
    z3 = katman(g, -3.7, 3.7, 5.8, 10.2, z2, 3.4, c, (3, 2, 3, 2), False, d, w=1., wb=.9, zp=z2 + 1.8); cati(g, -3.7, 3.7, 5.8, 10.2, z3, 3., 1.5, k)
    z0 = katman(g, -2.8, 2.8, .9, 7.4, .5, 5., c, (), True, d); cati(g, -2.8, 2.8, .9, 7.4, z0, 2.9, .9, k, 'besik')
    for s in (-1, 1): tomar(g, s * 4.4, 1.5, .5, 8.6, .82, h('#3f6f4a')); sancak(g, s * 7.1, 2.4, 4.3, 1., 2.6, h('#b8482f'), None)
    basamak(g, 4.2, t); pano(g, 0, .85, z0 - .15, 1.05, h('#d9c79a'), h('#8f2f28')); perde(g, 3.3, 2.5, .8, h('#3f6f4a'), .8); [feneri(g, s * 1.9, .7, 2.9) for s in (-1, 1)]


ACIKK_, MRK_S = h('#dcc190'), h('#a8493c')
F = globals()[KOY]


def yap(yikik=False, tohum=0, uzak=False, kati=False):
    g = Ag(41 + len(KOY) * 7 + tohum, yikik, None if not tohum else 2.1, 11, max(HW, 5), (0, DR / 2), uzak); g.kati = kati; F(g); moloz(g); return bitir(g, 'kuchi')


if A[1] == 'resim':
    sc = bpy.context.scene; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.62, .7, .8, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .8
    s = bpy.data.lights.new('s', 'SUN'); s.energy = 2.6; o = bpy.data.objects.new('s', s); o.rotation_euler = (.85, 0, -.6); sc.collection.objects.link(o)
    for i, a in enumerate(((), (False, 0, True), (True, 0))): o = yap(*a); o.location = (i * 24, 0, 0); sc.collection.objects.link(o); print('UCGEN', KOY, a, o['ucgen'])
    g = Ag(1); g.duz([(-90, -90, -.02), (150, -90, -.02), (150, 120, -.02), (-90, 120, -.02)], BETON, h('#8f9088'), (0, 0, 1)); sc.collection.objects.link(bitir(g, 'zemin'))
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 34; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = 760; sc.render.resolution_y = 700
    t = V((0, 3.5, 5.)); c.location = V((-9.5, -19, 7.)); c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = A[2]; bpy.ops.render.render(write_still=True)
    if len(A) > 3: t = V((36, 3.5, 4.)); c.location = V((36, -40, 14.)); c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = A[3]; bpy.ops.render.render(write_still=True)
    print('RESIM_OK'); sys.exit(0)


# ------------------------------------------------------------------ oyuna cikti
D = KOK + 'assets/world_bl/' + DIZ + '/'; AD = ON + '_kuchi'; MAL = T[KOY][2]
if KOY == 'konoha': AD, D = 'konoha_contract_hall', KOK + 'assets/world_bl/konoha/'   # eski salonun yerine ayni adla: yer, kapi, plan degismez
IMP = open(KOK + 'assets/world_bl/konoha/konoha_res_block_a.glb.import', encoding='utf8').read()


def tekle(o):   # bina basina tek cizim: doku katmani UV2.x (Suna: kendi 5 malzemesi)
    if KOY == 'suna': return
    me = o.data; u = me.uv_layers.new(name='UV2'); k = []
    for p in me.polygons: k += [(min(p.material_index, 3) + .5) / 4, .5] * len(p.loop_indices)
    u.data.foreach_set('uv', k); me.uv_layers.active_index = 0; me.materials.clear(); me.materials.append(bpy.data.materials.new(MAL)); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); me.update()


def yaz(ad, L):
    for o in bpy.data.objects: o.select_set(False)
    for o, n in L:
        bpy.context.scene.collection.objects.link(o); o.name = n; o.data.name = n; o.select_set(True)
        if n.endswith('-colonly'): o.data.materials.clear()
        else: tekle(o)
    bpy.ops.export_scene.gltf(filepath=D + ad + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
    sub = ','.join('"%s": {"use_external/enabled": true,"use_external/path": "res://assets/world_bl/%s/%s.tres"}' % (m, DIZ, m) for m in (('S2_siva', 'S2_kaya', 'S2_beton', 'S2_parca', 'S2_bez') if KOY == 'suna' else (MAL,)))
    s = re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', IMP).replace('konoha/konoha_res_block_a.glb', os.path.basename(D[:-1]) + '/' + ad + '.glb').replace('ensure_tangents=true', 'ensure_tangents=false'); s = re.sub(r'_subresources=\{.*?\}(?=\n[a-z])', lambda m: '_subresources={"materials": {%s}}' % sub, s, flags=re.S)
    open(D + ad + '.glb.import', 'w', encoding='utf8', newline='\n').write(s)
    for o, n in L: bpy.data.objects.remove(o)


o = yap(); q = [v.co for v in o.data.vertices if .15 < v.co.z < 2.2]; FP = [round(min(p.x for p in q), 2), round(max(p.x for p in q), 2), round(max(p.y for p in q), 2), round(-min(p.y for p in q), 2)]; YUK = round(max(v.co.z for v in o.data.vertices), 2)
if KOY == 'konoha':   # Konoha simge yapilari tek ag; yikigi oyunun kendi enkaz sistemi kurar
    yaz(AD, [(o, 'yakin'), (yap(False, 0, True, True), 'kaba-colonly')]); json.dump([AD, FP, YUK], open(KOK + '../_tmp/kuchi/konoha.json', 'w')); print('CIKTI_OK', AD, FP, YUK); sys.exit(0)
yaz(AD, [(o, 'yakin'), (yap(False, 0, True), 'uzak'), (yap(False, 0, True, True), 'kaba-colonly')]); yaz(AD + '_yikik_0', [(yap(True, 0), 'yakin'), (yap(True, 0, True), 'uzak'), (yap(True, 0, True, True), 'kaba-colonly')])
json.dump([AD, FP, YUK], open(KOK + '../_tmp/kuchi/' + KOY + '.json', 'w')); print('CIKTI_OK', AD, FP, YUK)
