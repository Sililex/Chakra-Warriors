# plan/parsel.py icinden calistirilir: is parcalarinin dilimlerini birlestirir (model numaralari ortak siraya cevrilir), kare_XX.bin + parsel.json + yerler yazar, kaba haritaya isler
pl = lambda a: (a & 255).astype('u1').tobytes() + (a >> 8).astype('u1').tobytes(); AD = {}; TUM = []
for i in range(NIS):
    d = pickle.load(open(DUR[:-4] + f'_{i}.pkl', 'rb')); ters = np.array([AD.setdefault(k, len(AD)) for k in d['AD']] or [0], np.uint16); TUM += [(j, p, ters) for j, p in zip(d['J'], d['P'])]
TUM.sort(key=lambda e: (e[0]['k'][0], e[0]['k'][1])); J = []; DS = {}
for f in os.listdir(OUT):
    if f.startswith('kare_') or f in ('yukseklik.bin', 'maske.bin', 'yer.bin'): os.remove(OUT + f)
HG, BIO = H.astype('<f4').copy(), np.asarray(Image.open(HAMY + 'yol_biome.png').convert('RGBA')).copy(); tn = 0
for j, (g, E, kba), ters in TUM:
    E[0] = ters[E[0]]; ham_ = g + b''.join(pl(e) for e in E[:6]) + E[6].tobytes(); z_ = zlib.compress(ham_, 7); f = j['k'][0] // 3
    if f not in DS: DS[f] = [open(OUT + f'kare_{f:02d}.bin', 'wb'), 0]
    j.update(f=f, o=DS[f][1], l=len(z_), n=len(ham_)); DS[f][0].write(z_); DS[f][1] += len(z_); J.append(j); tn += j['buyuk'] + j['kucuk']
    a, b = j['k']; r0, c0 = b * 35, a * 35; k = (slice(r0, min(r0 + 35, HH)), slice(c0, min(c0 + 35, HW))); m = np.isfinite(kba)[:k[0].stop - r0, :k[1].stop - c0]; HG[k] = np.where(m, np.nan_to_num(kba)[:m.shape[0], :m.shape[1]], HG[k]); BIO[k][..., 3][m] = 0
for f in DS.values(): f[0].close()
HG.tofile(W + 'height.bin'); Image.fromarray(BIO, 'RGBA').save(W + 'biome.png')
json.dump(dict(x0=X0, z0=Z0, boyut=B, res=RES, n=N, gw=GW, gh=GH, ad=list(AD), kare=J, ulke=CO, koru=[list(k) for k in KV] + [[-500., 3900., 1200.]] + [[x, -y, r] for x, y, r in OZEL], koy=[list(k) for k in KV], doga={k: dict(agac=c['agac'], tepe=c['tepe'], kenar=c['kenar'], ot=[OT[c['ot'][0]], OT[c['ot'][1]]], es=c['es'], ara=c['ara']) for k, c in U.items()}), open(OUT + 'parsel.json', 'w'), separators=(',', ':'))
json.dump(POI, open(OUT + 'yerler.json', 'w', encoding='utf8'), ensure_ascii=False); json.dump([p for p in POI if p['t'] in OYUN + ('hamlet',)], open(W + 'pois.json', 'w', encoding='utf8'), ensure_ascii=False)
_w = json.load(open(W + 'world.json', encoding='utf8')); _w['landmarks'] = [l for l in _w['landmarks'] if not l.get('par') or l.get('sabit')] + LMK; json.dump(_w, open(W + 'world.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('OZEL YER', [(l['id'], l['x'], l['y']) for l in LMK])
print('PARSEL_OK', len(J), 'esya', tn, 'model', len(AD), 'yer', len(POI), 'MB %.0f' % (sum(f[1] for f in DS.values()) / 1e6)); print('olcusuz model', [m for m in AD if m not in OLC and not m.startswith('kumo_')])

import runpy; runpy.run_path('D:/Naruto 3D Game/plan/dere_oy.py')
