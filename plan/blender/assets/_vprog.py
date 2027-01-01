"""Küçük köy yapı programları (oyuncu evi / yemek yeri / dükkân / han / ev gövdeleri) — _vbld yapı taşlarıyla.
Her köy betiği: import _vprog as G; G.make("<ad>", "<köy>", "<tür>", form="...").
Türler: house (form c1 / c2 / L / long / tall), player_home, food, shop, inn.
Köye özgü ek: kusa ot demeti + saz kümesi, taki sarmaşık + yosun, oto mor bez + su küpü, yu buhar bacası + kırmızı korkuluk,
shimo kar birikintisi + buz sarkıtı + odunluk, tani saksı + taş köşe, nami ağ + şamandıra + kurutulan balık.
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _rural_kit as RK
import _small_kit as S1
import _small_kit2 as S2
import _int_kit as IK
import _vbld as V
from _vbld import T

FOOD = dict(kusa="茶屋", taki="団子", oto="飯屋", yu="饅頭", shimo="鍋", tani="川魚", nami="魚")
SHOP = dict(kusa="薬草", taki="雑貨", oto="米", yu="土産", shimo="毛皮", tani="道具", nami="網")
CREST = dict(kusa="草", taki="滝", oto="音", yu="湯", shimo="霜", tani="谷", nami="波")


def village_life(root, an, P, b, v, seed=1):
    """Köye özgü yaşam izleri (cephe çevresi)."""
    rnd = random.Random(seed)
    X0, X1, Y0, Y1, ZW = b.X0, b.X1, b.Y0, b.Y1, b.ZW
    if v == 'kusa':
        PH.beam(root, "herb_bar", (X0 + 0.4, Y0 - 0.6, b.ZF + 2.3), (X0 + 2.4, Y0 - 0.6, b.ZF + 2.3), 0.05, 0.05, P['wood_dk'])
        for s in (X0 + 0.4, X0 + 2.4):
            PH.beam(root, "herb_bk%d" % int(s * 10), (s, Y0 - T / 2, b.ZF + 2.3), (s, Y0 - 0.65, b.ZF + 2.3), 0.05, 0.05, P['wood_dk'])
        for i, x in enumerate((X0 + 0.8, X0 + 1.4, X0 + 2.0)):
            hb = S1.herb_bundle(root, "herb%d" % i, (x, Y0 - 0.6, b.ZF + 2.28), P, m=P['herb'] if i != 1 else P['herb2'])
            an.sway("herb%d" % i, (x, Y0 - 0.6, b.ZF + 2.28), [hb], amp=(6.0, 4.0), k=(1, 1), phase=(i * 1.7, i * 0.9), length=0.3)
        S1.plant(root, b.n, "flora_saz_A", (X1 + 0.9, Y0 + 1.2, 0.0), rot=0.4, scale=0.9)
    elif v == 'taki':
        S2.ivy(root, an, "ivy_l", (X0 - T / 2 - 0.02, Y0 + 1.0, ZW - 0.2), P, n=5, drop=1.6, out=(-1, 0), phase=0.3, m=P["leaf"])
        K.box(root, "moss_l", (X0 - T / 2 - 0.03, (Y0 + Y1) / 2, b.ZF + 0.12), (0.04, Y1 - Y0, 0.25), P['moss'])
        S1.plant(root, b.n, "flora_saz_A", (X0 - 1.0, Y0 + 0.5, 0.0), rot=1.1, scale=1.0)
    elif v == 'oto':
        RK.jar(root, "jar0", (X1 + 0.7, Y0 + 0.5, 0.0), P)
        RK.jar(root, "jar1", (X1 + 0.75, Y0 + 1.2, 0.0), P, h=0.5, r=0.2)
    elif v == 'yu':
        K.cyl(root, "steam_pipe", (X1 - 0.6, Y1 - 0.6, ZW + 0.8), 0.14, 2.6, P['bronze'], segs=8)
        K.cyl(root, "steam_cap", (X1 - 0.6, Y1 - 0.6, ZW + 2.15), 0.22, 0.08, P['bronze'], segs=8)
        K.box(root, "bucket_stand", (X1 + 0.7, Y0 + 0.6, 0.35), (0.6, 0.6, 0.7), P['cedar'], col=True)
        for i in range(3):
            K.cyl(root, "oke%d" % i, (X1 + 0.7, Y0 + 0.6, 0.78 + i * 0.16), 0.2 - i * 0.02, 0.15, P['cedar_lt'], segs=10)
    elif v == 'shimo':
        S2.snow_drift(root, "drift_l", (X0 - T / 2, Y1), (X0 - T / 2, Y0), 0.0, 0.8, 0.55, P['snow'], out=(-1, 0), seed=2)
        S2.snow_drift(root, "drift_b", (X1, Y1 + T / 2), (X0, Y1 + T / 2), 0.0, 0.9, 0.6, P['snow'], out=(0, 1), seed=3)
        V.lean_to(root, P, "woodshed", X1 + T / 2, X1 + 1.6, Y0 + 0.8, Y1 - 0.6, b.ZF + 2.0, 1.7)
    elif v == 'tani':
        for i, x in enumerate((X0 + 0.5, X1 - 0.5)):
            K.cyl(root, "pot%d" % i, (x, Y0 - 0.55, 0.22), 0.24, 0.44, P['clay'], segs=10)
            RK.bush(root, "potb%d" % i, (x, Y0 - 0.55, 0.42), 0.3, P, seed=i + 3)
        S2.quoins(root, "q_l", X0 - T / 2, Y0 - T / 2, b.ZF, b.ZF + b.H1, P['stone_dk'], sx=(-1, -1))
        S2.quoins(root, "q_r", X1 + T / 2, Y0 - T / 2, b.ZF, b.ZF + b.H1, P['stone_dk'], sx=(1, -1))
    elif v == 'nami':
        for i in range(3):
            K.cyl(root, "float%d" % i, (X1 + T / 2 + 0.12, Y0 + 0.8 + i * 0.5, b.ZF + 1.6 - (i % 2) * 0.3), 0.14, 0.2, P['red'], segs=10, axis='X')
        net = A.cloth(root, "netdry", 2.0, 1.4, 4, 3, [P['net']], origin=(0, 0, 0), thick=0.004)
        net.rotation_euler = (0, 0, math.pi / 2); net.location = (X1 + T / 2 + 0.06, (Y0 + Y1) / 2 + 0.6, b.ZF + 2.0)
        PH.beam(root, "net_rod", (X1 + T / 2 + 0.08, (Y0 + Y1) / 2 - 0.5, b.ZF + 2.03), (X1 + T / 2 + 0.08, (Y0 + Y1) / 2 + 1.7, b.ZF + 2.03),
                0.04, 0.04, P['wood_dk'])
        # kurutulan balık ipi (ön saçak altı)
        PH.beam(root, "fish_rod", (X0 + 0.3, Y0 - 0.5, b.ZF + 2.25), (X0 + 2.0, Y0 - 0.5, b.ZF + 2.25), 0.03, 0.03, P['wood_dk'])
        for i in range(5):
            fo = K.box(root, "fish%d" % i, (X0 + 0.5 + i * 0.35, Y0 - 0.5, b.ZF + 2.0), (0.1, 0.03, 0.4), P['fishm'])
            an.sway("fish%d" % i, (X0 + 0.5 + i * 0.35, Y0 - 0.5, b.ZF + 2.24), [fo], amp=(6.0, 3.0), k=(1, 1), phase=(i * 0.9, i * 0.5), length=0.24)


def porch_deck(root, P, b, depth=1.4):
    """Kazıklı evlerin ön sundurma döşemesi (kapı önü)."""
    X0, X1, Y0 = b.X0 - T / 2, b.X1 + T / 2, b.Y0 - T / 2
    S2.deck(root, "porch", X0, X1, Y0 - depth, Y0, b.ZF, [P['wood'], P['wood_lt']], along='X', col=True)
    for i, x in enumerate((X0 + 0.15, X1 - 0.15)):
        K.box(root, "porch_st%d" % i, (x, Y0 - depth + 0.15, (b.ZF - 0.5) / 2), (0.22, 0.22, b.ZF + 0.5), P['wood_dk'], col=True)
    return Y0 - depth


# ====================================================================== türler
def make(name, v, kind, form='c1', seed=1, group="kucuk_koyler"):
    root, P, an, cx = V.setup(name, v, group)
    S = P['S']
    fn = {'house': house, 'player_home': player_home, 'food': food, 'shop': shop, 'inn': inn}[kind]
    door, b = fn(root, P, an, v, form, seed, name)
    village_life(root, an, P, b, v, seed)
    return V.finish(root, name, an, cx, door)


def _roof_axis(v, W, D):
    return 'X' if W >= D else 'Y'


def house(root, P, an, v, form, seed, name):
    S = P['S']
    W, D, fl = {'c1': (7.0, 6.0, 1), 'c2': (6.0, 7.0, 2), 'L': (8.0, 6.0, 1), 'long': (10.0, 5.5, 1), 'tall': (7.0, 6.5, 2)}[form]
    zf = S['zf']
    Y0 = 1.4 if not S.get('stilt') else (1.6 + zf * 2.2 + (1.4 if form == 'long' else 0.0))
    b = V.B(root, P, an, "h", -W / 2, W / 2, Y0, Y0 + D, floors=fl, seed=seed)
    du = {'c1': W * 0.35, 'c2': W * 0.5, 'L': W * 0.3, 'long': W * 0.5, 'tall': W * 0.62}[form] + T / 2
    dpos = b.door('f', du, 1.0 if form != 'long' else 1.6, 2.0, kind='shoji' if v in ('kusa', 'yu') and form == 'long' else 'leaf')
    b.auto_windows('f', skip=((du, 1.0),))
    b.auto_windows('b', step=3.0)
    b.auto_windows('l', step=3.0); b.auto_windows('r', step=3.0)
    if fl > 1:
        b.auto_windows('f', floor=2, z0=0.9, step=2.2, w=0.9, h=0.9)
        b.auto_windows('b', floor=2, z0=0.9, step=3.0, w=0.9)
        b.auto_windows('l', floor=2, z0=0.9, step=3.5, w=0.8); b.auto_windows('r', floor=2, z0=0.9, step=3.5, w=0.8)
    b.build()
    ax = 'Y' if form == 'c2' else 'X'
    zt = b.roof(axis=ax, kind='gable' if (v == 'kusa' and form in ('tall', 'c2')) else None)
    b.chimney(b.X1 - 1.2, b.Y1 - 1.3, zt + 0.5)
    yfront = None
    if S.get('stilt'):
        yfront = porch_deck(root, P, b, depth=1.4 if form != 'long' else 2.6)
        b.front_steps(du, 1.0, y=yfront)
    else:
        b.front_steps(du, 1.0)
    if form == 'L':                 # arka-sağ kanat (alçak, beşik Y)
        w = V.B(root, P, an, "wing", b.X1 + T, b.X1 + T + 3.6, b.Y0 + 2.0, b.Y1 + 1.2, floors=1, H1=2.4, seed=seed + 5)
        w.window('r', 2.0, 0.95, 1.0, 0.9); w.window('b', 1.9, 0.95, 1.0, 0.9)
        w.door('f', 1.8, 0.9, 1.9)
        w.build(); w.roof(axis='Y', ov=0.5, tag="wroof")
        if not S.get('stilt'):
            w.front_steps(1.8, 0.9)
        else:
            K.box(root, "wing_step", (w.X0 + 1.8 - T / 2, w.Y0 - 0.6, w.ZF / 2), (1.0, 0.8, w.ZF), P['stone'], col=True)
    elif form == 'long':           # ön sundurma (engawa + saçak)
        if not S.get('stilt'):
            S2.deck(root, "engawa", b.X0 - T / 2, b.X1 + T / 2, b.Y0 - T / 2 - 1.1, b.Y0 - T / 2, S['zf'], [P['wood'], P['wood_lt']], along='X')
        V.canopy(root, P, "veranda", 0.0, b.Y0 - T / 2, W + T, 1.5, b.ZF + 2.35, pitch=18)
    elif form == 'c1':
        if v != 'shimo':
            V.lean_to(root, P, "woodshed", b.X0 - T / 2, b.X0 - 1.6, b.Y0 + 0.8, b.Y1 - 0.5, b.ZF + 2.2, 1.8)
        V.laundry(root, an, P, "laundry", (b.X1 + 0.8, b.Y1 + 1.2), (b.X1 + 3.4, b.Y1 + 1.2), 1.9, n_=3, seed=seed)
    elif form == 'tall':
        V.balcony(root, P, "bal", b, b.ZF + b.H1, depth=1.0, rail_m=S.get('rail'))
        V.canopy(root, P, "dcan", b.X0 - T / 2 + du, b.Y0 - T / 2, 1.8, 0.9, b.ZF + 2.4, post=False)
    elif form == 'c2':
        V.canopy(root, P, "dcan", b.X0 - T / 2 + du, b.Y0 - T / 2, 2.0, 1.0, b.ZF + 2.4, post=False)
    return dpos, b


def player_home(root, P, an, v, form, seed, name):
    """Oyuncu evi: köyün en bakımlı evi; iki kanatlı kapı, sundurma + iki fener, aile levhası, bahçe çiti, basamak taşı yolu,
    yan kanat (mutfak, baca) — iç mekânla aynı düzen: giriş / oturma / yatak (üst kat) / mutfak köşesi."""
    S = P['S']
    W, D = 8.5, 7.0
    zf = S['zf']
    Y0 = 3.2 if not S.get('stilt') else 3.4 + zf * 2.2
    b = V.B(root, P, an, "ph", -W / 2, W / 2, Y0, Y0 + D, floors=2, H1=2.8, H2=2.5, seed=seed)
    du = W * 0.42 + T / 2
    dm = {'oto': 'purple', 'yu': 'cedar_lt', 'taki': 'wood', 'tani': 'wood'}.get(v, 'wood_lt')
    dm = P[dm]
    dpos = b.door('f', du, 1.6, 2.2, kind='double', m=dm)
    b.window('f', du - 2.3, 0.9, 1.3, 1.0); b.window('f', du + 2.6, 0.9, 1.3, 1.0)
    b.auto_windows('b', step=2.8); b.auto_windows('l', step=3.0); b.auto_windows('r', step=3.0)
    b.auto_windows('f', floor=2, z0=0.85, step=2.4, w=1.1, h=1.0)
    b.auto_windows('b', floor=2, z0=0.85, step=3.0, w=1.0)
    b.window('l', 3.6, 0.85, 1.0, 1.0, floor=2); b.window('r', 3.6, 0.85, 1.0, 1.0, floor=2)
    b.build()
    zt = b.roof(axis='X', ov=0.75)
    # mutfak kanadı (sağ, alçak) + ocak bacası
    w = V.B(root, P, an, "kit", b.X1 + T, b.X1 + T + 3.4, b.Y0 + 1.6, b.Y1 - 0.4, floors=1, H1=2.5, seed=seed + 3)
    w.window('f', 1.7, 1.0, 1.0, 0.8); w.window('r', 2.4, 1.0, 1.2, 0.8); w.window('b', 1.7, 1.0, 0.8, 0.7)
    w.build()
    wz = w.roof(axis='Y', ov=0.5, tag="kroof", kind='gable' if S['roof'] == 'thatch' else None)
    w.chimney((w.X0 + w.X1) / 2 + 0.3, w.Y1 - 1.0, wz + 0.6)
    # giriş: sundurma + fenerler + aile levhası + basamak
    xd = dpos[0]; yw = b.Y0 - T / 2
    if S.get('stilt'):
        yfront = porch_deck(root, P, b, depth=1.8)
        V.canopy(root, P, "ent", xd, yw, 3.3, 1.7, b.ZF + 2.55, pitch=24)
        b.front_steps(du, 1.6, y=yfront)
        ystart = yfront - zf * 2.2 - 0.3
    else:
        V.canopy(root, P, "ent", xd, yw, 3.3, 1.5, b.ZF + 2.55, pitch=24)
        RK.block(root, "ent_pad", xd - 1.4, xd + 1.4, yw - 1.6, yw, -0.3, S['zf'] * 0.5, P['stone'])
        b.front_steps(du, 1.6)
        ystart = yw - 2.0
    V.lantern_pair(root, an, P, "ent_l", (xd - 1.02, xd + 1.02), yw - (1.5 if not S.get('stilt') else 1.7) + 0.25, b.ZF + 2.42)
    V.sign_board(root, P, "nameplate", (xd + 1.25, yw - 0.07, b.ZF + 1.55), 0.32, 0.8, "家", vertical=True)
    V.sign_board(root, P, "crest", (xd, yw - 0.22, b.ZF + 2.56), 0.5, 0.36, CREST[v], m_bd=P['wood_lt'])
    V.stepping_path(root, "path", xd, ystart, 0.2, P)
    fy = 0.6
    V.low_fence(root, "fence_l", [(b.X0 - 0.6, b.Y0 + 1.0), (b.X0 - 0.6, fy), (xd - 1.0, fy)], P)
    V.low_fence(root, "fence_r", [(xd + 1.0, fy), (b.X1 + 1.0, fy)], P)
    V.bushes(root, "bush", [(b.X0 + 0.6, fy + 0.7), (b.X0 + 1.8, fy + 0.9), (b.X1 - 0.8, fy + 0.8)], P, seed=seed)
    # yan bahçede çamaşır ipi (Y boyunca değil X: arka)
    V.laundry(root, an, P, "laundry", (b.X0 + 0.5, b.Y1 + 1.5), (b.X0 + 3.6, b.Y1 + 1.5), 1.9, n_=3, seed=seed + 4)
    RK.jar(root, "rainjar", (b.X0 - 0.5, b.Y0 + 0.3, 0.0 if not S.get('stilt') else 0.0), P)
    return (xd, yw, b.ZF), b


def food(root, P, an, v, form, seed, name):
    """Yemek yeri: önde servis tezgâhı (dışarıdan oturulur, tabureler), sürgülü kapı + noren, kırmızı fenerler, çatıda levha,
    arkada ocak (baca tam ocağın üstünde), yanda kırmızı örtülü bank."""
    S = P['S']
    W, D = 8.0, 6.5
    zf = S['zf']
    st = S.get('stilt')
    Y0 = 1.6 if not st else 2.0 + zf * 2.2 + 2.2
    b = V.B(root, P, an, "fd", -W / 2, W / 2, Y0, Y0 + D, floors=1, H1=2.9, seed=seed)
    L = W + T
    du = L * 0.78
    dpos = b.door('f', du, 1.4, 2.05, kind='shoji')
    b.opening('f', 0.5, L * 0.6, 0.95, 2.2)            # servis penceresi
    b.auto_windows('l', step=3.0); b.auto_windows('r', step=3.0); b.window('b', L * 0.3, 1.1, 0.9, 0.7)
    b.build()
    b.ceiling()
    zt = b.roof(axis='X', ov=0.8)
    b.chimney(b.X1 - 1.4, b.Y1 - 0.9, zt + 0.5)
    yw = b.Y0 - T / 2
    xs0 = b.X0 - T / 2 + 0.5; xs1 = b.X0 - T / 2 + L * 0.6
    # tezgâh: pencere eşiğinde dışa taşan tahta + iç tezgâh + kaseler
    K.box(root, "counter", ((xs0 + xs1) / 2, yw - 0.18, b.ZF + 0.95), (xs1 - xs0 + 0.2, 0.6, 0.07), P['wood_lt'], col=True)
    for i in range(4):
        x = xs0 + 0.5 + i * (xs1 - xs0 - 1.0) / 3
        PH.beam(root, "cbr%d" % i, (x, yw, b.ZF + 0.6), (x, yw - 0.4, b.ZF + 0.9), 0.05, 0.08, P['wood_dk'])
        K.cyl(root, "bowl%d" % i, (x, yw - 0.12, b.ZF + 1.02), 0.09, 0.07, P['clay'], segs=10)
    K.box(root, "counter_in", ((xs0 + xs1) / 2, yw + 0.5, b.ZF + 0.5), (xs1 - xs0, 0.6, 1.0), P['wood'], col=True)
    for i in range(3):
        K.cyl(root, "pot%d" % i, (xs0 + 0.6 + i * 1.2, yw + 1.8, b.ZF + 1.05), 0.22, 0.3, P['iron'], segs=10)
    K.box(root, "stove", (xs0 + 1.8, yw + 1.8, b.ZF + 0.45), (3.2, 0.8, 0.9), P['stone'], col=True)
    K.box(root, "stove_fire", (xs0 + 1.8, yw + 1.39, b.ZF + 0.3), (2.6, 0.04, 0.3), P['ember'])
    # tezgâh noren (servis penceresinin üstü) + kapı noreni
    V.noren(root, an, P, "noren_c", ((xs0 + xs1) / 2, yw - 0.14, b.ZF + 2.15), xs1 - xs0 - 0.2, 0.55, S['noren'], n_=4)
    V.noren(root, an, P, "noren_d", (dpos[0], yw - 0.14, b.ZF + 2.1), 1.4, 0.75, P['red'] if v != 'yu' else P['curtain'], n_=3)
    # tabureler
    floor_z = 0.0
    if st:
        yfront = porch_deck(root, P, b, depth=2.4)
        b.front_steps(du, 1.4, y=yfront)
        floor_z = b.ZF
    else:
        b.front_steps(du, 1.4)
    for i in range(4):
        x = xs0 + 0.5 + i * (xs1 - xs0 - 1.0) / 3
        V.stool(root, "stool%d" % i, (x, yw - 0.85, floor_z), P, h=b.ZF - floor_z + 0.62)
    # çatı levhası (mahya önünde, iki dikme üstünde)
    V.sign_board(root, P, "roofsign", (0.0, yw - 0.85, b.ZW + 0.55), 2.6, 0.75, FOOD[v])
    for s in (-1, 1):
        PH.beam(root, "rs_post%d" % s, (s * 1.0, yw - 0.8, b.ZW - 0.15), (s * 1.0, yw - 0.8, b.ZW + 0.2), 0.08, 0.08, P['wood_dk'])
    V.lantern_pair(root, an, P, "red_l", (xs0 + 0.2, dpos[0] + 0.95), yw - 0.55, b.ZF + 2.35, red=True)
    V.bench(root, "bench", (b.X1 + 1.2, b.Y0 + 1.5, 0.0), 1.8, P, cloth=P['red'], yaw=math.pi / 2)
    if not st:
        # bank gölgeliği: kâğıt şemsiye
        K.cyl(root, "umb_pole", (b.X1 + 1.9, b.Y0 + 1.5, 1.1), 0.03, 2.2, P['wood_dk'], segs=6)
        K.cyl(root, "umb", (b.X1 + 1.9, b.Y0 + 1.5, 2.25), 1.2, 0.35, P['red'], segs=16, r2=0.06)
    # menü tahtaları (servis penceresi yanı)
    for i, x in enumerate((xs1 + 0.15, xs1 + 0.45)):
        K.box(root, "menu%d" % i, (x, yw - 0.06, b.ZF + 1.6), (0.22, 0.03, 0.6), P['sign_bd'])
    return (dpos[0], yw, b.ZF), b


def shop(root, P, an, v, form, seed, name):
    """Dükkân: ön cephe tamamen açılır (yukarı kalkmış kepenk), içeride basamaklı teşhir rafı + mallar, önde sergi tezgâhı,
    bez gölgelik (dikmeli sundurma), kola asılı sallanan tabela. Üstte dükkân sahibinin evi (2. kat)."""
    S = P['S']
    W, D = 7.0, 6.0
    zf = S['zf']
    st = S.get('stilt')
    Y0 = 2.4 if not st else 2.4 + zf * 2.2 + 1.8
    b = V.B(root, P, an, "sh", -W / 2, W / 2, Y0, Y0 + D, floors=2, H1=2.8, H2=2.3, seed=seed)
    L = W + T
    b.opening('f', 0.55, L - 0.55, 0.0, 2.3)
    b.auto_windows('l', step=3.0); b.auto_windows('r', step=3.0); b.auto_windows('b', step=3.0)
    b.auto_windows('f', floor=2, z0=0.7, step=2.3, w=1.0, h=0.9)
    b.auto_windows('l', floor=2, z0=0.8, step=3.5, w=0.8)
    b.build()
    RK.block(root, "sh_mid", b.X0, b.X1, b.Y0, b.Y1, b.ZF + b.H1 - 0.12, b.ZF + b.H1, P['wood_dk'], col=False)
    zt = b.roof(axis='X', ov=0.7)
    yw = b.Y0 - T / 2
    # kalkık kepenk (lentonun altında öne açılı ızgara pano)
    K.box(root, "shutter", (0.0, yw - 0.45, b.ZF + 2.45), (L - 1.2, 0.95, 0.06), P['wood'], rot=(math.radians(-18), 0, 0))
    for s in (-1, 1):
        PH.beam(root, "sh_prop%d" % s, (s * (L / 2 - 0.8), yw - 0.85, b.ZF + 2.3), (s * (L / 2 - 0.8), yw - 0.05, b.ZF + 1.6), 0.05, 0.05, P['wood_dk'])
    # içeride basamaklı teşhir rafı (arka duvar) + mallar
    ib = b.Y1 - T / 2
    for k in range(3):
        K.box(root, "tier%d" % k, (0.0, ib - 0.35 - k * 0.0, b.ZF + 0.4 + k * 0.55), (W - 1.0, 0.7 - k * 0.15, 0.06), P['wood_lt'], col=k == 0)
        K.box(root, "tier_back%d" % k, (0.0, ib - 0.05, b.ZF + 0.4 + k * 0.55), (W - 1.0, 0.06, 0.55), P['wood_dk'])
    RK.colonly_box(root, "tier_col", (0.0, ib - 0.4, b.ZF + 0.75), (W - 1.0, 0.8, 1.5))
    rnd = random.Random(seed)
    for k in range(3):
        for i in range(7):
            x = -W / 2 + 0.8 + i * (W - 1.6) / 6
            z = b.ZF + 0.43 + k * 0.55
            g = rnd.choice(('roll', 'jar', 'box'))
            if g == 'roll':
                K.cyl(root, "g%d_%d" % (k, i), (x, ib - 0.35, z + 0.1), 0.1, 0.5, rnd.choice((P['goods1'], P['goods2'], P['goods3'])), segs=8, axis='Y')
            elif g == 'jar':
                K.cyl(root, "g%d_%d" % (k, i), (x, ib - 0.35, z + 0.14), 0.12, 0.28, P['clay'], segs=10)
            else:
                K.box(root, "g%d_%d" % (k, i), (x, ib - 0.35, z + 0.1), (0.3, 0.25, 0.2), P['wood'])
    # ön sergi tezgâhı (dışarıda) + sepetler
    floor_z = 0.0
    if st:
        yfront = porch_deck(root, P, b, depth=2.0)
        b.front_steps(L * 0.5, 1.2, y=yfront)
        floor_z = b.ZF
        tx = -1.8
    else:
        b.front_steps(L * 0.5, 2.0)
        tx = -1.9
    for j, xx in enumerate((tx, -tx)):
        K.box(root, "stand%d" % j, (xx, yw - 0.75, floor_z + 0.45), (1.8, 0.8, 0.9), P['wood'], col=True)
        K.box(root, "stand_top%d" % j, (xx, yw - 0.8, floor_z + 0.92), (1.9, 0.9, 0.05), P['wood_lt'], rot=(math.radians(-8), 0, 0))
        for i in range(3):
            c = (xx - 0.55 + i * 0.55, yw - 0.8, floor_z + 1.0)
            K.cyl(root, "basket%d_%d" % (j, i), c, 0.22, 0.14, P['thatch'] if 'thatch' in P else P['wood_lt'], segs=12, r2=0.17)
            m = {'kusa': P.get('herb', P['veg2']), 'shimo': P['fishm'], 'nami': P['fishm'], 'tani': P['fishm'], 'oto': P['veg']}.get(v, P['veg2'])
            K.cyl(root, "goods%d_%d" % (j, i), (c[0], c[1], c[2] + 0.09), 0.18, 0.08, m if i != 1 else P['veg'], segs=10)
    # gölgelik + tabela
    V.canopy(root, P, "awn", 0.0, yw, L + 0.2, 1.6, b.ZF + 2.65, pitch=16)
    hx = b.X1 + T / 2 + 0.05
    PH.beam(root, "sign_arm", (hx, yw - 0.1, b.ZF + 3.6), (hx, yw - 1.0, b.ZF + 3.6), 0.07, 0.07, P['wood_dk'])
    PH.beam(root, "sign_brace", (hx, yw - 0.1, b.ZF + 3.0), (hx, yw - 0.8, b.ZF + 3.58), 0.05, 0.05, P['wood_dk'])
    V.hang_sign(root, an, P, "hsign", (hx, yw - 0.75, b.ZF + 3.58), 0.5, 1.0, SHOP[v], phase=0.5)
    V.sign_board(root, P, "shopsign", (0.0, yw - 0.06, b.ZF + 2.95), 2.4, 0.5, SHOP[v])
    return (0.0, yw, b.ZF), b


def inn(root, P, an, v, form, seed, name):
    """Han (宿): 2 katlı uzun gövde, ortada iki kanatlı giriş + geniş sundurma + noren, üst katta boydan balkon ve
    havalanan futonlar, yanda dikey 宿 levhası, arkada banyo kazanı bacası, kapı önünde bank + fenerler."""
    S = P['S']
    W, D = 12.0, 8.0
    zf = S['zf']
    st = S.get('stilt')
    Y0 = 2.8 if not st else 2.6 + zf * 2.2 + 1.8
    b = V.B(root, P, an, "inn", -W / 2, W / 2, Y0, Y0 + D, floors=2, H1=2.9, H2=2.6, seed=seed)
    L = W + T
    dpos = b.door('f', L / 2, 1.8, 2.2, kind='shoji' if v in ('yu', 'kusa', 'oto') else 'double')
    for u in (L * 0.17, L * 0.34, L * 0.66, L * 0.83):
        b.window('f', u, 0.9, 1.2, 1.0)
    b.auto_windows('b', step=2.6); b.auto_windows('l', step=2.8); b.auto_windows('r', step=2.8)
    for u in (L * 0.15, L * 0.38, L * 0.62, L * 0.85):
        b.opening('f', u - 0.7, u + 0.7, b.H1 + 0.0, b.H1 + 2.1)      # balkona açılan sürgü kapılar
        b.wins.append(('door', 'f', u, 1.4, 2.0, 'shoji', None, None, b.H1))
    b.auto_windows('b', floor=2, z0=0.85, step=2.6, w=1.0)
    b.auto_windows('l', floor=2, z0=0.85, step=3.0, w=0.9); b.auto_windows('r', floor=2, z0=0.85, step=3.0, w=0.9)
    b.build()
    zt = b.roof(axis='X', ov=0.8)
    b.chimney(b.X1 - 1.0, b.Y1 - 1.0, zt + 0.8, stove=False)
    yw = b.Y0 - T / 2
    ybal = V.balcony(root, P, "bal", b, b.ZF + b.H1, depth=1.2, rail_m=S.get('rail'))
    # futonlar korkuluğa atılmış (korkuluğun üst kirişinden dışa sarkar)
    for i, x in enumerate((-4.2, -1.6, 2.0, 4.4)):
        m = P['futon'] if i % 2 == 0 else P['futon2']
        top = (x, ybal - 0.06, b.ZF + b.H1 + 1.1)
        o = A.cloth(root, "futon%d" % i, 1.4, 1.0, 3, 3, [m], origin=top, thick=0.04)
        an.sheet("futon%d" % i, o, (x - 0.7, top[1], top[2]), (x + 0.7, top[1], top[2]), 1.0, cols=2, nseg=2, amp=4.0, k=1, lag=0.4,
                 col_lag=0.3 + i * 0.5)
    # giriş
    if st:
        yfront = porch_deck(root, P, b, depth=1.8)
        b.front_steps(L / 2, 1.8, y=yfront)
    else:
        b.front_steps(L / 2, 1.8)
    V.noren(root, an, P, "noren", (0.0, yw - 0.14, b.ZF + 2.15), 1.8, 0.8, S['noren'], n_=3)
    V.sign_board(root, P, "noren_sign", (0.0, yw - 0.07, b.ZF + 2.5), 1.4, 0.4, "宿")
    V.sign_board(root, P, "vsign", (b.X0 - T / 2 - 0.15, yw - 0.5, 2.9), 0.55, 2.4, "宿" + CREST[v], vertical=True)
    K.box(root, "vsign_post", (b.X0 - T / 2 - 0.15, yw - 0.45, 1.0), (0.14, 0.14, 2.0), P['wood_dk'], col=True)
    V.lantern_pair(root, an, P, "lan", (-1.4, 1.4), ybal - 0.15, b.ZF + b.H1 - 0.25)
    V.bench(root, "bench", (-3.6, yw - 1.0 - (zf * 2.2 if st else 0.0), 0.0 if not st else 0.0), 1.8, P, cloth=S['noren'])
    for i, x in enumerate((3.3, 3.9)):
        RK.jar(root, "jar%d" % i, (x, yw - 0.9 - (zf * 2.2 if st else 0.0), 0.0), P, h=0.55, r=0.2)
    return (0.0, yw, b.ZF), b


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = [x for x in a if not x.startswith("--")]
    make(a[0], a[1], a[2], form=a[3] if len(a) > 3 else 'c1', seed=int(a[4]) if len(a) > 4 else 1)
