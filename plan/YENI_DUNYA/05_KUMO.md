# 05 — KUMOGAKURE (Yıldırım Ülkesi)

Kaynak: `_tmp/plan_ref/kumo.jpg`, köyler/Kumogakure, Narutopedia.
Anime özü: bulutların üstünde sivri kaya iğneleri; iğnelerin tepelerine ve yamaçlarına kurulmuş silindir/kubbe yapılar;
Raikage binası dev mavi şişkin kule (雷), tepesinde ağaçlık; iğneler arası kırmızı köprüler ve kablolar; altta bulut denizi.

## 1. Yer şekli
- Yarımadada 20 kaya iğnesi kümesi (taban 60-120 m çap, yükseklik 150-320 m), aralarında derin vadiler; vadi 120 m'de
  bulutla dolu (bulut denizi = görsel taban; altında vadi tabanı ormanı ve dere).
- En büyük iğne (Raikage iğnesi) 320 m; tepesi yassı. İğnelerin yamaçlarında doğal çıkıntı rafları (erozyon) → yerleşim rafları.
- Tek "kara" bağlantısı: güneyden gelen sırt (vadiye yükselen dar boyun) → ana kapı.

## 2. Katlar
| Kat | Yükseklik | Yer şekli | Neden | İçerik |
|---|---|---|---|---|
| K0 Vadi tabanı | 40-80 m | bulutun altındaki dere vadisi | su, tarım | çiftlik terasları, değirmen, şelale arkası mağara, alt asansör istasyonu |
| K1 Kapı boynu | 130-150 m | güney sırtı | tek kara girişi | kumo_gate, nöbetçiler, kervan avlusu, pazar |
| K2 Raf mahalleleri | 160-230 m | iğne yamacındaki doğal raflar | güneşli, bulutun üstünde | silindir evler (kumo_house_cyl), oyma merdivenler, akademi, hastane |
| K3 İğne tepeleri | 240-290 m | küçük iğnelerin tepeleri | manzara, gözetleme | tepe platformları (needle_top_platform), kartal tüneği, antrenman |
| K4 Raikage iğnesi | 300-320 m | en yüksek iğne | yönetim | Raikage binası + tepe bahçesi, yönetim köprüleri |

## 3. Geçişler
- İğne içi spiral oyma merdiven (kumo_carved_stair_spiral_full) her yerleşik iğnede.
- İğneler arası: kırmızı çelik köprüler (ana), asma köprüler (kumo_rope_bridge, ikincil), kablo + kafes asansör (vadiden K2'ye).
- Raflar arası iğne yüzünde dış merdivenler (korkuluklu).

## 4. Mahalleler
1. Kapı boynu pazarı, 2. Akademi iğnesi, 3. Hastane iğnesi, 4. Konut iğneleri (3 iğne, her biri farklı aile: eski ahşap,
silindir beton, kubbe), 5. Yıldırım antrenman iğnesi (metal çubuklar), 6. Raikage iğnesi, 7. Vadi çiftlikleri.

## 5. Yapılar
VAR: raikage_tower, academy, hospital, house_cyl_a-d, gate, crag_needle_a-c, carved_stair_spiral(+full), eagle_perch,
lightning_training_ground, market_stall, needle_top_platform, rope_bridge.
**YENİ**: kırmızı çelik köprü (3 uzunluk), kafes asansör + makara kulesi, iğne yüzü dış merdiven, raf kenarı korkuluk seti,
kubbe ev, eski ahşap ev (vadi), değirmen, şelale, bulut denizi (yumuşak bulut katmanı, ayrı asset/shader), dev kaya
iğnesi büyük (yerleşim raflı, 300 m), Raikage tepe bahçesi.

## 6. Peyzaj
İğne yamaçlarında yamaca tutunmuş çamlar, raflarda çalı; vadide yoğun orman; çıplak kaya baskın (gri-bej).

## 7. Atmosfer
Bulut denizi yavaş akar, iğnelerin arasından bulut parçaları geçer; uzakta yıldırımlı fırtına; rüzgâr sesi, kartallar.

## 8. İç mekânlar
Raikage ofisi (yuvarlak, cam bant pencere, halter aletleri — ref), hastane, akademi, silindir ev içi (yuvarlak oda), asansör
kafesi, antrenman salonu.
