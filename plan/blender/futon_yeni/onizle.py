"""blender -b --python onizle.py -- <id> uret,klip,serit,video   : efekt üret + klip üret + kare şeridi / video kareleri
Her jutsu modülü: uret(bpy), olaylar(t, agiz), PRE; isteğe bağlı BAKIS (kameralar), ANLAR, SON"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, bpy, numpy as np
from hava import *
a = sys.argv[sys.argv.index('--') + 1:]; kid = a[0]; ne = a[1].split(',') if len(a) > 1 else ['uret', 'klip', 'serit']; M = importlib.import_module('j_' + kid)
if 'uret' in ne: bpy.ops.wm.read_factory_settings(use_empty=True); M.uret(bpy)
if set(ne) & {'klip', 'serit', 'video', 'poz'}:
    import sahne, hareket
    from cagiran import J
    S = sahne.Sahne((560, 350)); kl = hareket.uret(S, [kid]); H, N = kl['f_' + kid]; fr = S.rig.frames['f_' + kid]
    agiz = lambda t: np.array((fr[int(np.clip(round(H + t * 30), 0, N))].X(J + 'C_Head') @ S.Y.AGIZ)[:]); S.efekt(kid); R = os.path.join(CIK, 'render', kid); os.makedirs(R, exist_ok=True)
    def el(t, yer=(.09, .0, -.035), ek=(.62, .78, 0)):
        X = fr[int(np.clip(round(H + t * 30), 0, N))].X(J + 'R_Hand'); q = np.array(X.to_3x3()); h = S.rig.H[J + 'R_Hand']; y = bir(q @ np.array(ek)); z = bir(q @ V3(0, 0, -1.)); x = np.cross(y, z); return np.array((X @ (h + Vector(yer)))[:]), np.stack([x, y, z], 1)
    from mathutils import Vector; M.el = el
    son = getattr(M, 'SON', 1.4); HD = getattr(M, 'HEDEF', 10.); B = getattr(M, 'BAKIS', dict(yan=((HD * .62 + 6., HD * .5 - .5, 2.2), (0, HD * .5, 1.0), 62), on=((-2.6, HD + 4.5, 2.6), (0, HD * .45, 1.1), 50), uc=((3.6, -3.4, 2.7), (.2, HD * .40, .8), 52)))
    if hasattr(M, 'kukla'): S.kukla_kur()
    def kur(t):
        hasattr(M, 'kukla') and S.kukla_koy(*M.kukla(t)); S.poz('f_' + kid, float(np.clip(H + t * 30, 0, N))); S.yerlestir(M.olaylar(t, agiz))
    if 'serit' in ne:
        for b, (g, h, fv) in B.items():
            for i, t in enumerate(M.ANLAR): kur(t); S.cek(g, h, os.path.join(R, 'serit_%s_%02d.jpg' % (b, i)), fv)
        for i, (t, g, h, fv) in enumerate(getattr(M, 'YAKIN', [])): kur(t); S.cek(g, h, os.path.join(R, 'yakin_%02d.jpg' % i), fv)
    if hasattr(M, 'kukla') and 'video' in ne:                                                                  # büyük tek kareler (1600x900)
        S.sc.render.resolution_x, S.sc.render.resolution_y = 1600, 900
        for i, (b, t) in enumerate((('arka', .05), ('arka', .09), ('arka', .13), ('arka', .17), ('arka', .24), ('arka', .32), ('hedef', .10), ('hedef', .14), ('hedef', .24), ('yan', .12), ('yan', .22), ('arka', 1.1))): kur(t); g, h, fv = B[b]; S.cek(g, h, os.path.join(CIK, 'buyuk_%s_%d_%s.jpg' % (kid, i, b)), fv)
    if 'poz' in ne:
        hasattr(M, 'kukla') and S.kukla_koy(0, (0, -500, 0), 0)
        S.sc.render.resolution_x, S.sc.render.resolution_y = 320, 380; n = 0
        for ad, (h, son_) in kl.items():
            for j, f in enumerate(np.linspace(0, son_, 5) if ad.endswith('_yog') else [0, h * .45, h * .84, h, h + 2, h + 5, h + (son_ - h) * .6, son_]):
                for v, g in (('a', (2.2, 2.9, 1.6)), ('b', (3.6, .1, 1.3))): S.yerlestir([]); S.poz(ad, float(f)); S.cek(g, (0, .1, .88), os.path.join(R, 'poz_%s_%s_%02d.jpg' % (ad, v, j)), 36)
    if 'video' in ne:
        S.sc.render.resolution_x, S.sc.render.resolution_y = 854, 480; n = 0
        for b in getattr(M, 'VIDEO', ('uc', 'yan')):
            g, h, fv = B[b]
            for t in np.arange(-M.PRE - .1, son, 1 / 30): kur(t); S.cek(g, h, os.path.join(R, 'v_%04d.jpg' % n), fv); n += 1
print('TAMAM', kid)
