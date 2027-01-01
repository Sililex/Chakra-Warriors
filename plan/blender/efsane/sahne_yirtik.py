"""hiraishingiri ikinci tasarım önizlemesi. python sahne_yirtik.py [video] -> serit/yirtik_{arka,yan,uc}.jpg (büyük), video/yirtik_hiraishingiri.mp4"""
import sys, os; from sahne_hiraishin import *
KD = 'hiraishingiri'; P = .10; h = v3(0, 0, -7.); son = v3(0, 0, -5.8)      # son = hedefin 1,2 m ÖNÜ: oyundaki yer (mekanik değişmez)
ZEMIN = lambda x, z: 0.                                                   # yamaç denemesi bunu değiştirir
def otur(a, b, taban=None):
    """iki ucu araziye değen yer parçası: konum + dönüş (oyunda yapılacak hesabın aynısı)"""
    p, q = (np.array([e[0], ZEMIN(*e), e[1]]) for e in (a, b)); d = q - p; L = np.linalg.norm(d); R = bakR(d); return (p + q) / 2, R @ np.diag([1, 1, (L / taban if taban else 1) * 1.05])      # %5 bindirme: eğim kırıklarında aralık kalmaz
def yer(ad, r, a, b, taban=None, en=1.): m_, R = otur(a, b, taban); return (KD, ad, r, m_, R @ np.diag([en, 1, 1]), 1.)
def sh(t):
    r = t - P; mes = np.linalg.norm(son); Y = yR(yon(son)); pr = [(KD, 'git', r, v3(0, 0, 0), Y, 1.), (KD, 'iz', r, v3(0, 0, 0), Y @ np.diag([1, 1, mes / 8.]), 1.), (KD, 'git_yer', r, v3(0, 0, 0), Y, 1.), (KD, 'kes', r, h, I3, 1.), (KD, 'gel_yer', r + .033 if r >= 0 else -1, son, Y, 1.), (KD, 'gel', r + .033 if r >= 0 else -1, son, Y, 1.)]
    VR = cizer().ver(KD); bit = mes - 1.5; n = math.ceil((bit - .5) / 1.4); u = son / mes; uz = lambda k: (u * (.5 + (bit - .5) * k / n))[[0, 2]]
    pr += [yer('yol', r - .055 * k / n, uz(k), uz(k + 1), 1.4, .5 + .6 * (k + .5) / n) for k in range(n)] + [yer('yara%d' % k, r, *(np.array(e) + h[[0, 2]] for e in VR['yara%d' % k]['yer'])) for k in range(1, 7)]
    kay = v3(0, 0, 0); hk = 0 if r < .08 else min(51, 3 + (r - .08) * 30)
    q = min(max(0, r - .08), .75); uc = min(q, .52); yol = 7.2 * (1 - math.exp(-1.7 * q)); hd = h + v3(.86, 0, -.38) * yol * .95 + v3(0, max(0, 3.9 * uc - 7.5 * uc * uc), 0)      # hedef kesik yönünde savrulur (oyundaki itme bunu yapar)
    return dict(parca=pr, insan=[(KD, kl(KD, t, P), tuple((son + kay) if r >= 0 else kay), 0, BEN), ('onizle_tepki', hk, tuple(hd), 180, HEDEF)])
firla = lambda a, b, t: 1 - (1 - min(1, max(0, (t - a) / (b - a)))) ** 3
PITCH = -12.; FOV = 70.
def takip(t):                                                            # OYUNUN kamerası (player.gd _update_camera): omuz payı yok, 1,6 m yukarı eksen, 5,5 m geri, 16/sn yetişme
    r = max(0, t - P); s_ = son; o = s_ * (1 - math.exp(-16 * r)) + v3(0, 1.6, 0); a = math.radians(PITCH); ile = v3(0, math.sin(a), -math.cos(a)); return (tuple(o - ile * 5.5), tuple(o + ile), FOV)
KAM = dict(arka=('OYUNCU KAMERASI', takip), yan=('YAN', ((6.6, 2.1, -4.4), (0, .95, -4.6), 62)), uc=('ÖN 3/4', ((3.2, 1.9, -12.6), (.2, .95, -7.2), 52)))
AN = (.05, .10, .117, .15, .18, .20, .225, .26, .30, .40, .60, 1.10)
def buyuk(k, an=AN, n=3, w=800):
    C = cizer(); ad, km = KAM[k]; hh = w * H // W; P_ = Image.new('RGB', (n * w, 44 + hh * -(-len(an) // n)), (20, 20, 24)); d = ImageDraw.Draw(P_); d.text((12, 6), 'Sakeme Giri (hiraishingiri) · %s · BLENDER önizleme, oyunda denenmedi' % ad, font=F(24), fill=(255, 210, 120))
    for i, t in enumerate(an): x, y = i % n * w, 44 + i // n * hh; P_.paste(C.kare(sh, t, km).resize((w, hh), Image.LANCZOS), (x, y)); d.text((x + 10, y + 8), 'bırakış %+.3f sn' % (t - P), font=F(22), fill=(15, 15, 20))
    P_.save('%s/serit/yirtik_%s.jpg' % (TMP, k), quality=92)
if __name__ == '__main__':
    for k in KAM: buyuk(k)
    if 'yamac' in sys.argv:                                              # eğimli / dalgalı arazide yer parçaları uçlarından oturuyor mu
        import efs_kit as ek_; f = lambda x, z: .55 * math.sin(x * .55) + .16 * z * -1 + .22 * math.sin(z * .8 + 1); ZEMIN = f; C = cizer(); X = np.arange(-9, 9.01, .5); Zz = np.arange(-14, 5.01, .5); v = []; ii = []
        for a_ in X[:-1]:
            for b_ in Zz[:-1]:
                k_ = 1 if (int(a_ + 20) + int(b_ + 20)) % 2 else 1; o_ = len(v)
                for x, z in ((a_, b_), (a_, b_ + .5), (a_ + .5, b_ + .5), (a_ + .5, b_)): v.append((x, f(x, z) - .02, z, 0, 1, 0, 0, 1, 0, 1, .25 if (int(a_ + 20) + int(b_ + 20)) % 2 else 0, 0, .5, 1))
                ii += [(o_, o_ + 1, o_ + 2), (o_, o_ + 2, o_ + 3)]
        q = dict(C.ver(KD)['yol']); q.update(zaman=[0.], sure=99., c_beyaz=[.20, .27, .10], c_sari=[.17, .235, .085]); C.js['_yamac'] = dict(z=q); C.npz['_yamac'] = {'z_00/v': np.array(v, 'f4'), 'z_00/i': np.array(ii, 'i4')}
        def ys_(t):
            Q = sh(t); Q['parca'] = [x for x in Q['parca'] if x[1][:3] in ('yol', 'yar')] + [('_yamac', 'z', 0., v3(0, 0, 0), I3, 1.)]; Q['insan'] = []; return Q
        P_ = Image.new('RGB', (1920, 540)); [P_.paste(C.kare(ys_, .6, km), (i * 960, 0)) for i, km in enumerate((((.5, 4.2, .5), (0, .8, -7), 55), ((6.5, 2.6, -4.6), (0, .6, -7), 50)))]; P_.save(TMP + '/serit/yirtik_yamac.jpg', quality=92); raise SystemExit
    if 'video' in sys.argv:
        ys = [video(lambda t: sh(t - .35), 1.95, (lambda t, km=KAM[k][1]: km(t - .35)) if callable(KAM[k][1]) else KAM[k][1], '%s/video/_k%d.mp4' % (TMP, i)) for i, k in enumerate(('arka', 'yan', 'uc'))]; l = TMP + '/video/_k.txt'
        open(l, 'w').write(''.join("file '%s'\n" % os.path.basename(y) for y in ys)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', l, '-c', 'copy', TMP + '/video/_sessiz.mp4']); import ses_sakeme; ses_sakeme.videoya(TMP + '/video/_sessiz.mp4', TMP + '/video/yirtik_hiraishingiri.mp4', [i * 1.95 + .35 + P for i in range(3)], 5.85); os.remove(TMP + '/video/_sessiz.mp4'); [os.remove(y) for y in ys + [l]]
