"""Kuchiyose A grubu, özgün efektler: Yatai tozu + topakları + ezik izi, Kirikiri rüzgâr kesikleri.
blender -b --python kgrup1.py -- [id...]   çıktı: godot/assets/fx_bl/kuchiyose, veri: godot/data/kuchiyose_madde.json"""
import sys, os
B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B, '..', 'katon'))
import numpy as np
import alev_akisi as A
from alev_akisi import Teknik, yol_damga, ss, GA, calistir
import madde
A.CIK = os.path.join(A.KOK, 'godot', 'assets', 'fx_bl', 'kuchiyose')
A.VERI = os.path.join(A.KOK, 'godot', 'data', 'kuchiyose_madde.json')
A.ONZ = os.path.join(A.KOK, '_tmp', 'kuchiyose', 'npz')
TOZ = ('EFE4CE', 'DCC9A6', 'BFA67F', '927A5C', '5E4D3D')
YEL = ('F6FFFB', 'D3F2E6', '9AD6C8', '5FA79F', '35706F')


def topak(r, tohum, n=9):
    """kırık yüzlü toprak topağı: küreden değil, rastgele düzlemlerle kesilmiş gövdeden"""
    import bmesh, bpy
    g = np.random.default_rng(tohum); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2.0)
    for _ in range(n):
        d = g.normal(size=3); d /= np.linalg.norm(d); p = d * g.uniform(.55, .85)
        q = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=p, plane_no=d, clear_outer=True)
        e = [x for x in q['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
        if e: bmesh.ops.contextual_create(bm, geom=e)
    bm.verts.ensure_lookup_table(); V = np.array([v.co[:] for v in bm.verts]); V *= np.array([1, g.uniform(.7, 1), g.uniform(.5, .8)]) * r
    F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
    ton = .78 + .3 * (V[:, 2:] - V[:, 2].min()) / (np.ptp(V[:, 2]) + 1e-6)          # beyaza yakın: oyunda zemin rengiyle çarpılır
    return V, F, np.repeat(ton, 3, 1)


def j_yatai():
    T = Teknik('yatai'); g = np.random.default_rng(7); S = 1.6
    top = []
    for i in range(21):                                     # kol başına 9 küçük kabarcık; açı, hız, boy ayrı: düzgün halka oluşmaz
        a = i * 2 * np.pi / 21 + g.uniform(-.2, .2); uz = g.uniform(7, 14.5); t0 = g.uniform(0, .12); bur = g.uniform(-.3, .3); yuk = g.uniform(1.2, 4.2)
        for j in range(9):
            w = j / 8.; top.append((a + bur * w + g.uniform(-.13, .13), uz * (1 - .5 * w) + g.uniform(-.6, .6), t0 + .05 * w, yuk * w ** 1.2 + g.uniform(-.1, .4), g.uniform(.38, .95) * (1.15 - .45 * abs(w - .35)), g.uniform(.62, 1.), g.uniform(), w))
    def ciz(al, t):
        for a, d1, t0, yuk, r, om, sd, w in top:
            u = (t - t0) / ((S - t0) * om)
            if u <= 0 or u >= 1: continue
            q = 1 - (1 - u) ** 2.8; d = 4.2 + (d1 - 4.2) * q; rr = r * (.35 + .9 * ss(0, .3, u)) * (1 - ss(.5, 1., u))
            if rr > .1: al.damga(np.array([np.cos(a) * d, np.sin(a) * d, rr * .5 + yuk * q + .5 * u]), rr, .95 - .45 * w - .25 * u, sd, (np.cos(a) * 3, np.sin(a) * 3, 1.5), w)
    def tirtik(P, e, t):                                    # yüzeyde iki boyda kabarcık; yukarı doğru akar
        q = P * 1.0; q[:, 2] -= t * 1.6; return .42 * (A.gurultu(q * 1.15, 0, 3) - .35) + .22 * (A.gurultu(q * 2.7, 0, 9) - .4)
    T.parca('toz', 28, S, ((-17, -17, -.3), (17, 17, 8)), .2, .13, ciz, dil=tirtik, sogu=.5, zemin=.0, adapt=.3, pay=.5, boya=madde.duz(TOZ, leke=.75, kontur=0., sogu=.7, yum=.3))
    T.kati('topak', [topak(.22 + .07 * i, 20 + i) for i in range(7)], 25)
    def ezik(x, y, r, a, gu):                              # kırık plakalar: ışınsal düzgün çatlak yerine kaydırılmış kenar
        k = r + .16 * (gu(3, 2) - .5); c = abs(gu(6, 3) - .5); return ss(.80, .30, k) * (.35 + .65 * ss(.07, .02, c))
    T.iz(ezik, ton=(.30, .25, .20)); T.bitir()


def j_kirikiri():
    T = Teknik('kirikiri'); S = .95; N = 24
    def ciz(al, t):
        for i in range(N):                                  # hepsi aynı burgunun üstünde: gelinciğin dönüşünü izler, ileri açılır
            y = .8 + 22.5 * i / (N - 1); t0 = .03 + y / 24. * .6; u = (t - t0) / .30
            if u <= 0 or u >= 1: continue
            R = .75 + 1.35 * y / 24. + .55 * u; f = i * 2.1 + 5.5 * u; yay = 2.9 * ss(0, .35, u); n = 44; w = np.linspace(0, 1, n)
            bas = .95 * ss(.4, 1., u); g = np.sin(np.pi * np.clip((w - bas) / (1 - bas + 1e-3), 0, 1)) ** 1.5
            a = f + yay * (w - .5); en = (.15 if i % 3 else .26) * g
            for k in range(6):                              # yassı ağız: boşluksuz altı sıra, dışı keskin ve ak, içi sönük
                rr = R - en * k / 5.; z = 2.35 + rr * np.sin(a)
                yol_damga(al, np.stack([rr * np.cos(a), y + 1.5 * (w - .5) + 2.2 * u, np.maximum(z, .5)], 1), .040 * g ** .6, 1.1 - .17 * k - .3 * u, (0, 9, 0), sd=(i * .37) % 1)
    T.parca('kesik', 26, S, ((-3.6, -1.5, .3), (3.6, 28, 5.6)), .055, .02, ciz, adapt=.15, pay=.1, boya=madde.isik(YEL, kes=.55, tit=.04, kenar=.75))
    T.bitir()


if __name__ == '__main__': calistir(globals())      # ardından: python renk.py
