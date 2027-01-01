"""KONOHA 3. TALIM SAHASI (2026-12-31, kullanici: "guzel acik alan, fazla agacla kor etme"). Kaynak refs/kamp_ref/Third_Training_Ground.PNG:
acik cayir, genis su, kiyida tas dizisi, uc kutuk; agac yalniz kenarda. Origin = dovus alaninin ortasi, on (-Y) = giris (koy yolu).
Anit tasi, uc kutuk ve hedef takimi oyunda ayri modeldir (konoha_bl.gd TALIM_ESYA); zemin duz z 0, golu arazi oyar (gol() oyunla ayni sekil).
  blender -b --python talim_saha.py -- [yaz]"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
if __name__ == '__main__': bpy.ops.wm.read_factory_settings(use_empty=True)
from binalar import *
import esya as e_
TOP, TOPK, TASR, CIM = h('#c4a273'), h('#a98558'), h('#a7a59a'), h('#7d9a4a')
KZ = h('#a5402f'); IPR = h('#d8c79c')
GX, GY, GA, GB = 0., 31., 50., 9.5   # gol: merkez, yari boylar


def golk(t): return 1 + .10 * math.sin(2 * t + .6) + .07 * math.sin(5 * t + 1.2)
def kiyi(t, k=1.): return GX + GA * golk(t) * k * math.cos(t), GY + GB * golk(t) * k * math.sin(t)


def leke(g, cx, cy, rx, ry, z=.035, t=0., c=TOP, n=36):   # basilmis toprak: kenari dalgali, ortasi acik
    if g.kati: return
    R = lambda a: 1 + .06 * math.sin(3 * a + t) + .04 * math.sin(7 * a + 2 * t); P = lambda i, k: V((cx + rx * R(i % n * math.tau / n) * k * math.cos(i * math.tau / n), cy + ry * R(i % n * math.tau / n) * k * math.sin(i * math.tau / n), z if k < 1 else -.05))
    for i in range(n):
        for a, b, p, q in ((0, .6, 1.05, 1.02), (.6, .9, 1.02, .92), (.9, 1., .92, .72)):
            Q = [P(i, a), P(i, b), P(i + 1, b), P(i + 1, a)] if a else [V((cx, cy, z)), P(i, b), P(i + 1, b)]; k = [p, q, q, p] if a else [p, q, q]
            g.yuz(Q, SIVA, [(v.x / 6, v.y / 6) for v in Q], [kat_renk(c, w) for w in k], (0, 0, 1))


def patika(g, P, w=1.5, z=.03):
    if g.kati: return
    P = [V((*p, 0)) for p in P]; S = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(8): t = k / 8; S.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    S.append(P[-1]); L = []
    for i, p in enumerate(S): d = (S[min(i + 1, len(S) - 1)] - S[max(i - 1, 0)]).normalized(); q = V((-d.y, d.x, 0)); ww = w * (1 + .13 * math.sin(i * 1.7) + .08 * math.sin(i * .6)); L.append([p + q * u * ww for u in (-1, -.72, 0, .72, 1)])
    for i in range(len(L) - 1):
        for j in range(4):
            Q = [L[i][j], L[i][j + 1], L[i + 1][j + 1], L[i + 1][j]]; zz = [(-.05 if u in (0, 4) else z) for u in (j, j + 1, j + 1, j)]; kk = [(.74 if u in (0, 4) else 1.02) for u in (j, j + 1, j + 1, j)]
            g.yuz([V((v.x, v.y, b)) for v, b in zip(Q, zz)], SIVA, [(v.x / 6, v.y / 6) for v in Q], [kat_renk(TOP, k) for k in kk], (0, 0, 1))


def tas(g, x, y, r, b, s, c=TASR, z=-.25):   # yuvarlanmis irmak tasi
    n, m = (7, 3) if g.uzak else (10, 5); X = []
    for j in range(m + 1):
        t = j / m; k = math.cos(t * 1.45) ** .55; X.append([V((x + r * k * (1 + .28 * noise.noise(V((math.cos(i * math.tau / n) + s, math.sin(i * math.tau / n), t + s * .3)))) * math.cos(i * math.tau / n), y + r * .82 * k * (1 + .28 * noise.noise(V((math.cos(i * math.tau / n) + s, math.sin(i * math.tau / n) + 3, t)))) * math.sin(i * math.tau / n), z + (b - z) * math.sin(t * 1.57))) for i in range(n)])
    for j in range(m):
        for i in range(n):
            Q = [X[j][i], X[j][(i + 1) % n], X[j + 1][(i + 1) % n], X[j + 1][i]]; o = sum(Q, V((0, 0, 0))) / 4; g.yuz(Q, BETON, [((i + a) / n * r, (j + q) / m * b / 3) for a, q in ((0, 0), (1, 0), (1, 1), (0, 1))], kat_renk(c, .68 + .4 * j / m + .1 * noise.noise(V((i, j, s)))), o - V((x, y, z)))
    g.duz(X[m], BETON, kat_renk(c, 1.12), (0, 0, 1))


def kutuk(g, x, y, b, r=.42, ip=True, z=-.4, c=AHS):
    g.boru([(x, y, z), (x, y, b * .5), (x, y, b)], r * 1.06, c, 12, AHSAP, PARCA, r); P = [(x + r * math.cos(i * math.tau / 12), y + r * math.sin(i * math.tau / 12), b) for i in range(12)]; g.duz(P, BETON, h('#d9b883'), (0, 0, 1))
    if not g.uzak:
        g.duz([(x + (p[0] - x) * .55, y + (p[1] - y) * .55, b + .006) for p in P], BETON, h('#b98f5c'), (0, 0, 1))
        if ip: [g.boru([(x, y, q), (x, y, q + .13)], r * 1.1, IPR, 12, BEZ) for q in (b - .42, b - .2) if q > .1]


def dir_(g, a, b, r=.08, c=AHSK, n=8): g.boru([V(a), (V(a) + V(b)) / 2, V(b)], r, c, n, AHSAP)
def ip(g, a, b, s=.3, r=.03): a, b = V(a), V(b); g.boru([a.lerp(b, i / 8) - V((0, 0, s * 4 * (i / 8) * (1 - i / 8))) for i in range(9)], r, IPR, 5, BEZ)


def tas_fener(g, x, y, s=1.):   # tas fener (toro); isigi FENER karesinde yanar
    for z0, z1, r, r2 in ((-.1, .22, .42, .38), (.22, 1.05, .15, .13), (1.05, 1.2, .2, .36), (1.62, 1.72, .3, .3)): g.boru([(x, y, z0 * s), (x, y, z1 * s)], r * s, TASR, 6, TAS, PARCA, r2 * s, True)
    g.boru([(x, y, 1.2 * s), (x, y, 1.62 * s)], .24 * s, h('#ffcf7a'), 6, FENER); g.boru([(x, y, 1.72 * s), (x, y, 1.86 * s), (x, y, 2.12 * s)], .56 * s, kat_renk(TASR, .85), 6, TAS, PARCA, .06 * s, True)


def sancak(g, x, y, b, c=KZ):
    dir_(g, (x, y, -.4), (x, y, b), .075); dir_(g, (x - .05, y, b - .15), (x + 1.15, y, b - .15), .04)
    e_.kumas(g, x + .1, x + 1.1, y, b - .18, 3.1, c)


def saha(g):
    # --- toprak: ortadaki dovus alani, patikalar, kutuk ve atis yeri
    leke(g, 0, 0, 14.5, 12., .04, 1.); leke(g, 32, 9, 7.5, 5.2, .035, 2.); leke(g, -38, -8, 5., 9., .035, .4); leke(g, 36, -21, 13., 7.5, .035, 3.)
    patika(g, [(1, -51), (.5, -47), (-1, -42), (1, -28), (0, -10)], 2.1); patika(g, [(8, 3), (18, 7), (27, 9)]); patika(g, [(-8, 3), (-18, 9), (-29, 12.5)]); patika(g, [(-9, -4), (-22, -7), (-35, -8)]); patika(g, [(8, -6), (18, -13), (27, -18)]); patika(g, [(0, 9), (-1.5, 15), (0, 20.5)], 1.7)
    if not g.uzak:   # dovus alaninin cevresi: gomulu tas dizisi (iceride kaldigini bilirsin), dort yone bosluk
        for i in range(64):
            a = i * math.tau / 64
            if min(abs(math.sin(2 * a)), 1) < .28: continue
            e_.top(g, (15.3 * math.cos(a), 12.8 * math.sin(a), .02), .24 + .09 * math.sin(i * 2.3), kat_renk(TASR, .9 + .15 * math.sin(i * 1.7)), 6, .6) if not g.kati else None
    # --- giris: iki kalin direk, ust kiris, levha, fener; iki yanda alcak tas duvar
    for s in (-1, 1):
        g.boru([(s * 4.2, -42, -.5), (s * 4.15, -42, 2.6), (s * 4.1, -42, 5.1)], .34, KZ, 12, AHSAP, PARCA, .3); g.silindir(s * 4.2, -42, -.2, .5, .55, TASR, BETON, 12); e_.ahsap(g, (s * 4.12, -42, 3.6), (.3, 1.5, .24), AHSK)
        fener(g, s * 3.0, -42, 3.55, .34); sancak(g, s * 6.6 - .55, -41.6, 6.2)
        for i in range(7): tas(g, s * (6. + i * 1.25), -42.3 + .25 * math.sin(i * 2.1), .75, .62 + .16 * math.sin(i * 1.3), i + s * 9)
    g.kutu((0, -42, 5.05), (11., .42, .42), PARCA, KZ, AHSAP); g.kutu((0, -42, 4.25), (8.9, .24, .3), PARCA, KZ, AHSAP); g.kutu((0, -42, 5.36), (12., .75, .16), PARCA, AHSK, AHSAP)
    g.kutu((0, -42, 4.66), (2., .16, .74), PARCA, AHSK, AHSAP)
    for s in (-1, 1): Q = [(-.88 * -s, -42 + s * .09, 4.34), (.88 * -s, -42 + s * .09, 4.34), (.88 * -s, -42 + s * .09, 4.98), (-.88 * -s, -42 + s * .09, 4.98)]; g.yuz(Q, PARCA, g.at(TABELA, .035, .765, .585, .985), h('#f0e4c4'), (0, s, 0))   # 'Konoha' (atlas satirinin ilk uc harfi)
    # --- gol kiyisi: tas dizisi (giris yonunde bosluk), sazlar, suya uzanan iskele, su ustu kutukleri
    for i in range(92):
        t = i * math.tau / 92; x, y = kiyi(t, 1.02 + .035 * math.sin(i * 2.9))
        if abs(x) < 3 and y < GY: continue
        r = .55 + .4 * ((i * .618) % 1); tas(g, x, y, r, .12 + .42 * ((i * .37) % 1), i * 1.3)
        if i % 3 == 0 and not g.uzak and not g.kati:
            x, y = kiyi(t, .955); [e_.yaprak(g, x + .35 * math.cos(q * 2.4), y + .3 * math.sin(q * 2.4), -.5, 6, 1.5 + .5 * (q % 2), .07, h('#7f9d4a'), .22) for q in range(3)]
    for i in range(13): e_.ahsap(g, (0, 20.4 + i * .52, .2), (2.3, .47, .1), kat_renk(AHS, .92 + .13 * (i % 3)))   # iskele
    for s in (-1, 1): g.kutu((s * .95, 23.5, .06), (.16, 6.9, .18), PARCA, AHSK, AHSAP); [dir_(g, (s * 1.1, y, -2.4), (s * 1.1, y, 1.), .12) for y in (20.8, 23.6, 26.4)]; ip(g, (s * 1.1, 20.8, .92), (s * 1.1, 23.6, .92), .16); ip(g, (s * 1.1, 23.6, .92), (s * 1.1, 26.4, .92), .16)
    for i, (x, y) in enumerate(((4.5, 28.5), (8.2, 31.), (12.4, 29.6), (16.2, 32.2), (20.4, 30.), (24.4, 32.6), (28.6, 30.6))): kutuk(g, x, y, .35 + .32 * (i % 4), .46, False, -2.4)
    # --- kutuk parkuru (sag on): yukselen basamaklar, halat koprulu kule, denge kalasi, asili torbalar
    for i in range(8): kutuk(g, 25.5 + i * 1.75, -24.5 + 1.1 * math.sin(i * 1.5), .5 + .5 * i, .46)
    for s in (-1, 1): [dir_(g, (41.6 + s * 1.5, -24 + q * 1.5, -.4), (41.6 + s * 1.3, -24 + q * 1.3, 6.4), .16) for q in (-1, 1)]
    g.kutu((41.6, -24, 4.55), (3.4, 3.4, .2), PARCA, AHS, AHSAP); kirma(g, 3.2, 3.2, 6.6, 1.3, CATIK, .7, 41.6, -25.6)
    for q in (-1, 1): dir_(g, (40.2, -24 + q * 1.42, 5.4), (43., -24 + q * 1.42, 5.4), .05)
    for i in range(12): e_.ahsap(g, (41.6, -21.8 + i * .66, 4.5 - .9 * math.sin((i + .5) / 12 * math.pi)), (1.3, .5, .09), AHS)   # halat kopru
    for s in (-1, 1): ip(g, (41.6 + s * .7, -22.3, 5.4), (41.6 + s * .7, -13.8, 5.4), .9, .04); dir_(g, (41.6 + s * .8, -13.6, -.4), (41.6 + s * .8, -13.6, 5.6), .15)
    g.kutu((41.6, -13.2, 4.45), (2.4, 1.6, .2), PARCA, AHS, AHSAP); [e_.ahsap(g, (41.6, -12.3, .5 + i * .55), (1.5, .12, .1), AHSK) for i in range(8)]
    for x in (27.6, 34.4): e_.ahsap(g, (x, -15, .4), (.4, .9, .8), AHSK)
    e_.ahsap(g, (31, -15, .88), (8.4, .36, .22), AHS)
    # --- asili torbalar (dovus alaninin solu) + silah sehpasi
    for x in (-22, -14.6): dir_(g, (x, -17, -.4), (x, -17, 3.7), .15)
    dir_(g, (-22.6, -17, 3.55), (-14, -17, 3.55), .13)
    for i, x in enumerate((-20.4, -18.3, -16.2)): g.boru([(x, -17, 3.5), (x, -17, 2.6)], .025, IPR, 5, BEZ); g.boru([(x, -17, 2.6), (x, -17, 2.45), (x, -17, 1.75), (x, -17, 1.05), (x, -17, .92)], .33, (h('#b99a62'), h('#9c4636'), h('#b99a62'))[i], 12, BEZ, PARCA, .31, True)
    for x in (-10.2, -7.4): e_.ahsap(g, (x, -17.4, .7), (.12, .5, 1.4), AHSK)
    e_.ahsap(g, (-8.8, -17.4, 1.25), (3., .12, .1), AHSK); [e_.mizrak(g, -9.9 + i * .44, -17.55, 1.9) for i in range(3)]; [e_.kilic(g, (-8.4 + i * .36, -17.6, .1), (0, .12, 1)) for i in range(3)]
    # --- cardak: takimin toplandigi yer (kirmizi cati, sedir, masa)
    cx, cy = -27, -24
    for sx in (-1, 1):
        for sy in (-1, 1): dir_(g, (cx + sx * 2.7, cy + sy * 2., -.3), (cx + sx * 2.7, cy + sy * 2., 3.), .15)
    g.kutu((cx, cy, .12), (6.6, 5.2, .3), BETON, TASR); kirma(g, 5.4, 4., 3.1, 1.6, CATIK, .95, cx, cy - 2.)
    for q, w, d in ((cy + 1.8, 5., .6),): g.kutu((cx, q, .72), (w, d, .1), PARCA, AHS, AHSAP); [g.kutu((cx + s * 2.1, q, .48), (.16, d, .4), PARCA, AHSK, AHSAP) for s in (-1, 1)]
    for s in (-1, 1): g.kutu((cx + s * 2.2, cy - .1, .72), (.6, 2.8, .1), PARCA, AHS, AHSAP); g.kutu((cx + s * 2.2, cy - .1, .48), (.4, .2, .4), PARCA, AHSK, AHSAP)
    g.kutu((cx, cy, .98), (1.5, 1.3, .1), PARCA, h('#a27a4f'), AHSAP); g.kutu((cx, cy, .6), (.3, .3, .7), PARCA, AHSK, AHSAP); fener(g, cx, cy - 2., 2.5, .3); e_.fici(g, cx + 3.9, cy + 1.6, 0, .38, .9, su=True); e_.sandik(g, cx - 4., cy + 1.5, 0, 1., .7, .6, .3)
    # --- isik: tas fenerler (giris yolu, dovus alani, anit, iskele, kutukler)
    for x, y in ((-3.8, -34), (3.8, -26), (-12.5, -11.5), (12.5, -11.5), (-13, 11), (13, 11), (-30.5, 9.5), (-37.5, 9.5), (2.4, 19.), (27, 14.5), (38.5, 12.5), (-34, -17), (24, -11.5)): tas_fener(g, x, y, 1.05)
    # --- cayirda oturulacak kutukler (izleyen takim)
    for x, y, a in ((18.5, -3.5, 1.35), (18.8, 1.5, 1.7), (-18.6, -2., 1.6)): u = V((math.cos(a), math.sin(a), 0)); g.boru([V((x, y, .38)) - u * 1.7, V((x, y, .4)), V((x, y, .38)) + u * 1.7], .4, AHS, 10, AHSAP, PARCA, None, True)


def yap(uzak=False, kati=False): g = Ag(31, False, None, 9, 60, (0, 0), uzak); g.kati = kati; saha(g); return bitir(g, 'k2_talim_saha')


if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; sc = bpy.context.scene
    if 'yaz' in A:
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cikti.py'), encoding='utf8').read(); ns = dict(globals()); ns['__file__'] = os.path.abspath(__file__)
        bas = src.index("KOK = "); exec(src[bas:src.index('KAPI = dict')], ns); exec(src[src.index('KAT4 = ('):src.index('YALNIZ = ')], ns)
        L = [(yap(), 'yakin'), (yap(True), 'uzak'), (yap(False, True), 'kaba-colonly')]; print('UCGEN', [o['ucgen'] for o, _ in L]); ns['yaz']('k2_talim_saha', L); print('CIKTI_OK')
    else:
        W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; b = W.node_tree.nodes['Background']; b.inputs[0].default_value = (.55, .68, .85, 1); b.inputs[1].default_value = .9
        s = bpy.data.lights.new('s', 'SUN'); s.energy = 2.6; s.color = (1, .95, .86); o = bpy.data.objects.new('s', s); o.rotation_euler = (.85, 0, -.7); sc.collection.objects.link(o)
        g = Ag(1); n = 96; D = [V((200 * math.cos(i * math.tau / n), 200 * math.sin(i * math.tau / n) + GY, -.02)) for i in range(n)]; K = [V((*kiyi(i * math.tau / n), -.02)) for i in range(n)]
        [g.duz([K[i], D[i], D[(i + 1) % n], K[(i + 1) % n]], SIVA, h('#7f9c4c'), (0, 0, 1)) for i in range(n)]; g.duz([V((p.x, p.y, -.45)) for p in K], SIVA, h('#4f8fa8'), (0, 0, 1)); sc.collection.objects.link(bitir(g, 'zemin'))
        g = Ag(2); [g.boru([(x, 9, 0), (x, 9, 1.7)], .28, h('#d0703a'), 10, DUZ) for x in (-9, -3, 3, 9)]; sc.collection.objects.link(bitir(g, 'olcek')); o = yap(); sc.collection.objects.link(o); print('UCGEN', o['ucgen'])
        sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 12; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.image_settings.file_format = 'JPEG'
        c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 26; c.data.clip_end = 900; os.makedirs('D:/Naruto 3D Game/_tmp/talim', exist_ok=True)
        for ad, p, q in (('ust', (0, -78, 46), (0, 0, 0)), ('giris', (-3, -58, 3.2), (1, 0, 3)), ('goz', (-14, 14, 4), (30, -18, 1.5)), ('gol', (-30, 4, 7), (6, 32, 0))):
            c.location = p; c.rotation_euler = (V(q) - V(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = 'D:/Naruto 3D Game/_tmp/talim/konoha_' + ad + '.jpg'; bpy.ops.render.render(write_still=True)
