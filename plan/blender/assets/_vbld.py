"""Küçük köy yapı üreticisi (GECE 2026-12-16): Kusa / Taki / Oto / Yu / Shimo / Tani / Nami için oyuncu evi, yemek yeri,
dükkân, han ve ek ev gövdeleri. Mimari dil köyün ONAYLI kütüphane evlerinden okunur (kusa_house_a/b, taki_root_house_*,
oto_house_b, yu_inn_*, shimo_house_a, tani_house_*, nami_house_*) + refs/villages_small/<köy>:
  kusa  : krem sıva + sarı kil etek + koyu ahşap dikme, kat kat saz çatı (ev) / kızıl-kahve kiremit (ref: Kusa hastanesi çatıları)
  taki  : bal rengi tahta kaplama, pembe kiremit dik beşik çatı, kazık üstünde döşeme + basamak (ref: Takigakure lider evi)
  oto   : solgun kerpiç + bazalt etek, koyu arduvaz çatı, mor bez (ref: Otogakure kaya dibi salonu)
  yu    : koyu sedir tahta alt kat + beyaz sıva üst kat, kurşuni / yeşil kiremit, kırmızı noren + cila korkuluk (ref: Yugakure çarşısı)
  shimo : katranlı koyu tahta, taş etek, 48 derece karlı çatı, kehribar ışıklı pencere
  tani  : kesme taş alt kat + ceviz tahta üst kat, kurşuni alçak çatı
  nami  : solgun mavi tahta, kazık üstünde, kahve kiremit + kırmızı yamalar
Çerçeve (kütüphaneyle aynı): orijin = kapı önündeki zemin, Z yukarı, ön = -Y (glb'de +Z), taban z=0 (temel -0,4'e gömülür).
Çarpışma: duvar / temel / çatı / döşeme kendi şekliyle (-col); kapı kanadı katı; kazık döşemede yürüme levhası; basamaklar katı.
Hareket: noren, fener, asılı tabela, çamaşır / futon, ot demeti (tek iskelet, '<ad>_loop').
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK
import _small_kit as S1
import _small_kit2 as S2
import _int_kit as IK

os.environ.setdefault("BLDWX", "1")       # v2 boyalı doku + nesne başına kir (temiz doku yok)
DAY = "2026-12-16"
CLIM = dict(kusa='orman', taki='orman', oto='orman', yu='sicak', shimo='kar', tani='kaya', nami='kiyi')
T = 0.24


def shots(group):
    K.OUT_SHOT = os.path.join(K.ROOT_DIR, "Ekran görüntüleri", DAY, group)
    os.makedirs(K.OUT_SHOT, exist_ok=True)


def setup(name, v, group="kucuk_koyler"):
    K.reset()
    shots(group)
    root = K.root(name)
    if v in ('kusa', 'taki', 'oto', 'yu', 'shimo'):
        P = S1.pal(v)
    else:
        P = RK.pal(CLIM[v]); S2.village(P, v)
    an = KK.Anim(root, name)
    cx = RK.ctx(name)
    RK.STAIR_LOG.clear()
    style(P, v)
    return root, P, an, cx


def style(P, v):
    M = K.mat
    P['v'] = v
    P.setdefault('glass', M("M_window_dark", (0.16, 0.18, 0.20), rough=0.3))
    sh = M("M_shoji_glow", (0.95, 0.91, 0.80), emit=(0.70, 0.58, 0.40))
    sh.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.35
    P['shoji_g'] = sh
    P['ink'] = M("M_sign_ink", (0.10, 0.09, 0.09), rough=0.6)
    P['sign_bd'] = M("M_wood_signboard", (0.62, 0.46, 0.28))
    P['red_paper'] = M("M_lantern_red", (0.82, 0.20, 0.14), emit=(0.9, 0.25, 0.12))
    P['red_paper'].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.6
    P['futon'] = M("M_cloth_futon", (0.86, 0.84, 0.78), rough=0.95)
    P['futon2'] = M("M_cloth_futon_blue", (0.36, 0.46, 0.64), rough=0.95)
    P['goods1'] = M("M_cloth_roll_indigo", (0.24, 0.30, 0.52), rough=0.95)
    P['goods2'] = M("M_cloth_roll_ochre", (0.80, 0.60, 0.26), rough=0.95)
    P['goods3'] = M("M_cloth_roll_red", (0.66, 0.20, 0.16), rough=0.95)
    P['veg'] = M("M_veg_radish", (0.90, 0.92, 0.84), rough=0.8)
    P['veg2'] = M("M_veg_greens", (0.36, 0.56, 0.24), rough=0.9)
    P['fishm'] = M("M_fish_dried", (0.62, 0.58, 0.50), rough=0.6)
    S = {}
    if v == 'kusa':
        S = dict(clad='plaster', wall=P['plaster'], wall2=P['plaster'], plinth=P['stone'], zf=0.45, roof='thatch', pitch=26,
                 glass=P['shoji_g'], noren=P['cloth_b'], post=P['wood_dk'], band=P['kil'])
        P['roof_alt'] = P['roof']; P['roof_alt_rib'] = P['roof_rib']
    elif v == 'taki':
        S = dict(clad='boards', wall=P['wood_dk'], wall2=P['wood_dk'], boards=[P['wood'], P['wood_lt']], plinth=P['stone_dk'],
                 zf=0.9, stilt=True, roof='gable', pitch=42, glass=P['shoji_g'], noren=P['rope_g'], post=P['wood_dk'])
    elif v == 'oto':
        P['roof'] = M("M_roof_oto_slate", (0.30, 0.30, 0.34)); P['roof_rib'] = M("M_roof_oto_slate_rib", (0.22, 0.22, 0.25))
        S = dict(clad='adobe', wall=P['adobe'], wall2=P['adobe'], plinth=P['basalt'], zf=0.35, roof='gable', pitch=28,
                 glass=P['shoji_g'], noren=P['purple'], post=P['wood_dk'], band=P['adobe_dk'])
    elif v == 'yu':
        P['roof'] = M("M_roof_yu_dark", (0.30, 0.30, 0.33)); P['roof_rib'] = M("M_roof_yu_dark_rib", (0.21, 0.21, 0.24))
        P['plaster'] = M("M_plaster_yu", (0.93, 0.91, 0.86))
        S = dict(clad='boards', wall=P['cedar'], wall2=P['plaster'], boards=[P['cedar'], P['cedar_lt']], plinth=P['stone'],
                 zf=0.45, roof='gable', pitch=28, glass=P['shoji_g'], noren=P['curtain'], post=P['cedar'], rail=P['vermil'])
    elif v == 'shimo':
        S = dict(clad='boards', wall=P['tar'], wall2=P['tar'], boards=[P['tar'], P['tar_lt']], plinth=P['stone_dk'], zf=0.6,
                 roof='gable', pitch=46, glass=P['amber'], noren=P['cloth_b'], post=P['tar'])
    elif v == 'tani':
        S = dict(clad='stone', wall=P['mortar'], wall2=P['wood_dk'], boards2=[P['wood'], P['wood_lt']], plinth=P['stone_dk'],
                 zf=0.15, roof='gable', pitch=24, glass=P['glass'], noren=P['cloth_c'], post=P['wood_dk'])
    elif v == 'nami':
        S = dict(clad='boards', wall=P['blue3'], wall2=P['blue3'], boards=[P['blue'], P['blue2'], P['blue3']], plinth=P['concrete_dk'],
                 zf=1.0, stilt=True, roof='gable', pitch=27, glass=P['glass'], noren=P['cloth_b'], post=P['wood_dk'], patches=True)
    P['S'] = S
    return S


# ====================================================================== yapı taşları
class B:
    """Tek bina gövdesi (dikdörtgen kutu, 1-2 kat). Delikler yüz başına (u0, u1, z0, z1), u = yüzün sol ucundan (dışarıdan bakınca)."""

    def __init__(self, root, P, an, name, X0, X1, Y0, Y1, floors=1, H1=2.7, H2=2.5, zf=None, seed=1):
        self.root, self.P, self.an, self.n = root, P, an, name
        self.X0, self.X1, self.Y0, self.Y1 = X0, X1, Y0, Y1
        self.S = P['S']
        self.ZF = self.S['zf'] if zf is None else zf
        self.floors, self.H1, self.H2 = floors, H1, H2
        self.ZW = self.ZF + H1 + (H2 if floors > 1 else 0.0)
        self.holes = {'f': [], 'b': [], 'l': [], 'r': []}
        self.wins = []
        self.rnd = random.Random(seed)

    # yüz geometrisi: (p0, p1, out) dış yüz çizgisi, u p0'dan
    def face(self, f):
        X0, X1, Y0, Y1 = self.X0, self.X1, self.Y0, self.Y1
        h = T / 2
        return {'f': ((X0 - h, Y0 - h), (X1 + h, Y0 - h), (0, -1)),
                'b': ((X1 + h, Y1 + h), (X0 - h, Y1 + h), (0, 1)),
                'l': ((X0 - h, Y1 + h), (X0 - h, Y0 - h), (-1, 0)),
                'r': ((X1 + h, Y0 - h), (X1 + h, Y1 + h), (1, 0))}[f]

    def at(self, f, u, z, dn=0.0):
        p0, p1, out = self.face(f)
        p0 = Vector(p0); p1 = Vector(p1); d = (p1 - p0).normalized()
        q = p0 + d * u + Vector(out) * dn
        return (q.x, q.y, z)

    def flen(self, f):
        p0, p1, _ = self.face(f)
        return (Vector(p1) - Vector(p0)).length

    def door(self, f, u, w=1.1, h=2.0, kind='leaf', m=None, frame=None):
        z0 = self.ZF
        self.holes[f].append((u - w / 2, u + w / 2, z0, z0 + h))
        self.wins.append(('door', f, u, w, h, kind, m, frame))
        return self.at(f, u, z0)

    def window(self, f, u, z0, w=1.0, h=0.9, floor=1):
        zb = self.ZF + z0 if floor == 1 else self.ZF + self.H1 + z0
        self.holes[f].append((u - w / 2, u + w / 2, zb, zb + h))
        self.wins.append(('win', f, u, w, h, zb))

    def opening(self, f, u0, u1, z0, z1):
        self.holes[f].append((u0, u1, self.ZF + z0, self.ZF + z1))

    def auto_windows(self, f, floor=1, step=2.6, w=1.0, h=0.95, z0=0.95, skip=()):
        L = self.flen(f)
        n = max(1, int((L - 1.0) / step))
        for i in range(n):
            u = L * (i + 0.5) / n
            if any(abs(u - s) < sw for s, sw in skip):
                continue
            if any(a - 0.35 < u + w / 2 and b + 0.35 > u - w / 2 and (z0 + (self.ZF if floor == 1 else self.ZF + self.H1)) < zz1
                   for a, b, zz0, zz1 in self.holes[f]):
                continue
            self.window(f, u, z0, w, h, floor)

    # --------------------------------------------------------------- inşa
    def build(self):
        r, P, S = self.root, self.P, self.S
        X0, X1, Y0, Y1, ZF = self.X0, self.X1, self.Y0, self.Y1, self.ZF
        n = self.n
        # temel
        if S.get('stilt'):
            for i, x in enumerate((X0, (X0 + X1) / 2, X1)):
                for j, y in enumerate((Y0, (Y0 + Y1) / 2, Y1)):
                    K.box(r, "%s_stilt%d%d" % (n, i, j), (x, y, (ZF - 0.12 - 0.5) / 2), (0.32, 0.32, ZF - 0.12 + 0.5), P['wood_dk'], col=True)
                    K.box(r, "%s_foot%d%d" % (n, i, j), (x, y, -0.2), (0.6, 0.6, 0.5), S['plinth'], col=True)
            for j, y in enumerate((Y0, Y1)):
                PH.beam(r, "%s_sill%d" % (n, j), (X0 - 0.1, y, ZF - 0.2), (X1 + 0.1, y, ZF - 0.2), 0.2, 0.22, P['wood_dk'])
            for i, x in enumerate((X0, X1)):
                PH.beam(r, "%s_sills%d" % (n, i), (x, Y0, ZF - 0.2), (x, Y1, ZF - 0.2), 0.2, 0.22, P['wood_dk'])
                S2.xbrace(r, "%s_xb%d" % (n, i), (x, Y0 + 0.2), (x, Y1 - 0.2), 0.1, ZF - 0.3, P['wood_dk'], w=0.08, h=0.12)
            RK.block(r, n + "_floor", X0 - T / 2, X1 + T / 2, Y0 - T / 2, Y1 + T / 2, ZF - 0.1, ZF, P['wood'])
        else:
            RK.block(r, n + "_plinth", X0 - T / 2 - 0.12, X1 + T / 2 + 0.12, Y0 - T / 2 - 0.12, Y1 + T / 2 + 0.12, -0.4, ZF, S['plinth'])
            if S['clad'] in ('plaster', 'adobe', 'boards'):
                S2.coursed(r, n + "_plf", (X0 - T / 2 - 0.12, Y0 - T / 2 - 0.12), (X1 + T / 2 + 0.12, Y0 - T / 2 - 0.12), -0.05, ZF,
                           S['plinth'], P['stone'] if S['plinth'] is not P['stone'] else P['stone_dk'], out=(0, -1), bw=0.7,
                           bh=max(0.12, ZF / 2 + 0.02), d=0.05, seed=7)
        # duvarlar
        floors = [(ZF, ZF + self.H1, S['wall'])]
        if self.floors > 1:
            floors.append((ZF + self.H1, self.ZW, S['wall2']))
        for f in 'fblr':
            p0, p1, out = self.face(f)
            for k, (za, zb, wm) in enumerate(floors):
                hs = [(a, b, max(za, c), min(zb, d)) for a, b, c, d in self.holes[f] if c < zb and d > za]
                self._wall(f, za, zb, wm, hs, k)
        # pencereler + kapılar
        for i, w in enumerate(self.wins):
            if w[0] == 'win':
                _, f, u, ww, hh, zb = w
                p0, p1, out = self.face(f)
                c = self.at(f, u, zb + hh / 2, dn=-0.06)
                face = ('+' if out[0] + out[1] > 0 else '-') + ('X' if out[0] else 'Y')
                S2.window(r, "%s_w%d" % (n, i), c, ww, hh, face, P, frame_m=S['post'], glass_m=S['glass'], bars=2 if ww < 1.2 else 3)
            else:
                _, f, u, ww, hh, kind, m, fr = w[:8]
                zo = self.ZF + (w[8] if len(w) > 8 else 0.0)
                p0, p1, out = self.face(f)
                face = ('+' if out[0] + out[1] > 0 else '-') + ('X' if out[0] else 'Y')
                c = self.at(f, u, zo, dn=-0.08)
                if kind == 'leaf':
                    S2.door(r, "%s_d%d" % (n, i), c, ww, hh, face, P, leaf_m=m or P['wood'], frame_m=fr or S['post'])
                    sz = (ww, 0.1, hh) if out[1] else (0.1, ww, hh)
                    RK.colonly_box(r, "%s_d%d_c" % (n, i), (c[0], c[1], zo + hh / 2), sz)
                elif kind == 'double':
                    for s in (-1, 1):
                        cc = (c[0] + s * ww / 4, c[1], c[2]) if out[1] else (c[0], c[1] + s * ww / 4, c[2])
                        S2.door(r, "%s_d%d_%d" % (n, i, s + 1), cc, ww / 2 - 0.04, hh, face, P, leaf_m=m or P['wood'], frame_m=fr or S['post'])
                    sz = (ww, 0.1, hh) if out[1] else (0.1, ww, hh)
                    RK.colonly_box(r, "%s_d%d_c" % (n, i), (c[0], c[1], zo + hh / 2), sz)
                elif kind == 'shoji':        # sürgülü kâğıt kapı (Yu / Kusa dükkânı), yarı açık
                    for s, sh in ((-1, 0.0), (1, 0.35)):
                        cc = self.at(f, u + s * ww / 4 + sh * 0, zo, dn=-0.1 - 0.05 * (s + 1))
                        cc = (cc[0] + (sh if out[1] else 0), cc[1] + (0 if out[1] else sh), cc[2])
                        sz = (ww / 2, 0.04, hh) if out[1] else (0.04, ww / 2, hh)
                        K.box(r, "%s_sj%d_%d" % (n, i, s + 1), (cc[0], cc[1], zo + hh / 2), sz, P['shoji_g'])
                        for k in range(4):
                            sz2 = (ww / 2, 0.06, 0.04) if out[1] else (0.06, ww / 2, 0.04)
                            K.box(r, "%s_sjr%d_%d_%d" % (n, i, s + 1, k), (cc[0], cc[1], zo + 0.25 + k * hh / 4), sz2, S['post'])
                    c0 = self.at(f, u, zo, dn=-0.1)
                    RK.colonly_box(r, "%s_sj%d_c" % (n, i), (c0[0], c0[1], zo + hh / 2), (ww, 0.12, hh) if out[1] else (0.12, ww, hh))
        # dikmeler + kuşak kirişleri
        if S['clad'] in ('plaster', 'adobe', 'boards'):
            for i, (x, y) in enumerate(((X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1))):
                K.box(r, "%s_cp%d" % (n, i), (x, y, (ZF + self.ZW) / 2), (T + 0.1, T + 0.1, self.ZW - ZF), S['post'], col=True)
            for f in 'fblr':
                L = self.flen(f)
                for z in ([ZF + self.H1] if self.floors > 1 else []) + [self.ZW - 0.1]:
                    a = self.at(f, 0.0, z, dn=0.05); b = self.at(f, L, z, dn=0.05)
                    PH.beam(r, "%s_belt_%s%d" % (n, f, int(z * 10)), a, b, 0.1, 0.18, S['post'])
                if S['clad'] == 'plaster':     # ara dikmeler (kusa): deliklerin arasına
                    m_ = int(L / 2.2)
                    for k in range(1, m_):
                        u = L * k / m_
                        if any(a - 0.15 < u < b + 0.15 for a, b, c, d in self.holes[f]):
                            continue
                        c = self.at(f, u, (ZF + self.ZW) / 2, dn=0.03)
                        K.box(r, "%s_mp_%s%d" % (n, f, k), c, (0.14, 0.06, self.ZW - ZF) if f in 'fb' else (0.06, 0.14, self.ZW - ZF), S['post'])
        if S.get('band') is not None and not S.get('stilt'):   # dipte kil / kerpiç etek (kapıda kesik)
            for f in 'fblr':
                L = self.flen(f)
                cuts = sorted((a, b) for a, b, c, d in self.holes[f] if c <= ZF + 0.05)
                u = 0.0
                for a, b in cuts + [(L, L)]:
                    if a - u > 0.1:
                        c = self.at(f, (u + a) / 2, ZF + 0.25, dn=0.03)
                        K.box(r, "%s_band_%s%d" % (n, f, int(u * 10)), c, (a - u, 0.07, 0.5) if f in 'fb' else (0.07, a - u, 0.5), S['band'])
                    u = max(u, b)
        return self

    def _wall(self, f, za, zb, wm, hs, k):
        r, P, S, n = self.root, self.P, self.S, self.n
        X0, X1, Y0, Y1 = self.X0, self.X1, self.Y0, self.Y1
        p0, p1, out = self.face(f)
        L = self.flen(f)
        # RK.wall mutlak koordinat delikleri
        if f == 'f':
            ab = [(X0 - T / 2 + a, X0 - T / 2 + b, c, d) for a, b, c, d in hs]
            RK.wall(self.root, "%s_wf%d" % (n, k), X0 - T / 2, X1 + T / 2, Y0 - T / 2, Y0 + T / 2, za, zb, wm, holes=ab)
        elif f == 'b':
            ab = [(X1 + T / 2 - b, X1 + T / 2 - a, c, d) for a, b, c, d in hs]
            RK.wall(self.root, "%s_wb%d" % (n, k), X0 - T / 2, X1 + T / 2, Y1 - T / 2, Y1 + T / 2, za, zb, wm, holes=ab)
        elif f == 'l':
            ab = [(Y1 + T / 2 - b, Y1 + T / 2 - a, c, d) for a, b, c, d in hs]
            ab = [(max(a, Y0 + T / 2), min(b, Y1 - T / 2), c, d) for a, b, c, d in ab]
            RK.wall(self.root, "%s_wl%d" % (n, k), X0 - T / 2, X0 + T / 2, Y0 + T / 2, Y1 - T / 2, za, zb, wm, holes=ab)
        else:
            ab = [(Y0 - T / 2 + a, Y0 - T / 2 + b, c, d) for a, b, c, d in hs]
            ab = [(max(a, Y0 + T / 2), min(b, Y1 - T / 2), c, d) for a, b, c, d in ab]
            RK.wall(self.root, "%s_wr%d" % (n, k), X1 - T / 2, X1 + T / 2, Y0 + T / 2, Y1 - T / 2, za, zb, wm, holes=ab)
        hu = [(a, b, c, d) for a, b, c, d in hs]
        clad = S['clad'] if k == 0 else ('boards' if S.get('boards2') else S['clad'])
        ms = S.get('boards') if k == 0 else (S.get('boards2') or S.get('boards'))
        if clad == 'boards' and ms and not (P['v'] == 'yu' and k == 1):
            S2.boards(r, "%s_bd_%s%d" % (n, f, k), p0, p1, za + 0.02, zb - 0.02, ms, out, holes=hu, seed=self.rnd.randint(1, 999))
        elif clad == 'stone':
            S2.coursed(r, "%s_st_%s%d" % (n, f, k), p0, p1, za, zb, P['stone'], P['stone_dk'], out=out, holes=hu, bw=0.9, bh=0.42,
                       seed=self.rnd.randint(1, 999))

    # --------------------------------------------------------------- çatı
    def roof(self, axis='X', pitch=None, ov=0.7, kind=None, x0=None, x1=None, y0=None, y1=None, z=None, tag="roof"):
        r, P, S, n = self.root, self.P, self.S, self.n
        x0 = self.X0 - T / 2 if x0 is None else x0; x1 = self.X1 + T / 2 if x1 is None else x1
        y0 = self.Y0 - T / 2 if y0 is None else y0; y1 = self.Y1 + T / 2 if y1 is None else y1
        z = self.ZW if z is None else z
        pitch = S['pitch'] if pitch is None else pitch
        kind = kind or S['roof']
        if kind == 'thatch':
            th = 0.42
            zr, ze = S1.hip_roof(r, "%s_%s" % (n, tag), x0, x1, y0, y1, z + th * 0.9, pitch, ov + 0.3, P['thatch'], th=th,
                                 ridge_axis=axis)
            S1.hip_roof(r, "%s_%s_e" % (n, tag), x0 - 0.06, x1 + 0.06, y0 - 0.06, y1 + 0.06, z + th * 0.9 - 0.12, pitch, ov + 0.3,
                        P['thatch_dk'], th=0.1, col=False, ridge_axis=axis)
            S1.thatch_courses(r, "%s_%s_c" % (n, tag), x0, x1, y0, y1, z + th * 0.9, pitch, ov + 0.3, P['thatch_dk'], n=3, d0=0.4)
            zt = S1.hip_ridges(r, "%s_%s_r" % (n, tag), x0, x1, y0, y1, z + th * 0.9, pitch, ov + 0.3, P.get('kil', P['wood_dk']),
                               th=th, w=0.3, ridge_axis=axis)
            return zt
        if kind == 'hip':
            zr, ze = S1.hip_roof(r, "%s_%s" % (n, tag), x0, x1, y0, y1, z + 0.2, pitch, ov, P['roof'], th=0.22, ridge_axis=axis)
            S1.tile_rows(r, "%s_%s_t" % (n, tag), x0, x1, y0, y1, z + 0.2, pitch, ov, P['roof_rib'], th=0.22, ridge_axis=axis)
            return S1.hip_ridges(r, "%s_%s_r" % (n, tag), x0, x1, y0, y1, z + 0.2, pitch, ov, P['roof_rib'], th=0.22, ridge_axis=axis)
        zt = RK.roof(r, "%s_%s" % (n, tag), x0, x1, y0, y1, z, P, axis=axis, pitch=pitch, ov=ov, kind='tile')
        # alın üçgenleri
        t = math.tan(math.radians(pitch))
        gm = S['wall2'] if self.floors > 1 else S['wall']
        if axis == 'X':
            rise = (y1 - y0) / 2 * t
            for xx in (x0 + T / 2, x1 - T / 2):
                RK.gable_wall(r, "%s_%s_g%d" % (n, tag, int(xx * 10)), y0, y1, xx, z, rise, gm, t=T, axis='Y')
        else:
            rise = (x1 - x0) / 2 * t
            for yy in (y0 + T / 2, y1 - T / 2):
                RK.gable_wall(r, "%s_%s_g%d" % (n, tag, int(yy * 10)), x0, x1, yy, z, rise, gm, t=T, axis='X')
        if S.get('patches'):
            if axis == 'X':
                S2.roof_patches(r, "%s_%s_p" % (n, tag), (y0 + y1) / 2, (y1 - y0) / 2, x0, x1, z, pitch, ov, 0.14,
                                [P['patch'], P['patch2']], seed=5, n=3, axis='X', rib_m=P['patch2'])
            else:
                S2.roof_patches(r, "%s_%s_p" % (n, tag), (x0 + x1) / 2, (x1 - x0) / 2, y0, y1, z, pitch, ov, 0.14,
                                [P['patch'], P['patch2']], seed=5, n=3, axis='Y', rib_m=P['patch2'])
        return zt

    def chimney(self, x, y, ztop, stove=True):
        P = self.P
        if stove:
            S1.hearth_chimney(self.root, self.n + "_hearth", x, y, self.ZF, ztop, P, m_stack=P['stone'], r=0.25)
        else:
            K.box(self.root, self.n + "_chim", (x, y, (self.ZW + ztop) / 2), (0.5, 0.5, ztop - self.ZW), P['stone'], col=True)
            K.box(self.root, self.n + "_chimc", (x, y, ztop + 0.08), (0.7, 0.7, 0.12), P['stone_dk'])

    def ceiling(self):
        RK.block(self.root, self.n + "_ceil", self.X0, self.X1, self.Y0, self.Y1, self.ZW - 0.08, self.ZW, self.P['wood_dk'], col=False)

    def front_steps(self, u, w, y=None):
        """Kapıya basamak: taban -> ZF (kazıklı evde ahşap merdiven, ötekinde taş). y: basamağın başladığı kenar (ön sundurma)."""
        r, P, S = self.root, self.P, self.S
        x, y_, _ = self.at('f', u, 0.0)
        y = y_ if y is None else y
        if S.get('stilt'):
            n_ = int(math.ceil(self.ZF / 0.16))
            R = self.ZF / n_
            for i in range(n_):
                top = self.ZF - R * (i + 1)
                if top <= 0.01:
                    break
                yy = y - 0.17 - 0.34 * i - 0.12
                K.box(r, "%s_fs%d" % (self.n, i), (x, yy, top - 0.03), (w + 0.4, 0.34, 0.06), P['wood'])
            run = 0.34 * (n_ - 1) + 0.3
            for s in (-1, 1):
                PH.beam(r, "%s_fsk%d" % (self.n, s), (x + s * (w / 2 + 0.25), y - 0.1, self.ZF - 0.05), (x + s * (w / 2 + 0.25), y - run, 0.0),
                        0.08, 0.2, P['wood_dk'])
            K.ramp_col(r, self.n + "_fsr", x - w / 2 - 0.2, x + w / 2 + 0.2, y - run, y, 0.0, self.ZF)
            RK.rail(r, self.n + "_fsrail", [(x - w / 2 - 0.3, y - run + 0.1, 0.0 + 0.1), (x - w / 2 - 0.3, y - 0.05, self.ZF)], P, kind='wood')
            return y - run
        S1.threshold(r, self.n + "_thr", x, y - 0.1, self.ZF, w, P, axis='X', out=-1)
        return y - 0.4 - 0.36 * max(0, int(math.ceil(self.ZF / 0.16)) - 1)


# ====================================================================== süs / yaşam parçaları
def noren(root, an, P, name, c, w, h, m, text=None, n_=3):
    """Kapı perdesi: çubuk + dalgalanan bez (yarık şeritler). c = çubuk orta (x, y, z)."""
    x, y, z = c
    K.box(root, name + "_rod", (x, y, z + 0.03), (w + 0.2, 0.05, 0.05), P['wood_dk'])
    sw = w / n_
    for i in range(n_):
        cx_ = x - w / 2 + sw * (i + 0.5)
        o = A.cloth(root, "%s_%d" % (name, i), sw - 0.03, h, 3, 3, [m], origin=(cx_, y, z), thick=0.006)
        an.sheet("%s_%d" % (name, i), o, (cx_ - sw / 2 + 0.02, y, z), (cx_ + sw / 2 - 0.02, y, z), h, cols=2, nseg=2, amp=7.0, k=1,
                 lag=0.5, col_lag=0.4 + i * 0.3)


def sign_board(root, P, name, c, w, h, text, vertical=False, m_bd=None, size=None, face='-Y'):
    """Ahşap levha + oyma (3B) kanji. c = levha ortası; yazı -Y'ye bakar."""
    x, y, z = c
    bd = m_bd or P['sign_bd']
    if face == '-Y':
        K.box(root, name, (x, y, z), (w, 0.08, h), bd)
        K.box(root, name + "_fr", (x, y + 0.01, z), (w + 0.12, 0.06, h + 0.12), P['wood_dk'])
        if vertical:
            sz = size or w * 0.62
            for i, ch in enumerate(text):
                IK.kanji(root, "%s_t%d" % (name, i), ch, (x, y - 0.045, z + h / 2 - sz * (i + 0.7)), sz, P['ink'], depth=0.01)
        else:
            sz = size or min(h * 0.7, w / max(1, len(text)) * 0.85)
            IK.kanji(root, name + "_t", text, (x, y - 0.045, z), sz, P['ink'], depth=0.01)


def hang_sign(root, an, P, name, top, w, h, text, phase=0.0):
    """Kola asılı sallanan tabela (iki zincir), -Y'ye bakar. top = kol ucu."""
    x, y, z = top
    objs = [K.box(root, name + "_bd", (x, y, z - 0.25 - h / 2), (w, 0.06, h), P['sign_bd'])]
    for s in (-1, 1):
        objs.append(K.box(root, "%s_ch%d" % (name, s), (x + s * w * 0.35, y, z - 0.125), (0.02, 0.02, 0.25), P['iron']))
    sz = min(h * 0.7, w / max(1, len(text)) * 0.85) if len(text) < 3 else h / len(text) * 0.8
    if len(text) >= 3 or h > w * 1.3:
        for i, ch in enumerate(text):
            objs.append(IK.kanji(root, "%s_t%d" % (name, i), ch, (x, y - 0.035, z - 0.25 - h * (i + 0.5) / len(text)), min(sz, w * 0.7), P['ink'], depth=0.008))
            objs.append(IK.kanji(root, "%s_tb%d" % (name, i), ch, (x, y + 0.035, z - 0.25 - h * (i + 0.5) / len(text)), min(sz, w * 0.7), P['ink'],
                                 rot=(math.pi / 2, 0, math.pi), depth=0.008))
    else:
        objs.append(IK.kanji(root, name + "_t", text, (x, y - 0.035, z - 0.25 - h / 2), sz, P['ink'], depth=0.008))
        objs.append(IK.kanji(root, name + "_tb", text, (x, y + 0.035, z - 0.25 - h / 2), sz, P['ink'], rot=(math.pi / 2, 0, math.pi), depth=0.008))
    o = KK.merge(root, name, objs)
    an.sway(name, top, [o], amp=(7.0, 2.0), k=(1, 1), phase=(phase, phase + 0.8), length=0.3)
    return o


def lantern_pair(root, an, P, name, xs, y, z, red=False, r=0.17, h=0.42):
    P2 = dict(P)
    if red:
        P2['paper'] = P['red_paper']
    for i, x in enumerate(xs):
        PH.beam(root, "%s_arm%d" % (name, i), (x, y + 0.35, z + 0.05), (x, y, z + 0.05), 0.05, 0.05, P['iron'])
        S2.lantern(an, root, "%s_%d" % (name, i), (x, y, z), P2, r=r, h=h, phase=i * 1.3)


def laundry(root, an, P, name, p0, p1, z, n_=3, seed=1, mats=None):
    """İki direk arası ip + asılı çamaşır / futon (dalgalanır). p0, p1 X boyunca (aynı y)."""
    rnd = random.Random(seed)
    x0, y = p0; x1, _ = p1
    for i, x in enumerate((x0, x1)):
        K.cyl(root, "%s_pole%d" % (name, i), (x, y, z / 2), 0.05, z, P['wood_dk'], segs=6, col=True)
    A.sag_rope(root, name + "_rope", (x0, y, z - 0.05), (x1, y, z - 0.05), 0.08, 0.012, P['rope'])
    mats = mats or [P['futon'], P['futon2'], P['cloth_a'], P['cloth_c']]
    L = x1 - x0
    for i in range(n_):
        w = rnd.uniform(0.6, 1.0) * L / n_ * 0.85
        cx_ = x0 + L * (i + 0.5) / n_
        hh = rnd.uniform(0.6, 1.0)
        o = A.cloth(root, "%s_c%d" % (name, i), w, hh, 3, 3, [mats[i % len(mats)]], origin=(cx_, y, z - 0.1), thick=0.006)
        an.sheet("%s_c%d" % (name, i), o, (cx_ - w / 2, y, z - 0.1), (cx_ + w / 2, y, z - 0.1), hh, cols=2, nseg=2, amp=9.0, k=1,
                 lag=0.5, col_lag=0.3 + i * 0.4)


def crate(root, name, c, s, P, m=None, col=False):
    x, y, z = c
    o = K.box(root, name, (x, y, z + s[2] / 2), s, m or P['wood'], col=col)
    for k, zz in enumerate((z + 0.04, z + s[2] - 0.04)):
        K.box(root, "%s_b%d" % (name, k), (x, y, zz), (s[0] + 0.02, s[1] + 0.02, 0.05), P['wood_dk'])
    return o


def stool(root, name, c, P, h=0.6, m=None):
    x, y, z = c
    K.cyl(root, name, (x, y, z + h - 0.03), 0.2, 0.06, m or P['wood'], segs=10)
    K.cyl(root, name + "_l", (x, y, z + (h - 0.06) / 2), 0.06, h - 0.06, P['wood_dk'], segs=6)
    RK.colonly_box(root, name + "_c", (x, y, z + h / 2), (0.36, 0.36, h))


def bench(root, name, c, L, P, m_top=None, cloth=None, yaw=0.0):
    x, y, z = c
    K.box(root, name, (x, y, z + 0.44), (L, 0.5, 0.06), m_top or P['wood'], col=True, rot=(0, 0, yaw))
    if cloth is not None:
        K.box(root, name + "_cl", (x, y, z + 0.475), (L - 0.1, 0.52, 0.012), cloth, rot=(0, 0, yaw))
    for s in (-1, 1):
        dx = s * (L / 2 - 0.15)
        K.box(root, "%s_l%d" % (name, s), (x + dx * math.cos(yaw), y + dx * math.sin(yaw), z + 0.21), (0.08, 0.4, 0.42), P['wood_dk'], rot=(0, 0, yaw))


def bushes(root, name, pts, P, seed=1):
    for i, (x, y) in enumerate(pts):
        RK.bush(root, "%s%d" % (name, i), (x, y, 0.0), 0.45 + 0.1 * (i % 3), P, seed=seed + i)


def stepping_path(root, name, x, y0, y1, P, seed=3):
    rnd = random.Random(seed)
    n_ = max(1, int(abs(y1 - y0) / 0.75))
    for i in range(n_):
        yy = y0 - (y0 - y1) * (i + 0.5) / n_
        K.box(root, "%s%d" % (name, i), (x + rnd.uniform(-0.15, 0.15), yy, 0.03), (0.7, 0.5, 0.06), P['stone'],
              rot=(0, 0, rnd.uniform(-0.3, 0.3)))


def low_fence(root, name, pts, P, h=0.9, kind='wood'):
    m = P['wood_dk']
    for i in range(len(pts) - 1):
        a = Vector((pts[i][0], pts[i][1], 0)); b = Vector((pts[i + 1][0], pts[i + 1][1], 0))
        L = (b - a).length; d = (b - a).normalized()
        n_ = max(1, int(L / 0.25))
        for k in range(n_ + 1):
            p = a + d * (L * k / n_)
            K.box(root, "%s_%d_%d" % (name, i, k), (p.x, p.y, h / 2 - 0.05), (0.05, 0.05, h - 0.1 + (0.08 if k % 2 else 0)), P['bamboo'] if 'bamboo' in P else m)
        for zz in (0.3, h - 0.2):
            PH.beam(root, "%s_r%d_%d" % (name, i, int(zz * 10)), (a.x, a.y, zz), (b.x, b.y, zz), 0.04, 0.05, m)
        mid = (a + b) / 2
        RK.colonly_box(root, "%s_c%d" % (name, i), (mid.x, mid.y, h / 2), (L, 0.12, h), rot=(0, 0, math.atan2(d.y, d.x)))


def canopy(root, P, name, x, y_wall, w, depth, z_eave, pitch=22, post=True):
    """Kapı üstü sundurma: duvardan öne eğimli tek yüz + iki dikme (taşıyıcı) + kiriş."""
    t = math.tan(math.radians(pitch))
    zt = z_eave + depth * t
    ang = math.atan(t)
    L = depth / math.cos(ang) + 0.2
    K.box(root, name, (x, y_wall - depth / 2, (z_eave + zt) / 2 + 0.05), (w, L, 0.1), P['roof'], col=True, rot=(ang, 0, 0))
    n_ = int(w / 0.4)
    for i in range(n_ + 1):
        xx = x - w / 2 + 0.1 + (w - 0.2) * i / n_
        PH.beam(root, "%s_rb%d" % (name, i), (xx, y_wall - depth - 0.05, z_eave + 0.11), (xx, y_wall, zt + 0.11), 0.07, 0.05, P['roof_rib'])
    if P['snow'] is not None:
        K.box(root, name + "_snow", (x, y_wall - depth / 2, (z_eave + zt) / 2 + 0.16), (w - 0.1, L - 0.2, 0.12), P['snow'], rot=(ang, 0, 0))
    PH.beam(root, name + "_bm", (x - w / 2 + 0.1, y_wall - depth + 0.1, z_eave - 0.1), (x + w / 2 - 0.1, y_wall - depth + 0.1, z_eave - 0.1), 0.14, 0.18,
            P['wood_dk'])
    if post:
        for s in (-1, 1):
            K.box(root, "%s_post%d" % (name, s), (x + s * (w / 2 - 0.2), y_wall - depth + 0.1, z_eave / 2 - 0.05), (0.16, 0.16, z_eave - 0.1),
                  P['wood_dk'], col=True)
            K.box(root, "%s_base%d" % (name, s), (x + s * (w / 2 - 0.2), y_wall - depth + 0.1, 0.08), (0.34, 0.34, 0.16), P['stone'], col=True)


def balcony(root, P, name, b, z, depth=1.1, rail_m=None):
    """Ön cephe boyunca üst kat balkonu (konsol kirişler + tahta döşeme + korkuluk)."""
    X0, X1, Y0 = b.X0 - T / 2, b.X1 + T / 2, b.Y0 - T / 2
    S2.deck(root, name, X0 + 0.2, X1 - 0.2, Y0 - depth, Y0, z, [P['wood'], P['wood_lt']], along='X', col=True)
    n_ = int((X1 - X0) / 1.4)
    for i in range(n_ + 1):
        x = X0 + 0.3 + (X1 - X0 - 0.6) * i / n_
        PH.beam(root, "%s_cb%d" % (name, i), (x, Y0, z - 0.14), (x, Y0 - depth, z - 0.14), 0.12, 0.18, P['wood_dk'])
        PH.beam(root, "%s_br%d" % (name, i), (x, Y0, z - 0.9), (x, Y0 - depth + 0.2, z - 0.2), 0.08, 0.1, P['wood_dk'])
    RK.rail(root, name + "_rail", [(X0 + 0.25, Y0 - 0.05, z), (X0 + 0.25, Y0 - depth + 0.05, z), (X1 - 0.25, Y0 - depth + 0.05, z),
                                   (X1 - 0.25, Y0 - 0.05, z)], P, kind='wood', m=rail_m)
    return Y0 - depth + 0.05


def lean_to(root, P, name, x0, x1, y0, y1, z_hi, z_lo, wood=True):
    """Yan duvara yaslı odunluk sundurması: duvar (x0) yüksek, dış kenar (x1) alçak; altında odun yığını."""
    ang = math.atan2(z_hi - z_lo, x1 - x0)
    L = math.hypot(x1 - x0, z_hi - z_lo) + 0.3
    sgn = 1 if x1 > x0 else -1
    K.box(root, name, ((x0 + x1) / 2, (y0 + y1) / 2, (z_hi + z_lo) / 2 + 0.06), (L, y1 - y0 + 0.4, 0.1), P['roof'], col=True,
          rot=(0, ang * sgn, 0))
    if P['snow'] is not None:
        K.box(root, name + "_snow", ((x0 + x1) / 2, (y0 + y1) / 2, (z_hi + z_lo) / 2 + 0.17), (L - 0.2, y1 - y0 + 0.2, 0.12), P['snow'],
              rot=(0, ang * sgn, 0))
    for i, y in enumerate((y0 + 0.1, y1 - 0.1)):
        K.box(root, "%s_p%d" % (name, i), (x1, y, z_lo / 2), (0.14, 0.14, z_lo), P['wood_dk'], col=True)
    PH.beam(root, name + "_bm", (x1, y0, z_lo - 0.05), (x1, y1, z_lo - 0.05), 0.12, 0.14, P['wood_dk'])
    if wood:
        rnd = random.Random(9)
        xs = sorted((x0, x1))
        for row in range(4):
            for k in range(int((y1 - y0 - 0.4) / 0.2)):
                yy = y0 + 0.3 + k * 0.2 + (0.1 if row % 2 else 0)
                if yy > y1 - 0.2:
                    continue
                RK.log(root, "%s_lg%d_%d" % (name, row, k), (xs[0] + 0.2, yy, 0.1 + row * 0.18), (xs[1] - 0.25, yy, 0.1 + row * 0.18),
                       0.085, P['wood'], col=False, segs=6, end_m=P['wood_lt'])
        RK.colonly_box(root, name + "_wc", ((x0 + x1) / 2, (y0 + y1) / 2, 0.4), (abs(x1 - x0) - 0.3, y1 - y0 - 0.3, 0.8))


# ====================================================================== bitiş + bilgi
def info(root, name, door, extra=""):
    """ILERLEME için taban izi (glb ekseni: x, z = -y) + kapı yerel konumu (glb)."""
    lo, hi = K._bounds(root)
    dx, dy, dz = door
    s = "VB_INFO %s iz_x=[%.1f,%.1f] iz_z=[%.1f,%.1f] boy=%.1f kapi_glb=(%.2f,%.2f,%.2f) %s" % (
        name, lo.x, hi.x, -hi.y, -lo.y, hi.z, dx, dz, -dy, extra)
    print(s)
    with open(os.path.join(K.ROOT_DIR, "_tmp", "n16", "info.txt"), "a", encoding="utf-8") as f:
        f.write(s + "\n")


def finish(root, name, an, cx, door, view=(30, 18), size=10.0):
    RK.figure(cx, "fig", door[0] + 1.0, door[1] - 1.2, 0.0)
    lo, hi = K._bounds(root)
    c = (lo + hi) / 2
    R = max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z)
    if "--fast" not in sys.argv:
        sys.argv.append("--fast")
    t = RK.finish(root, name, an, view=view, details=(
        ("arka", (c.x - R * 0.9, c.y + R * 1.25, c.z + R * 0.45), (c.x, c.y, c.z), 30),
        ("yakin", (door[0] + 2.4, door[1] - 4.6, door[2] + 1.9), (door[0], door[1], door[2] + 1.3), 32),
    ), check_frames=())
    info(root, name, door, "tris=%d" % t)
    return t
