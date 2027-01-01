# 10 — ASSET LİSTESİ

Kullanıcı 2026-12-15: "artık eski assetleri kullanmayalım: yer için texture, hava, bulut… hepsini Blender ile yenile."
→ Oyundaki ESKİ görsel kaynakların HİÇBİRİ yeni dünyada kalmaz (`godot/assets/tex/*` zemin dokuları, gökyüzü / bulut
gölgelendiricisi, su, çimen kartları, yordamsal ağaçlar, yağmur / kar / sis efektleri, eski köy kurucularının kutu binaları).
Hepsinin yerine Blender'da üretilmiş karşılığı gelir. Onaylı Blender kütüphanesi (2026-12-15, 501 parça) yenidir ve KALIR.

Kod: `<grup>_<ad>`; durum: VAR (onaylı kütüphane) / YENİ.

## Z — ZEMİN (Blender'da el boyaması doku, döşenebilir 2K + ayrıntı haritası; hepsi YENİ)
Her biyom kendi zemin setine sahip (taban + 2 karışım + kenar geçişi):
- Ateş: orman toprağı + yaprak, kısa çimen, uzun çimen, yosunlu toprak, köy toprak yolu, köy taş döşeme (2 desen), nehir çakılı, tarla çamuru.
- Rüzgâr: ince kum (dalgalı), sert kum, kızıl kaya, çatlak kil, kumtaşı döşeme, tuz kabuğu.
- Toprak: granit, granit çakılı, dağ çimeni, taş merdiven yüzü, maden curufu.
- Yıldırım: açık gri kaya, çatlak kaya + yosun, cam kumu.
- Su: ıslak taş, bataklık çamuru, yosun, kumsal, siyah volkan kumu.
- Yağmur: ıslak beton, pas, su birikintili ızgara.
- Çimen: uzun ot tabanı, kurumuş çimen, yarık eğrelti zemini.
- Şelale / Sıcak Su: ıslak yosunlu kaya, traverten, sarı mineral, momiji yaprak örtüsü.
- Don / Demir: taze kar, sıkışmış kar, buz, tundra.
- Ortak: yol kenarı geçişi, ayak izi / tekerlek izi, su kenarı ıslaklık.

## G — GÖKYÜZÜ VE HAVA (hepsi YENİ)
- Gök kubbesi: anime boyaması gökyüzü katmanları (gündüz, sabah, akşam, gece, fırtına, sisli, karlı) — Blender'da boyanmış
  panorama + katmanlı bulut kartları değil, **hacimli bulut modelleri** (anime kümülüs, sirrüs bantları, fırtına bulutu, alçak bulut denizi).
- Güneş / ay diski, yıldız alanı, kuzey ışığı (Don).
- Yağmur (damla, sıçrama halkası, oluk akışı), kar (tane + yığın), sis (yatay kuşak hacmi), kum fırtınası, ısı titremesi,
  buhar, şelale serpintisi + gökkuşağı, yıldırım. Mevcut `atm_*` (Blender, onaylı) bunların taneleri; yeni sistemle bağlanır.

## S — SU (YENİ)
Nehir yüzeyi (akış yönlü), göl, deniz (dalga + köpük), şelale (3 boy, kendi modeli + akış), dere çağlayanı, kaynar havuz, buz, bataklık suyu.

## N — DOĞA (onaylı flora VAR; eksikler YENİ)
VAR: flora_* (39 tür × 3), tree_broadleaf/pine/sakura, bush, bamboo, grass_tuft, flowers, rock_set, stream_rocks.
YENİ: dev Konoha ağacı (ninja dallı, 3 boy), Ölüm Ormanı dev ağacı + dev kök, kahraman ağacı (Taki), dev mantar (Shikkotsu,
Myōboku), hurma, palmiye, söğüt, momiji (büyük), mangrov, ölü ağaç (Ame), rüzgârla eğilmiş kıyı çamı büyük, sazlık seti,
uzun ot alanı (gizlenme), pirinç tarlası bitkisi, nilüfer, sarmaşık sarkıntısı (duvar), yosun örtüsü (kaya üstü), çimen alanı
yeni (eski çimen kartları yerine Blender çimen tutamları + rüzgâr), kaya: dev granit kütle, kaya iğnesi (Kumo/Kiri/Iwa kendi
türü), yar duvarı modülleri (biyoma göre 4 tür), mağara ağzı (biyoma göre 6 tür).

## K — KÖY YAPILARI
VAR: konoha_* 25, suna_* 17, kiri_* 16, kumo_* 18, iwa_* 15, ame_* 16, küçük köy setleri, rural_* 30, sig_* 17.
YENİ: 02-08 dosyalarındaki "YENİ" satırlarının hepsi (her köyün listesi orada) + ortak:
- Merdiven ailesi (biyoma göre 5 malzeme: taş, ahşap, oyma kaya, metal, kumtaşı) × (düz, dönüşlü, sahanlıklı, yarık içi, spiral).
- Set / teras duvarı ailesi (taş örgü, kaya, ahşap kazık, kumtaşı, beton) × (düz, eğri, köşe, merdiven yuvalı).
- Köprü ailesi: taş kemer, ahşap kiriş, asma, demir kemer, kırmızı çelik, boru, kök.
- Sur ailesi: Konoha suru, Suna krater kenarı, Tetsu karlı sur.
- Ev ailesi genişletme: her köy 6 gövde × 3 çatı × eklentiler (bkz 00_GENEL §2.1).
- Sokak eşyası: köye göre tabela, fener, bank, çöp, posta kutusu, elektrik direği (yalnız Konoha/Kiri/Kumo), su tankı.

## I — İÇ MEKÂN
VAR: int_* 13, f_* mobilya ~40, npc_* el eşyası ~50.
YENİ: 09 dosyasındaki her mekânın oda kabuğu + köye özgü mobilya (Suna alçak minder masa, Kumo halter, Iwa taş yatak nişi,
Kiri deri koltuk, Ame metal ranza…).

## M — MAĞARA / EFSANE YOLU / SİMGE YER (hepsi YENİ)
18 mağara, 14 yol mekânı, 16 simge yer (01_HARITA §5-7).

## A — ATMOSFER TANELERİ
VAR: atm_* 16. YENİ: ateş böceği ışık halesi, kartal / martı / karga, balık (göl), geyik (Nara), kurbağa, kelebek türleri (biyoma göre).
