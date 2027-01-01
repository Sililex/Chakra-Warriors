"""Köy halkının köye özel işleri (2026-12-27): hangi sokak parçasının başında hangi hareket yapılır. sokak.py yazarken buradan alır;
tek başına: python plan/halk_is.py -> var olan sehir/<köy>.json "usta" satırlarını parçasından bulup günceller (yerler değişmez).
Hareket adları: godot/scripts/world/kalabalik.gd IS_HAR; aletin modele girmesi için plan/blender/kalabalik/isler.json'da da olmalı."""
import json, math, os, sys, collections
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'godot', 'data', 'world', 'sehir') + os.sep
IS = {
    'konoha': {'levha': ['yaz'], 'tz_dango': ['yelpaze']},
    'suna': {'yuk': ['kukla'], 'tandir': ['yelpaze'], 'hali': ['yika'], 'tz_ocak': ['pisir']},
    'kiri': {'kayik_onarim': ['testere'], 'su_teknesi': ['yika'], 'ortulu_yuk': ['kurek']},
    'kumo': {'alet': ['agirlik'], 'saksilik': ['kazma'], 'ucurtma_yap': ['onar']},
    'iwa': {'tas_yigin': ['kazma'], 'kuyu': ['ip']},
    'ame': {'am_boru_onarim': ['anahtar'], 'am_kazan': ['anahtar'], 'am_yuk': ['kurek'], 'am_semsiye_kurut': ['yika']},
    'yu': {'sicak_havuz': ['kurek'], 'tz_yumurta': ['yelpaze'], 'yukata_kurut': ['yika']},
    'nami': {'kayik_yapim': ['testere', 'cekic'], 'ag_sehpa': ['ip'], 'sepetler': ['yika']},
    'taki': {'su_yolu': ['kurek'], 'halat': ['ip'], 'kano': ['testere'], 'su_carki': ['ip']},
    'kusa': {'cay_kurut': ['savur'], 'sepetler': ['savur'], 'kovan': ['yelpaze'], 'kutuk': ['kazma']},
    'oto': {'buyuk_davul': ['davul'], 'davulcu': ['davul'], 'bank': ['cal', 'otur']},
    'shimo': {'ates_varil': ['isin', 'isin'], 'kizak': ['kurek'], 'post_sehpa': ['yika']},
    'tani': {'comlekci': ['yika'], 'yuk_cikrik': ['ip'], 'elek': ['savur', 'supur']},
    'tetsu': {'mangal': ['isin', 'isin'], 'komur': ['kurek'], 'talim': ['kata'], 'orskilic': ['cekic', 'yika']},
    'uzushio': {'kuyu': ['ip'], 'tz_hurda': ['sat'], 'kamp': ['otur', 'isin']},
}


def is_adi(koy, parca, sira, eski):
    l = IS.get(koy, {}).get(parca, [])
    return l[sira] if sira < len(l) else eski


if __name__ == '__main__':
    O = json.load(open(S + 'sokak_olcu.json', encoding='utf8'))
    for koy in IS:
        f = S + koy + '.json'; d = json.load(open(f, encoding='utf8')); so = d['sokak']; H = collections.defaultdict(list); say = collections.Counter()
        for u in so['usta']: H[round(u[0]), round(u[1])].append(u)
        for e in so['esya']:
            p = e[0].split('_', 2)[2]
            if p not in IS[koy]: continue
            for i, (lx, on, bk, ad) in enumerate(O[e[0]].get('is', [])):
                c, s = math.cos(e[3]), math.sin(e[3]); x, z = e[1] + lx * c + on * s, e[2] - lx * s + on * c; b = None
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        for u in H[round(x) + dx, round(z) + dz]:
                            if math.hypot(u[0] - x, u[1] - z) < .06: b = u
                if b is None: say['YOK ' + p] += 1; continue
                b[3] = is_adi(koy, p, i, ad); say[b[3]] += 1
        json.dump(d, open(f, 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False); print(koy, dict(say))
