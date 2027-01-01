"""Sakal ve bıyıklar (2027-01-01, oyuncu isteği "Beards for the Bois"). Şablon yüzün (VR_F1) derisine tutam tutam oturtulur; her köşe
derinin hangi üçgenine bağlı olduğunu taşır: oyunda yüz şekli ve konuşan ağız değişince sakal da onunla gider (scripts/actors/sakal.gd).
Girdi: _tmp/sakal_yuz.json (tests/dbg_yuz_ver.gd). Çıktı: godot/data/sakal.json + önizleme _tmp/sakal_*.png
  tools/ext/blender-4.2.9-windows-x64/blender.exe -b --python plan/blender/sakal/sakal.py -- [resim]"""
import bpy, json, math, random, sys, base64, struct
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
K = "D:/Naruto 3D Game/"
Y = json.load(open(K + "_tmp/sakal_yuz.json"))
deri = next(s for s in Y if "Face_00_SKIN" in s["mat"])
V = [Vector(v) for v in deri["v"]]
T = [tuple(deri["i"][i:i + 3]) for i in range(0, len(deri["i"]), 3)]
bvh = BVHTree.FromPolygons(V, T)
on = [v for v in V if abs(v.x) < .004 and v.z > .05]
agiz = [Vector(v) for s in Y if "FaceMouth" in s["mat"] for v in s["v"]]
CENE = min(v.y for v in on if v.z > .07)
AGIZ_Y = sum(v.y for v in agiz if v.z > .085) / max(1, sum(1 for v in agiz if v.z > .085))
ZC = .015


def yuzey(a, y):
    """a: yüzün önünden yana açı (derece), y: yükseklik -> deri noktası, dışa normal"""
    d = Vector((math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
    o = Vector((0, y, ZC)) + d * .3
    p, n, i, _ = bvh.ray_cast(o, -d, .3)
    if p is None:
        p, n, i, _ = bvh.find_nearest(Vector((0, y, ZC)) + d * .07)
    if n.dot(d) < 0:
        n = -n
    return p, n


def bagla(p):
    q, _, i, _ = bvh.find_nearest(p)
    a, b, c = (V[k] for k in T[i])
    e0, e1, e2 = b - a, c - a, q - a
    d00, d01, d11, d20, d21 = e0.dot(e0), e0.dot(e1), e1.dot(e1), e2.dot(e0), e2.dot(e1)
    m = d00 * d11 - d01 * d01
    if abs(m) < 1e-18:
        return (*T[i], 1., 0., 0.)
    v, w = (d11 * d20 - d01 * d21) / m, (d00 * d21 - d01 * d20) / m
    return (*T[i], 1 - v - w, v, w)


class Sakal:
    def __init__(s):
        s.v, s.n, s.uv, s.i, s.b = [], [], [], [], []
        s.r = random.Random(7)

    def tutam(s, a, y, yon, boy, en, kalin, kabar=.35, kivrim=0., don=0., seg=6, derin=.0015):
        """deriden çıkan sivrilen tutam. yon: (yana, yukarı, dışa) yüzeydeki yönü; kabar: uçta dışa açılma; kivrim: yana kıvrılma"""
        p, n = yuzey(a, y)
        yan = Vector((n.z, 0, -n.x)).normalized()
        yuk = n.cross(yan).normalized()
        if yuk.y < 0:
            yuk = -yuk
        d = (yan * yon[0] + yuk * yon[1] + n * yon[2]).normalized()
        kok = bagla(p)
        c = p - n * derin
        t0 = len(s.v)
        adim = boy / seg
        for k in range(seg + 1):
            t = k / seg
            g = (1 - t ** 1.9) * (.72 + .28 * math.sin(min(1, t * 2.2) * math.pi * .5))
            x = d.cross(n).normalized()
            if don:
                x = (Matrix.Rotation(don, 3, d) @ x)
            nn = x.cross(d).normalized()
            if nn.dot(n) < 0:
                nn = -nn
            w, h = en * .5 * g, kalin * g
            for q, no, u in ((c - x * w, (-x * .8 + nn * .6), 0.), (c + nn * h, nn, .5), (c + x * w, (x * .8 + nn * .6), 1.), (c - nn * h * .35, -nn, .5)):
                s.v.append(q.copy()); s.n.append(no.normalized()); s.uv.append((u, t))
                s.b.append(kok if boy > .016 else bagla(q))
            if k < seg:
                # deriyi izle, sonra yerçekimiyle sark
                c = c + d * adim
                q, qn, _, uz = bvh.find_nearest(c)
                d = (d + n * kabar * .10 + x * kivrim * .12 + Vector((0, -1, 0)) * (.10 if t > .3 else 0) * (1 if yon[1] < 0 else 0)).normalized()
                if q is not None and uz < .012 and (c - q).dot(n) < .0012 + .004 * t:
                    c = q + n * (.0012 + .004 * t)
        for k in range(seg):
            for j in range(4):
                a0, b0 = t0 + k * 4 + j, t0 + k * 4 + (j + 1) % 4
                s.i += [a0, b0, b0 + 4, a0, b0 + 4, a0 + 4]
        return s

    def _izgara(s, sat, kol, t0):
        for i in range(kol - 1):
            for j in range(sat - 1):
                q = t0 + i * sat + j
                s.i += [q, q + 1, q + sat + 1, q, q + sat + 1, q + sat]

    def hacim(s, a_max, ust, alt, boy, kilit, kalin, topla=.5, derin=.016, kat=0., tohum=1, disli=.42, sut=6):
        """tek parça sakal: üst çizgiden çeneye deriyi izler, çene kenarından aşağı kesintisiz sarkar; alt kenar kilit kilit sivri.
        ust(a) / alt(a): derideki sınır; boy(b): sarkan boy (b = -1..1); kat: bu katmanın deriden fazladan uzaklığı"""
        r = random.Random(tohum)
        boylar = [r.uniform(.80, 1.06) for _ in range(kilit + 2)]
        kol = kilit * sut + 1; ny, nh = 9, 9
        on, arka = [], []
        for i in range(kol):
            u = i / (kol - 1); b = -1 + 2 * u; a = a_max * b
            k = u * kilit; kn = min(kilit - 1, int(k)); w = (k - kn) * 2 - 1      # kilit içi konum -1..1
            kb = boylar[kn] * (1 - abs(w)) + .5 * (boylar[kn] + boylar[max(0, min(kilit - 1, kn + (1 if w > 0 else -1)))]) * abs(w)
            L = boy(b) * kb * (1 - disli * abs(w) ** 1.25)
            orta_a = a_max * (-1 + 2 * (kn + .5) / kilit)
            sirt = .62 + .38 * math.cos(w * math.pi / 2) ** .8                       # kilitlerin arasında oluk
            kenar = min(1, (1 - abs(b)) * 7)
            uy, ay = ust(a), alt(a)
            sut_on = []
            for j in range(ny):
                t = j / (ny - 1)
                p, n = yuzey(a, uy + (ay - uy) * t)
                sis = min(1, t * 2.6) ** .7
                of = -.0007 + (kalin * sirt * (.45 + .55 * t) + kat + .0007) * sis * (.25 + .75 * kenar)
                sut_on.append((p + n * of, n))
            P, N = sut_on[-1]
            Pk, _ = yuzey(orta_a, alt(orta_a))
            sar = []
            for j in range(1, nh + 1):
                h = j / nh
                x = P.x * (1 + (topla - 1) * h ** 1.1)
                x += (Pk.x * (1 + (topla - 1) * h ** 1.1) - x) * h ** 2.2 * .55      # kilidin kolları ucunda birleşir
                z = P.z * (1 - .10 * h) + kalin * .5 * math.sin(h * math.pi) - .004 * h * (1 if abs(b) < .5 else .3)
                sar.append((Vector((x, P.y - L * h, z)), (N * (1 - .5 * h) + Vector((0, -.35 * h, 0))).normalized()))
            on.append(sut_on + sar)
            D = Vector((math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
            arka.append([(q - D * derin * kenar * (1 - h2 / nh) ** .8, -D) for h2, (q, _) in enumerate([sut_on[-1]] + sar)])
        for grup in (on, arka):
            t0 = len(s.v); sat = len(grup[0])
            for i, c in enumerate(grup):
                # normal: gerçek yüzeyden (oluklar ışıkta görünsün)
                for j, (q, n) in enumerate(c):
                    gx = grup[min(kol - 1, i + 1)][j][0] - grup[max(0, i - 1)][j][0]
                    gy = c[min(sat - 1, j + 1)][0] - c[max(0, j - 1)][0]
                    m = gx.cross(gy)
                    m = m.normalized() if m.length > 1e-10 else n
                    if m.dot(n) < 0:
                        m = -m
                    s.v.append(q.copy()); s.n.append((m * .8 + n * .2).normalized()); s.uv.append((i / (kol - 1) * kilit, j / (sat - 1))); s.b.append(bagla(q))
            s._izgara(sat, kol, t0)
        return s

    def serit(s, nokta, en, kalin, tel=3, adim=18):
        """bıyık: verilen noktalardan geçen, ortası dolgun, ucu sivri tek parça şerit; üstünde tel tel oluk. nokta: [(a, y, dışa)] ya da Vector"""
        ps = [q if isinstance(q, Vector) else yuzey(q[0], q[1])[0] + yuzey(q[0], q[1])[1] * q[2] for q in nokta]
        def egri(t):
            x = t * (len(ps) - 1); k = min(len(ps) - 2, int(x)); f = x - k
            a, b, c, d = ps[max(0, k - 1)], ps[k], ps[k + 1], ps[min(len(ps) - 1, k + 2)]
            return .5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
        m = tel * 4 + 1; t0 = len(s.v); hep = []
        for k in range(adim + 1):
            t = k / adim; c = egri(t)
            d = (egri(min(1, t + .03)) - egri(max(0, t - .03))).normalized()
            q, n, _, uz = bvh.find_nearest(c)
            D = Vector((c.x, 0, c.z - ZC)).normalized()
            n = (n * max(0, 1 - uz / .012) + D * min(1, uz / .012) + D * .15).normalized()
            x = d.cross(n).normalized(); nn = x.cross(d).normalized()
            if nn.dot(n) < 0:
                nn = -nn
            g = (min(1, .45 + t * 2.6)) * (1 - t ** 2.4) ** .9
            hep.append([(c + x * en * .5 * g * u + nn * (kalin * g * (math.sqrt(max(0, 1 - u * u)) * (.72 + .28 * abs(math.cos((u + 1) * .5 * tel * math.pi + math.pi / 2)))) - .0008), nn * .7 + x * u * .7) for u in (-1 + 2 * i / (m - 1) for i in range(m))]
                       + [(c + x * en * .5 * g * u - nn * (kalin * .35 * g + .0008), -nn) for u in (.5, -.5)])
        sat = m + 2
        for k, c in enumerate(hep):
            for j, (q, n) in enumerate(c):
                s.v.append(q); s.n.append(n.normalized()); s.uv.append((j / sat * tel, k / adim)); s.b.append(bagla(q))
        for k in range(adim):
            for j in range(sat):
                a0, b0 = t0 + k * sat + j, t0 + k * sat + (j + 1) % sat
                s.i += [a0, b0, b0 + sat, a0, b0 + sat, a0 + sat]
        return s

    def duzelt(s):
        """üçgen yönü: dış yüz normalle aynı tarafa (Godot saat yönü)"""
        for k in range(0, len(s.i), 3):
            a, b, c = s.i[k:k + 3]
            f = (s.v[b] - s.v[a]).cross(s.v[c] - s.v[a])
            if f.dot(s.n[a] + s.n[b] + s.n[c]) > 0:
                s.i[k + 1], s.i[k + 2] = c, b
        return s


UD = AGIZ_Y + .0095     # üst dudağın üstü (bıyık çizgisi)
AD = AGIZ_Y - .012      # alt dudağın altı


def biyik(s, uc=20., en=.0105, sark=.0045, kalin=.0040):
    """uc: ağız köşesine doğru açı, sark: uçların aşağı inişi (eksi: yukarı kıvrık)"""
    for sx in (-1, 1):
        s.serit([(sx * .3, UD - .0006, .0004), (sx * uc * .30, UD + .0010, .0012), (sx * uc * .65, UD - sark * .45, .0012), (sx * uc, UD - .001 - sark, .0010)], en, kalin)


def yanak_siniri(ic_ust, dolu=1.):
    """kulak önünden çeneye inen sakal alanı: önde ağzın altı, yanda yanak çizgisi"""
    def f(a):
        t = min(1, abs(a) / 78)
        # ağız çevresi açık kalır, yanağa doğru yükselir
        u = ic_ust + (max(0, t - .22) / .78) ** 1.15 * .058 * dolu
        al = CENE + .0025 + max(0, t - .35) ** 1.3 * .046
        return max(u, al + .004), al
    return f


alt0 = lambda a: CENE + .003 + abs(a) * .00012


def kirli(s):
    f = yanak_siniri(AD + .002, .86)
    for k in range(620):
        a = s.r.uniform(-74, 74)
        u, al = f(a)
        s.tutam(a, s.r.uniform(al, u), (s.r.uniform(-.3, .3), -1, .25), s.r.uniform(.0022, .0036), .0009, .0004, seg=1, derin=.0003)
    for k in range(130):
        a = s.r.uniform(-15, 15)
        s.tutam(a, UD + s.r.uniform(-.0005, .0045), (a * .03, -1, .25), s.r.uniform(.002, .003), .0009, .0004, seg=1, derin=.0003)


def yap(ad):
    s = Sakal()
    if ad == "kirli":
        kirli(s)
    elif ad == "biyik":
        biyik(s, 21, .0120)
    elif ad == "sarkik":
        for sx in (-1, 1):
            p, _ = yuzey(sx * 21, CENE + .008)
            s.serit([(sx * .3, UD - .0006, .0004), (sx * 9, UD + .0008, .0014), (sx * 19, UD - .006, .0014), (sx * 23, AGIZ_Y - .012, .0022), Vector((p.x * 1.02, CENE - .002, p.z + .004)), Vector((p.x * .98, CENE - .032, p.z + .003))], .0105, .0042, adim=30)
    elif ad == "keci":
        s.hacim(13, lambda a: AD - .0035 + abs(a) * .00022, alt0, lambda b: .017 * (1 - .55 * b * b), 3, .0042, topla=.45, derin=.012)
    elif ad == "sivri":
        s.hacim(17, lambda a: AD - .0035 + abs(a) * .00015, alt0, lambda b: .050 * (1 - .74 * abs(b) ** 1.2), 5, .0050, topla=.22, derin=.018, disli=.25)
    elif ad == "favori":
        ust = lambda a: CENE + .012 + max(0, abs(a) / 82 - .2) ** 1.25 * .088
        alt = lambda a: CENE + .003 + max(0, abs(a) / 82 - .3) ** 1.3 * .050
        s.hacim(81, ust, alt, lambda b: .0065, 15, .0034, topla=.96, derin=.006, sut=5)
    elif ad == "kisa":
        f = yanak_siniri(AD - .001)
        s.hacim(78, lambda a: f(a)[0], lambda a: f(a)[1], lambda b: .007 + .006 * max(0, 1 - abs(b) * 2.6), 15, .0046, topla=.94, derin=.010, sut=5)
        biyik(s, 22, .0120, .0065)
    elif ad == "uzun":
        f = yanak_siniri(AD - .001)
        boy = lambda b: .012 + .062 * max(0, 1 - (abs(b) / .62) ** 1.7)
        s.hacim(78, lambda a: f(a)[0], lambda a: f(a)[1], boy, 15, .0058, topla=.66, derin=.026, sut=5, disli=.34)
        s.hacim(30, lambda a: AD - .002 + abs(a) * .0001, alt0, lambda b: .050 * (1 - .6 * abs(b) ** 1.5), 5, .0062, topla=.55, derin=.012, kat=.0030, tohum=4)
        biyik(s, 24, .0140, .0100, .0048)
    elif ad == "usta":
        biyik(s, 25, .0095, -.0045)
        s.hacim(9, lambda a: AD - .004 + abs(a) * .0003, alt0, lambda b: .030 * (1 - .6 * abs(b)), 3, .0040, topla=.25, derin=.012, disli=.25)
    return s.duzelt()


ADLAR = ["kirli", "biyik", "sarkik", "keci", "sivri", "favori", "kisa", "uzun", "usta"]
if __name__ == "__main__":
    print("SAKAL cene %.4f agiz %.4f" % (CENE, AGIZ_Y))
    cik = {"deri_n": len(V), "s": {}}
    hep = {}
    b64 = lambda f, l: base64.b64encode(struct.pack("<%d%s" % (len(l), f), *l)).decode()
    for ad in ADLAR:
        s = yap(ad); hep[ad] = s
        cik["s"][ad] = {"v": b64("f", [round(c, 6) for v in s.v for c in v]), "n": b64("f", [c for v in s.n for c in v]), "uv": b64("f", [c for v in s.uv for c in v]),
                        "i": b64("i", s.i), "bi": b64("i", [c for b in s.b for c in b[:3]]), "bw": b64("f", [c for b in s.b for c in b[3:]])}
        print("SAKAL", ad, "kose", len(s.v), "ucgen", len(s.i) // 3)
    json.dump(cik, open(K + "godot/data/sakal.json", "w"))
    if "resim" in sys.argv:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"; sc.display.shading.show_cavity = True; sc.display.shading.cavity_type = 'BOTH'
        sc.render.resolution_x, sc.render.resolution_y = 1900, 1060
        def mat(n, c):
            m = bpy.data.materials.new(n); m.diffuse_color = (*c, 1); return m
        mt, mk, mg = mat("t", (.9, .68, .52)), mat("k", (.16, .09, .05)), mat("g", (.15, .15, .2))
        R = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))   # Godot y yukarı -> Blender z yukarı, yüz -Y'ye bakar
        def koy(vs, tr, m, yer, don, ters):
            me = bpy.data.meshes.new("m"); me.from_pydata([R @ Vector(v) for v in vs], [], [(t[0], t[2], t[1]) for t in tr] if ters else tr); me.materials.append(m)
            for p in me.polygons: p.use_smooth = True
            o = bpy.data.objects.new("o", me); sc.collection.objects.link(o); o.location = yer; o.rotation_euler = (0, 0, don)
        for q, ad in enumerate(ADLAR):
            s = hep[ad]
            for j, don in enumerate((0, math.radians(50))):
                yer = ((q % 3) * .56 + j * .26, 0, -(q // 3) * .30)
                for y in Y:
                    koy(y["v"], [tuple(y["i"][k:k + 3]) for k in range(0, len(y["i"]), 3)], mt if "SKIN" in y["mat"] else mg, yer, don, True)
                koy(s.v, [tuple(s.i[k:k + 3]) for k in range(0, len(s.i), 3)], mk, yer, don, True)
        cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
        cam.data.type = "ORTHO"; cam.data.ortho_scale = 1.62; cam.location = (.69, -3, -.24); cam.rotation_euler = (math.pi / 2, 0, 0)
        sc.render.filepath = K + "_tmp/sakal_on.png"; bpy.ops.render.render(write_still=True)
