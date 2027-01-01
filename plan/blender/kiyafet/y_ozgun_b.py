"""y_ozgun ek tarifleri: yabancı köylerin ANBU'ları (11 köy × 3 çeşit) + küçük köylerin jōnin ve lider kıyafetleri. Tasarım oyundaki hâliyle aynı."""
from ozgun2 import *


def pel(G, renk, uz, kenar=None, bant=.012, baslik=False, aci=1.50, **k):
    """sırt pelerini + istenirse sırta inmiş başlık"""
    G.sirt_pelerin(renk, uz, aci, kenar=kenar, bant=bant, **k)
    if baslik: G.baslik_inik(np.asarray(renk) * 1.06)
def buhar(G, renk, r=.058, gulus=False):
    b = np.linspace(-1, 1, 9); L = [tuple((dx + .15 * np.sin(q * 3.1), q * .75 + (.25 if gulus else 0)) for q in b) for dx in (-.5, 0, .5)]
    if gulus: L.append(tuple((np.sin(q) * .75, -.62 - .30 * np.cos(q) + .10) for q in np.linspace(-1.1, 1.1, 11)))
    G.arma(renk, r, halkalar=(), cizgi=tuple(L), en=.0085)
def kar(G, renk, r=.055): G.arma(renk, r, halkalar=(), cizgi=tuple(((-np.cos(a), -np.sin(a)), (0, 0), (np.cos(a), np.sin(a))) for a in np.radians((0, 60, 120))), en=.0085)
def ipler(G, renk):
    """haori bağı: iki yandan sarkan kalın kordon"""
    o = G.o
    for sg in (-1, 1): t = np.linspace(0, 1, 16); G.cizgi(sg * (36 - 15 * t ** 2), G.boyun - (.030 + .150 * t) * o, renk, .0125, .0075, "kordon"); G.dugme(sg * 21, G.boyun - .186 * o, .0095, renk, .0075)
def son_kol(G, renk, t0=1.12, tur=8): G.kol_sargi(renk, t0=t0, tur=tur); G.ten_kol(1.88, 1.99)


def benek(tohum, sutun, adim, en, boy, dusey=True):
    """dağınık kısa boya darbeleri: > 0 olan yer leke. sütun: çevredeki leke sayısı, adım: düşey aralık (m), en / boy: hücre payı"""
    r = np.random.default_rng(tohum); T = r.uniform(-1, 1, (sutun, 64, 4))
    def alan(v):
        u = (np.arctan2(v[:, 0], v[:, 2]) / (2 * np.pi) + .5) * sutun; E = np.full(len(v), -9.0)
        for d in (-1, 0, 1):
            i = np.floor(u).astype(int) + d; fy = v[:, 1] / adim + .5 * (i % 2)
            for e in (-1, 0, 1): k = np.floor(fy).astype(int) + e; t = T[i % sutun, k % 64]; dx = (u - i - .5 - t[:, 0] * .22) / (en * (1 + .3 * t[:, 2])); dy = (fy - k - .5 - t[:, 1] * .16) / (boy * .5 * (1 + .3 * t[:, 3])); E = np.maximum(E, 1 - np.sqrt(dx ** 2 + dy ** 2))
        return E
    return alan


# ------------------------------------------------------------ ANBU
def anbu_ame(G, n):
    o = G.o; S = R(.17, .17, .20); Z = R(.44, .41, .54); P = R(.28, .28, .32); G.alt(S, S * 1.05, kol=1.90, pa=.32, sargi=R(.35, .36, .40)); G.zirh(Z, alt=-.02)
    for a in (-44, -32, -20, -8, 8, 20, 32, 44, 145, 160, 172, 188, 200, 215): G.cizgi(a, np.linspace(G.belY + .02 * o, G.boyun - (.16 if abs(a) > 90 else .185 if abs(a) > 40 else .120) * o, 22), Z * .62, .0065, .0030)
    G.kusak(S * .8, kat=2, uc=False); G.capraz_bant(R(.12, .12, .14), .014)
    if n == 2: G.omuzluk(P * 1.25, ("Left",), "koseli", boy=.125, genis=.140, cik=.026); pel(G, P * 1.15, G.belY + .06 * o)
    else: G.omuzluk(P * 1.30, sekil="koseli", boy=.115, genis=.135, cik=.026) if n == 3 else None; pel(G, P, G.diz + .05 * o, baslik=True)

def anbu_iwa(G, n):
    o = G.o; I = R(.27, .205, .165); Z = R(.38, .18, .14); G.alt(I, I * 1.0, kol=1.70, pa=.32, sargi=R(.70, .64, .51)); G.zirh(Z, lam=5, alt=-.045); G.halat(R(.72, .66, .53), r=.0088, kat=2); G.kese(Z * .55, -28, .95); G.kese(Z, 8, .95)
    G.omuzluk(R(.43, .37, .31), sekil="koseli", kat=2 if n == 2 else 1, boy=.150 if n == 2 else .120, genis=.150, cik=.030); son_kol(G, R(.70, .64, .51), 1.06, 9)
    if n == 3: pel(G, R(.33, .25, .195), G.diz + .06 * o)

def anbu_kumo(G, n):
    o = G.o; S = R(.115, .125, .165); B = R(.91, .91, .88); A = R(.86, .67, .16); G.alt(S, S * 1.05, kol=1.90, pa=.10, sargi=B * .92); G.zirh(B, alt=-.03, kenar=B * .72); G.kusak(A, kat=3, uc=False); G.capraz_bant(S * 1.3, .016); y = G.belY
    for d in (0, -.052): G.cizgi([22, 4, 13, -14], [y + (.200 + d) * o, y + (.128 + d) * o, y + (.122 + d) * o, y + (.062 + d) * o], A, .0135, .0034, yum=.3, n=26)
    G.omuzluk(B, ("Left",) if n == 1 else ("Left", "Right"), "koseli", kat=2 if n == 2 else 1, boy=.140 if n == 2 else .120, genis=.150, cik=.030, kenar=A); G.kolluk(B * .97, 1.30, 1.94, (.45, .88)); G.kaval(B, A, orta=S * 1.2); G.ten_kol(1.88, 1.99)
    if n == 3: pel(G, B * .96, G.diz + .08 * o, A, .032)

def anbu_kusa(G, n):
    o = G.o; S = R(.19, .225, .155); Z = R(.37, .46, .27); H = R(.60, .54, .32); G.alt(S, S * 1.02, kol=1.70, pa=.34, sargi=R(.29, .36, .21)); G.zirh(Z, alt=.115); G.halat(R(.52, .44, .26), r=.0080, kat=2); son_kol(G, R(.29, .36, .21), 1.10, 9)
    if n == 2: G.omuzluk(Z * .82, sekil="koseli", boy=.115, genis=.135, cik=.026); G.capraz_bant(R(.50, .52, .32), .042)
    else:
        if n == 3: pel(G, H * .92, G.diz + .10 * o, H * .7, .008, yirtik=.24, dal=.016)
        n0 = len(G.T.parca); G.pelerin(); G.boya_son(n0, H)

def anbu_oto(G, n):
    o = G.o; S = R(.175, .165, .205); Z = R(.62, .60, .665); M = R(.37, .225, .48); G.alt(S, R(.24, .225, .27), kol=1.70, pa=.32, sargi=R(.30, .285, .33)); G.zirh(Z, alt=-.105); G.renkle(("zirh",), benek(5, 24, .062 * o, .22, .60), Z * .74)
    G.halat(M, r=.0092, kat=2, fiyonk=True); G.omuzluk(Z * .92, ("Left",), "koseli", boy=.130, genis=.145, cik=.028, seritler=((lambda t: -.45, .008, M), (lambda t: 0, .008, M), (lambda t: .45, .008, M))); son_kol(G, R(.74, .71, .66), 1.10, 9)
    if n == 2: G.atki(M, .0165, ((-1, .25, 26), (1, .28, 14)))
    if n == 3: pel(G, S * 1.25, G.diz + .06 * o)

def anbu_shimo(G, n):
    o = G.o; S = R(.20, .235, .285); G.alt(S, S * 1.05, kol=1.80, pa=.32, sargi=R(.33, .37, .42)); G.zirh(R(.54, .59, .65), alt=.10); G.kusak(S * .75, kat=2, uc=False); G.kol_sargi(R(.85, .84, .81), t0=1.60, tur=3, pay=.0095); G.ten_kol(1.86, 1.99)
    if n > 1: G.omuzluk(R(.85, .84, .80), sekil="pul", kat=3, boy=.125, genis=.130, cik=.024, kenar=R(.66, .65, .61))
    if n != 2: pel(G, R(.45, .53, .61), G.diz + .05 * o)
    G.kurk_renk(R(.86, .85, .81))

def anbu_taki(G, n):
    o = G.o; S = R(.115, .165, .215); Z = R(.20, .50, .52); A = R(.64, .78, .74); G.alt(S, S * 1.1, kol=1.70, pa=.32, sargi=R(.29, .33, .37)); G.zirh(Z, alt=-.03); y = np.linspace(G.belY + .025 * o, G.boyun - .115 * o, 34)
    for a in (-22, -2, 18): G.cizgi(a + 4.5 * np.sin((y - y[0]) * 34), y, A, .0095, .0030)
    G.kusak(A, kat=3, uc=False); G.omuzluk(Z * .86, ("Right",) if n == 1 else ("Left", "Right"), "pul", kat=3, boy=.145, genis=.140, cik=.026); son_kol(G, R(.29, .33, .37), 1.10, 9)
    if n == 3: pel(G, R(.14, .33, .36), G.diz + .06 * o, A, .030)
    G.atki(Z * .74, .0170, ())

def anbu_tani(G, n):
    o = G.o; S = R(.29, .215, .155); T_ = R(.72, .51, .31); G.alt(S, S * 1.08, kol=1.70, pa=.32, sargi=T_); a = np.linspace(0, 360, 90, endpoint=False)
    for i in range(7):
        def bant(v, i=i): an = np.arctan2(v[:, 0], v[:, 2]); y = G.belY + (.045 + .0355 * i) * o + .020 * o * np.sin(an) * (1 if i % 2 else .7) + .004 * o * np.sin(an * 3 + i); return np.minimum(.0138 * o - np.abs(v[:, 1] - y), (.168 if i < 3 else .150 if i < 5 else .128) * o - np.abs(v[:, 0]) if i > 1 else 9)
        G.kaplama("bantlar", bant, T_ * (1 - .07 * (i % 2)), .0030, .0044)
    G.kusak(R(.21, .135, .095), kat=3, uc=False); G.omuzluk(R(.49, .275, .195), sekil="koseli", kat=2, boy=.150, genis=.140, cik=.026); son_kol(G, T_, 1.10, 9)
    if n == 2: G.capraz_bant(R(.78, .70, .52), .028)
    else: pel(G, T_ * .90, G.belY + .07 * o if n == 1 else G.diz + .06 * o)

def anbu_yu(G, n):
    o = G.o; S = R(.255, .195, .150); Z = R(.75, .66, .48); K_ = R(.54, .205, .165); G.alt(S, S * 1.02, kol=1.90, pa=.32, sargi=R(.60, .52, .38)); G.zirh(Z, alt=-.055); G.kusak(K_, kat=3, uc=False); G.omuzluk(Z * .84, sekil="koseli", boy=.125, genis=.140, cik=.026, seritler=tuple((lambda t, q=q: q, .0055, Z * .60) for q in (-.6, -.2, .2, .6))); G.ten_kol(1.88, 1.99)
    if n > 1: pel(G, R(.43, .305, .225) if n == 2 else R(.27, .195, .150), G.kalca - .06 * o if n == 2 else G.diz + .06 * o, None if n == 2 else K_, .012 if n == 2 else .030)
    G.atki(R(.88, .87, .83), .0125, ((-1, .115, 6), (1, .125, 6)))

def anbu_kiri(G, n):
    o = G.o; S = R(.185, .185, .200); Z = R(.52, .52, .54); G.alt(S, S * 1.02, kol=1.70, pa=.32, sargi=R(.30, .30, .32)); G.zirh(Z, lam=3, alt=-.035); G.kusak(S * .7, kat=1, uc=False); G.omuzluk(Z * .86, sekil="koseli", boy=.120, genis=.150, cik=.030); son_kol(G, R(.30, .30, .32), 1.10, 9)
    if n == 2: G.capraz_bant(S * .55, .015); G.capraz_bant(S * .55, .015, ters=True, kal=.0075)
    else: pel(G, S * (.98 if n == 1 else .86), G.diz + .05 * o, baslik=True)

def anbu_suna(G, n):
    o = G.o; S = R(.115, .115, .125); Z = R(.43, .39, .26); G.alt(S, S * 1.25, kol=0, pa=.34); G.ten_kol(.06, 1.30); G.ust("yelek", Z, Z * .62, .035, "dik", kol=0, gen=.012, kat=.0050, dik=.012, bel=False); y = G.belY; G.cizgi(8, np.linspace(G.boyun - .05 * o, G.kalca - .03 * o, 30), Z * .66, .011, .0030)
    G.cep(-26, y + .010 * o, .044, .050, S, dugme=METAL); G.cep(34, y + .010 * o, .052, .042, Z * .9, dugme=METAL)
    for sg in (-1, 1): G.cizgi(sg * 30, np.linspace(G.boyun - .075 * o, G.boyun - .195 * o, 10), Z * .5, .009, .0034); G.dugme(sg * 30, G.boyun - .115 * o, .0110, METAL, .0050)
    G.omuzluk(Z * 1.06, sekil="koseli", boy=.120, genis=.155, cik=.032); G.kolluk(S * 1.1, 1.06, 1.95, (.20, .55, .88)); G.ten_kol(1.90, 1.99)
    if n == 2: pel(G, R(.78, .69, .52), G.belY + .08 * o); G.pazu_sargi()
    if n == 3: pel(G, R(.74, .66, .50), G.diz + .06 * o)


# ------------------------------------------------------------ jōnin / lider
def set_ame_jonin(G):
    A = R(.72, .66, .54); S = R(.19, .19, .21); G.alt(S, S * 1.05, kol=1.70, pa=.34, sargi=R(.64, .65, .66)); G.ust("palto", R(.39, .43, .365), R(.27, .30, .25), .400, "acik", kol=0, gen=.066, ac=(.046, .052), eri_en=.016, bel=False); son_kol(G, R(.64, .65, .66), 1.10, 9); G.atki(A, .0205, ((1, .24, 14),)); G.atki(A * .94, .0165, (), dy=.034)

def set_ame_osa(G):
    o = G.o; S = R(.125, .125, .145); G.alt(R(.80, .81, .83), R(.70, .71, .73), pa=.12, bol=.006, sargi=R(.40, .41, .42)); G.bagcik(0, G.belY + .035 * o, G.boyun - .075 * o, 6, S, 7.0, .0024); G.ust("palto", R(.195, .215, .245), S, .340, "acik", kol=1.60, kol_gen=.040, gen=.062, ac=(.052, .058), eri_en=.018); G.kusak(S, kat=2, aci=-60)
    G.arma(R(.62, .63, .64), .050, halkalar=(), cizgi=tuple(((q, -.95), (q, .95)) for q in (-.66, -.22, .22, .66)), en=.0085); G.ten_kol(1.48, 1.99)

def set_kusa_jonin(G):
    o = G.o; G.alt(R(.175, .195, .150), R(.195, .205, .170), kol=1.72, pa=.36, bol=.008); G.file_kol(R(.06, .07, .05), 1.06, 1.64); G.ust("ceket", R(.33, .355, .275), R(.17, .19, .145), .135, kol=1.04, kol_gen=.018, gen=.028, eri_en=.022, yirt=.06); G.halat(R(.86, .84, .79), r=.0140); G.kol_sargi(t0=1.64, tur=4); G.ten_kol(1.88, 1.99)

def set_kusa_osa(G):
    C = R(.93, .91, .86); Y_ = R(.200, .320, .190); G.alt(C, R(.37, .38, .37), hak=.026); G.ust("palto", Y_, Y_ * .55, .270, "acik", kol=1.52, kol_gen=.050, gen=.050, ac=(.048, .056), eri_en=.018); G.halat(C * .94, r=.0145); ipler(G, C * .95)
    G.arma(C, .052, halkalar=(1.0,), cizgi=(((-.55, .40), (-.30, -.45), (0, .30), (.30, -.45), (.55, .40)),), en=.0085); G.ten_kol(1.38, 1.99)

def set_oto_osa(G):
    S = R(.215, .175, .235); L = R(.55, .46, .70); G.alt(R(.78, .75, .82), R(.21, .19, .24), pa=.20, sargi=R(.30, .28, .34)); G.ust("palto", S, S * .55, .600, "acik", kol=1.52, kol_gen=.046, gen=.080, ac=(.050, .056), eri_en=.018); G.halat(L, r=.0155); ipler(G, R(.65, .62, .69)); G.ten_kol(1.38, 1.99)

def set_shimo_jonin(G):
    A = R(.38, .44, .51); C = R(.91, .90, .87); G.alt(R(.13, .15, .20), R(.25, .29, .335), pa=.28, bol=.006, sargi=R(.24, .26, .29)); G.ust("ceket", A, A * .62, .130, "dik", kol=1.78, kol_gen=.022, gen=.032, kat=.004, dik=.012, eri_en=.012); G.kusak(R(.13, .145, .175), kat=2, aci=-50); G.manset(C, 1.80, .038, .0115, .0050); kar(G, C); G.ten_kol(1.74, 1.99); G.kurk_renk(C * .97)

def set_shimo_osa(G):
    N_ = R(.145, .195, .290); C = R(.94, .93, .91); A = R(.84, .86, .89); G.alt(A, N_, pa=.16, sargi=R(.40, .43, .48)); G.kusak(R(.60, .64, .68), kat=3, uc=False); G.ust("palto", N_, C, .600, "acik", kol=1.56, kol_gen=.044, gen=.080, ac=(.054, .060), eri=C, eri_en=.022, biye_en=.0100, bel=False); G.kol_renk("palto", N_, A); kar(G, C, .060); G.ten_kol(1.42, 1.99); G.kurk_renk(C * .97)

def set_taki_jonin(G):
    o = G.o; A = R(.47, .48, .42); S = R(.16, .17, .17); G.alt(S, R(.29, .305, .245), pa=.36, bol=.010); G.ust("ceket", A, A * .62, .080, "acik", kol=1.76, kol_gen=.022, gen=.026, ac=(.036, .050), eri_en=.020); G.kusak(S, kat=2, uc=False)
    for sg in (-1, 1): G.cep(sg * 38, G.belY + .150 * o, .050, .052, A * .88)
    G.manset(A * .70, 1.70, .022, .0050); G.ten_kol(1.64, 1.99)

def set_taki_osa(G):
    K_ = R(.52, .170, .150); T_ = R(.19, .49, .48); C = R(.86, .85, .66); G.alt(C, R(.245, .255, .265), hak=.016); G.ust("palto", K_, K_ * .55, .280, "acik", kol=1.52, kol_gen=.050, gen=.050, ac=(.050, .058), eri_en=.018); G.kusak(T_, kat=3, uc=False); buhar(G, T_, .062); ipler(G, C * .95); G.ten_kol(1.38, 1.99)

def set_tani_jonin(G):
    A = R(.68, .53, .32); S = R(.29, .23, .185); K_ = R(.46, .190, .130); I = R(.75, .65, .51); G.alt(S, S * 1.02, kol=1.70, pa=.34, sargi=R(.37, .27, .20)); G.ust("palto", A, A * .62, .300, "acik", kol=0, gen=.052, ac=(.034, .040), eri_en=.018); G.kusak(K_, kat=3, uc=False); G.arma(K_, .050, halkalar=(), cizgi=tuple(((q, -.95), (q, .95)) for q in (-.5, 0, .5)), en=.0085); son_kol(G, R(.37, .27, .20), 1.10, 9); G.atki(I, .0195, ()); G.atki(I * .93, .0165, (), dy=.034)

def set_tani_osa(G):
    o = G.o; D = R(.315, .210, .155); A = R(.70, .55, .33); K_ = R(.45, .185, .125); G.alt(R(.18, .14, .11), R(.23, .19, .155), pa=.16, sargi=R(.36, .28, .20)); G.ust("palto", D, A, .600, "acik", kol=1.52, kol_gen=.046, gen=.080, ac=(.050, .056), eri=A, eri_en=.018, biye_en=.0100); G.kusak(K_, kat=3, uc=False); G.omuz_ortu(A, .150, .250, .30, kenar=A * .68, acik=True, rulo=False)
    G.ten_kol(1.38, 1.99)

def set_yu_jonin(G):
    N_ = R(.165, .210, .330); C = R(.93, .91, .86); K_ = R(.68, .205, .165); G.alt(R(.19, .20, .22), R(.35, .36, .38), kol=1.80, pa=.36, bol=.008); G.ust("ceket", N_, C, .150, "acik", kol=.92, kol_gen=.032, gen=.036, ac=(.036, .044), eri=C, eri_en=.032, biye_en=.0095); G.kusak(K_, C, kat=3, uc=False); buhar(G, C, .060, True); G.ten_kol(1.74, 1.99)

def set_yu_osa(G):
    D = R(.44, .315, .205); N_ = R(.14, .21, .36); C = R(.78, .78, .76); G.alt(N_, N_, hak=.026); G.kasuri(C); G.ust("palto", D, D * .56, .270, "acik", kol=1.54, kol_gen=.050, gen=.050, ac=(.050, .058), eri_en=.018); G.kusak(R(.24, .165, .125), kat=3, uc=False); buhar(G, R(.86, .84, .78), .060, True); ipler(G, R(.86, .84, .78)); G.ten_kol(1.40, 1.99)
