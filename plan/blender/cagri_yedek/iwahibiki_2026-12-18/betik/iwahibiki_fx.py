"""Iwahibiki teknik efektleri: davul dalgasi, tas yagmuru, gomulme yarigi, levha siperi. blender -b --python iwahibiki_fx.py [-- ad,ad]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fxkit import *


def t_slate(d, nm="levha"):
    """yosunlu arduvaz: tabakali gri-mavi + ustte yosun lekesi"""
    u, v = grid_uv(256, 256); P = P2(u, v, 5, 5); st = fbm(P * (0.5, 3.2, 1), 1.0, 3, 4); a, b, c = worley(P, 0.55, 9)
    C_ = tones(0.25 + 0.75 * st + 0.2 * (c - 0.5), [C("#3d4555"), C("#68747f"), C("#8d999d"), C("#b4bfbb")], (0.42, 0.54, 0.70), 0.03); C_ = mix(C_, C("#262a38"), sstep(0.05, 0.02, b - a) * 0.6)
    m = sstep(0.56, 0.60, fbm(P, 0.9, 3, 31)); C_ = mix(C_, tones(fbm(P, 4, 2, 8), [C("#2a3d2a"), C("#445f30"), C("#7d9445")], (0.42, 0.62), 0.04), m)
    return mat_tex("M_fx_" + nm, tex(d, nm, C_.reshape(256, 256, 3)))


def t_soil(d):
    u, v = grid_uv(256, 256); P = P2(u, v, 7, 7); n = fbm(P, 1.0, 3, 2); a, b, c = worley(P, 1.3, 5)
    C_ = tones(n + 0.25 * (c - 0.5), [C("#33241f"), C("#543a2b"), C("#7a563b"), C("#a07a50")], (0.40, 0.55, 0.72), 0.03); C_ = np.where((a < 0.16)[:, None], C("#b59a74"), C_)
    return mat_tex("M_fx_toprak", tex(d, "toprak", C_.reshape(256, 256, 3)))


def t_drum(d):
    """davul sesi: kuru firca darbesi gibi lifli kehribar yay (u boyunca lif, v enine; iki kenari yirtik)"""
    u, v = grid_uv(512, 128); P = P2(u, v, 26, 9); f = fbm(P * (0.35, 2.6, 1), 1.0, 3, 3); core = 1 - np.abs(v.ravel() - 0.42) / 0.42
    al = sstep(0.42, 0.50, f + 0.55 * core - 0.32) * sstep(0, 0.05, v.ravel()) * sstep(1, 0.8, v.ravel()); k = f * 0.5 + core * 0.6
    C_ = tones(k, [C("#b4501a"), C("#f09a2c"), C("#ffd987")], (0.45, 0.74), 0.03); s = (128, 512)
    return mat_tex("M_fx_davul", tex(d, "davul", C_.reshape(*s, 3), al.reshape(s)), emit=1.0, alpha=True)


def t_crack(d):
    """zeminde catlak lekesi (isinsal, kopuk uclu); uv merkezden disari"""
    u, v = grid_uv(512, 512); x = u.ravel() * 2 - 1; y = v.ravel() * 2 - 1; r = np.hypot(x, y); th = np.arctan2(y, x); P = np.c_[x * 3, y * 3, np.zeros(len(x))]
    th2 = th + 0.35 * (fbm(P, 1.6, 3, 7) - 0.5) * 2; n = 11; k = (th2 / (2 * math.pi) * n) % 1.0; i = np.floor(th2 / (2 * math.pi) * n).astype(int) % n; L = np.random.default_rng(2).uniform(0.55, 0.98, n)[i]
    w = 0.075 * np.clip(1 - r / L, 0, 1) ** 0.8 / np.maximum(r, 0.12) * 0.55; a, b, c = worley(P, 1.5, 3); al = np.maximum(sstep(1.0, 0.6, np.abs(k - 0.5) / np.maximum(w, 1e-4)), sstep(0.05, 0.02, b - a) * sstep(0.62, 0.35, r))
    al *= sstep(0.96, 0.60, r + 0.22 * (fbm(P, 2.2, 3, 15) - 0.5) * 2); C_ = np.repeat(C("#1f1518")[None], len(x), 0); return mat_tex("M_fx_catlak", tex(d, "catlak", C_.reshape(512, 512, 3), al.reshape(512, 512)), alpha=True)


def ground_disc(sq, mat, R, t0, t1, t2, n, y0=0.0):
    uv = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float); T = [(0, 1, 2), (0, 2, 3)]; B = np.c_[(uv * 2 - 1) * R, np.full(4, 0.06)]

    def fn(f):
        k = eo(w01(f, t0, t1)) * (1 - ss(w01(f, t2, n))); return B * (max(k, 1e-3), max(k, 1e-3), 1) + A(0, y0, 0)
    sq.add(T, uv, fn, mat)


@fx("davul", "sk_davul", "root", 54, notes="3 vurus: efekt kareleri 0, 11, 24 (klip 27/38/51). Kehribar yay dalgalar one 45 m; altinda zemin karolari sirayla kalkar. Hasar alani: 110 derece, 40 m", cam=(0.9, 0.9, 0.75, 2.6), kay=(0, 16, -3), normals=True)
def davul(sq, d):
    md, ms = t_drum(d), t_soil(d); rnd = random.Random(1)
    for pi, (t0, pw) in enumerate(((0, 0.75), (11, 0.8), (24, 1.1))):
        for k in range(3):                                   # her vurusta 3 ic ice yay; her biri 5 kopuk firca parcasi
            for s in range(5):
                T, uv = strip(12, 2); u0 = rnd.random() * 0.4; uv = uv * (0.55, 1) + (u0, 0); a0 = math.radians(-56 + s * 23 + rnd.uniform(-5, 5)); da = math.radians(rnd.uniform(17, 27)); tl = t0 + k * 2.2 + rnd.uniform(0, 1.2)
                zt = rnd.uniform(1.0, 3.0); wv = rnd.uniform(0, 6)

                def fn(f, a0=a0, da=da, tl=tl, zt=zt, wv=wv, k=k, pw=pw):
                    q = w01(f, tl, tl + 17); r = 11 + (36 * pw) * eo(q, 1.8); a = a0 + np.linspace(0, 1, 12) * da; z = 4.2 - 2.2 * q + zt * 0.5 + 0.5 * np.sin(a * 9 + wv)
                    c = np.c_[np.sin(a) * r, np.cos(a) * r, z]; w = (1.7 + 1.6 * q) * pw * math.sin(math.pi * min(1, q * 1.06 + 0.04)) ** 0.7 * np.sin(np.linspace(0.12, math.pi - 0.12, 12)) ** 0.5 if 0 < q < 1 else np.zeros(12)
                    nrm = np.c_[np.sin(a) * 0.9, np.cos(a) * 0.9, np.full(12, 0.45)]; return strip_pts(c, np.maximum(w * (1 - 0.2 * k), 1e-3), nrm)
                sq.add(T, uv, fn, md)
    for i in range(95):                                     # dalga gecerken sirayla kalkan toprak karolari
        r = rnd.uniform(12, 42); a = math.radians(rnd.uniform(-56, 56)); B, T, uv = chunk(i, 1, 0.22, (1, 1, 0.45)); s = rnd.uniform(0.5, 1.25) * (0.7 + r / 60); ax = unit(A(math.cos(a), -math.sin(a), 0)); p0 = A(math.sin(a) * r, math.cos(a) * r, 0); ya = rnd.uniform(0, 6)

        def fn(f, B=B, r=r, s=s, ax=ax, p0=p0, ya=ya):
            h = 0.0
            for t0, pw in ((0, 0.75), (11, 0.8), (24, 1.1)):
                ta = t0 + 17 * (1 - (1 - min(1, max(0, (r - 11) / (36 * pw)))) ** (1 / 1.8)); h = max(h, pw * math.sin(math.pi * w01(f, ta, ta + 8)))
            g = ss(w01(f, 0, 3)) * (1 - ss(w01(f, 46, 54))); return (B * s * max(g, 1e-3)) @ rotm((0, 0, 1), ya).T @ rotm(ax, -0.7 * h).T + p0 + A(0, 0, -0.55 * s + 2.0 * h)
        sq.add(T, uv, fn, ms)


@fx("tas_yagmuru", "sk_tas_yagmuru", "root", 70, notes="18 levha sirttan yaylanip 18-44 m one, saplanma kareleri 22-40; sonra topraga gomulur. Vurus yaricapi levha basi 3 m", cam=(1.0, 0.75, 0.55, 2.7), kay=(0, 17, 2), normals=True)
def tas_yagmuru(sq, d):
    ml, ms = t_slate(d), t_soil(d); rnd = random.Random(4)
    for i in range(18):
        o = [A(math.copysign(abs(math.cos(t)) ** 0.6, math.cos(t)) * 1.5, math.copysign(abs(math.sin(t)) ** 0.6, math.sin(t)) * 2.1) * rnd.uniform(0.78, 1.15) for t in np.linspace(0, 2 * math.pi, 10)[:-1]]
        B, T, loc = slab(o, 0.55, lambda q: 0.4 + 0.35 * np.floor(fbm(np.c_[q, np.full(len(q), i)], 0.8, 2, i) * 4) / 4, lambda q: np.full(len(q), -0.25)); uv = np.c_[B[:, 0] * 0.14 + 0.5, B[:, 1] * 0.14 + 0.5 + B[:, 2] * 0.1]
        p0 = A(rnd.uniform(-5, 5), rnd.uniform(-7, 4), rnd.uniform(11, 13)); p1 = A(rnd.uniform(-15, 15), rnd.uniform(18, 44), 0.6); t0 = rnd.uniform(0, 7); T_ = rnd.uniform(21, 32); sp = rnd.uniform(5, 11); sz = rnd.uniform(0.8, 1.35)
        ax = unit(A(rnd.uniform(-1, 1), rnd.uniform(-.4, .4), rnd.uniform(-.6, .6))); fin = rotm((0, 0, 1), rnd.uniform(-1, 1)) @ rotm((1, 0, 0), math.radians(rnd.uniform(-125, -80))); t1 = t0 + T_

        def fn(f, B=B, p0=p0, p1=p1, t0=t0, t1=t1, sp=sp, ax=ax, fin=fin, sz=sz):
            k = w01(f, t0, t1); p = p0 + (p1 - p0) * k + A(0, 0, 15 * 4 * k * (1 - k)); R = rotm(ax, sp * (1 - k)) @ fin; g = ss(w01(f, t0 - 1, t0 + 2)) if t0 > 1 else ss(w01(f, 0, 2))
            sh = 0.25 * math.sin((f - t1) * 2.2) * math.exp(-(f - t1) * 0.35) if f > t1 else 0; p = p + A(0, 0, -3.2 * ss(w01(f, 56, 69)) * sz); return (B * sz * max(g, 1e-3)) @ (rotm((1, 0, 0), sh) @ R).T + p
        sq.add(T, uv, fn, ml)
        for j in range(6):                                # carpinca savrulan topak + yerinde kalan yarik dudagi
            b, t, q = chunk(i * 9 + j, 0 if j < 4 else 1, 0.3); a = rnd.uniform(0, 6.28); v = rnd.uniform(0.10, 0.24); vz = rnd.uniform(0.35, 0.62); s = rnd.uniform(0.25, 0.6); stay = j >= 4

            def fb(f, b=b, p1=p1, t1=t1, a=a, v=v, vz=vz, s=s, stay=stay):
                e = f - t1
                if e <= 0:
                    return b * 1e-3 + p1 * (1, 1, 0)
                g = (1 - ss(w01(f, 56, 69)))
                if stay:
                    return b * (s * 1.9 * eo(w01(e, 0, 4)) * max(g, 1e-3)) * (1, 1, 0.6) + p1 * (1, 1, 0) + A(math.cos(a), math.sin(a), 0) * 1.5
                z = max(0.1, vz * e - 0.024 * e * e); k = min(e, vz / 0.024); return (b * s * max(g, 1e-3)) @ rotm((0.6, 0.8, 0), k * 0.25).T + p1 * (1, 1, 0) + A(math.cos(a) * v * k, math.sin(a) * v * k, z)
            sq.add(t, q, fb, ms)


@fx("gomul", "sk_gomul", "root", 60, notes="alttan cikis: toprak kapaklar tac gibi disa devrilir, topaklar savrulur, catlak 14 m. Ayni efekt dalista da (klip kare 14) oynatilabilir", cam=(0.9, 0.9, 0.5, 2.2), kay=(0, 0, 2), normals=True)
def gomul(sq, d):
    ms, mc = t_soil(d), t_crack(d); rnd = random.Random(7); ground_disc(sq, mc, 15, 0, 6, 46, 60)
    for i in range(26):                                     # devrilen toprak kapaklari (ust yuzu cimenli kenar: kalin levha)
        a = 2 * math.pi * i / 26 * 1.0 + rnd.uniform(-.1, .1); ro = 8.5 + (i % 2) * 2.2 + rnd.uniform(-.5, .8); o = [A(math.copysign(abs(math.cos(t)) ** 0.5, math.cos(t)) * 1.6, math.copysign(abs(math.sin(t)) ** 0.5, math.sin(t)) * 2.3 + 2.0) * rnd.uniform(0.8, 1.15) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]
        B, T, loc = slab(o, 0.8, lambda q: 0.5 + 0.35 * fbm(np.c_[q, np.full(len(q), i)], 0.9, 2, 1), lambda q: np.full(len(q), -0.5)); uv = np.c_[B[:, 0] * 0.12 + rnd.random(), B[:, 1] * 0.12 + B[:, 2] * 0.2]
        Rz = rotm((0, 0, 1), a - math.pi / 2); mx = rnd.uniform(0.8, 1.25); t0 = rnd.uniform(0, 2.5); sz = rnd.uniform(0.85, 1.35)

        def fn(f, B=B, Rz=Rz, a=a, ro=ro, mx=mx, t0=t0, sz=sz):
            k = eo(w01(f, t0, t0 + 6), 2.2); back = 0.12 * math.sin(w01(f, 6, 14) * math.pi); g = ss(w01(f, 44, 60)); R = Rz @ rotm((1, 0, 0), (mx - back) * k)
            return (B * sz * max(1e-3, w01(f, 0, 1))) @ R.T + A(math.cos(a), math.sin(a), 0) * (ro + 1.2 * k) + A(0, 0, -0.5 + 0.5 * k - 4.4 * g)
        sq.add(T, uv, fn, ms)
    for i in range(80):
        b, T, uv = chunk(100 + i, 0 if i % 3 else 1, 0.32); a = rnd.uniform(0, 6.28); r0 = rnd.uniform(3, 9); v = rnd.uniform(0.12, 0.55); vz = rnd.uniform(0.55, 1.35); s = rnd.uniform(0.2, 0.85); w = rnd.uniform(0.1, 0.35); ax = unit(A(rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.2)); t0 = rnd.uniform(0, 3)

        def fn(f, b=b, a=a, r0=r0, v=v, vz=vz, s=s, w=w, ax=ax, t0=t0):
            e = max(0.0, f - t0); te = vz / 0.033; k = min(e, te); z = vz * k - 0.033 * k * k; g = w01(f, t0, t0 + 1.5) * (1 - ss(w01(f, 48, 60)))
            return (b * s * max(g, 1e-3)) @ rotm(ax, k * w).T + A(math.cos(a), math.sin(a), 0) * (r0 + v * k) + A(0, 0, max(z, 0) + 0.15 * s)
        sq.add(T, uv, fn, ms)


@fx("kabuk", "sk_kabuk", "root", 66, hold=20, notes="kilitlenince govdenin cevresinde arduvaz disler yerden kenetlenir; tut_kare'de bekletilebilir (48'den sonra iner)", cam=(0.85, 1.0, 0.45, 2.0), normals=True)
def kabuk(sq, d):
    ml, ms = t_slate(d), t_soil(d); rnd = random.Random(11)
    for i in range(34):
        a = 2 * math.pi * i / 34 + rnd.uniform(-.05, .05); e = 1.0 + (0.10 if i % 2 else 0); ex, ey = 14.6 * e, 14.2 * e; hgt = rnd.uniform(3.2, 5.4) * (1.15 if i % 2 == 0 else 0.85); wd = rnd.uniform(1.35, 1.9)
        o = [A(-wd, -1.2), A(-wd * 1.05, hgt * 0.35), A(-wd * 0.75, hgt * 0.72), A(-wd * rnd.uniform(.1, .4), hgt), A(wd * rnd.uniform(.25, .5), hgt * rnd.uniform(.85, .97)), A(wd * 0.9, hgt * 0.55), A(wd, -1.2)]
        B, T, loc = slab(o, 0.9, lambda q: 0.35 + 0.5 * np.floor(fbm(np.c_[q, np.full(len(q), i)], 0.7, 2, 3) * 4) / 4, lambda q: np.full(len(q), -0.4)); uv = np.c_[B[:, 0] * 0.11 + 0.5 + rnd.uniform(-.2, .2), B[:, 1] * 0.11 + 0.3]
        out = A(math.sin(a), math.cos(a), 0); lean = math.radians(rnd.uniform(16, 30)); up = unit(A(0, 0, 1) - out * math.tan(lean)); base = A(math.sin(a) * ex, 1.0 + math.cos(a) * ey, 0); t0 = abs(((a / math.pi + 1) % 2) - 1) * 4 + rnd.uniform(0, 1.5); W = place(B, (0, 0, 0), up, out)

        def fn(f, W=W, base=base, up=up, t0=t0, hgt=hgt):
            k = w01(f, t0, t0 + 5); h = eo(k, 2.5) + 0.10 * math.sin(math.pi * w01(f, t0 + 3, t0 + 9)); g = ss(w01(f, 48 + t0 * 0.6, 60 + t0 * 0.6)); return W * max(1e-3, min(1, k * 6)) + base + up * (hgt + 1.5) * (h - 1 - g)
        sq.add(T, uv, fn, ml)
        for j in range(3):
            b, t, q = chunk(i * 5 + j, 0, 0.3); p = base + out * rnd.uniform(0.4, 1.4) + A(rnd.uniform(-1.2, 1.2), rnd.uniform(-1, 1), 0); s = rnd.uniform(0.3, 0.75); vz = rnd.uniform(0.2, 0.5)

            def fb(f, b=b, p=p, s=s, t0=t0, vz=vz):
                e = max(0, f - t0); k = min(e, vz / 0.03); g = (1 - ss(w01(f, 54, 65))) * w01(e, 0, 2); return (b * s * max(g, 1e-3)) @ rotm((1, 0.3, 0), k * 0.2).T + p + A(0, 0, vz * k - 0.03 * k * k)
            sq.add(t, q, fb, ms)


if __name__ == "__main__":
    main("iwahibiki")
