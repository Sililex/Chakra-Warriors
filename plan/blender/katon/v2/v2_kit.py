# Katon v2 ortak Blender araçları (Katon rehberi 2026-12-22). Her teknik: plan/blender/katon/v2/<id>.py  →  godot/data/fx_<id>.bin
# Yalnız şekil kurma araçları ve dışa aktarma; her tekniğin şekli kendi betiğinde kurulur.
# Eksen: Blender +Y = tekniğin önü / çıkış yönü (Godot -Z), +Z = yukarı (Godot +Y).
# Köşe rengi: R = kökten uca akış (0 kök, 1 uç; gölgelendiricide deformasyon / soğuma / yırtılma), G = parça evresi, B = katman tonu (1 en sıcak).
# UV: u = akış, v = çevre.
# Kullanım:  import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from v2_kit import *
#            basla(seed) ... şekiller ...  ;  disa_aktar("katon_xxx", dokular={"ad": (S, piksel_listesi_RGBA_0_1)})
#            önizleme: onizle("katon_xxx", yerlesim={"nesne": (x,y,z)}, aciler=[...])  (Ekran görüntüleri/<gün>/BLENDER_<id>_*.png)
# Çalıştırma: "/d/Naruto 3D Game/tools/ext/blender-4.2.9-windows-x64/blender.exe" -b -t 3 --python <betik.py>
import bpy, math, random, os, struct
from mathutils import Vector, noise

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))


def basla(seed=7):
    random.seed(seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)


def nesne(ad, V, F, R, G, B, UV, A=None):
    me = bpy.data.meshes.new(ad)
    me.from_pydata([tuple(v) for v in V], [], F)
    me.update()
    vc = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i in range(len(V)):
        vc.data[i].color = (R[i], G[i], B[i], 1.0 if A is None else A[i])
    uvl = me.uv_layers.new(name="UV")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uvl.data[li].uv = UV[vi]
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(ad, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


class Yap:
    def __init__(s):
        s.V, s.F, s.R, s.G, s.B, s.UV = [], [], [], [], [], []

    def nokta(s, p, r, g, b, uv):
        s.V.append(Vector(p)); s.R.append(r); s.G.append(g); s.B.append(b); s.UV.append(uv)
        return len(s.V) - 1

    def ekle(s, o):
        n = len(s.V)
        s.V += o.V; s.R += o.R; s.G += o.G; s.B += o.B; s.UV += o.UV
        s.F += [tuple(i + n for i in f) for f in o.F]

    def kur(s, ad):
        return nesne(ad, s.V, s.F, s.R, s.G, s.B, s.UV)


def tup(yol, yaricap, m=10, bas=1.0, ton=0.5, evre=None, kapa_bas=True, dondur=0.0):
    """Eğri boyunca sivrilen yassı tüp (alev dili). yol: Vector listesi, yaricap(u)->(rx, ry), bas: kesitin yassılığı."""
    y = Yap()
    n = len(yol)
    evre = random.random() if evre is None else evre
    # paralel taşıma çerçevesi
    t0 = (yol[1] - yol[0]).normalized()
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    nrm = (ref - t0 * ref.dot(t0)).normalized()
    halka = []
    for i in range(n):
        u = i / (n - 1)
        t = ((yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)])).normalized()
        nrm = (nrm - t * nrm.dot(t)).normalized()
        bn = t.cross(nrm).normalized()
        rx, ry = yaricap(u)
        ry *= bas
        hk = []
        for j in range(m):
            a = j / m * math.tau + dondur * u
            kab = 1.0 + 0.18 * noise.noise(Vector((u * 5.0, math.cos(a) * 1.5, math.sin(a) * 1.5 + evre * 9)))
            p = yol[i] + (nrm * math.cos(a) * rx + bn * math.sin(a) * ry) * kab
            hk.append(y.nokta(p, u, evre, ton, (u, j / m)))
        halka.append(hk)
    for i in range(n - 1):
        for j in range(m):
            a, b = halka[i][j], halka[i][(j + 1) % m]
            c, d = halka[i + 1][(j + 1) % m], halka[i + 1][j]
            y.F.append((a, b, c, d))
    uc = y.nokta(yol[-1] + (yol[-1] - yol[-2]) * 0.6, 1.0, evre, ton, (1.0, 0.5))
    for j in range(m):
        y.F.append((halka[-1][j], halka[-1][(j + 1) % m], uc))
    if kapa_bas:
        kb = y.nokta(yol[0] - (yol[1] - yol[0]) * 0.3, 0.0, evre, ton, (0.0, 0.5))
        for j in range(m):
            y.F.append((halka[0][(j + 1) % m], halka[0][j], kb))
    return y


def kutle(ad, on, arka, R0, ton, loblar=5, kivrim=7, lob_guc=0.25, kiv_guc=0.06, gurultu=0.12, m=40, n=34, basik=0.55, evre=0.3):
    """Önü basık, arkaya uzayıp loblara ayrılan organik kütle (küre / koni değil). on > arka (Y ekseni)."""
    y = Yap()
    halka = []
    for i in range(n + 1):
        u = i / n                      # 0 ön, 1 arka
        yy = on + (arka - on) * u
        # profil: önde basık (süper elips), ortada en geniş, arkada sivrilir
        if u < 0.18:
            pr = (u / 0.18) ** basik
        else:
            pr = 1.0 - 0.75 * ((u - 0.18) / 0.82) ** 1.6
        hk = []
        for j in range(m):
            a = j / m * math.tau
            r = R0 * pr
            r *= 1.0 + lob_guc * math.sin(a * loblar + evre * 6 + u * 2.5) * u ** 1.4
            r *= 1.0 + kiv_guc * math.sin(a * kivrim + u * 9.0 + evre * 3)
            p = Vector((math.cos(a) * r, yy, math.sin(a) * r * 0.92))
            p += Vector((noise.noise(p * 2.2 + Vector((evre * 5, 0, 0))),
                         noise.noise(p * 2.2 + Vector((0, 3.1, evre))),
                         noise.noise(p * 2.2 + Vector((1.7, 0, 4.4))))) * gurultu * (0.3 + u)
            hk.append(y.nokta(p, u, evre, ton, (u, j / m)))
        halka.append(hk)
    for i in range(n):
        for j in range(m):
            y.F.append((halka[i][j], halka[i][(j + 1) % m], halka[i + 1][(j + 1) % m], halka[i + 1][j]))
    on_p = y.nokta(Vector((0, on + 0.02, 0)), 0.0, evre, ton, (0.0, 0.5))
    arka_p = y.nokta(Vector((0, arka - 0.05, 0)), 1.0, evre, ton, (1.0, 0.5))
    for j in range(m):
        y.F.append((halka[0][(j + 1) % m], halka[0][j], on_p))
        y.F.append((halka[n][j], halka[n][(j + 1) % m], arka_p))
    return y


def egri(p0, yon, boy, kivril, n=12, dalga=0.0, evre=0.0):
    """kökten yöne çıkıp arkaya (-Y) kıvrılan eğri"""
    pts = []
    for i in range(n):
        u = i / (n - 1)
        geri = Vector((0, -1, 0))
        d = (yon * (1.0 - u) + geri * (u * kivril)).normalized()
        if i == 0:
            p = Vector(p0)
        else:
            p = pts[-1] + d * boy / (n - 1)
            p += Vector((math.sin(u * 6 + evre * 9), 0, math.cos(u * 5 + evre * 7))) * dalga * u / n
        pts.append(p)
    return pts




def puruzsuz(seviye=1):
    """Kalite (kullanıcı 2026-12-22: "pikselleri sayılıyor"): her meshe yumuşak alt bölüm uygulanır; köşe rengi / UV de bölünür,
    köşeli yüzey ve testere kenar kalkar. Taş gibi sert parçalar (ad 'tas' ile başlayan) bölünmez."""
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or ob.name.startswith(("tas", "kaya", "sert")) or ob.get("sert") or seviye <= 0:
            continue
        bpy.context.view_layer.objects.active = ob
        md = ob.modifiers.new("ss", 'SUBSURF')
        md.levels = seviye
        md.render_levels = seviye
        md.uv_smooth = 'PRESERVE_BOUNDARIES'
        bpy.ops.object.modifier_apply(modifier="ss")
        for pl in ob.data.polygons:
            pl.use_smooth = True


def _asagi_bakan(P, I):
    """Yatık (yere serili) mesh ve yüzlerinin çoğu aşağı mı bakıyor? (Godot ekseni: y yukarı, ön yüz saat yönü)"""
    xs, ys, zs = P[0::3], P[1::3], P[2::3]
    if not I:
        return False
    en = (max(xs) - min(xs), max(zs) - min(zs))
    if max(ys) - min(ys) >= 0.30 * max(en) or min(en) <= 0.25:
        return False
    top = alan = 0.0
    for k in range(0, len(I), 3):
        a, b, c = I[k], I[k + 1], I[k + 2]
        u = (xs[c] - xs[a], ys[c] - ys[a], zs[c] - zs[a]); v = (xs[b] - xs[a], ys[b] - ys[a], zs[b] - zs[a])
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        top += n[1]; alan += (n[0] ** 2 + n[1] ** 2 + n[2] ** 2) ** 0.5
    return top < -0.5 * max(alan, 1e-9)


def disa_aktar(id_, dokular=None, seviye=1):
    """Sahnedeki bütün mesh nesnelerini godot/data/fx_<id>.bin'e yazar (oyun bunu katon_v2/ortak.gd yukle(id) ile okur).
    biçim: 'KV2 ' | u32 mesh sayısı | her mesh: u16 ad boyu + ad | u32 köşe | u32 indis | f32 konum*3 | normal*3 | renk*4 | uv*2 | u32 indis
           | u32 doku sayısı | her doku: u16 ad boyu + ad | u32 S | S*S*4 bayt RGBA (üst satır önce)
    dokular: {"ad": (S, [r,g,b,a, ...] 0..1, Blender alt satır önce)}"""
    puruzsuz(seviye)
    parcalar = []
    say = {}
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH':
            continue
        me = ob.data
        me.calc_loop_triangles()
        vc = me.color_attributes["Col"].data if "Col" in me.color_attributes else None
        uvl = me.uv_layers[0].data if me.uv_layers else None
        uvv = [(0.0, 0.0)] * len(me.vertices)
        if uvl:
            for lp in me.loops:
                uvv[lp.vertex_index] = tuple(uvl[lp.index].uv)
        P, N, C, U = [], [], [], []
        for i, vx in enumerate(me.vertices):
            co = ob.matrix_world @ vx.co
            no = (ob.matrix_world.to_3x3() @ vx.normal).normalized()
            P += [co.x, co.z, -co.y]; N += [no.x, no.z, -no.y]
            C += list(vc[i].color) if vc else [0.0, 0.0, 0.5, 1.0]; U += list(uvv[i])
        I = []
        for tri in me.loop_triangles:
            a_, b_, c_ = tri.vertices
            I += [a_, c_, b_]
        if "/futon/" in os.path.abspath(sys.argv[sys.argv.index("--python") + 1]).replace("\\", "/") if "--python" in sys.argv else False:
            sys.path.insert(0, os.path.join(KOK, "plan", "blender", "futon", "v2"))
            import numpy as np
            from serit_genislik import genislet   # hava şeritleri uzaktan okunacak genişlikte çıkar
            Q, kat = genislet(id_, ob.name, np.array(P).reshape(-1, 3), np.array(U).reshape(-1, 2), np.array(I).reshape(-1, 3))
            P = [float(x) for x in Q.ravel()]
        if _asagi_bakan(P, I):   # yere serili parça ters çıkmış: çevir (oyunda yukarıdan hiç çizilmiyordu)
            for k in range(0, len(I), 3):
                I[k + 1], I[k + 2] = I[k + 2], I[k + 1]
            N = [-x for x in N]
            print("CIKTI ters yüz düzeltildi:", ob.name)
        say[ob.name] = len(me.loop_triangles)
        ad = ob.name.encode()
        parcalar.append(struct.pack("<H", len(ad)) + ad + struct.pack("<II", len(me.vertices), len(I))
                        + struct.pack("<%df" % len(P), *P) + struct.pack("<%df" % len(N), *N) + struct.pack("<%df" % len(C), *C)
                        + struct.pack("<%df" % len(U), *U) + struct.pack("<%dI" % len(I), *I))
    yol = os.path.join(KOK, "godot", "data", "fx_%s.bin" % id_)
    dokular = dokular or {}
    with open(yol, "wb") as f:
        f.write(b"KV2 " + struct.pack("<I", len(parcalar)))
        for pc in parcalar:
            f.write(pc)
        f.write(struct.pack("<I", len(dokular)))
        for ad, (S, px) in dokular.items():
            b = ad.encode()
            f.write(struct.pack("<H", len(b)) + b + struct.pack("<I", S))
            satir = bytearray()
            for yy in range(S - 1, -1, -1):
                for xx in range(S):
                    i = (yy * S + xx) * 4
                    satir += bytes(int(max(0, min(1, v)) * 255) for v in px[i:i + 4])
            f.write(bytes(satir))
    print("CIKTI %s: %s | toplam %d ucgen | %d KB" % (id_, say, sum(say.values()), os.path.getsize(yol) // 1024))
    return yol


PALET = {   # rehberdeki aile renkleri (açık → koyu); önizleme bantları için
    "F": ["FFF3BF", "FFB321", "D83812"], "Y": ["FFD35D", "BA5A19", "542A1D"], "K": ["CCA079", "796458", "382F34"],
    "B": ["83529D", "2B1A3E", "0B0911"], "M": ["97F6FF", "167DEB", "162890"], "O": ["C8C9DB", "242432", "07070A"],
    "S": ["FFCA63", "D83220", "52141D"], "I": ["FFD39A", "DA4742", "53213F"],
    # Doton rehberi (açık → koyu); Katon kodlarıyla çakışmasın diye "d" önekli
    "dT": ["D0A274", "90664B", "49362F"], "dS": ["BA9268", "82604B", "3C302C"], "dM": ["AE8052", "704C37", "392B28"],
    "dY": ["AE9574", "68503F", "302825"], "dA": ["ABB2B9", "656779", "303039"], "dD": ["C19668", "846349", "45372F"],
    "dK": ["F3EDD3", "D9C8A5", "8E785F"],
    # Raiton (r), Suiton (s), Fūton (f) rehberleri (açık → koyu)
    "rE": ["E8FCFF", "64CFFF", "225BD7"], "rA": ["CBF9FF", "4FAFFF", "224CB8"], "rJ": ["EDFAFF", "6AD4FF", "335978"],
    "rB": ["B9E6FF", "202344", "090B16"], "rV": ["F5DFFF", "AC61FF", "482184"], "rG": ["D9F5FF", "559CED", "263C67"],
    "rD": ["D6FFFF", "40C9EF", "1656A4"], "rDY": ["C6FFCE", "36DA87", "085C49"], "rF": ["DDEBFF", "8497BF", "303856"], "rL": ["FFF6D0", "FFD647", "B87117"],
    "sW": ["C3F4FA", "289BBF", "124667"], "sD": ["ADF4EF", "258BAA", "143C60"], "sJ": ["E1FFFF", "40C5DE", "126484"],
    "sB": ["F2C7E0", "B9F4FF", "5BAECC"], "sK": ["D9ECEE", "8BAFBF", "425F73"], "sY": ["DAF7DA", "5CA69C", "24586A"],
    "sR": ["D88C93", "953954", "511F39"], "sG": ["C6FFDB", "27BC8A", "085F55"],
    "fH": ["E8FAFA", "B4D7DB", "658993"], "fB": ["F1FFF8", "BDE8DE", "527E82"], "fV": ["DBF4F1", "94C3C4", "4D727F"],
    "fR": ["E0FCFF", "65CCED", "236AA3"], "fS": ["E9CF98", "B88E5E", "76543D"], "fD": ["E4FFF5", "A6DFCF", "4B8589"],
}


def onizle(id_, aile="F", yerlesim=None, acilar=None, renkler=None):
    """Bantlı palet önizlemesi (oyundaki gölgelendiricinin kaba eşi). acilar: [(ad, kamera_konum, hedef, ortho_olcek)].
    renkler: {nesne_adı: aile} (ör. duman "K")."""
    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        pal = PALET[renkler.get(ob.name, aile)]
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; L(tc.outputs["Object"], nz.inputs["Vector"])
        # ton = B + (gürültü-0.5)*0.42 - 0.45*R + 0.12   (oyundaki ALEV_SH ile aynı)
        m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY_ADD'; L(nz.outputs["Fac"], m1.inputs[0]); m1.inputs[1].default_value = 0.42; m1.inputs[2].default_value = -0.21 + 0.12
        m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY_ADD'; L(sp.outputs[0], m2.inputs[0]); m2.inputs[1].default_value = -0.45; L(m1.outputs[0], m2.inputs[2])
        m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'ADD'; L(m2.outputs[0], m3.inputs[0]); L(sp.outputs[2], m3.inputs[1])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
        el = cr.color_ramp.elements
        el[0].position = 0.0; el[0].color = (*hx(pal[2]), 1)
        el[1].position = 0.44; el[1].color = (*hx(pal[1]), 1)
        e3 = el.new(0.72); e3.color = (*hx(pal[0]), 1)
        L(m3.outputs[0], cr.inputs[0])
        em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.render.film_transparent = False
    sc.eevee.taa_render_samples = 16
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
