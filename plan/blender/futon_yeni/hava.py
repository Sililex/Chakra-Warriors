"""Fūton üretim aracı (görünüş içermez, yalnız çizim gereçleri). Birim metre, ileri = +Y, yukarı = +Z, sağ = +X.
Rüzgâr = KATI, opak, sivri uçlu şerit + koyu kontur (ters kabuk) + taşınan gerçek parça (yaprak, kum, kesek, ot, kıymık).
Köşe rengi: r = palet sırası / 8, g = parçanın kopma eşiği (0..1, bitişte parça parça yok olur), b = zemin rengine boyanma payı.
Palet: 0 kontur, 1 gölge, 2 orta, 3 ışık, 4 toprak koyu, 5 toprak açık, 6 yaprak / ot koyu, 7 yaprak / ot açık"""
import numpy as np, os, json, math
KOK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
CIK = os.path.join(KOK, '_tmp', 'futon_yeni')
TP = 2 * np.pi; GA = 2.399963
ss = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
sa = lambda i, k=0: (math.sin(i * 127.1 + k * 311.7 + 1.3) * 43758.5453) % 1.0          # sabit rastgele 0..1
sr = lambda i, k, a, b: a + (b - a) * sa(i, k)
V3 = lambda *a: np.array(a, float)
ISIK = V3(.35, -.35, .87)


def bir(v):
    v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


# ---- RENK AİLESİ (kullanıcı kuralı): her rüzgâr tekniği beyaz gövde + soluk buz mavisi + çelik mavisi gölge + mavi-siyah kontur. Teknikler renkle DEĞİL biçimle ayrılır.
HAVA = ('17243A', '6E9FCB', 'C4E2F5', 'FFFFFF')


def hava_rengi(ton=0., toprak=('5E4A30', 'B08F5A'), ot=('4F7434', '93B84C')):
    """8'lik palet. ton -1..1: yalnız açıklık oynar (en çok %8), renk tonu asla; toprak ve ot doğal renginde kalabilir"""
    f = 1 + .08 * float(np.clip(ton, -1, 1)); return ['%02X%02X%02X' % tuple(min(255, round(int(h[j:j + 2], 16) * (f if n in (1, 2) else 1))) for j in (0, 2, 4)) for n, h in enumerate(HAVA)] + list(toprak) + list(ot)


def renk_denet(palet):
    """hava renkleri aile dışındaysa hata metni, değilse None"""
    import colorsys
    for n, h in enumerate(palet[:4]):
        H, S, V = colorsys.rgb_to_hsv(*(int(h[j:j + 2], 16) / 255 for j in (0, 2, 4))); H *= 360; a, b = ((.08, .30), (.70, .90), (.88, 1.), (.97, 1.))[n]
        if not a <= V <= b or n < 3 and not 195 <= H <= 225 or n == 3 and S > .04: return 'hava rengi %d aile dışı: %s' % (n, h)


class Kare:
    """bir çizim karesi: şeritler + parçalar -> köşe, yüz, köşe rengi"""
    def __init__(s): s.V = []; s.F = []; s.C = []; s.n = 0

    def ekle(s, V, F, ren, kop=.5, zem=0.):
        V = np.asarray(V, float); F = np.asarray(F, int)
        if len(F) == 0: return
        s.V.append(V); s.F.append(F + s.n); s.n += len(V); C = np.empty((len(V), 3)); C[:, 0] = np.asarray(ren) / 8.; C[:, 1] = kop; C[:, 2] = zem; s.C.append(C)

    def _bant(s, A, B, ren, kop, zem=0.):
        n = len(A); i = np.arange(n - 1); s.ekle(np.vstack([A, B]), np.vstack([np.stack([i, i + n + 1, i + n], 1), np.stack([i, i + 1, i + n + 1], 1)]), ren, kop, zem)

    def serit(s, P, w, ust=(0, 0, 1), kal=.35, kontur=.022, bant=(2, 3, 1), alt=(1, 2), kayik=.0, kop=None):
        """sivri uçlu katı şerit. P yol (n,3), w yarı genişlik (n), ust yüzün baktığı yön (3 ya da n,3), kal = kalınlık/genişlik, kayik = ışık bandının kayması"""
        P = np.asarray(P, float); n = len(P); w = np.maximum(np.broadcast_to(w, (n,)).astype(float), 0); T = bir(np.gradient(P, axis=0)); U = np.broadcast_to(np.asarray(ust, float), (n, 3)); U = U - T * (U * T).sum(1)[:, None]
        z = np.linalg.norm(U, axis=1) < 1e-3; U = np.where(z[:, None], np.cross(T, [1., .1, 0]), U); U = bir(U); S = np.cross(T, U); kop = sa(len(s.V), 5) if kop is None else kop; W = w[:, None]
        L, R = P - S * W, P + S * W; a, b = P + S * W * (-.45 + kayik) + U * W * kal, P + S * W * (.35 + kayik) + U * W * kal; D = P - U * W * kal
        for X, Y, c in ((L, a, bant[0]), (a, b, bant[1]), (b, R, bant[2]), (R, D, alt[0]), (D, L, alt[1])): s._bant(Y, X, c, kop)
        if kontur > 0:
            k = kontur * np.clip(w / max(1e-6, w.max()) * 1.6, .25, 1)[:, None]; E = np.zeros((n, 1)); E[0] = -1; E[-1] = 1; Q = P + T * E * kontur * 2.5; W2 = W + k * 1.25; H = W * kal + k
            l, r, u, d = Q - S * W2, Q + S * W2, Q + U * H, Q - U * H; u1, u2 = u - S * W2 * .45, u + S * W2 * .45
            for X, Y in ((l, u1), (u1, u2), (u2, r), (r, d), (d, l)): s._bant(X, Y, 0, kop)

    def cisim(s, V, F, ren, kontur=.0, kop=.5, zem=0., merkez=None):
        """düz yüzlü katı parça; ren = (koyu, açık): yüzün ışığa bakışına göre; kontur = ters kabuk payı"""
        V = np.asarray(V, float); F = np.asarray(F, int); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; N = bir(np.cross(b - a, c - a)); m = V.mean(0) if merkez is None else merkez
        ters = ((a + b + c) / 3 - m) @ np.ones(3) * 0 + (((a + b + c) / 3 - m) * N).sum(1) < 0; F = np.where(ters[:, None], F[:, [0, 2, 1]], F); N = np.where(ters[:, None], -N, N)
        ak = N @ bir(ISIK) > .25; q = V[F].reshape(-1, 3); s.ekle(q, np.arange(len(q)).reshape(-1, 3), np.repeat(np.where(ak, ren[1], ren[0]), 3), kop, zem)
        if kontur > 0: s.ekle(m + (V - m) + bir(V - m) * kontur, F[:, [0, 2, 1]], 0, kop)

    def tas(s, p, r, i, don=0., ren=(4, 5), kontur=.012, bas=.7):
        """köşeli kesek / çakıl"""
        o = np.array([[-1, -1, -.7], [1, -.8, -.8], [.8, 1, -.7], [-.8, .9, -.8], [-.55, -.6, .7], [.7, -.45, .55], [.45, .6, .8], [-.6, .5, .5]], float) * .68; o = o * (1 + .55 * np.array([[sa(i, 10 + a * 3 + b) - .5 for b in range(3)] for a in range(8)])) * [1.1, .8, bas]
        Q = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]]
        s.cisim(np.asarray(p) + (o @ donme(don * (1 + sa(i, 1)), i)) * r, [t for q in Q for t in (q[:3], [q[0], q[2], q[3]])], ren, kontur * min(1, r / .05), sa(i, 7), 1. if ren[0] == 4 else 0.)

    def yaprak(s, p, r, i, don=0., ren=(6, 7)):
        """ortasından katlı yaprak: iki yüzü de görünür"""
        o = np.array([[0, -1, 0], [.42, -.15, .18], [0, 1.05, .05], [-.42, -.15, .18], [0, -.1, 0]], float) @ donme(don * (1 + .6 * sa(i, 1)), i); V = np.asarray(p) + o * r; k = sa(i, 7)
        s.ekle(V[[0, 1, 4, 1, 2, 4]], [[0, 1, 2], [3, 4, 5]], ren[1], k); s.ekle(V[[2, 3, 4, 3, 0, 4]], [[0, 1, 2], [3, 4, 5]], ren[0], k)
        s.ekle(V[[0, 1, 4, 1, 2, 4, 2, 3, 4, 3, 0, 4]], [[0, 2, 1], [3, 5, 4], [6, 8, 7], [9, 11, 10]], ren[0], k)

    def ot(s, p, yon, boy, en=.035, ren=(6, 7), kiv=.5, i=0):
        """tek ot bıçağı: kökten yon'e yatar"""
        u = np.linspace(0, 1, 4); y = np.asarray(yon, float); boy = boy * (.30 + .70 * min(1, np.hypot(y[0], y[1]) * 1.4)); P = np.asarray(p) + np.outer(u * boy * .5, [0, 0, 1]) * (1 - np.hypot(y[0], y[1]) * .8) + np.outer(boy * u ** (1 + kiv), y); w = en * (1 - u) + .002; S = bir(np.cross(bir(y + [0, 0, 1e-3]), [0, 0, 1]) + [1e-3, 0, 0])
        A, B = P - S * w[:, None], P + S * w[:, None]; k = sa(i, 7); s._bant(A, B, ren[1], k); s._bant(B, A, ren[0], k)

    def kiymik(s, p, r, i, don=0., ren=(4, 5)):
        o = np.array([[0, -1, 0], [.12, -.2, .05], [-.1, -.1, .06], [0, 1, 0], [0, 0, -.12]], float) @ donme(don * (1 + sa(i, 1)), i); s.cisim(np.asarray(p) + o * r, [[0, 1, 2], [3, 2, 1], [0, 4, 1], [0, 2, 4], [3, 1, 4], [3, 4, 2]], ren, .008, sa(i, 7))

    def yer(s, P, w, ren=4, h=.018, zem=1., kop=.99):
        """zemine serili düz şerit (süpürülmüş toprak, yarık)"""
        P = np.array(P, float); P[:, 2] = np.maximum(P[:, 2], h); T = bir(np.gradient(P, axis=0) * [1, 1, 0]); S = np.stack([-T[:, 1], T[:, 0], 0 * T[:, 0]], 1); w = np.broadcast_to(w, (len(P),))[:, None]; s._bant(P - S * w, P + S * w, ren, kop, zem)

    def al(s): return np.vstack(s.V), np.vstack(s.F), np.vstack(s.C)


def donme(a, i=0):
    """i'ye özgü eksende a radyan"""
    k = bir(V3(sa(i, 21) - .5, sa(i, 22) - .5, sa(i, 23) - .5)); a = a + TP * sa(i, 24); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def uc(n, en, bas=.35, us=.8, son=1.0):
    """iki ucu sivri genişlik: en geniş yeri bas'ta (0 kuyruk, 1 baş)"""
    u = np.linspace(0, 1, n); return en * np.where(u < bas, (u / bas) ** son, np.clip((1 - u) / (1 - bas), 0, 1) ** us)


def pencere(yol, a, b, n):
    """yol(u) eğrisinin [a,b] aralığı (0..1'e kırpılır); boşsa None"""
    a, b = max(0., a), min(1., b); return None if b - a < .02 else np.array([yol(u) for u in np.linspace(a, b, n)])


class Teknik:
    """parça kare dizileri -> glb (oyun oynatıcısının düzeni: <parça>_<kare>) + <id>.json + önizleme npz"""
    def __init__(s, kid): s.kid = kid; s.p = {}; s.k = {}

    def parca(s, ad, zaman, sure, ciz, dongu=False, yirt_bas=.74, **ek):
        kl = []
        for t in zaman: k = Kare(); ciz(k, float(t)); kl.append(k.al())
        s.k[ad] = kl; s.p[ad] = dict(kare=len(kl), sure=sure, dongu=dongu, zaman=[0.] + [round(float(t), 4) for t in list(zaman)[1:]], katman=0, dil_boy=0., madde='serit', yirt_bas=yirt_bas, **ek)

    def bitir(s, palet, bpy=None):
        h_ = renk_denet(palet)
        if h_: raise ValueError(s.kid + ': ' + h_)
        d = os.path.join(CIK, 'cikti'); os.makedirs(d, exist_ok=True); s.p['palet'] = palet; json.dump(s.p, open(os.path.join(d, s.kid + '.json'), 'w', encoding='utf8'), indent=1)
        z = {}
        for ad, kl in s.k.items():
            for i, (V, F, C) in enumerate(kl): z['%s_%02d/v' % (ad, i)] = V.astype(np.float32); z['%s_%02d/f' % (ad, i)] = F.astype(np.int32); z['%s_%02d/c' % (ad, i)] = C.astype(np.float32)
        np.savez_compressed(os.path.join(d, s.kid + '.npz'), **z)
        for ad, kl in s.k.items(): f = [len(q[1]) for q in kl]; print('PARCA %s/%s kare %d ucgen ort %d max %d kose max %d' % (s.kid, ad, len(kl), np.mean(f), max(f), max(len(q[0]) for q in kl)), flush=True)
        if bpy: s._glb(bpy, os.path.join(d, s.kid + '.glb'))

    def _glb(s, bpy, yol):
        ob = []; mt = bpy.data.materials.get('hava') or bpy.data.materials.new('hava')
        for ad, kl in s.k.items():
            for i, q in enumerate(kl): o = nesne(bpy, '%s_%02d' % (ad, i), *q); o.data.materials.append(mt); ob.append(o)
        for o in bpy.context.scene.objects: o.select_set(o in ob)
        bpy.ops.export_scene.gltf(filepath=yol, export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_normals=False, export_tangents=False, export_morph=False)
        for o in ob: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
        print('GLB %s %.2f MB' % (yol, os.path.getsize(yol) / 1e6), flush=True)


def nesne(bpy, ad, V, F, C):
    me = bpy.data.meshes.new(ad); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(F) * 3); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, len(F) * 3, 3, dtype=np.int32))
    me.update(calc_edges=True); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.hstack([C, np.ones((len(C), 1))]).astype(np.float32).ravel())
    o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o); return o
