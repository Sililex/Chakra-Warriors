"""Kagemane no Jutsu: refs/kagemane/kaynak.txt'teki sıraya göre (gölge ayak altında kalp biçimli göl olur, tek dil yay çizerek uzar,
hedefin gölgesinin başına değer, siyah ayaklara doğru dolar, iki gölge tek leke olur, hedef aynı pozu alır, geri çekilir).
Leke = kemiklerin yerdeki izi, yumuşak birleşmeli uzaklık alanı. blender -b --python kagemane.py -- pafta|film"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import *
import numpy as np
S = Sahne('kagemane', 7.4); D = 6.2; R_ = math.radians
A = S.karakter((0, 0, 0), 0.); B = S.karakter((0, -D, 0), math.pi, ('4a2f1a', '7d5630', 'ab8150'), ('2a2f3a', '4b5466', '78849a'))
T0, T1, T2, T3, T4, T5 = .6, 1.05, 3.3, 4.05, 6.2, 7.0      # göl, uzama, temas, dolma bitti, bırakma, bitiş
L = Quaternion((0, 0, 1), R_(35)) @ (Quaternion((1, 0, 0), R_(48)) @ Vector((0, 0, -1))); IZ = np.array([-L.x / L.z, -L.y / L.z])      # 1 m yükseklik yerde ne kadar kayar
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(max((x - a) / (b - a), 0.), 1.))
for r in bpy.data.materials['yer'].node_tree.nodes:
    if r.type == 'VALTORGB':
        for e, c in zip(r.color_ramp.elements, ('a26a3a', 'c98a50', 'd59a5e')): e.color = lin(c)      # kaynaktaki toprak zemin

# --- leke: yerdeki uzaklık alanı (R: biçim, 0.5'te keskin kesilir; G: dolmanın yumuşak ön kenarı)
X0, X1, Y0, Y1, PX = -2.9, 2.1, -8.6, 2.6, 76; NX, NY = int((X1 - X0) * PX), int((Y1 - Y0) * PX)
IM = bpy.data.images.new('alan', NX, NY, float_buffer=True, is_data=True); GX, GY = np.meshgrid(X0 + (np.arange(NX) + .5) / PX, Y0 + (np.arange(NY) + .5) / PX); GX, GY = GX.astype('f4'), GY.astype('f4'); BUF = np.ones((NY, NX, 4), 'f4')
m = bpy.data.materials.new('leke'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K_ = nt.nodes.new, nt.links.new
e = N('ShaderNodeEmission'); e.inputs[0].default_value = lin('0f0d0a'); t_ = N('ShaderNodeBsdfTransparent'); x = N('ShaderNodeMixShader'); o = N('ShaderNodeOutputMaterial'); tx = N('ShaderNodeTexImage'); tx.image = IM; tx.interpolation = 'Cubic'; tx.extension = 'CLIP'
sp = N('ShaderNodeSeparateColor'); g = N('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; c = N('ShaderNodeMath'); c.operation = 'MULTIPLY'
K_(tx.outputs[0], sp.inputs[0]); K_(sp.outputs[0], g.inputs[0]); K_(g.outputs[0], c.inputs[0]); K_(sp.outputs[1], c.inputs[1]); K_(c.outputs[0], x.inputs[0]); K_(t_.outputs[0], x.inputs[1]); K_(e.outputs[0], x.inputs[2]); K_(x.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'
_m = bpy.data.meshes.new('leke'); _m.from_pydata([(X0, Y0, 0), (X1, Y0, 0), (X1, Y1, 0), (X0, Y1, 0)], [], [(0, 1, 2, 3)]); _m.uv_layers.new().data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); S.koy('leke', _m, m, (0, 0, .008)).visible_shadow = False


def kapsul(d, a, b, ra, rb, k):      # ucu daralan kapsül, yumuşak birleşme (k = dolgu yarıçapı); yalnız çevresindeki pencere hesaplanır
    p = max(ra, rb) + k + .12; i0, i1 = [int(np.clip((v - X0) * PX, 0, NX)) for v in (min(a[0], b[0]) - p, max(a[0], b[0]) + p)]; j0, j1 = [int(np.clip((v - Y0) * PX, 0, NY)) for v in (min(a[1], b[1]) - p, max(a[1], b[1]) + p)]
    if i1 <= i0 or j1 <= j0: return
    w = (slice(j0, j1), slice(i0, i1)); X, Y = GX[w], GY[w]; v = (b[0] - a[0], b[1] - a[1]); u = np.clip(((X - a[0]) * v[0] + (Y - a[1]) * v[1]) / max(v[0] ** 2 + v[1] ** 2, 1e-9), 0, 1)
    q = np.hypot(X - a[0] - v[0] * u, Y - a[1] - v[1] * u) - (ra + (rb - ra) * u); e = d[w]
    if k > 0: h = np.clip(.5 + .5 * (e - q) / k, 0, 1); d[w] = e + (q - e) * h - k * h * (1 - h)
    else: d[w] = np.minimum(e, q)


KEM = [('C_Hips', 'C_Neck', .17, .15), ('C_Neck', 'C_Head*', .10, .125), *[(f'{s}_{a}', f'{s}_{b}', r, q) for s in 'LR' for a, b, r, q in (('UpperArm', 'LowerArm', .085, .07), ('LowerArm', 'Hand', .07, .06), ('Hand', 'Middle3', .06, .04), ('UpperLeg', 'LowerLeg', .12, .09), ('LowerLeg', 'Foot', .09, .07), ('Foot', 'ToeBase*', .075, .06))], *[(a, f'{s}_{b}', .15, r) for s in 'LR' for a, b, r in (('C_Neck', 'UpperArm', .085), ('C_Hips', 'UpperLeg', .12))]]


def nokta(k, ad):
    a = S.kisi[k]; b = a.pose.bones['J_Bip_' + ad.rstrip('*')]; return np.array(a.matrix_world @ (b.tail if ad[-1] == '*' else b.head))


def beden(d, k, boy, kal):      # kemiklerin yerdeki izi; boy: gölgenin uzunluğu (0 = ayak altı), kal: kalınlık
    for a, b, r, q in KEM:
        p, s = nokta(k, a), nokta(k, b); kapsul(d, p[:2] + IZ * max(p[2], 0) * boy, s[:2] + IZ * max(s[2], 0) * boy, r * kal, q * kal, .13 * kal)


def gol(d, k, b):      # iki ayağın altında kalp biçimli göl
    if b < .02: return
    W = [1 - ss(.08, .3, nokta(k, s + '_Foot')[2] - BILEK) for s in 'LR']; F = [(nokta(k, s + '_Foot')[:2] + nokta(k, s + '_ToeBase')[:2]) / 2 for s in 'LR']; o = (F[0] * W[0] + F[1] * W[1]) / max(sum(W), .01)      # havadaki ayağın altında göl olmaz
    y = np.array([0., -1. if k == A else 1.])
    y = np.array([.6, -.8]) if k == A else y      # boyun dilin çıktığı yöne bakar
    for f, v in zip(F, W):
        if v > .05: kapsul(d, f, f + (o - f) * .15, .185 * b * v, .185 * b * v, .2)
    kapsul(d, o, o + y * .36 * b, .15 * b, .06 * b, .18)


Y_ = lambda *P: (lambda u: (1 - u) ** 3 * P[0] + 3 * (1 - u) ** 2 * u * P[1] + 3 * (1 - u) * u ** 2 * P[2] + u ** 3 * P[3])(np.linspace(0, 1, 80)[:, None])
UC = [np.zeros(2)]


def tepe():      # hedefin gölgesinin başı
    h = nokta(B, 'C_Head*'); return h[:2] + IZ * (h[2] - .05)


def alan(t):
    d = np.full_like(GX, 9.); g_ = np.ones_like(GX); UC[0] = tepe(); don = ss(T3 - .1, T3 + .45, t) * (1 - ss(T4 - .15, T4 + .25, t))
    cek = 1 - ss(T0, T1, t) if T0 <= t < T1 else don; top = ss(T0, T1, t) * (1 - ss(T5 - .3, T5, t))
    if T0 <= t < T5: gol(d, A, top)
    if cek > .02: beden(d, A, cek, .6 + .75 * cek if don > 0 else cek)      # kendi gölgesi önce göle çekilir; bağ kurulunca pozunu izleyen loblarla açılır
    yol = Y_(np.array([.16, -.34]), np.array([1.3, -1.75]), UC[0] + (.95, 1.35), UC[0]); uz = np.r_[0, np.cumsum(np.hypot(*np.diff(yol, axis=0).T))]; son = uz[-1] * min(max((t - T1) / (T2 - T1), 0), 1) * (1 - ss(T4 + .1, T5 - .2, t)); bag = ss(T2, T3, t) * (1 - ss(T4, T4 + .3, t))
    if son > .04:
        n = max(int(np.searchsorted(uz, son)), 1); Q = yol[:n + 1].copy(); f = (son - uz[n - 1]) / max(uz[min(n, 79)] - uz[n - 1], 1e-6); Q[-1] = yol[n - 1] + (yol[min(n, 79)] - yol[n - 1]) * f; s = np.r_[uz[:n], son]
        w = (.10 * (1 - s / son) ** .8 + .035 * np.exp(-s / .25)) * (1 - bag) + .115 * bag + .002      # iğne uç; bağ kurulunca kalın şerit
        dl = np.full_like(GX, 9.)
        for i in range(len(Q) - 1): kapsul(dl, Q[i], Q[i + 1], w[i], w[i + 1], 0.)
        h = np.clip(.5 + .5 * (d - dl) / .12, 0, 1); d = d + (dl - d) * h - .12 * h * (1 - h)      # dil göle bir kez kaynaşır
    dol = ss(T2 - .02, T3, t) * (1 - ss(T4 + .1, T4 + .6, t))
    if dol > .005:      # hedefin gölgesi: temas noktasından ayaklara, ön kenarı yumuşak
        b = np.full_like(GX, 9.); beden(b, B, 1., 1. + .35 * don); gol(b, B, ss(.75, 1., dol)); r = 3.1 * dol - .25; u = np.hypot(GX - UC[0][0], GY - UC[0][1]); on = np.clip((r + .45 - u) / .45, 0, 1); on = np.maximum(on * on * (3 - 2 * on), ss(.88, 1., dol))
        icte = b < d; g_ = np.where(icte & (d > 0), on, 1.); h = np.clip(.5 + .5 * (d - b) / .1, 0, 1); d = d + (b - d) * h - .1 * h * (1 - h)
    BUF[..., 0] = np.clip(.5 - d * 3., 0, 1); BUF[..., 1] = g_; IM.pixels.foreach_set(BUF.ravel()); IM.update()
    for k, gizle in ((A, T0 <= t < T5), (B, T3 <= t < T4 + .1)):
        for o in S.kisi[k].parent.children_recursive:
            if o.type == 'MESH': o.visible_shadow = not gizle


# --- beden: kemik yönleriyle poz; mühürde eller iki kemikli çözümle göğüs önünde birleşir
yon = lambda x, y, z: Vector((x, -z, y)).normalized()      # oyun ekseni -> Blender (karakter -Y'ye bakar)
DON = Quaternion((0, 0, 1), math.pi)      # iskeletin kendi uzayı 180 derece dönük; bütün yönler karakterin göründüğü yöne göre yazılır
KB = S.kisi[A].data.bones; REST = {b.name[6:]: (b.matrix_local.to_quaternion(), DON @ (b.tail_local - b.head_local).normalized()) for b in KB}; YR = lambda ad: DON @ KB['J_Bip_' + ad].head_local; BILEK = min(YR('L_Foot').z, YR('R_Foot').z)
for s_ in 'LR':
    for a_, b_ in (('UpperArm', 'LowerArm'), ('LowerArm', 'Hand'), ('Hand', 'Middle1')): REST[f'{s_}_{a_}'] = (REST[f'{s_}_{a_}'][0], (YR(f'{s_}_{b_}') - YR(f'{s_}_{a_}')).normalized())
E = lambda x=0, y=0, z=0: Quaternion((1, 0, 0), R_(x)) @ Quaternion((0, 1, 0), R_(y)) @ Quaternion((0, 0, 1), R_(z))


def coz(s_, fark, dirsek):      # omuza göre el yeri -> üst kol ve ön kol yönü
    a, b = (YR(f'{s_}_LowerArm') - YR(f'{s_}_UpperArm')).length, (YR(f'{s_}_Hand') - YR(f'{s_}_LowerArm')).length; T = Vector(fark); T.x -= YR(f'{s_}_UpperArm').x; n = min(T.length, (a + b) * .995); u = T.normalized(); c = (a * a + n * n - b * b) / (2 * a * n); h = Vector(dirsek); h = (h - u * h.dot(u)).normalized(); e = u * c * a + h * math.sqrt(max(1 - c * c, 0)) * a
    return e.normalized(), (u * n - e).normalized()


def kol(s_, ust, on, el=None, parmak=None):
    P, q_ = {}, Quaternion()
    for ad, h in (('UpperArm', ust), ('LowerArm', on), ('Hand', el or on)): r = REST[f'{s_}_{ad}'][1].rotation_difference(q_.inverted() @ h); P[f'{s_}_{ad}'] = r; q_ = q_ @ r
    x = 1 if s_ == 'L' else -1
    for ad, v in zip(('Index', 'Middle', 'Ring', 'Little', 'Thumb'), parmak or [.25, .25, .3, .3, .1]):
        for i in (1, 2, 3): P[f'{s_}_{ad}{i}'] = Quaternion((0, 0, 1), -x * v * .55) if ad == 'Thumb' else Quaternion((0, 1, 0), x * v * .85)
    return P


def poz(*kollar, **g):
    P = {}
    for k in kollar: P.update(k)
    P.update({k: E(*v) for k, v in g.items()}); return P


BOS = [.25, .3, .35, .4, .1]; AC = dict(L_UpperLeg=(0, -5, 0), R_UpperLeg=(0, 5, 0))
bas = poz(kol('L', yon(.26, -.96, .04), yon(.12, -.97, .2), parmak=BOS), kol('R', yon(-.26, -.96, .04), yon(-.12, -.97, .2), parmak=BOS), **AC)
muhur = poz(kol('L', *coz('L', (.035, -.25, -.13), (.7, .1, -1)), yon(-.35, .75, .55), [1.25, 1.25, 1.25, 1.25, .5]), kol('R', *coz('R', (-.03, -.27, -.11), (-.7, .1, -1)), yon(.35, .92, .2), [0, 0, 1.5, 1.5, .9]), C_Spine=(4, 0, 0), C_Head=(5, 0, 0), **AC)
gard = poz(kol('L', yon(.35, -.78, .5), yon(-.15, .35, .93), parmak=[1.4] * 4 + [.8]), kol('R', yon(-.4, -.9, .1), yon(-.05, .2, .98), parmak=[1.4] * 4 + [.8]), C_Spine=(6, 0, -10), L_UpperLeg=(-14, -5, 0), L_LowerLeg=(16, 0, 0), R_UpperLeg=(12, 7, 0), R_LowerLeg=(8, 0, 0))
irkil = poz(kol('L', yon(.5, -.8, .3), yon(.1, .1, .99), parmak=[.1] * 5), kol('R', yon(-.5, -.8, .3), yon(-.1, -.1, .99), parmak=[.1] * 5), C_Spine=(-6, 0, 0), C_Head=(14, 0, 0), L_UpperLeg=(-6, -5, 0), L_LowerLeg=(8, 0, 0), R_UpperLeg=(4, 6, 0))
kaldir = poz(kol('L', yon(.3, -.95, .1), yon(.1, -.9, .4), parmak=BOS), kol('R', yon(-.75, .62, .15), yon(-.45, .88, .1), parmak=[.05] * 5), C_Spine=(-3, 0, 6), **AC)
egil = poz(kol('L', yon(.12, -.98, .16), yon(.0, -.98, .2), parmak=[.35] * 5), kol('R', yon(-.12, -.98, .16), yon(.0, -.98, .2), parmak=[.35] * 5), C_Hips=(52, 0, 0), C_Spine=(16, 0, 0), C_Head=(-34, 0, 0), R_UpperLeg=(48, 0, 0), R_LowerLeg=(8, 0, 0), L_UpperLeg=(-58, 0, 0), L_LowerLeg=(14, 0, 0), L_Foot=(-8, 0, 0))
for s_ in 'LR':      # eğilince kollar yere doğru sarkar: gövde dönüşü geri alınır
    egil[f'{s_}_UpperArm'] = E(-68) @ egil[f'{s_}_UpperArm']
AN = {A: [(0, bas), (.12, bas), (.45, muhur), (4.3, muhur), (4.7, kaldir), (5.05, kaldir), (5.45, egil), (6.0, egil), (6.35, muhur), (6.9, muhur), (7.3, bas)],
      B: [(0, bas), (.5, bas), (1.0, gard), (T2 + .1, gard), (T2 + .28, irkil), (T3 - .1, irkil), (T3 + .2, muhur), (4.3, muhur), (4.7, kaldir), (5.05, kaldir), (5.45, egil), (6.0, egil), (T4 + .15, egil), (6.65, irkil), (7.2, bas)]}


def bedenler(t):
    for k, P in AN.items():
        i = max(j for j, (u, _) in enumerate(P) if u <= t); j = min(i + 1, len(P) - 1); f = 0. if i == j else ss(P[i][0], P[j][0], t); a = S.kisi[k]
        for b in a.pose.bones:
            n = b.name[6:]
            if n not in REST or not b.name.startswith('J_Bip_'): continue
            q = P[i][1].get(n, Quaternion()).slerp(P[j][1].get(n, Quaternion()), f); m = REST[n][0]; b.rotation_quaternion = m.inverted() @ (DON.inverted() @ q @ DON) @ m
        S.kisi[k].parent.location.z = 0.; bpy.context.view_layer.update(); S.kisi[k].parent.location.z = BILEK - min(nokta(k, s + '_Foot')[2] for s in 'LR')      # basan ayak yerde
    bpy.context.view_layer.update()


# --- kaynaktaki çekim sırası: mühür, ayak yakını, arkadan geniş, hedefe tepeden, ikisi birden
KAM = []
for bit, yer, bak, aci in ((.62, (.9, -3.1, 1.6), (0, 0, 1.2), 38), (1.55, (.45, -1.9, 1.15), (.05, -.24, .16), 42), (2.95, (2.7, 4.9, 3.8), (-.5, -2.5, .35), 48), (4.12, (-.9, -.3, 4.3), (-.45, -5.1, .8), 46), (5.25, (6.0, -3.3, 3.3), (-.55, -3.0, .6), 64), (99, (2.9, -8.3, 2.5), (-.35, -4.1, .35), 50)):
    S.kamera(yer, bak, aci); KAM.append((bit, S.sc.camera))


def efekt(t):
    S.sc.camera = next(k for b, k in KAM if t < b); bedenler(t); alan(t)


if '--alan' in sys.argv:      # lekenin tepeden dökümü
    bedenler(5.7); alan(5.7); I = np.where((BUF[::-1, :, 0] > .5), 1 - BUF[::-1, :, 1], 1.); np.save(OUT + '/kagemane/alan.npy', I); sys.exit()
S.kare.append(efekt)
S.ciz([int(x * FPS) for x in (.5, 1.4, 2.6, 3.2, 3.7, 4.2, 4.9, 5.7)] if sys.argv[-1] == 'pafta' else None)
