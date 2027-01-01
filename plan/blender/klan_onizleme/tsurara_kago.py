"""Tsurara Kago (özgün): hedefin çevresinde sırayla yükselen, sepet gibi içe eğilen on bir buz kaburga; tepede açık boğaz. Kaburgalardan
iğneler kopup içeri yağar, sonda kaburgalar kökünden eriyip içe çöker. blender -b --python tsurara_kago.py -- pafta|film"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import *
S = Sahne('tsurara_kago', 4.6); D = 4.2; R = random.Random(77); M = Vector((0, -D, 0))
A = S.karakter((0, 0, 0), 0.); B = S.karakter((0, -D, 0), math.pi, ('4a2f1a', '7d5630', 'ab8150'), ('2a2f3a', '4b5466', '78849a'))
BUZ = ton('buz', '1d3f63', '6fb7b5', 'd8f5ec', .05); KOR = ton('kehribar', 'a35a16', 'f2a53a', 'ffe2a0', .25); KIR = ton('kiragi', '7fb0b8', 'cfeae6', 'ffffff')
N = 11; T0, TI, TC = .75, 1.75, 3.35      # ilk kaburga, iğne yağmuru, çöküş


def kaburga(i):
    """köşeli kesitli, dıştan kalkıp içe kıvrılan sarkıt; ucu tepede boğaz bırakır"""
    a = math.tau * i / N + R.uniform(-.06, .06); boy = R.uniform(2.35, 2.8); K_ = 9; V_, F_ = [], []; kal = R.uniform(.15, .2)
    for k in range(K_ + 1):
        u = k / K_; r = 1.32 + .26 * math.sin(u * math.pi * .8) - 1.02 * u ** 2.2; w = kal * (1 - u) ** .7 + .008; z = boy * u
        for c in range(5):
            b = c * math.tau / 5 + .5 * u; V_.append((r + math.cos(b) * w, math.sin(b) * w * (1.25 if c % 2 else .8), z))
    for k in range(K_):
        for c in range(5): F_.append((k * 5 + c, k * 5 + (c + 1) % 5, k * 5 + 5 + (c + 1) % 5, k * 5 + 5 + c))
    me = bpy.data.meshes.new('kab'); me.from_pydata(V_, [], F_); o = S.koy('kab%d' % i, me, BUZ); me.materials.append(KOR)
    for c in (0, 2):   # ışığın kırıldığı ince kehribar damar: uca doğru incelen şerit
        W_, Q_ = [], []
        for k in range(1, K_ - 1):
            p, q = Vector(V_[k * 5 + c]), Vector(V_[k * 5 + c + 1]); m = (p + q) / 2; n = Vector((m.x - (1.32 + .26 * math.sin(k / K_ * math.pi * .8) - 1.02 * (k / K_) ** 2.2), m.y, 0)).normalized() * .006; g = .13 * math.sin(math.pi * (k - 1) / (K_ - 3))
            W_ += [tuple(m + (p - q) * g + n), tuple(m - (p - q) * g + n)]
        for k in range(K_ - 3): Q_.append((k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2))
        dm = bpy.data.meshes.new('damar'); dm.from_pydata(W_, [], Q_); do = S.koy('damar', dm, KOR); do.parent = o
    o.location = M; o.rotation_euler = (0, 0, a); return o, a, boy, T0 + .055 * ((i * 4) % N)


KAB = [kaburga(i) for i in range(N)]; OT = []
for i, (o, a, boy, t0) in enumerate(KAB):   # dipte kırağı otu
    for j in range(5):
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=.028, depth=R.uniform(.14, .3)); q = bpy.context.object; q.data.materials.append(KIR); b = a + R.uniform(-.2, .2); r = 1.42 + R.uniform(-.1, .24)
        q.location = M + Vector((math.cos(b) * r, math.sin(b) * r, .07)); q.rotation_euler = (R.uniform(-.5, .5), R.uniform(-.5, .5), 0); OT.append((q, t0))
IGN = []
for i in range(44):
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=.02, depth=.3); q = bpy.context.object; q.data.materials.append(BUZ if i % 4 else KOR); k = R.randrange(N); u = R.uniform(.45, .8); r = 1.2 - .55 * u
    p = M + Vector((math.cos(KAB[k][1]) * r, math.sin(KAB[k][1]) * r, KAB[k][2] * u)); h = M + Vector((R.gauss(0, .3), R.gauss(0, .3), 0)); IGN.append((q, p, h, TI + i * .026)); q.rotation_euler = (h - p).to_track_quat('Z', 'Y').to_euler()
_n = 132; _r = [1.5 + .16 * math.sin(i * .9) + (R.uniform(.25, .85) if i % 3 == 0 else R.uniform(-.12, .06)) for i in range(_n)]   # kırağı: dışa çatallanan iğne iğne kenar
_m = bpy.data.meshes.new('kiragi'); _m.from_pydata([(0, 0, 0)] + [(math.cos(i * math.tau / _n) * r, math.sin(i * math.tau / _n) * r, 0) for i, r in enumerate(_r)], [], [(0, i + 1, (i + 1) % _n + 1) for i in range(_n)]); BZ = S.koy('kiragi', _m, KIR, M + Vector((0, 0, .012)))


def efekt(t):
    for o, a, boy, t0 in KAB:
        u = min(max((t - t0) / .2, 0), 1); s = (1 - (1 - u) ** 3) * (1 + .10 * math.sin(min(max((t - t0 - .2) / .22, 0), 1) * math.pi)); c = min(max((t - TC - (t0 - T0) * .35) / .6, 0), 1)
        o.hide_render = s < .01 or c >= 1
        for q in o.children: q.hide_render = o.hide_render
        o.scale = (1 - .35 * c, 1 - .35 * c, max(s * (1 - c ** 1.6), .001)); o.rotation_euler = (0, -c * .55, a)
    for q, t0 in OT:
        u = min(max((t - t0 - .12) / .16, 0), 1) * (1 - min(max((t - TC - .3) / .5, 0), 1)); q.hide_render = u < .02; q.scale = (max(u, .001),) * 3
    for q, p, h, t0 in IGN:
        u = (t - t0) / .17; q.hide_render = t < t0 - .25 or t > TC + .25; g = min(max((t - t0 + .25) / .2, 0), 1); q.scale = (g, g, max(g, .001)); e = min(max(u, 0), 1); q.location = p.lerp(h + Vector((0, 0, .1)), e * e)
    u = min(max((t - T0 + .2) / .5, 0), 1); c = min(max((t - TC - .5) / .6, 0), 1); s = u * (1 - .85 * c); BZ.hide_render = s < .02 or c >= 1; BZ.scale = (max(s, .001),) * 2 + (1,)


S.kare.append(efekt)
bas = dict(R_UpperArm=(0, 62, 0), L_UpperArm=(0, -62, 0), R_LowerArm=(0, 0, 0), L_LowerArm=(0, 0, 0), C_Spine=(0, 0, 0))
cek = dict(R_UpperArm=(30, 52, 0), L_UpperArm=(30, -52, 0), R_LowerArm=(66, 0, 30), L_LowerArm=(66, 0, -30), C_Spine=(16, 0, 0))
ac = dict(R_UpperArm=(0, -22, 30), L_UpperArm=(0, 22, -30), R_LowerArm=(0, -30, 0), L_LowerArm=(0, 30, 0), C_Spine=(-8, 0, 0)); kap = dict(R_UpperArm=(0, 10, 78), L_UpperArm=(0, -10, -78), R_LowerArm=(0, 0, 14), L_LowerArm=(0, 0, -14), C_Spine=(8, 0, 0))
S.anahtar(A, 0, **bas); S.anahtar(A, .5, **cek); S.anahtar(A, .85, **ac); S.anahtar(A, 1.5, **ac); S.anahtar(A, TI, **kap); S.anahtar(A, 3.2, **kap); S.anahtar(A, 3.9, **bas)
bak = dict(bas, C_Spine=(-14, 0, 0), R_UpperArm=(0, 30, 20), L_UpperArm=(0, -30, -20)); ort = dict(R_UpperArm=(0, -40, 40), L_UpperArm=(0, 40, -40), R_LowerArm=(0, -70, 0), L_LowerArm=(0, 70, 0), C_Spine=(20, 0, 0))
S.anahtar(B, 0, **bas); S.anahtar(B, .85, **bas); S.anahtar(B, 1.2, **bak); S.anahtar(B, TI, **bak); S.anahtar(B, TI + .2, **ort); S.anahtar(B, 3.3, **ort); S.anahtar(B, 4.2, **dict(bas, C_Spine=(14, 0, 0)))
S.kamera((6.3, .2, 2.6), (0, -D * .62, 1.05), 52)
S.ciz([int(x * FPS) for x in (.5, 1.02, 1.6, 2.3, 3.7, 4.05)] if sys.argv[-1] == 'pafta' else None)
