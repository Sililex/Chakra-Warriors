# Beş küçük köy klanı (2026-12-25): ortak kurucu + önizleme. Her tekniğin şekli kendi klan betiğinde.
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s101_110_yardim import *


def altigen(boy, r0, r1, uc=0.25, egim=(0, 0), m=6, a=1.0, faz=0.0, oluk=0.0):
    """Köşeli kristal / iğne: tabandan (r0) boya (r1) kadar gövde + eğik kesilmiş uç"""
    y = YA(); hal = []
    for i, (h, r) in enumerate([(0, r0), (boy * 0.45, (r0 + r1) * 0.52), (boy * (1 - uc), r1), (boy, r1 * 0.12)]):
        u = h / boy; hk = []
        for j in range(m):
            t = j / m * math.tau + faz
            rr = r * (1 - oluk * (j % 2))
            kay = (r1 * 0.35 * math.cos(t) if i == 2 else 0)
            hk.append(y.n((math.cos(t) * rr + egim[0] * u * boy, math.sin(t) * rr + egim[1] * u * boy, h + kay), u, 0.8 if i == 3 else 0.15 * (j % 2), faz % 1, a, (u, j / m)))
        hal.append(hk)
    for i in range(3):
        for j in range(m):
            y.F.append((hal[i][j], hal[i][(j + 1) % m], hal[i + 1][(j + 1) % m], hal[i + 1][j]))
    y.F.append(tuple(hal[3])); y.F.append(tuple(reversed(hal[0])))
    return y


def plaka(kenar, kal, kabar=0.0, b=0.5, kiyi=0.8):
    """Kapalı çokgen kenardan ince levha: üst yüz hafif kabarık, kenar G ile işaretli"""
    y = YA(); n = len(kenar); ort = sum((Vector(p) for p in kenar), Vector()) / n
    ic = [y.n(ort + (Vector(p) - ort) * 0.6 + Vector((0, 0, kal + kabar)), 0.4, 0.1, b, 1, (0.4, i / n)) for i, p in enumerate(kenar)]
    dis = [y.n(Vector(p) + Vector((0, 0, kal * 0.7)), 1, kiyi, b, 0.55, (1, i / n)) for i, p in enumerate(kenar)]
    alt = [y.n(Vector(p) * 0.97, 1, kiyi, b, 0.55, (1, i / n)) for i, p in enumerate(kenar)]
    o = y.n(ort + Vector((0, 0, kal + kabar * 1.3)), 0, 0, b, 1, (0, 0.5)); d = y.n(ort, 0, 0, b, 1, (0, 0.5))
    for i in range(n):
        k = (i + 1) % n
        y.F += [(o, ic[i], ic[k]), (ic[i], dis[i], dis[k], ic[k]), (dis[i], alt[i], alt[k], dis[k]), (d, alt[k], alt[i])]
    return y


def onizle(ad, sutun=5, aralik=3.2):
    """Bütün parçaları ızgaraya dizip tek BLENDER görüntüsü"""
    sc = bpy.context.scene; obs = [o for o in sc.objects if o.type == 'MESH']
    for i, o in enumerate(obs):
        g = max(max(o.dimensions), 0.01); s = 2.5 / g; mn = min((v.co.z for v in o.data.vertices)) * s
        orx = sum((Vector(c) for c in o.bound_box), Vector()) / 8 * s
        o.scale = (s, s, s); o.location = ((i % sutun) * aralik - orx.x, -(i // sutun) * aralik - orx.y, -mn)
        f = bpy.data.curves.new(o.name, 'FONT'); f.body = o.name; f.size = 0.32; t = bpy.data.objects.new("y_" + o.name, f)
        t.location = ((i % sutun) * aralik - 1.2, -(i // sutun) * aralik - 1.5, 0.02); sc.collection.objects.link(t)
    st = (len(obs) - 1) // sutun
    cam = bpy.data.objects.new("k", bpy.data.cameras.new("k")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = sutun * aralik + 0.6
    m = Vector(((sutun - 1) * aralik / 2, -st * aralik / 2, 0.4)); cam.location = m + Vector((0, -14, 17)); cam.rotation_euler = (m - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.55, 0.75, 0.88); sh.show_cavity = True; sh.show_shadows = True
    sc.render.resolution_x = 1500; sc.render.resolution_y = int(1500 * ((st + 1) * aralik * 0.95 + 1) / (sutun * aralik + 0.6))
    sc.render.filepath = "D:/Naruto 3D Game/_tmp/klan5/BLENDER_%s.png" % ad; bpy.ops.render.render(write_still=True)
