"""Diğer biyomların yer örtüsü (gc_<biyom>_<parça>): gc_fire.py ile AYNI hat ve kurallar (o dosyanın yapı taşları içe alınır,
o dosya değişmez). Tek mesh, tek köşe-rengi malzemesi (ALBEDO = köşe rengi), UV.y = yaprak boyunca yükseklik (0 dip, 1 uç,
oyunda rüzgâr ağırlığı). Sabit parçalarda (taş, kemik, hurda, kar, yaprak halısı) UV.y = 0 -> oyunda rüzgârla oynamaz.
Gerçek 3B geometri, 2B kart yok; 60-400 üçgen (MultiMesh serpme). Salınan parçalar <ad>_loop (2 sn kusursuz döngü).
Renkler _tmp/ground/<biyom>_*.png ortalamalarına göre (bkz. her bölümün başı).
Kullanım:
  blender -b --python gc_biomes.py -- <ad...|all|wind|earth|...>          (asset üret)
  blender -b --python gc_biomes.py -- scatter <grup...|all>                (önizleme: _tmp/assets/render/gc_scatter_<grup>.png)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector, noise
import bpy
import asset_kit as K
import _prop_anim as A
import _nature as N
import gc_fire as GF
from gc_fire import GC, blade, stem, petal_head, flat_leaf, disc_pts, mix, mul, grass_clump

V = Vector
Z = V((0, 0, 1))
ROOT = {"root": 1.0}


# ------------------------------------------------------------------ ortak yardımcılar
def zero_uv(g, start=0):
    """start'tan sonraki yüzlerin UV.y'si 0 (sabit parça: oyunda rüzgâr ağırlığı yok)."""
    for i in range(start, len(g.mb.uv)):
        g.mb.uv[i] = [(u, 0.0) for u, _ in g.mb.uv[i]]


def finish_static(g):
    zero_uv(g)
    return g.finish()


def set_mat(g, rough=None, spec=None, emit=None, emit_k=0.0):
    b = g.mat.node_tree.nodes["Principled BSDF"]
    if rough is not None:
        b.inputs["Roughness"].default_value = rough
    if spec is not None:
        try:
            b.inputs["Specular IOR Level"].default_value = spec
        except Exception:
            pass
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*tuple(K._lin(c) for c in emit), 1)
        b.inputs["Emission Strength"].default_value = emit_k


def rock(g, c, rx, ry, h, seed, subdiv=1, cols=((0.40, 0.40, 0.38), (0.55, 0.55, 0.52), (0.68, 0.68, 0.64)),
         wd=None, rough=0.28, colfn=None, sink=0.02, nk=2.2, up_bias=0.5, under=0.2):
    """taş / öbek: gürültülü elips (icosphere 20 / 80 yüz), dip basık; renk alttan üste 3 ton (+ colfn ile leke).
    Normaller şekilden + yukarı (anime yumuşak gölge). UV (0,0): sabit."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv + 1 if subdiv < 2 else 2, radius=1.0)
    bm.verts.index_update()
    idx = {}
    for v in bm.verts:
        n = v.co.normalized()
        k = 1 + rough * noise.noise(n * nk + V((seed, seed * 0.3, 0)))
        zz = n.z if n.z >= 0 else n.z * under
        p = V((c.x + n.x * rx * k, c.y + n.y * ry * k, c.z + zz * h * k - sink))
        up = max(0.0, min(1.0, (n.z + 0.15) / 1.0))
        col = mix(cols[0], cols[1], min(1, up * 1.8)) if up < 0.55 else mix(cols[1], cols[2], (up - 0.55) / 0.45)
        nv = (noise.noise(p * 7.0 + V((seed, 2, 0))) + 1) / 2
        col = mul(col, 0.92 + 0.14 * nv)
        if colfn:
            col = colfn(p, n, up, col)
        nr = (V((n.x / rx, n.y / ry, n.z / max(h, 1e-3))).normalized() + Z * up_bias).normalized()
        idx[v.index] = g.mb.vert(p, wd if wd is not None else {}, cn=nr, col=col)
    for f in bm.faces:
        g.mb.face([idx[v.index] for v in f.verts], [(0, 0), (1, 0), (0.5, 0)], 0)
    bm.free()


def fan_patch(g, c, R, n, col_in, col_out, z=0.004, seed=0, jag=0.35, wd=None):
    """yere yapışık düzensiz leke (yosun / kabuk / su birikintisi): merkez + n kenar köşesi = n üçgen."""
    cv = g.mb.vert(c + V((0, 0, z * 1.5)), wd or {}, cn=Z, col=col_in)
    ring = []
    for k in range(n):
        a = 2 * math.pi * k / n
        rr = R * (1 + jag * noise.noise(V((math.cos(a) * 1.7 + seed, math.sin(a) * 1.7, seed * 0.5))))
        ring.append(g.mb.vert(c + V((math.cos(a) * rr, math.sin(a) * rr, z)), wd or {}, cn=Z, col=col_out))
    for k in range(n):
        g.mb.face((cv, ring[k], ring[(k + 1) % n]), [(0.5, 0), (0, 0), (1, 0)], 0)


def moss_lumps(g, c, rx, ry, h, n, cols, seed, wd=None, big=0):
    """yumrulu yosun yastığı: örtüşen n küçük öbek (20 yüz; ilk 'big' tanesi 80 yüz), ortası yüksek kenarı basık."""
    rnd = random.Random(seed)
    for i in range(n):
        a = rnd.uniform(0, 6.28); r = math.sqrt(rnd.random()) * (0.0 if i == 0 else 1.0)
        p = c + V((math.cos(a) * r * rx * 0.75, math.sin(a) * r * ry * 0.75, 0))
        k = 1 - 0.55 * r
        rr = rnd.uniform(0.38, 0.5) * (rx + ry) * 0.5 * (1.2 if i == 0 else 1.0)
        tn = rnd.uniform(0.9, 1.08)
        rock(g, p + V((0, 0, h * k * 0.35)), rr, rr * rnd.uniform(0.8, 1.0), h * k * rnd.uniform(0.6, 0.8), seed * 7 + i,
             subdiv=1 if i < big else 0, cols=tuple(mul(q, tn) for q in cols), wd=wd, rough=0.3, sink=0.0, under=0.5,
             up_bias=0.8, nk=3.5)


def spike(g, base, d, L, r, col_lo, col_hi, sides=3, wd=None, mid=0.55, mid_r=0.85):
    """kristal / iğne: kenarlı prizma + sivri uç (sides*3 üçgen). Normaller dışa (köşeli parıltı)."""
    d = V(d).normalized()
    a1, a2 = N._frame(d)
    r0 = []; r1 = []
    rot = 0.4
    for k in range(sides):
        ang = rot + 2 * math.pi * k / sides
        o = a1 * math.cos(ang) + a2 * math.sin(ang)
        r0.append(g.mb.vert(base + o * r - d * 0.01, wd or {}, cn=o, col=col_lo))
        r1.append(g.mb.vert(base + d * L * mid + o * r * mid_r, wd or {}, cn=(o + d * 0.3).normalized(), col=mix(col_lo, col_hi, 0.6)))
    tp = g.mb.vert(base + d * L, wd or {}, cn=d, col=col_hi)
    for k in range(sides):
        k1 = (k + 1) % sides
        g.mb.face((r0[k], r0[k1], r1[k1], r1[k]), [(0, 0), (1, 0), (1, 0), (0, 0)], 0)
        g.mb.face((r1[k], r1[k1], tp), [(0, 0), (1, 0), (0.5, 0)], 0)


def slab(g, pts, side, th, col_a, col_b, colfn=None):
    """ince levha (hurda sac, oluklu sac): pts boyunca, side genişlik vektörü, th kalınlık. Üst/alt + kenarlar."""
    side = V(side)
    n = len(pts)
    top = []; bot = []
    for i, p in enumerate(pts):
        p = V(p)
        d = (V(pts[min(i + 1, n - 1)]) - V(pts[max(i - 1, 0)])).normalized()
        nr = d.cross(side).normalized()
        if nr.z < 0:
            nr = -nr
        t = i / (n - 1)
        row_t = []; row_b = []
        for s in (-0.5, 0.5):
            q = p + side * s
            c = mix(col_a, col_b, t if s < 0 else 1 - t)
            if colfn:
                c = colfn(q, c)
            row_t.append(g.mb.vert(q + nr * th * 0.5, {}, cn=nr, col=c))
            row_b.append(g.mb.vert(q - nr * th * 0.5, {}, cn=-nr, col=mul(c, 0.7)))
        top.append(row_t); bot.append(row_b)
    U = [(0, 0)] * 4
    for i in range(n - 1):
        g.mb.face((top[i][0], top[i][1], top[i + 1][1], top[i + 1][0]), U, 0)
        g.mb.face((bot[i][1], bot[i][0], bot[i + 1][0], bot[i + 1][1]), U, 0)
        g.mb.face((bot[i][0], top[i][0], top[i + 1][0], bot[i + 1][0]), U, 0)
        g.mb.face((top[i][1], bot[i][1], bot[i + 1][1], top[i + 1][1]), U, 0)
    g.mb.face((top[0][1], top[0][0], bot[0][0], bot[0][1]), U, 0)
    g.mb.face((top[-1][0], top[-1][1], bot[-1][1], bot[-1][0]), U, 0)


def tuft_blades(g, n, R, hr, wr, bend, segs, lo, tips, lean=None, tone=(0.9, 1.06), taper=0.6, out_k=0.45, dead=None, center=V((0, 0, 0)), z=-0.02):
    """grass_clump'ın genişletilmişi: kendi merkezi, taper, ölü uç oranı (dead=(oran, renk))."""
    rnd = g.rnd
    for i in range(n):
        a = rnd.uniform(0, 6.28); r = R * math.sqrt(rnd.random())
        base = center + V((math.cos(a) * r, math.sin(a) * r, z))
        d = V((math.cos(a), math.sin(a), 0)) if r > 0.02 else V((1, 0, 0))
        d = (d + V((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 0))).normalized()
        if lean is not None:
            d = (d * 0.4 + lean).normalized()
        h = rnd.uniform(*hr) * (1.0 - 0.3 * r / max(R, 1e-3))
        tn = rnd.uniform(*tone)
        hi = mul(rnd.choice(tips), tn)
        if dead and rnd.random() < dead[0]:
            hi = mul(dead[1], tn)
        blade(g, base, d, h, rnd.uniform(*wr), rnd.uniform(*bend), mul(lo, tn), hi, segs=segs, out_k=out_k, taper=taper,
              center=center)


def spindle(g, top, dd, L, w, c0, c1, wd):
    """küçük iğ biçimli başak (çapraz 2 yüz = 4 üçgen)."""
    dd = V(dd).normalized()
    sd = dd.cross(Z).normalized() if abs(dd.z) < 0.95 else V((1, 0, 0))
    up2 = sd.cross(dd).normalized()
    for ax in (sd, up2):
        q = [g.mb.vert(top, wd, cn=Z, col=c0), g.mb.vert(top + dd * L * 0.45 + ax * w, wd, cn=Z, col=c1),
             g.mb.vert(top + dd * L, wd, cn=Z, col=c1), g.mb.vert(top + dd * L * 0.45 - ax * w, wd, cn=Z, col=c1)]
        g.mb.face((q[0], q[1], q[2]), [(0.5, 0.9), (1, 0.95), (0.5, 1)], 0)
        g.mb.face((q[0], q[2], q[3]), [(0.5, 0.9), (0.5, 1), (0, 0.95)], 0)


def leaf2(g, base, d, L, W, c_in, c_out, wd, droop=0.3, fold=0.3, nrm=None):
    """oval sap yaprağı (4 üçgen): sap ucu, iki yan, uç; orta damarda katlı, uca doğru sarkık."""
    d = V(d).normalized()
    s = d.cross(Z).normalized() if abs(d.z) < 0.95 else V((1, 0, 0))
    up = s.cross(d).normalized()
    if up.z < 0:
        up = -up
    nr = nrm or (up + d * 0.2).normalized()
    tip = base + d * L - Z * L * droop
    m = base + d * L * 0.45 - Z * L * droop * 0.25 + up * W * fold
    l = base + d * L * 0.4 + s * W * 0.5 - Z * L * droop * 0.2
    r = base + d * L * 0.4 - s * W * 0.5 - Z * L * droop * 0.2
    vb = g.mb.vert(base, wd, cn=nr, col=c_in)
    vm = g.mb.vert(m, wd, cn=nr, col=mix(c_in, c_out, 0.5))
    vl = g.mb.vert(l, wd, cn=(nr + s * 0.3).normalized(), col=c_out)
    vr = g.mb.vert(r, wd, cn=(nr - s * 0.3).normalized(), col=c_out)
    vt = g.mb.vert(tip, wd, cn=nr, col=c_out)
    g.mb.face((vb, vl, vm), [(0.5, 0.8), (0, 0.9), (0.5, 0.9)], 0)
    g.mb.face((vm, vl, vt), [(0.5, 0.9), (0, 0.9), (0.5, 1)], 0)
    g.mb.face((vb, vm, vr), [(0.5, 0.8), (0.5, 0.9), (1, 0.9)], 0)
    g.mb.face((vm, vt, vr), [(0.5, 0.9), (0.5, 1), (1, 0.9)], 0)


# ================================================================== RÜZGÂR (kum 0.79,0.59,0.38; kanyon 0.77,0.49,0.31)
def shrub_twigs(g, n, H, R, c_lo, c_hi, rnd, wfac=1.0, wdfn=None):
    """yerden yelpaze açan odunsu dallar; uç noktaları döner."""
    tips = []
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.3, 0.3)
        o = V((math.cos(a), math.sin(a), 0))
        b0 = o * 0.03 + V((0, 0, -0.02))
        h = rnd.uniform(0.6, 1.0) * H
        e = o * R * rnd.uniform(0.6, 1.0) + V((0, 0, h))
        m = b0.lerp(e, 0.5) - o * R * 0.15 + V((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), 0))
        stem(g, [b0, m, e], [0.014 * wfac, 0.009 * wfac, 0.004 * wfac], c_lo, c_hi, sides=3, wfn=wdfn)
        tips.append((m, e, o))
    return tips


def gc_wind_shrub_a():
    """kum çalısı (creosote / pelin tarzı): 7 odunsu dal üstünde 9 yumuşak adaçayı-yeşili yaprak öbeği (yuvarlak kütle);
    0,6 m. Dal dibi koyu, öbek üstü güneşte soluk zeytin."""
    g = GC("gc_wind_shrub_a", 3101, 4, 0.4, 0.6)
    rnd = g.rnd
    tips = shrub_twigs(g, 7, 0.34, 0.26, (0.30, 0.22, 0.15), (0.46, 0.38, 0.26), rnd)
    cols = ((0.28, 0.30, 0.20), (0.46, 0.50, 0.34), (0.66, 0.68, 0.48))
    # yumuşak tek kütle: 3 iri örtüşen öbek (80 yüz) + yanlarda 3 küçük (20 yüz); dalların uçları içinde kalır
    for i, (c, r, sub) in enumerate(((V((0.0, 0.0, 0.3)), 0.24, 1), (V((0.16, 0.1, 0.22)), 0.17, 1), (V((-0.14, 0.12, 0.2)), 0.16, 1),
                                     (V((0.04, -0.2, 0.17)), 0.12, 0), (V((-0.2, -0.1, 0.13)), 0.1, 0), (V((0.24, -0.08, 0.12)), 0.1, 0))):
        c = c + V((rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02), 0))
        wd = g.w(c, min(1.0, c.z / 0.45))
        rock(g, c, r, r * 0.92, r * 0.7, 30 + i, subdiv=sub, cols=cols, wd=wd, rough=0.3, sink=0.0, under=0.55,
             up_bias=0.8, nk=3.2)
    return g.finish(3.0)


def gc_wind_shrub_b():
    """kuru çöl çalısı (brittlebush): 13 ince gri-kahve çatallı dal, uçlarda seyrek gümüşi yaprak püskülü + 5 küçük sarı çiçek."""
    g = GC("gc_wind_shrub_b", 3202, 4, 0.4, 0.55)
    rnd = g.rnd
    tips = shrub_twigs(g, 13, 0.5, 0.34, (0.38, 0.32, 0.26), (0.62, 0.56, 0.46), rnd, wfac=0.7)
    for m, e, o in tips[:8]:
        for k in range(2):
            d = (o + V((rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7), 0))).normalized()
            blade(g, e - V((0, 0, 0.02)), d, rnd.uniform(0.07, 0.11), 0.03, 0.6, (0.48, 0.52, 0.38), (0.74, 0.76, 0.58), segs=0,
                  wbone=lambda p, t: g.w(p, 1.0))
    for m, e, o in tips[8:13]:
        petal_head(g, e + V((0, 0, 0.01)), 6, 0.022, (1.0, 0.84, 0.24), (0.98, 0.76, 0.18), (0.80, 0.50, 0.12), g.w(e, 1.0), rnd,
                   cup=0.2, two=False)
    return g.finish(3.5)


def gc_wind_tumble_twigs():
    """kuru yuvarlanan çalı (kumda takılmış): 0,55 m'lik kavisli dal yumağı + yerde 3 kırık dal. Sabit."""
    g = GC("gc_wind_tumble_twigs", 3303)
    rnd = g.rnd
    C = V((0, 0, 0.24)); R = 0.26
    cl = (0.40, 0.30, 0.20); ch = (0.70, 0.58, 0.40)
    for i in range(25):
        u = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        w = u.cross(V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))).normalized()
        a0 = rnd.uniform(0, 6.28); span = rnd.uniform(1.4, 2.4)
        rr = R * rnd.uniform(0.75, 1.05)
        pts = [C + (u * math.cos(a0 + span * t) + w * math.sin(a0 + span * t)) * rr for t in (0, 0.5, 1.0)]
        pts = [p if p.z > 0.01 else V((p.x, p.y, 0.01)) for p in pts]
        stem(g, pts, [0.01, 0.008, 0.004], cl, ch, sides=3, wfn=lambda p, t: {})
    for i in range(3):
        a = rnd.uniform(0, 6.28); d = V((math.cos(a), math.sin(a), 0))
        c = V((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0.008))
        if c.length < 0.3:
            c = c.normalized() * 0.35 if c.length > 0.01 else V((0.35, 0, 0.008))
            c.z = 0.008
        L = rnd.uniform(0.25, 0.4)
        stem(g, [c - d * L / 2, c + V((0, 0, 0.006)), c + d * L / 2], [0.01, 0.008, 0.004], (0.46, 0.38, 0.28), ch, wfn=lambda p, t: {})
    return finish_static(g)


def agave(g, c, n, L, W, cols, rnd, up=(0.5, 1.2), tip_col=(0.42, 0.22, 0.14), wd=None):
    """agav rozeti: kalın, oluklu, sivri yaprak (üst yüz + iki yan çene + sırt = 4 köşe/kesit, 2 kesit + uç)."""
    for i in range(n):
        a = i * 2.39996 + rnd.uniform(-0.2, 0.2)
        k = i / n
        d = V((math.cos(a), math.sin(a), 0))
        ll = L * (0.55 + 0.45 * (1 - k)) if k > 0.5 else L * rnd.uniform(0.85, 1.0)
        tilt = up[0] + (up[1] - up[0]) * k
        dir_ = (d + Z * tilt).normalized()
        s = d.cross(Z).normalized()
        b0 = c + d * 0.02 + V((0, 0, -0.01))
        secs = []
        for j, t in enumerate((0.0, 0.5)):
            p = b0 + dir_ * ll * t - Z * ll * 0.12 * t * t
            ww = W * (1 - 0.4 * t)
            nu = s.cross(dir_).normalized()
            if nu.z < 0:
                nu = -nu
            cc = mix(cols[0], cols[1], t * 1.6)
            row = [g.mb.vert(p + s * ww * 0.5, wd or {}, cn=(nu + s * 0.6).normalized(), col=cc),
                   g.mb.vert(p + nu * ww * 0.12, wd or {}, cn=nu, col=mix(cc, cols[2], 0.4)),
                   g.mb.vert(p - s * ww * 0.5, wd or {}, cn=(nu - s * 0.6).normalized(), col=cc),
                   g.mb.vert(p - nu * ww * 0.35, wd or {}, cn=-nu, col=mul(cc, 0.8))]
            secs.append(row)
        tp = g.mb.vert(b0 + dir_ * ll - Z * ll * 0.12, wd or {}, cn=dir_, col=tip_col)
        U = [(0, 0)] * 4
        for q in range(4):
            q1 = (q + 1) % 4
            g.mb.face((secs[0][q], secs[0][q1], secs[1][q1], secs[1][q]), U, 0)
            g.mb.face((secs[1][q], secs[1][q1], tp), U[:3], 0)


def gc_wind_succulent_a():
    """agav tarzı sukulent: 13 kalın mavi-yeşil sivri yaprak (kenarı soluk, ucu kahve diken), 0,45 m; dibinde 2 yavru rozet. Sabit."""
    g = GC("gc_wind_succulent_a", 3404)
    rnd = g.rnd
    cols = ((0.30, 0.44, 0.38), (0.48, 0.64, 0.54), (0.70, 0.80, 0.66))
    agave(g, V((0, 0, 0)), 13, 0.42, 0.09, cols, rnd)
    agave(g, V((0.34, 0.12, 0)), 6, 0.16, 0.05, cols, rnd)
    agave(g, V((-0.24, 0.28, 0)), 5, 0.12, 0.04, cols, rnd)
    return finish_static(g)


def gc_wind_succulent_b():
    """sukulent kümesi: 3 küçük benekli aloe rozeti + 2 yuvarlak fıçı kaktüs-sukulent + 1 turuncu çiçek başağı (salınır)."""
    g = GC("gc_wind_succulent_b", 3505, centers=[(0.0, 0.0)], h=0.6)
    rnd = g.rnd
    cols = ((0.36, 0.44, 0.24), (0.52, 0.62, 0.34), (0.70, 0.76, 0.48))
    s0 = len(g.mb.f)
    for c, n, L in ((V((0, 0, 0)), 8, 0.24), (V((0.22, -0.1, 0)), 6, 0.16), (V((-0.12, 0.2, 0)), 5, 0.13)):
        agave(g, c, n, L, 0.05, cols, rnd, up=(0.35, 1.0), tip_col=(0.62, 0.44, 0.26), wd=ROOT)
    for c, r in ((V((-0.22, -0.14, 0)), 0.09), (V((0.1, 0.24, 0)), 0.065)):
        def ribs(p, n, up, col, c=c):
            ang = math.atan2(p.y - c.y, p.x - c.x)
            return mul(col, 0.86 + 0.2 * abs(math.sin(ang * 5)))
        rock(g, c, r, r, r * 1.2, 40 + r * 100, subdiv=1 if r > 0.08 else 0, cols=((0.26, 0.38, 0.22), (0.40, 0.54, 0.30), (0.56, 0.66, 0.38)),
             wd=ROOT, rough=0.08, colfn=ribs, up_bias=0.3, under=0.3)
        tp = c + V((0, 0, r * 1.15))
        petal_head(g, tp, 5, 0.025, (1.0, 0.56, 0.62), (0.96, 0.44, 0.50), (1.0, 0.86, 0.4), ROOT, rnd, cup=0.4, two=False)
    zero_uv(g, s0)
    # çiçek başağı: sap + 7 sarkık turuncu tüp çiçek
    b0 = V((0.02, 0.0, 0.05)); top = V((0.06, 0.03, 0.62))
    stem(g, [b0, b0.lerp(top, 0.5), top], [0.008, 0.006, 0.004], (0.40, 0.46, 0.26), (0.56, 0.52, 0.30))
    for k in range(7):
        t = 0.62 + 0.055 * k
        p = b0.lerp(top, t)
        a = k * 2.2
        dd = V((math.cos(a) * 0.6, math.sin(a) * 0.6, -0.7))
        spindle(g, p, dd, 0.05, 0.008, (0.92, 0.42, 0.14), (1.0, 0.66, 0.24), g.w(p, t))
    return g.finish(3.0)


def gc_wind_bones():
    """ağarmış kemik parçaları (kumul): 4 kavisli kaburga yarısı kuma gömülü, 1 uzun kemik (topuzlu uç), 5 kırık parça. Sabit."""
    g = GC("gc_wind_bones", 3606)
    rnd = g.rnd
    b_lo = (0.70, 0.62, 0.50); b_hi = (0.95, 0.92, 0.84)
    base = V((0.05, 0.1, 0)); ax = V((1, 0.25, 0)).normalized()
    for i in range(4):
        p0 = base + ax * (i * 0.12 - 0.18) + V((0, 0, -0.02))
        ra = rnd.uniform(-0.25, 0.25) + i * 0.08
        s = V((-ax.y * math.cos(ra) - ax.x * math.sin(ra), ax.x * math.cos(ra) - ax.y * math.sin(ra), 0))
        L = (0.42 - 0.05 * abs(i - 1.5)) * rnd.uniform(0.7, 1.05)
        pts = [p0 + s * L * t + Z * (math.sin(math.pi * t) * 0.17 * (1 - 0.35 * t)) - ax * 0.03 * t for t in (0, 0.25, 0.5, 0.75, 1.0)]
        pts[-1].z = -0.01
        stem(g, pts, [0.016, 0.014, 0.012, 0.01, 0.008], b_lo, b_hi, sides=4, wfn=lambda p, t: {})
    # uzun kemik
    a = -0.6; d = V((math.cos(a), math.sin(a), 0)); c = V((-0.22, -0.28, 0.025))
    stem(g, [c - d * 0.22, c, c + d * 0.22], [0.022, 0.018, 0.022], b_hi, b_lo, sides=5, wfn=lambda p, t: {})
    for e in (c - d * 0.24, c + d * 0.24):
        rock(g, e, 0.04, 0.035, 0.035, e.x * 10, subdiv=0, cols=(b_lo, mix(b_lo, b_hi, 0.6), b_hi), rough=0.2, sink=-0.012, under=0.8)
    for i in range(5):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.25, 0.5)
        p = V((math.cos(a) * r, math.sin(a) * r, 0))
        rock(g, p, rnd.uniform(0.02, 0.045), rnd.uniform(0.015, 0.03), 0.018, i * 3.3, subdiv=0, cols=(b_lo, mix(b_lo, b_hi, 0.6), b_hi),
             rough=0.4, sink=0.004)
    return finish_static(g)


def gc_wind_oasis_grass():
    """vaha otu: gür, parlak yeşil, geniş kavisli yaprak (0,4-0,75 m) + 3 tüylü başak; kum üstünde canlı leke."""
    g = GC("gc_wind_oasis_grass", 3707, 5, 0.34, 0.7)
    lo = (0.18, 0.34, 0.12)
    tips = ((0.52, 0.78, 0.28), (0.60, 0.84, 0.32), (0.46, 0.72, 0.30))
    tuft_blades(g, 38, 0.26, (0.4, 0.75), (0.045, 0.065), (0.4, 0.85), 2, lo, tips, taper=0.65, out_k=0.5)
    rnd = g.rnd
    for i in range(3):
        a = rnd.uniform(0, 6.28); b0 = V((math.cos(a) * 0.05, math.sin(a) * 0.05, -0.02))
        top = b0 + V((math.cos(a) * 0.15, math.sin(a) * 0.15, rnd.uniform(0.8, 0.95)))
        stem(g, [b0, b0.lerp(top, 0.5), top], 0.005, lo, (0.62, 0.70, 0.34))
        spindle(g, top, (top - b0).normalized() * 0.5 + V((math.cos(a), math.sin(a), -0.6)) * 0.5, 0.12, 0.018,
                (0.66, 0.70, 0.36), (0.88, 0.86, 0.56), g.w(top, 1.0))
    return g.finish(5.5)


# ================================================================== TOPRAK (alp çimi 0.35,0.50,0.32; moloz 0.53,0.53,0.51)
def gc_earth_grass_a():
    """alp kısa çimi: ince, sık, mavimsi yeşil çim öbeği (fescue), 15-30 cm."""
    g = GC("gc_earth_grass_a", 4101, 4, 0.26, 0.3)
    tuft_blades(g, 62, 0.22, (0.15, 0.3), (0.022, 0.032), (0.3, 0.7), 1, (0.18, 0.30, 0.18),
                ((0.48, 0.66, 0.42), (0.54, 0.70, 0.44), (0.44, 0.62, 0.40)), taper=0.7, out_k=0.5)
    return g.finish(5.0)


def gc_earth_grass_b():
    """rüzgârlı yayla öbeği: yarı kuru uçlu sık tussock (uçların 1/3'ü saman), 20-38 cm; birkaç ince salkım."""
    g = GC("gc_earth_grass_b", 4202, 4, 0.28, 0.4)
    tuft_blades(g, 54, 0.22, (0.2, 0.38), (0.022, 0.03), (0.4, 0.9), 1, (0.20, 0.30, 0.17),
                ((0.50, 0.64, 0.40), (0.56, 0.68, 0.42)), taper=0.7, out_k=0.45, dead=(0.35, (0.80, 0.76, 0.52)))
    rnd = g.rnd
    for i in range(4):
        a = rnd.uniform(0, 6.28); b0 = V((math.cos(a) * 0.05, math.sin(a) * 0.05, -0.02))
        top = b0 + V((math.cos(a) * 0.1, math.sin(a) * 0.1, rnd.uniform(0.42, 0.5)))
        stem(g, [b0, top], 0.004, (0.30, 0.38, 0.22), (0.70, 0.66, 0.44))
        spindle(g, top, (top - b0).normalized() + V((0, 0, -0.5)), 0.07, 0.01, (0.62, 0.56, 0.38), (0.82, 0.76, 0.54), g.w(top, 1.0))
    return g.finish(4.5)


def thistle_leaf(g, base, d, L, W, c_in, c_out, wd, lift=0.12):
    """dikenli loblu yaprak: orta damar 4 parça, her parçada iki yana sivri lob (8 üçgen)."""
    d = V(d).normalized(); s = d.cross(Z).normalized()
    mids = []
    for k in range(5):
        t = k / 4
        p = base + d * L * t + Z * (L * lift * math.sin(math.pi * t * 0.8))
        mids.append(g.mb.vert(p, wd(t), cn=Z, col=mix(c_in, c_out, t * 0.6)))
    for k in range(4):
        t = (k + 0.7) / 4
        pc = base + d * L * t + Z * (L * lift * math.sin(math.pi * t * 0.8))
        ww = W * math.sin(math.pi * min(0.95, t + 0.1)) * 0.6
        for sg in (-1, 1):
            q = pc + s * sg * ww + d * L * 0.05 - Z * 0.008
            lv = g.mb.vert(q, wd(t), cn=(Z + s * sg * 0.3).normalized(), col=c_out)
            f = (mids[k], lv, mids[k + 1]) if sg > 0 else (mids[k], mids[k + 1], lv)
            g.mb.face(f, [(0.5, k / 4), (0, t), (0.5, (k + 1) / 4)] if sg > 0 else [(0.5, k / 4), (0.5, (k + 1) / 4), (1, t)], 0)


def thistle_head(g, top, r, wd, rnd, purple=(0.72, 0.36, 0.72)):
    """devedikeni başı: pullu yeşil soğan (10 üçgen) + üstte yelpaze mor püskül (7 ince üçgen)."""
    g0 = (0.36, 0.46, 0.28); g1 = (0.56, 0.64, 0.40)
    bot = g.mb.vert(top - Z * r * 0.6, wd, cn=-Z, col=g0)
    ring = []; ring2 = []
    for k in range(5):
        a = k * 1.2566
        o = V((math.cos(a), math.sin(a), 0))
        ring.append(g.mb.vert(top + o * r, wd, cn=o, col=g1))
        ring2.append(g.mb.vert(top + o * r * 0.55 + Z * r * 0.7, wd, cn=(o + Z).normalized(), col=g0))
    for k in range(5):
        k1 = (k + 1) % 5
        g.mb.face((bot, ring[k1], ring[k]), [(0.5, 0.95), (1, 0.97), (0, 0.97)], 0)
        g.mb.face((ring[k], ring[k1], ring2[k1], ring2[k]), [(0, 0.97), (1, 0.97), (1, 1), (0, 1)], 0)
    c0 = top + Z * r * 0.6
    cp = mul(purple, 0.8)
    for k in range(7):
        a = k * 0.8976 + rnd.uniform(-0.2, 0.2)
        o = V((math.cos(a), math.sin(a), 0))
        e = c0 + o * r * 1.1 + Z * r * 1.3
        sd = V((-o.y, o.x, 0)) * r * 0.35
        g.mb.face((g.mb.vert(c0 - sd, wd, cn=(o + Z).normalized(), col=cp), g.mb.vert(c0 + sd, wd, cn=(o + Z).normalized(), col=cp),
                   g.mb.vert(e, wd, cn=(o + Z).normalized(), col=mul(purple, 1.15))), [(0, 1), (1, 1), (0.5, 1)], 0)


def gc_earth_thistle():
    """dağ devedikeni: yerde 7 gümüşi dikenli loblu yaprak rozeti + 3 sap (0,45-0,7 m) sap yaprakları, mor püsküllü başlar."""
    g = GC("gc_earth_thistle", 4303, centers=[(0.0, 0.0), (0.06, 0.04)], h=0.6)
    rnd = g.rnd
    c_in = (0.24, 0.34, 0.22); c_out = (0.52, 0.62, 0.46)
    for i in range(7):
        a = i * 0.8976 + rnd.uniform(-0.2, 0.2)
        d = V((math.cos(a), math.sin(a), 0))
        thistle_leaf(g, d * 0.02, d, rnd.uniform(0.2, 0.28), 0.12, c_in, c_out, lambda t: {"root": 1.0 - 0.15 * t, "w0": 0.15 * t})
    for j in range(3):
        a = rnd.uniform(0, 6.28); o = V((math.cos(a), math.sin(a), 0))
        H = rnd.uniform(0.45, 0.7)
        b0 = o * 0.02 - Z * 0.01
        top = b0 + o * 0.07 + Z * H
        stem(g, [b0, b0.lerp(top, 0.5) + V((0.01, 0, 0)), top], [0.009, 0.007, 0.006], (0.28, 0.38, 0.24), (0.46, 0.54, 0.36), sides=3)
        for k in range(2):
            p = b0.lerp(top, 0.35 + 0.25 * k)
            dl = V((math.cos(a + 2 + k * 2.5), math.sin(a + 2 + k * 2.5), 0))
            thistle_leaf(g, p, (dl + Z * 0.4).normalized(), 0.1, 0.06, c_in, c_out, lambda t, p=p: g.w(p, p.z / 0.7), lift=0.05)
        thistle_head(g, top, rnd.uniform(0.024, 0.032), g.w(top, 1.0), rnd)
    return g.finish(3.5)


LICHEN = ((0.76, 0.56, 0.30), (0.62, 0.66, 0.42), (0.78, 0.78, 0.70))


def lichen_fn(seed, k=0.55):
    def f(p, n, up, col):
        if up < 0.35:
            return col
        v = noise.noise(p * 9.0 + V((seed, 0, 3)))
        if v > 0.35 - k * 0.3:
            return mix(col, LICHEN[int(abs(noise.noise(p * 3 + V((seed, 1, 1)))) * 7) % 3], 0.7)
        return col
    return f


def gc_earth_lichen_crust():
    """likenli taş kabuğu: yarı gömülü yassı granit (0,6 m) + 2 küçük taş; üstte turuncu / sarı-yeşil / soluk liken lekeleri,
    yerde 3 liken kabuğu lekesi. Sabit."""
    g = GC("gc_earth_lichen_crust", 4404)
    cols = ((0.36, 0.36, 0.36), (0.52, 0.52, 0.50), (0.64, 0.64, 0.60))
    rock(g, V((0, 0, 0)), 0.32, 0.24, 0.12, 1.3, subdiv=2, cols=cols, colfn=lichen_fn(1.3), rough=0.25, sink=0.03)
    rock(g, V((0.36, -0.16, 0)), 0.1, 0.08, 0.06, 2.2, subdiv=0, cols=cols, colfn=lichen_fn(2.2), sink=0.01)
    rock(g, V((-0.3, 0.24, 0)), 0.08, 0.07, 0.04, 3.1, subdiv=0, cols=cols, colfn=lichen_fn(3.1), sink=0.01)
    rock(g, V((0.22, 0.24, 0)), 0.06, 0.05, 0.03, 4.4, subdiv=0, cols=cols, colfn=lichen_fn(4.4), sink=0.01)
    return finish_static(g)


def gc_earth_scree():
    """moloz çakıl öbeği: 13 köşeli taş (2-14 cm), granit grisi tonları, bazıları üst üste. Sabit."""
    g = GC("gc_earth_scree", 4505)
    rnd = g.rnd
    pts = disc_pts(rnd, 13, 0.42, 0.09)
    for i, p in enumerate(pts):
        s = rnd.uniform(0.03, 0.08) * (1.6 if i < 3 else 1.0)
        tn = rnd.uniform(0.82, 1.12)
        cols = (mul((0.34, 0.34, 0.33), tn), mul((0.50, 0.50, 0.48), tn), mul((0.66, 0.65, 0.62), tn))
        if i % 4 == 1:
            cols = tuple(mix(c_, (0.56, 0.48, 0.40), 0.3) for c_ in cols)
        rock(g, p, s * rnd.uniform(0.9, 1.3), s * rnd.uniform(0.7, 1.0), s * rnd.uniform(0.5, 0.8), i * 1.7, subdiv=0, cols=cols,
             rough=0.45, sink=0.008, nk=1.5, up_bias=0.2)
    return finish_static(g)


def gc_earth_edelweiss():
    """edelweiss öbeği: gri-yeşil keçemsi kısa yaprak tutamı + 7 beyaz yıldız çiçek (keçe bract, sarımsı göbek) + 3 mavi çan (centiyane)."""
    g = GC("gc_earth_edelweiss", 4606, 3, 0.2, 0.2)
    rnd = g.rnd
    tuft_blades(g, 22, 0.15, (0.06, 0.11), (0.02, 0.03), (0.6, 1.0), 1, (0.40, 0.46, 0.36),
                ((0.70, 0.76, 0.64), (0.66, 0.72, 0.60)), taper=0.4, out_k=0.6)
    for i in range(7):
        a = rnd.uniform(0, 6.28); r = 0.14 * math.sqrt(rnd.random())
        b0 = V((math.cos(a) * r, math.sin(a) * r, -0.01))
        top = b0 + V((math.cos(a) * 0.03, math.sin(a) * 0.03, rnd.uniform(0.1, 0.18)))
        stem(g, [b0, top], 0.004, (0.44, 0.50, 0.40), (0.66, 0.70, 0.60))
        petal_head(g, top, 8, 0.03 * rnd.uniform(0.85, 1.15), (0.97, 0.97, 0.94), (0.84, 0.86, 0.80), (0.92, 0.86, 0.52),
                   g.w(top, 1.0), rnd, cup=0.15, tilt=(V((top.x - b0.x, top.y - b0.y, 0)) * 3 + Z).normalized())
    for i in range(3):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.12, 0.2)
        b0 = V((math.cos(a) * r, math.sin(a) * r, -0.01))
        top = b0 + V((0, 0, rnd.uniform(0.07, 0.1)))
        stem(g, [b0, top], 0.004, (0.26, 0.40, 0.22), (0.36, 0.50, 0.28))
        petal_head(g, top, 5, 0.022, (0.30, 0.42, 0.96), (0.20, 0.30, 0.80), (0.86, 0.90, 1.0), g.w(top, 1.0), rnd, cup=1.1)
    return g.finish(3.0)


# ================================================================== YILDIRIM (kaya 0.73,0.71,0.66 soluk gri)
def gc_lightning_grass():
    """fırtına otu: tek yöne yatık, sert gri-yeşil kısa ot (20-38 cm), uçlar soluk; kaya yaylası rüzgârı."""
    g = GC("gc_lightning_grass", 5101, 4, 0.28, 0.35)
    lean = V((0.95, 0.3, 0)).normalized()
    tuft_blades(g, 46, 0.24, (0.2, 0.38), (0.03, 0.044), (0.5, 0.95), 1, (0.34, 0.42, 0.26),
                ((0.60, 0.68, 0.46), (0.66, 0.72, 0.50), (0.72, 0.74, 0.54)), lean=lean, taper=0.7, out_k=0.35,
                dead=(0.15, (0.80, 0.78, 0.62)))

    def pose(f, ph):
        out = {}
        for i, (b, _) in enumerate(g.bones):
            rx, _, rz = N.wind_rot(ph, 6.0, i * 1.3, 1, 2, 0.45)
            out[b] = (rx * 0.6 + math.radians(3), 0.0, rz)        # hep rüzgâr yönüne yatık titreşim
        return out
    return g.finish(pose=pose)


def gc_lightning_moss_cushion():
    """kaya yosun yastığı: soluk gri kaya parçası üstüne binmiş 3 sıkı sarı-yeşil yosun yastığı + kayanın dibinde ince yosun halkası. Sabit."""
    g = GC("gc_lightning_moss_cushion", 5202)
    rock(g, V((0.04, 0.0, 0)), 0.26, 0.2, 0.16, 5.5, subdiv=1, cols=((0.46, 0.45, 0.42), (0.62, 0.61, 0.57), (0.76, 0.75, 0.70)),
         rough=0.32, sink=0.03)
    mc = ((0.26, 0.32, 0.16), (0.42, 0.50, 0.24), (0.60, 0.66, 0.36))
    moss_lumps(g, V((0.0, -0.02, 0.08)), 0.2, 0.16, 0.1, 6, mc, 51)
    moss_lumps(g, V((-0.26, 0.12, 0.0)), 0.14, 0.12, 0.08, 4, mc, 52)
    moss_lumps(g, V((0.27, -0.14, 0.0)), 0.1, 0.09, 0.06, 2, mc, 53)
    return finish_static(g)


def gc_lightning_glass_shards():
    """yıldırım camı (fulgurit) kümesi: erimiş koyu kum tabanından açılı fırlayan 13 soluk camgöbeği cam kıymık (2-22 cm),
    malzeme hafif ışıyan (emission 0.35). Sabit."""
    g = GC("gc_lightning_glass_shards", 5303)
    rnd = g.rnd
    rock(g, V((0, 0, 0)), 0.2, 0.17, 0.05, 7.7, subdiv=1, cols=((0.30, 0.32, 0.34), (0.42, 0.44, 0.46), (0.56, 0.60, 0.62)),
         rough=0.4, sink=0.02)
    lo = (0.40, 0.62, 0.70); hi = (0.86, 0.98, 1.0)
    for i in range(13):
        a = rnd.uniform(0, 6.28); r = 0.14 * math.sqrt(rnd.random())
        b = V((math.cos(a) * r, math.sin(a) * r, 0.02))
        d = (V((math.cos(a), math.sin(a), 0)) * rnd.uniform(0.3, 0.9) + Z).normalized()
        L = rnd.uniform(0.06, 0.22) * (1.2 - r / 0.14 * 0.5)
        spike(g, b, d, L, L * rnd.uniform(0.12, 0.2), lo, hi, sides=3 if i % 3 else 4, mid=0.6, mid_r=0.9)
    for i in range(4):          # dağınık küçük kıymık
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.25, 0.38)
        b = V((math.cos(a) * r, math.sin(a) * r, 0.0))
        spike(g, b, (V((math.cos(a + 1), math.sin(a + 1), 0)) + Z * 0.4).normalized(), 0.05, 0.01, lo, hi)
    set_mat(g, rough=0.25, spec=0.5, emit=(0.55, 0.88, 1.0), emit_k=0.35)
    return finish_static(g)


# ================================================================== SU / KIRI (bataklık çamuru 0.26,0.26,0.18; kumsal 0.82,0.78,0.69)
def gc_water_marsh_grass_a():
    """bataklık sazı (ayakotu): sık, koyu zeytin-yeşil, kavisli uzun yaprak 0,6-1 m; ıslak dip neredeyse siyah."""
    g = GC("gc_water_marsh_grass_a", 6101, 5, 0.36, 0.9)
    tuft_blades(g, 48, 0.28, (0.6, 1.0), (0.03, 0.045), (0.3, 0.75), 2, (0.10, 0.16, 0.07),
                ((0.42, 0.56, 0.24), (0.48, 0.60, 0.26), (0.38, 0.52, 0.24)), taper=0.7, out_k=0.5, dead=(0.1, (0.62, 0.58, 0.34)))
    return g.finish(4.5)


def gc_water_marsh_grass_b():
    """hasır otu (Juncus) + geniş saz karışık tutam: 34 ince dik yuvarlak sap (0,5-0,8 m, yandan kahve çiçek salkımı) + 12 geniş yaprak."""
    g = GC("gc_water_marsh_grass_b", 6202, 4, 0.3, 0.75)
    rnd = g.rnd
    tuft_blades(g, 34, 0.16, (0.5, 0.8), (0.014, 0.02), (0.02, 0.15), 1, (0.14, 0.22, 0.10),
                ((0.40, 0.54, 0.26), (0.46, 0.58, 0.28)), taper=0.85, out_k=0.3)
    tuft_blades(g, 12, 0.2, (0.3, 0.5), (0.04, 0.055), (0.7, 1.1), 2, (0.14, 0.22, 0.10),
                ((0.50, 0.62, 0.28), (0.62, 0.62, 0.32)), taper=0.6, out_k=0.6)
    for i in range(6):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.02, 0.1)
        p = V((math.cos(a) * r, math.sin(a) * r, rnd.uniform(0.45, 0.6)))
        spindle(g, p, V((math.cos(a), math.sin(a), 0.3)), 0.05, 0.016, (0.36, 0.26, 0.16), (0.56, 0.42, 0.24), g.w(p, 0.8))
    return g.finish(4.0)


def gc_water_mangrove_seedlings():
    """mangrov fidanları: 4 fidan; her biri gövdeden kemer gibi çamura inen 4 ayak kökü, ince gövde (0,3-0,55 m),
    parlak koyu yeşil oval yapraklar (uçta rozet). Yapraklar salınır, kökler sabit."""
    g = GC("gc_water_mangrove_seedlings", 6303, centers=[(0.0, 0.0), (0.3, 0.12), (-0.24, 0.22), (0.08, -0.3)], h=0.5)
    rnd = g.rnd
    rt_lo = (0.26, 0.20, 0.14); rt_hi = (0.46, 0.38, 0.28)
    for bi, (cx, cy) in enumerate([(0.0, 0.0), (0.3, 0.12), (-0.24, 0.22), (0.08, -0.3)]):
        c = V((cx, cy, 0)); bn = "w%d" % bi
        H = (0.55, 0.38, 0.45, 0.3)[bi]
        knee = c + V((0, 0, 0.14 + 0.04 * (bi % 2)))
        s0 = len(g.mb.f)
        for k in range(4):
            a = k * 1.5708 + rnd.uniform(-0.4, 0.4) + bi
            o = V((math.cos(a), math.sin(a), 0))
            foot = c + o * rnd.uniform(0.11, 0.16) - Z * 0.03
            arch = knee.lerp(foot, 0.5) + o * 0.05 + Z * 0.05
            stem(g, [knee, arch, foot], [0.009, 0.008, 0.006], rt_hi, rt_lo, sides=3, wfn=lambda p, t: dict(ROOT))
        zero_uv(g, s0)
        top = knee + V((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), H - 0.14))
        stem(g, [knee, knee.lerp(top, 0.5), top], [0.012, 0.009, 0.006], rt_hi, (0.40, 0.44, 0.24), sides=3,
             wfn=lambda p, t, knee=knee, top=top, bn=bn: {bn: max(0.0, (p.z - knee.z) / (top.z - knee.z)) ** 1.4,
                                                          "root": 1 - max(0.0, (p.z - knee.z) / (top.z - knee.z)) ** 1.4})
        wl = {bn: 1.0}
        for k in range(6):
            a = k * 1.05 + rnd.uniform(-0.2, 0.2)
            d = (V((math.cos(a), math.sin(a), 0)) + Z * (0.9 if k % 2 else 0.4)).normalized()
            L = rnd.uniform(0.13, 0.18)
            p = top - Z * (0.02 * (k % 2))
            leaf2(g, p, d, L, L * 0.45, (0.12, 0.24, 0.09), (0.28, 0.46, 0.18), wl, droop=0.2, fold=0.25)
    names = ["w%d" % i for i in range(4)]
    return g.finish(pose=lambda f, p: {b: N.wind_rot(p, 4.0, i * 1.3, 1, 2, 0.35) for i, b in enumerate(names)})


def gc_water_swamp_reeds():
    """bataklık kamışı: 44 ince dümdüz sap (1-1,5 m), gri-yeşil, bazılarının ucu kuru kahve; 5'inde küçük kahve püskül."""
    g = GC("gc_water_swamp_reeds", 6404, 5, 0.34, 1.4)
    rnd = g.rnd
    tuft_blades(g, 44, 0.24, (1.0, 1.5), (0.02, 0.026), (0.03, 0.2), 2, (0.14, 0.20, 0.12),
                ((0.50, 0.58, 0.38), (0.56, 0.62, 0.42), (0.46, 0.56, 0.36)), taper=0.85, out_k=0.3,
                dead=(0.2, (0.58, 0.46, 0.30)), z=-0.04)
    for i in range(5):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.0, 0.15)
        b0 = V((math.cos(a) * r, math.sin(a) * r, -0.04))
        top = b0 + V((math.cos(a) * 0.05, math.sin(a) * 0.05, rnd.uniform(1.35, 1.6)))
        stem(g, [b0, top], 0.006, (0.24, 0.30, 0.16), (0.50, 0.52, 0.32))
        spindle(g, top - V((0, 0, 0.01)), V((math.cos(a), math.sin(a), -1.2)), 0.09, 0.02, (0.34, 0.24, 0.14), (0.52, 0.38, 0.22),
                g.w(top, 1.0))
    return g.finish(3.5)


def gc_water_wet_fern():
    """sisli bataklık eğreltisi: serin mavimsi koyu yeşil, sarkık (sisten ağırlaşmış) 7 yaprak, 0,5-0,75 m."""
    return GF.fern("gc_water_wet_fern", 6505, 7, (0.5, 0.75), (0.15, 0.35), 10, 0.1, spread=1.1,
                   cols=((0.08, 0.18, 0.12), (0.18, 0.36, 0.24), (0.34, 0.56, 0.40)))


def gc_water_beach_grass():
    """kumsal otu (marram): ince kıvrık sarımsı-yeşil yapraklar 0,4-0,75 m, uçlar saman; 3 ince başak. Kum üstü."""
    g = GC("gc_water_beach_grass", 6606, 5, 0.32, 0.7)
    rnd = g.rnd
    tuft_blades(g, 44, 0.22, (0.4, 0.75), (0.02, 0.028), (0.5, 1.0), 2, (0.40, 0.46, 0.26),
                ((0.72, 0.76, 0.46), (0.80, 0.80, 0.52), (0.66, 0.72, 0.42)), taper=0.85, out_k=0.45,
                dead=(0.25, (0.90, 0.84, 0.60)))
    for i in range(3):
        a = rnd.uniform(0, 6.28); b0 = V((math.cos(a) * 0.05, math.sin(a) * 0.05, -0.02))
        top = b0 + V((math.cos(a) * 0.12, math.sin(a) * 0.12, rnd.uniform(0.75, 0.9)))
        stem(g, [b0, b0.lerp(top, 0.5), top], 0.005, (0.46, 0.50, 0.30), (0.76, 0.72, 0.48))
        spindle(g, top - (top - b0).normalized() * 0.16, (top - b0), 0.2, 0.012, (0.74, 0.68, 0.46), (0.90, 0.84, 0.62), g.w(top, 1.0))
    return g.finish(5.0)


# ================================================================== YAĞMUR (ıslak beton 0.34,0.35,0.38; kara kum 0.17)
def gc_rain_wet_weed():
    """ıslak kara ot: koyu, neredeyse siyah-yeşil geniş mızrak yapraklar yana devrilmiş + ince koyu otlar; ıslak parlak malzeme."""
    g = GC("gc_rain_wet_weed", 7101, 4, 0.3, 0.4)
    rnd = g.rnd
    lo = (0.04, 0.07, 0.05)
    tuft_blades(g, 24, 0.2, (0.2, 0.38), (0.018, 0.026), (0.3, 0.7), 1, lo, ((0.16, 0.24, 0.16), (0.20, 0.28, 0.18)), taper=0.75)
    for i in range(14):
        a = i * 2.39996 + rnd.uniform(-0.2, 0.2)
        d = V((math.cos(a), math.sin(a), 0))
        blade(g, d * 0.02 - Z * 0.02, d, rnd.uniform(0.22, 0.36), rnd.uniform(0.07, 0.1), rnd.uniform(0.9, 1.4), lo,
              mul((0.20, 0.30, 0.20), rnd.uniform(0.85, 1.1)), segs=2, taper=0.75, out_k=0.8)
    set_mat(g, rough=0.32, spec=0.55)
    return g.finish(3.5)


def gc_rain_algae_mat():
    """su birikintisi yosun halısı: düzensiz koyu parlak birikinti + üstünde 5 yeşil yosun lekesi (kenarı kahve) + 26 su mercimeği. Sabit."""
    g = GC("gc_rain_algae_mat", 7202)
    rnd = g.rnd
    fan_patch(g, V((0, 0, 0)), 0.5, 20, (0.12, 0.14, 0.16), (0.30, 0.31, 0.34), z=0.003, seed=1.1, jag=0.4)
    for i, c in enumerate(disc_pts(rnd, 6, 0.24, 0.1)):     # örtüşen tek yosun örtüsü: göbek koyu yeşil, kenar suya karışır
        fan_patch(g, c, rnd.uniform(0.12, 0.18), 12, mul((0.24, 0.32, 0.12), rnd.uniform(0.9, 1.1)), (0.16, 0.20, 0.12),
                  z=0.006 + 0.001 * i, seed=i * 3.7, jag=0.8)
    for i in range(26):
        a = rnd.uniform(0, 6.28); r = 0.4 * math.sqrt(rnd.random())
        c = V((math.cos(a) * r, math.sin(a) * r, 0.009)); rr = rnd.uniform(0.008, 0.014); rot = rnd.uniform(0, 6.28)
        q = [g.mb.vert(c + V((math.cos(rot + k * 2.094) * rr, math.sin(rot + k * 2.094) * rr, 0)), {}, cn=Z,
                       col=mul((0.40, 0.54, 0.18), rnd.uniform(0.9, 1.1))) for k in range(3)]
        g.mb.face(q, [(0, 0), (1, 0), (0.5, 0)], 0)
    set_mat(g, rough=0.18, spec=0.6)
    return finish_static(g)


def rust_fn(seed):
    def f(q, c):
        v = noise.noise(q * 6.0 + V((seed, 0, 0)))
        if v > 0.2:
            return mix(c, (0.62, 0.32, 0.14), 0.7)
        if v < -0.3:
            return mix(c, (0.20, 0.18, 0.17), 0.6)
        return c
    return f


def gc_rain_scrap():
    """paslı hurda kümesi: bükük sac levha, oluklu sac parçası, yarım boru, 3 altıgen somun, ince demir çubuk. Sabit."""
    g = GC("gc_rain_scrap", 7303)
    rnd = g.rnd
    # bükük sac (yere yaslı, bir ucu kalkık)
    slab(g, [V((-0.35, -0.1, 0.01)), V((-0.12, -0.08, 0.02)), V((0.05, -0.05, 0.08)), V((0.15, -0.02, 0.2))], V((0, 0.32, 0)), 0.008,
         (0.44, 0.30, 0.22), (0.52, 0.40, 0.32), colfn=rust_fn(1))
    # oluklu sac
    pts = [V((0.1 + 0.05 * k, 0.22, 0.012 + 0.018 * (k % 2))) for k in range(7)]
    slab(g, pts, V((-0.12, 0.3, 0.0)), 0.006, (0.42, 0.44, 0.46), (0.36, 0.38, 0.40), colfn=rust_fn(2))
    # yarım gömülü boru
    a = 0.6; d = V((math.cos(a), math.sin(a), 0)); c = V((-0.12, 0.28, 0.035))
    rings = []
    for e in (c - d * 0.2, c + d * 0.2):
        a1, a2 = N._frame(d)
        ring = []
        for k in range(6):
            ang = 2 * math.pi * k / 6
            o = a1 * math.cos(ang) + a2 * math.sin(ang)
            q = e + o * 0.05
            q.z = max(q.z, -0.01)
            ring.append(g.mb.vert(q, {}, cn=o, col=rust_fn(3)(q, (0.36, 0.30, 0.26))))
        rings.append(ring)
    for k in range(6):
        g.mb.face((rings[0][k], rings[0][(k + 1) % 6], rings[1][(k + 1) % 6], rings[1][k]), [(0, 0)] * 4, 0)
    # demir çubuk
    stem(g, [V((-0.4, 0.05, 0.008)), V((-0.1, -0.3, 0.01)), V((0.05, -0.38, 0.03))], 0.008, (0.40, 0.24, 0.14), (0.52, 0.30, 0.16),
         sides=4, wfn=lambda p, t: {})
    # somunlar
    for i in range(3):
        cc = V((rnd.uniform(-0.3, 0.35), rnd.uniform(-0.4, -0.2), 0.0))
        top = []; bot = []
        for k in range(6):
            ang = k * 1.0472 + i
            o = V((math.cos(ang), math.sin(ang), 0))
            top.append(g.mb.vert(cc + o * 0.025 + Z * 0.016, {}, cn=(o + Z).normalized(), col=(0.50, 0.32, 0.18)))
            bot.append(g.mb.vert(cc + o * 0.025, {}, cn=o, col=(0.34, 0.24, 0.18)))
        ct = g.mb.vert(cc + Z * 0.016, {}, cn=Z, col=(0.18, 0.14, 0.12))
        for k in range(6):
            k1 = (k + 1) % 6
            g.mb.face((bot[k], bot[k1], top[k1], top[k]), [(0, 0)] * 4, 0)
            g.mb.face((top[k], top[k1], ct), [(0, 0)] * 3, 0)
    set_mat(g, rough=0.55, spec=0.4)
    return finish_static(g)


def gc_rain_dead_grass():
    """ölü ot: yağmurla yatmış gri-kahve ot öbeği, yaprakların çoğu yana devrik (bükük), birkaç dik kuru sap."""
    g = GC("gc_rain_dead_grass", 7404, 4, 0.3, 0.35)
    rnd = g.rnd
    tuft_blades(g, 44, 0.26, (0.2, 0.4), (0.026, 0.038), (0.7, 1.3), 1, (0.22, 0.21, 0.16),
                ((0.54, 0.50, 0.40), (0.60, 0.54, 0.42), (0.46, 0.46, 0.38)), taper=0.65, out_k=0.4)
    for i in range(5):
        a = rnd.uniform(0, 6.28); b0 = V((math.cos(a) * 0.04, math.sin(a) * 0.04, -0.02))
        top = b0 + V((math.cos(a) * 0.08, math.sin(a) * 0.08, rnd.uniform(0.38, 0.48)))
        stem(g, [b0, top], 0.004, (0.30, 0.28, 0.22), (0.58, 0.54, 0.44))
        spindle(g, top, (top - b0).normalized() + V((0, 0, -0.9)), 0.06, 0.01, (0.40, 0.36, 0.28), (0.56, 0.50, 0.40), g.w(top, 1.0))
    return g.finish(3.0)


# ================================================================== ÇİMEN ÜLKESİ (uzun ot tabanı 0.58,0.63,0.27; kuru 0.68,0.61,0.37)
def head_high(name, seed, lean, tips, n, heads, hc, R=0.55):
    """insan boyu ot (1,8-2,2 m): 3 parçalı geniş eğri yaprak + başaklı saplar 2,1-2,4 m; ayaktaki insanı saklar."""
    g = GC(name, seed, 5, R + 0.1, 2.0)
    rnd = g.rnd
    lo = (0.18, 0.30, 0.10)
    for i in range(n):
        a = rnd.uniform(0, 6.28); r = R * math.sqrt(rnd.random())
        base = V((math.cos(a) * r, math.sin(a) * r, -0.03))
        d = (V((math.cos(a), math.sin(a), 0)) * 0.5 + V((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), 0))).normalized()
        if lean is not None:
            d = (d * 0.45 + lean).normalized()
        h = rnd.uniform(1.8, 2.2) * (1 - 0.18 * r / R)
        bd = rnd.uniform(0.1, 0.3) if lean is None else rnd.uniform(0.22, 0.42)
        if rnd.random() < 0.22:
            h *= rnd.uniform(0.45, 0.65); bd = rnd.uniform(0.7, 1.1)
        tn = rnd.uniform(0.88, 1.06)
        blade(g, base, d, h, rnd.uniform(0.055, 0.075), bd, mul(lo, tn), mul(rnd.choice(tips), tn), segs=2, taper=0.55, out_k=0.6)
    for i in range(heads):
        a = rnd.uniform(0, 6.28); r = R * 0.6 * math.sqrt(rnd.random())
        base = V((math.cos(a) * r, math.sin(a) * r, -0.03))
        hh = rnd.uniform(2.1, 2.4)
        off = V((math.cos(a), math.sin(a), 0)) * 0.15 + ((lean or V((0, 0, 0))) * hh * 0.15)
        top = base + off + V((0, 0, hh))
        mid = base.lerp(top, 0.5) - off * 0.3
        stem(g, [base, mid, top], [0.008, 0.007, 0.005], lo, (0.62, 0.64, 0.30))
        spindle(g, top - (top - mid).normalized() * 0.2, (top - mid), 0.26, 0.022, mul(hc, 0.85), mul(hc, 1.1), g.w(top, 1.0))
    return g.finish(4.0)


def gc_grass_headhigh_a():
    return head_high("gc_grass_headhigh_a", 8101, None, ((0.56, 0.72, 0.26), (0.62, 0.76, 0.30), (0.52, 0.70, 0.28)), 54, 6,
                     (0.70, 0.70, 0.38))


def gc_grass_headhigh_b():
    return head_high("gc_grass_headhigh_b", 8202, V((0.85, 0.35, 0)).normalized(),
                     ((0.78, 0.76, 0.38), (0.70, 0.72, 0.32), (0.84, 0.78, 0.44)), 52, 7, (0.84, 0.74, 0.46), R=0.5)


def gc_grass_seedhead():
    """susuki (gümüş ot): 0,6 m yaprak öbeği + 7 sap 0,9-1,2 m, uçta 6 telli sarkık gümüşi-pembe tüylü salkım."""
    g = GC("gc_grass_seedhead", 8303, 4, 0.3, 1.0)
    rnd = g.rnd
    tuft_blades(g, 28, 0.2, (0.4, 0.65), (0.028, 0.04), (0.5, 1.0), 1, (0.20, 0.32, 0.12),
                ((0.58, 0.72, 0.30), (0.66, 0.74, 0.34)), taper=0.7, out_k=0.5)
    for j in range(7):
        a = rnd.uniform(0, 6.28); b0 = V((math.cos(a) * 0.05, math.sin(a) * 0.05, -0.02))
        o = V((math.cos(a), math.sin(a), 0))
        H = rnd.uniform(0.9, 1.2)
        top = b0 + o * 0.2 + Z * H
        stem(g, [b0, b0 + o * 0.04 + Z * H * 0.5, top], [0.006, 0.005, 0.003], (0.30, 0.38, 0.18), (0.66, 0.62, 0.44))
        wd = g.w(top, 1.0)
        for k in range(8):           # dar, uzun, birbirine yakın sarkık teller -> tek yumuşak tüy salkımı
            ang = a + (k - 3.5) * 0.16
            dk = V((math.cos(ang), math.sin(ang), 0))
            L = rnd.uniform(0.2, 0.28)
            p0 = top - Z * 0.02 * k
            e = p0 + dk * L * 0.5 - Z * L * (0.5 + 0.08 * (k % 3))
            m = p0.lerp(e, 0.5) + Z * L * 0.12 + dk * L * 0.08
            sd = dk.cross(Z).normalized() * 0.009
            c0 = (0.66, 0.58, 0.48); c1 = (0.90, 0.86, 0.78)
            v0 = g.mb.vert(p0 - sd * 0.4, wd, cn=Z, col=c0); v1 = g.mb.vert(p0 + sd * 0.4, wd, cn=Z, col=c0)
            m0 = g.mb.vert(m - sd, wd, cn=Z, col=mix(c0, c1, 0.6)); m1 = g.mb.vert(m + sd, wd, cn=Z, col=mix(c0, c1, 0.6))
            tv = g.mb.vert(e, wd, cn=Z, col=c1)
            g.mb.face((v0, v1, m1, m0), [(0, 0.9), (1, 0.9), (1, 0.95), (0, 0.95)], 0)
            g.mb.face((m0, m1, tv), [(0, 0.95), (1, 0.95), (0.5, 1)], 0)
    return g.finish(4.5)


# ================================================================== ŞELALE / SICAK SU (ıslak yosun kaya 0.33,0.40,0.31; momiji 0.62,0.32,0.13;
#                                                                     kükürt 0.78,0.71,0.49; traverten 0.81,0.85,0.77)
def gc_falls_drip_moss():
    """damlayan yosun yastığı: ıslak kaya üstünde doygun yeşil kabarık yosun, kenarlardan aşağı sarkan 22 yosun saçağı. Sabit."""
    g = GC("gc_falls_drip_moss", 9101)
    rnd = g.rnd
    rock(g, V((0, 0, 0)), 0.22, 0.17, 0.14, 9.1, subdiv=0, cols=((0.18, 0.20, 0.18), (0.30, 0.32, 0.30), (0.40, 0.42, 0.38)),
         rough=0.3, sink=0.03)
    mc = ((0.10, 0.20, 0.07), (0.20, 0.36, 0.11), (0.36, 0.54, 0.18))
    moss_lumps(g, V((0, 0, 0.06)), 0.3, 0.24, 0.14, 7, mc, 91, big=1)
    moss_lumps(g, V((0.28, 0.2, 0)), 0.12, 0.1, 0.06, 2, mc, 92)
    for k in range(22):          # saçak: kenardan dışa-aşağı sarkan sivri şerit
        a = 2 * math.pi * k / 22 + rnd.uniform(-0.1, 0.1)
        o = V((math.cos(a), math.sin(a), 0))
        p = V((o.x * 0.3, o.y * 0.24, 0.05 + rnd.uniform(-0.01, 0.02)))
        L = rnd.uniform(0.06, 0.12)
        sd = V((-o.y, o.x, 0)) * rnd.uniform(0.012, 0.02)
        e = p + o * 0.04 - Z * L
        nr = (o + Z * 0.3).normalized()
        g.mb.face((g.mb.vert(p - sd, {}, cn=nr, col=(0.18, 0.32, 0.10)), g.mb.vert(p + sd, {}, cn=nr, col=(0.18, 0.32, 0.10)),
                   g.mb.vert(e, {}, cn=nr, col=(0.30, 0.44, 0.16))), [(0, 0)] * 3, 0)
    set_mat(g, rough=0.45, spec=0.4)
    return finish_static(g)


def gc_falls_fern_large():
    """serpinti ormanı dev eğreltisi: 1,1-1,4 m, 7 geniş yay yaprak, doygun ıslak yeşil."""
    return GF.fern("gc_falls_fern_large", 9202, 6, (1.1, 1.4), (0.35, 0.6), 12, 0.15, spread=1.05, fiddle=0,
                   cols=((0.09, 0.20, 0.07), (0.18, 0.38, 0.13), (0.34, 0.56, 0.22)))


def momiji(g, c, R, rot, col, tilt, curl):
    """momiji (Japon akçaağacı) yaprağı: 7 sivri lob, derin oyuk (14 üçgen); lob uçları hafif kalkık."""
    lob = (1.0, 0.92, 0.92, 0.7, 0.7, 0.45, 0.45)
    angs = (0.0, 0.8, -0.8, 1.55, -1.55, 2.2, -2.2)
    order = sorted(range(7), key=lambda i: angs[i])
    cv = g.mb.vert(c + V((0, 0, 0.003)), {}, cn=Z, col=mul(col, 0.8))

    def P(ang, rr, dz):
        p = V((math.cos(rot + ang) * rr, math.sin(rot + ang) * rr, 0))
        return c + p + V((0, 0, dz + p.x * tilt[0] + p.y * tilt[1]))
    prev_notch = None
    notches = []
    for j in range(len(order) - 1):
        a0 = angs[order[j]]; a1 = angs[order[j + 1]]
        notches.append(g.mb.vert(P((a0 + a1) / 2, R * 0.3, 0.004), {}, cn=Z, col=mul(col, 0.9)))
    back = g.mb.vert(P(math.pi, R * 0.22, 0.002), {}, cn=Z, col=mul(col, 0.85))
    ns = [back] + notches + [back]
    for j, i in enumerate(order):
        tv = g.mb.vert(P(angs[i], R * lob[i], 0.004 + curl * lob[i]), {}, cn=Z, col=mul(col, 1.08))
        g.mb.face((cv, ns[j], tv), [(0, 0)] * 3, 0)
        g.mb.face((cv, tv, ns[j + 1]), [(0, 0)] * 3, 0)


MOMIJI = ((0.80, 0.14, 0.08), (0.88, 0.24, 0.10), (0.92, 0.42, 0.12), (0.72, 0.10, 0.10), (0.94, 0.62, 0.18))


def gc_hot_momiji_carpet():
    """momiji yaprak halısı: 0,8 m yamada üst üste 24 kızıl-turuncu 7 loblu düşmüş akçaağaç yaprağı + 3 sarımsı. Sabit."""
    g = GC("gc_hot_momiji_carpet", 9303)
    rnd = g.rnd
    for i in range(27):
        a = rnd.uniform(0, 6.28); r = 0.36 * math.sqrt(rnd.random()) ** 1.2
        c = V((math.cos(a) * r, math.sin(a) * r, 0.004 + 0.02 * (1 - r / 0.36) * rnd.random()))
        col = MOMIJI[4] if i >= 24 else rnd.choice(MOMIJI[:4])
        momiji(g, c, rnd.uniform(0.055, 0.075), rnd.uniform(0, 6.28), mul(col, rnd.uniform(0.9, 1.08)),
               (rnd.uniform(-0.25, 0.25), rnd.uniform(-0.25, 0.25)), rnd.uniform(0.0, 0.012))
    return finish_static(g)


def gc_hot_sulphur_bits():
    """kükürt kabuğu: 3 soluk traverten taşı üstüne / dibine sarı kristal kümeleri (18 sivri kristal) + yerde 3 sarı-turuncu kabuk lekesi. Sabit."""
    g = GC("gc_hot_sulphur_bits", 9404)
    rnd = g.rnd
    tc = ((0.50, 0.49, 0.44), (0.66, 0.65, 0.58), (0.78, 0.77, 0.70))

    def stain(p, n, up, col):
        v = noise.noise(p * 8 + V((4, 4, 4)))
        return mix(col, (0.86, 0.76, 0.34), 0.55) if v > 0.25 else col
    stones = [(V((0, 0, 0)), 0.16), (V((0.25, 0.15, 0)), 0.09), (V((-0.22, 0.2, 0)), 0.07)]
    for i, (c, r) in enumerate(stones):
        rock(g, c, r, r * 0.8, r * 0.55, 20 + i, subdiv=1 if i == 0 else 0, cols=tc, colfn=stain, rough=0.35, sink=0.015)
    for i, (c, R) in enumerate(((V((0.1, -0.22, 0)), 0.14), (V((-0.25, -0.08, 0)), 0.1), (V((0.32, -0.05, 0)), 0.08))):
        fan_patch(g, c, R * 0.8, 12, (0.86, 0.76, 0.30), (0.76, 0.66, 0.36), z=0.004, seed=i * 1.9, jag=0.7)
    for i in range(18):
        c, r = stones[i % 3] if i < 9 else (V((0.1, -0.22, 0)), 0.1)
        a = rnd.uniform(0, 6.28)
        b = c + V((math.cos(a) * r * 0.7, math.sin(a) * r * 0.6, r * 0.25 if i < 9 else 0.0))
        d = (V((math.cos(a), math.sin(a), 0)) * 0.6 + Z).normalized()
        spike(g, b, d, rnd.uniform(0.025, 0.05), 0.01, (0.80, 0.64, 0.18), (0.96, 0.88, 0.40), sides=3)
    return finish_static(g)


def gc_hot_steam_rocks():
    """buhar deliği taşları: koyu bazalt taş halkası, ortada çökük koyu delik, delik ağzında beyaz-sarı mineral lekesi
    (buharın kendisi oyunda atmosfer efekti). Sabit."""
    g = GC("gc_hot_steam_rocks", 9505)
    rnd = g.rnd
    bc = ((0.16, 0.15, 0.15), (0.28, 0.27, 0.26), (0.42, 0.40, 0.38))

    def min_fn(p, n, up, col):
        d = V((p.x, p.y, 0)).length
        if d < 0.3 and n.dot(V((-p.x, -p.y, 0)).normalized() if d > 0.01 else Z) > -0.1:
            return mix(col, (0.92, 0.88, 0.62), 0.6 * (1 - d / 0.3) + 0.2)
        return col
    for i in range(6):
        a = i * 1.047 + rnd.uniform(-0.2, 0.2)
        r = rnd.uniform(0.2, 0.26)
        c = V((math.cos(a) * r, math.sin(a) * r, 0))
        s = rnd.uniform(0.08, 0.14) * (1.4 if i in (0, 3) else 1.0)
        rock(g, c, s, s * 0.85, s * 0.8, 50 + i, subdiv=1 if i in (0, 3) else 0, cols=bc, colfn=min_fn, rough=0.35, sink=0.02)
    # delik: dış mineral halkası + içe çöken koyu huni
    n = 10
    outer = []; inner = []
    for k in range(n):
        a = 2 * math.pi * k / n
        rr = 0.17 * (1 + 0.2 * noise.noise(V((math.cos(a) * 2, math.sin(a) * 2, 1.3))))
        outer.append(g.mb.vert(V((math.cos(a) * rr, math.sin(a) * rr, 0.006)), {}, cn=Z, col=(0.86, 0.82, 0.58)))
        inner.append(g.mb.vert(V((math.cos(a) * rr * 0.45, math.sin(a) * rr * 0.45, -0.01)), {}, cn=Z, col=(0.30, 0.28, 0.24)))
    cv = g.mb.vert(V((0, 0, -0.05)), {}, cn=Z, col=(0.06, 0.05, 0.05))
    for k in range(n):
        k1 = (k + 1) % n
        g.mb.face((outer[k], outer[k1], inner[k1], inner[k]), [(0, 0)] * 4, 0)
        g.mb.face((inner[k], inner[k1], cv), [(0, 0)] * 3, 0)
    return finish_static(g)


# ================================================================== DON (kar 0.89,0.92,0.97; tundra 0.49,0.44,0.31)
SNOW = ((0.66, 0.74, 0.88), (0.86, 0.90, 0.97), (0.98, 0.99, 1.0))


def gc_frost_snow_grass():
    """karlı ot tutamı: kar tümseğinden fırlayan soluk saman-yeşil ot; uçlar kırağı beyazı. Ot salınır, kar sabit."""
    g = GC("gc_frost_snow_grass", 10101, 4, 0.26, 0.4)
    s0 = len(g.mb.f)
    rock(g, V((0, 0, 0)), 0.24, 0.2, 0.1, 1.7, subdiv=1, cols=SNOW, wd=dict(ROOT), rough=0.25, sink=0.02, up_bias=0.8)
    zero_uv(g, s0)
    tuft_blades(g, 36, 0.16, (0.22, 0.42), (0.024, 0.034), (0.3, 0.8), 1, (0.40, 0.42, 0.28),
                ((0.88, 0.90, 0.86), (0.80, 0.80, 0.62), (0.74, 0.76, 0.56)), taper=0.7, out_k=0.4, z=0.04)
    return g.finish(3.5)


def gc_frost_shrub():
    """donmuş cüce huş çalısı: 6 kızıl-kahve çıplak dal (0,4-0,6 m) + çatal dallar, uçları kırağı beyazı, çatallarda kar topakları,
    dibinde kar tümseği. Sabit (donmuş)."""
    g = GC("gc_frost_shrub", 10202)
    rnd = g.rnd
    rock(g, V((0, 0, 0)), 0.24, 0.22, 0.09, 2.3, subdiv=1, cols=SNOW, rough=0.25, sink=0.02)
    lo = (0.26, 0.14, 0.11); hi = (0.46, 0.30, 0.26); frost = (0.86, 0.90, 0.96)
    for i in range(6):
        a = 2 * math.pi * i / 6 + rnd.uniform(-0.3, 0.3)
        o = V((math.cos(a), math.sin(a), 0))
        b0 = o * 0.03
        H = rnd.uniform(0.4, 0.6)
        e = b0 + o * rnd.uniform(0.18, 0.28) + Z * H
        m = b0.lerp(e, 0.45) - o * 0.04
        stem(g, [b0, m, e], [0.013, 0.009, 0.004], lo, mix(hi, frost, 0.6), sides=3, wfn=lambda p, t: {})
        for k in range(2):
            s = m.lerp(e, 0.2 + 0.4 * k)
            ba = a + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.1)
            te = s + V((math.cos(ba), math.sin(ba), 0)) * rnd.uniform(0.1, 0.16) + Z * rnd.uniform(0.06, 0.12)
            stem(g, [s, te], [0.006, 0.002], hi, frost, sides=3, wfn=lambda p, t: {})
        if i % 2 == 0:
            rock(g, m + Z * 0.012, 0.03, 0.025, 0.018, i * 1.1, subdiv=0, cols=SNOW, rough=0.3, sink=0.0, under=0.5)
    return finish_static(g)


def gc_frost_snow_clumps():
    """kar topakları: 3 yumuşak kar tümseği (rüzgâr yalağı) + 2 küçük topak; gölge tarafı mavi. Sabit."""
    g = GC("gc_frost_snow_clumps", 10303)
    for c, rx, ry, h, s, sd in ((V((0, 0, 0)), 0.36, 0.26, 0.16, 1.0, 1), (V((0.34, 0.18, 0)), 0.2, 0.16, 0.1, 2.0, 1),
                                (V((-0.32, 0.12, 0)), 0.18, 0.2, 0.08, 3.0, 1), (V((0.16, -0.3, 0)), 0.08, 0.07, 0.05, 4.0, 0),
                                (V((-0.18, -0.26, 0)), 0.06, 0.05, 0.04, 5.0, 0)):
        rock(g, c, rx, ry, h, s, subdiv=sd, cols=SNOW, rough=0.2, sink=0.03, up_bias=0.5, nk=1.6)
    return finish_static(g)


def gc_frost_tundra_sedge():
    """tundra sazı: zeytin-bakır ince tussock (15-35 cm, uçların bir kısmı kızıl-kahve) + 5 pamuk otu (beyaz yumak başlı)."""
    g = GC("gc_frost_tundra_sedge", 10404, 4, 0.26, 0.4)
    rnd = g.rnd
    tuft_blades(g, 54, 0.2, (0.15, 0.35), (0.018, 0.026), (0.4, 0.9), 1, (0.24, 0.24, 0.14),
                ((0.58, 0.58, 0.34), (0.64, 0.56, 0.32), (0.70, 0.50, 0.28)), taper=0.8, out_k=0.45, dead=(0.25, (0.72, 0.46, 0.26)))
    for i in range(3):
        a = rnd.uniform(0, 6.28); b0 = V((math.cos(a) * 0.06, math.sin(a) * 0.06, -0.02))
        top = b0 + V((math.cos(a) * 0.06, math.sin(a) * 0.06, rnd.uniform(0.34, 0.46)))
        stem(g, [b0, top], 0.003, (0.34, 0.34, 0.20), (0.56, 0.54, 0.36))
        wd = g.w(top, 1.0)
        rr = 0.015
        c = top + Z * rr * 0.8
        ax = [V((rr, 0, 0)), V((0, rr, 0)), V((-rr, 0, 0)), V((0, -rr, 0))]
        tv = g.mb.vert(c + V((0, 0, rr * 1.1)), wd, cn=Z, col=(1.0, 1.0, 0.98))
        bv = g.mb.vert(c - V((0, 0, rr)), wd, cn=-Z, col=(0.84, 0.84, 0.80))
        ring = [g.mb.vert(c + q, wd, cn=q.normalized(), col=(0.96, 0.96, 0.94)) for q in ax]
        for k in range(4):
            g.mb.face((ring[k], ring[(k + 1) % 4], tv), [(0, 1), (1, 1), (0.5, 1)], 0)
            g.mb.face((ring[(k + 1) % 4], ring[k], bv), [(0, 1), (1, 1), (0.5, 1)], 0)
    return g.finish(4.0)


def gc_frost_flowers():
    """kutup çiçekleri: pembe yıldız çiçekli yosun yastığı (moss campion, sabit) + 5 saplı sarı kutup gelinciği (salınır)."""
    g = GC("gc_frost_flowers", 10505, 3, 0.24, 0.2)
    rnd = g.rnd
    s0 = len(g.mb.f)
    cush = ((0.18, 0.28, 0.14), (0.30, 0.40, 0.20), (0.44, 0.52, 0.30))
    rock(g, V((-0.04, 0.0, 0)), 0.2, 0.17, 0.08, 6.6, subdiv=1, cols=cush, wd=dict(ROOT), rough=0.2, sink=0.01, up_bias=0.7, nk=3.5)
    for i in range(16):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.0, 0.85)
        x = math.cos(a) * r; y = math.sin(a) * r
        zz = 0.08 * math.sqrt(max(0.0, 1 - r * r)) - 0.01 + 0.004
        petal_head(g, V((-0.04 + x * 0.2, y * 0.17, zz)), 5, 0.014, (0.98, 0.52, 0.76), (0.92, 0.40, 0.66), (1.0, 0.86, 0.90),
                   dict(ROOT), rnd, cup=0.1, two=False)
    zero_uv(g, s0)
    tuft_blades(g, 10, 0.08, (0.05, 0.09), (0.02, 0.03), (0.6, 1.0), 1, (0.24, 0.36, 0.18), ((0.48, 0.60, 0.32),),
                center=V((0.18, 0.06, 0)), taper=0.4)
    for i in range(5):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.0, 0.08)
        b0 = V((0.18 + math.cos(a) * r, 0.06 + math.sin(a) * r, -0.01))
        top = b0 + V((rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04), rnd.uniform(0.14, 0.22)))
        stem(g, [b0, b0.lerp(top, 0.5) + V((0.01, 0, 0)), top], 0.003, (0.30, 0.40, 0.22), (0.46, 0.54, 0.30))
        petal_head(g, top, 4, 0.024, (1.0, 0.90, 0.32), (0.98, 0.80, 0.22), (0.86, 0.66, 0.14), g.w(top, 1.0), rnd, cup=0.7,
                   tilt=(V((top.x - b0.x, top.y - b0.y, 0)) * 2 + Z).normalized())
    return g.finish(3.5)


# ================================================================== liste
GROUPS_ASSETS = {
    "wind": ["gc_wind_shrub_a", "gc_wind_shrub_b", "gc_wind_tumble_twigs", "gc_wind_succulent_a", "gc_wind_succulent_b",
             "gc_wind_bones", "gc_wind_oasis_grass"],
    "earth": ["gc_earth_grass_a", "gc_earth_grass_b", "gc_earth_thistle", "gc_earth_lichen_crust", "gc_earth_scree",
              "gc_earth_edelweiss"],
    "lightning": ["gc_lightning_grass", "gc_lightning_moss_cushion", "gc_lightning_glass_shards"],
    "water": ["gc_water_marsh_grass_a", "gc_water_marsh_grass_b", "gc_water_mangrove_seedlings", "gc_water_swamp_reeds",
              "gc_water_wet_fern", "gc_water_beach_grass"],
    "rain": ["gc_rain_wet_weed", "gc_rain_algae_mat", "gc_rain_scrap", "gc_rain_dead_grass"],
    "grass": ["gc_grass_headhigh_a", "gc_grass_headhigh_b", "gc_grass_seedhead"],
    "falls": ["gc_falls_drip_moss", "gc_falls_fern_large", "gc_hot_momiji_carpet", "gc_hot_sulphur_bits", "gc_hot_steam_rocks"],
    "frost": ["gc_frost_snow_grass", "gc_frost_shrub", "gc_frost_snow_clumps", "gc_frost_tundra_sedge", "gc_frost_flowers"],
}
ALL = [n for v in GROUPS_ASSETS.values() for n in v]

# ================================================================== serpme önizlemesi (gc_scatter.py ile aynı sahne; o dosya değişmez)
# grup: zemin, [(asset, ağırlık, ölçek)], adet, su (ön yarı), yüksek kamera + ölçek figürü
SCATTER = {
    "wind": ("wind_sand_hard", [("gc_wind_shrub_a", 18, (0.8, 1.3)), ("gc_wind_shrub_b", 16, (0.8, 1.2)),
                                ("gc_wind_tumble_twigs", 6, (0.8, 1.2)), ("gc_wind_succulent_a", 10, (0.9, 1.6)),
                                ("gc_wind_succulent_b", 10, (0.8, 1.2)), ("gc_wind_bones", 5, (0.8, 1.2)),
                                ("gc_wind_oasis_grass", 3, (0.8, 1.2))], 90, False, False),
    "earth": ("earth_alpine_grass", [("gc_earth_grass_a", 34, (0.8, 1.3)), ("gc_earth_grass_b", 26, (0.8, 1.2)),
                                     ("gc_earth_thistle", 7, (0.8, 1.2)), ("gc_earth_lichen_crust", 7, (0.7, 1.4)),
                                     ("gc_earth_scree", 10, (0.8, 1.3)), ("gc_earth_edelweiss", 10, (0.8, 1.2))], 200, False, False),
    "lightning": ("lightning_crag", [("gc_lightning_grass", 50, (0.8, 1.3)), ("gc_lightning_moss_cushion", 18, (0.7, 1.4)),
                                     ("gc_lightning_glass_shards", 10, (0.7, 1.3)), ("gc_earth_scree", 10, (0.8, 1.3))], 160, False, False),
    "water": ("water_swamp_mud", [("gc_water_marsh_grass_a", 26, (0.85, 1.2)), ("gc_water_marsh_grass_b", 20, (0.85, 1.2)),
                                  ("gc_water_mangrove_seedlings", 14, (0.8, 1.3)), ("gc_water_swamp_reeds", 22, (0.85, 1.15)),
                                  ("gc_water_wet_fern", 14, (0.8, 1.2))], 170, True, True),
    "water_beach": ("water_beach_sand", [("gc_water_beach_grass", 70, (0.8, 1.25)), ("gc_wind_bones", 3, (0.6, 0.9)),
                                         ("gc_earth_scree", 8, (0.6, 1.0))], 130, False, False),
    "rain": ("rain_wet_concrete", [("gc_rain_wet_weed", 30, (0.8, 1.3)), ("gc_rain_algae_mat", 14, (0.8, 1.5)),
                                   ("gc_rain_scrap", 8, (0.8, 1.2)), ("gc_rain_dead_grass", 30, (0.8, 1.3))], 150, False, False),
    "grass": ("grass_tall_base", [("gc_grass_headhigh_a", 45, (0.9, 1.1)), ("gc_grass_headhigh_b", 35, (0.9, 1.1)),
                                  ("gc_grass_seedhead", 20, (0.85, 1.15))], 200, False, True),
    "falls": ("falls_wet_moss_rock", [("gc_falls_drip_moss", 26, (0.7, 1.4)), ("gc_falls_fern_large", 24, (0.8, 1.2)),
                                      ("gc_water_wet_fern", 14, (0.8, 1.2)), ("gc_hot_momiji_carpet", 14, (0.9, 1.4))], 130, False, True),
    "hot": ("hot_sulphur", [("gc_hot_sulphur_bits", 20, (0.8, 1.4)), ("gc_hot_steam_rocks", 10, (0.8, 1.3)),
                            ("gc_earth_scree", 10, (0.8, 1.2)), ("gc_rain_dead_grass", 6, (0.7, 1.0))], 100, False, False),
    "hot_momiji": ("hot_momiji", [("gc_hot_momiji_carpet", 40, (0.9, 1.5)), ("gc_falls_fern_large", 10, (0.7, 1.0)),
                                  ("gc_earth_grass_b", 18, (0.8, 1.2)), ("gc_falls_drip_moss", 8, (0.6, 1.0))], 150, False, False),
    "frost": ("frost_snow", [("gc_frost_snow_grass", 34, (0.8, 1.3)), ("gc_frost_shrub", 14, (0.8, 1.3)),
                             ("gc_frost_snow_clumps", 18, (0.7, 1.4)), ("gc_frost_flowers", 6, (0.8, 1.2))], 150, False, False),
    "frost_tundra": ("frost_tundra", [("gc_frost_tundra_sedge", 50, (0.8, 1.3)), ("gc_frost_flowers", 14, (0.8, 1.2)),
                                      ("gc_frost_shrub", 10, (0.8, 1.2)), ("gc_earth_lichen_crust", 6, (0.7, 1.3)),
                                      ("gc_frost_snow_clumps", 6, (0.6, 1.0))], 180, False, False),
}


def render_scatter(gname):
    import gc_scatter as S
    tex, items, n, water, tall = SCATTER[gname]
    K.reset()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 32
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    sky = (0.50, 0.68, 0.92, 1) if gname not in ("rain",) else (0.46, 0.50, 0.56, 1)
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = sky; bg.inputs[1].default_value = 1.0
    sd = bpy.data.lights.new("sun", 'SUN'); sd.energy = 3.6 if gname != "rain" else 2.0; sd.angle = math.radians(2)
    sd.color = (1.0, 0.97, 0.9)
    so = bpy.data.objects.new("sun", sd); sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(45), math.radians(8), math.radians(-30))
    meshes = {nm: S.baked_mesh(nm) for nm, _, _ in items}
    bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, 0))
    gp = bpy.context.object; gp.data.materials.append(S.ground_mat(tex, 3.0))
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.01))
    bpy.context.object.data.materials.append(S.ground_mat(tex, 18.0))
    if water:
        wm = K.mat("_water", (0.20, 0.28, 0.24), rough=0.4)
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -2.75, 0.03))
        wo = bpy.context.object; wo.scale = (10, 4.5, 1); wo.data.materials.append(wm)
    rnd = random.Random(7)
    tot = sum(wt for _, wt, _ in items)
    placed = []
    tries = 0
    while len(placed) < n and tries < 20000:
        tries += 1
        x = rnd.uniform(-4.8, 4.8); y = rnd.uniform(-4.8, 4.8)
        dens = (noise.noise(V((x * 0.45, y * 0.45, 3.1))) + 1) / 2
        if rnd.random() > dens * 1.4:
            continue
        pick = rnd.uniform(0, tot); acc = 0
        for nm, wt, sr in items:
            acc += wt
            if acc >= pick:
                break
        if water and y < -0.5 and not (nm in ("gc_water_swamp_reeds", "gc_water_mangrove_seedlings", "gc_water_marsh_grass_a") and y > -2.2):
            continue
        o = bpy.data.objects.new("i%d" % len(placed), meshes[nm])
        sc.collection.objects.link(o)
        s = rnd.uniform(*sr)
        o.location = (x, y, 0)
        o.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        o.scale = (s, s, s)
        placed.append(nm)
    if tall:
        fm = K.mat("_figure", (0.85, 0.35, 0.2))
        bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=1.3, location=(0.6, -0.5, 0.65))
        bpy.context.object.data.materials.append(fm)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, location=(0.6, -0.5, 1.5))
        bpy.context.object.data.materials.append(fm)
    cd = bpy.data.cameras.new("c"); cd.lens = 28; cd.clip_start = 0.05
    co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co)
    co.location = V((0.0, -6.4, 3.0 if tall else 2.2))
    aim = V((0.0, 0.8, 0.0))
    co.rotation_euler = (aim - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.render.image_settings.file_format = "PNG"
    p = os.path.join(K.OUT_TMP, "gc_scatter_%s.png" % gname)
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    from collections import Counter
    print("SCATTER", p, len(placed), dict(Counter(placed)), flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if argv and argv[0] == "scatter":
        gs = argv[1:]
        for gname in (list(SCATTER) if (not gs or gs == ["all"]) else gs):
            render_scatter(gname)
    else:
        names = []
        for a in (argv or ["all"]):
            names += ALL if a == "all" else GROUPS_ASSETS.get(a, [a])
        for n in names:
            globals()[n]()
        for n in names:
            if n in GF.RESULTS:
                print("SUMMARY", n, "tris=%d" % GF.RESULTS[n][0], GF.RESULTS[n][1], flush=True)
