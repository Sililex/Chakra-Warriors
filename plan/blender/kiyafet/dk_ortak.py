"""dükkân gecesi 2026-12-29: grup betiklerinin ortak araçları (giysi / alt / kusak y_koylu5'ten)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from y_koylu5 import *
from y_uzushio import girdap_sdf
from y_kaguya import burgu

GIRDAP = girdap_sdf()


def alt2(G, pant, paca, ic, ic_kol=.30, sargi=SARGI_, bol=0.0, yaka=.018, ten=True):
    """içlik (istenen kol boyu) + dar pantolon + çıplak kol/bacak; döner paça yüksekliği"""
    o = G.o; dar.tak(G); pa = G.ay + paca * (G.diz - G.ay); G.ic(ic, kol=ic_kol, yaka=yaka); G.pantolon(pant, pa, bol=bol)
    if ten and ic_kol < 1.95: G.ten_kol(max(ic_kol - .02, .02), 1.99)
    G.ten_bacak(G.ay + .02 * o, pa + .012 * o)
    if sargi is not None: G.baldir_sargi(sargi, pa + .004 * o)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz(); return pa


def kol_seridi(G, renk, en=.0085, adlar=("palto",)):
    """kolun önünde ve arkasında boylu boyunca ince şerit"""
    o = G.o; za = G.j["LeftUpperArm"][2]; G.renkle(adlar, lambda v: np.where(np.abs(v[:, 0]) > .215 * o, en * o - np.abs(v[:, 2] - za), -1), renk)


def kolda_desen(G, sdf, renk, boy=.030, sd="Left", ad="ic", t=.40):
    """üst kolun dış yüzüne küçük işaret (omuz arması)"""
    a, b = G.j[sd + "UpperArm"], G.j[sd + "LowerArm"]; p = a + (b - a) * t + R(Y.YON[sd] * .08, 0, 0); G.desen(p, boy, sdf, renk, ad="desen", yuzey=G.yuzey_ad(ad), pay=.0040)


def dik_yaka(G, dis, ic, h=.045, g0=.36, g1=.66, flare=.006):
    G._kum = G.carp[-1]; G.yaka(dis, ic, h, g0, g1, flare=flare)


def zincir(G, renk, dus=.065):
    o, j = G.o, G.j; G.yz(); r = .0024 * o; a = np.linspace(0, 2 * np.pi, 120, endpoint=False); P = Y.yumusat(G.cevre(a, G.boyun - .010 * o - dus * o * np.clip(np.cos(a), 0, 1) ** 6), 3, True); P = P[np.isfinite(P).all(1)]
    if len(P) > 20: N = nrm(P * [1, 0, 1] - [0, 0, j["Neck"][2] * .5]); burgu(G, "zincir", P + N * r * 1.2, r, renk, kapali=True, adim=1.2, W_=G.bel_kop); G.hedef["zincir"] = 900


def kemer_kese(G, renk, en=.030, dy=.004, kese=None, aci=150):
    G.bP, G.bN = G.halka("kemer", G.belY + dy * G.o, en, .0062, renk)
    if kese is not None: G.kese(kese, aci)


def calis(mod):
    s, g = sys.argv[1:3]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn(s, g); getattr(mod, s)(G); G.yaz(s, "ozgun"); print("BITTI", s, g)


def etek_giy(G, renk, et, etek=.060, bant=None, ust=None, yirt=None, hedef=5000):
    """belden aşağı etek: giysi gövdesinin yalnız bel altı (ust: bel üstü pay)"""
    o = G.o; u = G.belY + (.012 if ust is None else ust) * o
    giysi(G, renk, .0160, .002, .20, et, etek, yirt=yirt, bant=renk[2] if bant is None else bant, hedef=hedef, kesim=lambda v: u - v[:, 1])


def kisa_ust(G, renk, alt_y, KOL=.30, bant=None, yaka=True, hedef=5000, pay=.0130, on_ac=None):
    """bele kadar / göbek üstü üst parça, isteğe dik yaka"""
    giysi(G, renk, pay, .006, KOL, alt_y, .010, on_ac=on_ac, bant=renk[2] if bant is None else bant, hedef=hedef)
    if yaka: dik_yaka(G, renk[0], renk[2], .046, .40, .70)
