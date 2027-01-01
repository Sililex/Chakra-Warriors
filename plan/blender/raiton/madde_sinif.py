"""Parça sınıfı (kaynakta, paketleme adımı): paletin öz rengi beyaza yakınsa enerji ('ark'), değilse katı parça ('kati': taş, kesek, bulut).
kit.py bitir() aynı kuralı yazar; bu betik eski paketteki json'u aynı kurala getirir. Kullanım: python madde_sinif.py dosya.json ..."""
import json, sys
def sinif(renk):
    h = renk[0]; r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)); return 'ark' if .3 * r + .59 * g + .11 * b > .86 else 'kati'
for f in sys.argv[1:]:
    v = json.load(open(f, encoding='utf8'))
    for kid, ps in v.items():
        for ad, p in ps.items():
            if isinstance(p, dict) and 'renk' in p: p['madde'] = sinif(p['renk'])
    json.dump(v, open(f, 'w', encoding='utf8'), indent=1, ensure_ascii=False); print(f, 'tamam')
