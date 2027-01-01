"""python liste.py : _tarama.txt -> LISTE.md (sıra, durum, yeni özgün ad önerisi)"""
import os
D = 'D:/Naruto 3D Game/_tmp/futon_yeni/'; S = {}
for l in open(D + '_tarama.txt', encoding='utf8'):
    a = [x.strip() for x in l.rstrip('\n').split('|')]
    if len(a) >= 7: S[a[0]] = a
B = [('fuuton_shinkuu', 'Fūton: Kaza Tsubute', 'körük nefesi, dört yırtık kenarlı iğ mermi', '.25 / .80'), ('fuuton_daitoppa', 'Fūton: Kushi Arashi', 'yere sürtünen, başı öne devrilen tarak dişi cephe', '.35 / .80'), ('futon_toppa', 'Fūton: Yaburi Kaze', 'küt basınç duvarı, ardında üç ana akım ve ince hız çizgileri; yerde tek parça yırtık', '.38 / .50'),
     ('futon_reppusho', 'Fūton: Kasane Uchi', 'çırpıştan çıkan kat kat basınç dilimleri', '.25 / .35'), ('futon_kazekiri_no_jutsu', 'Fūton: Hitosuji', 'tek uzun ince yatay kesik', '.18 / .35'), ('futon_renkudan', 'Fūton: Musubidama', 'düğüm olmuş hava, çarpınca üç kırbaca çözülür', '.45 / .95'),
     ('futon_uzu', 'Fūton: Nejikaze', 'yükselen burgu, tepede durur, tersine dönüp çakılır', '.20 / 1.20'), ('kazanami', 'Fūton: Kawara Nami', 'üst üste binen kısa sırtlardan üç halka', '.25 / .90'), ('fujinheki', 'Fūton: Ajiro Kabe', 'hasır gibi örülü, dönen şerit duvar', '.25 / .60'),
     ('kamaitachi_no_jutsu', 'Fūton: Hasami Kaze', 'elde yarık yaprak yelpaze, koridor boyunca kapanan makas ağızları', '.35 / .65'), ('juha_sho', 'Fūton: Zenmai Shō', 'belde kurulan yassı yay, üç ters yönlü boşalma', '.30 / 1.25'),
     ('futon_hanachiri_mai', 'Fūton: Ha no Mure', 'beyaz-mavi akımın sürüklediği, sürü gibi yatan yeşil yapraklar', '.30 / .95'), ('futon_fujin_no_jutsu', 'Fūton: Kasane Byōbu', 'kat kat dönen beyaz-buz mavisi hava tabakaları', '.32 / .85')]
SIRA = 'fusajin_no_jutsu kazahana_fujin_ya kaze_gaeshi futon_atsugai wind_release_air_bullets futon_senpuken ressenpu futon_fuhakujun futon_gofu_boheki gufu_boha daikamaitachi_no_jutsu kyodai_sensu'.split()
def tanidik(k): return 'rasen' in k or 'shinku' in k or k in ('daikamaitachi_no_jutsu', 'kyodai_sensu', 'fuma_kaze_guruma', 'uchihagaeshi', 'sarutobi_hien', 'bashosen_kaze_no_maki', 'kuchiyose_kirikiri_mai', 'futon_mugen_sajin_daitoppa', 'biju_rasengan')
bt = [b[0] for b in B]; kar = [k for k, a in S.items() if a[2]]; kal = [k for k in S if k not in bt and k not in kar]; rt = lambda k: 'ECDBAS'.find((S[k][4].split() + ['', ''])[1][:1]); kal.sort(key=lambda k: (SIRA.index(k) if k in SIRA else 99, rt(k)))
o = ['# Rüzgâr teknikleri listesi', '', 'Toplam %d: %d önizlemesi biten, %d sırada, %d karma doğa (sonraya). Hiçbiri oyunda denenmedi.' % (len(S), len(B), len(kal), len(kar)), '', '## Biten (Blender önizlemesi)', '', '| # | id | şimdiki ad | önerilen özgün ad | yeni fikir | hazırlık / toparlanma sn | biçim, rütbe, kademe |', '|---|---|---|---|---|---|---|']
for i, (k, ad, f, z) in enumerate(B): o.append('| %d | %s | %s | %s | %s | %s | %s |' % (i + 1, k, S[k][1], ad, f, z, S[k][4]))
def tab(b, L):
    o.extend(['', '## ' + b, '', '| # | id | ad | biçim, rütbe, kademe | açıklama | şimdi çizen | not |', '|---|---|---|---|---|---|---|'])
    for i, k in enumerate(L): a = S[k]; o.append('| %d | %s | %s | %s | %s | %s | %s |' % (i + 1, k, a[1], a[4], a[5], a[6] if len(a) > 6 else '', ('doğalar: ' + a[2] + '. ' if a[2] else '') + ('Bilinen bir karakterin imzası: yeni biçim, yeni sahneleme ve yeni ad ister' if tanidik(k) else '')))
tab('Sırada (önce sık ve küçük olanlar, sonra büyükler)', kal); tab('Karma doğalar (sonraya)', kar); open(D + 'LISTE.md', 'w', encoding='utf8').write('\n'.join(o) + '\n'); print(len(S), len(kal), len(kar))
