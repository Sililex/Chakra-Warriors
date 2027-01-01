"""İç mekân (oda) asset yardımcıları — asset_kit ve _prop_anim'in üstüne; ikisini de DEĞİŞTİRMEZ.

Koordinat (oyunla birebir): orijin = giriş kapısı eşiğinin ortası (zemin üstü z=0). Oda +Y yönünde (oyunda d = Blender y),
x sağ-sol (oyundaki x), z yukarı. glTF'e Y-up aktarılınca (x, z, -y) olur = interiors.gd L(x, y, d) = origin + (x, y, -d).
Kabuk interiors.gd shell() ile aynı: duvar kalınlığı 0,2 dışarıda, ön duvar y -0,2..0, kapı boşluğu 1,8 x 2,4.

Hareket: tüm asılı parçalar tek armature + tek aksiyon "<asset>_loop" (Mover). Görüntü: finish_interior (içeriden 3 kamera +
tavansız kuş bakışı, 4 sn 60 FPS içeride dolaşan video).
"""
import sys, os, math, json, struct, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K
import _prop_anim as A

FONT = r"C:\Windows\Fonts\YuGothB.ttc"
HIDE_TOP = []      # kuş bakışı görüntüde gizlenecek nesneler (tavan, ön duvar, tavan kirişleri)
_font = [None]


def reset():
    K.reset()
    HIDE_TOP.clear()


def colonly(root, name, center, size, rot=(0, 0, 0)):
    o = K.box(root, name, center, size, None, rot=rot)
    o.name = name + "-colonly"
    return o


# ------------------------------------------------------------------ kabuk
def shell(root, W, D, H, m_wall, m_floor, m_ceil, m_wood, door_w=1.8, door_h=2.4, floor_boards=True, posts=True,
          beams=True, m_floor2=None):
    T = 0.2
    K.box(root, "floor_slab", (0, D / 2, -0.1), (W + 2 * T, D + 2 * T, 0.2), m_floor, col=True)
    if floor_boards:   # tahta döşeme şeritleri (gerçek 3B, 1 cm kabarık)
        n = max(1, int(W / 0.3))
        for i in range(n):
            x = -W / 2 + (i + 0.5) * W / n
            K.box(root, "board_%d" % i, (x, D / 2, 0.004), (W / n - 0.012, D, 0.008), m_floor2 if (m_floor2 and i % 2) else m_floor)
    K.box(root, "wall_L", (-W / 2 - T / 2, D / 2, H / 2), (T, D + 2 * T, H), m_wall, col=True)
    K.box(root, "wall_R", (W / 2 + T / 2, D / 2, H / 2), (T, D + 2 * T, H), m_wall, col=True)
    K.box(root, "wall_B", (0, D + T / 2, H / 2), (W + 2 * T, T, H), m_wall, col=True)
    fw = (W - door_w) / 2
    for s in (-1, 1):
        HIDE_TOP.append(K.box(root, "front_%d" % s, (s * (door_w / 2 + fw / 2 + T / 2), -T / 2, H / 2), (fw + T, T, H), m_wall, col=True))
    HIDE_TOP.append(K.box(root, "front_top", (0, -T / 2, (H + door_h) / 2), (door_w, T, H - door_h), m_wall, col=True))
    HIDE_TOP.append(K.box(root, "ceiling", (0, D / 2, H + 0.1), (W + 2 * T, D + 2 * T, 0.2), m_ceil, col=True))
    # kapı kasası (iç yüzde)
    for s in (-1, 1):
        HIDE_TOP.append(K.box(root, "door_post_%d" % s, (s * (door_w / 2 + 0.06), 0.0, door_h / 2), (0.12, 0.3, door_h), m_wood))
    HIDE_TOP.append(K.box(root, "door_head", (0, 0.0, door_h + 0.06), (door_w + 0.24, 0.3, 0.12), m_wood))
    # kapının dışı: açık renk gün ışığı (siyah boşluk olmasın)
    m_out = K.mat("M_outside_glow", (0.95, 0.92, 0.82), emit=(0.95, 0.92, 0.82))
    HIDE_TOP.append(K.box(root, "door_outside", (0, -0.45, door_h / 2), (door_w + 0.4, 0.02, door_h + 0.2), m_out))
    if posts:   # dikmeler + nageshi (kapı üstü pervaz) + süpürgelik
        for s in (-1, 1):
            ks = [i * 2.5 for i in range(int(D / 2.5) + 1) if i * 2.5 < D - 1.0] + [D]
            for k in ks:
                K.box(root, "post_%d_%d" % (s, int(k * 10)), (s * (W / 2 - 0.07), min(max(k, 0.07), D - 0.07), H / 2), (0.14, 0.14, H), m_wood)
            K.box(root, "nageshi_%d" % s, (s * (W / 2 - 0.025), D / 2, 2.2), (0.05, D, 0.11), m_wood)
            K.box(root, "base_%d" % s, (s * (W / 2 - 0.02), D / 2, 0.06), (0.04, D, 0.12), m_wood)
        K.box(root, "nageshi_B", (0, D - 0.025, 2.2), (W, 0.05, 0.11), m_wood)
        K.box(root, "base_B", (0, D - 0.02, 0.06), (W, 0.04, 0.12), m_wood)
    if beams:
        k = 0.4
        i = 0
        while k < D:
            HIDE_TOP.append(K.box(root, "beam_%d" % i, (0, k, H - 0.11), (W, 0.2, 0.22), m_wood))
            k += 2.2; i += 1
        # tavan çıtaları (sao-buchi): kirişlere dik ince çıtalar
        n = int(W / 0.45)
        for j in range(n):
            HIDE_TOP.append(K.box(root, "batten_%d" % j, (-W / 2 + (j + 0.5) * W / n, D / 2, H - 0.015), (0.035, D, 0.03), m_wood))


def shoji_window(root, name, center, w, h, axis, m_frame, m_paper_glow, cols=3, rows=4, depth=0.05):
    """Dışa bakan shoji pencere: parlak kâğıt + kumiko ızgara + pervaz. axis 'X' = duvar X boyunca (arka/ön duvar),
    'Y' = yan duvar. center iç yüz üstünde."""
    cx, cy, cz = center
    if axis == 'X':
        K.box(root, name + "_paper", (cx, cy, cz), (w, 0.02, h), m_paper_glow)
        sgn = -1 if cy > 0 else 1
        fy = cy + sgn * 0.025
        for i in range(cols + 1):
            K.box(root, "%s_v%d" % (name, i), (cx - w / 2 + w * i / cols, fy, cz), (0.035 if 0 < i < cols else 0.07, depth, h + 0.07), m_frame)
        for j in range(rows + 1):
            K.box(root, "%s_h%d" % (name, j), (cx, fy, cz - h / 2 + h * j / rows), (w, depth, 0.035 if 0 < j < rows else 0.07), m_frame)
        K.box(root, name + "_sill", (cx, fy + sgn * 0.03, cz - h / 2 - 0.05), (w + 0.16, 0.1, 0.04), m_frame)
    else:
        K.box(root, name + "_paper", (cx, cy, cz), (0.02, w, h), m_paper_glow)
        sgn = -1 if cx > 0 else 1
        fx = cx + sgn * 0.025
        for i in range(cols + 1):
            K.box(root, "%s_v%d" % (name, i), (fx, cy - w / 2 + w * i / cols, cz), (depth, 0.035 if 0 < i < cols else 0.07, h + 0.07), m_frame)
        for j in range(rows + 1):
            K.box(root, "%s_h%d" % (name, j), (fx, cy, cz - h / 2 + h * j / rows), (depth, w, 0.035 if 0 < j < rows else 0.07), m_frame)
        K.box(root, name + "_sill", (fx + sgn * 0.03, cy, cz - h / 2 - 0.05), (0.1, w + 0.16, 0.04), m_frame)


def glass_window(root, name, center, w, h, axis, m_frame, m_sky, panes=2, mullion=0.06):
    """Camlı pencere (dışı açık gök rengi parlak düzlem) + kasa + orta kayıt."""
    cx, cy, cz = center
    if axis == 'X':
        K.box(root, name + "_sky", (cx, cy, cz), (w, 0.02, h), m_sky)
        sgn = -1 if cy > 0 else 1
        fy = cy + sgn * 0.03
        for i in range(panes + 1):
            K.box(root, "%s_v%d" % (name, i), (cx - w / 2 + w * i / panes, fy, cz), (mullion, 0.07, h + mullion), m_frame)
        for z in (cz - h / 2, cz + h / 2):
            K.box(root, "%s_h%d" % (name, int(z * 100)), (cx, fy, z), (w + mullion, 0.07, mullion), m_frame)
        K.box(root, name + "_sill", (cx, fy + sgn * 0.06, cz - h / 2 - 0.03), (w + 0.2, 0.16, 0.04), m_frame)
    else:
        K.box(root, name + "_sky", (cx, cy, cz), (0.02, w, h), m_sky)
        sgn = -1 if cx > 0 else 1
        fx = cx + sgn * 0.03
        for i in range(panes + 1):
            K.box(root, "%s_v%d" % (name, i), (fx, cy - w / 2 + w * i / panes, cz), (0.07, mullion, h + mullion), m_frame)
        for z in (cz - h / 2, cz + h / 2):
            K.box(root, "%s_h%d" % (name, int(z * 100)), (fx, cy, z), (0.07, w + mullion, mullion), m_frame)
        K.box(root, name + "_sill", (fx + sgn * 0.06, cy, cz - h / 2 - 0.03), (0.16, w + 0.2, 0.04), m_frame)


def tatami_grid(root, name, x0, y0, nx, ny, m_mat, m_heri, along='Y', th=0.055):
    """nx x ny tatami (0,9 x 1,8). along: uzun kenar yönü. Kenar şeritleri (heri) uzun kenarlarda, 3 mm kabarık."""
    for i in range(nx):
        for j in range(ny):
            if along == 'Y':
                cx = x0 + 0.45 + i * 0.9; cy = y0 + 0.9 + j * 1.8; sx, sy = 0.9, 1.8
            else:
                cx = x0 + 0.9 + i * 1.8; cy = y0 + 0.45 + j * 0.9; sx, sy = 1.8, 0.9
            K.box(root, "%s_%d_%d" % (name, i, j), (cx, cy, th / 2), (sx - 0.008, sy - 0.008, th), m_mat)
            for s in (-1, 1):
                if along == 'Y':
                    K.box(root, "%s_h%d_%d_%d" % (name, i, j, s), (cx + s * (sx / 2 - 0.02), cy, th / 2 + 0.002), (0.035, sy - 0.01, th), m_heri)
                else:
                    K.box(root, "%s_h%d_%d_%d" % (name, i, j, s), (cx, cy + s * (sy / 2 - 0.02), th / 2 + 0.002), (sx - 0.01, 0.035, th), m_heri)


def kanji(root, name, text, loc, size, material, rot=(math.pi / 2, 0, 0), depth=0.004, align='CENTER'):
    """Gerçek 3B yazı (Yu Gothic): varsayılan yön = yazı -Y'ye bakar (arka duvar / levha önü)."""
    if _font[0] is None:
        _font[0] = bpy.data.fonts.load(FONT)
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = text; cu.font = _font[0]; cu.size = size; cu.extrude = depth
    cu.align_x = align; cu.align_y = 'CENTER'; cu.resolution_u = 2
    tmp = bpy.data.objects.new(name + "_tmp", cu)
    bpy.context.scene.collection.objects.link(tmp)
    tmp.location = loc; tmp.rotation_euler = rot
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    me.transform(tmp.matrix_world)
    bpy.data.objects.remove(tmp, do_unlink=True)
    me.materials.clear(); me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    K._link(o, root)
    return o


def cushion(root, name, center, size, material, rot_z=0.0):
    """Zabuton: kenarları yumuşak dolgun minder (bevel + ortası kabarık)."""
    cx, cy, cz = center
    o = K.box(root, name, (cx, cy, cz + size[2] / 2), size, material, rot=(0, 0, rot_z))
    md = o.modifiers.new("bev", 'BEVEL'); md.width = size[2] * 0.45; md.segments = 2
    K.box(root, name + "_tuft", (cx, cy, cz + size[2] + 0.004), (0.04, 0.04, 0.012), material, rot=(0, 0, rot_z))
    return o


def books(root, name, x0, x1, y, z, depth, mats, axis='X', hmin=0.2, hmax=0.3, seed=1, lean_end=True):
    """Raf üstünde sırt sırta kitaplar (farklı boy / kalınlık / renk). axis: rafın uzandığı yön; sırtlar -Y (axis X) / ±X."""
    import random
    r = random.Random(seed)
    u = x0
    k = 0
    while u < x1 - 0.03:
        t = r.uniform(0.025, 0.055)
        if u + t > x1:
            break
        h = r.uniform(hmin, hmax)
        m = mats[r.randrange(len(mats))]
        if axis == 'X':
            K.box(root, "%s_%d" % (name, k), (u + t / 2, y, z + h / 2), (t, depth * r.uniform(0.8, 0.95), h), m)
        else:
            K.box(root, "%s_%d" % (name, k), (y, u + t / 2, z + h / 2), (depth * r.uniform(0.8, 0.95), t, h), m)
        u += t + 0.003; k += 1
        if r.random() < 0.06:
            u += r.uniform(0.04, 0.1)


def scroll_stack(root, name, center, along, n_x, n_z, r, length, mats, m_end, seed=2):
    """Parşömen gözünde üst üste yatırılmış dürülü parşömenler (uçları ahşap / renkli)."""
    import random
    rnd = random.Random(seed)
    cx, cy, cz = center
    for i in range(n_x):
        for j in range(n_z):
            off = (r if j % 2 else 0)
            p = (cx - (n_x - 1) * r + i * 2 * r + off * 0.5, cy, cz + r + j * r * 1.75)
            if off and i == n_x - 1:
                continue
            m = mats[rnd.randrange(len(mats))]
            if along == 'X':
                p = (cx, cy - (n_x - 1) * r + i * 2 * r + off * 0.5, cz + r + j * r * 1.75)
            K.cyl(root, "%s_%d_%d" % (name, i, j), p, r * 0.95, length, m, segs=8, axis=along)
            for s in (-1, 1):
                q = list(p)
                q[0 if along == 'X' else 1] += s * (length / 2 + 0.008)
                K.cyl(root, "%s_e%d_%d_%d" % (name, i, j, s), tuple(q), r * 0.35, 0.02, m_end, segs=6, axis=along)


def group(root, name, loc, rot_z_deg=0.0):
    """Yerel eşya çerçevesi: eşya yerelde önü -Y'ye bakacak kurulur; rot_z 90 = önü +X, -90 = önü -X, 180 = önü +Y."""
    e = bpy.data.objects.new(name, None)
    K._link(e, root)
    e.location = loc; e.rotation_euler = (0, 0, math.radians(rot_z_deg))
    bpy.context.view_layer.update()
    return e


def bookcase(parent, name, L, Hh, Dp, m_frame, book_mats, n_shelf=5, seed=1, scroll_mats=None, m_end=None, scroll_every=3, back=True, col=True):
    """Yerel: orta alt (0,0,0), önü -Y, X boyunca L uzun. Yan / üst / taban / arka pano + raflar + dikey bölmeler;
    gözlerde kitaplar, her scroll_every'de bir gözde üst üste dürülü parşömen."""
    import random
    r = random.Random(seed)
    t = 0.04
    for s in (-1, 1):
        K.box(parent, "%s_side%d" % (name, s), (s * (L / 2 - t / 2), 0, Hh / 2), (t, Dp, Hh), m_frame)
    K.box(parent, name + "_top", (0, 0, Hh - t / 2), (L + 0.04, Dp + 0.03, t), m_frame)
    K.box(parent, name + "_plinth", (0, -0.01, 0.05), (L, Dp - 0.02, 0.1), m_frame)
    if back:
        K.box(parent, name + "_back", (0, Dp / 2 - 0.01, Hh / 2), (L, 0.02, Hh), m_frame)
    nb = max(1, int(round(L / 0.9)))
    bw = (L - t) / nb
    for k in range(1, nb):
        K.box(parent, "%s_div%d" % (name, k), (-L / 2 + t / 2 + k * bw, 0, Hh / 2), (0.03, Dp - 0.02, Hh - 0.1), m_frame)
    sh = (Hh - 0.1 - t) / n_shelf
    cell = 0
    for j in range(n_shelf):
        z0 = 0.1 + j * sh
        if j > 0:
            K.box(parent, "%s_sh%d" % (name, j), (0, 0, z0), (L - 0.02, Dp - 0.02, 0.03), m_frame)
        for k in range(nb):
            x0 = -L / 2 + t + k * bw + 0.02; x1 = x0 + bw - 0.07
            cell += 1
            if scroll_mats and (cell + seed) % scroll_every == 0:
                nx = max(1, int((bw - 0.1) / 0.09))
                scroll_stack(parent, "%s_sc%d_%d" % (name, j, k), ((x0 + x1) / 2, 0.0, z0 + 0.015), 'Y', nx, max(1, min(3, int((sh - 0.05) / 0.08))), 0.04,
                             Dp - 0.1, scroll_mats, m_end or m_frame, seed=cell)
            else:
                books(parent, "%s_b%d_%d" % (name, j, k), x0, x1, -0.02, z0 + 0.015, Dp - 0.1, book_mats,
                      hmin=min(sh - 0.08, 0.2), hmax=min(sh - 0.04, 0.3), seed=seed * 100 + cell)
    if col:
        o = K.box(parent, name + "_c", (0, 0, Hh / 2), (L, Dp, Hh), None)
        o.name = name + "-colonly"


def paper_stack(parent, name, center, n, size, mats, m_tie=None, seed=3, jitter=0.03):
    """Evrak / dosya yığını: n deste üst üste, hafif kaymış; isteğe bağlı çapraz bağ ipi."""
    import random
    r = random.Random(seed)
    cx, cy, cz = center
    z = cz
    for k in range(n):
        h = size[2] * r.uniform(0.8, 1.2)
        K.box(parent, "%s_%d" % (name, k), (cx + r.uniform(-jitter, jitter), cy + r.uniform(-jitter, jitter), z + h / 2), (size[0], size[1], h),
              mats[k % len(mats)], rot=(0, 0, r.uniform(-0.06, 0.06)))
        z += h
    if m_tie is not None:
        K.box(parent, name + "_tie_x", (cx, cy, (cz + z) / 2), (size[0] + 0.01, 0.012, z - cz + 0.01), m_tie)
        K.box(parent, name + "_tie_y", (cx, cy, (cz + z) / 2), (0.012, size[1] + 0.01, z - cz + 0.01), m_tie)
    return z


def kakemono(root, mv, name, x, y_wall, hook_z, text="忍", w=0.48, h=1.2, m_mount=None, sign=-1, phase=0.0):
    """Kancadan sarkan asma parşömen (kakemono) arka duvarda (yüzü sign yönüne, varsayılan -Y). Hafif sallanır."""
    m_wood = K.mat("M_wood_dark", (0.40, 0.27, 0.16)); m_cord = K.mat("M_rope", (0.30, 0.22, 0.15))
    m_iron = K.mat("M_metal_dark", (0.20, 0.20, 0.22), rough=0.5, metal=0.6)
    m_paper = K.mat("M_scroll_paper", (0.95, 0.93, 0.86)); m_ink = K.mat("M_ink", (0.08, 0.08, 0.10))
    m_mount = m_mount or K.mat("M_scroll_mount", (0.35, 0.40, 0.32))
    y = y_wall + sign * 0.01
    K.cyl(root, name + "_hook", (x, y_wall + sign * 0.005, hook_z), 0.008, 0.03, m_iron, segs=6, axis='Y')
    sp = [A.pipe(root, name + "_sl", (x, y, hook_z), (x - w * 0.42, y, hook_z - 0.1), 0.003, m_cord, segs=4),
          A.pipe(root, name + "_sr", (x, y, hook_z), (x + w * 0.42, y, hook_z - 0.1), 0.003, m_cord, segs=4),
          K.cyl(root, name + "_rt", (x, y + sign * 0.005, hook_z - 0.11), 0.012, w + 0.02, m_wood, segs=8, axis='X'),
          K.box(root, name + "_mount", (x, y + sign * 0.005, hook_z - 0.11 - h / 2), (w, 0.006, h), m_mount),
          K.box(root, name + "_paper", (x, y + sign * 0.01, hook_z - 0.11 - h * 0.48), (w * 0.75, 0.006, h * 0.72), m_paper),
          kanji(root, name + "_kanji", text, (x, y + sign * 0.014, hook_z - 0.11 - h * 0.42), w * 0.5, m_ink, depth=0.001,
                rot=(math.pi / 2, 0, 0 if sign < 0 else math.pi)),
          K.cyl(root, name + "_rb", (x, y + sign * 0.01, hook_z - 0.11 - h - 0.01), 0.016, w + 0.08, m_wood, segs=8, axis='X')]
    o = A.merge(root, name, sp)
    mv.rigid(name + "_b", (x, y, hook_z), (x, y, hook_z - 0.3), [o],
             lambda ph, p=phase: (math.radians(0.8) * math.sin(ph + p), 0, math.radians(0.6) * math.sin(2 * ph + p)))
    return o


def seal_strip(root, mv, name, x, y, top_z, m_paper, m_red, phase=0.0, axis='X'):
    """Tavandan iple sarkan mühür kâğıdı (ofuda): ip + kâğıt + kırmızı mühür; hafif dalgalanır."""
    m_cord = K.mat("M_rope", (0.30, 0.22, 0.15))
    rot = (0, 0, 0) if axis == 'X' else (0, 0, math.pi / 2)
    sp = [A.pipe(root, name + "_cord", (x, y, top_z), (x, y, top_z - 0.25), 0.003, m_cord, segs=4),
          K.box(root, name + "_paper", (x, y, top_z - 0.25 - 0.3), (0.22, 0.004, 0.6), m_paper, rot=rot),
          K.box(root, name + "_seal", (x, y - 0.004 if axis == 'X' else y, top_z - 0.25 - 0.22), (0.08, 0.004, 0.3), m_red, rot=rot)]
    o = A.merge(root, name, sp)
    mv.rigid(name + "_b", (x, y, top_z), (x, y, top_z - 0.3), [o],
             lambda ph, p=phase: (math.radians(4) * math.sin(ph + p) + math.radians(2) * math.sin(3 * ph + p * 1.7), math.radians(5) * math.sin(2 * ph + p), 0))
    return o


def annulus(root, name, center, r0, r1, z, h, material, segs=64):
    """Düz halka (kakma çizgi / halka motif): üst + iki yan yüz, kapaksız delik."""
    cx, cy = center[0], center[1]
    bm = bmesh.new()
    rings = []
    for rr, zz in ((r0, z), (r1, z), (r1, z + h), (r0, z + h)):
        rings.append([bm.verts.new((cx + rr * math.cos(2 * math.pi * k / segs), cy + rr * math.sin(2 * math.pi * k / segs), zz)) for k in range(segs)])
    for i in range(4):
        a, b = rings[i], rings[(i + 1) % 4]
        for k in range(segs):
            bm.faces.new([a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.mesh_obj(root, name, bm, material)


def curtain_y(root, mover, name, x, y, rod_z, n_strips, sw, sh, m_cloth, m_rod=None, gap=0.01, nb=4, amp=0.4, m_ring=None):
    """Y boyunca uzanan perde (ör. hastane yatakları arası): tavana / raya asılı n panel; dalga X yönünde (perde düzlemine dik)."""
    total = n_strips * sw + (n_strips - 1) * gap
    if m_rod is not None:
        A.pipe(root, name + "_rail", (x, y - total / 2 - 0.05, rod_z + 0.03), (x, y + total / 2 + 0.05, rod_z + 0.03), 0.012, m_rod, segs=6)
    for s in range(n_strips):
        y0 = y - total / 2 + s * (sw + gap)
        o = A.cloth(root, "%s_s%d" % (name, s), sw, sh, 5, 10, [m_cloth], origin=(0, 0, 0), thick=0.005)
        # XZ düzleminde kuruldu (x yönünde genişlik) -> Z etrafında 90 derece: genişlik Y'ye; sonra yerine taşı
        o.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Z'))
        o.data.transform(Matrix.Translation((x, y0 + sw / 2, rod_z - 0.03)))
        if m_ring is not None:
            for r in range(3):
                K.cyl(root, "%s_ring%d_%d" % (name, s, r), (x, y0 + 0.03 + r * (sw - 0.06) / 2, rod_z), 0.015, 0.02, m_ring, segs=6, axis='Y')

        def bfn(p, y0=y0):
            return (p.y - (y0 + 0.03)) / (sw - 0.06), (rod_z - 0.03 - p.z) / (sh / nb)

        def pfn(ph, a, i, sp=s * 1.1):
            spp = sp + a * 0.4
            lag = i * 0.7
            main = amp * (math.radians(4 + 2 * i) * math.sin(2 * ph - lag + spp) + math.radians(2 + i) * math.sin(ph - lag * 0.6 + spp * 1.3))
            return (amp * math.radians(1.0 + 0.5 * i) * math.sin(3 * ph + spp - lag), 0.0, main)
        mover.cloth("%s_s%dc" % (name, s), [(x, y0 + 0.03, rod_z - 0.03), (x, y0 + sw - 0.03, rod_z - 0.03)], sh, nb, [o], bfn, pfn)


# ------------------------------------------------------------------ hareket
class Mover:
    """Odadaki tüm hareketli parçalar için TEK armature. Önce parçaları kaydet (rigid / chain), sonra build(N)."""

    def __init__(self, root, name):
        self.root = root; self.name = name
        self.rigids = []   # (bone, head, tail, objs, fn(ph)->dict)
        self.cloths = []   # (prefix, cols[(x, y, ztop)], length, nb, objs, fn_bind, fn_pose)

    def rigid(self, bone, head, tail, objs, fn):
        self.rigids.append((bone, head, tail, objs, fn))

    def cloth(self, prefix, tops, length, nb, objs, bind_fn, pose_fn):
        """tops: zincir başları [(x,y,z)]; bind_fn(world_co)->(a_float, k_float); pose_fn(ph, a, i)->(rx,ry,rz)."""
        self.cloths.append((prefix, tops, length, nb, objs, bind_fn, pose_fn))

    def build(self, N):
        self.N = N
        rig = A.Rig(self.root, self.name)
        for b, h, t, objs, fn in self.rigids:
            rig.bone(b, h, t)
        grids = []
        for prefix, tops, length, nb, objs, bfn, pfn in self.cloths:
            cols = [rig.chain("%s%d_" % (prefix, a), top, (0, 0, -1), length, nb) for a, top in enumerate(tops)]
            grids.append(cols)
        rig.done()
        for b, h, t, objs, fn in self.rigids:
            for o in objs:
                rig.bind_rigid(o, b)
        for (prefix, tops, length, nb, objs, bfn, pfn), cols in zip(self.cloths, grids):
            for o in objs:
                rig.bind_grid(o, cols, bfn)
        self.rig = rig
        rigids = self.rigids; cloths = list(zip(self.cloths, grids))

        def pose(f, ph):
            out = {}
            for b, h, t, objs, fn in rigids:
                out[b] = fn(ph)
            for (prefix, tops, length, nb, objs, bfn, pfn), cols in cloths:
                for a, chain in enumerate(cols):
                    for i, bn in enumerate(chain):
                        out[bn] = pfn(ph, a, i)
            return out
        _animate(rig, N, pose)
        return rig


def _animate(rig, n_frames, pose_fn):
    """A.Rig.animate + ölçek desteği ({'rot':..., 'loc':..., 'scl':...}); aksiyon <asset>_loop."""
    sc = bpy.context.scene
    sc.frame_start = 0; sc.frame_end = n_frames - 1
    ad = rig.obj.animation_data_create()
    act = bpy.data.actions.new(rig.name + "_loop")
    act.use_fake_user = True
    ad.action = act
    for f in range(n_frames + 1):
        ph = 2 * math.pi * f / n_frames
        for b, val in pose_fn(f, ph).items():
            pb = rig.obj.pose.bones[b]
            if not isinstance(val, dict):
                val = {'rot': val}
            if 'rot' in val:
                pb.rotation_euler = val['rot']; pb.keyframe_insert("rotation_euler", frame=f)
            if 'loc' in val:
                pb.location = val['loc']; pb.keyframe_insert("location", frame=f)
            if 'scl' in val:
                pb.scale = val['scl']; pb.keyframe_insert("scale", frame=f)
    for fc in act.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
        fc.modifiers.new('CYCLES')
    return act


def hang_lantern(root, mover, name, x, y, ceil_z, drop, h, r, m_paper, m_cap, m_cord, amp=3.0, phase=0.0, ribs=9):
    """Tavandan kordonla sarkan kâğıt fener (chōchin): tavan kancası + kordon + fener; tavan noktası etrafında sallanır."""
    top = ceil_z - drop
    parts = A.chochin(root, name, (x, y, top), h, r, m_paper, m_cap, ribs=ribs, segs=14)
    parts.append(A.pipe(root, name + "_cord", (x, y, ceil_z), (x, y, top - 0.01), 0.005, m_cord, segs=5))
    K.cyl(root, name + "_hook", (x, y, ceil_z - 0.02), 0.03, 0.04, m_cap, segs=8)   # tavandaki bağlantı rozeti (sabit)
    obj = A.merge(root, name, parts)
    a = math.radians(amp)

    def fn(ph, a=a, p=phase):
        return (a * math.sin(ph + p) + a * 0.3 * math.sin(3 * ph + p + 0.7), math.radians(4) * math.sin(ph + p + 0.4),
                a * 0.6 * math.sin(2 * ph + p + 1.1))
    mover.rigid(name + "_b", (x, y, ceil_z), (x, y, ceil_z - 0.3), [obj], fn)
    return obj


def noren(root, mover, name, x, y, rod_z, n_strips, sw, sh, m_cloth, m_band=None, m_rod=None, gap=0.012, text=None,
          m_text=None, text_size=0.2, nb=4, amp=1.0):
    """Kapı / tezgâh üstü noren: çubuk + n şerit; şerit başına 2 zincir; dalga. text: şerit başına bir harf (ön yüz -Y)."""
    total = n_strips * sw + (n_strips - 1) * gap
    if m_rod is not None:
        A.pipe(root, name + "_rod", (x - total / 2 - 0.06, y, rod_z), (x + total / 2 + 0.06, y, rod_z), 0.018, m_rod, segs=8)
    for s in range(n_strips):
        x0 = x - total / 2 + s * (sw + gap)
        mats = [m_cloth] + ([m_band] if m_band else [])
        o = A.cloth(root, "%s_s%d" % (name, s), sw, sh, 6, 10, mats,
                    mat_fn=(lambda u, v: 1 if v < 0.1 else 0) if m_band else None,
                    origin=(x0 + sw / 2, y, rod_z - 0.02), thick=0.006)
        objs = [o]
        if text and s < len(text) and text[s].strip():
            objs.append(kanji(root, "%s_t%d" % (name, s), text[s], (x0 + sw / 2, y - 0.006, rod_z - 0.02 - sh * 0.5), text_size, m_text, depth=0.002))

        def bfn(p, x0=x0):
            return (p.x - (x0 + 0.03)) / (sw - 0.06), (rod_z - 0.02 - p.z) / (sh / nb)

        def pfn(ph, a, i, sp=s * 0.9):
            spp = sp + a * 0.35
            lag = i * 0.75
            rx = amp * (math.radians(5 + i * 2) * (0.6 + 0.4 * math.sin(ph + spp)) * math.sin(2 * ph - lag + spp)
                        + math.radians(3 + 1.5 * i) * math.sin(3 * ph - lag * 1.3 + spp * 1.7) + math.radians(2 if i == 0 else 0.6))
            rz = amp * math.radians(1.5 + i) * math.sin(2 * ph + spp * 1.3 - lag * 0.6)
            return (rx, 0.0, rz)
        mover.cloth("%s_s%dc" % (name, s), [(x0 + 0.03, y, rod_z - 0.02), (x0 + sw - 0.03, y, rod_z - 0.02)], sh, nb, objs, bfn, pfn)


def bevel_static(root, width=0.012, min_size=0.12):
    """Yalnız sabit (kemiğe bağlı olmayan) ve yeterince büyük görünür parçalara hafif pah."""
    for o in root.children_recursive:
        if o.type != 'MESH' or o.name.endswith("-colonly") or o.vertex_groups or any(m.type == 'BEVEL' for m in o.modifiers) or "cw_import" in o \
                or o.data.users > 1:
            continue
        if max(o.dimensions) < min_size or len(o.data.polygons) > 40:
            continue
        md = o.modifiers.new("bev", 'BEVEL'); md.width = width; md.segments = 1; md.limit_method = 'ANGLE'


# ------------------------------------------------------------------ çıktı
def _tris(root):
    dg = bpy.context.evaluated_depsgraph_get()
    n = 0
    drawn = 0
    seen = set()
    for o in root.children_recursive:
        if o.type == 'MESH' and not o.name.endswith("-colonly"):
            me = o.evaluated_get(dg).to_mesh()
            me.calc_loop_triangles(); t = len(me.loop_triangles)
            o.evaluated_get(dg).to_mesh_clear()
            drawn += t
            key = o.data.name if not o.modifiers else o.name   # paylaşılan mesh bir kez sayılır (glTF'te tek mesh)
            if key not in seen:
                seen.add(key); n += t
    print("TRIS_DRAWN", drawn)
    return n


def _look(co, target):
    co.rotation_euler = (Vector(target) - co.location).to_track_quat('-Z', 'Y').to_euler()


def _grid(paths, out, cols=2):
    import numpy as np
    imgs = [bpy.data.images.load(p) for p in paths]
    w, h = imgs[0].size
    rows = (len(imgs) + cols - 1) // cols
    big = np.zeros((h * rows, w * cols, 4), dtype=np.float32)
    for i, im in enumerate(imgs):
        a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
        r = rows - 1 - i // cols   # numpy satırı alttan başlar (Blender piksel düzeni)
        c = i % cols
        big[r * h:(r + 1) * h, c * w:(c + 1) * w] = a
    sh = bpy.data.images.new("grid", w * cols, h * rows)
    sh.pixels = big.ravel()
    sh.filepath_raw = out; sh.file_format = 'PNG'; sh.save()


def finish_interior(root, name, W, D, H, mover=None, N=240, cams=(), video=None, lights=(), ambient=(1.0, 0.93, 0.82), amb_strength=0.55,
                    res=(960, 540), top_sets=((),), top_z=None):
    """glb + içeriden 3-4 açılı 2x2 görüntü (son kare tavansız kuş bakışı) + 4 sn 60 FPS içeride dolaşan video.
    cams: [(konum, hedef, lens)]; video: (p0, p1, t0, t1, lens) -> konum / hedef doğrusal + hafif yay.
    lights: [(konum, güç W, renk)] yalnız görüntü için (glb'ye girmez; oyunda lamba kodu)."""
    if mover is not None:
        rig = mover.build(N)

        def snap(f):
            bpy.context.scene.frame_set(f)
            dg = bpy.context.evaluated_depsgraph_get()
            out = []
            for o in root.children_recursive:
                if o.type == 'MESH' and o.vertex_groups:
                    ev = o.evaluated_get(dg); me = ev.to_mesh()
                    out += [ev.matrix_world @ v.co for v in me.vertices]
                    ev.to_mesh_clear()
            return out
        a = snap(0); b = snap(N); q = snap(N // 4)
        print("LOOP_CHECK", name, "maxdiff_0_vs_N=%.6f" % (max((p - r).length for p, r in zip(a, b)) if a else 0),
              "max_move_quarter=%.3f" % (max((p - r).length for p, r in zip(a, q)) if a else 0))
        bpy.context.scene.frame_set(0)
    sc = bpy.context.scene
    tris = _tris(root)
    K.apply_tex_map(root, name)
    if os.environ.get("ASSET_NOVIDEO") == "1":
        video = None
    # glb (asset_kit.finish ile aynı aktarım ayarı)
    glb = os.path.join(K.OUT_GLB, name + ".glb")
    lc = bpy.context.view_layer.layer_collection.children[name]
    bpy.context.view_layer.active_layer_collection = lc
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_active_collection=True, export_apply=True, export_yup=True)
    with open(glb, "rb") as fh:
        data = fh.read()
    ln = struct.unpack("<I", data[12:16])[0]
    js = json.loads(data[20:20 + ln])
    acc = js["accessors"]
    durs = [acc[s["input"]].get("max", [0])[0] for an in js.get("animations", []) for s in an["samplers"]]
    ncol = sum(1 for n in js.get("nodes", []) if n.get("name", "").endswith(("-col", "-colonly")))
    print("GLB_ANIMS", name, [(an.get("name"), len(an["channels"])) for an in js.get("animations", [])],
          "dur=%.3f" % (max(durs) if durs else 0), "skins=%d" % len(js.get("skins", [])), "col_nodes=%d" % ncol)
    for o in root.children_recursive:
        if o.name.endswith("-colonly"):
            o.hide_render = True
    # görüntü sahnesi
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*[K._lin(c) for c in ambient], 1); bg.inputs[1].default_value = amb_strength
    for i, (p, e, col) in enumerate(lights):
        ld = bpy.data.lights.new("L%d" % i, 'POINT'); ld.energy = e; ld.color = col; ld.shadow_soft_size = 0.3
        lo = bpy.data.objects.new("L%d" % i, ld); sc.collection.objects.link(lo); lo.location = p
    ad = bpy.data.lights.new("fill", 'AREA'); ad.energy = 60 * W * D / 64; ad.size = min(W, D) * 0.8; ad.color = (1.0, 0.95, 0.88)
    ao = bpy.data.objects.new("fill", ad); sc.collection.objects.link(ao); ao.location = (0, D / 2, H - 0.3)
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.image_settings.file_format = "PNG"
    cd = bpy.data.cameras.new("icam"); co = bpy.data.objects.new("icam", cd); sc.collection.objects.link(co); sc.camera = co
    shots = []
    for i, (p, t, lens) in enumerate(cams):
        cd.lens = lens; co.location = p; _look(co, t)
        pth = os.path.join(K.OUT_TMP, "%s_i%d.png" % (name, i)); sc.render.filepath = pth
        bpy.ops.render.render(write_still=True); shots.append(pth)
    # kuş bakışı: tavan + ön duvar gizli
    for ti, extra in enumerate(top_sets):
        hid = list(HIDE_TOP) + list(extra)
        for o in hid:
            o.hide_render = True
        cd.lens = 24
        span = max(W, D)
        fz = top_z[ti] if top_z else 0.3
        co.location = (W * 0.05, -D * 0.25, fz + H + span * 0.85); _look(co, (0, D * 0.5, fz))
        pth = os.path.join(K.OUT_TMP, "%s_top%d.png" % (name, ti)); sc.render.filepath = pth
        bpy.ops.render.render(write_still=True); shots.append(pth)
        for o in hid:
            o.hide_render = False
    sheet = os.path.join(K.OUT_SHOT, name + ".png")
    _grid(shots, sheet, cols=2 if len(shots) <= 4 else 3)
    mp4 = None
    if video:
        p0, p1, t0, t1, lens = video
        cd.lens = lens
        fdir = os.path.join(K.OUT_TMP, name + "_walk"); os.makedirs(fdir, exist_ok=True)
        for fn_ in os.listdir(fdir):
            os.remove(os.path.join(fdir, fn_))
        sc.eevee.taa_render_samples = 8
        n = K.FPS * 4
        for f in range(n):
            sc.frame_set(f % N if mover else 0)
            u = 0.5 - 0.5 * math.cos(math.pi * f / (n - 1))   # yumuşak başla / dur
            co.location = Vector(p0).lerp(Vector(p1), u) + Vector((0, 0, 0.05 * math.sin(2 * math.pi * f / n)))
            _look(co, Vector(t0).lerp(Vector(t1), u))
            sc.render.filepath = os.path.join(fdir, "%04d.png" % f)
            bpy.ops.render.render(write_still=True)
        mp4 = os.path.join(K.OUT_SHOT, name + ".mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(K.FPS), "-i", os.path.join(fdir, "%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", mp4], check=False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(K.OUT_GLB, name + ".blend"))
    print("ASSET_OK", name, "tris=%d" % tris, "room=%.1fx%.1fx%.1f" % (W, D, H), glb, sheet, mp4)
