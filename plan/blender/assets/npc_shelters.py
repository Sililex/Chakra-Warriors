"""CW05 yağmur / kum / kar sığınakları (SAÇAK, C grubu): bölgeye göre 5 tip saçak / revak modülü.
Kullanım: blender -b --python npc_shelters.py -- [ad ...]
Ortak düzen: orijin = kuru alanın ön kenarı ortası (zemin z=0); arka duvar +Y'de, saçak -Y'ye (sokağa) taşar.
Altında 3 x 1,6 m kuru alan (2-4 kişi ayakta). Çarpışma: zemin / basamak / duvar / direk / çatı (-col). Işık: emissive fener
(oyun kendi ışığını ekleyecekse "lamp_*" boşunun yerine koyar). Hareket: tek aksiyon "<asset>_loop" — fener, perde,
gerçek 3B su damlaları (saçak ucunda boncuk olur, ivmeyle düşer, birikintide biter).
Kaynak: 15_siginak.csv / 06_yerel.csv hava tarifleri (Konoha: taş basamaktan 2 m uzak; Suna: kum fırtınasında kapalı revak;
Kiri: sis/rıhtım; Ame: yağmur normal, oluk; Kumo/Shimo: kar fırtınasında kapalı galeri).
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _npc_kit as NK
from _npc_kit import K, A, Vector, Matrix
import bpy

B = {}


def item(fn):
    B["npc_sh_" + fn.__name__] = fn
    return fn


def finish(root, name, rig, budget=6000):
    t = NK.eval_tris(root)
    print("NPC_SH", name, "tris=%d" % t, "OK" if t <= budget else "OVER")
    NK.record(name, tris=t, budget=budget, anims=[name + "_loop"],
              cols=len([o for o in root.children_recursive if o.name.endswith("-col") or o.name.endswith("-colonly")]))
    A.finish_anim(root, name, rig, NK.N, check_frames=(0, 20, 40, 60, 80), view=(25, 12))


def droplet(parent, name, c, m, s=1.0):
    return NK.lathe(parent, name, [(0, -0.018 * s), (0.008 * s, -0.01 * s), (0.006 * s, 0.004 * s), (0, 0.016 * s)], m, segs=6, center=c)


def drops(items, root, pts, ground, m_water, k=4, s=1.0, seed=1, puddle=None):
    """pts: damla noktaları (saçak / oluk ucu). Her damla kendi kemiği; birikinti zeminde."""
    rnd = random.Random(seed)
    for i, p in enumerate(pts):
        p = Vector(p)
        o = droplet(root, "drop%d_%d" % (seed, i), p, m_water, s)
        ph0 = rnd.random()
        kk = k + (i % 2)
        items.append(dict(bone="drop%d_%d" % (seed, i), pivot=p, tail=(0, 0, -0.05), objs=[o],
                          mat_fn=(lambda top, a, b: (lambda f, ph, rest: NK.drop_mat(rest, top, ground, a, b, f)))(p.z, ph0, kk)))
        if puddle:
            NK.loft(root, "pud%d_%d" % (seed, i), [NK.ell((p.x, p.y, ground + 0.002), 0.14, 0.10, 8), NK.ell((p.x, p.y, ground + 0.004), 0.12, 0.08, 8)],
                    puddle, cap0=False)


def chochin(parent, name, top, H, R, paper, cap, m):
    """Asılı kâğıt fener: ip + kapaklar + kaburgalı gövde + içte mum (ışık çekirdeği). Nesne listesi."""
    t = Vector(top)
    out = [NK.rod(parent, name + "_cord", t, t + Vector((0, 0, -0.08)), 0.004, m["cord"], segs=3)]
    c = t + Vector((0, 0, -0.08))
    prof = []
    for i in range(9):
        u = i / 8
        rr = R * (0.6 + 0.4 * math.sin(math.pi * u) ** 0.7) * (0.97 if i % 2 else 1.0)
        prof.append((rr, -H + 0.05 + u * (H - 0.1)))
    out.append(NK.lathe(parent, name + "_paper", prof, paper, segs=12, center=c, cap=False))
    out.append(NK.lathe(parent, name + "_capT", [(R * 0.62, -0.05), (R * 0.64, 0.0), (0, 0.01)], cap, segs=12, center=c))
    out.append(NK.lathe(parent, name + "_capB", [(0, -H), (R * 0.64, -H), (R * 0.62, -H + 0.05)], cap, segs=12, center=c, cap=False))
    out.append(NK.rod(parent, name + "_candle", c + Vector((0, 0, -H + 0.05)), c + Vector((0, 0, -H + 0.14)), 0.015, m["glow"], segs=6))
    NK.grip(parent, "lamp_" + name, c + Vector((0, 0, -H / 2)), (0, 0, 1), (0, 1, 0))
    return out


def lamp_fn(p=0.0):
    return lambda ph: (math.radians(4) * math.sin(ph + p) + math.radians(1.2) * math.sin(3 * ph + p), 0.0, math.radians(3) * math.sin(2 * ph + p + 1.1))


def noren(rig_items, root, name, x0, x1, y, ztop, h, mat, panels=3, amp=10.0, dirn=-1):
    """Kapı perdesi: panels parça, her biri 2 kemikli zincir; perde dışa (dirn*Y) kalkar."""
    w = (x1 - x0) / panels
    objs = []
    for i in range(panels):
        cx = x0 + w * (i + 0.5)
        o = A.cloth(root, "%s%d" % (name, i), w - 0.02, h, 2, 3, [mat], thick=0.004, origin=(cx, y, ztop))
        rig_items.append(dict(bone="%s%d" % (name, i), pivot=(cx, y, ztop), tail=(0, 0, -h), objs=[o],
                              fn=(lambda k: (lambda ph: (dirn * math.radians(amp) * (0.5 + 0.5 * math.sin(2 * ph + k)), 0.0,
                                                         math.radians(3) * math.sin(ph + k))))(i * 0.9)))
    return objs


# ====================================================================== Konoha
@item
def konoha():
    """Konoha ahşap saçak + taş basamak: arka duvar (sıva + ahşap dikmeler, sürgülü kapı, laciverti noren), duvar dibinden
    yükselen taş seki (0,3 m) ve önünde iki kesme taş basamak; iki ön dikme taş pabuçlu, kirişler üstünde ahşap kaplamalı
    saçak, üstte kiremit sıraları; saçak ucundan gerçek damlalar düşer (altta birikinti); saçağa asılı kırmızı chōchin.
    Kuru alan: seki üstü 3,2 x 1,7 m (basamaktan 2 m uzakta beklenir)."""
    n = "npc_sh_konoha"; r = NK.new(n); m = NK.P()
    W = 3.6; D = 2.2
    K.box(r, "plinth", (0, 1.05, 0.15), (W, 1.9, 0.3), m["stone"], col=True)
    for i in range(2):
        tz = 0.2 - 0.1 * i
        K.box(r, "step%d" % i, (0, -0.05 - 0.27 * i, tz / 2), (2.0, 0.3, tz), m["stone_d"], col=True)
    K.box(r, "wall", (0, 2.05, 1.64), (W, 0.12, 3.28), m["plaster"], col=True)   # üstü saçak tahtasının altında biter
    for x in (-1.75, -0.6, 0.6, 1.75):
        K.box(r, "wpost%d" % int(x * 10), (x, 1.98, 1.6), (0.12, 0.06, 2.6), m["wood_d"])
    K.box(r, "door", (0, 1.985, 1.25), (1.1, 0.03, 1.9), m["wood_l"])
    for k in range(3):
        K.box(r, "dgrid%d" % k, (-0.37 + 0.37 * k, 1.97, 1.25), (0.025, 0.02, 1.9), m["wood_d"])
    for s in (-1, 1):
        K.box(r, "pfoot%d" % s, (s * 1.6, 0.25, 0.38), (0.26, 0.26, 0.16), m["stone"], col=True)
        K.box(r, "post%d" % s, (s * 1.6, 0.25, 1.65), (0.16, 0.16, 2.4), m["wood_d"], col=True)
    K.box(r, "beam_f", (0, 0.25, 2.8), (W + 0.2, 0.16, 0.18), m["wood_d"], col=True)
    for x in (-1.6, 0, 1.6):
        K.box(r, "rafter%d" % int(x * 10), (x, 1.0, 2.95), (0.1, 2.3, 0.1), m["wood"], rot=(math.radians(14), 0, 0))
    ang = math.radians(14)
    K.box(r, "roofboard", (0, 0.95, 3.05), (W + 0.6, 3.3, 0.05), m["wood"], col=True, rot=(ang, 0, 0))
    for i in range(9):
        y = -0.5 + 0.34 * i
        z = 3.05 + 0.06 + (y - 0.95) * math.tan(ang)
        K.cyl(r, "tile%d" % i, (0, y, z), 0.06, W + 0.6, m["tile"], segs=6, axis='X')
    edge_y = 0.95 - 1.65 * math.cos(ang); edge_z = 3.05 - 1.65 * math.sin(ang) - 0.02
    K.box(r, "fascia", (0, edge_y, edge_z), (W + 0.62, 0.05, 0.14), m["wood_d"])
    items = []
    lamp = chochin(r, "chochin", (1.0, 0.25, 2.71), 0.42, 0.15, m["paper_red_glow"], m["black"], m)
    items.append(dict(bone="lamp", pivot=(1.0, 0.25, 2.71), tail=(0, 0, -0.3), objs=lamp, fn=lamp_fn()))
    noren(items, r, "noren", -0.55, 0.55, 1.94, 2.15, 0.7, m["indigo"], 3, 7)
    pts = [(-1.9 + 0.42 * i, edge_y - 0.02, edge_z - 0.09) for i in range(10)]
    drops(items, r, pts, 0.0, m["water"], k=4, seed=1, puddle=m["water"])
    rig = NK.swing_rig(r, n, items)
    finish(r, n, rig)


# ====================================================================== Suna
@item
def suna():
    """Suna kapalı kerpiç revak: kalın kerpiç arka ve yan duvarlar, önde iki kemerli açıklık (orta ayak + yan ayaklar),
    düz dam (yastık silmeli korkuluk duvarı, su oluğu taşı), içte duvar boyu oturma sekisi; duvar nişinde yağ kandili
    (ışıklı); kemerlerin birinde kum perdesi (kalın bez, rüzgârla kabarır), girişte rüzgârın yığdığı kum dili.
    Kum fırtınasında içi korunaklı: yalnız ön açık, açıklıklar perdeyle kapanabilir."""
    n = "npc_sh_suna"; r = NK.new(n); m = NK.P()
    W, D, H = 4.0, 2.4, 2.9
    T = 0.4
    K.box(r, "floor", (0, D / 2, 0.05), (W, D, 0.1), m["adobe_d"], col=True)
    K.box(r, "back", (0, D + T / 2, H / 2), (W + 2 * T, T, H), m["adobe"], col=True)
    for s in (-1, 1):
        K.box(r, "side%d" % s, (s * (W / 2 + T / 2), D / 2, H / 2), (T, D, H), m["adobe"], col=True)
    K.box(r, "roof", (0, D / 2 + T / 2, H + 0.12), (W + 2 * T, D + T, 0.24), m["adobe"], col=True)
    for s in (-1, 1):
        K.box(r, "parapet_side%d" % s, (s * (W / 2 + T / 2), D / 2 + T / 2, H + 0.42), (T, D + T, 0.36), m["adobe"], col=True)
    K.box(r, "parapet_b", (0, D + T / 2, H + 0.42), (W, T, 0.36), m["adobe"], col=True)
    K.box(r, "cushion_mold", (0, -0.02, H + 0.27), (W + 2 * T + 0.08, 0.08, 0.08), m["adobe_d"])
    K.box(r, "spout", (W / 2 - 0.4, -0.25, H + 0.18), (0.14, 0.5, 0.1), m["clay"])
    # ön cephe: kemerli iki açıklık (lento duvar + orta ayak; kemer içi yarım daire profil)
    K.box(r, "lintel", (0, -T / 2 + 0.0, H - 0.3), (W + 2 * T, T, 0.6), m["adobe"], col=True)
    K.box(r, "pier", (0, -T / 2, (H - 0.6) / 2), (0.5, T, H - 0.6), m["adobe"], col=True)
    for s in (-1, 1):
        K.box(r, "cpier%d" % s, (s * (W / 2 + T / 2), -T / 2, (H - 0.6) / 2), (T, T, H - 0.6), m["adobe"], col=True)
    for s in (-1, 1):
        cx = s * (W / 4 + 0.125)
        half = W / 4 - 0.125
        pts = [(cx - half, -T, H - 0.6)]
        for i in range(9):
            a = math.pi - math.pi * i / 8
            pts.append((cx + half * math.cos(a), -T, H - 0.6 - 0.7 + half * 0.6 * math.sin(a)))
        pts.append((cx + half, -T, H - 0.6))
        # kemer köşe dolgusu: kemer üst eğrisiyle lento arası (ön yüz prizması)
        bm_pts = [(x, z) for x, _, z in pts]
        import bmesh
        bm = bmesh.new()
        vf = [bm.verts.new((x, -T, z)) for x, z in bm_pts]
        vb = [bm.verts.new((x, 0.0, z)) for x, z in bm_pts]
        bm.faces.new(vf); bm.faces.new(vb[::-1])
        for i in range(len(vf) - 1):
            bm.faces.new([vf[i], vf[i + 1], vb[i + 1], vb[i]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        K.mesh_obj(r, "arch%d" % s, bm, m["adobe"])
    K.box(r, "bench", (0, D - 0.25, 0.32), (W - 0.2, 0.5, 0.44), m["adobe_d"], col=True)
    K.box(r, "niche", (-1.2, D - 0.01, 1.55), (0.36, 0.04, 0.48), K.mat("M_npc_niche", (0.35, 0.26, 0.18)))
    lamp = [NK.lathe(r, "oil_lamp", [(0, 0), (0.07, 0.0), (0.08, 0.04), (0.03, 0.06), (0.012, 0.1)], m["clay"], segs=8, center=(-1.2, D - 0.08, 1.33)),
            NK.lathe(r, "oil_glow", [(0, 0), (0.014, 0.02), (0, 0.06)], m["glow"], segs=6, center=(-1.2, D - 0.08, 1.43))]
    NK.grip(r, "lamp_oil", (-1.2, D - 0.1, 1.45), (0, 0, 1), (0, 1, 0))
    for i, (x, y, rr) in enumerate(((0.9, -0.2, 0.6), (-1.3, -0.35, 0.45), (1.9, 0.3, 0.35))):
        NK.lathe(r, "drift%d" % i, [(0, 0.0), (rr, 0.0), (rr * 0.6, 0.04), (0.0, 0.07)], m["sand"], segs=10, center=(x, y, 0.0))
    items = []
    cx = -(W / 4 + 0.125)
    half = W / 4 - 0.125
    top = H - 0.82
    cur = A.cloth(r, "curtain", 2 * half - 0.1, 1.85, 3, 4, [m["beige"]], thick=0.01, origin=(cx, -0.2, top))
    rod_ = NK.rod(r, "curtain_rod", (cx - half, -0.2, top + 0.02), (cx + half, -0.2, top + 0.02), 0.02, m["wood_d"], segs=6)
    rig = A.Rig(r, n)
    rows = [rig.chain("cu%d_" % a, (cx - half + 0.05 + (2 * half - 0.1) * a / 3, -0.2, top), (0, 0, -1), 1.85, 3) for a in range(4)]
    rig.bone("lamp", (-1.2, D - 0.08, 1.33), (-1.2, D - 0.08, 1.2))
    rig.done()
    rig.bind_grid(cur, rows, lambda p: ((p.x - (cx - half + 0.05)) / ((2 * half - 0.1) / 3), (top - p.z) / (1.85 / 3)))
    rig.bind_rigid(NK.join(r, "lamp_all", lamp), "lamp")

    def pose(f, ph):
        out = {}
        for a, row in enumerate(rows):
            for k, b in enumerate(row):
                # perde dışa (-Y) kabarır; içerideki sekiye girmez
                out[b] = (-math.radians(3 + 3 * k) * (0.6 + 0.4 * math.sin(2 * ph - 0.7 * k + 0.6 * a)), 0.0, math.radians(1.5) * math.sin(ph + a))
        out["lamp"] = (0.0, 0.0, 0.0)
        return out
    rig.animate(NK.N, pose)
    finish(r, n, rig)


# ====================================================================== Kiri
@item
def kiri():
    """Kiri metal saçak + oluk: kazıklar üstünde ahşap döşeme (rıhtım kotu), koyu tahta kaplı arka duvar, duvara cıvatalı
    çelik dirsekler üstünde düz sac saçak (ön kenarda yarım boru oluk), oluk bir uçta iniş borusuna döner; borudan
    fıçıya (taşmalı su fıçısı) damla akar, oluk dikişlerinden de damlar düşer. Çelik kafesli asılı fener sallanır."""
    n = "npc_sh_kiri"; r = NK.new(n); m = NK.P()
    W = 3.6
    K.box(r, "deck", (0, 1.0, 0.15), (W, 2.2, 0.1), m["wood_d"], col=True)
    for i in range(8):
        K.box(r, "plank%d" % i, (0, -0.02 + 0.28 * i, 0.205), (W, 0.25, 0.012), m["wood"])
    for x in (-1.6, 0, 1.6):
        for y in (0.05, 1.95):
            K.cyl(r, "pile%d%d" % (int(x * 10), int(y * 10)), (x, y, 0.05), 0.1, 0.2, m["wood_d"], segs=8)
    K.box(r, "wall", (0, 2.15, 1.55), (W, 0.12, 2.7), K.mat("M_npc_wood_tar", (0.22, 0.20, 0.20)), col=True)
    for i in range(9):
        K.box(r, "board%d" % i, (0, 2.085, 0.35 + 0.3 * i), (W, 0.015, 0.02), m["wood_d"])
    K.box(r, "window", (0.9, 2.08, 1.55), (0.8, 0.03, 0.6), m["paper_glow"])
    K.box(r, "winframe", (0.9, 2.075, 1.55), (0.86, 0.02, 0.66), m["iron"])
    Z = 2.7
    for x in (-1.6, 0, 1.6):
        K.box(r, "bracket%d" % int(x * 10), (x, 1.1, Z - 0.035), (0.06, 2.1, 0.08), m["tin"], rot=(math.radians(5), 0, 0))
        NK.rod(r, "brace%d" % int(x * 10), (x, 2.09, Z - 0.8), (x, 1.2, Z - 0.07), 0.025, m["tin"], segs=6)
    K.box(r, "sheet", (0, 1.0, Z + 0.02), (W + 0.4, 2.4, 0.03), m["tin"], col=True, rot=(math.radians(5), 0, 0))
    for i in range(9):
        K.box(r, "rib%d" % i, (-1.8 + 0.45 * i, 1.0, Z + 0.045), (0.04, 2.4, 0.03), m["tin"], rot=(math.radians(5), 0, 0))
    gz = Z - 0.08; gy = -0.25
    # yarım boru oluk: alt yarım halka profil, X boyunca
    import bmesh
    bm = bmesh.new()
    prof = [(0.08 * math.cos(math.pi + math.pi * i / 6), 0.08 * math.sin(math.pi + math.pi * i / 6)) for i in range(7)]
    L = [bm.verts.new((-W / 2 - 0.2, gy + y, gz + z)) for y, z in prof]
    Rr = [bm.verts.new((W / 2 + 0.2, gy + y, gz + z)) for y, z in prof]
    for i in range(6):
        bm.faces.new([L[i], L[i + 1], Rr[i + 1], Rr[i]])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.006)
    K.mesh_obj(r, "gutter", bm, m["tin"])
    dx = W / 2 + 0.12
    NK.tube(r, "downpipe", [(dx, gy, gz - 0.05), (dx, gy, gz - 0.25), (dx, gy - 0.15, gz - 0.45), (dx, gy - 0.15, 1.15)], 0.045, m["tin"], 8)
    bx, by = dx, gy - 0.15
    NK.lathe(r, "barrel", [(0, 0.2), (0.26, 0.2), (0.3, 0.55), (0.28, 0.9), (0.25, 0.9), (0.24, 0.24)], m["wood"], segs=12, center=(bx, by, 0), cap=False, smooth=False)
    K.cyl(r, "barrelcol", (bx, by, 0.55), 0.3, 0.7, None, segs=8).name = "barrelcol-colonly"
    NK.lathe(r, "barrelw", [(0, 0.86), (0.26, 0.86)], m["water"], segs=12, center=(bx, by, 0), cap=False)
    for z in (0.35, 0.75):
        NK.loft(r, "bhoop%d" % int(z * 100), [NK.ell((bx, by, z), 0.295, 0.295, 12), NK.ell((bx, by, z + 0.04), 0.295, 0.295, 12)], m["iron"], cap0=False, cap1=False)
    items = []
    # fener: çelik kafes içinde kâğıt gövde
    lp = Vector((-0.9, 0.6, Z - 0.035))
    lamp = [NK.rod(r, "lchain", lp, lp + Vector((0, 0, -0.25)), 0.005, m["iron"], segs=4)]
    c = lp + Vector((0, 0, -0.25))
    lamp.append(NK.lathe(r, "lbody", [(0.1, -0.38), (0.12, -0.25), (0.12, -0.1), (0.09, -0.04)], m["paper_glow"], segs=10, center=c, cap=False))
    lamp.append(NK.lathe(r, "lhat", [(0.16, -0.06), (0.05, 0.02), (0.0, 0.03)], m["iron"], segs=10, center=c))
    lamp.append(NK.lathe(r, "lbase", [(0, -0.42), (0.11, -0.42), (0.11, -0.38)], m["iron"], segs=10, center=c, cap=False))
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        lamp.append(NK.rod(r, "lcage%d" % k, c + Vector((0.13 * math.cos(a), 0.13 * math.sin(a), -0.42)), c + Vector((0.13 * math.cos(a), 0.13 * math.sin(a), -0.05)), 0.006, m["iron"], segs=3))
    lamp.append(NK.rod(r, "lcandle", c + Vector((0, 0, -0.38)), c + Vector((0, 0, -0.28)), 0.02, m["glow"], segs=6))
    NK.grip(r, "lamp_cage", c + Vector((0, 0, -0.25)), (0, 0, 1), (0, 1, 0))
    items.append(dict(bone="lamp", pivot=lp, tail=(0, 0, -0.3), objs=lamp, fn=lamp_fn(0.7)))
    drops(items, r, [(dx, by, 1.12), (dx, by, 1.12)], 0.9, m["water"], k=5, seed=2)
    drops(items, r, [(-1.2, gy, gz - 0.085), (0.4, gy, gz - 0.085), (-0.2, gy, gz - 0.085)], 0.21, m["water"], k=3, seed=3, puddle=m["water"])
    rig = NK.swing_rig(r, n, items)
    finish(r, n, rig)


# ====================================================================== Ame
@item
def ame():
    """Ame teneke saçak + damlayan oluk: boru dikmeler üstünde oluklu teneke (dalga profilli gerçek geometri, paslı
    uç şeridi), ön kenarda yamalı, delik oluk — delik ve dikişlerden sürekli damla iner (6 damlama noktası, altlarında
    birikinti); sızdıran iniş borusu ızgaralı kanal ağzına akar; metal ızgara zemin; kafesli ampul lamba telinden sallanır;
    duvarda boru demeti (Ame sanayi dili)."""
    n = "npc_sh_ame"; r = NK.new(n); m = NK.P()
    W = 3.6; Z = 2.75
    K.box(r, "slab", (0, 1.0, 0.06), (W + 0.4, 2.4, 0.12), K.mat("M_npc_concrete", (0.48, 0.49, 0.50)), col=True)
    for i in range(10):
        K.box(r, "grate%d" % i, (-1.6 + 0.355 * i, 0.9, 0.125), (0.03, 1.6, 0.015), m["iron"])
    K.box(r, "wall", (0, 2.15, 1.6), (W + 0.4, 0.15, 3.2), K.mat("M_npc_concrete_d", (0.36, 0.37, 0.39)), col=True)
    for k in range(3):
        NK.rod(r, "wpipe%d" % k, (-1.9, 2.04 - 0.0, 0.3 + 0.0), (-1.9, 2.04, 3.1), 0.05 + 0.01 * k, m["rust"] if k == 1 else m["tin"], segs=8).location.x = -1.7 + 0.13 * k
    K.box(r, "door", (0.5, 2.07, 1.1), (1.0, 0.03, 2.0), m["rust"])
    for s in (-1, 1):
        NK.rod(r, "pipepost%d" % s, (s * 1.75, 0.1, 0.12), (s * 1.75, 0.1, Z - 0.05), 0.045, m["tin"], segs=8)
        K.cyl(r, "ppcol%d" % s, (s * 1.75, 0.1, Z / 2), 0.05, Z, None, segs=6).name = "ppcol%d-colonly" % s
    NK.rod(r, "frontbar", (-1.9, 0.1, Z - 0.05), (1.9, 0.1, Z - 0.05), 0.04, m["tin"], segs=8)
    # oluklu teneke: X boyunca dalgalı profil, Y boyunca uzanır (öne eğim)
    import bmesh
    bm = bmesh.new()
    nx = 24
    rows = []
    for j, y in enumerate((2.1, -0.3)):
        z0 = Z + 0.18 if j == 0 else Z - 0.02
        rows.append([bm.verts.new((-W / 2 - 0.2 + (W + 0.4) * i / nx, y, z0 + 0.025 * (1 if i % 2 else -1))) for i in range(nx + 1)])
    for i in range(nx):
        bm.faces.new([rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.004)
    K.mesh_obj(r, "tin_roof", bm, m["tin"])
    K.box(r, "roofcol", (0, 0.9, Z + 0.08), (W + 0.4, 2.4, 0.06), None, rot=(math.radians(4.8), 0, 0)).name = "roofcol-colonly"
    K.box(r, "rust_edge", (0, -0.28, Z - 0.015), (W + 0.4, 0.06, 0.05), m["rust"])
    gz = Z - 0.1; gy = -0.38
    bm = bmesh.new()
    prof = [(0.08 * math.cos(math.pi + math.pi * i / 6), 0.08 * math.sin(math.pi + math.pi * i / 6)) for i in range(7)]
    Lv = [bm.verts.new((-W / 2 - 0.2, gy + y, gz + z)) for y, z in prof]
    Rv = [bm.verts.new((W / 2 + 0.2, gy + y, gz + z)) for y, z in prof]
    for i in range(6):
        bm.faces.new([Lv[i], Lv[i + 1], Rv[i + 1], Rv[i]])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.005)
    K.mesh_obj(r, "gutter", bm, m["rust"])
    K.box(r, "patch", (0.6, gy, gz - 0.07), (0.3, 0.17, 0.02), m["tin"])
    dx = -W / 2 - 0.12
    NK.tube(r, "downpipe", [(dx, gy, gz), (dx, gy, gz - 0.3), (dx, gy - 0.1, gz - 0.5), (dx, gy - 0.1, 0.5)], 0.05, m["rust"], 8)
    K.box(r, "drain", (dx, gy - 0.1, 0.125), (0.4, 0.4, 0.02), m["iron"])
    items = []
    lp = Vector((0.0, 0.7, Z + 0.0))
    lamp = [NK.rod(r, "wire", lp, lp + Vector((0, 0, -0.45)), 0.004, m["ink"], segs=3)]
    c = lp + Vector((0, 0, -0.45))
    lamp.append(NK.lathe(r, "shade", [(0.2, -0.12), (0.17, -0.1), (0.06, 0.0), (0.03, 0.02)], m["tin"], segs=12, center=c, cap=False))
    lamp.append(NK.lathe(r, "bulb", [(0, -0.2), (0.05, -0.16), (0.045, -0.1), (0.02, -0.05)], m["glow"], segs=8, center=c))
    for k in range(4):
        a = k * math.pi / 2
        lamp.append(NK.tube(r, "cage%d" % k, [c + Vector((0.03 * math.cos(a), 0.03 * math.sin(a), -0.05)), c + Vector((0.07 * math.cos(a), 0.07 * math.sin(a), -0.14)), c + Vector((0.0, 0.0, -0.22))], 0.003, m["iron"], 3))
    NK.grip(r, "lamp_bulb", c + Vector((0, 0, -0.14)), (0, 0, 1), (0, 1, 0))
    items.append(dict(bone="lamp", pivot=lp, tail=(0, 0, -0.3), objs=lamp, fn=lamp_fn(0.3)))
    pts = [(-1.4, gy, gz - 0.085), (-0.7, gy, gz - 0.085), (0.15, gy, gz - 0.085), (0.6, gy, gz - 0.09), (1.2, gy, gz - 0.085), (1.75, gy, gz - 0.085)]
    drops(items, r, pts, 0.0, m["water"], k=5, seed=4, puddle=m["water"])
    drops(items, r, [(dx, gy - 0.1, 0.47), (dx, gy - 0.1, 0.47)], 0.14, m["water"], k=6, seed=5)
    rig = NK.swing_rig(r, n, items)
    finish(r, n, rig)


# ====================================================================== Kumo / Shimo kar saçağı
@item
def snow():
    """Kumo / Shimo kar saçağı (kapalı galeri): kalın ahşap çerçeve, iki yanda tahta rüzgâr siperi (kar fırtınasına karşı
    üç yanı kapalı), dik çatı üstünde kalın kar tabakası (saçak ucundan taşan yuvarlak kar kenarı), saçak ucunda buz
    sarkıtları, yükseltilmiş tahta döşeme (kar üstünde kuru), girişin bir yanında yarı sarılı hasır perde (komo) sallanır,
    asılı fener; önde kar yığınları. Sarkıtların ucundan seyrek erime damlası."""
    n = "npc_sh_snow"; r = NK.new(n); m = NK.P()
    W = 3.6; Z = 2.6
    K.box(r, "floor", (0, 1.0, 0.2), (W, 2.2, 0.12), m["wood_l"], col=True)
    for x in (-1.7, 0, 1.7):
        K.box(r, "sleeper%d" % int(x * 10), (x, 1.0, 0.07), (0.16, 2.2, 0.14), m["wood_d"], col=True)
    K.box(r, "step", (0, -0.25, 0.1), (1.4, 0.3, 0.12), m["wood_l"], col=True)
    K.box(r, "back", (0, 2.15, 1.9), (W + 0.3, 0.14, 3.4), m["wood"], col=True)
    for s in (-1, 1):
        K.box(r, "side%d" % s, (s * (W / 2 + 0.07), 1.05, 1.45), (0.12, 2.1, 2.5), m["wood"], col=True)
        for i in range(7):
            K.box(r, "sb%d_%d" % (s, i), (s * (W / 2 + 0.14), 1.05, 0.4 + 0.33 * i), (0.02, 2.1, 0.04), m["wood_d"])
        K.box(r, "post%d" % s, (s * (W / 2 + 0.07), 0.0, 1.45), (0.22, 0.22, 2.7), m["wood_d"], col=True)
        K.side_prism(r, "gable%d" % s, [(0.0, 2.7), (2.1, 2.7), (2.1, 3.62), (0.0, 2.75)], s * (W / 2 + 0.07) - 0.06, s * (W / 2 + 0.07) + 0.06, m["wood"], col=True)
    K.box(r, "beam", (0, 0.0, Z - 0.02), (W + 0.5, 0.24, 0.24), m["wood_d"], col=True)
    ang = math.radians(24)
    K.box(r, "roof", (0, 0.95, Z + 0.55), (W + 0.9, 2.9, 0.12), m["wood_d"], col=True, rot=(ang, 0, 0))
    K.box(r, "snowcap", (0, 0.93, Z + 0.78), (W + 1.0, 2.95, 0.28), m["snow"], col=True, rot=(ang, 0, 0))
    ey = 0.93 - 1.475 * math.cos(ang); ez = Z + 0.78 - 1.475 * math.sin(ang)
    K.cyl(r, "snowlip", (0, ey - 0.02, ez - 0.02), 0.17, W + 1.0, m["snow"], segs=10, axis='X')
    rnd = random.Random(11)
    tips = []
    for i in range(11):
        x = -2.0 + 0.4 * i + rnd.uniform(-0.08, 0.08)
        L = rnd.uniform(0.12, 0.42)
        top = Vector((x, ey - 0.05, ez - 0.15))
        NK.rod(r, "icicle%d" % i, top, top + Vector((0, 0, -L)), 0.035 * (0.6 + L), m["ice"], segs=5, r1=0.002)
        tips.append(top + Vector((0, 0, -L - 0.02)))
    for i, (x, y, rr) in enumerate(((-1.4, -0.6, 0.7), (1.6, -0.5, 0.55), (0.2, -0.9, 0.45))):
        NK.lathe(r, "drift%d" % i, [(0, 0.0), (rr, 0.0), (rr * 0.7, 0.12), (rr * 0.3, 0.2), (0, 0.22)], m["snow"], segs=10, center=(x, y, 0.0))
    items = []
    lamp = chochin(r, "chochin", (-1.0, 0.25, Z - 0.02), 0.4, 0.14, m["paper_glow"], m["black"], m)
    items.append(dict(bone="lamp", pivot=(-1.0, 0.25, Z - 0.02), tail=(0, 0, -0.3), objs=lamp, fn=lamp_fn(1.5)))
    # hasır perde (komo): sağ girişte, üstte sarılı rulo + sarkan 1,2 m perde
    px0, px1 = 0.6, 1.65
    NK.rod(r, "komo_roll", (px0, 0.0, Z - 0.1), (px1, 0.0, Z - 0.1), 0.07, m["straw_d"], segs=8)
    cur = A.cloth(r, "komo", px1 - px0, 1.2, 3, 4, [m["straw"]], thick=0.012, origin=((px0 + px1) / 2, 0.02, Z - 0.17))
    for k in range(2):
        NK.rod(r, "komo_tie%d" % k, (px0 + 0.2 + 0.6 * k, 0.07, Z - 0.02), (px0 + 0.2 + 0.6 * k, 0.07, Z - 0.2), 0.008, m["rope"], segs=3)
    drops(items, r, [tips[2], tips[6], tips[9]], 0.0, m["water"], k=1, s=0.8, seed=6)
    rig = A.Rig(r, n)
    for it in items:
        piv = Vector(it["pivot"])
        rig.bone(it["bone"], piv, piv + Vector(it.get("tail", (0, 0, -0.2))))
    rows = [rig.chain("km%d_" % a, (px0 + 0.03 + (px1 - px0 - 0.06) * a / 2, 0.02, Z - 0.17), (0, 0, -1), 1.2, 3) for a in range(3)]
    rig.done()
    for it in items:
        o = it["objs"][0] if len(it["objs"]) == 1 else NK.join(r, it["bone"] + "_part", it["objs"])
        rig.bind_rigid(o, it["bone"])
    rig.bind_grid(cur, rows, lambda p: ((p.x - (px0 + 0.03)) / ((px1 - px0 - 0.06) / 2), (Z - 0.17 - p.z) / 0.4))

    def pose(f, ph):
        out = {}
        for it in items:
            out[it["bone"]] = it["mat_fn"](f, ph, rig.obj.data.bones[it["bone"]].matrix_local.copy()) if "mat_fn" in it else it["fn"](ph)
        for a, row in enumerate(rows):
            for k, b in enumerate(row):
                out[b] = (math.radians(3 + 2.5 * k) * (0.5 + 0.5 * math.sin(2 * ph - 0.8 * k + a)), 0.0, math.radians(1.5) * math.sin(ph + a))
        return out
    rig.animate(NK.N, pose)
    finish(r, n, rig)


if __name__ == "__main__":
    NK.run(B)
