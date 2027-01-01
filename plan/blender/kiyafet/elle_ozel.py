"""Elle setlerin parça bilgisi. Parça adı p<no>: köşe sayısına göre büyükten küçüğe (elle.oku)"""
import numpy as np
AYAR = {}
S = lambda *a: ["p%d" % i for x in a for i in (range(x[0], x[1] + 1) if isinstance(x, tuple) else [x])]
SARGI = S((44, 63))
AYAR["set_chunin"] = dict(ana="p0", yaka=S(1, 9), kese=S(39, 40), kese_ev=S(2, 3, 4, 12), sus=S(13, (20, 22), 25, 26, (27, 38), (64, 69), (71, 74)),
    haric=[(SARGI, SARGI), (S(2), S(3, 4)), (S(6), S(23, 24)), (SARGI, S(3, 4)), (S(1), S(7, 8))], sabit=S(10, 11, 41, 42, 70), beden_haric=SARGI + S(3, 4, 39, 40, 41, 42, 70),
    itme=.007, bol=S(7, 8, 10, 11), kesisim=[("p7", "p0"), ("p8", "p0")], sirt=dict(yaka_pay=.004, yaka_egim=.22), agirlik=[(S(10), S(0, 7)), (S(11), S(0, 8))], ic=S(6, 23, 24, 2), halka=(S(33, 34), "p5"),
    kanat=dict(m=(S(1), .150, 1.42), f=(S(1), .118, 1.26)))


def genin(yaka, ic, kol, omuz, alt_s, alt_t, sus, kilif, sargi, halka, fer, kanat, pman):
    return dict(ana="p0", yaka=yaka, ic=ic, sus=sus, haric=[(sargi, sargi), (kol, alt_t), (kol, alt_s), (alt_s, alt_t), (S(0), alt_s + alt_t), (S(0), kol), (yaka, omuz)], sabit=kilif + omuz + alt_s, beden_haric=S(4, 5) + kilif + sargi + pman, itme=.007,
        agirlik_tur=60, bol=kol + omuz, kesisim=[(k, "p0") for k in kol], agirlik=[([s], [k, "p0"]) for s, k in zip(alt_s + alt_t, kol + kol)], oturt=[x for o, s, t, k in zip(omuz, alt_s, alt_t, kol) for x in ((s, "p0", .002), (s, t, .002), (s, k, .002), (o, "p0", .0035), (o, s, .0015), (o, k, .003))], kenar=omuz,  halka=(fer, halka), sirt=dict(yaka_pay=.004, yaka_egim=.22), kanat=kanat)


AYAR["set_genin"] = dict(
    m=genin(S(1, 2, 9), S(3), S(6, 7), S(15, 16), S(23, 25), S(24, 26), S(17, 22, 27, 28, 31, 34, 35), S(29, 30, 36), S((18, 21)), "p8", S(27, 28), dict(m=(S(1, 2, 9), .140, 1.42)), S(12, 13)),
    f=genin(S(3, 1, 9, 11), S(2), S(6, 7), S(16, 17), S(24, 26), S(25, 27), S(18, 23, 28, 29, 32, 35, 36), S(30, 31, 37), S((19, 22)), "p8", S(28, 29), dict(f=(S(3, 1, 9), .110, 1.26)), S(13, 14)))

A_SARGI, A_KOL = S((38, 59)), S((33, 37), (60, 64))
AYAR["set_anbu"] = dict(ana="p0", agirlik_tur=60, aynen=S(7, 8, 12, 13, 21, 24) + A_KOL, sil_haric=S(12, 13), kenar=S(15, 16), agirlik=[(S(15), S(1, 12)), (S(16), S(1, 13))], ic=S(1), sus=S((27, 32)), sabit=S(25, 26, 65),
    beden_haric=A_SARGI + A_KOL + S(2, 3, 25, 26, 65, 19, 20), haric=[(A_SARGI, A_SARGI), (A_SARGI, S(2, 3)), (A_KOL, A_KOL), (A_KOL, S(7, 8, 12, 13)), (S(1), S(2, 3)), (S(1), S(4))], itme=.006, bol=S(15, 16),
    oturt=[("p9", "p0", .003), ("p10", "p0", .003), ("p15", "p1", .002), ("p16", "p1", .002), ("p15", "p12", .003), ("p16", "p13", .003)])

AG = S((30, 140))


def ak_astar(L, P, PZ, der=.17):
    """kol astarı yalnız kol ağzından görünür: ağızdan 17 cm içerisi (omuz tarafı) kaldırılır, omuzda kumaşın dışına çıkamaz"""
    import elle as E
    for p in L:
        if p["ad"] in ("p19", "p20"): x = np.abs(p["r"][:, 0]); at = (x < x.max() - der)[p["f"]].all(1); E.ayir_yuz(p, at); print("astar", p["ad"], int(at.sum()), "yüz kalktı")


AYAR["set_akatsuki"] = dict(ana="p0", once=ak_astar, uzun=True, yaka=S(1, 25), ic=S(2), sus=S((7, 18), 26, 27) + AG, beden_haric=AG + S(5, 6, 28, 29), haric=[(AG, AG), (AG, S(2)), (AG, S((7, 18))), (S(1, 25), S(3, 4)), (S(2), S(5, 6, 24)), (S(3, 4), S(19, 20)), (S(0), S(21))],
    itme=.006, kesisim=[("p3", "p0"), ("p4", "p0")], sil_haric=AG, sirt=dict(yaka_pay=.004, yaka_egim=.22))

S_SARGI = S((25, 48))
AYAR["set_suna"] = dict(ana="p0", yaka=S(6, 13), ic=S(3), sus=S(24), sabit=S(22, 23, (49, 58)), beden_haric=S_SARGI + S(4, 5, 15, 16, 17, 18, 22, 23, (49, 58)), haric=[(S_SARGI + S(15, 16), S_SARGI + S(4, 5, 15, 16)), (S(3), S(4, 5)), (S(6), S(7, 8)), (S(0), S(20, 21)), (S(7, 8), S(20, 21)), (S(0), S(7, 8)), (S(9, 10, 11), S(9, 10, 11)), (S(12), S(4, 5)), (S(1, 6), S(20, 21))],
    itme=.006, bol=S(7, 8), kesisim=[("p7", "p0"), ("p8", "p0")], sirt=dict(yaka_pay=.004, yaka_egim=.22))
