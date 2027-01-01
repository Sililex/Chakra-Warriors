"""Launcher'ın parça parça güncellemesi için paket: Oyun/ -> ChakraWarriors_vX.cwp.001.. (bütün bloklar) + ChakraWarriors_vX.cwm (dizin).

    python tools/make_pack.py [kaynak klasör] [çıktı klasörü] [sürüm]

Her dosya bloklara ayrılır; .pck'da sınırlar içindeki kaynakların başlangıcıdır, araya kaynak girince yalnız o blok değişir.
Launcher dizini indirir, elindeki sürümün bloklarıyla karşılaştırır, yalnız eksik blokları (HTTP Range) çeker; blok başına SHA-256.
Dizin (gzip metin): CWM1 / f <boyut> <sha256> <ad> / b <sha256> <boyut> <paketteki boyut> <paketteki yer>  (boyutlar eşitse sıkıştırılmamış)."""
import gzip, hashlib, os, struct, sys, zipfile, zlib
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PART = 1024 * 1048576
EN_AZ, EN_COK, TEK = 256 << 10, 4 << 20, 8 << 20


def sinirlar(yol):
    """Blok başlangıçları (artan) + dosya sonu"""
    boy = os.path.getsize(yol)
    if not yol.lower().endswith('.pck'):
        return list(range(0, boy, 1 << 20)) + [boy]
    with open(yol, 'rb') as f:
        bas = f.read(40)
        assert bas[:4] == b'GDPC' and struct.unpack('<I', bas[4:8])[0] == 4, 'pck biçimi değişmiş'
        taban, dizin = struct.unpack('<2Q', bas[24:40])
        f.seek(dizin)
        d = f.read()
    n, p, L = struct.unpack('<I', d[:4])[0], 4, []
    for _ in range(n):
        k = struct.unpack('<I', d[p:p + 4])[0]
        ad = d[p + 4:p + 4 + k]
        L.append((struct.unpack('<Q', d[p + 4 + k:p + 12 + k])[0] + taban, ad))
        p += 4 + k + 36
    L.sort()
    B = [0, taban]
    for yer, ad in L:
        a = yer - B[-1]
        if a >= EN_COK or (a >= EN_AZ and zlib.crc32(ad) % 4 == 0):
            B.append(yer)
    B.append(dizin)
    B.append(boy)
    out = [0]
    for x in sorted(set(B)):
        while x - out[-1] > TEK:
            out.append(out[-1] + TEK)
        if x > out[-1]:
            out.append(x)
    return out


def _blok(yol, a, b):
    with open(yol, 'rb') as f:
        f.seek(a)
        h = f.read(b - a)
    c = zlib.compressobj(6, zlib.DEFLATED, -15)
    z = c.compress(h) + c.flush()
    return hashlib.sha256(h).hexdigest(), h, z if len(z) < len(h) * 0.98 else h


def yap(dosyalar, cik, surum, part=PART):
    """dosyalar: [(yol, kurulu ad)]. Döner: yüklenecek dosyalar"""
    kok = os.path.join(cik, 'ChakraWarriors_%s' % surum)
    sat, yer, gor, parca, o = ['CWM1'], 0, {}, [], None
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 2)) as ex:
        for yol, ad in dosyalar:
            B = sinirlar(yol)
            top, bl = hashlib.sha256(), []
            for i in range(0, len(B) - 1, 32):   # bellek: en çok 32 blok birden
                son = min(i + 32, len(B) - 1)
                for sha, h, z in ex.map(lambda k: _blok(yol, B[k], B[k + 1]), range(i, son)):
                    top.update(h)
                    if sha not in gor:
                        gor[sha] = (len(h), len(z), yer)
                        k = 0
                        while k < len(z):
                            if yer % part == 0:
                                if o:
                                    o.close()
                                parca.append('%s.cwp.%03d' % (kok, len(parca) + 1))
                                o = open(parca[-1], 'wb')
                            m = min(len(z) - k, part - yer % part)
                            o.write(z[k:k + m])
                            k += m
                            yer += m
                    bl.append('b %s %d %d %d' % ((sha,) + gor[sha]))
            sat.append('f %d %s %s' % (os.path.getsize(yol), top.hexdigest(), ad))
            sat += bl
    if o:
        o.close()
    diz = kok + '.cwm'
    with open(diz, 'wb') as f:
        f.write(gzip.compress(('\n'.join(sat) + '\n').encode('utf-8'), 9, mtime=0))
    print('paket', surum, len(gor), 'blok', yer >> 20, 'MB', len(parca), 'parça, dizin', os.path.getsize(diz) >> 10, 'KB')
    return parca + [diz]


def oyun_dosyalari(kl):
    return [(os.path.join(kl, d), d) for d in sorted(os.listdir(kl)) if d.lower().endswith(('.exe', '.pck', '.dll'))]


def kopru(cik, surum, launcher, oku=''):
    """Büyük paketi bilmeyen eski launcher'lar ve elle indirenler için küçük zip: yeni launcher + işaret. Eski launcher bunu kurup
    kendini yeniler, yeni launcher işareti görünce oyunu indirir. Adı eski launcher'ın aradığı ad olmalı."""
    p = os.path.join(cik, 'ChakraWarriors_%s.zip' % surum)
    with zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED) as z:
        z.write(launcher, 'ChakraWarriors/ChakraWarriorsLauncher.exe')
        z.writestr('ChakraWarriors/full_download_needed.txt', 'ChakraWarriorsLauncher.exe downloads the full game.\r\n')
        if oku:
            z.writestr('ChakraWarriors/README.txt', oku.replace('\n', '\r\n').encode('utf-8-sig'))
    return p


if __name__ == '__main__':
    kl = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'Oyun')
    yap(oyun_dosyalari(kl), sys.argv[2] if len(sys.argv) > 2 else ROOT, sys.argv[3] if len(sys.argv) > 3 else 'v' + open(os.path.join(ROOT, 'VERSION')).read().strip())
