"""hitai.py: alın koruyucu KALIBI (2026-12-27, kullanıcı: "kafa itemlerini de 3d geçirebilir miyiz blender, alın bandından başlayıp").
Kaynak: refs/bands/*.jpg (anime alın koruyucuları), refs/bands/svg/<köy>.svg (wiki'nin resmi köy armaları).
Plaka: pahlı kalın çelik levha, köşelerde dört perçin, arma levhaya Blender'da boole ile KAZINIR (gerçek oyuk); kaçak (slashed) türünde
armanın üstünden çapraz bıçak çiziği. Kumaş bant: yuvarlak kesitli dolgulu şerit, iki kenarda ip dikişi, arkaya doğru yumuşak kıvrımlar.
Çıktı düz plaka / düz şerit uzayında (x: yay boyu m, y: yükseklik m, z: dışa m; bant için x = açı rad): oyun her kafaya ve saça
bugünkü oturma halkasıyla sarar (godot/data/band/hitai.bin).
blender -b --python hitai.py"""
import bpy, bmesh, os, sys, json, math, struct
from mathutils import Vector, Matrix
import numpy as np

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SVG = os.path.join(KOK, "refs", "bands", "svg")
CIK = os.environ.get("HITAI_CIK", os.path.join(KOK, "_tmp", "hitai")); os.makedirs(CIK, exist_ok=True)
KOYLER = [k[:-4] for k in sorted(os.listdir(SVG)) if k.endswith(".svg")]
PW, PH, PT, BEV = 0.124, 0.037, 0.0045, 0.0035          # plaka: yay boyu, yükseklik, kalınlık, pah (oyundaki eski plakanın ölçüsü)
SH, SWMAX, OY = 0.0235, 0.084, 0.0013                     # arma yüksekliği, en çok eni, kazı derinliği
STEEL = (0.78, 0.80, 0.85)


def temiz():
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete()
    for c in (bpy.data.curves, bpy.data.meshes):
        for x in list(c): c.remove(x)


def arma(koy, SH=SH, SWMAX=SWMAX):
    """resmi SVG'nin kenar hattı (_tmp/hitai/kontur.json: SVG 800 px'e çizilir, cv2 kenar hattı; wiki armalarının çoğu yalnız çizgi, dolgu yok)
    → dolgulu düz ağ (z=0), ortada, SH yüksekliğe ölçekli"""
    K_ = json.load(open(os.path.join(KOK, "_tmp", "hitai", "kontur.json")))[koy]; L = [np.array(c, float) for c in K_["c"]]
    P = np.concatenate(L); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; s = min(SH / (hi[1] - lo[1]), SWMAX / (hi[0] - lo[0]))
    bm = bmesh.new(); E = []
    for q in L:
        vs = [bm.verts.new(((x - c[0]) * s, -(y - c[1]) * s, 0)) for x, y in q]
        for k in range(len(vs)): E.append(bm.edges.new((vs[k], vs[(k + 1) % len(vs)])))
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=E)
    def icinde(x, y):                                                                               # tek-çift kuralı: delikler boş kalır
        n = 0
        for q in L:
            Q = (q - c) * s * [1, -1]; a, b = Q, np.roll(Q, -1, 0); m = (a[:, 1] > y) != (b[:, 1] > y); xs = a[m, 0] + (y - a[m, 1]) * (b[m, 0] - a[m, 0]) / (b[m, 1] - a[m, 1]); n += int((xs > x).sum())
        return n % 2 == 1
    sil = [f for f in bm.faces if not icinde(*f.calc_center_median()[:2])]; bmesh.ops.delete(bm, geom=sil, context="FACES")
    me = bpy.data.meshes.new("arma"); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new("arma", me); bpy.context.scene.collection.objects.link(ob); return ob


CZ_EN, CZ_ACI = .0052, math.radians(-7)          # kaçak çiziği: en, eğim


def yarik(PW, en):
    L = PW / 2 - BEV - .0015; ust = [(-L, .0002), (-L * .55, .8), (0, 1.0), (L * .6, .75), (L, .0002)]
    bm = bmesh.new(); R = []
    for x, k in ust:
        h = en / 2 * k if k > .01 else .0003; R.append([bm.verts.new((x, h, .003)), bm.verts.new((x, h * .55, -.0022)), bm.verts.new((x, -h * .55, -.0022)), bm.verts.new((x, -h, .003))])
    for p, q in zip(R, R[1:]):
        for i in range(4): bm.faces.new((p[i], p[(i + 1) % 4], q[(i + 1) % 4], q[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("yarik"); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new("yarik", me); bpy.context.scene.collection.objects.link(ob); ob.rotation_euler = (0, 0, CZ_ACI); return ob


def plaka(koy, kacak, PW=PW, PH=PH, SH=SH, SWMAX=SWMAX):
    temiz()
    bpy.ops.mesh.primitive_cube_add(size=1); pl = bpy.context.active_object; pl.scale = (PW, PH, PT); bpy.ops.object.transform_apply(scale=True); pl.location = (0, 0, PT / 2); bpy.ops.object.transform_apply(location=True)
    m = pl.modifiers.new("pah", "BEVEL"); m.width = BEV; m.segments = 3; m.limit_method = "ANGLE"; bpy.ops.object.modifier_apply(modifier="pah")
    ar = arma(koy, SH, SWMAX); so = ar.modifiers.new("kal", "SOLIDIFY"); so.thickness = OY + .004; so.offset = 0; bpy.context.view_layer.objects.active = ar; bpy.ops.object.modifier_apply(modifier="kal"); ar.location.z = PT
    kes = [ar]
    if kacak:                                                                                       # kaçak ninja: armanın üstünden bıçakla çizilmiş çapraz çizik
        # 2027-01-01 kullanıcı "rogue olunca çizik yok": 1,6 mm'lik çizik uzaktan görünmüyordu; anime gibi levhayı boydan boya yaran, uçları sivrilen derin yarık
        cz = yarik(PW, CZ_EN * PH / .037); cz.location.z = PT; kes.append(cz)
    for k in kes:
        b = pl.modifiers.new("oy", "BOOLEAN"); b.operation = "DIFFERENCE"; b.object = k; b.solver = "EXACT"; bpy.context.view_layer.objects.active = pl; bpy.ops.object.modifier_apply(modifier="oy")
    for k in kes: bpy.data.objects.remove(k)
    bm = bmesh.new(); bm.from_mesh(pl.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update()
    V, N, C, I = [], [], [], []
    for f in bm.faces:
        n = f.normal; oyuk = all(p.co.z < PT - 2e-4 for p in f.verts) and n.z > -.2 and all(abs(p.co.x) < PW / 2 - BEV and abs(p.co.y) < PH / 2 - BEV for p in f.verts)
        kenar = n.z < .9 and not oyuk
        c_ = f.calc_center_median(); ciz = kacak and oyuk and abs(-math.sin(CZ_ACI) * c_.x + math.cos(CZ_ACI) * c_.y) < CZ_EN * PH / .037 / 2 + 1e-4 and c_.z < PT - .0004
        col = tuple(s * (.16 if ciz else .42 if oyuk else .80 if kenar else 1.0) for s in STEEL)
        for p in f.verts:
            sn = (0.0, 0.0, 1.0) if (not kenar and n.z > .9) else (p.normal if kenar and not oyuk else n)          # yüz ve oyuk tabanı düz, pah yumuşak, oyuk duvarı keskin
            I.append(len(V)); V.append(p.co[:]); N.append(tuple(sn)); C.append(col + (0.0,))
    bm.free()
    # perçinler: köşelerde yarım küre başlı
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy, r = sx * (PW / 2 - .0085), sy * (PH / 2 - .0075), .0032
            for i in range(6):
                for k in range(12):
                    def pt(i_, k_):
                        th, ph_ = (i_ / 6) * math.pi / 2, k_ / 12 * 2 * math.pi; d = Vector((math.cos(ph_) * math.cos(th), math.sin(ph_) * math.cos(th), math.sin(th) * .7)).normalized()
                        return (cx + r * math.cos(ph_) * math.cos(th), cy + r * math.sin(ph_) * math.cos(th), PT + r * .7 * math.sin(th)), tuple(d)
                    q = [pt(i, k), pt(i, k + 1), pt(i + 1, k + 1), pt(i + 1, k)]
                    for a in (0, 1, 2, 0, 2, 3):
                        I.append(len(V)); V.append(q[a][0]); N.append(q[a][1]); C.append(tuple(s * .62 for s in STEEL) + (0.0,))
    return np.array(V, np.float32), np.array(N, np.float32), np.array(C, np.float32), np.array(I, np.int32)


def bant():
    """kumaş şerit: x = açı (-π..π, ön +π/2), y yükseklik (-.5..+.5 bant boyunun oranı), z dışa (m). Renk alfası 1: oyun bandın rengiyle çarpar"""
    na, npf = 144, 9; A = np.linspace(-np.pi, np.pi, na + 1)
    prof = [(-.50, .0000), (-.49, .0003), (-.45, .0005), (-.20, .0006), (0, .0006), (.20, .0006), (.45, .0005), (.49, .0003), (.50, .0000)]          # başa sarılı tek kat bez (kullanıcı: "incecik, altı dolu değil, bez"): 0,6 mm
    V, N, C, I = [], [], [], []
    G = np.zeros((na + 1, npf, 3)); sirt = lambda a: np.clip(-np.sin(a), 0, 1)
    for i, a in enumerate(A):
        kir = .0005 * sirt(a) * np.sin(a * 9 + 1.3) + .0005 * np.sin(a * 23)            # arkada düğüme doğru toplanan yumuşak kıvrım
        for k, (yy, zz) in enumerate(prof): G[i, k] = (a, yy * (1 - .10 * sirt(a) ** 2), zz + kir * (1 - abs(yy) * 1.6))
    for i in range(na + 1):
        for k in range(npf):
            yy, zz = prof[k]; dz = (prof[min(k + 1, npf - 1)][1] - prof[max(k - 1, 0)][1]) / max(prof[min(k + 1, npf - 1)][0] - prof[max(k - 1, 0)][0], 1e-6) * .037
            n = np.array([0, -dz, 1.0]); n /= np.linalg.norm(n); kenar = k in (0, npf - 1)
            dok = .93 + .07 * (np.sin(G[i, k, 0] * 260) * np.sin(yy * 40) > 0)          # kumaş dokusu: ince çapraz ışıltı
            sh = (.70 if kenar else 1.0) * dok * (1 - .10 * abs(yy) * 2)
            V.append(G[i, k]); N.append(n if not kenar else np.array([0, np.sign(yy) * 1.0, .3]) / 1.044); C.append((sh, sh, sh, 1.0))
    for i in range(na):
        for k in range(npf - 1):
            a, b, c, d = i * npf + k, (i + 1) * npf + k, (i + 1) * npf + k + 1, i * npf + k + 1; I += [a, c, b, a, d, c]          # dışa bakan yüz saat tersi (Blender kuralı; oyun çevirir)
    # iç yüz: bezin arkası (alttan / içten bakınca tek kat kumaş görünür, kutu değil)
    n0 = len(V)
    for i in range(na + 1):
        for k in range(npf):
            g_ = G[i, k].copy(); g_[2] = -.0003; V.append(g_); N.append(np.array([0, 0, -1.0])); C.append((.62, .62, .62, 1.0))
    for i in range(na):
        for k in range(npf - 1):
            a, b, c, d = n0 + i * npf + k, n0 + (i + 1) * npf + k, n0 + (i + 1) * npf + k + 1, n0 + i * npf + k + 1; I += [a, b, c, a, c, d]
    # ip dikişi: iki kenarda kesik kesik kabarık ilmek
    for yy in (-.38, .38):
        for i in range(0, na, 2):
            a0, a1 = A[i] + .006, A[i] + (A[1] - A[0]) * 1.4; z0 = .0006 + .0002
            q = [(a0, yy - .025, z0), (a1, yy - .025, z0), (a1, yy + .025, z0 + .0003), (a0, yy + .025, z0 + .0003)]
            for j_ in (0, 2, 1, 0, 3, 2): I.append(len(V)); V.append(q[j_]); N.append((0, 0, 1.0)); C.append((.55, .55, .55, 1.0))
    return np.array(V, np.float32), np.array(N, np.float32), np.array(C, np.float32), np.array(I, np.int32)


def yaz(parcalar):
    bas, by = {}, b""
    for ad, (V, N, C, I) in parcalar.items():
        bas[ad] = [len(by), len(V), len(I)]; by += V.astype("<f4").tobytes() + N.astype("<f4").tobytes() + C.astype("<f4").tobytes() + I.astype("<i4").tobytes()
    with open(os.path.join(CIK, "hitai.bin"), "wb") as f: f.write(json.dumps({"parca": bas, "pw": PW, "ph": PH, "olcu": {ad: [float(np.ptp(v[0][:, 0])), float(np.ptp(v[0][:, 1]))] for ad, v in parcalar.items()}}).encode() + b"\n" + by)
    print("HITAI_OK", {k: (v[1], v[2] // 3) for k, v in bas.items()})


P = {"bant": bant()}
for koy in KOYLER:
    for kacak in (False, True):
        P["plaka_%s%s" % (koy, "_k" if kacak else "")] = plaka(koy, kacak)
        P["plaka_%s%s_g" % (koy, "_k" if kacak else "")] = plaka(koy, kacak, .232, .046, .030, .110)          # geniş plaka (Tobirama: şakaktan şakağa); arma gerilmez
P["plaka_abura"] = plaka("abura", False, .132, .056, .040, .060)          # Jiraiya: köy arması yerine 油 (ref jiraiya_2/3/4)
yaz(P)
