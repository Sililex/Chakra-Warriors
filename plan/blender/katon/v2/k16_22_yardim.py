# Katon v2 kart 16-22 yardımcıları (yalnız şekil dönüştürme / renk kanalı / doku; şekiller her tekniğin kendi betiğinde).
# v2_kit üzerine: Yap nesnelerini taşıma, ölçekleme, aynalama, R/B kanallarını yeniden yazma, yanık dokusu üretme.
import math, random
from mathutils import Vector, Matrix, noise


def donustur(y, olc=(1, 1, 1), don=(0, 0, 0), kay=(0, 0, 0)):
    """Yap köşelerini ölçekle → X,Y,Z sırasıyla döndür (derece) → kaydır"""
    R = (Matrix.Rotation(math.radians(don[2]), 3, 'Z') @ Matrix.Rotation(math.radians(don[1]), 3, 'Y')
         @ Matrix.Rotation(math.radians(don[0]), 3, 'X'))
    for i, v in enumerate(y.V):
        p = Vector((v.x * olc[0], v.y * olc[1], v.z * olc[2]))
        y.V[i] = R @ p + Vector(kay)
    if olc[0] * olc[1] * olc[2] < 0:
        y.F = [tuple(reversed(f)) for f in y.F]
    return y


def kopya(y):
    from v2_kit import Yap
    z = Yap()
    z.V = [Vector(v) for v in y.V]; z.F = list(y.F); z.R = list(y.R); z.G = list(y.G); z.B = list(y.B); z.UV = list(y.UV)
    return z


def ayna_x(y):
    """X'te aynalı kopya (sol / sağ çift parça)"""
    return donustur(kopya(y), (-1, 1, 1))


def r_kanal(y, fn):
    """R (kökten uca) yeniden: fn(eski_r, köşe) -> yeni r. Katı parçalar düşük r ile yırtılmaz / oynamaz."""
    y.R = [fn(r, y.V[i]) for i, r in enumerate(y.R)]
    return y


def b_kanal(y, fn):
    """B (katman tonu) yeniden: fn(eski_b, köşe, r) -> yeni b"""
    y.B = [fn(b, y.V[i], y.R[i]) for i, b in enumerate(y.B)]
    return y


def yol(*pts):
    return [Vector(p) for p in pts]


def puruzsuz(pts, n):
    """Catmull-Rom ile n noktaya incelt (az anahtar noktadan yumuşak eğri)"""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    seg = len(P) - 3
    for i in range(n):
        u = i / (n - 1) * seg
        k = min(int(u), seg - 1)
        t = u - k
        p0, p1, p2, p3 = P[k], P[k + 1], P[k + 2], P[k + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out


def iz_dokusu(S, tohum, koyu=(0.05, 0.12, 0.2), renk=(1.25, 0.85, 0.6), uzun=1.0, kenar_leke=True):
    """Yanık / kül izi dokusu: düzensiz sınır, 3 keskin ton, kenarda kopuk lekeler. uzun > 1: ileri doğru uzamış (Y)"""
    px = [0.0] * (S * S * 4)
    for yy_ in range(S):
        for xx in range(S):
            x = xx / S * 2 - 1; z = (yy_ / S * 2 - 1) / uzun
            r = math.hypot(x, z)
            a = math.atan2(z, x)
            sinir = 0.72 + 0.16 * noise.noise(Vector((math.cos(a) * 1.6, math.sin(a) * 1.6, tohum))) + 0.07 * math.sin(a * 7 + tohum)
            n2 = noise.noise(Vector((x * 5, z * 5, 1.7 + tohum)))
            i = (yy_ * S + xx) * 4
            if r < sinir + 0.05 * n2:
                k = r / sinir
                ton = koyu[0] if k < 0.55 + 0.15 * n2 else (koyu[1] if k < 0.85 else koyu[2])
                px[i:i + 4] = [ton * renk[0], ton * renk[1], ton * renk[2], 0.92 if k < 0.85 else 0.7]
            elif kenar_leke and r < sinir + 0.12 and n2 > 0.1:
                px[i:i + 4] = [koyu[2] * renk[0], koyu[2] * renk[1], koyu[2] * renk[2], 0.55]
    return (S, px)


# ---- önizleme: v2_kit.onizle ile aynı, yalnız kamera yukarısı düzgün (Y) ve renkler 3 HEX listesi de olabilir
import bpy, os
from v2_kit import PALET, KOK

def onizle2(id_, aile="F", yerlesim=None, acilar=None, renkler=None):
    """Bantlı palet önizlemesi (oyundaki gölgelendiricinin kaba eşi). acilar: [(ad, kamera_konum, hedef, ortho_olcek)].
    renkler: {nesne_adı: aile} (ör. duman "K")."""
    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        me = ob.data
        me.color_attributes.new("Pal", 'FLOAT_COLOR', 'POINT')
        src = me.color_attributes["Col"].data
        dst = me.color_attributes["Pal"].data
        pal = PALET[renkler.get(ob.name, aile)] if isinstance(renkler.get(ob.name, aile), str) else renkler.get(ob.name, aile)
        for i, v in enumerate(me.vertices):
            r, g, b, _ = src[i].color
            ton = b + 0.18 * math.sin(v.co.x * 9 + v.co.y * 5 + g * 20) - 0.45 * r + 0.15
            col = hx(pal[0]) if ton > 0.72 else (hx(pal[1]) if ton > 0.44 else hx(pal[2]))
            dst[i].color = (*col, 1.0)
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Pal"
        em = nt.nodes.new("ShaderNodeEmission")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(at.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs[0])
        me.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.05, 0.06, 0.09)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    import datetime
    kl = os.path.join(KOK, "Ekran görüntüleri", datetime.date.today().isoformat() if datetime.date.today().year > 2025 else "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in (acilar or [("ust", (3, -2, 14), (3, -1, 0), 14.0), ("capraz", (-4, 4, 2.5), (0, -1, 0), 6.5)]):
        cam.location = loc
        cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)


def boru(y0, y1, yaricap, m=12, n=6, ton=0.6, evre=0.0, oluk=0, oluk_guc=0.0, r_sabit=0.2):
    """Uçları AÇIK düz tüp (Y boyunca, art arda dizilen kesitler için): yaricap(u) -> r; oluk = boyuna kanal sayısı.
    R sabit (kesit ekleminde yırtılma / sıçrama olmasın), UV u = akış (0..1), v = çevre."""
    from v2_kit import Yap
    y = Yap()
    halka = []
    for i in range(n + 1):
        u = i / n
        hk = []
        for j in range(m):
            a = j / m * math.tau
            r = yaricap(u) * (1.0 + oluk_guc * math.sin(a * oluk + evre * 6)) if oluk else yaricap(u)
            p = Vector((math.cos(a) * r, y0 + (y1 - y0) * u, math.sin(a) * r))
            hk.append(y.nokta(p, r_sabit, evre, ton, (u, j / m)))
        halka.append(hk)
    for i in range(n):
        for j in range(m):
            y.F.append((halka[i][j], halka[i + 1][j], halka[i + 1][(j + 1) % m], halka[i][(j + 1) % m]))
    return y
