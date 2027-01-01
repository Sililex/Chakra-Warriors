"""Amegakure sokakları: yağmur altında sanayi kenti: oluklu sac dam, kafesli ampul, buharlı boru, hurda, şemsiye (hava refs/koyler/amegakure.png; eşyalar bizim)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sokak_kit import *
SAC, SACK, PAS, MOR, KOYU = h('#77828a'), h('#565f67'), h('#8a5a48'), h('#5b5570'), h('#363b43'); TAH, TAHK = h('#6d5a4c'), h('#463b35'); BET, BETK = h('#80868a'), h('#5d6368'); AMP = h('#ffd48a'); KIR, TUR = h('#8e3b40'), h('#3f7a80')


def oluklu(g, w, y0, y1, z0, z1, c, dik=True, n=None):
    """oluklu sac dam: dilim dilim inip çıkan levha, önünde damlalık; arkası z0 yüksek"""
    if dik:
        for s in (-1, 1): g.boru([(s * w / 2, y1 + .08, 0), (s * w / 2, y1 + .08, z1)], .045, SACK, 6); g.boru([(s * w / 2, y0, 0), (s * w / 2, y0, z0)], .045, SACK, 6)
    if g.uzak or g.kati: g.yuz([(-w / 2 - .12, y0, z0), (w / 2 + .12, y0, z0), (w / 2 + .12, y1, z1), (-w / 2 - .12, y1, z1)], PARCA, g.at(METAL), c, (0, -.3, 1)); return
    n = n or int(w / .13); W = w + .24; p = lambda i, y, z: (-W / 2 + W * i / n, y, z + .025 * (i % 2))
    for i in range(n):
        k = kat_renk(c if g.r.random() > .16 else PAS, g.r.uniform(.86, 1.1)); Q = [p(i, y1, z1), p(i + 1, y1, z1), p(i + 1, y0, z0), p(i, y0, z0)]; g.yuz(Q, PARCA, g.at(METAL, i / n, 0, (i + 1) / n, 1), k, (0, -.2, 1)); g.yuz([(x, y, z - .02) for x, y, z in Q[::-1]], PARCA, g.at(METAL, i / n, 0, (i + 1) / n, 1), kat_renk(k, .55), (0, .2, -1))
    g.boru([(-W / 2, y1 - .04, z1 - .02), (W / 2, y1 - .04, z1 - .05)], .045, SACK, 6); g.boru([(W / 2, y1 - .04, z1 - .05), (W / 2, y1 - .04, .25), (W / 2 + .12, y1 - .08, .08)], .04, SACK, 6) if dik else None


def ampul(g, x, y, z, r=.11, c=AMP, ip=.3):
    """kafesli ampul: ucunda sac külah, içinde yanan cam, üç çubuk kafes"""
    if g.kati: return
    i0 = len(g.f); zo = z - ip - r; g.isik.append((round(x, 2), round(zo, 2), round(-y, 2))); g.boru([(x, y, z), (x, y, zo + r)], .01, KOYU, 4); g.boru([(x, y, zo + r * .5), (x, y, zo + r * 1.5)], r * 1.9, SACK, 8, METAL, PARCA, r * .4); g.boru([(x, y, zo - r), (x, y, zo - r * .3), (x, y, zo + r * .6)], r * .8, c, 8, DUZ, ISI)
    if not g.uzak: [g.boru([(x + r * math.cos(a), y + r * math.sin(a), zo + r * .6), (x + r * math.cos(a), y + r * math.sin(a), zo - r * .8), (x, y, zo - r * 1.25)], .009, KOYU, 3) for a in (0, 1.57, 3.14, 4.71)]
    sallan(g, i0, z)


def semsiye(g, o, r, c, acik=1., eg=(0, 0), dil=8, yazi=False):
    """yağlı kâğıt şemsiye: dilimli, sap ve tellerle; eg: tepe kayması"""
    if g.kati: return
    o = V(o); t = o + V((eg[0], eg[1], r * .42)); n = dil
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; f = lambda q, k, z: o + V((math.cos(q) * r * k, math.sin(q) * r * k, z)) + V((eg[0], eg[1], 0)) * (1 - k); m0, m1 = f(a, .55, r * .27), f(b, .55, r * .27); e0, e1 = f(a, 1, 0), f(b, 1, 0); k = kat_renk(c, .92 if i % 2 else 1.08)
        g.yuz([m0, m1, t], PARCA, g.at(BEZ, .1, .1, .4, .4)[:3], k, (math.cos((a + b) / 2) * .5, math.sin((a + b) / 2) * .5, 1)); g.yuz([e0, e1, m1, m0], PARCA, g.at(BEZ, .1, .1, .4, .4), k, (math.cos((a + b) / 2), math.sin((a + b) / 2), 1)); g.yuz([m0, m1, e1, e0], PARCA, g.at(BEZ, .1, .1, .4, .4), kat_renk(k, .5), (0, 0, -1))
    g.boru([t + V((0, 0, .06)), o + V((-eg[0], -eg[1], -r * .75))], .016, TAHK, 5, AHSAP)


@parca('am_corba', 'tezgah', [(-.2, .22, 0, 'pisir')], True)
def _(g):      # sac damlı erişteci: buharlı kazan, soba borusu, kırmızı perde
    oluklu(g, 2.8, -.08, -2.0, 2.75, 2.3, SAC); tezgah(g, 2.5, .5, 1.0, -1.4, SACK, KIR); g.kutu((0, -.55, .45), (2.2, .6, .9), PARCA, SACK, METAL)
    for x, r in ((-.6, .3), (.2, .26)): g.boru([(x, -.55, .9), (x, -.55, 1.18)], r, SAC, 14, METAL, PARCA, r * 1.06); g.silindir(x, -.55, 1.13, 1.15, r * .96, h('#c0924e'), PARCA, 12); g.kutu((x, -.87, .3), (.32, .05, .2), ISI, h('#ff7a2c'), FENER); buhar_yeri(g, x, -.55, 1.25)
    g.boru([(.95, -.3, .9), (.95, -.3, 2.9), (.95, -.3, 3.45)], .085, SACK, 8); g.boru([(.95, -.3, 3.45), (.95, -.3, 3.58)], .16, SACK, 8, METAL, PARCA, .03); buhar_yeri(g, .95, -.3, 3.6)
    for i in range(4): bez(g, [(-1.2 + i * .6, -1.94, 2.24), (-.64 + i * .6, -1.94, 2.24)], [(-1.2 + i * .6, -1.96, 1.74), (-.64 + i * .6, -1.96, 1.74)], KIR, n=2, m=3, sark=0, alfa=(0, .7))
    for i in range(3): x = -.8 + i * .8; g.silindir(x, -1.42, 1.02, 1.1, .1, h('#d9d2c0') if i % 2 else TUR, PARCA, 9, .13); g.boru([(x, -2.1, 0), (x, -2.1, .5)], .04, KOYU, 5); g.silindir(x, -2.1, .5, .56, .19, KIR, PARCA, 10)
    ampul(g, -.9, -1.5, 2.36); ampul(g, .75, -1.5, 2.36)


@parca('am_semsiye', 'tezgah', [(.1, .4, 0, 'sat')], True)
def _(g):      # şemsiyeci
    oluklu(g, 2.9, -.08, -1.5, 2.8, 2.45, MOR); tezgah(g, 2.3, .6, .8, -1.05, TAH, MOR); R_ = (KIR, TUR, h('#c9b27a'), MOR, h('#7d8f98'), h('#a5633f'))
    for i in range(3): semsiye(g, (-.95 + i * .95, -1.95, 1.95 + .12 * (i % 2)), .5, R_[i], eg=(0, .1))
    for i in range(7):      # kapalı şemsiyeler fıçıda
        a = i * .9; x, y = 1.72 + .1 * math.cos(a), -1.0 + .1 * math.sin(a); g.boru([(x, y, .1), (x + .12 * math.cos(a), y + .1 * math.sin(a), 1.1)], .02, R_[i % 6], 6, BEZ, PARCA, .045); g.boru([(x + .12 * math.cos(a), y + .1 * math.sin(a), 1.1), (x + .14 * math.cos(a), y + .12 * math.sin(a), 1.32)], .013, TAHK, 4)
    g.boru([(1.72, -1.0, 0), (1.72, -1.0, .62)], .24, SACK, 11); [g.boru([(-.9 + i * .3, -1.3, .86), (-.75 + i * .3, -.8, .86)], .04, R_[(i + 2) % 6], 6, BEZ, PARCA, .015) for i in range(6)]; ampul(g, 0, -1.0, 2.55)


@parca('am_hurda', 'tezgah', [(0, .4, 0, 'sat')], True)
def _(g):      # hurdacı: çark, boru, vana
    oluklu(g, 2.6, -.08, -1.6, 2.55, 2.1, SACK); tezgah(g, 2.4, .8, .78, -1.1, SACK); g.kutu((0, -.12, 1.5), (2.4, .05, 1.1), PARCA, SACK, METAL)
    def cark(o, r, c, yat=False):
        if g.kati or g.uzak: return
        o = V(o); e = (lambda a, q, d: o + V((q * math.cos(a), q * math.sin(a), d))) if yat else (lambda a, q, d: o + V((q * math.cos(a), -d, q * math.sin(a)))); n = 10
        g.boru([e(0, 0, -.03), e(0, 0, .03)], r * .8, c, 12, METAL, PARCA, None, True); g.boru([e(0, 0, -.05), e(0, 0, .05)], r * .28, KOYU, 8, METAL, PARCA, None, True); [g.boru([e(i * 6.283 / n, r * .7, 0), e(i * 6.283 / n, r, 0)], r * .13, c, 4) for i in range(n)]
    cark((-.75, -.18, 1.55), .3, PAS); cark((-.15, -.18, 1.75), .22, SAC); cark((.45, -.18, 1.5), .34, h('#97805a')); cark((-.7, -1.15, .85), .26, SAC, True); cark((-.2, -1.05, .85), .2, PAS, True)
    for i in range(5): g.boru([(.15 + i * .13, -.85, .84), (.2 + i * .13, -1.42, .84)], .045, (SAC, PAS, TUR)[i % 3], 7)
    sandik(g, -1.55, -.95, 0, .6, .7, .5, .1, [PAS, SACK, SAC], TAH); g.boru([(1.55, -.4, 0), (1.5, -.12, 1.9)], .06, PAS, 7); g.boru([(1.75, -.4, 0), (1.66, -.12, 1.5)], .05, SAC, 7); ampul(g, .9, -1.3, 2.2)


@parca('am_varil', 'duvar')
def _(g):      # yağmur suyu varilleri + inen boru
    for x, y, c in ((-.85, -.45, PAS), (-.1, -.42, TUR), (-.5, -1.08, SACK)): g.boru([(x, y, 0), (x, y, .92)], .32, c, 14); [g.boru([(x, y, z - .02), (x, y, z + .02)], .34, kat_renk(c, .7), 14) for z in (.06, .33, .62, .9)]; g.silindir(x, y, .86, .88, .3, h('#5f7c88'), PARCA, 12)
    g.boru([(-.1, -.09, 3.2), (-.1, -.09, 1.5), (-.1, -.3, 1.25), (-.1, -.36, 1.05)], .06, SACK, 7); g.kutu((.85, -.4, .3), (.8, .6, .6), PARCA, SACK, METAL); g.kutu((.85, -.4, .64), (.9, .7, .07), PARCA, PAS, METAL)


@parca('am_kazan', 'duvar', [(-.35, 1.75, math.pi, 'onar')])
def _(g):      # ısı merkezi: vanalı kazan, gösterge, buhar bacası
    g.boru([(-.35, -.62, .35), (-.35, -.62, 1.75)], .5, PAS, 16); g.boru([(-.35, -.62, 1.75), (-.35, -.62, 2.0)], .5, PAS, 16, METAL, PARCA, .16); [g.boru([(-.35, -.62, z - .03), (-.35, -.62, z + .03)], .54, SACK, 16) for z in (.5, 1.1, 1.7)]; [g.boru([(-.35 + .36 * math.cos(a), -.62 + .36 * math.sin(a), 0), (-.35 + .36 * math.cos(a), -.62 + .36 * math.sin(a), .4)], .05, KOYU, 5) for a in (.8, 2.3, 3.9, 5.5)]
    g.boru([(-.35, -.62, 1.98), (-.35, -.62, 2.7), (-.35, -.2, 2.9), (-.35, .05, 2.9)], .1, SAC, 9); g.boru([(.1, -.62, .8), (.7, -.62, .8), (.9, -.62, .8), (.9, -.62, 2.3)], .08, SAC, 8); buhar_yeri(g, .9, -.62, 2.35); g.kutu((-.35, -1.13, .62), (.36, .05, .24), ISI, h('#ff7a2c'), FENER)
    if not g.uzak and not g.kati: g.boru([(-.35, -1.14, 1.4), (-.35, -1.18, 1.4)], .13, h('#e2dccb'), 12, DUZ, PARCA, None, True); g.boru([(.7 + .15 * math.cos(q * .785), -.76, .8 + .15 * math.sin(q * .785)) for q in range(9)], .02, KIR, 5)


@parca('am_yuk', 'duvar', [(1.9, 1.25, 1., 'supur')])
def _(g):      # muşambalı yük, makara kablo
    for x in (-.7, .1): sandik(g, x, -.5, 0, .78, .78, .7, 0, c=TAH)
    ortu(g, -1.12, .52, -.92, -.08, .78, .26, MOR); g.boru([(1.15, -.55, .42), (1.15, -.13, .42)], .2, KOYU, 12, BEZ); [g.boru([(1.15, y, .42), (1.15, y - .05, .42)], .42, TAH, 16, AHSAP, PARCA, None, True) for y in (-.55, -.12)]


@parca('am_siginak', 'duvar', [(-.45, .5, 0, 'otur'), (.4, .5, 0, 'otur')])
def _(g):      # saçak altı bank: yağmurdan kaçanın oturduğu yer
    oluklu(g, 2.1, -.05, -1.0, 2.35, 2.1, SAC); g.kutu((0, -.5, .45), (1.9, .42, .06), PARCA, TAH, AHSAP); [g.kutu((s * .75, -.5, .2), (.07, .36, .42), PARCA, KOYU, METAL) for s in (-1, 1)]; ampul(g, 0, -.6, 2.2, .1); semsiye(g, (1.3, -.45, .52), .36, TUR, eg=(.1, .12))


@parca('am_sancak', 'asma')
def _(g): sancak(g, 0, 0, 0, 1.3, 3.0, MOR, 3)


@parca('am_isikli', 'asma')
def _(g):      # ışıklı dikey tabela kutusu
    [g.boru([(0, .05, z), (0, -.95, z)], .035, KOYU, 5) for z in (0, -2.2)]; g.kutu((0, -.6, -1.1), (.2, .72, 2.1), PARCA, SACK, METAL); g.isik.append((0, -1.1, .8)) if not g.uzak and not g.kati else None
    for s in (-1, 1): k = [V((s * .106, -.6 + s * e * .29, z)) for e, z in ((-1, -2.05), (1, -2.05), (1, -.15), (-1, -.15))]; g.yuz(k, ISI, g.at(ISIK, .01, .02, .24, .98), h('#f0b36a'), (s, 0, 0))


@parca('am_boru', 'asma')
def _(g):      # duvar boyu boru demeti, vana, ince buhar
    for i, (y, z, r, c) in enumerate(((-.22, -.1, .13, SAC), (-.2, -.45, .09, PAS), (-.24, -.75, .11, SACK))): g.boru([(-1.5, .06, z), (-1.5 + .08, y, z), (1.42, y, z), (1.5, .06, z)], r, c, 9); [g.boru([(x - .04, y, z), (x + .04, y, z)], r * 1.3, kat_renk(c, .75), 9) for x in (-.7, .55)]
    buhar_yeri(g, .55, -.4, 0)


@parca('am_pano', 'asma')
def _(g):      # sayaç dolabı + kablo demeti
    g.kutu((0, -.12, -.5), (.8, .24, 1.0), PARCA, SACK, METAL); g.kutu((-.18, -.25, -.4), (.26, .03, .3), PARCA, h('#cfd3c4'), DUZ); g.kutu((.2, -.25, -.4), (.24, .03, .3), PARCA, PAS, METAL); [g.boru([(x, -.1, 0), (x + .05, -.12, .5), (x * 2 + .1, .04, 1.1)], .025, KOYU, 5) for x in (-.25, -.1, .1, .25)]; g.kutu((.0, -.25, -.86), (.1, .03, .06), ISI, h('#d8483a'), DUZ)


@parca('am_direk', 'direk')
def _(g):      # boru direk: çift kollu kafesli lamba
    g.boru([(0, 0, 0), (0, 0, .5)], .2, BETK, 8, DUZ, PARCA, .16); g.boru([(0, 0, .45), (0, 0, 4.1)], .07, SACK, 8); [g.boru([(0, 0, z - .06), (0, 0, z + .06)], .1, PAS, 8) for z in (.6, 1.9, 3.3)]
    for s in (-1, 1): g.boru([(0, 0, 3.9), (0, -.3 * s, 4.15), (0, -.8 * s, 4.1)], .035, SACK, 6); ampul(g, 0, -.8 * s, 4.1, .15, AMP, .12)


@parca('am_kapak', 'yol:izgara')
def _(g):      # buhar tüten rögar
    g.boru([(0, 0, -.05), (0, 0, .03)], .56, SACK, 18, METAL, PARCA, None, True); g.boru([(0, 0, .02), (0, 0, .045)], .46, KOYU, 18, METAL, PARCA, None, True); [g.kutu((-.3 + i * .15, 0, .05), (.05, .6 - abs(i - 2) * .12, .02), PARCA, SAC, METAL) for i in range(5)]


@parca('am_oluk', 'yol:kaldirim')
def _(g):      # 3 m yol kenarı: beton oluk + ızgara
    g.kutu((0, -.2, -.02), (2.98, .16, .24), BETON, BET); g.kutu((0, .2, .0), (2.98, .2, .28), BETON, BETK); g.kutu((0, .0, -.06), (2.98, .28, .1), PARCA, h('#33424a'), MOLOZ); [g.kutu((-1.35 + i * .3, 0, .06), (.05, .3, .04), PARCA, SACK, METAL) for i in range(10)]


@parca('am_korkuluk', 'yol:cit')
def _(g): [g.boru([(x, 0, -.2), (x, 0, 1.0)], .045, SACK, 6) for x in (-1.25, 0, 1.25)]; [g.boru([(-1.3, 0, z), (1.3, 0, z)], .04, c, 6) for z, c in ((.98, SAC), (.55, PAS))]


@parca('am_boru_onarim', 'avlu', [(-.3, 1.0, math.pi, 'cekic')])
def _(g):      # sehpada kesilen dev boru, tüpler, alet sandığı
    for x in (-.9, .9): g.kutu((x, 0, .28), (.16, 1.3, .12), PARCA, TAHK, AHSAP); [g.kutu((x, s * .5, .14), (.14, .14, .3), PARCA, TAHK, AHSAP) for s in (-1, 1)]
    g.boru([(-1.7, 0, .82), (1.55, 0, .82)], .48, PAS, 16); g.boru([(-1.72, 0, .82), (-1.6, 0, .82)], .56, SACK, 16); g.boru([(1.5, 0, .82), (1.62, 0, .82)], .56, SACK, 16); g.kutu((.4, 0, 1.28), (.7, .5, .06), PARCA, SAC, METAL); g.boru([(2.1, .5, 0), (2.1, .5, 1.15)], .15, TUR, 9); g.boru([(2.1, .5, 1.15), (2.1, .5, 1.35)], .15, TUR, 9, METAL, PARCA, .04); sandik(g, -1.4, -1.0, 0, .7, .4, .32, .2, [SAC, PAS], TAH)


@parca('am_semsiye_kurut', 'avlu', [(.2, 1.5, math.pi, 'onar')])
def _(g):      # kurumaya açılmış şemsiyeler, alçak sac dam altında
    oluklu(g, 3.0, .9, -.9, 2.7, 2.35, SAC)
    for i, c in enumerate((KIR, h('#c9b27a'), TUR, MOR, h('#a5633f'))): semsiye(g, (-1.1 + (i % 3) * 1.1, -.45 + (i // 3) * .95, .5 + .1 * (i % 2)), .5, c, eg=(.12 * (i % 2 - .5), .15))
    ampul(g, 0, 0, 2.5)


@parca('am_su_kulesi', 'avlu')
def _(g):      # ayaklı su deposu, musluk, yalak
    [g.boru([(sx * .6, sy * .6, 0), (sx * .5, sy * .5, 2.0)], .06, SACK, 6) for sx in (-1, 1) for sy in (-1, 1)]; [g.boru([(-.58, y, .4), (.52, y, 1.8)], .03, SACK, 4) for y in (-.56, .56)]; g.boru([(0, 0, 2.0), (0, 0, 3.3)], .82, PAS, 18); g.boru([(0, 0, 3.3), (0, 0, 3.65)], .88, SAC, 18, METAL, PARCA, .06); [g.boru([(0, 0, z - .03), (0, 0, z + .03)], .85, SACK, 18) for z in (2.1, 2.7, 3.25)]
    g.boru([(0, -.5, 2.0), (0, -.72, 1.7), (0, -.72, .95), (0, -.9, .9)], .05, SAC, 7); g.kutu((0, -1.05, .22), (.9, .5, .44), BETON, BET); g.kutu((0, -1.05, .43), (.74, .36, .04), PARCA, h('#5f7c88'), MOLOZ)


@parca('am_ip', 'ip:ip')
def _(g):      # üç kablo birden
    n = 12; f = lambda t, k: V((t, .16 * k * math.sin(math.pi * t), -4 * t * (1 - t) * (1 + .25 * k)))
    for k in (-1, 0, 1): [g.boru([f(i / n, k), f((i + 1) / n, k)], .022, KOYU, 3 if g.uzak else 4) for i in range(n)]


@parca('am_yol_lamba', 'ip:afis')
def _(g):      # yolun ortasında asılı büyük sac külahlı lamba
    ampul(g, 0, 0, 0, .24, AMP, .25)


if __name__ == '__main__': (onizle(sys.argv[-1]) if 'onizle' in sys.argv else cikar(.75))
