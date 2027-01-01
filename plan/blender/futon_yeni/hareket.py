"""Fūton yapanlarının klipleri (oyunun kendi iskeleti, katon/yapan.py'nin poz araçları). Zaman: 0..1 hazırlık, 1..2 bırakış + toparlanma.
f_<id> : atış   |   f_<id>_yog : tuş basılıyken dönen yoğurma döngüsü (0..1 döngü)
Çıkış: _tmp/futon_yeni/klip/<ad>.json (oyunun data/anim/cagiran biçimi)"""
import sys, os, math
K = {}; KY = {}


def kur(Y):
    """Y = yapan modülü (poz araçları)"""
    g_, D_, G, R, L, iki, yumruk, diz, SON = Y.g_, Y.D_, Y.G, Y.R, Y.L, Y.iki, Y.yumruk, Y.diz, Y.SON
    def k(ad, pre, post, *a): K[ad] = (pre, post, a)
    def y(ad, sn, *a): KY[ad] = (sn, a)
    # ------------------------------------------------ fuuton_shinkuu : körük. Nefes göğse dolar, avuç diyaframa bastırılır; dört sert pompa = dört atış
    avuc = lambda b=.0: D_(R(.075, .185 + b, 1.10, (-.96, .22, .10), (-.15, -.98, .05), .22, .1, dir=(.95, .05, -.35)), L(-.055, .235 + b, 1.12, (.94, .28, .10), (.2, -.97, 0), .30, .1, dir=(.95, .1, -.35)))
    kan = lambda y=-.12, z=1.18: iki(.33, y, z, (.10, .55, .80), (-.95, .15, -.1), .92, .8, dir=(.85, -.75, .05))
    ACIK = D_(g_(-15, -.07, -.07, bd=-10), G(.15, .20, .17, -.20, 6, -26), kan(-.16, 1.20))
    POM = lambda i: D_(g_(31 - i, -.21, .10, bk=(-5, 5, -4, 4)[i], bd=-25), avuc())
    GERI = lambda i: D_(g_(6, -.15, .0, bk=(-9, 9, -8, 8)[i], bd=-10), iki(.20, .20, 1.14, (-.55, .75, .35), (-.8, -.55, 0), .55, .3, dir=(1, -.2, .1)))
    k("fuuton_shinkuu", .25, .8, (0, {}), (.45, D_(g_(-6, -.05, -.03, bd=-2), kan(-.04, 1.10))), (.84, ACIK, "d"),
      (1, POM(0), "h"), (1.075, GERI(0), "d"), (1.15, POM(1), "h"), (1.225, GERI(1), "d"), (1.30, POM(2), "h"), (1.375, GERI(2), "d"), (1.45, POM(3), "h"), (1.60, D_(g_(17, -.15, .05, bd=-10), avuc(.02)), "d"), (2, SON))
    y("fuuton_shinkuu", .8, (0, ACIK), (.5, D_(g_(-26, -.03, -.11, bk=4, bd=-20), G(.15, .20, .17, -.20, 6, -26), kan(-.24, 1.29))), (1, ACIK))
    from hareket2 import kur2; kur2(Y, k, y)


def uret(S, sec, yaz=True):
    """klipleri iskelete işler, ölçer, json yazar"""
    from cagiran import yaz as yz, J, Vector
    from hava import CIK
    Y, I, rig = S.Y, S.I, S.rig; kur(Y); d = os.path.join(CIK, 'klip'); os.makedirs(d, exist_ok=True); o = {}
    for ad in sec:
        for dn in (0, 1):
            if dn and ad not in KY: continue
            if dn: sn, an = KY[ad]; N = round(sn * 30); H = N; fn = lambda f: I.poz(Y.ara2(an, f / N)); nm = 'f_' + ad + '_yog'
            else: pre, post, an = K[ad]; H = max(1, round(pre * 30)); N = H + round(post * 30); fn = lambda f: I.poz(Y.ara2(an, f / H if f <= H else 1 + (f - H) / (N - H))); nm = 'f_' + ad
            rig.clip(nm, N, fn, release=H); yaz and yz(rig, nm, dict(n=N, vurus=H), d); fr = rig.frames[nm]; kay = hiz = 0.; alt = 9.
            for f in range(1, N + 1):
                for s in "LR":
                    b = J + s + "_ToeBase"; p0, p1 = (fr[g].X(b) @ rig.H[b] for g in (f - 1, f)); z0 = rig.H[b].z
                    if max(p0.z, p1.z) < z0 + .012: kay = max(kay, math.hypot(p1.x - p0.x, p1.y - p0.y))
                    alt = min(alt, p1.z - z0); hiz = max(hiz, (fr[f].head(J + s + "_Hand") - fr[f - 1].head(J + s + "_Hand")).length)
            m = fr[H].X(J + "C_Head") @ Y.AGIZ; o[nm] = (H, N); print("KLIP %-28s vurus %2d son %2d kayma %.3f ayak_alt %.3f el_hizi %.2f agiz %s Rel %s" % (nm, H, N, kay, alt, hiz, [round(x, 2) for x in m], [round(x, 2) for x in fr[H].head(J + 'R_Hand')]), flush=True)
    return o
