"""okibi.py -- Okibi (küllenmiş kor): yanan enerjiden dev muhafız. Alev beden = hacim ızgarası, yoğun kısımlar (yüz, el, levha, namlu) = ağ geçişi.
bash kos2.sh okibi.py <hacim,kati,agac,yuz> ; boyama: python okibi_boya.py. Birim ~5.5 m"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import shijima as S; from shijima import *
W_, H_, FX, UY = 1920, 1492, 1090, 910   # tuval, devin ekrandaki yeri, ufuk satırı
KAM = (-(FX - W_ / 2) / 78, -16.0, 3.1); FOV = 2 * math.degrees(math.atan(W_ / 2 / (78 * 16)))
HB, HR, HO = V3(.10, 8.55, 2.25), donus(-7, 17, 5), 1.02    # baş: küçük, omuzların arasından öne uzanmış
SR, ER, WR = V3(-2.7, 8.15, -.3), V3(-5.0, 8.05, .5), V3(-4.45, 10.15, 1.35); SL, EL, WL = V3(2.95, 7.35, .7), V3(5.25, 5.2, 1.3), V3(4.75, 2.05, 2.5)
KD = nrm((.82, .40, -.40)); KE = nrm(np.cross(nrm((.50, -.50, .70)), KD)); KG = WR + V3(.55, .62, .55)
def hacim():
    A = Alan((-8, -1.3, -5), (8, 15.2, 6.2), .05)
    # gövde: öne yıkılan dağ. dev sırt ve omuz, dar bel, alt taraf yok
    A.yol([(.5, -1.2, -2.0), (.45, 1.4, -1.9), (.3, 3.6, -1.5), (.0, 5.4, -.9)], [2.0, 1.35, .95, 1.15], .5)
    A.elp((0, 6.9, -.25), (2.35, 1.75, 1.45), .6, x=(1, -.16, .1), y=(0, 1, .28)); A.elp((-.1, 8.0, -.9), (2.9, 1.25, 1.3), .7, x=(1, -.14, .2))
    for s_, q in ((SR, 1), (SL, 1)): A.elp(s_, (1.45, 1.25, 1.3), .5)
    A.yol([(0, 8.1, .4), (.08, 8.5, 1.4), tuple(HB + V3(0, .1, -.6))], [1.0, .75, .62], .4); A.elp(HB + V3(0, .55, -.55), (.80, .62, .62), .2)
    A.yol([SR, SR * .5 + ER * .5 + V3(0, -.12, 0), ER], [1.05, .98, .72], .35); A.yol([ER, ER * .62 + WR * .38, ER * .2 + WR * .8, WR], [.72, 1.05, .66, .46], .3)
    A.yol([SL, SL * .5 + EL * .5 + V3(.1, .1, 0), EL], [1.1, 1.0, .78], .35); A.yol([EL, EL * .62 + WL * .38, EL * .2 + WL * .8, WL], [.78, 1.22, .80, .55], .3)
    f = A.f.copy(); K = Alan(A.lo, A.lo + (A.n - .5) * A.dx, A.dx); assert tuple(K.n) == tuple(A.n), (K.n, A.n); T = lambda y, z: (0.0 + (6.9 - y) * .07, y, z - .25 + (y - 6.9) * -.05)
    K.yol([T(3.2, -1.7), T(5.2, -1.2), T(7, -1.1), T(8.3, -.6)], [.16] * 4, .05)
    for sx in (1, -1):
        for k in range(6): y = 8.05 - .50 * k; w = 1.75 - .11 * max(0, k - 1); K.yol([T(y, -1.05), (sx * w * .8, y + .05, -1.1), (sx * w, y - .35, -.05), (sx * w * .66, y - .72, .85), (sx * .22, y - .72, 1.05)], [.07, .10, .11, .09, .03], .05)
    n1 = gurultu(A, (.95, .22, .95), (0, 0, 0), 3); n2 = gurultu(A, (2.4, .55, 2.4), (0, 0, 0), 9); nn = .62 * n1 + .38 * n2; x, y, z = A.xyz((slice(None),) * 3)
    src = f + (n2 - .5) * .35; eg = .135 + 1.55 * np.clip(nn - .36, 0, 1) ** 1.15; eg = np.where(y < 3.0, eg * 1.15, eg).astype(np.float32); tav = np.full(A.n, 1.35, np.float32); rz = [gurultu(A, (.42, .30, .42), (0, 0, 0), t) - .5 for t in (31, 47)]; ri = [gurultu(A, (1.3, .9, 1.3), (0, 0, 0), t) - .5 for t in (33, 49)]
    # yerden ayrı yanan alevler
    rg = np.random.default_rng(8); Y = Alan(A.lo, A.lo + (A.n - .5) * A.dx, A.dx)
    for i in range(46): a = rg.uniform(0, 6.28); r = rg.uniform(1.6, 6.4); q = rg.uniform(.10, .52) * (1.15 - r / 9); Y.elp((.4 + math.cos(a) * r, -.75, -.9 + math.sin(a) * r * .62), (q * 1.3, q, q), .1)
    src = np.minimum(src, Y.f); cur, age = alev(A, src, eg, tav, lambda j: ((rz[0][:, j] * 1.5 + ri[0][:, j] * 1.1 + .22), (rz[1][:, j] * 1.2 + ri[1][:, j] * .9 - .25)))
    np.savez(os.path.join(CIK, "okibi_hacim.npz"), lo=A.lo, dx=A.dx, g=np.stack([cur, age, f, K.f], -1).astype(np.float32)); print("hacim", A.n, flush=True)
def levha(c, X, Yy, en, boy_, sat, bom, dis=.10, ac=.12, dal=.0, dar=.16):
    """tek yönlü, az sayıda büyük levha: c üst orta, X enine, Yy aşağı yön; alt kenar düz değil"""
    X = nrm(X); Yy = nrm(Yy); N = nrm(np.cross(X, Yy)); c = V3(*c)
    for i in range(sat):
        def fn(U, V, i=i): v = (i + V * 1.28) / sat; w = (2 * U - 1); b = -bom * w * w * (1 + .2 * v) + ac * v * boy_ + dis * (V * 1.2) - .02 * i; e = en * .5 * (1 + dar * v); uz = v * boy_ + dal * boy_ / sat * V * (np.abs(((U * 3.0 + i * .37) % 1) - .5) * 2 - .5); return [c[k] + X[k] * w * e + Yy[k] * uz + N[k] * b for k in range(3)]
        izgara(fn, 90, 30, LEVHA, uv=lambda U, V, i=i: (U * 7 + i * 3.7, i + V * .999))
def maske():
    """demir savaş maskesi: az sayıda sert düzlem. çatık kaş kaması, derin göz oyuğu, kemikli elmacık, sıkılmış ve aşağı çekik ağız, köşeli çene"""
    A = Alan((-1.1, -1.4, -1.0), (1.1, 1.2, 1.35), .0125)
    A.elp((0, .20, -.06), (.72, .84, .80), .1); A.elp((0, -.55, .12), (.62, .62, .66), .12); A.elp((0, -.88, .34), (.36, .26, .40), .10)
    for sx in (1, -1):
        A.duz((sx * .46, -.42, .56), (sx * .80, -.06, .60), .02, lambda x, y, z: (x * sx > 0) & (y < .02)); A.duz((sx * .44, -.78, .46), (sx * .72, -.48, .50), .02, lambda x, y, z: (x * sx > 0) & (y < -.3)); A.duz((sx * .20, -.60, .76), (sx * .34, -.10, .93), .02, lambda x, y, z: (x * sx > 0) & (y < -.25))
    A.duz((0, -1.06, .60), (0, -.92, .40), .02, lambda x, y, z: y < -.7); A.duz((0, -.80, .80), (0, -.10, 1), .02, lambda x, y, z: y < -.2)
    for sx in (1, -1):
        A.elp((sx * .33, .27, .70), (.40, .080, .20), .03, x=(1, sx * .52, -.42 * sx), y=(0, .9, .5)); A.elp((sx * .28, .43, .68), (.30, .045, .14), .02, x=(1, sx * .75, -.40 * sx))   # kaş kamaları
        A.elp((sx * .43, -.15, .56), (.30, .075, .19), .035, x=(1, sx * .42, -.62 * sx), y=(0, .85, .5))   # elmacık sırtı
        A.elp((sx * .315, .055, .82), (.205, .110, .46), .02, "-", x=(1, sx * .40, -.42 * sx))   # derin göz oyuğu
        A.elp((sx * .110, -.265, .82), (.095, .060, .11), .025, y=(sx * -.3, 1, 0)); A.elp((sx * .105, -.318, .92), (.042, .022, .07), .01, "-")
        A.yol([(sx * .19, -.27, .84), (sx * .33, -.44, .74), (sx * .42, -.72, .60)], [.010, .034, .006], .008, "-"); A.yol([(sx * .33, -.30, .74), (sx * .47, -.50, .60), (sx * .52, -.74, .48)], [.006, .026, .004], .008, "-"); A.yol([(sx * .48, -.30, .60), (sx * .58, -.48, .42)], [.006, .018], .008, "-")   # keskin yanak yarıkları
    A.elp((0, -.02, .82), (.070, .30, .16), .03, y=(0, 1, -.28)); A.elp((0, -.235, .90), (.085, .070, .11), .03)
    for sx in (1, -1): A.duz((sx * .055, -.10, .93), (sx * .86, .10, .50), .01, lambda x, y, z: (np.abs(x) < .13) & (y > -.20) & (y < .16) & (z > .7))
    A.elp((0, -.475, .74), (.27, .050, .12), .03, y=(0, 1, .4)); A.elp((0, -.665, .71), (.24, .052, .12), .03, y=(0, 1, -.4))
    A.yol([(-.37, -.76, .60), (-.29, -.60, .74), (-.12, -.555, .85), (0, -.550, .87), (.12, -.555, .85), (.29, -.60, .74), (.37, -.76, .60)], [.006, .022, .022, .020, .022, .022, .006], .008, "-")
    A.elp((0, -.90, .70), (.17, .10, .12), .04); A.yol([(-.17, -.78, .76), (0, -.755, .80), (.17, -.78, .76)], [.006, .022, .006], .01, "-")
    for x in (-.045, .045): A.yol([(x, .20, .90), (x * 1.6, .36, .84)], [.012, .004], .01, "-")
    o = agla(A, A.f, "yuz", 1.0, {"isi": float(YUZ)}); bk = S.BH; S.BH = HO; koy(o, HB, HR); OBJ.append(o); E = Alan((-1, -.4, .1), (1, .5, 1.1), .010)
    for sx in (1, -1): E.yol([(sx * .20, .015, .565), (sx * .31, .050, .560), (sx * .42, .105, .48)], [.010, .026, .006], .01)
    o = agla(E, E.f, "goz", 1.0, {"isi": float(GOZ)}); koy(o, HB, HR); OBJ.append(o)
    # miğfer: sırtlı demir çanak, kaşa inen dik siper, yanlara açılan dört kat ense siperi
    st = lambda U, n: np.maximum(0, 1 - np.abs(((U * n) % 1) - .5) * 2 / .26) ** 1.3
    izgara(yerel(lambda U, V: (np.cos(U * 6.2832) * (.86 + .035 * st(U, 22)) * np.sin(V * 1.57) ** .72, .50 + .62 * np.cos(V * 1.57) + .05 * np.cos(U * 6.2832 + 1.57) * np.cos(V * 1.57), np.sin(U * 6.2832) * (.98 + .035 * st(U, 22)) * np.sin(V * 1.57) ** .72 - .10), HB, HR), 660, 50, KASK, uv=lambda U, V: (U * 22, V * .8))
    izgara(yerel(lambda U, V: (np.sin((U - .5) * 2.75) * (.88 + .17 * V), .56 - .20 * V - .07 * V * np.cos((U - .5) * 5.5) + .02 * V ** 6, np.cos((U - .5) * 2.75) * (1.0 + .20 * V) - .10), HB, HR), 120, 20, KASK, uv=lambda U, V: (.5, .8 + V * .19))
    for sx in (1, -1):
        for i in range(4):
            def fn(U, V, i=i, sx=sx): a = 1.12 + 1.95 * U; r = .93 + .20 * i + .27 * V + .05 * V * V; y = .50 - .25 * i - .34 * V + .10 * (i + V) * (1 - U) ** 3; return sx * np.sin(a) * r * 1.06, y, np.cos(a) * r * 1.02 - .10
            izgara(yerel(fn, HB, HR), 90, 22, LEVHA, uv=lambda U, V, i=i: (U * 9 + i * .5, i + V * .999))
        izgara(yerel(lambda U, V: (sx * (.97 + .34 * V + .06 * np.sin(U * np.pi)), .46 - .40 * (1 - U) * (1 - .3 * V) + .16 * V, .36 + .20 * V + .10 * (1 - U)), HB, HR), 24, 20, KASK, uv=lambda U, V: (.5, V * .99))
    # tepe nişanı: üstü açık halka içinde tek kor tanesi
    c = V3(0, .98, 1.02); boru([V3(*HB) + HR @ (c + V3(math.sin(q) * .40, -math.cos(q) * .40, -.10 * (1 - math.cos(q)))) * HO for q in np.linspace(-2.55, 2.55, 15)], [.006, .034, .046, .052, .056, .06, .062, .062, .062, .06, .056, .052, .046, .034, .006], MADEN, 14, 90, ov=.5)
    boru([V3(*HB) + HR @ (c + V3(0, q, 0)) * HO for q in (-.14, -.06, .05, .20, .34)], [.02, .085, .075, .035, .003], MADEN, 14, 40, ov=.6); boru([V3(*HB) + HR @ V3(0, a, b) * HO for a, b in ((.48, 1.06), (.60, 1.05), (.72, 1.03))], [.05, .04, .04], MADEN, 12, 12)
    S.BH = bk
def kati():
    maske()
    # omuz levhaları: çok büyük, asimetrik
    levha(SL + V3(.25, 1.25, .55), (.62, -.12, -.78), (.62, -.76, .22), 3.5, 3.4, 4, .75, .16, .10, .5); levha(SR + V3(-.05, 1.35, .35), (.80, -.05, .60), (-.62, -.62, .48), 3.1, 2.5, 3, .65, .16, .12, .5)
    levha((-.05, 7.9, 1.12), (1, -.13, .05), (.03, -.97, -.24), 3.5, 2.7, 4, 1.05, .13, .05, .35, -.42)   # göğüs
    for x, w, L, ty in ((-1.55, 1.25, 2.1, -.30), (-.35, 1.35, 2.5, -.05), (.95, 1.35, 2.3, .16), (2.0, 1.1, 1.8, .42)): levha((x * .62 + .15, 5.35, .42 - abs(x) * .22), (1, 0, -x * .28), (ty * .8, -.95, .30), w, L, 3, .16, .12, .14, .8)   # etek levhaları: aralıklı
    f = nrm(WL - EL); levha(EL + f * .35 + V3(.15, .1, .95), (.93, .30, .12), f, 2.0, 2.4, 3, .62, .10, -.08, .5); f = nrm(WR - ER); levha(ER + f * .15 + V3(-.1, 0, .92), (.95, -.2, 0), f, 1.8, 1.9, 3, .60, .10, -.10, .5)
    A = Alan((2.0, -1.6, .6), (7.4, 3.6, 6.4), .035); el(A, WL, nrm((-.10, -.62, .72)), nrm((-.05, -.74, -.62)), -1, 1.42, ((4, 26, 20), (-2, 24, 22), (2, 28, 22), (10, 26, 24)), .34, (10, 16), k=.14, sivri=False, ince=1.42); A.elp(WL + V3(-.05, -.45, .55), (.80, .62, .55), .25); OBJ.append(agla(A, A.f, "sol_el", 1.0, {"isi": float(BEDEN)}))
    a = nrm(WR - ER); n = nrm(np.cross(KD, a)); 
    if n @ V3(0, 0, 1) > 0: n = -n
    a2 = nrm(np.cross(n, KD)); a2 = a2 if a2 @ a > 0 else -a2; GR = KG - KD * .95; w = GR - a2 * 1.0 - n * .42; A = Alan(w - 2.3, w + 2.3, .035); el(A, w, a2, n, -1, 1.22, (72, 84, 62), .02, (48, 52), k=.09, sivri=False, ince=1.12); OBJ.append(agla(A, A.f, "sag_el", 1.0, {"isi": float(BEDEN)})); print("bilek", w, WR)
    kilic(KG, KD, KE, 9.4, 2.9, 1.45)
def gecis_yaz(ad, res, kam, bak, fov, shift=None):
    kamera(kam, bak, fov, res); c = bpy.context.scene.camera; c.data.shift_y = shift or 0; bpy.context.view_layer.update(); d = veri(OBJ, OBJ); M = np.array(c.matrix_world, np.float32); np.savez(os.path.join(CIK, ad + ".npz"), n=d["n"].astype(np.float16), v=d["v"].astype(np.float32), p=d["p"].astype(np.float32), m=d["m"], kam=np.array(kam, np.float32), M=M, fov=fov, shift=shift or 0, res=res); print(ad, flush=True)
def agac_yaz():
    """oyunun kendi ağaçları, devin önünde; güneş + ruhun ışığı"""
    ka = getir(os.path.join(AS, "world_bl", "common", "tree_broadleaf_a.glb"), "agac_a"); mz = max((o.matrix_world @ Vector(c)).z for o in ka.objects if o.type == "MESH" and not o.hide_render for c in o.bound_box); print("agac boyu", mz); sc = bpy.context.scene; C = []; rg = np.random.default_rng(3)
    for x, y, h in ((-3.6, -3.6, 2.1), (-2.5, -4.3, 1.8), (2.1, -4.6, 1.9), (6.9, -3.4, 2.3), (-5.4, -2.2, 2.2), (.4, -3.7, 1.35)): e = bpy.data.objects.new("a", None); e.instance_type = "COLLECTION"; e.instance_collection = ka; e.location = (x, y, -.05); e.rotation_euler = (0, 0, rg.uniform(0, 6)); e.scale = (h / mz,) * 3; sc.collection.objects.link(e); C.append(e)
    for gece in (0, 1):
        w = sc.world.node_tree; w.nodes.clear(); o = w.nodes.new("ShaderNodeOutputWorld"); b = w.nodes.new("ShaderNodeBackground"); w.links.new(b.outputs[0], o.inputs[0]); b.inputs[0].default_value = (.05, .08, .16, 1) if gece else (.50, .68, .95, 1); b.inputs[1].default_value = .30 if gece else .55; L = []
        s = bpy.data.lights.new("g", "SUN"); s.energy = .12 if gece else 2.6; so = bpy.data.objects.new("g", s); so.rotation_euler = (math.radians(40), math.radians(38), 0); sc.collection.objects.link(so); L.append(so)
        for p, g in (((0, -1.6, 1.5), 330), ((3.8, -2.0, 1.5), 240), ((-3.5, -1.0, 2.0), 260), ((0, -3.0, 6.5), 260)): l = bpy.data.lights.new("r", "POINT"); l.energy = g * (1.0 if gece else .55); l.color = (.30, 1.0, .85); l.shadow_soft_size = .4; lo = bpy.data.objects.new("r", l); lo.location = p; sc.collection.objects.link(lo); L.append(lo)
        kamera(KAM, (KAM[0], 0, KAM[2]), FOV, (W_, H_)); sc.camera.data.shift_y = (UY - H_ / 2) / W_; sc.eevee.use_shadows = True; sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_mode = "RGBA"; sc.render.film_transparent = True; sc.eevee.taa_render_samples = 24; sc.render.filter_size = 1.2; p = os.path.join(CIK, "okibi_agac%d.exr" % gece); sc.render.filepath = p; bpy.ops.render.render(write_still=True); np.save(os.path.join(CIK, "okibi_agac%d.npy" % gece), oku(p).astype(np.float16)); os.remove(p)
        for l in L: bpy.data.objects.remove(l)
if __name__ == "__main__":
    isler = sys.argv[sys.argv.index("--") + 1].split(","); temizle()
    if "hacim" in isler: hacim()
    if "agac" in isler: agac_yaz()
    if "kati" in isler or "yuz" in isler: kati()
    if "kati" in isler: gecis_yaz("okibi_kati", (W_, H_), KAM, (KAM[0], 0, KAM[2]), FOV, (UY - H_ / 2) / W_)
    if "yuz" in isler: gecis_yaz("okibi_yuz", (1500, 1200), (HB[0] - 1.3, -HB[2] - 7.2, HB[1] - 1.5), (HB[0], -HB[2], HB[1] - .02), 27)
