"""Canavar pelerini (1. hâl: kabarcıklı örtü, 2. hâl: kemikli karanlık beden) hareketleri, 10 canavar + bütün modlara SAKİN duruş; 60 kare/sn.
blender -b --factory-startup -P pelerin_hareket.py -- <canavar,..|hep|sakin> [pafta|yok]   -> godot/data/anim/tai_mod_<ad>.json
adlar: o1d / o2d dövüş duruşu, o1s / o2s sakin duruş, o1y / o1k / o2y / o2k yürüme / koşu, o1_<c>_<n> / o2_<c>_<n> kombo, cms_<ad> modların sakin duruşu
Kaynak: _tmp/ref/cloak (Naruto dört kuyruk, Yugito, Yagura, Rōshi, Han, Utakata, Fū, Bee, Gaara). Eller yere basınca: Lw/Rw yer hedefi, Lg/Rg ağırlığı."""
import sys, math, json, os
KOK_ = "D:/Naruto 3D Game/plan/blender/anim/bary_dovus.py"; ARG = sys.argv[sys.argv.index("--") + 1:]
s = open(KOK_, encoding="utf8").read(); i0 = s.index("M = {}\n"); i1 = s.index("# ================================================================ örnekleme"); i2 = s.index("SEC = list(M)")
sys.argv = sys.argv[:sys.argv.index("--") + 1] + ["yok", "yok"]; exec(compile(s[:i0] + "M = {}\n" + s[i1:i2], "motor", "exec"))
G.update(Lg=0., Rg=0., Lw=(.22, .075, .5), Rw=(-.22, .075, .5)); poz0, ornek0 = poz, ornek
def yere(O):   # yere basan el: omuzdan bileğe vektörü yer hedefinden bul
    n = len(O["h"]); O["L"] = np.array(O["L"], float); O["R"] = np.array(O["R"], float)
    for i in range(n):
        for s_ in "LR":
            w = float(O[s_ + "g"][i][0])
            if w <= .001: continue
            v0 = O[s_][i].copy()
            for _ in range(3):
                X = poz0(O, i)[1]; T = Vector(O[s_ + "w"][i]) * OS; d = (T - X[s_ + "UA"]) / KOL; d = d * min(1., .975 / max(.01, d.length)); O[s_][i] = v0 * (1 - w) + np.array(d) * w
    return O
def ornek(mv):
    if isinstance(mv, tuple) and mv[0] == "dongu": return mv[1:]
    eff, hit, uz, tur, ks, B = mv; G0 = {**G, **B}; T = [0.]; S = [dict(G0)]
    for t, q in ks: T.append(t); S.append({**S[-1], **q})
    son = dict(G0); son["rt"] = S[-1]["rt"]
    for a in ACI: son[a] = G0[a] + 360 * tur
    T.append(uz); S.append(son); t = np.minimum(np.arange(int(round(uz * FPS)) + 1) / FPS, uz); O = {a: pchip(T, [np.atleast_1d(x[a]) for x in S], t) for a in G0}
    for a, tau in (("cy", .010), ("hd", .022), ("l", .010), ("hp", .025)):   # göğüs kalçayı, baş göğsü gecikmeli izler
        y = O[a].copy()
        for i in range(1, len(t)): y[i] = y[i - 1] + (O[a][i] - y[i - 1]) * (1 - math.exp(-1 / FPS / tau))
        w = np.clip((uz - t) / .10, 0, 1)[:, None]; O[a] = y * w + O[a] * (1 - w)
    z = t - hit; sn = np.where(z >= 0, np.exp(-z * 22) * np.sin(z * 85), 0)[:, None]; O["h"] = O["h"] + sn * [0, -.012, -.014]; return t, yere(O), eff, hit, uz
def dongu(T, f):   # f(p 0..1) -> anahtar sözlüğü; ilk = son kare
    n = int(round(T * FPS)); t = np.arange(n + 1) / FPS; K = [{**G, **f((i % n) / n)} for i in range(n + 1)]
    return ("dongu", t, yere({a: np.array([np.atleast_1d(np.array(q[a], float)) for q in K]) for a in G}), "wriR", t[n // 2], t[-1])
SN = lambda p, h=1, f=0.: math.sin(2 * math.pi * (h * p + f))
def soluk(T, B, **A):   # nefes alan duruş: A[kanal] = [(genlik, kat, faz)..] ; vektör kanalda genlik üçlüdür
    def f(p):
        q = dict(B)
        for a, L in A.items():
            for g, h, z in L: b = q.get(a, G[a]); q[a] = tuple(x + y * SN(p, h, z) for x, y in zip(b, g)) if isinstance(b, tuple) else b + g * SN(p, h, z)
        return q
    return dongu(T, f)
def ayna(v): return (-v[0], v[1], v[2])
HZ = {}
def adim(ad, T, B, st, kalk, pay=.55, ben=.03, sal=6, el=None, faz=(0., .5, .5, 0.), yanx=(.13, .24), oz=(0., .62), egil=3, topuk=46, havada=0.):
    """T süre, st adım boyu, kalk ayak kalkışı, pay yerde kalma oranı; el: None = eller yerde, değilse (öne, arkaya) kol savuruşu. faz: sol ayak, sağ ayak, sol el, sağ el"""
    HZ[ad] = round(st * OS / (pay * T), 3)
    def iz(p, bas):   # -> (z, y, topuk açısı)
        p = p % 1.
        if p < pay: u = p / pay; return st * (.5 - u), 0., topuk * max(0, u - .6) / .4
        u = (p - pay) / (1 - pay); e = u * u * (3 - 2 * u); return st * (-.5 + e), kalk * math.sin(math.pi * u), topuk * (1 - u) ** 1.5
    def f(p):
        q = dict(B); h = q.get("h", (0, 0, 0)); q["h"] = (h[0] + .02 * SN(p, 1, .1), h[1] + ben * SN(p, 2 if faz[0] != faz[1] and abs(faz[0] - faz[1]) > .3 else 1, .15), h[2])
        q["hy"] = q.get("hy", 0) + sal * SN(p, 1, .25); q["cy"] = q.get("cy", 0) - sal * 1.1 * SN(p, 1, .22); q["r"] = q.get("r", 0) + sal * .4 * SN(p, 1, .0); q["l"] = q.get("l", 0) + egil * SN(p, 2 if abs(faz[0] - faz[1]) > .3 else 1, .4); q["hd"] = q.get("hd", 0) + sal * .25 * SN(p, 1, .3)
        for s_, sg, i in (("l", 1, 0), ("r", -1, 1)):
            z, y, to = iz(p + faz[i], 0); q[s_ + "f"] = (sg * yanx[0], havada + y, oz[0] + z); q[s_ + "h"] = to if havada == 0 else 50; q[s_ + "y"] = sg * 8
        for s_, sg, i in (("L", 1, 2), ("R", -1, 3)):
            if el is None: z, y, _ = iz(p + faz[i], 0); q[s_ + "w"] = (sg * yanx[1], .075 + y * .9, oz[1] + z * .9); q[s_ + "g"] = 1.; q[s_ + "e"] = (sg * .8, .1, -.6)
            else: u = .5 + .5 * SN(p + faz[i], 1, .25); q[s_] = tuple(a * u + b * (1 - u) for a, b in zip(el[0], el[1])); q[s_] = (sg * q[s_][0], q[s_][1], q[s_][2]); q[s_ + "g"] = 0.
        return q
    return dongu(T, f)
# ================================================================ duruş tabanları
def D(**q): return {**dict(hy=0, cy=0, l=0, r=0, pp=0, pr=0, hd=0, hp=0, h=(0, 0, 0), lf=(.12, 0, .06), rf=(-.12, 0, -.06), ly=14, ry=-14, lh=0, rh=0, L=(.32, -.88, .10), R=(-.32, -.88, .10), Le=(.6, -.1, -.8), Re=(-.6, -.1, -.8)), **q}
def Q(y=-.42, l=84, pp=46, x=.23, z=.50, fx=.19, fz=-.12, hp=-2, **q): return {**D(h=(0, y, -.10), l=l, pp=pp, hp=hp, lf=(fx, 0, fz + .06), rf=(-fx, 0, fz - .06), ly=20, ry=-20, lh=38, rh=42, Lw=(x, .075, z), Rw=(-x, .075, z - .04), Lg=1., Rg=1., Le=(.9, .2, -.4), Re=(-.9, .2, -.4)), **q}
BO1 = {   # 1. hâl dövüş duruşu: yarı insan yarı canavar
 "shukaku": D(hy=-24, cy=-30, l=22, h=(0, -.20, .02), lf=(.20, 0, .20), rf=(-.22, 0, -.16), L=(.38, -.62, .42), R=(-.55, -.72, .16), hp=-6),
 "matatabi": D(hy=-18, cy=-10, l=40, pp=18, h=(0, -.36, -.02), lf=(.15, 0, .24), rf=(-.17, 0, -.22), rh=30, L=(.18, -.30, .72), R=(-.30, -.05, .42), Le=(.8, .1, -.5), Re=(-.8, .4, -.4), hp=-10),
 "isobu": D(l=26, h=(0, -.30, 0), lf=(.25, 0, .10), rf=(-.25, 0, -.06), L=(.30, -.18, .52), R=(-.30, -.24, .48), Le=(.9, .1, -.2), Re=(-.9, .1, -.2), hp=6),
 "son_goku": D(hy=-10, cy=-6, l=34, pp=12, h=(0, -.32, 0), lf=(.26, 0, .12), rf=(-.27, 0, -.12), ly=30, ry=-34, L=(.42, -.80, .34), R=(-.44, -.80, .30), Le=(.9, .2, -.3), Re=(-.9, .2, -.3), hp=-12),
 "kokuo": D(hy=-44, cy=-40, l=6, h=(0, -.10, -.04), lf=(.05, .05, .24), rf=(-.10, 0, -.20), lh=34, L=(.24, -.42, .46), R=(-.26, -.60, .24), hp=8, hd=-16),
 "saiken": D(hy=-8, cy=6, l=16, r=6, h=(.03, -.22, 0), lf=(.20, 0, .12), rf=(-.20, 0, -.12), L=(.46, -.58, .34), R=(-.40, -.76, .28), Le=(.5, .4, -.7), Re=(-.5, .4, -.7), hp=4),
 "chomei": D(hy=-24, cy=-20, l=12, h=(0, .02, 0), lf=(.08, .10, .14), rf=(-.10, .06, -.16), lh=46, rh=54, L=(.34, -.30, .46), R=(-.38, -.42, .30), Le=(.9, .1, -.3), Re=(-.9, .1, -.3), hp=2),
 "gyuki": D(hy=-30, cy=-34, l=30, h=(0, -.24, .04), lf=(.18, 0, .28), rf=(-.24, 0, -.22), L=(.30, -.10, .50), R=(-.58, -.26, .02), Le=(.6, -.7, -.2), Re=(-.4, .6, -.7), hp=14),
 "kurama": D(hy=-12, cy=-14, l=52, pp=26, h=(0, -.42, -.04), lf=(.22, 0, .16), rf=(-.22, 0, -.18), rh=34, lh=10, Lw=(.16, .075, .52), Lg=1., R=(-.50, -.30, -.10), Re=(-.6, .7, -.3), Le=(.9, .1, -.3), hp=-12),
 "jubi": D(hy=-14, cy=-12, l=2, h=(0, .03, 0), lf=(.09, .04, .08), rf=(-.11, .03, -.08), lh=30, rh=34, L=(.48, -.60, .26), R=(-.52, -.56, .20), Le=(.6, .2, -.7), Re=(-.6, .2, -.7), hp=8)}
BO2 = {   # 2. hâl dövüş duruşu (referans kareleri): çoğu dört ayak, Utakata dik ve açık, Fū kanat üstünde, On Kuyruk dik
 "shukaku": D(l=48, pp=20, h=(0, -.26, -.02), lf=(.26, 0, .04), rf=(-.26, 0, -.12), Lw=(.40, .09, .46), Rw=(-.40, .09, .42), Lg=1., Rg=1., Le=(.9, .3, -.2), Re=(-.9, .3, -.2), hp=-10),
 "matatabi": Q(-.46, 82, 40, .15, .56, .15, -.10, -8), "isobu": Q(-.44, 78, 44, .32, .44, .25, -.06, 4), "son_goku": Q(-.36, 66, 30, .34, .42, .27, -.06, -6),
 "kokuo": Q(-.36, 90, 60, .16, .46, .15, -.20, -4), "saiken": D(l=6, h=(0, -.20, 0), lf=(.36, 0, .02), rf=(-.36, 0, -.04), ly=34, ry=-34, L=(.50, -.80, .16), R=(-.50, -.80, .14), hp=2),
 "chomei": D(l=30, pp=20, h=(0, .16, 0), lf=(.12, .26, -.16), rf=(-.14, .20, -.28), lh=64, rh=70, L=(.52, -.34, .40), R=(-.52, -.38, .36), Le=(.8, .4, -.3), Re=(-.8, .4, -.3), hp=-6),
 "gyuki": Q(-.40, 84, 46, .30, .46, .26, -.08, 8), "kurama": Q(-.45, 84, 46, .30, .50, .24, -.10, -8),
 "jubi": D(hy=-8, cy=-6, l=18, h=(0, -.12, 0), lf=(.20, 0, .10), rf=(-.22, 0, -.12), L=(.56, -.66, .20), R=(-.60, -.60, .14), Le=(.6, .4, -.6), Re=(-.6, .4, -.6), hp=10, hd=8)}
SO1 = {   # 1. hâl sakin
 "shukaku": D(l=8, h=(0, -.05, 0), L=(.30, -.86, .16), R=(-.42, -.84, .10), r=4, hp=6, hd=-10), "matatabi": D(l=6, hy=-14, cy=8, h=(-.03, -.03, 0), L=(.20, -.90, .06), R=(-.30, -.70, .22), hp=2, hd=12),
 "isobu": D(l=10, h=(0, -.04, 0), L=(-.06, -.52, .40), R=(.06, -.56, .42), Le=(.9, -.2, -.2), Re=(-.9, -.2, -.2), hp=14), "son_goku": D(l=12, h=(0, -.10, 0), lf=(.18, 0, .06), rf=(-.18, 0, -.04), L=(.40, -.86, .14), R=(-.40, -.86, .14), Le=(.8, .1, -.5), Re=(-.8, .1, -.5), hp=2),
 "kokuo": D(l=-3, L=(-.10, -.30, .34), R=(.10, -.36, .38), Le=(.9, -.4, -.1), Re=(-.9, -.4, -.1), hp=4), "saiken": D(l=4, r=-5, h=(.03, -.03, 0), L=(.30, -.90, .02), R=(-.22, -.92, .12), hp=8, hd=10),
 "chomei": D(l=-4, h=(0, .06, 0), lf=(.06, .06, .04), rf=(-.07, .08, -.06), lh=44, rh=50, L=(.10, -.70, -.30), R=(-.10, -.70, -.30), Le=(.8, .1, -.6), Re=(-.8, .1, -.6), hp=-6), "gyuki": D(l=2, h=(0, -.03, 0), lf=(.17, 0, .04), rf=(-.17, 0, -.04), L=(-.12, -.22, .38), R=(.14, -.28, .40), Le=(.9, -.3, .1), Re=(-.9, -.3, .1), hp=6, hd=-8),
 "kurama": D(l=20, h=(0, -.10, 0), lf=(.15, 0, .08), rf=(-.16, 0, -.08), L=(.36, -.84, .22), R=(-.38, -.84, .16), Le=(.8, .2, -.5), Re=(-.8, .2, -.5), hp=4), "jubi": D(l=-4, h=(0, .05, 0), lf=(.06, .05, .03), rf=(-.07, .06, -.04), lh=36, rh=40, L=(.40, -.78, .12), R=(-.40, -.78, .12), hp=8)}
SO2 = {   # 2. hâl sakin: avını bekleyen canavar
 "shukaku": D(l=34, pp=12, h=(0, -.14, 0), lf=(.24, 0, .04), rf=(-.24, 0, -.06), L=(.46, -.86, .10), R=(-.46, -.86, .10), Le=(.9, .2, -.2), Re=(-.9, .2, -.2), hp=4),
 "matatabi": Q(-.62, 50, 14, .10, .34, .19, .10, -2, lh=10, rh=10), "isobu": Q(-.56, 84, 50, .34, .42, .28, -.02, 10), "son_goku": Q(-.58, 38, 4, .20, .34, .28, .12, 2, lh=6, rh=6),
 "kokuo": Q(-.30, 92, 64, .13, .44, .14, -.22, 12), "saiken": D(l=14, h=(0, -.10, 0), lf=(.22, 0, .03), rf=(-.22, 0, -.03), L=(.36, -.90, .04), R=(-.36, -.90, .04), hp=18),
 "chomei": D(l=10, h=(0, .20, 0), lf=(.08, .20, -.04), rf=(-.09, .26, -.12), lh=60, rh=66, L=(.36, -.76, .12), R=(-.36, -.76, .12), hp=6), "gyuki": Q(-.52, 74, 36, .32, .42, .28, .0, 16), "kurama": Q(-.58, 60, 22, .16, .42, .21, .06, 4, lh=14, rh=14),
 "jubi": D(l=8, h=(0, -.04, 0), lf=(.15, 0, .04), rf=(-.16, 0, -.05), L=(.44, -.84, .06), R=(-.44, -.84, .06), hp=16)}
NEF = {"shukaku": 3.4, "matatabi": 2.2, "isobu": 3.6, "son_goku": 2.4, "kokuo": 2.6, "saiken": 3.8, "chomei": 1.6, "gyuki": 2.8, "kurama": 2., "jubi": 4.}
def nefes(b, B, sakin):
    T = NEF[b] * (1.35 if sakin else .8); g = .012 if sakin else .02; uc = b in ("chomei", "jubi") and B["lf"][1] > .02; A = dict(h=[((.006, g * (2.2 if uc else 1), 0), 1, 0.)], l=[(2.0 if sakin else 3.0, 1, .5)], hp=[(1.6, 1, .3)], hd=[(9 if sakin else 4, 1, .1)], cy=[(1.5, 1, .2)])
    if uc: A["lf"] = [((0, g * 2.2, 0), 1, .0)]; A["rf"] = [((0, g * 2.2, 0), 1, .04)]
    if b == "saiken": A["r"] = [(5, 1, .0)]
    if b == "matatabi": A["pr"] = [(3, 1, .2)]
    if not B.get("Lg"): A["L"] = [((.01, .02, .015), 1, .45)]
    if not B.get("Rg"): A["R"] = [((-.01, .02, .015), 1, .5)]
    if not sakin: A["h"].append(((0, .006, 0), 3, .2))
    return soluk(T, B, **A)
KY = {"shukaku": ((.45, -.78, .40), (.45, -.84, -.22)), "matatabi": ((.16, -.62, .60), (.26, -.74, -.40)), "isobu": ((.30, -.60, .46), (.34, -.76, .06)), "son_goku": ((.44, -.84, .30), (.44, -.86, -.20)), "kokuo": ((.20, -.50, .40), (.24, -.60, .04)), "saiken": ((.40, -.80, .30), (.42, -.84, -.16)), "chomei": ((.30, -.62, -.42), (.30, -.60, -.52)), "gyuki": ((.40, -.40, .48), (.52, -.62, -.30)), "kurama": ((.34, -.72, .52), (.40, -.66, -.44)), "jubi": ((.42, -.76, .14), (.44, -.78, .0))}
def yol(b):
    y1 = {**D(hp=0), "l": SO1[b]["l"] + 10, "h": (0, SO1[b]["h"][1] - .04, 0), "Le": BO1[b]["Le"], "Re": BO1[b]["Re"]}; k1 = {**y1, "l": 34 if b not in ("jubi", "kokuo", "gyuki") else {"jubi": 26, "kokuo": 14, "gyuki": 40}[b], "h": (0, -.13, 0), "hp": 0}; Tn = {"shukaku": 1.15, "saiken": 1.2, "isobu": 1.12, "jubi": 1.3, "matatabi": .92, "kokuo": .9}.get(b, 1.)
    uc = b == "chomei"; a, g = KY[b]; ge = (a[0], a[1] + .2, a[2] + .12)
    o = {"o1y": adim("o1y_" + b, Tn, y1, .52, .10, .60, .018, 7, (a, g), yanx=(.10, 0)), "o1k": adim("o1k_" + b, Tn * .62, k1, .95, .24, .40, .035, 9, (ge, g), yanx=(.10, 0), egil=2, topuk=60)}
    if uc or b == "jubi":   # süzülür: ayak yere değmez, bacaklar geride
        for ad, T, l in (("o1k", .9, 38), ("o2y", 1.4, 26), ("o2k", .9, 56)):
            if b == "jubi" and ad == "o2y": continue
            Bk = {**D(l=l, pp=l * .7, hp=-4, h=(0, .16, 0), lf=(.07, .24 + l * .003, -.16 - l * .005), rf=(-.09, .32 + l * .003, -.26 - l * .006), lh=66, rh=72, L=(.36, -.60, -.44), R=(-.36, -.60, -.46), Le=(.8, .4, -.3), Re=(-.8, .4, -.3))}
            HZ[ad + "_" + b] = 0.; o[ad] = soluk(T, Bk, h=[((.012, .03, 0), 1, 0.)], lf=[((0, .035, .02), 1, .1)], rf=[((0, .035, .02), 1, .55)], r=[(3, 1, .2)], L=[((.03, .03, 0), 1, .3)], R=[((-.03, .03, 0), 1, .3)])
        if uc: return o
    if b == "saiken":   # Utakata: dik, kayarak ilerler; koşuda gövde dalga
        o["o2y"] = adim("o2y_" + b, 1.3, {**BO2[b], "hp": 2}, .50, .05, .64, .02, 10, ((.50, -.78, .24), (.50, -.80, -.10)), yanx=(.20, 0)); o["o2k"] = adim("o2k_" + b, .74, {**BO2[b], "l": 44, "pp": 14, "h": (0, -.24, 0), "hp": -4}, 1.0, .16, .42, .03, 12, ((.40, -.40, -.60), (.44, -.30, -.70)), yanx=(.16, 0)); return o
    if b == "jubi": o["o2y"] = adim("o2y_" + b, 1.35, {**BO2[b], "hy": 0, "cy": 0, "hd": 0}, .54, .09, .62, .02, 6, ((.56, -.68, .26), (.58, -.66, -.06)), yanx=(.14, 0)); return o
    # dört ayak: yürüyüş çapraz, koşu canavara göre (kedi / tilki / boğa dörtnala, at tırıs, maymun yumruk üstünde)
    P = {"shukaku": (1.2, .46, .80, .60, "yum"), "matatabi": (.96, .46, .46, 1.05, "dort"), "isobu": (1.3, .40, .70, .66, "tir"), "son_goku": (1.05, .50, .58, .95, "yum"), "kokuo": (1.0, .50, .50, 1.0, "dort"), "gyuki": (1.15, .46, .56, .90, "dort"), "kurama": (.96, .52, .46, 1.10, "dort")}[b]
    B = Q(-.44, 84, 46, .20, .50, .17, -.10, -4) if not BO2[b].get("Lw") else dict(BO2[b]); x = B["Lw"][0]; fx = B["lf"][0]; z = B["Lw"][2]
    B = {**B, "hp": B["hp"] - 2, "hy": 0, "cy": 0}; o["o2y"] = adim("o2y_" + b, P[0], B, P[1], .10, .62, .014, 7, None, (0., .5, .25 + .5, .25), (fx * .85, x * .9), (-.10, z), 1.5, 40)
    if P[4] == "tir": o["o2k"] = adim("o2k_" + b, P[2], B, P[3], .14, .48, .025, 8, None, (0., .5, .5, 0.), (fx * .85, x * .9), (-.10, z), 2, 44)
    elif P[4] == "yum": o["o2k"] = adim("o2k_" + b, P[2], {**B, "h": (0, B["h"][1] + .05, -.06)}, P[3], .22, .42, .06, 5, None, (.0, .10, .50, .56), (fx, x), (-.02, z + .04), 9, 50)
    else: o["o2k"] = adim("o2k_" + b, P[2], {**B, "h": (0, B["h"][1] + .08, -.06), "pp": B["pp"] + 6}, P[3], .26, .34, .075, 4, None, (.0, .10, .48, .57), (fx * .7, x * .65), (-.10, z + .04), 11, 60)
    return o
exec(open("D:/Naruto 3D Game/plan/blender/anim/pelerin_kombo.py", encoding="utf8").read())
SEC = [] if ARG[0] == "sakin" else (list(BO1) if ARG[0] == "hep" else ARG[0].split(",")); HEP = {}
def cik(ad, mv): HEP[ad] = yaz("tai_mod_" + ad, mv)
AC1 = ("wriR", .62, 1.25, 0, [k(.16, l=34, h=(0, -.20, 0), L=(.04, -.66, .56), R=(-.04, -.66, .56), Le=(.9, -.2, -.3), Re=(-.9, -.2, -.3), hp=24), k(.44, l=46, h=(0, -.32, .02), L=(.0, -.62, .56), R=(-.0, -.62, .56), hp=34), k(.62, l=-14, h=(0, -.12, .04), L=(.86, -.30, -.06), R=(-.86, -.30, -.06), Le=(.4, .5, -.7), Re=(-.4, .5, -.7), lf=(.24, 0, .12), rf=(-.24, 0, -.12), hp=-24), k(.90, l=-10, h=(0, -.14, .04), L=(.82, -.36, .04), R=(-.82, -.36, .04), lf=(.24, 0, .12), rf=(-.24, 0, -.12), hp=-16)])
AC2 = ("wriR", 1.05, 1.80, 0, [k(.20, l=48, h=(0, -.34, .02), L=(.10, -.10, .66), R=(-.10, -.10, .66), Le=(.9, .2, 0), Re=(-.9, .2, 0), hp=40), k(.50, l=66, pp=20, h=(0, -.52, -.02), L=(.16, -.70, .56), R=(-.16, -.70, .56), hp=30, lh=30, rh=34), k(.80, l=70, pp=24, h=(0, -.54, -.04), r=8, L=(.22, -.72, .52), R=(-.22, -.72, .52), hp=36, lh=34, rh=38), k(1.05, l=6, pp=4, h=(0, -.36, .06), L=(.80, -.46, .18), R=(-.80, -.46, .18), Le=(.4, .5, -.7), Re=(-.4, .5, -.7), lf=(.28, 0, .16), rf=(-.28, 0, -.14), hp=-34, lh=0, rh=16), k(1.45, l=10, pp=4, h=(0, -.38, .06), L=(.78, -.50, .22), R=(-.78, -.50, .22), lf=(.28, 0, .16), rf=(-.28, 0, -.14), hp=-30, lh=0, rh=16)])
for b in SEC:
    cik("o1_ac_" + b, (*AC1, BO1[b])); cik("o2_ac_" + b, (*AC2, BO2[b]))
    cik("o1d_" + b, nefes(b, BO1[b], False)); cik("o2d_" + b, nefes(b, BO2[b], False)); cik("o1s_" + b, nefes(b, SO1[b], True)); cik("o2s_" + b, nefes(b, SO2[b], True))
    for a, mv in yol(b).items(): cik(a + "_" + b, mv)
    for o_, KM, BB in (("o1", K1, BO1), ("o2", K2, BO2)):
        for i, mv in enumerate(KM[b]): cik("%s_%s_%d" % (o_, b, i), (*mv, BB[b]))
if ARG[0] in ("sakin", "hep"):
    for ad, (T, B, A) in SAKIN.items(): cik("cms_" + ad, soluk(T, B, **{**dict(h=[((.004, .010, 0), 1, 0.)], l=[(1.6, 1, .5)], hd=[(8, 1, .1)], hp=[(1.5, 1, .3)], L=[((.006, .012, .008), 1, .45)], R=[((-.006, .012, .008), 1, .5)]), **A}))
HF = "D:/Naruto 3D Game/godot/data/anim/pelerin_hiz.json"; e_ = json.load(open(HF)) if os.path.exists(HF) else {}; e_.update(HZ); json.dump(e_, open(HF, "w"), separators=(",", ":"))
if len(ARG) > 1 and ARG[1] == "pafta":   # çubuk adam: yan görünüş, sayıdan çizim (hızlı)
    json.dump({ad: [[{a: [round(q, 3) for q in v] for a, v in poz0(O, i)[1].items()} for i in ([0, len(t) // 4, len(t) // 2, 3 * len(t) // 4] if ad[2] in "dsyk" or ad[:3] == "cms" else [int(hi * .55), max(1, hi - 2), hi, min(len(t) - 1, hi + 8)])], [float(O["rt"][i][2]) for i in (0, 0, hi, hi)]] for ad, (t, O, hi) in HEP.items()}, open("D:/Naruto 3D Game/_tmp/mod/pel_poz.json", "w"))
print("PELERIN_OK", len(HEP))
