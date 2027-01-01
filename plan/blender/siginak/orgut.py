"""Kendi orgutunun esyalari (2026-12-25 kullanici: "yapilan her seyi gorelim"): sancak (6 amac isareti x 5 renk), muhur kazigi, zincir baklasi,
gozcu kulesi, sifa kosesi, talim yeri, erzak ambari, anma duvari. Siginagin kitiyle ayni malzeme. Isaretler bizim kendi cizimimiz.
blender -b --python orgut.py -- [bak CIKTI_KLASORU | yaz]"""
import sys, os, math; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, U)
import bpy
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['yaz']
bpy.ops.wm.read_factory_settings(use_empty=True)
import siginak as S
from siginak import *
U = os.path.dirname(os.path.abspath(__file__))   # siginak kendi yolunu ezer
RENK = {'kan': '#8e2a26', 'gece': '#26304a', 'orman': '#3f5a38', 'altin': '#b98a35', 'mor': '#54375f'}
KREM, KOYU = h('#eadfc2'), h('#241f1c')
ORG = {}
def o_(ad): return lambda f: ORG.setdefault(ad, f)


# ------------------------------------------------------------------ isaretler: birim kare (-1..1), cokgen listesi
def halka(r0, r1, a0=0., a1=math.tau, n=28): return [[(r0 * math.cos(a0 + (a1 - a0) * i / n), r0 * math.sin(a0 + (a1 - a0) * i / n)), (r1 * math.cos(a0 + (a1 - a0) * i / n), r1 * math.sin(a0 + (a1 - a0) * i / n)),
    (r1 * math.cos(a0 + (a1 - a0) * (i + 1) / n), r1 * math.sin(a0 + (a1 - a0) * (i + 1) / n)), (r0 * math.cos(a0 + (a1 - a0) * (i + 1) / n), r0 * math.sin(a0 + (a1 - a0) * (i + 1) / n))] for i in range(n)]
def don(L, a): c, s = math.cos(a), math.sin(a); return [[(x * c - y * s, x * s + y * c) for x, y in p] for p in L]
def tas(L, dx, dy, k=1.): return [[(x * k + dx, y * k + dy) for x, y in p] for p in L]
BICAK = [[(-.07, -.35), (.07, -.35), (.09, .62), (0, .92)], [(0, .92), (-.09, .62), (-.07, -.35)], [(-.26, -.42), (.26, -.42), (.2, -.33), (-.2, -.33)], [(-.06, -.88), (.06, -.88), (.05, -.42), (-.05, -.42)]]
DAMLA = [[(0, .3), (-.12, .02), (-.08, -.12), (0, -.16)], [(0, .3), (0, -.16), (.08, -.12), (.12, .02)]]
ISARET = {
    'yohei': tas(don(BICAK, .62) + don(BICAK, -.62), 0, 0, 1.18) + halka(.62, .72, .95, 2.19, 10) + halka(.62, .72, 4.09, 5.33, 10),                      # capraz iki bicak, kirik halka
    'kariudo': halka(.34, .46) + sum([don(tas(DAMLA, 0, .74, .9), math.tau * k / 9) for k in range(9)], []),          # dokuz kuyruk zerresi, zincir halkasi
    'kakurega': [[(-.92, .12), (0, .8), (0, .58), (-.8, 0)], [(0, .8), (.92, .12), (.8, 0), (0, .58)], [(-.55, .02), (-.4, .12), (-.4, -.6), (-.55, -.6)], [(.4, .12), (.55, .02), (.55, -.6), (.4, -.6)], [(-.72, -.78), (.72, -.78), (.72, -.66), (-.72, -.66)]] + tas(DAMLA, 0, -.32, 1.3),   # cati altinda ates
    'kekkei': [[(-.95, 0), (-.5, .36), (-.42, .24), (-.72, 0)], [(-.5, .36), (0, .5), (0, .36), (-.42, .24)], [(0, .5), (.5, .36), (.42, .24), (0, .36)], [(.5, .36), (.95, 0), (.72, 0), (.42, .24)]] + [[(-x, -y) for x, y in p] for p in ([(-.95, 0), (-.5, .36), (-.42, .24), (-.72, 0)], [(-.5, .36), (0, .5), (0, .36), (-.42, .24)], [(0, .5), (.5, .36), (.42, .24), (0, .36)], [(.5, .36), (.95, 0), (.72, 0), (.42, .24)])] + tas(DAMLA, 0, -.04, 1.15) + tas(DAMLA, 0, -.82, .7),   # goz + kan damlasi
    'joho': [[(-.95, .1), (-.5, -.18), (-.5, -.32), (-1., -.02)], [(-.5, -.18), (0, -.28), (0, -.42), (-.5, -.32)], [(0, -.28), (.5, -.18), (.5, -.32), (0, -.42)], [(.5, -.18), (.95, .1), (1., -.02), (.5, -.32)]] + [don([[(-.03, -.5), (.03, -.5), (.05, -.82), (-.05, -.82)]], a)[0] for a in (-.62, -.3, 0, .3, .62)] + halka(.52, .6, .35, math.pi - .35, 16),   # kapali goz, ay
    'kakumei': [[(-1., -.12), (-.16, .62), (-.16, -.12)], [(-1., -.2), (-.16, -.2), (-.16, -.34), (-.86, -.34)], [(.16, -.3), (.16, .44), (1., -.3)], [(.16, -.38), (1., -.38), (.86, -.52), (.16, -.52)]] + tas(don(BICAK, math.pi), 0, .04, 1.05),   # ikiye bolunmus makam sapkasi, arasindan inen bicak
}


def sancak(g, amac, renk):   # 4.6 m direk, one bakan (-Y) dikey bayrak; bez ruzgarda oynar (kit: alfa = salinim)
    c = h(RENK[renk]); g.boru([(0, 0, -.3), (.02, 0, 2.4), (0, 0, 4.7)], .06, TAHTAK, 8, AHSAP); g.boru([(-.12, 0, 4.42), (1.5, 0, 4.46)], .035, TAHTAK, 6, AHSAP); g.kati or g.boru([(0, 0, 4.7), (0, 0, 4.78), (0, 0, 5.05)], .07, DEMIR, 6, METAL, PARCA, .008)
    [g.kutu((.3 * math.cos(a), .3 * math.sin(a), .08), (.34, .26, .3), PARCA, kat_renk(TASLAR[i % 5], .85), None, Matrix.Rotation(a, 3, 'Z')) for i, a in enumerate((0, 1.3, 2.5, 3.8, 5.))]
    if g.kati: return
    x0, x1, zt, zb = .1, 1.42, 4.38, 1.35; bez(g, [(x0, 0, zt), (x1, 0, zt)], [(x0, 0, zb), (x1, 0, zb)], c, n=6, m=10, sark=0., alfa=(0, .55)); bez(g, [(x0, -.006, zt), (x1, -.006, zt)], [(x0, -.006, zt - .16), (x1, -.006, zt - .16)], KOYU, n=6, m=1, sark=0., alfa=(0, .03)); bez(g, [(x0, -.006, zb + .2), (x1, -.006, zb + .2)], [(x0, -.006, zb), (x1, -.006, zb)], KOYU, n=6, m=1, sark=0., alfa=(.51, .55))
    ox, oz, k = (x0 + x1) / 2, 3.05, .58
    for y, n in ((-.014, -1), (.014, 1)):
        for p in ISARET[amac]:
            q = [V((ox + x * k, y, oz + z * k)) for x, z in p]; al = [1 - .55 * (zt - v.z) / (zt - zb) for v in q]; g.yuz(q, BEZM, [(.5, .5)] * len(q), [(*KREM[:3], a) for a in al], V((0, n, 0)))
    [ip(g, (x0 + (x1 - x0) * i / 4, 0, 4.45), (x0 + (x1 - x0) * i / 4, 0, zt), 0., .014, 1) for i in range(5)]


@o_('kazik')
def _(g):   # demir uclu muhur kazigi: boynunda halka, govdesinde muhur kagitlari
    g.boru([(0, 0, -.5), (0, 0, 1.25)], .11, TAHTAK, 8, AHSAP); g.boru([(0, 0, 1.25), (0, 0, 1.5)], .13, DEMIR, 8, METAL, PARCA, .05); g.kati or [g.boru([(.12 * math.cos(a), .12 * math.sin(a), z), (.12 * math.cos(a + .8), .12 * math.sin(a + .8), z)], .03, IP, 5, BEZ) for z in (.95, 1.02, 1.09) for a in [i * .8 for i in range(8)]]
    [g.kutu((.125 * math.cos(a), .125 * math.sin(a), .55), (.13, .012, .5), PARCA, h('#e4d7b2'), BEZ, Matrix.Rotation(a + math.pi / 2, 3, 'Z')) for a in (.3, 2.4, 4.5)]; [g.kutu((.134 * math.cos(a), .134 * math.sin(a), .55 + z), (.07, .012, .04), PARCA, h('#8e2a26'), DUZ, Matrix.Rotation(a + math.pi / 2, 3, 'Z')) for a in (.3, 2.4, 4.5) for z in (-.16, -.05, .07, .17)]
    g.kati or g.boru([(.16 + .1 * math.cos(a), 0, 1.1 + .1 * math.sin(a)) for a in np.linspace(0, math.tau, 13)], .025, DEMIR, 6, METAL)


@o_('halka')
def _(g): g.boru([(.075 * math.cos(a), 0, .13 * math.sin(a) + (.05 if math.sin(a) > 0 else -.05)) for a in np.linspace(0, math.tau, 17)], .026, DEMIR, 7, METAL)   # zincir baklasi 0.31 m


@o_('kule')
def _(g):   # gozcu kulesi: dort egik direk, sepet, hasir cati, ip merdiven, haber cani
    [g.boru([(sx * 1.35, sy * 1.35, -.3), (sx * .95, sy * .95, 6.2)], .12, TAHTAK, 7, AHSAP) for sx in (-1, 1) for sy in (-1, 1)]; g.kutu((0, 0, 4.1), (2.7, 2.7, .12), PARCA, TAHTA, AHSAP)
    for z0, z1, r0, r1 in ((.4, 2.1, 1.31, 1.2), (2.1, 3.9, 1.2, 1.08)):
        for s in (-1, 1): g.boru([(-r0, s * r0, z0), (r1, s * r1, z1)], .055, TAHTAK, 5, AHSAP); g.boru([(s * r0, r0, z0), (s * r1, -r1, z1)], .055, TAHTAK, 5, AHSAP)
    for s in (-1, 1): [g.boru([(-1.25, s * 1.25, z), (1.25, s * 1.25, z)], .05, TAHTAK, 5, AHSAP) for z in (4.6, 5.05)]; [g.boru([(s * 1.25, -1.25, z), (s * 1.25, 1.25, z)], .05, TAHTAK, 5, AHSAP) for z in (4.6, 5.05) if s > 0 or z < 5]
    [g.duz(q, KAYA, h('#9a8450'), n) for q, n in (([(-1.8, -1.8, 5.95), (1.8, -1.8, 5.95), (0, 0, 7.3)], (0, -1, 1)), ([(1.8, -1.8, 5.95), (1.8, 1.8, 5.95), (0, 0, 7.3)], (1, 0, 1)), ([(1.8, 1.8, 5.95), (-1.8, 1.8, 5.95), (0, 0, 7.3)], (0, 1, 1)), ([(-1.8, 1.8, 5.95), (-1.8, -1.8, 5.95), (0, 0, 7.3)], (-1, 0, 1)))]
    if g.kati: return
    [g.boru([(-1.42 - .05, s * .3, 0), (-1.3, s * .3, 4.2)], .03, IP, 5, BEZ) for s in (-1, 1)]; [g.boru([(-1.46 + .16 * z / 4.2, -.32, z), (-1.46 + .16 * z / 4.2, .32, z)], .03, TAHTA, 5, AHSAP) for z in np.arange(.35, 4.1, .38)]
    g.boru([(0, 0, 6.3), (0, 0, 5.85)], .012, IP, 4, BEZ); g.boru([(0, 0, 5.85), (0, 0, 5.8), (0, 0, 5.52)], .05, h('#a8843c'), 9, METAL, PARCA, .15); fener_(g, 1.1, -1.1, 5.45, .18, .35)


@o_('sifa')
def _(g):   # sifa kosesi: ecza rafi, kurutulan otlar, sargi sepeti, bakir legen
    g.kutu((0, .3, 1.), (1.8, .4, 2.), PARCA, kat_renk(TAHTA, .7), AHSAP)
    for z in (.15, .62, 1.09, 1.56, 1.98): g.kutu((0, .1, z), (1.86, .52, .05), PARCA, TAHTA, AHSAP)
    if g.kati: return
    r = g.r; KAP = [h(q) for q in ('#6f8a73', '#c9b48a', '#8a5a3c', '#dcd6c4', '#54708a')]
    for z in (.64, 1.11, 1.58):
        for i in range(6): x = -.76 + i * .3; q = r.uniform(.05, .085); b = r.uniform(.13, .26); g.boru([(x, .02, z), (x, .02, z + b * .75), (x, .02, z + b)], q, r.choice(KAP), 9, DUZ, PARCA, q * .55); g.boru([(x, .02, z + b), (x, .02, z + b + .035)], q * .5, IP, 7, BEZ)
    g.boru([(-1.15, 0, 2.15), (1.15, 0, 2.2)], .03, TAHTAK, 5, AHSAP); [[g.boru([(-1. + i * .28, 0, 2.15), (-1. + i * .28 + .05 * s, -.05 * s, 1.72)], .035, [h('#6d7c42'), h('#8a7a3c'), h('#7a5a6a')][i % 3], 5, BEZ, PARCA, .06) for s in (-1, 0, 1)] for i in (0, 1, 6, 7)]
    g.boru([(1.35, -.25, 0), (1.35, -.25, .3)], .26, h('#b06a3c'), 12, METAL, PARCA, .33); g.boru([(1.35, -.25, .24), (1.35, -.25, .26)], .27, h('#6f95a3'), 12, DUZ, PARCA, None, True); g.boru([(-1.3, -.2, 0), (-1.3, -.2, .32)], .24, h('#a98a55'), 11, BEZ, PARCA, .3); [g.boru([(-1.3 + .13 * math.cos(a), -.2 + .13 * math.sin(a), .3), (-1.3 + .13 * math.cos(a), -.2 + .13 * math.sin(a), .42)], .075, h('#e6dfcd'), 8, BEZ, PARCA, None, True) for a in (0, 2.1, 4.2)]


@o_('talim')
def _(g): e.talim_kuklasi(g, -1.6, .4, .2); e.talim_kuklasi(g, 1.7, .2, -.3); silah_sehpa(g, 0., 1.6, 0.); [g.boru([(x, -1.4, -.3), (x, -1.4, b)], .14, TAHTA, 8, AHSAP) for x, b in ((-1.2, .5), (-.4, .8), (.4, 1.1), (1.2, .7))]


@o_('ambar')
def _(g):   # erzak ambari: yerden kaldirilmis, hasir catili; cuval ve fici
    [g.boru([(sx * 1.1, sy * .8, -.2), (sx * 1.1, sy * .8, .7)], .1, TAHTAK, 7, AHSAP) for sx in (-1, 1) for sy in (-1, 1)]; g.kutu((0, 0, .75), (2.6, 2., .12), PARCA, TAHTA, AHSAP); g.kutu((0, .1, 1.55), (2.3, 1.6, 1.5), PARCA, kat_renk(TAHTA, .82), AHSAP); g.kutu((0, -.73, 1.45), (.8, .06, 1.2), PARCA, h('#6a4a34'), KAPI)
    [g.duz([(-1.6, s * 1.35, 2.15), (1.6, s * 1.35, 2.15), (1.6, 0, 3.1), (-1.6, 0, 3.1)], KAYA, h('#9a8450'), (0, s, 1)) for s in (-1, 1)]; [g.duz([(s * 1.15, -.7, 2.3), (s * 1.15, .9, 2.3), (s * 1.15, .1, 3.0)], AHSAP, kat_renk(TAHTA, .7), (s, 0, 0)) for s in (-1, 1)]
    g.kati or [g.boru([(x, y, 0), (x, y, .3), (x, y, .62)], .25, h('#b8a074'), 9, BEZ, PARCA, .12) for x, y in ((1.8, -.5), (1.75, .1), (2.15, -.2))]; [e.fici(g, -1.8, -.4, 0) if hasattr(e, 'fici') else g.boru([(-1.8, -.4, 0), (-1.8, -.4, .45), (-1.8, -.4, .9)], .34, TAHTAK, 12, AHSAP)]


@o_('anma')
def _(g):   # anma duvari: egri tas, one dizili mumlar, asilan ad tahtalari (adlar oyunda)
    g.kutu((0, .1, 1.05), (2.9, .32, 2.3), PARCA, kat_renk(TASLAR[2], .8), BETON, Matrix.Rotation(-.03, 3, 'Y')); g.kutu((0, 0, .12), (3.3, .9, .26), PARCA, kat_renk(TASLAR[0], .7), BETON); g.boru([(-1.5, -.08, 2.02), (1.5, -.08, 2.06)], .04, TAHTAK, 6, AHSAP)
    if g.kati: return
    for i in range(10): x = -1.2 + (i % 5) * .6; z = 1.72 - (i // 5) * .68; g.boru([(x, -.1, z + .33), (x, -.1, z + .22)], .01, IP, 4, BEZ); g.kutu((x, -.1, z), (.34, .035, .46), PARCA, kat_renk(h('#b08d5c'), g.r.uniform(.8, 1.1)), AHSAP, Matrix.Rotation(g.r.uniform(-.05, .05), 3, 'Y'))
    [mum(g, x, -.28 + .06 * (i % 2), .25, .1 + .05 * (i % 3)) for i, x in enumerate((-1.2, -.95, -.4, .1, .5, 1.05, 1.25))]


def parca(ad, kati=False, uzak=False):
    g = Ag(sum(map(ord, ad)), False, None, 3, 2, (0, 0), kati or uzak); g.kati = kati; g.uzak = False
    if ad.startswith('sancak_'): sancak(g, *ad.split('_')[1:])
    else: ORG[ad](g)
    return bitir(g, ad)


HEPSI = list(ORG) + ['sancak_%s_%s' % (a, r) for a in ISARET for r in RENK]
if __name__ == '__main__' and ARG[0] == 'yaz':
    src = open(os.path.join(U, 'cikti.py'), encoding='utf8').read(); src = src[:src.index("yaz('sg_dis'")].replace("bpy.ops.wm.read_factory_settings(use_empty=True)\n", ''); __file__ = os.path.join(U, 'cikti.py'); exec(compile(src, 'cikti', 'exec'))
    for a in HEPSI: yaz('og_' + a, [(parca(a), 'yakin')] + ([] if a == 'halka' else [(parca(a, True), 'kaba-colonly')]))
    print('CIKTI_OK')
elif __name__ == '__main__':
    src = open(os.path.join(U, 'sahne.py'), encoding='utf8').read(); src = src[src.index('sc = bpy.context.scene'):src.index('if ic:')]; from mathutils import Vector as V; O = ARG[1]; NE = 'org'; os.makedirs(O, exist_ok=True); exec(compile(src, 'sahne', 'exec'))
    s = bpy.data.lights.new('s', 'SUN'); s.energy = 2.6; s.color = (1, .95, .86); s.angle = .05; o = bpy.data.objects.new('s', s); o.rotation_euler = (math.radians(48), 0, math.radians(-28)); sc.collection.objects.link(o)
    g = S.Ag(1); g.duz([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], S.SIVA, S.h('#7f8a55'), (0, 0, 1)); sc.collection.objects.link(S.bitir(g, 'zemin'))
    for i, a in enumerate(ISARET): koy(parca('sancak_%s_%s' % (a, list(RENK)[i % 5])), (-6.6 + i * 2.3, 0, 0))
    for a, x in (('kule', -6.), ('ambar', -1.6), ('talim', 3.), ('sifa', 7.2), ('anma', 11.2)): koy(parca(a), (x, 14, 0))
    koy(parca('kazik'), (8.4, 0, 0)); koy(parca('halka'), (9.4, 0, .6))
    cek('sancak', (-.6, -11.5, 2.6), (-.6, 0, 2.7)); cek('esya', (2.6, .8, 4.2), (2.6, 14, 2.4)); cek('kazik', (8.9, -2.6, 1.2), (8.8, 0, .7)); cek('sifa', (9., 8.6, 1.9), (9.2, 14, 1.2))
    print('SAHNE_OK')
