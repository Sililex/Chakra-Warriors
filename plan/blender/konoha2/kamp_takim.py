"""Yaban kampı takımı (2026-12-25): ocak, oturma kütüğü, üç kademe çadır, sırt çantası. Konoha 2 eşya hattının malzemeleri (doku gömülmez).
Çıkış: assets/world_bl/konoha2/k2_kamp_*.glb ('yakin' tek ağ + 'kaba-colonly'). Orijin yer ortası, ön -Y (oyunda +Z)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cikti.py'), encoding='utf8').read()
exec(src[:src.index("YALNIZ = ")])
from esya import sandik, fener
U = lambda g, a, b: g.r.uniform(a, b)
HAKI, HAKI2, KOY, IP, KIL = h('#a39669'), h('#8d8258'), h('#5f6a4a'), h('#c9b58a'), h('#7d4a38')


def bez(g, f, nu, nv, c, kal=.018, leke=.12):
    """f(u, v) -> nokta: iki yüzlü sarkık bez; kıvrım aralarında ton farkı, kenarı kirli"""
    if g.kati:
        nu, nv = 2, 2
    N = [[V(f(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    n0 = (N[-1][0] - N[0][0]).cross(N[0][-1] - N[0][0]).normalized()
    ton = lambda i, j: (1 + leke * noise.noise(V((i * .55, j * .6, g.t))) * 2) * (.72 if j in (0, nv) or i in (0, nu) else 1)
    for i in range(nu):
        for j in range(nv):
            Q = [N[i][j], N[i + 1][j], N[i + 1][j + 1], N[i][j + 1]]; K = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            uv = g.at(BEZ, i / nu, j / nv, (i + 1) / nu, (j + 1) / nv)
            g.yuz(Q, PARCA, uv, [kat_renk(c, ton(*k)) for k in K], n0); g.yuz([q - n0 * kal for q in Q], PARCA, uv, [kat_renk(c, .62 * ton(*k)) for k in K], -n0)


def ip(g, a, b, sark=.05, r=.009):
    if g.kati:
        return
    a, b = V(a), V(b); g.boru([a.lerp(b, i / 5) - V((0, 0, sark * math.sin(math.pi * i / 5))) for i in range(6)], r, IP, 4, BEZ)


def kazik(g, p, yon):
    if g.kati:
        return
    p, d = V(p), V(yon); g.boru([p - V((0, 0, .06)), p + V((d.x * -.06, d.y * -.06, .2))], .022, AHSK, 6, AHSAP, PARCA, .017, True)


def direk(g, a, b, r=.04, c=AHS):   # hafif eğri, budaklı dal; iki ucu ipli
    a, b = V(a), V(b); L = (b - a).length; e = V((U(g, -1, 1), U(g, -1, 1), 0)) * .012 * L
    P = [a.lerp(b, i / 5) + e * math.sin(math.pi * i / 5) for i in range(6)]
    g.boru(P if not g.kati else [a, b], r, kat_renk(c, U(g, .85, 1.1)), 8 if not g.kati else 4, AHSAP, PARCA, r * .82, True)
    if not g.kati:
        for i in (1, 3):
            o = P[i]; g.boru([o, o + V((U(g, -1, 1), U(g, -1, 1), .6)).normalized() * r * 1.7], r * .45, kat_renk(c, .8), 5, AHSAP, PARCA, r * .3, True)


def bag(g, p, r=.05, e=V((1, 0, 0))):   # direk kavşağında sarılı ip
    if not g.kati:
        for k in range(4):
            g.boru([V(p) + e * (k * .017 - .03), V(p) + e * (k * .017 - .014)], r * 1.22, kat_renk(IP, U(g, .8, 1.05)), 8, BEZ)


def tas_(g, x, y, r, c):   # köşeli, basık ırmak taşı
    n, m = (7, 5) if not g.kati else (4, 2); t = U(g, 0, 9); yas = U(g, .55, .8); R = Matrix.Rotation(U(g, 0, 6.28), 3, 'Z')
    P = lambda i, j: V((x, y, r * yas * .55)) + R @ V((math.sin(math.pi * j / m) * math.cos(6.2832 * (i % n) / n) * r * 1.15, math.sin(math.pi * j / m) * math.sin(6.2832 * (i % n) / n) * r * .85, -math.cos(math.pi * j / m) * r * yas)) * (1 + .28 * noise.noise(V(((i % n) * .9 + t, j * .8, t)))) if 0 < j < m else V((x, y, r * yas * (.55 + (1 if j else -1) * .95)))
    for i in range(n):
        for j in range(m):
            Q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; Q = [q for k, q in enumerate(Q) if k == 0 or (q - Q[k - 1]).length > 1e-4]; Q = Q if (Q[0] - Q[-1]).length > 1e-4 else Q[:-1]
            o = sum(Q, V((0, 0, 0))) / len(Q); ic_ = max(0, 1 - o.xy.length / .62)   # ocağa bakan yüz isli
            g.yuz(Q, PARCA, g.at(TAS, i / n, j / m, (i + 1) / n, (j + 1) / m)[:len(Q)], kat_renk(c, U(g, .92, 1.05) * (1 - .55 * min(1, ic_ * 1.6)) * (.75 + .3 * min(1, o.z / .12))), o - V((x, y, r * .4)))


def ates_yeri(g):
    for k in range(12):
        a = k / 12 * 6.2832 + U(g, -.08, .08); r = .6 + U(g, -.03, .05); tas_(g, math.cos(a) * r, math.sin(a) * r, U(g, .11, .17), g.r.choice((h('#8b8780'), h('#7a766f'), h('#97897a'))))
    if g.kati:
        return
    n = 14   # kül yatağı: ortası kabarık, kenarı kara
    for (r0, z0, c0), (r1, z1, c1) in zip(((0, .055, .95), (.2, .05, .8), (.38, .03, .4)), ((.2, .05, .8), (.38, .03, .4), (.6, .006, .16))):
        for i in range(n):
            p = lambda r, z, i: V((math.cos(6.2832 * i / n) * r, math.sin(6.2832 * i / n) * r, z)); Q = [p(r0, z0, i), p(r1, z1, i), p(r1, z1, i + 1)] + ([p(r0, z0, i + 1)] if r0 else [])
            K = [kat_renk(h('#a7a09a'), v) for v in (c0, c1, c1, c0)][:len(Q)]; g.yuz(Q, PARCA, g.at(DUZ)[:len(Q)], K, (0, 0, 1))
    for k in range(7):   # kömürleşen odunlar: dibi kara, ucu ham
        a = k / 7 * 6.2832 + U(g, -.25, .25); u = V((math.cos(a), math.sin(a), 0)); L = U(g, .5, .68); dik_ = k < 4; r = U(g, .035, .055)
        A = u * .06 + V((0, 0, .1)) if not dik_ else u * .3 + V((0, 0, .02)); B = u * (.06 + L) + V((0, 0, .07)) if not dik_ else u * -.04 + V((0, 0, L * .85))
        P = [A.lerp(B, i / 4) for i in range(5)]
        for i in range(4):
            q = i / 3 if not dik_ else abs(i / 3 - .15); g.boru([P[i], P[i + 1]], r * (1 - .05 * i), kat_renk(AHS, .16 + .75 * q ** 1.6), 8, AHSAP, PARCA, r * (.95 - .05 * i), i in (0, 3))


def kutuk(g):
    n = 12 if not g.kati else 6; L = 1.7; P = [V((L * (i / 6 - .5), .03 * math.sin(i * 1.1), .2 + .012 * math.sin(i * 2.3))) for i in range(7)]
    if g.kati:
        g.kutu((0, 0, .2), (L, .4, .4), PARCA, AHS, AHSAP); return
    H_ = [[p + V((0, math.cos(6.2832 * q / n) * .21 * (1 + .1 * noise.noise(V((i * .7, q * .9, 3)))), min(.155, math.sin(6.2832 * q / n) * .2 * (1 + .12 * noise.noise(V((i * .5, q * .8, 7)))))) ) for q in range(n)] for i, p in enumerate(P)]
    for i in range(6):
        for q in range(n):
            e = (q + 1) % n; Q = [H_[i][q], H_[i + 1][q], H_[i + 1][e], H_[i][e]]; m = sum(Q, V((0, 0, 0))) / 4; ust = m.z > .34
            g.yuz(Q, PARCA, [g.at(AHSAP, q / n, i / 6, (q + 1) / n, (i + 1) / 6)[k] for k in (0, 3, 2, 1)], kat_renk(h('#b08a5c') if ust else h('#6b4a34'), U(g, .85, 1.08) * (.7 if m.z < .08 else 1)), m - (P[i] + P[i + 1]) / 2)
    for s, i in ((-1, 0), (1, 6)):   # kesik yüz: açık odun + iki yıl halkası
        o = P[i] + V((0, 0, -.01))
        for k, (a, b) in enumerate(((0, .4), (.4, .75), (.75, 1))):
            for q in range(n):
                e = (q + 1) % n; Q = [o.lerp(H_[i][q], b), o.lerp(H_[i][e], b)] + ([o.lerp(H_[i][e], a), o.lerp(H_[i][q], a)] if a else [o]); g.yuz(Q, PARCA, g.at(DUZ)[:len(Q)], h(('#c9a06a', '#d8b27c', '#8a6442')[k]), (s, 0, 0))
    g.boru([(.35, .15, .26), (.4, .3, .36)], .05, h('#6b4a34'), 7, AHSAP, PARCA, .035, True)


def yatak(g, x, y, z=.0, w=.75, L=1.75, c=KIL, a=0.):
    if g.kati:
        return
    R = Matrix.Rotation(a, 3, 'Z'); o = V((x, y, z))
    bez(g, lambda u, v: o + R @ V(((u - .5) * w, (v - .5) * L, .07 + .035 * math.sin(math.pi * u) + .012 * math.sin(v * 9 + u * 4))), 5, 9, c, .06)
    g.boru([o + R @ V((-w * .42, L * .42, .16)), o + R @ V((w * .42, L * .42, .16))], .1, HAKI, 9, BEZ, PARCA, None, True)
    for k in range(26):   # altında ot yatak
        p = o + R @ V((g.r.choice((-1, 1)) * w * U(g, .42, .6), U(g, -.52, .52) * L, .01)); d = V((U(g, -1, 1), U(g, -1, 1), .25)).normalized() * .2; s = V((-d.y, d.x, 0)) * .06; g.yuz([p - s, p + s, p + d], PARCA, g.at(DUZ)[:3], kat_renk(h('#b3a258'), U(g, .7, 1.1)), (0, 0, 1))


def cadir_a(g):   # gergi bez: iki çatal direk, sırt sırığı, arkaya inen sarkık bez
    W, H, D_ = 1.45, 1.75, 1.9
    for s in (-1, 1):
        direk(g, (s * W, 0, -.05), (s * W, 0, H + .12)); bag(g, (s * W, 0, H)); ip(g, (s * W, 0, H), (s * (W + .75), -.75, .1)); kazik(g, (s * (W + .75), -.75, 0), (s, -1, 0))
        ip(g, (s * W * .97, D_, .22), (s * (W + .15), D_ + .4, .06), .01); kazik(g, (s * (W + .15), D_ + .4, 0), (s * .3, 1, 0))
    direk(g, (-W - .2, 0, H), (W + .2, 0, H), .038)
    bez(g, lambda u, v: V(((u - .5) * 2 * W * (1 - .03 * math.sin(math.pi * v)), v * D_, H + .04 - (H - .2) * v - .17 * math.sin(math.pi * v) * (1 - .35 * abs(2 * u - 1)) - .05 * abs(math.sin(u * math.pi * 4)) * v)), 14, 9, HAKI)
    if not g.kati:
        bez(g, lambda u, v: V((.35 + u * .42, .62 + v * .42, H + .055 - (H - .2) * (.62 + v * .42) / D_ - .165 * math.sin(math.pi * (.62 + v * .42) / D_))), 2, 2, KOY)   # yama
    yatak(g, -.2, 1.0, a=1.45); g.boru([(.95, .55, 0), (.95, .55, .3)], .13, h('#6d7478'), 10, METAL, PARCA, .15, True)


def _mahya(g, W, H, D_, duvar, c, agiz=.42):
    """mahya çadırı: ön y=-D/2. duvar = yan duvar boyu; ön kanatlar iki yana katlı"""
    y0, y1 = -D_ / 2, D_ / 2
    for y in (y0 - .05, y1 + .05):
        direk(g, (0, y, -.05), (0, y, H + .1), .042); ip(g, (0, y, H), (0, y + (1.15 if y > 0 else -1.15), .08)); kazik(g, (0, y + (1.15 if y > 0 else -1.15), 0), (0, 1 if y > 0 else -1, 0))
    direk(g, (0, y0 - .2, H), (0, y1 + .2, H), .036)
    sac = .28 if duvar else .0
    for s in (-1, 1):
        def yan(u, v, s=s):
            sr = math.sin(math.pi * v) * (.09 + .05 * math.sin(math.pi * u)); y = y0 - sac * .6 + (D_ + sac * 1.2) * u
            return V((s * ((W + sac) * v - sr * .8), y, H + .035 - (H - duvar + sac * .45) * v - sr - .03 * math.sin(math.pi * u) * (1 - v)))
        bez(g, yan if s > 0 else (lambda u, v: yan(1 - u, v)), 12, 8, c)
        if duvar:
            bez(g, (lambda u, v, s=s: V((s * (W + .03 * math.sin(u * 15) * (1 - v)), y0 + D_ * (u if s > 0 else 1 - u), .02 + duvar * (1 - v)))), 12, 3, kat_renk(c, .93))
        for k in range(4):
            y = y0 + D_ * (k + .15) / 3.4; a = (s * (W + sac * .6), y, duvar + .06 if duvar else .05); b = (s * (W + (.95 if duvar else .28)), y, .07); ip(g, a, b, .02); kazik(g, (b[0], b[1], 0), (s, 0, 0))
        # ön yüz: iki yarım, ağız açık, etek kıvrılıp kenara bağlı; arka yüz kapalı
        def on(u, v, s=s):   # u: kenardan ağza, v: aşağıdan yukarı
            ust = lambda x: H - (H - duvar) * abs(x) / W; x = W * (1 - u) + agiz * W * u * (1 - v) ** .8; z = v * ust(W * (1 - u))
            return V((s * x if v < 1 else s * W * (1 - u), y0 - .03 - .07 * u * abs(math.sin(v * 5)), z))
        bez(g, on if s > 0 else (lambda u, v: on(1 - u, v)), 6, 7, kat_renk(c, .96))
        bez(g, (lambda u, v, s=s: V((s * W * (1 - u), y1 + .02 + .03 * math.sin(v * 6 + u * 3), v * (H - (H - duvar) * (1 - u))))) if s < 0 else (lambda u, v: V((W * u, y1 + .02 + .03 * math.sin(v * 6 + u * 3), v * (H - (H - duvar) * u)))), 5, 6, kat_renk(c, .9))
        if not g.kati:
            g.boru([(s * agiz * W * .98, y0 - .1, .75), (s * agiz * W * .9, y0 - .1, .81)], .07, KIL, 8, BEZ)


def cadir_b(g):
    _mahya(g, 1.25, 1.85, 2.9, 0., HAKI); yatak(g, -.35, .2); 
    if not g.kati:
        sandik(g, .62, .85, 0, .5, .38, .32, .2); g.boru([(.6, -.2, 0), (.6, -.2, .22)], .1, h('#6d7478'), 10, METAL, PARCA, .12, True)


def cadir_c(g):
    _mahya(g, 1.75, 2.45, 3.8, 1.15, h('#b5a878'), .36); yatak(g, -.95, .6, c=h('#4f6076')); yatak(g, .95, .6)
    sandik(g, 0, 1.45, 0, .75, .45, .42)
    if g.kati:
        return
    fener(g, 0, -.4, 1.75, .13)
    # yanda et kurutma askısı: iki çatal, sırık, asılı şeritler
    for y in (-1.1, .7):
        direk(g, (3.05, y - .28, 0), (3.05, y + .05, 1.55), .03); direk(g, (3.05, y + .28, 0), (3.05, y - .05, 1.55), .03); bag(g, (3.05, y, 1.45), .045)
    direk(g, (3.05, -1.35, 1.48), (3.05, .95, 1.48), .026)
    for k in range(8):
        y = -.95 + k * .2; L = U(g, .3, .5); bez(g, lambda u, v: V((3.05 + .03 * math.sin(v * 4 + k), y + (u - .5) * .1 * (1 - .4 * v), 1.46 - L * v)), 1, 4, kat_renk(h('#8c3f2c'), U(g, .8, 1.15)), .02)


def canta(g):
    if g.kati:
        g.kutu((0, 0, .3), (.5, .36, .6), PARCA, KOY, BEZ); return
    pr = ((.0, .8, .8), (.06, 1, 1), (.26, 1.06, 1.08), (.44, .98, 1), (.55, .8, .82), (.6, .5, .5)); n = 14; sup = lambda a, e=.62: math.copysign(abs(a) ** e, a)
    P = lambda i, q: V((sup(math.cos(6.2832 * q / n)) * .24 * pr[i][1], sup(math.sin(6.2832 * q / n)) * .16 * pr[i][2] * (1 + .05 * math.sin(q * 3 + i)), pr[i][0]))
    for i in range(5):
        for q in range(n):
            Q = [P(i, q), P(i, q + 1), P(i + 1, q + 1), P(i + 1, q)]; m = sum(Q, V((0, 0, 0))) / 4; g.yuz(Q, PARCA, g.at(BEZ, q / n, i / 5, (q + 1) / n, (i + 1) / 5), kat_renk(KOY, U(g, .9, 1.06) * (.7 if i == 0 else 1)), m - V((0, 0, .3)))
    g.duz([P(5, q) for q in range(n)], PARCA, kat_renk(KOY, .8), (0, 0, 1)) if False else g.yuz([P(5, q) for q in range(n)], PARCA, [g.at(DUZ)[0]] * n, kat_renk(KOY, .8), (0, 0, 1))
    bez(g, lambda u, v: V(((u - .5) * .46, .13 - .32 * min(1, v * 1.35) - .0, .63 - max(0, v - .72) * .72 + .03 * math.sin(math.pi * u))), 5, 7, kat_renk(KOY, .85), .02)   # kapak
    for s in (-1, 1):
        g.kutu((s * .12, -.19, .42), (.035, .02, .3), PARCA, h('#6e4a2f'), AHSAP); g.kutu((s * .12, -.205, .38), (.06, .015, .05), PARCA, h('#c2a45a'), METAL); g.boru([(s * .24, -.02, .1), (s * .3, -.02, .12), (s * .3, -.02, .28), (s * .24, -.02, .3)], .055, kat_renk(KOY, .92), 8, BEZ)
        g.boru([(s * .1, .15, .56), (s * .13, .24, .42), (s * .12, .22, .2), (s * .1, .15, .08)], .02, h('#6e4a2f'), 6, BEZ)
    g.boru([(-.3, .0, .7), (.3, .0, .7)], .085, KIL, 11, BEZ, PARCA, None, True); [g.boru([(x - .012, 0, .7), (x + .012, 0, .7)], .092, IP, 11, BEZ) for x in (-.17, .17)]


L_ = [('ates_yeri', ates_yeri), ('kutuk', kutuk), ('cadir_a', cadir_a), ('cadir_b', cadir_b), ('cadir_c', cadir_c), ('canta', canta)]
sahne = []
for ad, fn in L_:
    def yap(kati, ad=ad, fn=fn):
        g = Ag(sum(map(ord, ad))); g.kati = kati; fn(g); g.c = [[tuple(min(1., x * 1.35 + .03) for x in q) for q in c] for c in g.c]; return bitir(g, 'kamp_' + ad + ('_k' if kati else ''))
    if '--onizle' in sys.argv:
        sahne.append(yap(False))
    else:
        yaz('k2_kamp_' + ad, [(yap(False), 'yakin'), (yap(True), 'kaba-colonly')])
if '--onizle' in sys.argv:
    from mathutils import Euler
    for o, (x, y) in zip(sahne, ((0, -2.2), (2.3, -2.2), (-4.6, 1.5), (0, 2.5), (6.4, 2.6), (-2.2, -2.2))):
        bpy.context.scene.collection.objects.link(o); o.location = (x, y, 0); o.rotation_euler = (0, 0, .35)
    bpy.ops.mesh.primitive_plane_add(size=60); m = bpy.data.materials.new('z'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.12, .15, .06, 1); bpy.context.object.data.materials.append(m)
    s = bpy.data.lights.new('s', 'SUN'); s.energy = 3.5; so = bpy.data.objects.new('s', s); so.rotation_euler = Euler((.8, .15, -.6)); bpy.context.scene.collection.objects.link(so)
    c = bpy.data.cameras.new('c'); c.lens = 34; co = bpy.data.objects.new('c', c); co.location = (.6, -13.5, 6.2); co.rotation_euler = Euler((1.17, 0, 0)); bpy.context.scene.collection.objects.link(co)
    sc = bpy.context.scene; sc.camera = co; w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .62, .8, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6; sc.world = w
    sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 24; sc.render.resolution_x, sc.render.resolution_y = 1600, 900; sc.render.filepath = 'D:/Naruto 3D Game/_tmp/klan5/BLENDER_kamp.png'; bpy.ops.render.render(write_still=True)
print('CIKTI_OK')
