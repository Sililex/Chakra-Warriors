"""Efsane Yolu kukla parçaları (137-150): Hiruko kabuğu ve eklemli kuyruğu, kopan ön kol, avuç borusu, bilek valfi, namlu sırası, ahşap kol zinciri, uzak sıra kuklaları.
Oyun ekseni: +Y yukarı, yüz -Z, sağ +X. Kendi tasarımımız. blender -b --python plan/blender/kukla/yol.py -> godot/assets/fx_bl/kukla/yol.glb"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kukla.py'), encoding='utf8').read().split("temiz()\nb = nesne('bel'")[0])


# ------------------------------------------------------------------ Hiruko: üst üste binen kiremit gibi sırt levhaları (boy 1.8 insana göre)
BANT = [(.30, .02, .60, .64), (.60, .10, .68, .70), (.90, .21, .73, .70), (1.18, .32, .71, .62), (1.42, .41, .62, .47), (1.62, .47, .47, .27)]      # (üst y, geriye kayma, alt r, üst r): kambur sırta yaslanır


def hiruko(sx):
    """yarım kabuk: 0 ön .. 180 arka; köken yerde orta"""
    p = P()
    for j, (yu, zk, ra, ru) in enumerate(BANT):
        ya = yu - .38; n = 4
        for i in range(n):
            a0 = (22 if j < 4 else 34) + (180 - (22 if j < 4 else 34)) * i / n; a1 = a0 + (180 - (22 if j < 4 else 34)) / n + 5
            q = P(); rk = kar(ORTA, KOYU, .15 + .30 * ((i + j) % 3)); kb = .012 * ((i + j) % 2)
            pr = [(ru + kb, yu), (ru + (ra - ru) * .5 + .035 + kb, (ya + yu) / 2), (ra + .055 + kb, ya + .04), (ra + .045 + kb, ya)]
            kabuk(q, pr, sx * a0, sx * a1, 7, .035, rk, ez=.92); p.tasi(q, t=(0, 0, zk))
            am = math.radians(sx * (a0 + a1) / 2)      # levha başına perçin
            for dy in (.08,): top(p, (math.sin(am) * (ra + .06), ya + dy, -math.cos(am) * (ra + .06) * .92 + zk), .020, METAL_A, ME, 8)
        q = P(); kabuk(q, [(ru - .045, yu - .01), (ra - .02, ya + .02)], sx * (18 if j < 4 else 30), sx * 180, 12, .012, IC, kenar=IC, ez=.92); p.tasi(q, t=(0, 0, zk))      # koyu iç astar
    q = P(); kabuk(q, [(.012, 1.75), (.15, 1.72), (.25, 1.65), (.30, 1.56)], sx * 2, sx * 180, 12, .03, kar(ORTA, KOYU, .5), ez=.92); p.tasi(q, t=(0, 0, .47))      # tepe
    for k in range(5):      # sırt omurgası çıkıntıları (her yarıda dikiş boyunca)
        y = .52 + .27 * k; z = BANT[min(5, k + 1)][2] * .92 + BANT[min(5, k + 1)][1]; kutu(p, (sx * .055, y, z + .05), (.07, .17, .09), KOYU, daral=.7)
    for k in range(5):      # önde iki yakayı tutan metal kancalar
        y = .30 + .19 * k; a = math.radians(sx * 24); r = .70; mil(p, (math.sin(a) * r, y, -math.cos(a) * r * .92 + .10), .016, .10, 'x')
    return p


def hiruko_yuz():
    """ön maske: iri alçak yüz, yarık göz, dişli geniş ağız; altında kumaş önlük. köken yüzün üst menteşesi"""
    p = P()
    for sx in (-1, 1):
        kabuk(p, [(.05, .02), (.20, -.03), (.285, -.13), (.30, -.25), (.265, -.36)], sx * 3, sx * 74, 9, .03, kar(ORTA, ACIK, .30), ez=.80)
        kutu(p, (sx * .105, -.145, -.205), (.135, .030, .05), KOYU, M=rot('z', sx * 17)); kutu(p, (sx * .105, -.180, -.216), (.090, .016, .026), GOZ, GO, M=rot('z', sx * 10))
        tup(p, [(sx * .17, -.02, -.10), (sx * .27, .06, -.12), (sx * .32, .17, -.06)], [.035, .026, .004], KOYU, AH, 7, ACIK)
    for sx in (-1, 1): kabuk(p, [(.05, .015), (.20, -.035), (.28, -.14), (.29, -.27), (.25, -.40)], sx * 74, sx * 181, 10, .03, kar(ORTA, KOYU, .45), ez=.95)      # başlığın arkası
    kutu(p, (0, -.325, -.190), (.33, .10, .07), IC)
    for t in range(7): kutu(p, ((t - 3) * .045, -.300, -.232 + abs(t - 3) * .008), (.037, .044, .018), DIS, pah=.25, daral=.75); kutu(p, ((t - 3) * .045, -.350, -.232 + abs(t - 3) * .008), (.037, .044, .018), ton(DIS, .85), pah=.25, M=rot('x', 180), daral=.75)
    n, m = 22, 7; V, C, F = [], [], []      # önlük
    for kat in (0, 1):
        for i in range(n + 1):
            a = math.radians(-46 + 92 * i / n); b = .74 + .09 * math.sin(i * 2.3) + .05 * math.sin(i * 5.7)
            for j in range(m + 1):
                u = j / m; r = .27 + .36 * u ** .7 + .035 * u * math.sin(a * 13) - kat * .012; isk = .5 + .5 * math.sin(a * 13); rk = ton(KUMAS_K, .8) if kat else kar(KUMAS_K, KUMAS, .2 + .8 * isk)
                V.append((math.sin(a) * r, -.37 - b * u, -math.cos(a) * r * .86 + .02)); C.append((*(kar(rk, KUMAS_A, .6) if j == m and not kat else rk), KU))
    W = m + 1; N = (n + 1) * W
    for i in range(n):
        for j in range(m): o = i * W + j; F.append((o, o + 1, o + W + 1, o + W)); o += N; F.append((o, o + W, o + W + 1, o + 1))
    p.ek(V, F, C); return p


def halka_kuyruk():
    """kuyruk omuru: köken eklemde, +Y boyunca 1 birim uzar; yarıçap .5 (oyunda ölçeklenir)"""
    p = P(); dolu(p, [(.20, 1.02, IC), (.24, .5, IC), (.20, -.05, IC)], 10, IC)
    for a in (0, 120, 240): kabuk(p, [(.33, .98), (.47, .72), (.52, .40), (.44, .10)], a - 55, a + 55, 6, .10, kar(ORTA, KOYU, .2))
    kabuk(p, [(.45, .16), (.55, .06), (.52, -.08)], 0, 360, 16, .10, METAL, ME, kenar=METAL_A)
    for sx in (-1, 1): tup(p, [(sx * .44, .62, 0), (sx * .74, .52, .04), (sx * .92, .26, .10)], [.13, .09, .01], KOYU, AH, 7, ACIK)
    return p


def igne():
    """kuyruk ucu: +Y yönünde üç kademeli kanca bıçak"""
    p = P(); kabuk(p, [(.10, .95), (.36, .72), (.52, .35), (.44, .0)], 0, 360, 14, .10, KOYU, kenar=METAL_A)
    V, C, F = [], [], []; n = 16
    for i in range(n + 1):
        u = i / n; g = .40 * (1 - u) ** .8 * (1 + .35 * math.sin(u * 9)) + .004; e = .55 * u * u
        for x, z, rk in ((0, e - g, METAL_A), (.09, e - g * .35, kar(METAL, METAL_A, .5)), (.10, e + g * .3, METAL), (0, e + g * .7, ton(METAL, .6)), (-.10, e + g * .3, METAL), (-.09, e - g * .35, kar(METAL, METAL_A, .5))): V.append((x * (1 - u * .8), .55 + 2.1 * u, z)); C.append((*(kar(rk, H('8449A0'), .75) if u > .55 else rk), ME))
    for i in range(n):
        for k in range(6): a, b = i * 6 + k, i * 6 + (k + 1) % 6; F.append((a, b, b + 6, a + 6))
    F.append(tuple(range(6))[::-1]); F.append(tuple(n * 6 + k for k in range(6))); p.ek(V, F, C)
    for sx in (-1, 1): tup(p, [(sx * .35, .5, 0), (sx * .62, .85, .05), (sx * .55, 1.35, .15)], [.12, .08, .006], METAL, ME, 6, METAL_A)
    return p


# ------------------------------------------------------------------ 137 kopan ön kol (eksen -Z, köken bilek halkası), delikler üç sıra
def yatik(q): r = P(); r.tasi(q, rot('x', 90)); return r      # -Y -> -Z


def onkol():
    q = P(); L = .52
    dolu(q, [(.03, .02, IC), (.052, -.04, IC), (.058, -L * .5, IC), (.040, -L, IC)], 12, IC)
    for a in (0, 90, 180, 270): kabuk(q, [(.052, -.03), (.074, -.10), (.082, -.24), (.066, -.42), (.050, -L)], a - 38, a + 38, 6, .014, kar(ORTA, KOYU, .12 + .25 * (a % 180 > 0)))
    for y in (-.06, -.45): kabuk(q, [(.066, y + .022), (.076, y), (.066, y - .022)], 0, 360, 18, .014, METAL, ME, kenar=METAL_A)
    for y in (-.15, -.25, -.35):      # iğne ağızları
        for k in range(8):
            a = 45 * k + (22.5 if y == -.25 else 0); t = math.radians(a); m = P(); kabuk(m, [(.013, .014), (.017, .004), (.017, -.012)], 0, 360, 9, .006, METAL_A, ME); q.tasi(m, rot('y', -a) @ rot('x', -90), (math.sin(t) * .084, y, -math.cos(t) * .084))
            m = P(); dolu(m, [(.011, .006, IC), (.011, -.01, IC)], 8, IC); q.tasi(m, rot('y', -a) @ rot('x', -90), (math.sin(t) * .084, y, -math.cos(t) * .084))
    e = el(1.15); q.tasi(e, None, (0, -L - .03, 0)); return yatik(q)


def bilek_halka():
    q = P(); kabuk(q, [(.062, .03), (.080, .012), (.080, -.012), (.062, -.03)], 0, 360, 22, .018, METAL, ME, kenar=METAL_A)
    for k in range(6): t = math.radians(60 * k); kutu(q, (math.sin(t) * .084, 0, -math.cos(t) * .084), (.026, .05, .026), METAL_A, ME, M=rot('y', -60 * k))
    return yatik(q)


# ------------------------------------------------------------------ 141-142
def boru():
    """avuçtan çıkan kısa boru: eksen -Z, köken avuç"""
    q = P(); kabuk(q, [(.030, .0), (.034, -.06), (.034, -.15), (.046, -.17), (.048, -.21)], 0, 360, 16, .010, METAL, ME, kenar=METAL_A); dolu(q, [(.024, -.02, IC), (.024, -.18, IC)], 12, IC)
    for y in (-.05, -.12): kabuk(q, [(.036, y + .012), (.042, y), (.036, y - .012)], 0, 360, 16, .008, H('8A5A38'), ME, kenar=H('C98A54'))
    return yatik(q)


def avuc_panel():
    """avuç kapağı yarısı: köken menteşe (x=0), +X yönüne uzar"""
    p = P(); kutu(p, (.028, 0, -.004), (.050, .088, .012), ORTA); kutu(p, (.030, 0, -.012), (.030, .060, .008), KOYU); mil(p, (0, 0, 0), .007, .10, 'y'); return p


def valf():
    """bilek valfi: iki yarım bilezik + küçük çark (köken bilek, eksen -Z)"""
    q = P(); kabuk(q, [(.050, .035), (.062, .015), (.062, -.03), (.050, -.05)], 0, 360, 20, .012, METAL, ME, kenar=METAL_A)
    m = P(); kabuk(m, [(.030, .006), (.036, 0), (.030, -.006)], 0, 360, 14, .008, H('8A5A38'), ME, kenar=H('C98A54'))
    for k in range(3): kutu(m, (0, 0, 0), (.058, .007, .008), H('8A5A38'), ME, M=rot('y', 60 * k))
    mil(m, (0, 0, 0), .007, .05, 'y'); q.tasi(m, rot('x', -90), (0, -.01, -.082)); return yatik(q)


# ------------------------------------------------------------------ 138 namlu sırası: köken üst menteşe; namlular -Z'ye bakar
def namlu():
    p = P(); kutu(p, (0, -.055, .02), (.46, .10, .06), ORTA); mil(p, (0, 0, .02), .013, .50); kutu(p, (0, -.055, -.014), (.42, .072, .016), KOYU)
    for k in range(6):
        q = P(); kabuk(q, [(.020, 0), (.022, -.05), (.027, -.10)], 0, 360, 11, .007, METAL, ME, kenar=METAL_A); dolu(q, [(.016, -.01, IC), (.016, -.085, IC)], 9, IC); p.tasi(yatik(q), None, ((k - 2.5) * .070, -.055, -.015))
    return p


# ------------------------------------------------------------------ 145 kol zinciri: +Z boyunca 1 birim
def zincir_kol():
    q = P(); dolu(q, [(.035, .02, IC), (.05, -.5, IC), (.035, -1.0, IC)], 8, IC)
    for a in (0, 180): kabuk(q, [(.060, -.06), (.098, -.24), (.092, -.55), (.056, -.93)], a - 80, a + 80, 6, .022, kar(ORTA, KOYU, .1 + .3 * (a > 0)))
    kabuk(q, [(.108, -.20), (.120, -.30), (.108, -.40)], 0, 360, 12, .022, METAL, ME, kenar=METAL_A); top(q, (0, 0, 0), .085, kar(KOYU, ORTA, .45)); mil(q, (0, 0, 0), .026, .20)
    r = P(); r.tasi(q, rot('x', -90)); return r


def zincir_el():
    r = P(); r.tasi(el(4.2), rot('x', -90)); return r


def yelpaze():
    """omuz plakası dilimi: köken dipte, +Y uzar"""
    p = P(); kutu(p, (0, .16, 0), (.12, .32, .022), ORTA, daral=.45); kutu(p, (0, .19, -.012), (.07, .20, .014), KOYU, daral=.5); mil(p, (0, 0, 0), .014, .05, 'z'); return p


# ------------------------------------------------------------------ 147 uzak sıra: tek parça, iki duruş
def uzak(tur):
    p = P(); g = P(); g.tasi(govde(), None, (0, .94, 0)); g.tasi(pelerin(3 + tur), None, (0, .94, 0)); g.tasi(bas('AB'[tur]), rot('x', 10), (0, 1.555, 0)); g.tasi(cene('AB'[tur]), rot('x', -8), (0, 1.61, -.012)); g.tasi(bel(), None, (0, .86, 0))
    def zinc(kok, A, L, P_):
        M = np.eye(3); o = np.array(kok, float)
        for (ex, ez), l, q in zip(A, L, P_): M = M @ rot('z', ez) @ rot('x', ex); g.tasi(q, M, o); o = o + M @ np.array([0, -l, 0])
    for sx in (1, -1):
        D = ((95, 40), (35, 0), (10, 0)) if (tur == 0) == (sx > 0) else ((30, 16), (62, 0), (15, 0))
        for q, (x, y, z, L1, L2, r) in enumerate(((.265, 1.42, 0, .30, .29, .050), (.230, 1.21, .035, .24, .24, .038))):
            k = [(a + (-20 if q else 0), b * sx) for a, b in D]; b = bicak(.55, .036); zinc((sx * x, y, z), k + [(-15, 0)], (L1, L2, .10, 0), (uzuv(L1, r), uzuv(L2, r * .92, .74), el(1. if q == 0 else .8, sx), b))
        k = ((34, 5 * sx), (-52, 0), (10, 0)) if (tur == 0) == (sx > 0) else ((-16, 5 * sx), (-26, 0), (30, 0))
        zinc((sx * .085, .775, 0), k, (.36, .33, 0), (uzuv(.36, .058), uzuv(.33, .048, .72), ayak()))
    p.tasi(g, rot('x', -9)); return p


temiz()
for ad, q in (('hirR', hiruko(1)), ('hirL', hiruko(-1)), ('hiryuz', hiruko_yuz()), ('omur', halka_kuyruk()), ('igne', igne()), ('onkol', onkol()), ('halka', bilek_halka()), ('boru', boru()), ('avuc', avuc_panel()), ('valf', valf()),
              ('namlu', namlu()), ('zkol', zincir_kol()), ('zel', zincir_el()), ('yelpaze', yelpaze()), ('uzak0', uzak(0)), ('uzak1', uzak(1))): 
    o = nesne(ad, q)
    if ad.startswith('uzak'):      # kalabalık arka sıra: seyreltilmiş
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = .16; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d'); o.data.validate(clean_customdata=False)
yaz('yol')
