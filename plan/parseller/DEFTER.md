# Parsel tasarım defteri
Yeni parsel tasarlanmadan önce okunur. Ana fikir, yerleşim ve öne çıkan modeller eskilerden farklı olmalı.

| No | Yer (dünya x, z) | Ana fikir | Yerleşim | Öne çıkan modeller | Durum |
|---|---|---|---|---|---|
| 0 | Konoha kapısı önü (vadi) | Köye açılan çiftlikli vadi | Dere boyu yol, taş köprü, değirmen, çeltik | konoha vadi takımı | Oyunda, ölçü bu |
| 1 | Ateş; -1180..240, 2140..3330 | Dev Ağaç Geçidi: köklerin altından geçen yol | Güneyde kayalık şelale → dere → adalı göl; batıda gözcü tepesi; doğuda Takım 7 talim alanı; kavşakta çayevi | water_fall_l, tree_deathforest_giant, bridge_root, konoha_lookout | Oyunda açıldı; boyalı zemin ve çamur kıyı tamam; şelale havuza oturdu, yanları kayalık, fenerler yanıyor. Eksik: serpinti hâlâ görünmüyor, sabah sisi, çayevi gece karanlık ve tepede kalmış, şelale sesi dinlenmedi |
| 2 | Rüzgâr; -17420..-15800, 10880..12180 | Rüzgâr Kanyonu: Suna'ya kızıl kanyondan giriş | Yol boyunca 660 m kanyon, üstünde nöbet kuleleri + asma köprü; yan yarıktan gizli sarnıç; yol ayrımında han, karakol, gölgelikli pazar; batıda kumun yuttuğu eski karakol | cliff_canyon_red, s2_gozcu, bridge_rope_suspension, s2_*_yikik | Oyunda bakıldı. Eksik: pazar dağınık, gece loş, gömülü karakolun önündeki kaya, varışta yükleme takılması (2 FPS), köprü / merdiven / yarık yürünerek denenmedi |
| 3 | Su; 29620..31090, 6200..7440 | Sis Haliçi: Kiri'nin limanı | Köyden limana su üstünde zikzak fenerli tahta yol; sudan yükselen kaya iğneleri; mezarlık adası, köşk, tapınak kayası; liman adası + deniz feneri; yere yakın sis | rock_needle_karst, nm_iskele, kiri_* liman takımı, mangrove | Oyunda bakıldı (gündüz, şafak, gün batımı, gece); yürüyerek denenmedi |
| 4 | Ateş; 1110..2430, 90..1400 | Saklı Orman: dev ağaçların arasında saklı köy | Su aşınmasıyla çıkan sırtlar; üç kol dereye, dere nehre iner; katmanlı sık orman; tek odak devrilen dev ağaç; süslü eşya yok | tree_konoha_giant, flora_mese, log_fallen_giant | Oyunda bakıldı; taban sade, FPS 42-54, yürünmedi |
| 5 | Demir kıyısı; 10380..11120, -27000..-26270 | Samuray Köprüsü: sarı yarların arasındaki boğazı kapatan taş köprü | Köprü 62 m yükseklikte; kapı ucu sahanlığa, ikinci patika boğazın dibine iner; dipte dere ve koni kayalar; yar tepesinden sarkan kökler | sk_govde(_y), sk_kule, sk_kapi, sk_yar_a/b, sk_sivri_a/b/c, sk_kok | Oyuna yazıldı; fotoğraf ve yürüme sırada |
| 6 | Nehir (batı ucu, Rüzgâr sınırı); -11944..-10548, 13096..14466 | Beş Mühür Kanyonu: Akatsuki sığınağı | Ovadan yükselen ormanlı kaya yayla; nehir onu dik, bloklu haki duvarlarla yarar; kuzeybatı duvarı oyuğunda 禁 mühürlü kaya + torii (oyun koyar); nehir baş duvarın dibinden kaynar; kıyıda devrik çit, kubbe kayalar; karşı yaylada kovalamaca orman vadisi (devrik dev kütükler) | bm_duvar_a/b/y, bm_kapi, bm_kaya_kirik, bm_cit(_y), bm_tumsek_a/b, log_fallen_giant, flora_giant_forest | Oyuna yazılıyor; fotoğraf sırada |
| 7 | Ateş Ülkesi güneyi; merkez -2000, 12750, r 470 | Ölü Ağaç Ormanı (Kakuzu dövüşü) | Kuru otlu düzlükte binlerce ölü kütük ve sütun, ortada açıklık; sürekli pus. Blender oo_* |
| 8 | Ateş Ülkesi doğusu; merkez 6300, 5300, r 470 | Myōboku Dağı | Dağ halkasıyla çevrili çanak, GD'da geçit; testi evler, yaprak çatılar, karst kuleleri, dua eden kurbağa heykelleri, yağ çeşmesi (kurbağa bilgesi). Blender mb_* |
| 9 | Ateş Ülkesi güneyi; merkez 2500, 9250, r 460 | Uchiha sığınağı (Itachi–Sasuke) | Altı kat basamaklı dağ, tepede taht salonlu yapı, iki kancalı kule, KB'da yanmış şerit. Blender uc_* |
| 10 | Ada Kaplumbağa (kare 53,22) | Kaplumbağa Ada'nın BÜTÜNÜ | 2026-12-23 baştan: yüzen dev kaplumbağa (plan/ada_kabuk.py ortak biçim, plan/blender/ozel2/ada_govde.py → ada_doku.py → ada.py), kabuk plakalarında teras koruluklar, iskele + han + kamp, tepede şelale ve sunak. Önceki sürüm kaplumbağanın kendisini siliyordu |
| 11 | Taki–Oto arası kuzey; merkez -2500, -14800, r 520 | Dağlar Mezarlığı | Sık ormanlı çukur vadi, her yerden yükselen dev kaburgalar, sarmaşıklı kafesler, yarı gömülü kafatasları, kuzeyde sivri dağ, eteğinde maden ağzı. Blender dm_* |
| 12 | Ateş Ülkesi batısı; çukur -5500, -2000 | Ryūchi Mağarası | Ormanda gizli kireçtaşı çukur, sulak taban; kuzey duvarda sarmaşıklı pembe tuğla cephe, büyük kemerden mağara salonu (ak yılan bilgesi). Blender ry_* |
| 13 | Dalga Ülkesi GD kıyısı; 1760, 21568 | Crashing Waves Coast | Çayırlı yayla → tabakalı pembe-mor yarlar → dalgaların vurduğu seki → deniz sütunları; her kayada köpük patlar. Blender cw_* |
| 14 | Konoha'nın batısı; -2235..-1050, -330..1700 | Ölüm Ormanı'nın eteği: köyden uzaklaştıkça ağaçlar büyür, ışık azalır | Çitin dört yanında dev ağaç kuşağı; kuzeyde Nara'nın açık geyik korusu; dere → sazlı gölet; 44 numaralı kapının önünde toplanma düzlüğü (nöbetçi kulübesi, ilan panosu), gözetmen kampı, gözcü kulesi; sur dibi patikası | tree_deathforest_giant, flora_giant_forest_a, flora_mese, konoha_bridge_wood | Oyunda bakıldı, FPS 58-60 |
| 15 | Suna'nın güneyi; -19540..-18160, 14530..15810 | Ölüm Çölü: Suna'nın Chūnin sınavı bölgesi (44 numaralı ormanın çöl karşılığı) | Kum surla çevrili, 8 kapılı oval; ortada kule; mor kaktüs tarlaları, kum girdabı krateri, bataklık kum, yarısı gömülü eski şehir, tek vaha, kaya kümeleri; sur dışında devriye yolu | sn_kule, sn_sur, sn_kapi, sn_kaktus_a/b/c | Taslak hazır, oyunda bakılacak |
| 16 | Kiri'nin güneydoğusu; 32390..33710, 7940..9200 | Ölüm Bataklığı: sisli gölde adalar | 21 ada, aralarında tahta yol, kıyıda kazık çit; ortada fener kulesi; mangrov, hiç kalkmayan sis; kapı kuzeybatıda | kis_kule, kis_kazik, kis_yol, kis_kapi | Taslak hazır, oyunda bakılacak |
| 17 | Kumo'nun doğusu; 23800..25080, -18460..-17220 | Ölüm Uçurumları: bulut denizinden çıkan sütunlar | 45 kaya sütunu, 17 asma köprü, dipte göl, sütunların belinde bulut denizi; kapı batıda | kus_kule, kus_kapi, kus_sahin | Taslak hazır, oyunda bakılacak |
| 18 | Iwa'nın kuzeyi; -13020..-11620, -20140..-18920 | Ölüm Kanyonu: labirent | Hücre hücre kanyon koridorları, ortada kuleli çukur meydan, platolar arasında ahşap geçit ve asma köprü, iğne kayalar; tek kapı güneyde | iws_kule, iws_kapi, iw_kopru | Taslak hazır, oyunda bakılacak |
| 19 | Yağmur köyünün çevresi | Göl ve rıhtım: üç set yolu | Köyü çevreleyen rıhtım halkası, üç taş set yolu ve köprü açıklıkları, çamur adacıkları, kazıklı kulübeler, su depoları, sazlık, sis; dış kuleler kıyı çizgisinden çekildi | ame_canal_edge, ame_lamp, tt_kopru, ame_shanty | üretildi 2026-12-23, oyun görüntüsü bekliyor |

Parsel 1'de kullanıldığı için başka yerde ana fikir olamaz: kayalık ortasında şelale + adalı göl, kök kemerli yol, üç kütüklü talim alanı.
Parsel 2'den sonra: duvarları yola paralel kanyon + üstünde asma köprü, yarıktan gizli sarnıç, gömülü karakol tekrar edilmez.
Parsel 3'ten sonra: su üstünde tahta yol + sudan çıkan iğneler + liman adası tekrar edilmez.
Parsel 4'ten sonra: arazi `plan/asinma.py` ile (dalga formülü değil); önce çıplak arazi + orman göz hizasından iyi durmalı, eşya yalnız sebebi varsa; her bölgenin hissi tek cümleyle yazılır.

Parsel 6'dan sonra: nehri ikiye yaran dik bloklu kanyon + duvar oyuğunda mühürlü kapı tekrar edilmez; elle parselin içindeki nehir parselin kendi DERE kaydıyla gelir (parsel.py onu siler).

Parsel 7-13'ten sonra: ölü sütun ormanı, dağ halkalı kurbağa çanağı, basamaklı dağ + taht yapısı, kemik ormanı, tuğla cepheli kireçtaşı çukur ve sütunlu dalga kıyısı tekrar edilmez.

Parsel 14'ten sonra: çitli karanlık orman + çevresinde büyüyen dev ağaç kuşağı ve aydınlık geyik korusu tekrar edilmez.

Parsel 15-18'den sonra: surlu oval çöl, adalı sis gölü, sütunlu bulut denizi ve hücreli kanyon labirenti tekrar edilmez. Dördü de sınav bölgesi: merkez, giriş ve kamp noktaları parselin SINAV sözlüğünden oyuna gider.

Parsel 19-21'den sonra: ortasında şehir duran geniş yağmur gölü (19), sur dibinde tek ulu meşeli çayır + çeltik + ırmak üstü taş köprülü doğu yolu (20) ve kaya tepesinde rüzgârla bodurlaşmış çamlık + küçük tapınak (21) tekrar edilmez. 20 ve 21 aynı dosyada: p20_konoha_dogu.py. Yazdıktan sonra parsel_man_kenar.py koşulur (vadi sınırındaki kahverengi şerit).

Taki'nin 11 şelalesi (2026-12-23): her biri kendi yamacının kesitinden, farklı genişlik ve kolda. Sıra: sehir_taki.py ... koy_taban.py -> taki_selale.py -> plan/blender/taki_selale.py -> doku_ortak.py yaz -> içe aktarma.

Parsel 20 (2026-12-29, oyuncu isteği): orman artık surun 10-15 m dibine kadar iner; yol, çeltik, çiftlik ve ırmak kıyısı açık kalır.
