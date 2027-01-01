"""Sırt / bel eşyası Blender kiti. Silah kitinin (plan/blender/weapons/wkit.py) devamı; onun dilimleme, eğri ve döndürme yardımcılarını kullanır.

UZAY: Godot model uzayı (+Y yukarı, +Z ön, -Z sırt, +X karakterin solu), metre.
 - Eşya parçası "yerel": başlangıcı sırt yüzeyi (x=0, UpperChest yüksekliği, sırtın en arka noktası). Her gövdeye yer_m / yer_f ile konur.
 - Kayış / kuşak "gövdede": her cinsiyet için ayrı, gövde (ve eşya) üstüne GERGİN bant olarak çözülür.

GLB İÇERİĞİ (oyundaki yükleyici: godot/scripts/actors/back_v2.gd):
 gogus            UpperChest'e takılan ortak eşya ağı (yerel)          yer_m, yer_f   o ağın gövdedeki yeri (boş düğüm)
 gogus_m, gogus_f UpperChest'e takılan, gövdeye oturtulmuş kayışlar    bel, bel_m, bel_f  aynısı Hips için (yer_bel_m / _f)
 sark_<n>[_m|_f]  sallanan parça ağı + zincir noktaları sark_<n>[_m|_f]_p0, _p1 ...  (bel'e takılanlar: sarkbel_)
KÖŞE VERİSİ: COLOR_0.r = oyuncu rengi alır (0/1), COLOR_0.g = temas gölgesi; UV = ortak atlas; UV2 = giysi kalınlaşınca köşenin
 gideceği birim yön (sekizyüzlü kodlama, -Z kutup), COLOR_0.b = o yöndeki pay çarpanı (omuz üstünde giysi göğüsteki kadar kabarmaz).
 Oyunda: konum += yön * giysi payı * COLOR_0.b.
Üretilen glb'de doku ve malzeme yok: hepsi tek atlası ve tek malzemeyi paylaşır."""
import bpy, bmesh, math, os, sys, json
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT = r"D:\Naruto 3D Game"
sys.path.insert(0, os.path.join(ROOT, "plan", "blender", "weapons"))
import wkit as W   # noqa: E402

OUT = os.path.join(ROOT, "godot", "assets", "back_bl")
TMP = os.path.join(ROOT, "_tmp", "sirt", "bl")
_A = json.load(open(os.path.join(TMP, "atlas.json")))
AS, AR = _A["S"], _A["R"]
V = lambda x, y, z: Vector((x, y, z))
SIRT = V(0, 0, -1)
catmull, slab = W.catmull, W.slab


# ====================================================================== ağ
class Ag(W.Part):
    """wkit.Part + köşe başına giysi yönü. Bölge adları atlas bölgeleri."""

    def __init__(s, ad="ag"):
        super().__init__(ad)
        s.yon = {}; s.guc = {}
        s.cy = SIRT; s.cg = 1.0                 # o anki giysi yönü ve payı (1 = tam giysi kalınlığı)

    def vert(s, p):
        i = super().vert(p)
        s.yon[i] = Vector(s.cy); s.guc[i] = float(s.cg(Vector(p)) if callable(s.cg) else s.cg)      # pay noktaya göre de değişebilir
        return i

    def tut(s, i=None):
        """Son bandın i. kesitinin giysi yönü + payı (toka, düğüm kayışla aynı kayar); boş = sırt"""
        s.cy, s.cg = (SIRT, 1.0) if i is None else (s.son[0][i], s.son[1][i])

    def kat(s, o, M=None):
        off = len(s.v)
        for i, p in enumerate(o.v):
            q = M @ Vector(p) if M is not None else p
            s.v.append((float(q[0]), float(q[1]), float(q[2])))
            s.role[off + i] = o.role[i]; s.yon[off + i] = o.yon[i]; s.guc[off + i] = o.guc[i]
        for idx, uvs, r, sm in o.f:
            s.f.append((tuple(i + off for i in idx), uvs, r, sm))
        for a, b in o.sharp:
            s.sharp.add((a + off, b + off))
        return s


def uv_at(b, s, t):
    x, y, w, h, _ = AR[b]
    s = min(max(s, 0.0), 1.0); t = min(max(t, 0.0), 1.0)
    return ((x + 0.5 + s * (w - 1)) / AS, 1.0 - (y + 0.5 + t * (h - 1)) / AS)


def _katla(a, b):
    """Döşenen s aralığını (a<b) 0..1 içine al (aynı yüzde kalarak)."""
    k = math.floor(a + 1e-6)
    return a - k, min(b - k, 1.0)


def boru(g, yol, yaricap, bolge, seg=8, uc0=True, uc1=True, boy=None, kapali=False, yassi=None, t0=0.0, t1=1.0, buk=0.0):
    """Yol boyunca boru (ip, sap, halka). boy: dokunun bir tekrarının metre uzunluğu (None = tüm yol 0..1)."""
    P = [Vector(p) for p in yol]
    n = len(P)
    R = yaricap if isinstance(yaricap, (list, tuple)) else [yaricap] * n
    T = []
    for i in range(n):
        d = P[(i + 1) % n] - P[i - 1] if kapali else P[min(i + 1, n - 1)] - P[max(i - 1, 0)]
        T.append(d.normalized())
    ref = V(0, 0, 1) if abs(T[0].z) < 0.9 else V(1, 0, 0)
    N = [(ref - T[0] * ref.dot(T[0])).normalized()]
    for i in range(1, n):
        q = N[-1] - T[i] * N[-1].dot(T[i]); N.append(q.normalized() if q.length > 1e-6 else N[-1])
    L = [0.0]
    for i in range(1, n + (1 if kapali else 0)):
        L.append(L[-1] + (P[i % n] - P[i - 1]).length)
    top = L[-1] or 1.0
    if boy:
        tek = max(1, round(top / boy)); L = [x / top * tek for x in L]
    else:
        L = [x / top for x in L]
    fx, fy = yassi or (1, 1)
    H = []
    for i in range(n):
        B = T[i].cross(N[i]); a0 = buk * i
        H.append([g.vert(P[i] + (N[i] * math.cos(a0 + 2 * math.pi * j / seg) * fx + B * math.sin(a0 + 2 * math.pi * j / seg) * fy) * R[i]) for j in range(seg)])
    for i in range(n if kapali else n - 1):
        A, C = H[i], H[(i + 1) % n]
        s0, s1 = _katla(L[i], L[i + 1])
        for j in range(seg):
            k = (j + 1) % seg
            ta, tb = _katla(t0 + (t1 - t0) * j / seg, t0 + (t1 - t0) * (j + 1) / seg)
            g.face([A[j], A[k], C[k], C[j]], [(s0, ta), (s0, tb), (s1, tb), (s1, ta)], bolge)
    if not kapali:
        for uc, h, ters in ((uc0, H[0], True), (uc1, H[-1], False)):
            if uc:
                W.cap(g, h, bolge, flip=ters)
    return H


def donel(g, prof, seg, bolge, M=None, sx=1.0, sy=1.0, rf=None, a0=0.0, uc0=False, uc1=False, keskin=(), s0=0.0, s1=1.0, tt=1.0, ucb=None):
    """Döner yüzey, eksen +Y. prof: [(yarıçap, y)]. rf(i, açı, r, y) -> (r, y) biçim bozma. UV s = profil boyu, t = çevre (tt tekrar).
    a = 0 yönü +Z (gövdeye bakan yüz: doku dikişi orada saklı)."""
    M = M or Matrix.Identity(4)
    L = [0.0]; ry = (sx + sy) / 2              # yarıçap çarpanlı kurulan parçada doku boyu gerçek ölçüden
    for k in range(1, len(prof)):
        L.append(L[-1] + math.hypot((prof[k][0] - prof[k - 1][0]) * ry, prof[k][1] - prof[k - 1][1]))
    top = L[-1] or 1.0
    H = []
    for i, (r, y) in enumerate(prof):
        if r < 1e-6:
            H.append([g.vert(M @ V(0, y, 0))]); continue
        row = []
        for j in range(seg):
            a = a0 + 2 * math.pi * j / seg
            q, yy = rf(i, a, r, y) if rf else (r, y)
            row.append(g.vert(M @ V(math.sin(a) * q * sx, yy, math.cos(a) * q * sy)))
        H.append(row)
    for i in range(len(H) - 1):
        A, C = H[i], H[i + 1]
        u0 = s0 + (s1 - s0) * L[i] / top; u1 = s0 + (s1 - s0) * L[i + 1] / top
        b = bolge(i) if callable(bolge) else bolge
        for j in range(seg):
            k = (j + 1) % seg
            ta, tb = _katla(j / seg * tt, (j + 1) / seg * tt)
            if len(A) == 1:
                g.face([A[0], C[k], C[j]], [(u0, (ta + tb) / 2), (u1, tb), (u1, ta)], b)
            elif len(C) == 1:
                g.face([A[j], A[k], C[0]], [(u0, ta), (u0, tb), (u1, (ta + tb) / 2)], b)
            else:
                g.face([A[j], A[k], C[k], C[j]], [(u0, ta), (u0, tb), (u1, tb), (u1, ta)], b)
    for i in keskin:
        for j in range(len(H[i])):
            g.mark_sharp(H[i][j], H[i][(j + 1) % len(H[i])])
    for uc, h, t in ((uc0, H[0], True), (uc1, H[-1], False)):
        if uc and len(h) > 1:
            W.cap(g, h, ucb or (bolge if isinstance(bolge, str) else bolge(0)), flip=t)
            for j in range(len(h)):
                g.mark_sharp(h[j], h[(j + 1) % len(h)])
    return H


def eksen(o, y, z=None):
    """Yerel +Y -> y olan yerleşim matrisi; z: yerel +Z'nin yaklaşık yönü (varsayılan öne)."""
    y = Vector(y).normalized(); z = Vector(z) if z is not None else (V(0, 0, 1) if abs(y.z) < 0.9 else V(0, 1, 0))
    z = (z - y * z.dot(y)).normalized(); x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector(o)
    return M


def kutu(g, M, w, h, d, bolge, r=0.004, sr=(0, 1), tr=(0, 1)):
    """Kenarı kırık kutu (w x, h y, d z), M ile yerleşir."""
    pts = []
    x, y = w / 2, h / 2
    dis = [(-x + r, -y), (x - r, -y), (x, -y + r), (x, y - r), (x - r, y), (-x + r, y), (-x, y - r), (-x, -y + r)]
    H = []
    for z, k in ((-d / 2, r), (-d / 2 + r, 0), (d / 2 - r, 0), (d / 2, r)):
        H.append([g.vert(M @ V(px - math.copysign(k, px), py - math.copysign(k, py), z)) for px, py in dis])
    f = lambda p: (sr[0] + (sr[1] - sr[0]) * (p[0] + x) / w, tr[0] + (tr[1] - tr[0]) * (p[1] + y) / h)
    uv = [f(p) for p in dis]
    for a in range(3):
        for j in range(8):
            k = (j + 1) % 8
            e = 0.02 * a
            g.face([H[a][j], H[a][k], H[a + 1][k], H[a + 1][j]], [uv[j], uv[k], (uv[k][0], min(uv[k][1] + e, 1)), (uv[j][0], min(uv[j][1] + e, 1))], bolge, smooth=False)
    g.face(H[0][::-1], uv[::-1], bolge, smooth=False); g.face(H[3], uv, bolge, smooth=False)


def halka(g, o, n, R, r, bolge, seg=16, ts=6, sx=1.0, sy=1.0, boy=None):
    """n eksenli halka"""
    M = eksen(o, n)
    boru(g, [M @ V(math.sin(2 * math.pi * k / seg) * R * sx, 0, math.cos(2 * math.pi * k / seg) * R * sy) for k in range(seg)], r, bolge, ts, kapali=True, boy=boy)


def toka(g, M, w, h, bolge="pirinc", kayis="deri_kayis"):
    """Dört köşe toka: çerçeve + dil. Yerel: x en, y kayış yönü, z dışarı."""
    c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    boru(g, [M @ V(x, y, 0.003) for x, y in c], 0.0030, bolge, 4, kapali=True)
    boru(g, [M @ V(0, -h / 2, 0.0050), M @ V(0, h / 2, 0.0060)], 0.0021, bolge, 4)


def kusat(g, M, cizgi, en, kal, bolge, boy=0.55, bom=0.0):
    """Kapalı bir çizgiyi saran bant (bilezik, çember, kuşak). cizgi: yerel (x, z) noktaları; bant ekseni yerel +Y. Doku boyu çevre boyunca."""
    n = len(cizgi); c = [Vector((p[0], p[1])) for p in cizgi]
    if W._area([tuple(p) for p in c]) < 0:
        c.reverse()
    L = [0.0]
    for i in range(1, n + 1):
        L.append(L[-1] + (c[i % n] - c[i - 1]).length)
    tek = max(1, round(L[-1] / boy)) if boy else 1
    kes = ((-1, 0.0), (-0.88, kal), (0, kal + bom), (0.88, kal), (1, 0.0)) if bom else ((-1, 0.0), (-0.88, kal), (0.88, kal), (1, 0.0))
    H = []
    for i in range(n):
        t = (c[(i + 1) % n] - c[i - 1]).normalized(); d = Vector((t.y, -t.x))
        H.append([g.vert(M @ V(c[i].x + d.x * k, u * en / 2, c[i].y + d.y * k)) for u, k in kes])
    m = len(kes) - 1
    for i in range(n):
        A, C = H[i], H[(i + 1) % n]; s0, s1 = _katla(L[i] / L[-1] * tek, L[i + 1] / L[-1] * tek)
        for j in range(m):
            g.face([A[j], C[j], C[j + 1], A[j + 1]], [(s0, j / m), (s1, j / m), (s1, (j + 1) / m), (s0, (j + 1) / m)], bolge)
        g.mark_sharp(A[1], C[1]); g.mark_sharp(A[m - 1], C[m - 1])


def daire(r, n=20, sx=1.0, sy=1.0):
    return [(math.sin(2 * math.pi * k / n) * r * sx, math.cos(2 * math.pi * k / n) * r * sy) for k in range(n)]


def serit(g, P, yan, en, kal, bolge, nw=1, boy=None, dis=None, s0=0.0, s1=1.0, bom=0.0, t0=0.0, t1=1.0):
    """Yol boyunca yassı parça (kapak, dil, kayış). yan: genişlik yönü; en: sayı ya da fn(0..1); dis: dış yüz yönü (yoksa yan x teğet)."""
    P = [Vector(p) for p in P]; n = len(P); yan = Vector(yan).normalized(); L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + (P[i] - P[i - 1]).length)
    tek = max(1, round(L[-1] / boy)) if boy else 1
    H = []
    for i in range(n):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); m = yan.cross(t).normalized()
        if dis is not None and m.dot(Vector(dis)) < 0:
            m = -m
        e = (en(i / (n - 1)) if callable(en) else en) / 2
        U = [-1 + 2 * j / nw for j in range(nw + 1)]
        H.append([g.vert(P[i] + yan * u * e + m * (kal + bom * (1 - u * u))) for u in U] + [g.vert(P[i] + yan * u * e) for u in (1, -1)])
    k = nw + 3
    tv = lambda j: t0 + (t1 - t0) * (j / nw if j <= nw else (0.96 if j == nw + 1 else 0.04))
    for i in range(n - 1):
        if boy: a, b = _katla(L[i] / L[-1] * tek, L[i + 1] / L[-1] * tek)
        else: a, b = s0 + (s1 - s0) * L[i] / L[-1], s0 + (s1 - s0) * L[i + 1] / L[-1]
        for j in range(k):
            q = (j + 1) % k
            g.face([H[i][j], H[i + 1][j], H[i + 1][q], H[i][q]], [(a, tv(j)), (b, tv(j)), (b, tv(q)), (a, tv(q))], bolge)
        for j in (0, nw):
            g.mark_sharp(H[i][j], H[i + 1][j])
    for h in (H[0], H[-1][::-1]):
        g.face(h, [(s0 + 0.02, 0.05 + 0.9 * q / k) for q in range(k)], bolge, smooth=False)
    return H


# ====================================================================== gövde
PADS = (0.051, 0.081)                         # ölçü alınan giysi payları
GMAX = 1.6                                    # COLOR_0.b = pay / GMAX


class Govde:
    def __init__(s, g):
        d = np.load(os.path.join(TMP, "govde_%s.npz" % g))
        s.g = g
        s.v = d["v"] * [-1, 1, -1]            # glb -Z'ye bakar; oyunun iskelet uzayı +Z ön
        s.f = d["f"]
        k = json.load(open(os.path.join(TMP, "kemik_%s.json" % g)))
        b = lambda n: V(-k[n][0], k[n][1], -k[n][2])
        s.ch, s.hip, s.nk = b("J_Bip_C_UpperChest"), b("J_Bip_C_Hips"), b("J_Bip_C_Neck")
        s.bvh = BVHTree.FromPolygons([Vector(p) for p in s.v], [tuple(int(i) for i in t) for t in s.f])
        s.olc = (s.nk.y - s.hip.y) / 0.448    # erkek gövde = 1; kadın gövde küçük, oyun ikisini de yeni bedene büyütür
        # ceket kalınlığında şişirilmiş gövde (kolsuz): kayışın giysi payı buna göre ölçülür
        n = d["n"] * [-1, 1, -1]; by = np.clip((s.nk.y + 0.03 - s.v[:, 1]) / 0.05, 0, 1)[:, None]
        kol = abs(b("J_Bip_L_UpperArm").x) + 0.012; ic = ((np.abs(s.v[s.f][:, :, 0]) < kol) | (s.v[s.f][:, :, 1] < b("J_Bip_L_UpperArm").y - 0.17)).all(1) & (s.v[s.f][:, :, 1] < s.nk.y + 0.012).all(1)      # kol, boyun, kafa giysi değil
        s.giysi = []                          # ceket (5,1 cm) ve yelek + ceket (8,1 cm): ikisinde de dışarıda kalmalı
        for pd in PADS:
            sv = s.v + n * (0.003 + (pd - 0.004) * by * (1 - 0.62 * np.clip(n[:, 1:2], 0, 1) ** 1.5))
            s.giysi.append((pd, BVHTree.FromPolygons([Vector(p) for p in sv], [tuple(int(i) for i in t) for t in s.f[ic]])))

    def giysi_payi(s, p, d):
        """p noktası d yönünde ne kadar giderse ceketin 3 mm dışında kalır (giysi payı katı); yüzey yoksa None"""
        o = []
        for pd, bv in s.giysi:
            h = bv.ray_cast(p + d * 0.22, -d, 0.26)
            if h[0] is not None:
                o.append((0.22 - h[3] + 0.003) / pd)
        return max(o) if o else None

    def sirt(s, y, yari=0.07, bant=0.02):
        q = s.v[(abs(s.v[:, 1] - y) < bant) & (abs(s.v[:, 0]) < yari)]
        return float(q[:, 2].min())

    def yer(s, dy=0.0, dz=0.0, bas=-0.22, son=0.08):
        """Eşyanın yeri: UpperChest yüksekliği, sırtın [bas, son] aralığındaki en arka noktası."""
        z = min(s.sirt(s.ch.y + a * s.olc) for a in np.arange(bas, son, 0.03))
        M = Matrix.Diagonal((s.olc, s.olc, s.olc, 1.0)); M.translation = V(0, s.ch.y + dy * s.olc, z + dz)
        return M


class Engel:
    """Bandın üstünden geçtiği yüzeyler: gövde + (isteğe bağlı) eşya."""

    def __init__(s, gv, esya=None, M=None):
        s.gv = gv; s.e = None
        if esya is not None:
            vs = [M @ Vector(p) for p in esya.v]
            fs = []
            for idx, *_ in esya.f:
                fs += [(idx[0], idx[k], idx[k + 1]) for k in range(1, len(idx) - 1)]
            s.e = BVHTree.FromPolygons(vs, fs)
            c = sum(vs, Vector()) / len(vs)
            s.c = c

    def it(s, p, pay, uz=0.06):
        """p yüzeyin içindeyse / yakınsa dışına al -> (nokta, normal ya da None, eşyada mı)"""
        n = None; es = False
        h = s.gv.bvh.find_nearest(p)
        if h[0] is not None:
            d = (p - h[0]).dot(h[1])
            if d < pay and (p - h[0]).length < uz:
                p = h[0] + h[1] * pay; n = h[1]
        if s.e:
            h = s.e.find_nearest(p)
            if h[0] is not None:
                nn = h[1] if h[1].dot(h[0] - s.c) > 0 or (h[0] - s.c).length < 0.02 else -h[1]
                d = (p - h[0]).dot(nn)
                if d < pay and (p - h[0]).length < uz:
                    p = h[0] + nn * pay; n = nn; es = True
        return p, n, es


def gergin(eng, yol, n=60, kapali=False, pay=0.004, adim=260, duzlem=None, on_duzlem=None):
    """Bandın orta çizgisi: kabaca dışarıdan verilen yol, ip gibi gerilir ve yüzeyin üstünde kalır."""
    P = catmull([Vector(p) for p in yol], 12, closed=kapali)
    def yeniden(P):
        Q = P + [P[0]] if kapali else P
        L = [0.0]
        for i in range(1, len(Q)):
            L.append(L[-1] + (Q[i] - Q[i - 1]).length)
        m = n if kapali else n - 1
        o = []; j = 0
        for k in range(n):
            d = L[-1] * k / m
            while j < len(L) - 2 and L[j + 1] < d:
                j += 1
            t = (d - L[j]) / max(L[j + 1] - L[j], 1e-9)
            o.append(Q[j].lerp(Q[j + 1], min(max(t, 0), 1)))
        return o
    P = yeniden(P)
    for it in range(adim):
        Q = []
        for i in range(n):
            if not kapali and i in (0, n - 1):
                Q.append(P[i]); continue
            Q.append(P[i].lerp((P[i - 1] + P[(i + 1) % n]) * 0.5, 0.9))
        P = [q if (not kapali and i in (0, n - 1)) else eng.it(q, pay)[0] for i, q in enumerate(Q)]
        if duzlem:
            o, nn = duzlem
            P = [p - nn * (p - o).dot(nn) for p in P]
        if on_duzlem:                                  # göğsü çapraz geçen kuşak kaymasın: önde tek düzlemde kalır
            o, nn, z0 = on_duzlem
            P = [p - nn * (p - o).dot(nn) * 0.75 * min(1.0, max(0.0, (p.z - z0) / 0.05)) if 0 < i < n - 1 else p for i, p in enumerate(P)]
        if it % 40 == 39:
            P = yeniden(P)
    return P


def bant(g, eng, P, en, kal, bolge, kapali=False, pay=0.004, boy=0.55, nw=4, kiv=0.0, bom=0.0, tohum=1, enf=None, konform=0.7, yon=None, uc_esya=0.0, uclar=None):
    """Gergin yolun üstüne oturan kayış / kuşak. kiv: kumaş kıvrım derinliği (m), bom: orta bombe. enf(i/n) -> en çarpanı.
    Köşelerin giysi yönü: gövdede yüzeyin dışı, eşyada -Z, aralarda yumuşak geçiş."""
    n = len(P)
    rs = np.random.default_rng(tohum)
    T = [((P[(i + 1) % n] - P[i - 1]) if kapali else (P[min(i + 1, n - 1)] - P[max(i - 1, 0)])).normalized() for i in range(n)]
    N = []; D = []
    ekx = V(0, 0, 0)
    for i in range(n):
        ekx += P[i] / n
    for i in range(n):
        _, nn, es = eng.it(P[i], pay + 0.012, 0.09)
        dis = P[i] - V(0, P[i].y, 0); dis.y *= 0
        q = nn if nn is not None else (dis.normalized() if dis.length > 1e-4 else V(0, 0, -1))
        N.append(q); D.append(Vector(SIRT) if es else Vector(q))
    def yumusat(X, k):
        for _ in range(k):
            X = [((X[i - 1] if kapali or i else X[i]) + X[i] * 2 + (X[(i + 1) % n] if kapali or i < n - 1 else X[i])).normalized() for i in range(n)]
        return X
    N = yumusat(N, 5); D = yumusat(D, 16)
    if uc_esya:                                        # iki ucu eşyaya bağlı: uçlar eşyayla birlikte geri gider
        for i in range(n):
            q = min(i, n - 1 - i) / (n - 1) / uc_esya
            if q < 1:
                q = q * q * (3 - 2 * q); D[i] = (SIRT * (1 - q) + D[i] * q).normalized()
    if yon is not None:
        D = [Vector(yon)] * n
    # giysi payı: her kesit ceketin dışında kalacak kadar kayar (eğrilerde gömülme / boşluk olmaz)
    eski = [1.0 - 0.62 * max(0.0, d.y) ** 1.5 for d in D]; G = []
    for i in range(n):
        t = T[i]; m = (N[i] - t * N[i].dot(t)).normalized(); w = t.cross(m).normalized(); e = en * 0.5
        ol = [eng.gv.giysi_payi(P[i] + w * u * e, D[i]) for u in (-1, -0.5, 0, 0.5, 1)]
        G.append(max([eski[i]] + [min(o, GMAX) for o in ol if o is not None]))
    kom = lambda X, i, k: X[(i + k) % n] if kapali else X[min(max(i + k, 0), n - 1)]
    ham = G; G = [max(kom(G, i, -1), G[i], kom(G, i, 1)) for i in range(n)]
    for _ in range(3):
        G = [(kom(G, i, -1) + 2 * G[i] + kom(G, i, 1)) / 4 for i in range(n)]
    G = [max(a, b) for a, b in zip(G, ham)]
    if uc_esya:
        for i in range(n):
            q = min(i, n - 1 - i) / (n - 1) / uc_esya
            if q < 1:
                q = q * q * (3 - 2 * q); G[i] = 1.0 * (1 - q) + G[i] * q
    if uclar:                                          # uçları başka parçaya dikili: [(kayma vektörü), ...] uçlarda aynen o
        for i in range(n):
            x = i / (n - 1); K = D[i] * G[i]
            for a, u in ((1 - x / 0.34, uclar[0]), (1 - (1 - x) / 0.34, uclar[1])):
                if a > 0 and u is not None:
                    a = a * a * (3 - 2 * a); K = K * (1 - a) + Vector(u) * a
            G[i] = min(K.length, GMAX); D[i] = K.normalized()
    g.son = (D, G)
    faz = rs.random(4) * 6.28
    U = [(-1 + 2 * j / nw) for j in range(nw + 1)]
    H = []
    L = [0.0]
    for i in range(1, n + 1):
        L.append(L[-1] + (P[i % n] - P[i - 1]).length)
    for i in range(n):
        t = T[i]; m = (N[i] - t * N[i].dot(t)).normalized(); w = t.cross(m).normalized()
        e = en * (enf(i / max(n - 1, 1)) if enf else 1.0) * 0.5
        ust = []; alt = []
        g.cy = D[i]; g.cg = G[i]
        for j, u in enumerate(U):
            p = P[i] + w * u * e
            q, nn, _ = eng.it(p, pay, 0.05)
            if nn is None:                       # kenar boşta: yüzeye doğru çek (kuşak kenarı havada kalmasın)
                h = eng.it(p - m * 0.012, pay, 0.05)
                q = p.lerp(h[0], konform) if h[1] is not None else p
            z = kal + bom * (1 - u * u)
            if kiv:
                z += kiv * (0.5 + 0.5 * math.sin(u * 5.2 + faz[0] + 0.9 * math.sin(L[i] * 9 + faz[1]))) * (1 - 0.4 * abs(u))
            if j in (0, nw):
                z *= 0.45
            ust.append(g.vert(q + m * z)); alt.append(q - m * 0.001)
        a0 = g.vert(alt[0]); a1 = g.vert(alt[-1])
        H.append(ust + [a1, a0])
    g.tut()
    k = nw + 3
    tek = max(1, round(L[n if kapali else n - 1] / boy)) if boy else 1
    top = L[n if kapali else n - 1]
    for i in range(n if kapali else n - 1):
        A, C = H[i], H[(i + 1) % n]
        s0, s1 = _katla(L[i] / top * tek, L[i + 1] / top * tek)
        for j in range(k):
            q = (j + 1) % k
            tv = lambda j: j / nw if j <= nw else (0.97 if j == nw + 1 else 0.03)
            ta, tb = tv(j), tv(q)
            g.face([A[j], C[j], C[q], A[q]], [(s0, ta), (s1, ta), (s1, tb), (s0, tb)], bolge)
        for j in (0, nw):
            g.mark_sharp(A[j], C[j])
    if not kapali:
        for h, ters in ((H[0], False), (H[-1], True)):
            g.face(h[::-1] if ters else h, [(0.02, q / k) for q in range(k)], bolge, smooth=False)
    return N, D


# ====================================================================== temas gölgesi + çıkış
_yk = None
def _yarikure(n=40):
    global _yk
    if _yk is None:
        r = []
        for k in range(n):
            z = math.sqrt((k + 0.5) / n); a = k * 2.399963
            q = math.sqrt(1 - z * z); r.append((q * math.cos(a), q * math.sin(a), z))
        _yk = r
    return _yk


def nesne(g, ad, bvhler=(), uzak=0.11, guc=0.55, aci=40.0):
    """Ag -> Blender nesnesi (UV, UV2, renk). bvhler: gölge düşüren yüzeyler (Godot uzayı)."""
    bm = bmesh.new()
    vs = [bm.verts.new(W.g2b(p)) for p in g.v]
    bm.verts.ensure_lookup_table(); bm.verts.index_update()
    u1 = bm.loops.layers.uv.new("UVMap")
    tonl = bm.faces.layers.int.new("ton")
    for idx, uvs, b, sm in g.f:
        try:
            f = bm.faces.new([vs[i] for i in idx])
        except ValueError:
            continue
        f.smooth = sm; f[tonl] = AR[b][4]
        for lp, (s, t) in zip(f.loops, uvs):
            lp[u1].uv = uv_at(b, s, t)
    cok = [f for f in bm.faces if len(f.verts) > 4]
    if cok:
        bmesh.ops.triangulate(bm, faces=cok)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    th = math.radians(aci)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > th:
            e.smooth = False
    for a, b in g.sharp:
        e = bm.edges.get((vs[a], vs[b])) if a != b else None
        if e:
            e.smooth = False
    bm.normal_update()
    b2g = lambda q: V(q.x, q.z, -q.y)
    ao = []
    for v in bm.verts:
        if not v.link_faces:
            ao.append(1.0); continue
        n = b2g(v.normal).normalized(); p = b2g(v.co) + n * 0.0025
        x = n.orthogonal().normalized(); y = n.cross(x)
        kap = 0.0; H = _yarikure()
        for h in H:
            d = x * h[0] + y * h[1] + n * h[2]
            en = uzak
            for bv in bvhler:
                r = bv.ray_cast(p, d, en)
                if r[0] is not None:
                    en = min(en, r[3])
            kap += 1 - en / uzak
        ao.append(1 - guc * min(1.0, kap / len(H) * 1.5))
    me = bpy.data.meshes.new(ad)
    yon = [g.yon[i] for i in range(len(g.v))]
    # bm.verts sırası = g.v sırası
    ton = [f[tonl] for f in bm.faces]
    bm.to_mesh(me); bm.free()
    me.uv_layers.new(name="UV2"); me.color_attributes.new("Col", 'FLOAT_COLOR', 'CORNER')
    l2 = me.uv_layers["UV2"]; col = me.color_attributes["Col"]      # katman ekleyince eski tutamaklar geçersizleşir: adla yeniden al
    for p in me.polygons:
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index
            d = yon[vi]
            q = abs(d.x) + abs(d.y) + abs(d.z) or 1.0
            a, b, c = d.x / q, d.y / q, -d.z / q          # -Z kutup
            if c < 0:
                a, b = (1 - abs(b)) * (1 if a >= 0 else -1), (1 - abs(a)) * (1 if b >= 0 else -1)
            l2.data[li].uv = (a * 0.5 + 0.5, 1.0 - (b * 0.5 + 0.5))
            col.data[li].color = (float(ton[p.index]), ao[vi], min(1.0, g.guc[vi] / GMAX), 1.0)
    me.color_attributes.active_color = col
    me.uv_layers.active = me.uv_layers["UVMap"]; me.uv_layers["UVMap"].active_render = True
    ob = bpy.data.objects.new(ad, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def bvh_of(g, M=None):
    vs = [(M @ Vector(p)) if M is not None else Vector(p) for p in g.v]
    fs = []
    for idx, *_ in g.f:
        fs += [(idx[0], idx[k], idx[k + 1]) for k in range(1, len(idx) - 1)]
    return BVHTree.FromPolygons(vs, fs) if fs else None


def bos(ad, M):
    """Boş düğüm (Godot matrisi M)"""
    o = bpy.data.objects.new(ad, None)
    bpy.context.scene.collection.objects.link(o)
    C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    o.matrix_world = C @ M @ C.inverted()
    return o


class Esya:
    """Bir türün bütün parçalarını toplar ve tek glb çıkarır."""

    def __init__(s, ad):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s.ad = ad
        s.gv = {"m": Govde("m"), "f": Govde("f")}
        s.o = Ag("gogus"); s.b = Ag("bel")
        s.kay = {"m": Ag("gogus_m"), "f": Ag("gogus_f")}
        s.belk = {"m": Ag("bel_m"), "f": Ag("bel_f")}
        s.yer = {}; s.yerb = {}
        s.sark = []                                    # (ad, ağ, zincir noktaları)

    def yerlestir(s, **k):
        for c in "mf":
            s.yer[c] = s.gv[c].yer(**k)

    def sarkan(s, g, pts, cins="", bel=False):
        s.sark.append(("%s_%d%s" % ("sarkbel" if bel else "sark", len(s.sark), "_" + cins if cins else ""), g, [Vector(p) for p in pts]))

    def cikar(s):
        ob = []; uc = {}
        gb = {c: s.gv[c].bvh for c in "mf"}
        esb = bvh_of(s.o) if s.o.f else None
        def ekle(g, ad, bv):
            if not g.f:
                return
            o = nesne(g, ad, [q for q in bv if q is not None])
            uc[ad] = sum(len(p.vertices) - 2 for p in o.data.polygons); ob.append(o)
        kb = {c: bvh_of(s.kay[c]) for c in "mf"}
        # ortak eşya: erkek gövdenin yerinde, gövdeyle ve kayışla birlikte gölgelenir (yerel uzaya çevrilmiş kopya)
        if s.o.f:
            Mi = s.yer["m"].inverted()
            govy = BVHTree.FromPolygons([Mi @ Vector(p) for p in s.gv["m"].v], [tuple(int(i) for i in t) for t in s.gv["m"].f])
            kayy = bvh_of(s.kay["m"], Mi) if s.kay["m"].f else None
            ekle(s.o, "gogus", [esb, govy, kayy])
            for c in "mf":
                ob.append(bos("yer_" + c, s.yer[c]))
        for c in "mf":
            ekle(s.kay[c], "gogus_" + c, [kb[c], gb[c], bvh_of(s.o, s.yer[c]) if s.o.f else None])
            ekle(s.belk[c], "bel_" + c, [bvh_of(s.belk[c]) if s.belk[c].f else None, gb[c]])
        if s.b.f:
            ekle(s.b, "bel", [bvh_of(s.b)])
            for c in "mf":
                ob.append(bos("yer_bel_" + c, s.yerb[c]))
        for ad, g, pts in s.sark:
            ekle(g, ad, [bvh_of(g)])
            for k, p in enumerate(pts):
                ob.append(bos("%s_p%d" % (ad, k), Matrix.Translation(p)))
        os.makedirs(OUT, exist_ok=True)
        bpy.ops.object.select_all(action='DESELECT')
        for o in ob:
            o.select_set(True)
        yol = os.path.join(OUT, s.ad + ".glb")
        bpy.ops.export_scene.gltf(filepath=yol, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                                  export_materials='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False)
        tm = sum(v for k, v in uc.items() if not k.endswith("_f")); tf = sum(v for k, v in uc.items() if not k.endswith("_m"))
        print("SIRT_OK %s erkek %d ucgen, kadin %d ucgen, %d KB | %s" % (s.ad, tm, tf, os.path.getsize(yol) // 1024, uc))


def puskul(g, o, dn, boy, r, bolge="puskul", bas="kordon", seg=8):
    """Püskül: bağ boğumu + aşağı açılan iplik demeti. dn aşağı yön."""
    M = eksen(Vector(o), -Vector(dn))
    donel(g, [(0.0, 0.002), (r * 0.55, 0.0), (r * 0.62, -r * 0.5), (r * 0.5, -r * 0.95)], seg, bas, M)
    kes = lambda i, a, q, y: (q * (1 + 0.10 * math.sin(a * 4 + i)), y - (boy * 0.07 * (0.5 + 0.5 * math.sin(a * 3 + 1.3)) if i == 3 else 0))
    donel(g, [(r * 0.5, -r * 0.85), (r * 0.78, -r * 1.5), (r * 0.86, -boy * 0.6), (r * 1.0, -boy), (0.0, -boy * 0.93)], seg, bolge, M, rf=kes, tt=2)


def ip(g, yol, r, bolge="halat", seg=6, boy=0.10, kapali=False, uc=True, n_per=5):
    P = catmull([Vector(p) for p in yol], n_per, closed=kapali)
    boru(g, P, r, bolge, seg, uc0=uc, uc1=uc, boy=boy, kapali=kapali)


def se(a, p=4.0):
    """Köşesi yumuşak dörtgen kesit çarpanı"""
    return (abs(math.sin(a)) ** p + abs(math.cos(a)) ** p) ** (-1.0 / p)


# ====================================================================== giyim
def _W(gv):
    ol = gv.olc
    return lambda x, y, z: V(x * ol, gv.ch.y + y * ol, z * ol)


def kosum(E, c, en=0.030, bolge="deri_kayis", alt=-0.135, x0=0.098, tokali=True, plaka=None, yanlar=(-1, 1), otur=False):
    """İki omuz kayışı + göğüs çemberi (sırttaki eşyayı taşıyan koşum)."""
    gv = E.gv[c]; k = E.kay[c]; w = _W(gv); ol = gv.olc; eng = Engel(gv); om = []
    for sx in yanlar:
        yol = [w(sx * 0.080, alt, -0.10), w(sx * 0.090, -0.02, -0.13), w(sx * x0, 0.10, -0.12), w(sx * (x0 + 0.004), 0.175, 0.0), w(sx * x0, 0.09, 0.11),
               w(sx * x0, -0.02, 0.14), w(sx * (x0 + 0.004), alt, 0.13)]
        yol[0] = eng.it(yol[0], 0.004, 0.2)[0]; yol[-1] = eng.it(yol[-1], 0.004, 0.2)[0]
        if otur:                                       # iki uç gövdeye değsin (çukur belde havada kalıyordu)
            for q in (0, -1): h = gv.bvh.find_nearest(yol[q]); yol[q] = h[0] + h[1] * 0.004
        P = gergin(eng, yol, 26, pay=0.004)
        N, _ = bant(k, eng, P, en * ol, 0.0045, bolge, boy=0.55, nw=2, bom=0.0008); om.append((P, k.son, N))
        if tokali:
            i = min(range(len(P)), key=lambda q: abs(P[q].y - w(0, 0.035, 0).y) + (9 if P[q].z < 0 else 0))
            t = (P[i + 1] - P[i - 1]).normalized(); n = (N[i] - t * N[i].dot(t)).normalized(); k.tut(i)
            Mt = Matrix((t.cross(n), t, n)).transposed().to_4x4(); Mt.translation = P[i] + n * 0.0055
            toka(k, Mt, en * ol * 1.25, 0.026 * ol); k.tut()
    yolr = [w(math.sin(a) * 0.19, alt, math.cos(a) * 0.17) for a in [2 * math.pi * q / 12 for q in range(12)]]
    o = w(0, alt, 0)
    P = gergin(eng, yolr, 34, kapali=True, pay=0.0045, duzlem=(o, V(0, 1, 0)))
    bant(k, eng, P, en * 0.92 * ol, 0.0045, bolge, kapali=True, boy=0.55, nw=2, bom=0.0008)


    if plaka:                                          # ortadaki plakayı koşuma bağlayan dört kol
        Y = E.yer[c]
        for q_, sx in enumerate((-1, 1)):
            for q, uc in (((sx * plaka[0], plaka[1] + plaka[2], -0.004), (sx * 0.093, 0.105, -0.13)), ((sx * plaka[0], plaka[1] - plaka[2], -0.004), (sx * 0.080, alt + 0.004, -0.12))):
                a = eng.it(Y @ V(*q), 0.005, 0.2)[0]; b = eng.it(w(*uc), 0.007, 0.2)[0]
                PO, (DO, GO), NO = om[q_]; j = min(range(len(PO)), key=lambda z: (PO[z] - b).length); b = PO[j] + NO[j] * 0.0052      # ucu omuz kayışının üstüne dikili
                P = gergin(eng, [a, (a + b) / 2 + V(0, 0, -0.03), b], 9, pay=0.006, adim=80)
                bant(k, eng, P, en * 0.8 * ol, 0.004, bolge, boy=0.55, nw=1, yon=(0, 0, -1), uclar=(SIRT * 1.0, DO[j] * GO[j]))


def askilar(E, c, ust, alt_, en=0.038, bolge="deri_kayis", kal=0.0065, x0=0.100, gogus=True, boy=0.55, nw=2, tokab="pirinc"):
    """Sırt çantası askıları: ust / alt_ = eşyadaki bağ noktaları (yerel, sx=+1 için)."""
    gv = E.gv[c]; k = E.kay[c]; w = _W(gv); ol = gv.olc; eng = Engel(gv); Y = E.yer[c]; on = []
    for sx in (-1, 1):
        u = Y @ V(sx * ust[0], ust[1], ust[2]); a = Y @ V(sx * alt_[0], alt_[1], alt_[2])
        yol = [u, w(sx * (x0 - 0.004), 0.125, -0.115), w(sx * x0, 0.178, 0.0), w(sx * (x0 + 0.004), 0.09, 0.11), w(sx * (x0 + 0.012), -0.02, 0.135), w(sx * 0.140, -0.115, 0.10),
               w(sx * 0.172, -0.155, 0.0), w(sx * 0.140, -0.175, -0.085), a]
        P = gergin(eng, yol, 34, pay=0.004, adim=120)
        N, _ = bant(k, eng, P, en * ol, kal, bolge, boy=boy, nw=nw, bom=0.0012, uc_esya=0.14, enf=lambda t: 1.0 if t < 0.52 else 1.0 - 0.38 * min(1.0, (t - 0.52) / 0.10))
        on.append((P, N, k.son))
        i = min(range(len(P)), key=lambda q: abs(P[q].y - w(0, -0.075, 0).y) + (9 if P[q].z < 0 else 0))
        t = (P[i + 1] - P[i - 1]).normalized(); n = (N[i] - t * N[i].dot(t)).normalized(); k.tut(i)
        Mt = Matrix((t.cross(n), t, n)).transposed().to_4x4(); Mt.translation = P[i] + n * (kal + 0.001)
        toka(k, Mt, en * ol * 1.05, 0.024 * ol, tokab); k.tut()
    if gogus:
        uc = []; ky = []
        for P, N, (DO, GO) in on:
            i = min(range(len(P)), key=lambda q: abs(P[q].y - w(0, 0.015, 0).y) + (9 if P[q].z < 0 else 0)); uc.append(P[i] + N[i] * 0.002); ky.append(DO[i] * GO[i])
        P = gergin(eng, [uc[0], (uc[0] + uc[1]) / 2 + V(0, 0, 0.06), uc[1]], 12, pay=0.0065, adim=120)
        bant(k, eng, P, 0.017 * ol, 0.0035, bolge if bolge != "hasir_serit" else "kordon_koyu", boy=0.55, nw=1, yon=(0, 0, 1), uclar=ky)
        m = (P[5] + P[6]) / 2; k.tut(5)
        toka(k, Matrix.Translation(m + V(0, 0, 0.006)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 0.024 * ol, 0.020 * ol, tokab); k.tut()


def puskul_as(E, c, p, boy=0.16, r=0.012, ipb="kordon", pusb="puskul", boncuk="ahsap_koyu", ipr=0.0038, cy=SIRT, cg=1.0, bel=False, kat=1):
    """p noktasından (gövde uzayı) sarkan ip + boncuk + püskül."""
    ol = E.gv[c].olc; s = Ag("p"); s.cy, s.cg = cy, cg; u = boy * 0.42 * ol; d = cy * 0.003
    ip(s, [p + V(0, 0.003, 0), p + V(0, -u * 0.5, 0) + d, p + V(0, -u, 0) + d], ipr * ol, ipb, 4, 0.09, n_per=2)
    b = p + V(0, -u - r * 0.7 * ol, 0) + d
    for q in range(kat):
        b2 = b + V(0, -q * r * 1.9 * ol, 0)
        donel(s, [(0.003, r * 0.8 * ol), (r * 0.85 * ol, r * 0.3 * ol), (r * 0.85 * ol, -r * 0.4 * ol), (0.003, -r * 0.85 * ol)], 8, boncuk if q == 0 else "pirinc", eksen(b2, V(0, 1, 0)))
    if kat > 1: boru(s, [b, b2], ipr * ol * 0.9, ipb, 4, uc0=False, uc1=False, boy=0.09)
    puskul(s, b2 + V(0, -r * 0.75 * ol, 0), V(0, -1, 0), boy * 0.46 * ol, r * ol, pusb, ipb, 7)
    top = u + r * 1.9 * (kat - 1) * ol + boy * 0.46 * ol + r * 1.4 * ol
    E.sarkan(s, [p + V(0, 0.002, 0)] + [p + V(0, -top * k / 4, 0) + d for k in range(1, 5)], c, bel)


def sarkan_puskul(E, q, boy=0.16, r=0.012, ipb="kordon", pusb="puskul", boncuk="ahsap_koyu", ipr=0.0038, kat=1):
    """Ortak eşyanın yerel q noktasından sarkan püskül (her cinsiyete ayrı, sallanır)."""
    for c in "mf":
        puskul_as(E, c, E.yer[c] @ Vector(q), boy, r, ipb, pusb, boncuk, ipr, kat=kat)


def serit_as(E, c, p, boy, en, bolge="cadir", yan=(1, 0, 0), dn=(0, -1, 0), cy=SIRT, cg=1.0, bel=False, catal=0.35, s0=0.0, s1=0.6, tohum=1, n=5, dal=0.004):
    """p noktasından sarkan bez şerit (ucu çatal / verev), sallanır. boy, en gerçek ölçü."""
    s = Ag("s"); s.cy, s.cg = cy, cg; dn = Vector(dn).normalized(); yan = Vector(yan); yan = (yan - dn * yan.dot(dn)).normalized(); m = yan.cross(dn).normalized()
    pts = [p + dn * boy * j / n + m * dal * math.sin(j * 1.3 + tohum) for j in range(n + 1)]; H = []
    for j, q in enumerate(pts):
        e = en * 0.5 * (0.72 + 0.28 * min(1, j / 2)); k = 0.0035 * math.sin(j * 1.1 + tohum * 2); son = en * catal if j == n else 0.0
        orta = dn * -son if j == n else V(0, 0, 0)
        H.append([s.vert(q - yan * e + m * (k + 0.0016)), s.vert(q + orta + m * 0.0016), s.vert(q + yan * e + m * (-k + 0.0016)),
                  s.vert(q + yan * e + m * (-k - 0.0016)), s.vert(q + orta - m * 0.0016), s.vert(q - yan * e + m * (k - 0.0016))])
    tv = (0.0, 0.5, 1.0, 1.0, 0.5, 0.0)
    for j in range(n):
        a, b = s0 + (s1 - s0) * j / n, s0 + (s1 - s0) * (j + 1) / n
        for i in range(6):
            k = (i + 1) % 6
            s.face([H[j][i], H[j + 1][i], H[j + 1][k], H[j][k]], [(a, tv[i]), (b, tv[i]), (b, tv[k]), (a, tv[k])], bolge)
    for h in (H[0], H[-1]):
        s.face([h[0], h[1], h[4], h[5]], [(s0, 0.1)] * 4, bolge, False); s.face([h[1], h[2], h[3], h[4]], [(s0, 0.1)] * 4, bolge, False)
    E.sarkan(s, [pts[0]] + [pts[j] for j in range(1, n + 1)][::1], c, bel)


def capraz(E, c, en=0.044, bolge="deri_kayis", yon=1, kal=0.0048, bom=0.0008, nw=3, boy=0.55, metal="pirinc", tokali=True, oy=-0.030, ox=0.0, egim=(0.115, 0.170), n=48, pay=0.004, kiv=0.0, tohum=1):
    """Göğsü çapraz geçen askı. yon=1: sağ omuz -> sol böğür, -1: tersi."""
    gv = E.gv[c]; k = E.kay[c]; w = _W(gv); eng = Engel(gv); o = w(ox, oy, 0); ol = gv.olc
    d = V(-egim[0] * yon, egim[1], 0).normalized(); nn = d.cross(V(0, 0, 1)).normalized()
    yol = [o + (d * math.cos(a) * 0.25 + V(0, 0, 1) * math.sin(a) * 0.20) * ol for a in [2 * math.pi * q / 14 for q in range(14)]]
    P = gergin(eng, yol, n, kapali=True, pay=pay, duzlem=(o, nn))
    N, _ = bant(k, eng, P, en * ol, kal, bolge, kapali=True, pay=pay, boy=boy, nw=nw, bom=bom, kiv=kiv, tohum=tohum)
    i = min(range(len(P)), key=lambda q: abs(P[q].y - w(0, 0.03, 0).y) + (9 if P[q].z < 0 else 0))
    t = (P[(i + 1) % n] - P[i - 1]).normalized(); m = (N[i] - t * N[i].dot(t)).normalized()
    Mt = Matrix((t.cross(m), t, m)).transposed().to_4x4(); Mt.translation = P[i] + m * (kal + bom + 0.001)
    if tokali:
        k.tut(i); toka(k, Mt, en * ol * 1.22, 0.036 * ol, metal); k.tut()
    return P, N, Mt, i


class Kemer:
    """Bele oturan kemer + üstüne asılan parçalar için yerler (Hips kemiği, her gövdeye ayrı)."""

    def __init__(s, E, c, en=0.036, kal=0.0055, bolge="deri_kayis", dy=0.050, boy=0.55, nw=2, bom=0.001, pay=0.004, metal="pirinc", tokali=True, egik=0.0, tw=1.25, th=0.040, n=44):
        s.E, s.c, s.gv, s.g = E, c, E.gv[c], E.belk[c]; gv = s.gv; s.ol = ol = gv.olc; s.eng = Engel(gv); s.kal = kal + bom; s.en = en * ol
        o = V(0, gv.hip.y + dy * ol, gv.hip.z); nn = V(math.sin(egik), math.cos(egik), 0)
        yol = [o + V(math.sin(a) * 0.24, 0, -math.cos(a) * 0.20) * ol for a in [2 * math.pi * q / 16 for q in range(16)]]
        s.P = gergin(s.eng, yol, n, kapali=True, pay=pay, duzlem=(o, nn)); s.o = o
        s.N, _ = bant(s.g, s.eng, s.P, en * ol, kal, bolge, kapali=True, pay=pay, boy=boy, nw=nw, bom=bom)
        s.kayma = s.g.son
        s.ac = [math.atan2(p.x - o.x, -(p.z - o.z)) for p in s.P]
        if tokali:
            M = s.yer(math.pi, uz=0); toka(s.g, M @ Matrix.Rotation(math.pi, 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Translation(V(0, 0, -0.0035)), en * tw, th, metal); s.birak()
            s.dil(math.pi + 0.02, math.pi - 0.36, en * 0.80, bolge); s.halkala(math.pi - 0.27, 0.011, bolge='deri' if bolge != 'deri' else 'deri_kayis', pay=0.0042)

    def yer(s, a, dy=0.0, uz=0.10, pay=0.0):
        """a: arkadan ölçülen açı (0 arka orta, + karakterin soluna, pi ön). Yerel: +X yana, +Y yukarı, +Z gövdeye; y=0 kemer ortası.
        uz: kemerden aşağı sarkan boy; kalça dışarı taşıyorsa eşya kalçanın eğimine yatar."""
        n = len(s.P); fark = lambda x: (x - a + math.pi) % (2 * math.pi) - math.pi
        i = min(range(n), key=lambda q: abs(fark(s.ac[q])))
        j = max((i - 1, (i + 1) % n), key=lambda q: -abs(fark(s.ac[q])) if fark(s.ac[q]) * fark(s.ac[i]) <= 0 else -9)
        f = abs(fark(s.ac[i])) / max(abs(fark(s.ac[i])) + abs(fark(s.ac[j])), 1e-6); P = s.P[i].lerp(s.P[j], f)
        q = s.N[i].lerp(s.N[j], f); dis = V(q.x, 0, q.z).normalized(); A = P + dis * (s.kal + pay) + V(0, dy * s.ol, 0); up = V(0, 1, 0)
        if uz:
            B = A - V(0, uz * s.ol, 0); h = s.gv.bvh.ray_cast(B + dis * 0.3, -dis, 0.6)
            if h[0] is not None:
                t = (h[0] + dis * (0.007 + pay) - B).dot(dis)
                if t > 0: up = (A - (B + dis * t)).normalized()
        z = -(dis - up * dis.dot(up)).normalized(); x = up.cross(z).normalized()
        M = Matrix((x, up, z)).transposed().to_4x4() @ Matrix.Diagonal((s.ol, s.ol, s.ol, 1)); M.translation = A
        s.tut(i); s.i = i
        if uz:                                                       # sarkan boy da kalın giysinin dışında kalsın
            g0 = s.g.cg; X = [0.0]; Y = [g0]                         # kemerde kemerin payı, aşağı indikçe gereken kadar artar: bağ kopmaz
            for q in (0.2, 0.45, 0.7, 1.0):
                o = s.gv.giysi_payi(A - up * uz * q * s.ol, s.g.cy); X.append(uz * q * s.ol); Y.append(max(Y[-1], min(o, g0 + 0.45, GMAX) if o is not None else g0))
            s.g.cg = lambda p, A=A.copy(), up=up.copy(), X=X, Y=Y: float(np.interp((A - p).dot(up), X, Y))
        s.cy, s.cg = s.g.cy, s.g.cg
        return M

    def nokta(s, a):
        """Kemer yolunda a açısı: (nokta, dışa yön, yukarı yön, kesit no)"""
        n = len(s.P); fark = lambda x: (x - a + math.pi) % (2 * math.pi) - math.pi
        i = min(range(n), key=lambda q: abs(fark(s.ac[q]))); j = (i + 1) % n if fark(s.ac[i]) * fark(s.ac[(i + 1) % n]) <= 0 else i - 1
        f = abs(fark(s.ac[i])) / max(abs(fark(s.ac[i])) + abs(fark(s.ac[j])), 1e-6); P = s.P[i].lerp(s.P[j], f); N = s.N[i].lerp(s.N[j], f)
        t = (s.P[(i + 1) % n] - s.P[i - 1]).normalized(); N = (N - t * N.dot(t)).normalized(); u = N.cross(t); u = u if u.y > 0 else -u
        return P, N, u.normalized(), i

    def halkala(s, a, w, alt=0.0, bolge="deri_kayis", kal=0.0034, pay=0.0, hedef=None, kim=None):
        """Kemeri önden saran köprü (üstten ve alttan kemerin arkasına döner). alt: altta sarkan pay; hedef: alt ucun gideceği nokta (payı oradaki eşyadan alır)."""
        ec = ((kim or s).cy, (kim or s).cg) if hedef is not None else None
        P, N, u, i = s.nokta(a); h = s.en / 2; k = s.kal + 0.0008 + pay; s.tut(i); x = u.cross(N).normalized()
        yol = [P + u * (h + 0.0030) - N * 0.0010, P + u * (h + 0.0032) + N * (k * 0.75), P + u * (h * 0.80) + N * k, P + N * (k + 0.0004), P - u * (h * 0.80) + N * k]
        if hedef is not None: yol += [(yol[-1] + hedef) / 2 + N * 0.0015, hedef]
        elif alt: yol += [P - u * (h + alt * 0.5) + N * k, P - u * (h + alt) + N * (k * 0.8)]
        else: yol += [P - u * (h + 0.0032) + N * (k * 0.75), P - u * (h + 0.0030) - N * 0.0010]
        serit(s.g, yol, x, w * s.ol, kal, bolge, dis=N, s1=min(1.0, 0.10 + (alt + 0.05) * 0.8))
        if ec is not None:                                           # iki uç arasında payı karıştır
            m = 4; n0 = len(s.g.v) - m * len(yol)
            for q, f in ((len(yol) - 2, 0.55), (len(yol) - 1, 1.0)):
                for z in range(n0 + q * m, n0 + (q + 1) * m):
                    e = ec[1](Vector(s.g.v[z])) if callable(ec[1]) else ec[1]
                    s.g.yon[z] = (Vector(s.g.yon[z]) * (1 - f) + Vector(ec[0]) * f).normalized(); s.g.guc[z] = s.g.guc[z] * (1 - f) + e * f
        s.birak()

    def dil(s, a0, a1, en, bolge, kal=0.0036, n=6):
        """Tokadan geçip kemerin üstüne yatan sivri uç"""
        yol = []; ii = []; uu = V(0, 0, 0)
        for q in range(n):
            P, N, u, i = s.nokta(a0 + (a1 - a0) * q / (n - 1)); yol.append(P + N * (s.kal + 0.0004)); ii.append(i); uu = uu + u
        s.tut(ii[len(ii) // 2])
        serit(s.g, yol, uu.normalized(), lambda t: en * s.ol * (1.0 if t < 0.78 else 1.0 - 0.85 * (t - 0.78) / 0.22), kal, bolge, nw=2, dis=s.nokta((a0 + a1) / 2)[1], s1=0.30); s.birak()

    def tut(s, i):
        s.g.son = s.kayma; s.g.tut(i)                                 # aynı ağda birden çok kemer olabilir

    def birak(s):
        s.g.tut()


# ====================================================================== 2. parti ortak parçaları
def cerceve(o, h, sirt=(0, 0, -1)):
    """Eşya ekseni h (yerel +Y), yerel -Z sırttan dışarı"""
    h = Vector(h).normalized(); z = -Vector(sirt); z = (z - h * z.dot(h)).normalized(); x = h.cross(z).normalized()
    M = Matrix((x, h, z)).transposed().to_4x4(); M.translation = Vector(o)
    return M


def dortgen(w, d, r=0.009):
    o = []
    for cx, cz, a0 in ((w - r, d - r, 0), (w - r, -d + r, 90), (-w + r, -d + r, 180), (-w + r, d - r, 270)):
        for q in (0, 45, 90):
            a = math.radians(a0 + q); o.append((cx + math.sin(a) * r, cz + math.cos(a) * r))
    return o


def kese(g, M, w, h, d, bolge="deri_ton", kapak="deri_ton", kap=0.50, p=3.6, seg=14, kapan="dugme", ucgen=0.0, sis=0.03, dip=0.86, tt=2, metal="pirinc"):
    """Kemer kesesi. Yerel: y=0 üst, z=0 gövde yüzü, -Z dışarı. kap: kapağın örttüğü boy; ucgen: kapak ucunun sivriliği (0 düz .. 1)."""
    C = M @ Matrix.Translation(V(0, 0, -d / 2))
    rf = lambda i, a, r, y: (r * se(a, p) * (1 + sis * math.sin(a * 2 + y * 60)), y)
    donel(g, [(0.0, -h), (dip * 0.90, -h * 0.985), (dip * 1.04, -h * 0.86), (1.03, -h * 0.45), (0.96, -0.004), (0.0, 0.0)], seg, bolge, C, sx=w / 2, sy=d / 2, rf=rf, tt=tt)
    if kap:
        y1 = -h * kap; dz = -d * 0.985
        yol = [V(0, 0.001, -d * 0.10), V(0, 0.0045, -d * 0.55), V(0, 0.000, dz * 0.93), V(0, y1 * 0.30, dz * 1.0), V(0, y1 * 0.72, dz * 1.02), V(0, y1, dz * 1.025)]
        en = lambda t: w * 1.05 * (1.0 if t < 0.62 else 1 - (0.10 + 0.75 * ucgen) * ((t - 0.62) / 0.38) ** (1.0 if ucgen else 2.0))
        serit(g, [M @ q for q in yol], M.to_3x3() @ V(1, 0, 0), en, 0.0030, kapak, nw=4, dis=M.to_3x3() @ V(0, 0.4, -1), bom=0.0048)
        u = M @ V(0, y1 * 0.86, dz * 1.02 - 0.0072)
        if kapan == "dugme":
            donel(g, [(0.0070, 0.0), (0.0062, 0.0036), (0.0, 0.0046)], 8, metal, eksen(u, M.to_3x3() @ V(0, 0, -1)))
        elif kapan == "cubuk":                                       # tahta çubuk + ilmek
            ek = M.to_3x3() @ V(1, 0, 0)
            boru(g, [u - ek * 0.014, u, u + ek * 0.014], [0.0026, 0.0040, 0.0026], "ahsap_koyu", 6)
            halka(g, u, ek, 0.0066, 0.0016, "kordon_koyu", 8, 4)
        elif kapan == "toka":
            serit(g, [M @ V(0, y1 * 0.45, dz * 1.055 - 0.005), M @ V(0, y1 * 1.02, dz * 1.04 - 0.005), M @ V(0, y1 * 1.40, dz * 1.02)], M.to_3x3() @ V(1, 0, 0), w * 0.20, 0.0030, "deri_kayis", dis=M.to_3x3() @ V(0, 0, -1), s1=0.12)
            toka(g, cerceve(M @ V(0, y1 * 0.92, dz * 1.05 - 0.0065), M.to_3x3() @ V(0, 1, 0)) @ Matrix.Rotation(math.pi, 4, 'Y'), w * 0.27, 0.020, metal)


def namlu(g, yol, agiz, w1, w2, kal, bolge="kilic_yuz", cift=False, s0=0.0, s1=1.0):
    """Namlu: yol boyunca sırt / sivri orta / ağız kesiti. agiz: ağza doğru yön; w1 sırt payı, w2 ağız payı, kal yarı kalınlık (fn(u) ya da sayı)."""
    f = lambda x, u: x(u) if callable(x) else x
    P = [Vector(p) for p in yol]; n = len(P); H = []; e0 = Vector(agiz)
    for i in range(n):
        u = i / (n - 1); t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); e = (e0 - t * e0.dot(t)).normalized(); m = t.cross(e).normalized(); a, b, k = f(w1, u), f(w2, u), f(kal, u)
        q = [P[i] - e * a, P[i] + m * k, P[i] + e * b, P[i] - m * k] if cift else [P[i] - e * a + m * k * 0.8, P[i] + m * k, P[i] + e * b, P[i] - m * k, P[i] - e * a - m * k * 0.8]
        H.append([g.vert(x) for x in q])
    tv = (0.97, 0.34, 0.97, 0.34) if cift else (0.05, 0.40, 0.99, 0.40, 0.05)
    k = len(tv)
    for i in range(n - 1):
        a, b = s0 + (s1 - s0) * i / (n - 1), s0 + (s1 - s0) * (i + 1) / (n - 1)
        for j in range(k):
            q = (j + 1) % k; tb = tv[q] if not (not cift and j == k - 1) else 0.01
            g.face([H[i][j], H[i + 1][j], H[i + 1][q], H[i][q]], [(a, tv[j]), (b, tv[j]), (b, tb), (a, tb)], bolge); g.mark_sharp(H[i][j], H[i + 1][j])
    for h, a in ((H[0], s0), (H[-1], s1)):
        g.face(h, [(a, x) for x in tv], bolge, smooth=False)


def kabza(g, M_, t0, t1, bolge="ito", r=(0.0150, 0.0205), n=5, bel=0.92, seg=10, boy=None):
    """Kılıç kabzası (M_(t): eksendeki çerçeve). Ortası hafif ince."""
    ts = [t0 + (t1 - t0) * i / (n - 1) for i in range(n)]
    boru(g, [M_(t).translation for t in ts], [1 - (1 - bel) * math.sin(math.pi * i / (n - 1)) for i in range(n)], bolge, seg, uc0=False, uc1=False, yassi=r, t0=0.25, t1=1.25, boy=boy)


def kunai(g, M, boy=0.074, sargi="ito", ag=0.020, dy=(0, 0, 1), ol=1.0):
    """Kılıfından çıkan kunai: yerel +Y sap yönü, y=0 kılıf ağzı."""
    boru(g, [M @ V(0, -0.004, 0), M @ V(0, ag * 0.5, 0), M @ V(0, ag, 0)], [1.0, 0.72, 0.42], "celik", 4, uc0=False, uc1=False, yassi=(0.0062, 0.0165))
    boru(g, [M @ V(0, ag - 0.002, 0), M @ V(0, ag + boy * 0.5, 0), M @ V(0, ag + boy, 0)], [0.0068, 0.0074, 0.0066], sargi, 7)
    halka(g, M @ V(0, ag + boy + 0.0125, 0), M.to_3x3() @ Vector(dy), 0.0135, 0.0032, "demir", 12, 5)


def ok(g, o, d, boy, don=0.0, r=0.0034, tb=0.070, te=0.017, sap="bambu"):
    """Tüylü ok: o kökten d yönüne; uçta kertik, altında üç tüy"""
    d = Vector(d).normalized(); o = Vector(o); x = d.orthogonal().normalized(); y = d.cross(x)
    boru(g, [o, o + d * boy], r, sap, 5, uc0=False, boy=0.16)
    donel(g, [(r * 1.25, -0.010), (r * 1.35, 0.004), (0.0, 0.005)], 5, "kordon", eksen(o + d * boy, d))
    for q in range(3):
        a = don + q * 2 * math.pi / 3; e = x * math.cos(a) + y * math.sin(a); u = o + d * (boy - 0.014); yn = [u, u - d * tb * 0.45, u - d * tb]
        gn = lambda t: te * (0.55 + 0.45 * math.sin(math.pi * min(1, 0.25 + t * 0.9)))
        serit(g, [p + e * (r * 0.6 + gn(i / 2) / 2) for i, p in enumerate(yn)], e, gn, 0.0010, "tuy", s0=0.98, s1=0.02)


def rulo(g, M, R, L, ortu="parsomen_ortu", seg=16, uc="rulo_kagit", mil="ahsap_koyu", mr=0.30, mu=0.022, tt=2, dis=None):
    """Küçük parşömen: yerel +Y ekseni, ortası 0, boyu L; iki ucunda mil topuzu."""
    kat = lambda i, a, r, y: (r + (0.05 * R if a > math.pi * 1.17 else 0.0), y)
    donel(g, [(R, -L / 2), (R * 1.01, -L / 4), (R, 0), (R * 1.01, L / 4), (R, L / 2)], seg, ortu, M, uc0=True, uc1=True, ucb=uc, rf=kat, tt=tt)
    for sx in (-1, 1):
        donel(g, [(R * mr * 0.8, sx * (L / 2 - 0.002)), (R * mr, sx * (L / 2 + mu * 0.25)), (R * mr * 1.35, sx * (L / 2 + mu * 0.45)), (R * mr * 1.2, sx * (L / 2 + mu * 0.9)), (0.0, sx * (L / 2 + mu))], 9, mil, M)


def kasa(g, M, D, kes, bolge, s0=0.0, s1=1.0, t0=0.0, kapak=(False, False), keskin=(), kose=False):
    """Köşeli kesitli gövde (dortgen vb.): kes = [(y, x payı, z payı)], +y'den -y'ye ya da tersi; t çevre UZUNLUĞUYLA ilerler, +Z yüzünün ortası t0, -Z yüzünün ortası t0 + 0.5."""
    n = len(D); c = [0.0]
    for j in range(n): c.append(c[-1] + math.dist(D[j], D[(j + 1) % n]))
    x0 = D[0][0]; kay = -(x0 / c[-1]); H = [[g.vert(M @ V(x * a, y, z * b)) for x, z in D] for y, a, b in kes]
    L = [0.0]
    for (y, a, _), (y2, a2, _) in zip(kes, kes[1:]): L.append(L[-1] + abs(y2 - y) + abs(a2 - a) * 0.01 + 1e-6)
    for i in range(len(kes) - 1):
        u, v = s0 + (s1 - s0) * L[i] / L[-1], s0 + (s1 - s0) * L[i + 1] / L[-1]
        for j in range(n):
            k = (j + 1) % n; a, b = t0 - kay + c[j] / c[-1], t0 - kay + c[j + 1] / c[-1]; f = math.floor((a + b) / 2); a, b = max(0.0, a - f), min(1.0, b - f)
            g.face([H[i][j], H[i][k], H[i + 1][k], H[i + 1][j]], [(u, a), (u, b), (v, b), (v, a)], bolge)
            if i in keskin: g.mark_sharp(H[i][j], H[i][k])
            if kose: g.mark_sharp(H[i][j], H[i + 1][j])
    ters = kes[-1][0] > kes[0][0]
    if kapak[0]: W.cap(g, H[0], bolge, flip=ters)
    if kapak[1]: W.cap(g, H[-1], bolge, flip=not ters)
    return H


def bilezik(g, M, a, b, y0, y1, bolge, r=0.004, kab=0.93, daral=1.0):
    """Köşeli kabzaya / kına geçen metal bilezik (kapaklı)."""
    e = 0.0016 if y1 > y0 else -0.0016
    kasa(g, M, dortgen(a, b, r), [(y0 - e, kab, kab), (y0, 1, 1), (y1, daral, daral), (y1 + e, daral * kab, daral * kab)], bolge, kapak=(True, True), keskin=(1, 2))
