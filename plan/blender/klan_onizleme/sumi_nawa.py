"""Sumi Nawa (özgün): ayak altından çözülen üç kollu örgü mürekkep halatı yerde koşar, hedefin bileklerini kare düğümle bağlar;
hedef, uygulayanın kol hareketini aynı anda yapar; sonda halat uçtan geriye sökülür. blender -b --python sumi_nawa.py -- pafta|film"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import *
S = Sahne('sumi_nawa', 4.2); D = 6.0
A = S.karakter((0, 0, 0), 0.); B = S.karakter((0, -D, 0), math.pi, ('4a2f1a', '7d5630', 'ab8150'), ('2a2f3a', '4b5466', '78849a'))
KOL = ton('kol', '17122b', '2f2a63', '5a57a6'); DUG = ton('dugum', '6e1712', 'c93a22', 'f0784a', .15); PLK = ton('plaka', '8c6a3a', 'd9b36c', 'f5dda0')
T0, T1, T2, T3 = .55, 1.25, 3.2, 3.9      # çıkış, temas, çözülmeye başlama, bitiş


def yol(u):
    """halatın yerdeki izi: iki yana salınan S, bileklere varırken daralır"""
    k = math.sin(math.pi * min(u * 1.05, 1)); return Vector((math.sin(u * 9.) * .42 * k + math.sin(u * 21.) * .08 * k, -.18 - (D - .5) * u, .05))


def serit(ad, faz):
    c = bpy.data.curves.new(ad, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .045; c.bevel_resolution = 1; sp = c.splines.new('POLY'); sp.points.add(119); c.materials.append(KOL)
    o = bpy.data.objects.new(ad, c); S.sc.collection.objects.link(o); return sp, faz, o


KOLLAR = [serit('kol%d' % i, i * math.tau / 3) for i in range(3)]
BAG = []
for i, z in enumerate((.10, .22, .34)):      # bileklerin çevresindeki sarımlar
    for x in (-.11, .11):
        bpy.ops.mesh.primitive_torus_add(major_radius=.1, minor_radius=.032, major_segments=20, minor_segments=8, location=(x, -D, z)); o = bpy.context.object; o.data.materials.append(KOL); BAG.append((o, i))
bpy.ops.mesh.primitive_cube_add(size=.2, location=(0, -D + .2, .22)); DG = bpy.context.object; DG.data.materials.append(DUG); DG.rotation_euler = (0, math.radians(45), 0); DG.modifiers.new('b', 'BEVEL').width = .035
bpy.ops.mesh.primitive_cylinder_add(radius=.075, depth=.05, vertices=6, location=(0, -D + .33, .22), rotation=(math.pi / 2, 0, 0)); PL = bpy.context.object; PL.data.materials.append(PLK)


def efekt(t):
    uc = min(max((t - T0) / (T1 - T0), 0), 1) ** .8; ger = min(max((t - T2) / (T3 - T2), 0), 1); son = uc * (1 - ger ** 1.4)
    for sp, faz, o in KOLLAR:
        o.hide_render = son < .01
        for i, p in enumerate(sp.points):
            u = son * i / 119; q = yol(u); a = u * 62 + faz; g = .075 * min(1, u * 14 + .15) * (1 + 1.6 * ger); inc = min(1, (son - u) * 16 + .12)
            p.co = (q.x + math.cos(a) * g, q.y, q.z + (math.sin(a) + 1) * g * .75, 1); p.radius = inc * (1 - .5 * ger)
    for o, i in BAG:
        k = min(max((t - T1 - i * .05) / .16, 0), 1) * (1 - min(max((t - T2 + .05 * i) / .3, 0), 1)); o.hide_render = k < .02; o.scale = (2.2 - 1.2 * k,) * 2 + (1,)
    k = min(max((t - T1 - .12) / .1, 0), 1) * (1 - min(max((t - T2) / .22, 0), 1)); s = k * (1 + .35 * math.sin(min(max((t - T1 - .12) / .3, 0), 1) * math.pi))
    for o in (DG, PL): o.hide_render = k < .02; o.scale = (max(s, .001),) * 3


S.kare.append(efekt)
bas = dict(R_UpperArm=(0, 62, 0), L_UpperArm=(0, -62, 0), C_Spine=(0, 0, 0), R_LowerArm=(0, 0, 0), L_LowerArm=(0, 0, 0), C_Hips=(0, 0, 0))
hazir = dict(R_UpperArm=(38, 58, 0), L_UpperArm=(38, -58, 0), R_LowerArm=(58, 0, 34), L_LowerArm=(58, 0, -34), C_Spine=(12, 0, 0), C_Hips=(0, 0, 0))
kaldir = dict(R_UpperArm=(20, -28, 0), L_UpperArm=(30, -56, 0), R_LowerArm=(0, -44, 0), L_LowerArm=(40, 0, -20), C_Spine=(-4, 0, 8), C_Hips=(0, 0, 0))
S.anahtar(A, 0, **bas); S.anahtar(A, .4, **hazir); S.anahtar(A, 1.7, **hazir); S.anahtar(A, 2.15, **kaldir); S.anahtar(A, 3.1, **kaldir); S.anahtar(A, 3.7, **bas)
irkil = dict(bas, C_Spine=(-9, 0, 0), R_UpperArm=(-14, 50, 0), L_UpperArm=(-14, -50, 0))
S.anahtar(B, 0, **bas); S.anahtar(B, T1, **bas); S.anahtar(B, T1 + .14, **irkil); S.anahtar(B, 1.7, **hazir); S.anahtar(B, 2.15, **kaldir); S.anahtar(B, 3.1, **kaldir); S.anahtar(B, 3.35, **irkil); S.anahtar(B, 3.9, **bas)
S.kamera((7.4, -D * .5 + 1.2, 2.7), (0, -D * .5, .72), 56)
S.ciz([int(x * FPS) for x in (.4, 1.0, 1.42, 2.6, 3.55)] if sys.argv[-1] == 'pafta' else None)
