"""Blender'dan çıkan modellerin gömülü dokularını tek ortak klasöre indirir (2026-12-23).
Her .glb kendi ahşap / kiremit / taş dokusunun kopyasını taşıyordu: 4184 doku dosyası, 415 farklı görüntü; oyun her kopyayı
ayrı yüklediği için ekran kartında 2,5 GB doku duruyordu. Burada .glb içindeki görüntü çıkarılır, içeriği aynı olanlar
assets/world_bl/_doku/ altında TEK dosya olur, .glb o dosyaya bağlanır (glTF'in kendi dış görüntü yolu).
Her Blender çıkışından sonra koşulur; işlenmiş modele dokunmaz.
  python plan/blender/doku_ortak.py          -> yalnız sayar
  python plan/blender/doku_ortak.py yaz      -> yazar (sonra oyunun içe aktarması koşulmalı)
"""
import collections, hashlib, json, os, re, struct, sys
K = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')).replace('\\', '/')
KOK = K + '/godot/assets/world_bl'
ORT = KOK + '/_doku'
YAZ = 'yaz' in sys.argv[1:]


def oku(p):
    b = open(p, 'rb').read()
    m, v, _ = struct.unpack('<4sII', b[:12])
    assert m == b'glTF' and v == 2, p
    L, t = struct.unpack('<I4s', b[12:20])
    j = json.loads(b[20:20 + L])
    o = 20 + L
    bn = b''
    if o < len(b):
        L2, _ = struct.unpack('<I4s', b[o:o + 8])
        bn = b[o + 8:o + 8 + L2]
    return j, bn


def yaz(p, j, bn):
    s = json.dumps(j, ensure_ascii=False, separators=(',', ':')).encode('utf8')
    s += b' ' * (-len(s) % 4)
    bn += b'\0' * (-len(bn) % 4)
    g = 12 + 8 + len(s) + (8 + len(bn) if bn else 0)
    with open(p + '.yeni', 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, g) + struct.pack('<I4s', len(s), b'JSON') + s)
        if bn:
            f.write(struct.pack('<I4s', len(bn), b'BIN\0') + bn)
    os.replace(p + '.yeni', p)


def params(p):
    if not os.path.exists(p):
        return None
    t = open(p, encoding='utf8').read()
    return t[t.index('[params]'):].strip() if '[params]' in t else None


def sec(c):
    """En sık kullanılan ayar; ortak doku hep sıkıştırılmış ve uzak kademeli (bazı kopyalar 4 kat yer tutan ham haldeydi)"""
    t = c.most_common(1)[0][0]
    return t.replace('compress/mode=0', 'compress/mode=2').replace('mipmaps/generate=false', 'mipmaps/generate=true')


def ayikla(j, bn, sil):
    """sil: kaldırılacak bufferView numaraları; kalanları sıkıştırır ve bütün göndermeleri yeni numaraya çevirir"""
    yeni, bv, no = bytearray(), [], {}
    for i, v in enumerate(j['bufferViews']):
        if i in sil:
            continue
        assert v.get('buffer', 0) == 0
        d = bn[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        yeni += b'\0' * (-len(yeni) % 4)
        no[i] = len(bv)
        v = dict(v)
        v['byteOffset'] = len(yeni)
        yeni += d
        bv.append(v)

    def gez(x):
        if isinstance(x, dict):
            for k, y in x.items():
                if k == 'bufferView' and isinstance(y, int):
                    x[k] = no[y]
                else:
                    gez(y)
        elif isinstance(x, list):
            for y in x:
                gez(y)
    for k in list(j):
        if k != 'bufferViews':
            gez(j[k])
    j['bufferViews'] = bv
    if not bv:
        del j['bufferViews']
    j['buffers'] = [{'byteLength': len(yeni)}]
    return j, bytes(yeni)


def ana():
    ad_of, ayar, adlar = {}, collections.defaultdict(collections.Counter), {}
    if os.path.isdir(ORT):
        for f in os.listdir(ORT):
            if f.endswith('.png') or f.endswith('.jpg'):
                h = hashlib.md5(open(ORT + '/' + f, 'rb').read()).hexdigest()
                ad_of[h] = f
                adlar[f] = h
    veri, silinecek, say = {}, [], collections.Counter()
    G = []
    for d, _, F in os.walk(KOK):
        for f in sorted(F):
            if f.endswith('.glb'):
                G.append(os.path.join(d, f).replace('\\', '/'))
    for p in G:
        with open(p, 'rb') as h:
            h.read(12)
            L, _ = struct.unpack('<I4s', h.read(8))
            if b'"bufferView"' not in (bas := h.read(L)) or b'"images"' not in bas:
                continue
        j, bn = oku(p)
        sil = set()
        for i, im in enumerate(j.get('images', [])):
            if 'bufferView' not in im:
                continue
            v = j['bufferViews'][im['bufferView']]
            d = bn[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
            h = hashlib.md5(d).hexdigest()
            uz = '.jpg' if im.get('mimeType') == 'image/jpeg' else '.png'
            nm = re.sub(r'[^A-Za-z0-9_\-]', '_', im.get('name') or 'goruntu')
            if h not in ad_of:
                a = 'o_' + nm + uz
                if a.lower() in {x.lower() for x in adlar}:
                    a = 'o_' + nm + '_' + h[:6] + uz
                ad_of[h] = a
                adlar[a] = h
                veri[h] = d
            eski = p[:-4] + '_' + (im.get('name') or '') + uz
            if os.path.exists(eski):
                silinecek.append(eski)
                q = params(eski + '.import')
                if q:
                    ayar[h][q] += 1
            else:
                say['çıkarılmış dosyası bulunamayan'] += 1
            sil.add(im['bufferView'])
            rel = os.path.relpath(ORT + '/' + ad_of[h], os.path.dirname(p)).replace('\\', '/')
            j['images'][i] = {'uri': rel, 'name': ad_of[h][:-4]}
            say['bağlanan'] += 1
        if sil:
            say['model'] += 1
            if YAZ:
                yaz(p, *ayikla(j, bn, sil))
    say['ortak doku'] = len(ad_of)
    say['farklı içe aktarma ayarı olan'] = sum(len(c) > 1 for c in ayar.values())
    say['ayarı bilinmeyen'] = sum(h not in ayar for h in veri)
    say['silinecek eski kopya'] = len(set(silinecek))
    print(dict(say), 'ortak MB', sum(map(len, veri.values())) // 2 ** 20)
    for h, c in ayar.items():
        if len(c) > 1:
            print('  AYAR FARKI', ad_of[h], [(n, len(x)) for x, n in c.items()])
    if not YAZ:
        return
    os.makedirs(ORT, exist_ok=True)
    for h, d in veri.items():
        y = ORT + '/' + ad_of[h]
        open(y, 'wb').write(d)
        if h in ayar:
            open(y + '.import', 'w', encoding='utf8', newline='\n').write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\n' + sec(ayar[h]) + '\n')
    for e in set(silinecek):
        os.remove(e)
        if os.path.exists(e + '.import'):
            os.remove(e + '.import')
    print('YAZILDI')


ana()
