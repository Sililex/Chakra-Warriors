"""Hibiki Kane (özgün): her avuç teması hedefe küçük altıgen tunç bir çınlak asar; ritim 2-4-8 katlanır, son itişte bütün çınlaklar
aynı anda çatlar ve ses halkaları dışa açılır. blender -b --python hibiki_kane.py -- pafta|film"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import *
S = Sahne('hibiki_kane', 4.0); D = .62; R = random.Random(41)
A = S.karakter((0, 0, 0), 0.); B = S.karakter((0, -D, 0), math.pi, ('4a2f1a', '7d5630', 'ab8150'), ('2a2f3a', '4b5466', '78849a'))
TUN = ton('tunc', '5e3b17', 'b97c34', 'f0c878'); YES = ton('pas', '1f4a44', '3d8a7c', '8fd6c0'); SES = ton('ses', 'c98a2e', 'ffd98a', 'fff6dc', .3)
# temas anları: 2, 4, 8 (her tur öncekinin yarı aralığında)
AN = [.60, .92] + [1.30 + .16 * i for i in range(4)] + [2.02 + .08 * i for i in range(8)]; SON = 2.95
YER = []
for i in range(len(AN)):
    a = (-1 if i % 2 else 1) * R.uniform(.02, .13); YER.append(Vector((a, -D + .125 + R.uniform(0, .02), 1.0 + (i * .37 % 1) * .36)))


def altigen(ad, r, kal, m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r, depth=kal, rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.name = ad; o.data.materials.append(m); o.modifiers.new('b', 'BEVEL').width = r * .16; return o


CIN = [(altigen('cin%d' % i, .042, .02, TUN), altigen('ic%d' % i, .02, .03, YES)) for i in range(len(AN))]
HAL = []
for i in range(len(AN) + 3):
    bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.035 if i < len(AN) else .013, major_segments=6 if i < len(AN) else 48, minor_segments=6, rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(SES); HAL.append(o)
KIR = []
for i in range(len(AN) * 4):
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=.022, depth=.03); o = bpy.context.object; o.data.materials.append(TUN if i % 3 else YES); KIR.append((o, Vector((R.uniform(-1.5, 1.5), R.uniform(-.2, 1.5), R.uniform(.2, 2.1))), R.uniform(-9, 9)))


def efekt(t):
    for i, ((o, ic), p, a) in enumerate(zip(CIN, YER, AN)):
        k = 0 if t < a or t > SON + .04 else 1 + .5 * max(0, 1 - (t - a) / .12); tit = math.sin(t * 95 + i) * .10 * max(0, (t - SON + .45) / .45) if t > SON - .45 else 0
        for q, y in ((o, 0), (ic, .008)): q.hide_render = k == 0; q.location = p + Vector((0, y, 0)); q.scale = (max(k, .001),) * 3; q.rotation_euler = (math.pi / 2, tit, 0)
        h = HAL[i]; u = (t - a) / .2; h.hide_render = not 0 <= u <= 1; h.location = p + Vector((0, .03 + .1 * max(u, 0), 0)); s_ = .05 + .13 * max(u, .0); h.scale = (s_, s_, s_ * max(.05, 1 - u))
    for j in range(3):
        h = HAL[len(AN) + j]; u = (t - SON - .06 * j) / .5; h.hide_render = not 0 <= u <= 1; h.location = (0, -D + .1 - .5 * max(u, 0), 1.18); s_ = .12 + 1.05 * (1 - (1 - min(max(u, 0), 1)) ** 2.4) * (1 - .22 * j); h.scale = (s_, s_, s_ * max(.05, 1 - u))
    for n, (o, v, w) in enumerate(KIR):
        u = t - SON - .04; o.hide_render = not 0 <= u < 1.0; p = YER[n // 4] + v * max(u, 0) + Vector((0, 0, -4.4)) * max(u, 0) ** 2; p.z = max(p.z, .015); o.location = p; o.rotation_euler = (w * u, w * u * .7, 0)


S.kare.append(efekt)
bas = dict(R_UpperArm=(0, 62, 0), L_UpperArm=(0, -62, 0), R_LowerArm=(0, 0, 0), L_LowerArm=(0, 0, 0), C_Spine=(0, 0, 0))
gard = dict(R_UpperArm=(30, 52, 0), L_UpperArm=(30, -52, 0), R_LowerArm=(66, 0, 30), L_LowerArm=(66, 0, -30), C_Spine=(6, 0, 0))
sag = dict(gard, R_UpperArm=(0, 8, 82), R_LowerArm=(0, 0, 6), C_Spine=(8, 0, 20)); sol = dict(gard, L_UpperArm=(0, -8, -82), L_LowerArm=(0, 0, -6), C_Spine=(8, 0, -20))
S.anahtar(A, 0, **bas); S.anahtar(A, .38, **gard)
def avuc(i):
    """kolun eğimini, avuç çınlağın asılacağı yüksekliğe gelene dek arar; çınlak avucun değdiği yere konur"""
    ad, poz = ('L', sol) if i % 2 else ('R', sag); hz = YER[i].z; en = None
    for e in range(-60, 61, 4):
        v = poz[ad + '_UpperArm']; q = dict(poz, **{ad + '_UpperArm': (e, v[1], v[2])}); eski, S.poz[A] = S.poz[A], [(0, q)]; S._uygula(0); bpy.context.view_layer.update(); h = S.el(A, ad + '_Hand'); S.poz[A] = eski
        if h.y < -.25 and (en is None or abs(h.z - hz) < en[0]): en = (abs(h.z - hz), q, h.copy())
    YER[i].x = max(-.12, min(.12, en[2].x * .7)); YER[i].z = en[2].z; return en[1]


for i, a in enumerate(AN): S.anahtar(A, a, **avuc(i))
S.anahtar(A, 2.72, **dict(gard, C_Spine=(-8, 0, 0))); it = dict(R_UpperArm=(0, 8, 82), L_UpperArm=(0, -8, -82), R_LowerArm=(0, 0, 6), L_LowerArm=(0, 0, -6), C_Spine=(12, 0, 0)); S.anahtar(A, SON - .03, **it); S.anahtar(A, 3.3, **it); S.anahtar(A, 3.85, **bas)
S.anahtar(B, 0, **bas)
for i, a in enumerate(AN): S.anahtar(B, a, **dict(bas, C_Spine=(-2 - i * .5, 0, 5 if i % 2 else -5)))
S.anahtar(B, SON, **dict(bas, C_Spine=(-9, 0, 0))); S.anahtar(B, SON + .14, **dict(bas, C_Spine=(-24, 0, 0), R_UpperArm=(-30, 30, 0), L_UpperArm=(-30, -30, 0))); S.anahtar(B, 3.9, **dict(bas, C_Spine=(10, 0, 0)))


def savrul(t): u = min(max((t - SON) / .45, 0), 1); S.kisi[B].id_data.parent.location.y = -D - 1.1 * (1 - (1 - u) ** 2.6) if S.kisi[B].parent else 0


S.kare.append(savrul)
S.kamera((3.5, .5, 1.6), (0, -D * 1.0, .92), 46)
S.ciz([int(x * FPS) for x in (.4, .94, 1.80, 2.6, 3.06, 3.35)] if sys.argv[-1] == 'pafta' else None)
