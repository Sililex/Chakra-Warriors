"""Kuchiki Sanshō (özgün): topraktan tahta tahta örülen dev semender; yassı kürek kafa, tekne kaburgası gövde, sırtında yosun, karnında
özsu feneri. Kök bıyıkları toprağa dalıp hedefin chakrasını emer, fener dolar; sonda tahtalar ayrılıp filize döner. -- pafta|film"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import *
S = Sahne('kuchiki_sansho', 5.6); R = random.Random(19); HD = Vector((0, -7.6, 0))
A = S.karakter((0, 1.2, 0), 0.); B = S.karakter(tuple(HD), math.pi, ('4a2f1a', '7d5630', 'ab8150'), ('2a2f3a', '4b5466', '78849a'))
CEV = ton('ceviz', '2b1a12', '5a3a26', '8a6242'); SED = ton('sedir', '4f1f14', '9a4a2c', 'd07f50'); YOS = ton('yosun', '2c4420', '5f8a35', 'a2c862'); OZS = ton('ozsu', '3f8f2a', '9be04a', 'ecffb0', .5); GOZ = ton('goz', '9a5a10', 'f4b23a', 'fff0b8', .4)
KX, BOY = 2.6, 6.2; TB, TS, TC = .7, 1.95, 4.2      # gövde yana kayık durur (uygulayan arkada görünsün); doğuş, emiş, çözülme


def omurga(u, t=0.):   # u: 0 burun .. 1 kuyruk ucu
    return Vector((-KX + .55 * math.sin(u * 5.2 + .4) * u + .10 * math.sin(t * 2.4 - u * 5) * u, -4.4 + BOY * u, .92 - .34 * u + .1 * math.sin(u * 6)))


def yari(u):   # (yarı en, yarı boy): yassı geniş kafa, dar boyun, şiş karın, yanlardan basık kuyruk
    P = [(0, .52, .10), (.05, .92, .24), (.15, 1.0, .36), (.24, .58, .36), (.42, .92, .62), (.58, .62, .46), (.72, .27, .40), (.88, .10, .44), (1, .03, .10)]
    for (a, b, c), (d, e, f) in zip(P, P[1:]):
        if u <= d: k = (u - a) / (d - a); k = k * k * (3 - 2 * k); return b + (e - b) * k, c + (f - c) * k
    return P[-1][1:]


def tahta(b, e, k, m, ad='t'):   # boyu x, eni y, kalınlığı z; kenarı pahlı tek tahta
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = ad; o.scale = (b, e, k); bpy.ops.object.transform_apply(scale=True); o.modifiers.new('p', 'BEVEL').width = min(e, k) * .3; o.data.materials.append(m); o.rotation_mode = 'QUATERNION'; return o


PAR = []; NB, NC = 15, 14
for i in range(NB):
    u = (i + .5) / NB; w, h = yari(u)
    for c in range(NC):
        a = math.tau * (c + .5 * (i % 2)) / NC; cx, cz = math.cos(a), math.sin(a)
        if .33 < u < .53 and cx < .1 and cz < .3: continue      # kameraya bakan karın açık: kaburgaların ardında fener görünür
        cevre = math.tau * math.sqrt((w * w + h * h) / 2) / NC; m = YOS if cz > .72 and R.random() < .6 else SED if (i + c) % 5 == 0 else CEV
        PAR.append((tahta(BOY / NB * R.uniform(1.6, 2.0), max(cevre * 1.06, .05), .045, m), u, a, w, h, R.uniform(0, .35), Vector((R.uniform(-1.6, 1.6), R.uniform(-.8, .8), R.uniform(.4, 2.2)))))
BAC = []      # bacak: omuz -> dirsek -> ayak, her parça iki ucu arasına gerilir; ayakta üç kök parmak
for u, y in ((.25, -1), (.25, 1), (.57, -1), (.57, 1)):
    for k in range(5): BAC.append((tahta(1, (.30, .24, .13, .13, .13)[k], (.26, .2, .1, .1, .1)[k], CEV if k != 1 else SED), u, y, k))
KAB = []
for u in (.35, .39, .43, .47, .51):      # açık karnın tekne kaburgaları
    c = bpy.data.curves.new('kab', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .045; c.bevel_resolution = 1; sp = c.splines.new('POLY'); sp.points.add(13); c.materials.append(SED); o = bpy.data.objects.new('kab', c); S.sc.collection.objects.link(o); KAB.append((sp, o, u))
CENE = [tahta(1.25, .26, .07, SED if q % 2 else CEV) for q in range(6)]      # alt çene: hafif aralık ağız
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); FEN = bpy.context.object; FEN.data.materials.append(OZS); GZ = []
for y in (-1, 1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=.15); o = bpy.context.object; o.data.materials.append(GOZ); GZ.append((o, y))
BIY = []
for i in range(6):
    c = bpy.data.curves.new('biyik', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .06; c.bevel_resolution = 1; sp = c.splines.new('POLY'); sp.points.add(47); c.materials.append(SED); o = bpy.data.objects.new('biyik', c); S.sc.collection.objects.link(o); BIY.append((sp, o, i))
DAM = []
for i in range(18):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.075); o = bpy.context.object; o.data.materials.append(OZS); DAM.append((o, i % 6, i * .11))
FIL = []
for i in range(16):
    bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=.07, depth=.34); o = bpy.context.object; o.data.materials.append(YOS); u = R.uniform(.05, .9); p = omurga(u); o.location = (p.x + R.uniform(-.8, .8), p.y, .15); FIL.append((o, R.uniform(0, .3)))


def biyik(i, s, t):   # burundan çıkar, toprağa dalar, hedefin ayağında yüzeye çıkıp bacağına sarılır
    b = omurga(.02, t) + Vector(((i - 2.5) * .16, -.05, -.05)); g = Vector((-KX * .75 + (i - 2.5) * .22, -5.5, 0)); q = HD + Vector((-.35 + .02 * i, .12 * (i - 2.5), 0))
    if s < .35: k = s / .35; return b.lerp(g, k) + Vector((0, -.15 * math.sin(k * math.pi), .55 * math.sin(k * math.pi) - .10 * k))
    if s < .72: k = (s - .35) / .37; p = g.lerp(q, k); p.z = -.12 + .26 * max(0, math.sin(k * math.pi * 3 + i)); return p
    k = (s - .72) / .28; a = math.pi + k * 7.5 + i; r = .36 - .17 * min(1, k * 3); return HD + Vector((math.cos(a) * r, math.sin(a) * r, .02 + k * (.35 + .1 * i)))


def efekt(t):
    dol = min(max((t - TS - .4) / 1.5, 0), 1); don = min(max((t - TC) / 1.1, 0), 1)
    for o, u, a, w, h, g, sv in PAR:
        k = min(max((t - TB - u * .55 - g * .4) / .32, 0), 1); k = 1 - (1 - k) ** 3; c = min(max((t - TC - g - (1 - u) * .25) / .6, 0), 1); p0 = omurga(u, t); t_ = (omurga(min(u + .02, 1), t) - omurga(max(u - .02, 0), t)).normalized(); ya = Vector((0, 0, 1)).cross(t_).normalized(); yu = t_.cross(ya)
        ns = 1 + .035 * dol * math.sin(t * 7) * (1 if .3 < u < .6 else 0); n = (ya * math.cos(a) / max(w, .05) + yu * math.sin(a) / max(h, .05)).normalized(); p = p0 + (ya * math.cos(a) * w + yu * math.sin(a) * h) * ns
        o.hide_render = k < .02 or c >= 1; q = p - Vector((0, 0, (1 - k) * (p.z + .5))) + sv * c * .7 - Vector((0, 0, 2.2 * c * c)); q.z = max(q.z, -.3 if k < 1 else .03); o.location = q; e = t_.cross(n) * -1
        o.rotation_quaternion = Matrix((t_, n.cross(t_), n)).transposed().to_quaternion() @ Quaternion((1, .4, 0), c * 2.6); o.scale = (k * (1 - c * .7),) * 3
    for o, u, y, i in BAC:
        k = min(max((t - TB - .5 - .07 * i) / .3, 0), 1); c = min(max((t - TC - .15) / .6, 0), 1); w, h = yari(u); p = omurga(u, t); om = Vector((p.x + y * w * .72, p.y, p.z - .08)); di = Vector((p.x + y * (w + .52), p.y + .12, .62)); ay = Vector((p.x + y * (w + .78), p.y - .22, .10))
        a_, b_ = [(om, di), (di, ay), (ay, ay + Vector((y * .30, -.26, -.04))), (ay, ay + Vector((y * .06, -.42, -.04))), (ay, ay + Vector((y * .40, .02, -.04)))][i]; v = b_ - a_; o.hide_render = k < .02 or c >= 1
        o.location = (a_ + b_) / 2 - Vector((0, 0, .5 * c)); o.rotation_quaternion = v.to_track_quat('X', 'Z'); o.scale = (v.length * 1.16 * k * (1 - .7 * c), k * (1 - .7 * c), k * (1 - .7 * c))
    for sp, o, u in KAB:
        k = min(max((t - TB - .6) / .4, 0), 1); c = min(max((t - TC - .1) / .45, 0), 1); w, h = yari(u); p = omurga(u, t); o.hide_render = k < .02 or c >= 1
        for q, pt in enumerate(sp.points): a = math.radians(28 - 135 * q / 13 * k); pt.co = (p.x + math.cos(a) * w * (1 - .5 * c), p.y, p.z + math.sin(a) * h - .5 * c, 1)
    for q, o in enumerate(CENE):
        k = min(max((t - TB - .15 - .03 * q) / .3, 0), 1); c = min(max((t - TC - .2) / .5, 0), 1); p = omurga(.10, t); o.hide_render = k < .02 or c >= 1; y = (q - 2.5) * .27; ac = .16 + .05 * math.sin(t * 3); o.location = (p.x + y, p.y + .05 + abs(y) * .22, p.z - .40 - .9 * c); o.rotation_quaternion = Quaternion((1, 0, 0), ac) @ Quaternion((0, 0, 1), math.pi / 2 + y * .22); o.scale = (k * (1 - c),) * 3
    p = omurga(.44, t); k = min(max((t - TB - .7) / .4, 0), 1) * (1 - don); s = (.22 + .34 * dol) * k * (1 + .06 * math.sin(t * 9) * dol); FEN.location = (p.x + .22, p.y, p.z - .06); FEN.scale = (max(s, .001), max(s * 1.25, .001), max(s, .001)); FEN.hide_render = k < .02
    for o, y in GZ: q = omurga(.09, t); k = min(max((t - TB - .45) / .2, 0), 1) * (1 - min(don * 2, 1)); o.location = (q.x + y * .66, q.y, q.z + .27); o.scale = (max(k, .001),) * 3; o.hide_render = k < .02
    bu = min(max((t - TS) / .55, 0), 1); bg = min(max((t - TC) / .5, 0), 1); son = bu * (1 - bg)
    for sp, o, i in BIY:
        o.hide_render = son < .01
        for j, q in enumerate(sp.points): s = son * j / 47; v = biyik(i, s, t); q.co = (*v, 1); q.radius = min(1, (son - s) * 9 + .15)
    for o, i, f in DAM:
        a = t - TS - .6 - f; s = 1 - (a * .75 % 1); o.hide_render = a < 0 or t > TC - .1; v = biyik(i, max(min(s, 1), 0), t); o.location = v + Vector((0, 0, .07))
    for o, f in FIL: k = min(max((t - TC - .55 - f) / .35, 0), 1); o.hide_render = k < .02; o.scale = (k, k, max(k, .001))


S.kare.append(efekt)
bas = dict(R_UpperArm=(0, 62, 0), L_UpperArm=(0, -62, 0), R_LowerArm=(0, 0, 0), L_LowerArm=(0, 0, 0), C_Spine=(0, 0, 0))
yer = dict(R_UpperArm=(40, 58, 0), L_UpperArm=(40, -58, 0), R_LowerArm=(20, 0, 0), L_LowerArm=(20, 0, 0), C_Spine=(34, 0, 0)); kal = dict(R_UpperArm=(0, -30, 30), L_UpperArm=(0, 30, -30), R_LowerArm=(0, -20, 0), L_LowerArm=(0, 20, 0), C_Spine=(-8, 0, 0))
S.anahtar(A, 0, **bas); S.anahtar(A, .5, **yer); S.anahtar(A, .8, **yer); S.anahtar(A, 1.6, **kal); S.anahtar(A, 4.1, **kal); S.anahtar(A, 4.8, **bas)
yor = dict(bas, C_Spine=(38, 0, 0), R_UpperArm=(24, 60, 0), L_UpperArm=(24, -60, 0))
S.anahtar(B, 0, **bas); S.anahtar(B, TS + .45, **bas); S.anahtar(B, TS + .7, **dict(bas, C_Spine=(-16, 0, 0), R_UpperArm=(0, 20, 0), L_UpperArm=(0, -20, 0))); S.anahtar(B, 4., **yor); S.anahtar(B, 5.6, **yor)
S.kamera((10.2, -5.6, 4.3), (-1.2, -3.2, .75), 50)
S.ciz([int(x * FPS) for x in (.5, 1.25, 1.9, 2.75, 4.0, 4.65)] if sys.argv[-1] == 'pafta' else None)
