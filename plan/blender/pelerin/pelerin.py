"""Canavar pelerini parçaları (10 canavar, 2 hâl). blender -b --factory-startup -P pelerin.py -- <canavar,..|hep>
Oyun uzayı: kemik köküne göre, +X sol, +Y yukarı, +Z ön. Çıktı: _tmp/mod/pel/<o1|o2>_<canavar>_<yer>.json (+ .blend) -> tests/mod_aktar.gd (KLASOR=pel)
Katı parçalar parçalardan birleştirilip tek deri hâline getirilir (hacim örgüsü), göz çukuru / burun oyulur, dişler ayrı eklenir.
Kaynak: _tmp/ref/cloak/refsheet.jpg (Naruto 4 kuyruk iskeleti, Yugito, Yagura, Rōshi, Han, Utakata, Bee, Gaara) + refs/bijuu"""
import sys, os; sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/mod2")
from kit import *
import bmesh
SEC = sys.argv[sys.argv.index("--") + 1]
def bg(p): return V((p[0], -p[2], p[1]))   # oyun -> blender
def gb(p): return V((p.x, p.z, -p.y))
def tup(N, R, nj=20, m=12, yas=1., yon=(0, 0, 1)):   # iki ucu kapalı kavisli boru: [köşe], [yüz]
    Rf = lambda s: max(.0008, egri([(r, 0, 0) for r in R], s).x); O = [egri(N, j / nj) for j in range(nj + 1)]; u = V(yon); v, f = [], []
    for j, o in enumerate(O):
        t = (O[min(nj, j + 1)] - O[max(0, j - 1)]).normalized(); u = u - t * u.dot(t); u = u.normalized() if u.length > 1e-4 else t.orthogonal().normalized(); g = t.cross(u); r = Rf(j / nj)
        v += [o + (g * C(i / m * 2 * PI) + u * S(i / m * 2 * PI) * yas) * r for i in range(m)]
    for j in range(nj): f += [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for i in range(m)]
    f += [tuple(range(m))[::-1], tuple(nj * m + i for i in range(m))]; return v, f
def elp(c, r, d=(0, 0, 0), n=14):   # döndürülmüş elipsoit (derece)
    from mathutils import Euler
    M = Euler([math.radians(q) for q in d]).to_matrix(); r = V(r) if hasattr(r, "__len__") else V((r, r, r)); v, f, m = [], [], n * 2
    for j in range(1, n):
        for i in range(m): a, b = j / n * PI, i / m * 2 * PI; v.append(V(c) + M @ V((S(a) * C(b) * r.x, C(a) * r.y, S(a) * S(b) * r.z)))
    v += [V(c) + M @ V((0, r.y, 0)), V(c) + M @ V((0, -r.y, 0))]; T = len(v) - 2
    for j in range(n - 2): f += [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for i in range(m)]
    f += [(T, (i + 1) % m, i) for i in range(m)] + [(T + 1, (n - 2) * m + i, (n - 2) * m + (i + 1) % m) for i in range(m)]; return v, f
def nes(L):
    me = bpy.data.meshes.new("g"); v, f = [], []
    for a, b in L: k = len(v); v += [bg(p) for p in a]; f += [tuple(i + k for i in q) for q in b]
    me.from_pydata(v, [], f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("g", me); bpy.context.scene.collection.objects.link(o); return o
def kat(ad, ekle, oy=(), vox=.0045, yum=2, hedef=2600, sert=(), tur=1., tohum=.1, kok=None):
    """ekle: birleşecek hacimler, oy: oyulacaklar, sert: örgüye girmeden eklenen sivri parçalar (diş, tırnak)"""
    q = par(ad)
    if ekle:
        o = nes(ekle); bpy.context.view_layer.objects.active = o; md = o.modifiers.new("r", 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = vox; md.adaptivity = 0
        if oy:
            c = nes(oy); mc = c.modifiers.new("r", 'REMESH'); mc.mode = 'VOXEL'; mc.voxel_size = vox; c.hide_render = True; b = o.modifiers.new("b", 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; b.object = c
        s = o.modifiers.new("s", 'SMOOTH'); s.iterations = yum; s.factor = .5; ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(ev); n = sum(len(p.vertices) - 2 for p in me.polygons)
        o2 = bpy.data.objects.new("d", me); bpy.context.scene.collection.objects.link(o2)
        if n > hedef: d = o2.modifiers.new("d", 'DECIMATE'); d.ratio = hedef / n; me = bpy.data.meshes.new_from_object(o2.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.calc_loop_triangles(); bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); eg = [max(-1, min(1, (sum((e.calc_face_angle_signed(0) for e in x.link_edges if e.is_manifold), 0) / max(1, len(x.link_edges))) * 1.6)) for x in bm.verts]; bm.free(); k = len(q["v"])
        for i, x in enumerate(me.vertices): p = gb(x.co); q["v"].append(p); q["k"].append(V(kok) if kok else p); q["uv"].append((.5, 0.)); q["c"].append((tohum, 0., .5 + .5 * eg[i], tur))
        q["i"] += [k + i for t in me.loop_triangles for i in (t.vertices[0], t.vertices[2], t.vertices[1])]
        for x in [y for y in bpy.data.objects if y.name.split(".")[0] in ("g", "d")]: bpy.data.objects.remove(x)
    for v, f in sert:
        k = len(q["v"]); q["v"] += [V(p) for p in v]; q["k"] += [V(kok) if kok else V(p) for p in v]; q["uv"] += [(.5, 0.)] * len(v); q["c"] += [(tohum, 0., .85, tur)] * len(v)
        for g in f: q["i"] += [k + x for i in range(1, len(g) - 1) for x in (g[0], g[i], g[i + 1])]
def dis(o, yon, uz, r): o, yon = V(o), V(yon).normalized(); return tup([o - yon * uz * .25, o + yon * uz * .3, o + yon * uz * .7, o + yon * uz], [r, r * .9, r * .5, .0008], 5, 6)
def iki(L): return [x for sg in (1, -1) for x in L(sg)]
# ================================================================ kafatası: ortak anatomi, ölçüler canavara göre
def kafa(b, bey=(.108, .088, .112), bk=(0, .172, .012), kas=.030, bur=(.052, .042, .13), byer=(0, .098, .095), ug=.62, egim=-.10, elm=(.080, .098, .070), goz=(.050, .128, .118, .031), gd=(12, 0, 20), ag=16, cene=(.043, .020, .125), dn=(7, .017, .0052), kopek=.036, delik=(.014, .012), ek=(), oyek=(), sivri=(), hedef=3600, goz3=None):
    bx, by, bz = byer; gen, yuk, uz = bur; uc = V((0, by + egim * uz, bz + uz)); r_ = math.radians(ag)
    P1 = [elp(bk, bey), elp((0, .126, .055), (.082, .060, .070)), tup([(0, by + .012, bz - .05), (0, by + .006, bz + uz * .3), (0, by + egim * uz * .6, bz + uz * .7), tuple(uc)], [gen * 1.25, gen * 1.05, gen * (.5 + ug * .5), gen * ug], 14, 18, yuk / gen, (0, 1, 0))]
    P1 += iki(lambda s: [tup([(s * .022, goz[1] + goz[3] * 1.05, goz[2] + .012), (s * goz[0], goz[1] + goz[3] * 1.35, goz[2] + .006), (s * (goz[0] + goz[3] * 1.2), goz[1] + goz[3] * .7, goz[2] - .022)], [kas * .45, kas * .55, kas * .4], 10, 10), tup([(s * gen * .7, by + .010, bz + uz * .15), (s * elm[0], elm[1], elm[2]), (s * .098, .118, .005)], [.016, .017, .013], 12, 10)])
    oy = iki(lambda s: [elp((s * goz[0], goz[1], goz[2] + .006), (goz[3], goz[3] * .82, .050), (gd[0], s * gd[1], s * gd[2])), elp((s * delik[0], uc.y + yuk * ug * .45, uc.z - .006), (delik[1] * .6, delik[1], .022), (0, 0, -s * 18))]) + list(oyek) + [elp((0, .085, -.052), (.080, .10, .075))]
    D = lambda s, u, y: V((s * gen * (1.02 - (1 - ug) * u) * .86 * (1 - .55 * max(0, u - .82) / .18), y, bz + uz * (.12 + .84 * u))); T = []
    for i in range(dn[0]):
        u = i / (dn[0] - 1); y = by + egim * uz * u - yuk * (.62 - .16 * u); bu = dn[1] * (1. if i != dn[0] - 2 else kopek / dn[1])
        T += [dis(D(s, u, y), (0, -1, .10), bu, dn[2] * (1 if i != dn[0] - 2 else 1.55)) for s in (1, -1)]
    kat("o2_%s_kafa" % b, P1 + list(ek), oy, .0042, 2, hedef, T + list(sivri))
    # alt çene: arkadan mafsallı, açık ağız
    M = V((0, by - .030, bz - .055)); don = lambda p: M + V((p[0], C(r_) * (p[1] - M.y) - S(r_) * (p[2] - M.z), S(r_) * (p[1] - M.y) + C(r_) * (p[2] - M.z))); cg, ch, cu = cene; yb = by - yuk * .62 - .012
    CE = iki(lambda s: [tup([don((s * .078, by + .010, bz - .06)), don((s * .070, yb - .004, bz - .035)), don((s * cg, yb, bz + cu * .40)), don((s * cg * .45, yb + .004, bz + cu * .93)), don((0, yb + .004, bz + cu))], [ch * .8, ch * 1.1, ch, ch * .85, ch * .8], 20, 12)]); T2 = []
    for i in range(dn[0] - 1):
        u = (i + .5) / (dn[0] - 1); T2 += [dis(don((s * cg * (1.04 - .62 * u ** 1.6), yb + ch * .75, bz + cu * (.16 + .76 * u))), (0, 1, .02), dn[1] * (.9 if i != dn[0] - 2 else 1.5), dn[2]) for s in (1, -1)]
    kat("o2_%s_kafa" % b, CE, (), .0042, 2, 1000, T2)
    G_ = [elp((s * goz[0], goz[1], goz[2] - .018), (goz[3] * .62, goz[3] * .42, .014), (gd[0], 0, s * gd[2]), 9) for s in (1, -1)] + ([elp(goz3, .016, n=9)] if goz3 else []); kat("o2_%s_goz" % b, [], sert=G_, tur=2.)
def boyn(yol, R, halka=0., nj=22): return tup(yol, R, nj, 12)   # boynuz / kulak kemiği
def halkali(yol, r0, n, uc=.0015):   # yivli boynuz: üst üste halkalar
    return [tup(yol, [r0, r0 * .82, r0 * .55, uc], 26, 12)] + [elp(egri(yol, (i + .5) / n * .8), (r0 * (1.12 - .75 * i / n), r0 * .30, r0 * (1.12 - .75 * i / n)), (math.degrees(math.atan2((egri(yol, .05 + i / n * .8) - egri(yol, i / n * .8)).z, (egri(yol, .05 + i / n * .8) - egri(yol, i / n * .8)).y)), 0, -math.degrees(math.atan2((egri(yol, .05 + i / n * .8) - egri(yol, i / n * .8)).x, (egri(yol, .05 + i / n * .8) - egri(yol, i / n * .8)).y))), 8) for i in range(n)]
# ================================================================ gövde kemikleri
def govde(b, om=1., kab=4, kk=.0105, dik=.050, kur=True, on=.0):   # omurga dikenleri + sırttan saran kaburgalar + kürek + leğen
    for kem, ys, z0 in (("Spine", (.0, .045), -.105), ("Chest", (.01, .055), -.112), ("UpperChest", (.0, .045, .09), -.118)):
        E = []
        for y in ys: E += [elp((0, y, z0), (.020 * om, .015, .022)), tup([(0, y + .004, z0 - .008), (0, y + .008, z0 - .025 - dik * .5), (0, y - .004, z0 - .028 - dik)], [.010 * om, .0075, .0012], 8, 8)] + iki(lambda s: [tup([(s * .010, y, z0), (s * .040 * om, y + .006, z0 - .004)], [.0075, .005], 5, 8)])
        E.append(tup([(0, ys[0] - .02, z0 + .004), (0, ys[-1] + .025, z0 + .002)], [.0085, .0085], 5, 8)); kat("o2_%s_%s" % (b, kem), E, (), .0044, 1, 1100)
    for i in range(kab):
        kem, y = (("UpperChest", .055 - .042 * i) if i < 2 else ("Chest", .055 - .042 * (i - 2))); r = 1. - .05 * i; e = 1.02 + on
        kat("o2_%s_%s" % (b, kem), iki(lambda s: [tup([(s * .012, y + .016, -.116), (s * .085 * r, y + .022, -.108), (s * .142 * r, y - .006, -.030), (s * .132 * r, y - .040, .058 * e), (s * .070 * r, y - .058, .112 * e)], [kk * .9, kk * 1.05, kk * 1.1, kk * .95, .0018], 22, 9, .72)]), (), .0042, 1, 1500)
    if kur: kat("o2_%s_UpperChest" % b, iki(lambda s: [tup([(s * .045, .095, -.128), (s * .092, .060, -.134), (s * .070, -.010, -.130)], [.012, .021, .006], 10, 12, .35, (0, 0, 1)), tup([(s * .050, .098, -.126), (s * .120, .112, -.060), (s * .150, .098, -.010)], [.009, .010, .007], 10, 8)]), (), .0042, 1, 900)
    kat("o2_%s_Hips" % b, iki(lambda s: [tup([(s * .015, .030, -.108), (s * .082, .060, -.090), (s * .128, .040, -.020), (s * .105, .000, .070)], [.014, .017, .013, .004], 14, 10, .55, (0, 0, 1))]) + [elp((0, .015, -.108), (.032, .040, .018))], (), .0046, 2, 1100)
def uzuv(b, pen=.075, kal=1., dirsek=.06, par=4, bacak=True, kivrim=.35):   # ön kol çifte kemik + dirsek dikeni, el kemikleri + pençe, baldır, ayak pençesi
    for sg, s in ((1, "Left"), (-1, "Right")):
        kat("o2_%s_%sLowerArm" % (b, s), [tup([(sg * .000, .040 * kal, -.012), (sg * .10, .047 * kal, -.016), (sg * .215, .032, -.006)], [.017 * kal, .0105 * kal, .014 * kal], 12, 10), tup([(sg * .012, .012, -.048 * kal), (sg * .10, .008, -.052 * kal), (sg * .215, .008, -.034)], [.013 * kal, .0085 * kal, .011 * kal], 12, 10), tup([(sg * .015, .025, -.045), (sg * -.012, .040, -.050 - dirsek * .6), (sg * -.030, .062, -.052 - dirsek)], [.017 * kal, .011, .0012], 9, 9)], (), .0044, 1, 1000)
        E, T = [elp((sg * .022, .022, .0), (.024, .013, .030))], []
        for i in range(par):
            z = .036 - i * .072 / max(1, par - 1); E += [tup([(sg * .020, .024, z * .7), (sg * .075, .026, z), (sg * .118, .017, z * 1.12)], [.0075, .0060, .0080], 8, 8)]; T.append(tup([(sg * .108, .020, z * 1.10), (sg * (.120 + pen * .45), .026 - .004, z * 1.2), (sg * (.120 + pen * .85), .010 - pen * kivrim * .6, z * 1.24), (sg * (.120 + pen), -.004 - pen * kivrim, z * 1.24)], [.0100, .0098, .0060, .0008], 12, 8))
        T.append(tup([(sg * .030, .012, .046), (sg * .060, .010, .078), (sg * (.070 + pen * .35), -.006, .090)], [.0095, .0080, .0008], 8, 8)); kat("o2_%s_%sHand" % (b, s), E, (), .0042, 1, 900, T)
        if bacak:
            kat("o2_%s_%sLowerLeg" % (b, s), [elp((sg * .0, -.002, .052), (.030, .034, .016)), tup([(sg * .004, -.02, .050), (sg * .006, -.18, .050), (sg * .0, -.345, .040)], [.015 * kal, .0100 * kal, .0125], 14, 10), tup([(sg * .026, -.04, .030), (sg * .036, -.18, .020), (sg * .024, -.345, .015)], [.0085, .0060, .0085], 12, 8)], (), .0046, 1, 1000)
            kat("o2_%s_%sFoot" % (b, s), [], sert=[tup([(sg * (i - 1) * .028, -.030, .100), (sg * (i - 1) * .032, -.026, .150), (sg * (i - 1) * .035, -.056, .150 + pen * .65)], [.0125, .0110, .0008], 9, 8) for i in range(3)])
# ================================================================ kuyruklar: +Z boyunca (kök 0), uv.y = boy; oyun sallar
def kuyruk(b, L, R, yas=.8, yiv=None, nj=40, m=16, uc=None, omur=0, okal=1., diken=0., egr=.0):
    for h, o in ((1, 1.), (2, 1.25)):
        N = [(0, egr * S(s * PI) * L * o, s * L * o) for s in (0, .2, .4, .6, .8, 1)]
        boru("o%d_%s_kuyruk" % (h, b), N, [r * (1 if h == 1 else 1.12) for r in R], nj, m, yas, (0, 1, 0), 0., lambda s: s, .3, yiv)
        if uc:   # emici / diken / el kuyruğun kavisini izler
            q = par("o%d_%s_kuyruk" % (h, b)); k = len(q["v"]); uc("o%d_%s_kuyruk" % (h, b), L * o, 1 if h == 1 else 1.12)
            for i in range(k, len(q["v"])): d = V((0, egr * S(min(1, max(0, q["v"][i].z / (L * o))) * PI) * L * o, 0)); q["v"][i] = q["v"][i] + d; q["k"][i] = V(q["k"][i]) + d
    if omur:   # 2. hâl: kuyruğun sırtında omurlar (salınım payı = boy)
        L2 = L * 1.25; ad = "o2_%s_kuyrukkemik" % b
        for i in range(omur):
            s = .04 + .84 * i / omur; r = egri([(q, 0, 0) for q in R], s).x * 1.12; y = egr * S(s * PI) * L2 + r * yas * .82; g = .0145 * okal * (1 - .6 * s); k = len(par(ad)["v"]); kat(ad, [], sert=[elp((0, y, s * L2), (g * 1.7, g, g * 1.25), (0, 0, 0), 6), tup([(0, y, s * L2), (0, y + g * 1.6 + diken * (1 - .6 * s) * .6, s * L2 + g * .8), (0, y + g * 1.4 + diken * (1 - .6 * s), s * L2 + g * 3.2)], [g * .9, g * .6, .0008], 6, 7), tup([(-g * 2.6, y - g * .8, s * L2), (0, y + g * .2, s * L2), (g * 2.6, y - g * .8, s * L2)], [.0012, g * .55, .0012], 6, 6)])
            q = par(ad); q["c"][k:] = [(.1, s, .8, 1.)] * (len(q["v"]) - k); q["uv"][k:] = [(.5, s)] * (len(q["v"]) - k)
def pence1(b, uz=.10, r=.018, n=4, kiv=.4):   # 1. hâl: elin üstünde chakra pençesi
    for sg, s in ((1, "Left"), (-1, "Right")):
        for i in range(n): z = .040 - i * .080 / (n - 1); boru("o1_%s_%sHand" % (b, s), [(sg * .055, .006, z), (sg * (.10 + uz * .4), .014, z * 1.25), (sg * (.12 + uz * .8), .0 - uz * kiv * .5, z * 1.4), (sg * (.12 + uz), -uz * kiv, z * 1.4)], [r * .8, r, r * .62, .0006], 12, 9, sal=lambda q: q * .3, tohum=i * .23)
def ust1(b, yol, R, yas=.6, yon=(0, 0, 1), tohum=.0, ayna=True, m=12, nj=18, yer="Head"):   # 1. hâl baş parçası (kulak, boynuz, sap)
    for sg in ((1, -1) if ayna else (1,)): boru("o1_%s_%s" % (b, yer), [(sg * p[0], p[1], p[2]) for p in yol], R, nj, m, yas, yon, sal=lambda s: s * .5, tohum=tohum + (.4 if sg < 0 else 0))
K = {}
def kurama():
    b = "kurama"; ust1(b, [(.060, .185, .010), (.095, .270, -.010), (.135, .370, -.060), (.150, .440, -.130)], [.030, .040, .024, .0006], .45, tohum=.1); pence1(b, .105); kuyruk(b, 1.35, [.050, .082, .105, .108, .078, .0008], .75, lambda a, s: .06 * S(a * 2 * PI * 5 + s * 9) * S(s * PI), omur=15, diken=.030, egr=.10)
    kafa(b, bur=(.048, .038, .150), ug=.50, egim=-.16, gd=(10, 0, -24), dn=(8, .017, .005), kopek=.036, ek=iki(lambda s: [tup([(s * .062, .215, -.010), (s * .108, .300, -.030), (s * .150, .395, -.090), (s * .160, .455, -.165)], [.024, .030, .018, .0012], 22, 12, .42, (0, 0, 1)), tup([(s * .085, .12, .02), (s * .150, .115, -.055), (s * .185, .13, -.120)], [.014, .010, .0012], 10, 8)])); govde(b, kab=5, dik=.055); uzuv(b, .085)
def matatabi():
    b = "matatabi"; ust1(b, [(.058, .195, .020), (.078, .262, .012), (.090, .318, -.004), (.094, .350, -.018)], [.036, .034, .018, .0006], .40, tohum=.1); pence1(b, .125, .013, 4, .6); kuyruk(b, 1.45, [.036, .058, .072, .080, .062, .0008], .9, lambda a, s: .16 * S(a * 2 * PI * 3 + s * 16) * s, omur=18, okal=.8, diken=.016, egr=.16)
    kafa(b, bey=(.112, .086, .104), bur=(.050, .036, .072), byer=(0, .094, .098), ug=.72, egim=-.08, goz=(.050, .132, .116, .036), gd=(8, 0, -30), ag=20, cene=(.044, .017, .072), dn=(6, .013, .0042), kopek=.044, delik=(.009, .009), ek=iki(lambda s: [tup([(s * .064, .215, .010), (s * .086, .278, .004), (s * .098, .345, -.012)], [.028, .024, .0012], 14, 12, .36, (0, 0, 1))])); govde(b, .85, 5, .0085, .034); uzuv(b, .110, .85, .05, 4, True, .6)
def isobu():
    b = "isobu"; [ust1(b, [(x, .215 - x * .5, .02), (x * 1.3, .285 - x * .3, -.01), (x * 1.6, .345 - x * .5, -.05)], [.024, .018, .0006], 1., tohum=x) for x in (.03, .085)]; ust1(b, [(0, .23, .02), (0, .31, .0), (0, .38, -.05)], [.026, .02, .0006], 1., ayna=False); pence1(b, .080, .022, 3)
    def di(ad, L, o):
        for i in range(9): s = .10 + .09 * i; boru(ad, [(0, .05 * (1 - s * .5), s * L), (0, .105 * o * (1 - s * .4) + .03, s * L + .03), (0, .150 * o * (1 - s * .4) + .03, s * L + .085)], [.030 * (1 - s * .5), .018 * (1 - s * .5), .0006], 7, 8, sal=lambda q, s=s: s, tohum=i * .1)
    kuyruk(b, 1.25, [.088, .102, .092, .074, .052, .012], .62, lambda a, s: .08 * S(s * 60), uc=di, egr=.05)
    kafa(b, bey=(.120, .092, .112), bur=(.066, .040, .085), byer=(0, .096, .090), ug=.86, egim=-.20, goz=(.056, .134, .112, .028), gd=(0, 0, 10), ag=14, cene=(.062, .026, .092), dn=(8, .014, .0062), kopek=.020, ek=[boyn([(x, .225 - abs(x) * .55, .03), (x * 1.35, .300 - abs(x) * .4, .0), (x * 1.6, .365 - abs(x) * .6, -.05)], [.022, .015, .0012]) for x in (-.09, -.045, 0, .045, .09)])
    govde(b, 1.1, 2, .012, .02, False); uzuv(b, .065, 1.15, .045, 3)
    E = [elp((0, .015, -.150), (.185, .180, .062))]; oy = [elp((0, .015, -.105), (.165, .165, .058))] + [tup([(x - .02, -.18, -.215 + abs(x) * .4), (x, .02, -.222 + abs(x) * .4), (x + .02, .21, -.215 + abs(x) * .4)], [.0055, .0055, .0055], 12, 7) for x in (-.11, -.04, .04, .11)]   # sırtta oluklu kabuk
    kat("o2_%s_UpperChest" % b, E, oy, .0052, 2, 2400, [dis((x, y, -.185 + abs(x) * .35), (x * 3, .35 + y, -1), .085, .021) for x, y in ((-.12, .08), (-.045, .125), (.045, .125), (.12, .08), (-.09, -.04), (0, .02), (.09, -.04), (0, -.10))])
    izgara("o1_isobu_UpperChest", 30, 14, lambda u, w: V((S((u - .5) * PI) * .20 * S(w * PI) ** .6, .015 + .19 * C(w * PI), -.095 - .10 * C((u - .5) * PI) * S(w * PI) ** .8 * (1 + .06 * S(u * PI * 8)))), lambda u, w: (.3, .1, .5 + .5 * S(u * PI * 8), 0.))
def son_goku():
    b = "son_goku"
    for x, y, h, g in ((0, .235, .13, .026), (.052, .225, .11, .024), (.092, .190, .10, .022)): ust1(b, [(x, y, .035), (x * 1.3, y + h * .55, .030), (x * 1.55, y + h, -.005)], [g, g * .7, .0006], .7, tohum=x, ayna=x > 0)
    pence1(b, .070, .024, 4, .2); kuyruk(b, 1.50, [.040, .050, .054, .052, .046, .030], 1., lambda a, s: .10 * S(a * 2 * PI * 4 + s * 26), omur=20, okal=.8, diken=.010, egr=.20)
    kafa(b, bey=(.114, .090, .108), bur=(.062, .050, .070), byer=(0, .088, .098), ug=.88, egim=-.12, kas=.042, goz=(.048, .136, .118, .029), gd=(10, 0, -14), ag=22, cene=(.058, .027, .078), dn=(6, .015, .0062), kopek=.050, delik=(.016, .013), ek=[boyn([(x, .220 - abs(x) * .5, .045), (x * 1.3, .300 - abs(x) * .3, .050), (x * 1.6, .372 - abs(x) * .5, .010)], [.021, .015, .0012]) for x in (-.095, -.050, 0, .050, .095)]); govde(b, 1.15, 4, .0125, .030); uzuv(b, .055, 1.3, .050, 4, True, .2)
def kokuo():
    b = "kokuo"
    for x, h in ((.030, .17), (.070, .21)): ust1(b, [(x, .225, .030), (x * 1.4, .225 + h * .5, .030), (x * 1.75, .225 + h, -.020)], [.018, .013, .0006], 1., tohum=x)
    pence1(b, .060, .026, 2, .1); kuyruk(b, 1.10, [.034, .044, .050, .058, .066, .0008], .8, lambda a, s: .22 * S(a * 2 * PI * 3 + s * 11) * s ** 2, omur=13, okal=.8, diken=.012, egr=.12)
    kafa(b, bey=(.098, .082, .108), bur=(.042, .044, .185), byer=(0, .104, .090), ug=.70, egim=-.36, goz=(.056, .140, .098, .026), gd=(0, 0, 0), ag=10, cene=(.036, .016, .170), dn=(9, .0095, .0052), kopek=.010, delik=(.015, .014), ek=iki(lambda s: [boyn([(s * .034, .235, .030), (s * .050, .345, .036), (s * .066, .455, -.010)], [.016, .011, .0010]), boyn([(s * .074, .215, .005), (s * .120, .300, .0), (s * .158, .392, -.045)], [.015, .010, .0010])]) + [boyn([(0, .235, .055), (0, .320, .085), (0, .400, .085)], [.014, .009, .0010])]); govde(b, .95, 5, .0090, .062); uzuv(b, .040, 1.05, .035, 2, True, .1)
def saiken():
    b = "saiken"; ust1(b, [(.040, .215, .035), (.058, .300, .070), (.078, .385, .085), (.084, .430, .085)], [.018, .014, .013, .024], 1., tohum=.2); par("o1_saiken_Head"); [kure("o1_saiken_Head", (s * .084, .440, .085), .026, n=8) for s in (1, -1)]; pence1(b, .055, .026, 3, .1); kuyruk(b, 1.30, [.062, .096, .112, .104, .074, .010], .55, lambda a, s: .05 * S(s * 40), egr=-.05)
    # Utakata: yüzü tek beyaz oval; kemik yok sayılır: sümüğün içinden seçilen halkalar + iki göz sapı
    kat("o2_saiken_kafa", [elp((0, .135, .010), (.112, .125, .112))] + iki(lambda s: [tup([(s * .040, .225, .040), (s * .060, .315, .072), (s * .082, .405, .086)], [.022, .015, .014], 14, 12), elp((s * .084, .425, .088), .028)]), [elp((s * .044, .150, .122), (.026, .034, .030), (0, 0, s * -16), 10) for s in (1, -1)] + [elp((0, .070, .122), (.040, .020, .034), n=10)], .0045, 2, 2800, tur=3.); kat("o2_saiken_goz", [], sert=[elp((s * .044, .148, .098), (.017, .022, .010), (0, 0, s * -16), 9) for s in (1, -1)] + [elp((s * .088, .428, .106), .012, n=8) for s in (1, -1)], tur=2.)
    for kem, ys in (("UpperChest", (.09, .045, 0.)), ("Chest", (.05, .005)), ("Spine", (.04, -.005))): kat("o2_saiken_" + kem, [tup([(-.155 * g, y - .02, .045), (-.120 * g, y + .012, -.085), (0, y + .022, -.128), (.120 * g, y + .012, -.085), (.155 * g, y - .02, .045)], [.0015, .013, .018, .013, .0015], 26, 10, .7) for y in ys for g in (1.,)], (), .0046, 2, 1500)
    for sg, s in ((1, "Left"), (-1, "Right")): kat("o2_saiken_%sLowerArm" % s, [elp((sg * (.03 + .062 * i), 0, -.004), (.012, .060 - .004 * i, .058 - .004 * i)) for i in range(4)], [tup([(sg * -.02, 0, 0), (sg * .28, 0, 0)], [.046, .040], 4, 14)], .0046, 1, 1200); kat("o2_saiken_%sHand" % s, [], sert=[tup([(sg * .09, .012, z), (sg * .16, .016, z * 1.5), (sg * .215, -.004, z * 1.8)], [.013, .014, .009], 9, 9) for z in (-.035, 0, .035)], tur=3.)
def chomei():
    b = "chomei"; ust1(b, [(.030, .220, .050), (.055, .330, .085), (.105, .425, .080), (.150, .470, .040)], [.012, .009, .008, .0006], 1., tohum=.1); ust1(b, [(0, .225, .075), (0, .300, .130), (0, .385, .150)], [.024, .018, .0006], 1., ayna=False); pence1(b, .110, .012, 3, .7); kuyruk(b, .75, [.030, .034, .032, .028, .020, .0008], 1., lambda a, s: .25 * abs(S(s * 34)), omur=0, egr=.12)
    def kan(h, i, sg):   # damarlı kanat: Fū'nun belden açılan altı kanadı (kök 0, +X dışa)
        L, W, y = (1.25, .17, .40) if i == 0 else ((1.18, .15, .05) if i == 1 else (.95, .13, -.30)); L *= 1 if h == 1 else 1.1
        izgara("o%d_chomei_kanat%s%d" % (h, "L" if sg > 0 else "R", i), 14, 30, lambda u, s: V((sg * s * L, y * s ** 1.1 * L + (u - .5) * W * 2 * S(PI * min(1, .06 + s * .94)) ** .55 * (.35 + .65 * s), -.10 - .10 * s * L + .010 * S(u * PI * 3))), lambda u, s: (i * .2, s, .5 + .5 * abs(2 * u - 1), 0.))
    [kan(h, i, sg) for h in (1, 2) for i in range(3) for sg in (1, -1)]
    kafa(b, bey=(.106, .094, .112), bur=(.044, .034, .045), byer=(0, .090, .098), ug=.75, egim=-.3, kas=.020, goz=(.062, .142, .096, .042), gd=(0, 0, -34), ag=8, cene=(.034, .014, .040), dn=(4, .010, .0045), kopek=.012, delik=(.007, .005), ek=[boyn([(0, .225, .070), (0, .305, .130), (0, .400, .150), (0, .470, .120)], [.028, .022, .014, .0010])] + iki(lambda s: [tup([(s * .046, .075, .115), (s * .078, .035, .165), (s * .040, .000, .215)], [.017, .015, .0010], 14, 10), tup([(s * .050, .23, .040), (s * .078, .33, .055), (s * .135, .42, .020)], [.008, .006, .0010], 14, 8)])); uzuv(b, .120, .9, .10, 3, True, .7)
    for kem, ys in (("UpperChest", (.085, .025)), ("Chest", (.04,)), ("Spine", (.045, 0.))): kat("o2_chomei_" + kem, [elp((0, y, -.030), (.158, .036, .125), (-10, 0, 0)) for y in ys], [elp((0, y, .010), (.140, .06, .135)) for y in ys], .0048, 1, 1700)   # böcek zırhı: bindirmeli halkalar
def gyuki():
    b = "gyuki"; ust1(b, [(.075, .205, .010), (.155, .235, .015), (.205, .300, .045), (.200, .375, .085)], [.032, .030, .020, .0006], 1., tohum=.1); ust1(b, [(.050, .23, .0), (.085, .31, -.03), (.10, .39, -.02)], [.022, .015, .0006], 1., tohum=.3); pence1(b, .090, .024, 4, .3)
    def em(ad, L, o):
        for i in range(16): s = .14 + .05 * i; r = .030 * (1 - .75 * s); [boru(ad, [(sx * .030 * (1 - .6 * s) + r * S(q / 8 * 2 * PI), -.062 * o * (1 - .72 * s), s * L + r * C(q / 8 * 2 * PI)) for q in range(9)], lambda _: r * .30, 14, 6, sal=lambda q, s=s: s, tohum=.8) for sx in (1, -1)]
    kuyruk(b, 1.70, [.078, .082, .074, .060, .040, .0008], .9, uc=em, egr=.10)
    kafa(b, bey=(.112, .084, .108), bur=(.054, .048, .150), byer=(0, .098, .092), ug=.78, egim=-.26, goz=(.058, .138, .104, .027), gd=(0, 0, -20), ag=18, cene=(.046, .021, .135), dn=(8, .014, .0060), kopek=.022, delik=(.020, .015), ek=iki(lambda s: [boyn([(s * .080, .205, -.005), (s * .165, .222, .000), (s * .222, .285, .040), (s * .215, .372, .095)], [.031, .029, .019, .0012]), boyn([(s * .050, .235, -.010), (s * .092, .310, -.040), (s * .112, .395, -.030)], [.022, .015, .0010])])); govde(b, 1.2, 4, .0125, .040); uzuv(b, .070, 1.25, .060)
def jubi():
    b = "jubi"; ust1(b, [(.060, .215, .030), (.080, .290, .035), (.076, .365, .005)], [.020, .015, .0006], 1., tohum=.1); ust1(b, [(.092, .165, -.02), (.135, .215, -.05), (.150, .285, -.07)], [.018, .012, .0006], 1., tohum=.5); pence1(b, .080, .017, 4, .3)
    def el(ad, L, o):   # kuyruğun ucunda el (On Kuyruk'un kuyrukları elle biter)
        for i in range(4): a = -.6 + .4 * i; boru(ad, [(0, 0, L * .95), (S(a) * .055, .012, L * .97 + .055 * C(a)), (S(a) * .085, -.012, L * .97 + .105 * C(a))], [.022, .015, .0006], 8, 8, sal=lambda q: 1., tohum=.2 * i)
    kuyruk(b, 1.30, [.052, .060, .056, .046, .036, .030], .85, lambda a, s: .08 * S(s * 44), uc=el, omur=14, okal=.9, diken=.035, egr=.14)
    kafa(b, bey=(.116, .108, .112), bk=(0, .180, .008), bur=(.056, .044, .080), byer=(0, .086, .098), ug=.80, egim=-.06, goz=(.054, .118, .114, .024), gd=(0, 0, 24), ag=24, cene=(.058, .022, .090), dn=(9, .019, .0058), kopek=.026, delik=(.010, .008), oyek=[elp((0, .195, .118), (.036, .030, .030))], goz3=(0, .195, .096), ek=iki(lambda s: [boyn([(s * .070, .255, .010), (s * .094, .340, .015), (s * .082, .430, -.025)], [.022, .015, .0010]), boyn([(s * .100, .190, -.030), (s * .165, .235, -.060), (s * .190, .320, -.085)], [.019, .013, .0010])])); govde(b, 1.05, 5, .0105, .075); uzuv(b, .085, 1.05, .09)
def shukaku():   # Gaara: kum bedeni yer; 1. hâlde sağ kol + yarım yüz, 2. hâlde iki dev kol, baş, kuyruk. Tek hacim, mavi damarlı kum
    b = "shukaku"; tk = dict(vox=.0075, yum=4, tur=4.)
    def kol(h, sg, s, o):
        kat("o%d_shukaku_%sUpperArm" % (h, s), [elp((sg * .02, .010, 0), (.115 * o, .115 * o, .110 * o)), tup([(sg * -.02, 0, 0), (sg * .12, 0, 0), (sg * .26, -.005, 0)], [.080 * o, .090 * o, .080 * o], 12, 16), elp((sg * .05, .085 * o, -.02), (.05, .035, .05))], hedef=1500, **tk)
        kat("o%d_shukaku_%sLowerArm" % (h, s), [tup([(sg * -.03, 0, 0), (sg * .08, .012, -.005), (sg * .20, .006, 0), (sg * .28, 0, .0)], [.082 * o, .110 * o, .100 * o, .078 * o], 14, 18), elp((sg * .06, .05 * o, -.05 * o), (.07, .045, .05))], hedef=1600, **tk)
        E = [elp((sg * .055, 0, 0), (.090 * o, .058 * o, .095 * o))]; [E.append(tup([(sg * .08, .005, z), (sg * .17 * o, .022, z * 1.45), (sg * .25 * o, -.004, z * 1.65)], [.034 * o, .032 * o, .024 * o], 10, 12)) for z in (.062, 0, -.062)]; E.append(tup([(sg * .03, 0, .07), (sg * .08, -.004, .13 * o), (sg * .13 * o, -.02, .16 * o)], [.03 * o, .026 * o, .018 * o], 8, 10))
        kat("o%d_shukaku_%sHand" % (h, s), E, hedef=2000, **tk); kat("o%d_shukaku_%sHand" % (h, s), [], sert=[tup([(sg * .24 * o, -.002, z), (sg * .31 * o, .0, z * 1.05), (sg * .37 * o, -.055, z * 1.05)], [.023 * o, .018 * o, .0010], 9, 9) for z in (.102, 0, -.102)], tur=5.)
    kol(1, -1, "Right", 1.0); kol(2, -1, "Right", 1.28); kol(2, 1, "Left", 1.28)
    kat("o1_shukaku_Head", [elp((-.050, .155, .030), (.072, .100, .092)), tup([(-.050, .22, .0), (-.085, .29, -.015), (-.105, .335, -.03)], [.038, .024, .003], 10, 12, .6), tup([(-.03, .085, .09), (-.045, .078, .135)], [.034, .022], 6, 12)], [elp((-.050, .145, .118), (.024, .016, .030)), elp((.050, .13, .02), (.050, .16, .16))], hedef=1700, **{**tk, "vox": .006}); kat("o1_shukaku_goz", [], sert=[elp((-.050, .145, .104), (.016, .011, .010), n=9)], tur=2.)
    kat("o2_shukaku_kafa", [elp((0, .160, .005), (.128, .108, .120)), tup([(0, .105, .07), (0, .092, .150), (0, .078, .215)], [.070, .056, .040], 12, 18, .74, (0, 1, 0)), tup([(0, .062, .04), (0, .036, .130), (0, .030, .185)], [.058, .044, .026], 12, 16, .45, (0, 1, 0))] + iki(lambda s: [tup([(s * .075, .225, -.005), (s * .115, .295, -.020), (s * .140, .350, -.045)], [.044, .030, .003], 10, 12, .55), tup([(s * .02, .165, .115), (s * .062, .180, .105), (s * .10, .160, .07)], [.016, .018, .012], 8, 10)]), iki(lambda s: [elp((s * .056, .143, .122), (.028, .019, .034), (0, 0, s * 14))]) + [tup([(-.066, .066, .10), (-.05, .064, .19), (0, .058, .235), (.05, .064, .19), (.066, .066, .10)], [.009, .011, .012, .011, .009], 20, 10)], hedef=3200, **{**tk, "vox": .0055})
    kat("o2_shukaku_kafa", [], sert=[dis((s * (.052 - .012 * i), .068 - .001 * i, .120 + .028 * i), (0, -1, .1), .020, .0065) for i in range(4) for s in (1, -1)], tur=5.); kat("o2_shukaku_goz", [], sert=[elp((s * .056, .143, .108), (.018, .012, .012), (0, 0, s * 14), 9) for s in (1, -1)], tur=2.)
    kat("o2_shukaku_UpperChest", [elp((0, .035, -.045), (.200, .125, .125)), elp((0, .10, -.09), (.13, .07, .08))] + iki(lambda s: [elp((s * .15, .085, -.02), (.075, .065, .085))]), hedef=2400, **tk); kat("o2_shukaku_Hips", [elp((0, .025, -.010), (.192, .100, .150)), elp((0, .03, -.11), (.10, .09, .08))], hedef=1300, **tk)
    kuyruk(b, 1.45, [.095, .135, .165, .170, .135, .010], .85, lambda a, s: .06 * S(a * 2 * PI * 3 + s * 7), egr=.18)
for ad in (list("kurama matatabi isobu son_goku kokuo saiken chomei gyuki jubi shukaku".split()) if SEC == "hep" else SEC.split(",")):
    P.clear(); globals()[ad]()
    D = KOK + "_tmp/mod/pel/"; os.makedirs(D, exist_ok=True); top = 0
    for n, q in P.items():
        if not q["i"]: continue
        top += len(q["i"]) // 3; json.dump(dict(v=[round(x, 4) for p in q["v"] for x in p], k=[round(x, 4) for p in q["k"] for x in p], uv=[round(x, 4) for p in q["uv"] for x in p], c=[round(min(1, max(0, x / 6 if i == 3 else x)), 3) for p in q["c"] for i, x in enumerate(p)], i=q["i"], duz=0), open(D + n + ".json", "w"))
    print("PELERIN %-9s parca %d ucgen %d" % (ad, len(P), top))
print("PEL_OK")
