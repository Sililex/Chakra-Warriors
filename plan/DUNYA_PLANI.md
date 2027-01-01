# CHAKRA WARRIORS — DÜNYA PLANI (Blender'dan sıfırdan, çok katmanlı)

> Bu belge **uygulayacak Claude için** yazıldı. Planlama kararları burada verildi; sen **uygularsın**.
> Kafandan yer seçme, kafandan bina tarif etme: her şeyin yeri (köy yerel koordinatı), katmanı (yükseklik), görünüşü
> (3B tarifi) ve oyuna giriş yolu aşağıda yazılı. Yazmayan bir şey gerekirse §0.7'deki kurala göre karar ver ve belgeye ekle.
>
> Kullanıcının isteği (2026-12-14): "tüm şehirlerin planlaması, animeye göre önemli yerler + doğal ve güzel hayal gücü yerleri,
> tek katman değil çok katmanlı (yukarıdaki binaya merdivenle çıkılır, animedeki gibi), assetlerin nereye konacağı ve neye
> benzeyeceği, eksik assetler 3B yapılıp oyuna eklenecek, bölgeler birbirinden farklı, anime atmosferi, ormanlar dahil TÜM
> harita" + **"blenderdan sıfırdan yap"**.

---

## 0. ÖNCE BUNLARI OKU (her oturumda)

### 0.1 Çalışma sırası (değişmez)
1. Bir **bölge paketi** seç (§12 sırası). Tek tek: bir paket bitmeden ötekine geçme.
2. O paketin **kaynaklarına bak** (§0.5): anime karesi / wiki görseli / `köyler/` / `_tmp/kref/`. Kaynak yoksa indir
   (naruto.fandom api.php, YouTube derleme + ffmpeg kare). Kaynakla yan yana koymadan model yapma.
3. **Blender'da Python betiğiyle** (bpy) sıfırdan modelle: `_tmp/world_bl/<paket>/<asset>.py` → `.blend` + `.glb`.
   Hazır model / hazır doku / mağaza paketi YOK. Her şey betikten üretilir, betik dosyada kalır (yeniden üretilebilir).
4. Her asset için **önizleme sayfası** (4 açı + yakın çekim, 1600 px) ve hareketli parçası varsa **60 FPS video**:
   `Ekran görüntüleri/<tarih>/<paket>_<asset>.png|mp4`. **Kullanıcı onaylamadan oyuna koyma** (KURAL: blender-same-rules).
5. Onaydan sonra oyuna al (§0.4), mevcut köy kurucusunda **eski parçayı değiştir** (paralel sistem kurma, §0.6).
6. Oyunda doğrula: 2560x1380, `_tmp/hd.py`, köy testinde **BAKE_ANY kullanma** (eski köyü görürsün). 8 uzak + 4 yakın açı,
   yürüyerek merdivenden çık, çatıya zıpla, duvara çarp, FPS ölç (yalnız FPS yaz). Görüntüleri `Ekran görüntüleri/`ne koy.
7. Belgenin o bölümüne **"YAPILDI (tarih, sürüm)"** yaz, açık kalanları altına not et.

### 0.2 Mutlak kurallar (CLAUDE.md + hafızadan; ihlal = iş baştan)
- **Görünmez duvar yok, ulaşılabilir her yapı katı.** Çarpışma görselin kendi şeklinden: Blender'da her asset için
  `<ad>_col` düşük çokgenli kopya (kutu/dışbükey parçalar, merdivende rampa değil basamak eğimine oturan eğik düzlem) üret;
  Godot'ta `StaticBody3D` + `ConvexPolygonShape3D`/`ConcavePolygonShape3D`. Süs (uzak siluet, sarmaşık, kumaş) `collide=false`.
- **Tırmanma / parkur:** oyun Shinobi Striker parkuru: duvar koşusu, çatıdan çatıya sıçrama. Çatılar yürünebilir eğimde
  (≤ 35°) ya da düz teras; çatı mahyası çarpışmada tek parça (karakter takılmasın).
- **Storm cel görünüşü:** düz renk bölgeleri + 2-3 ton gölge + koyu dış hat. Fotogerçekçi doku yok. Renk köşe rengiyle
  (COLOR_0) ya da küçük paletten (256 px şerit) gelir; oyunun `toon.gdshader`ı ile çizilir (§0.4).
- **VRAM 4 GB (arkadaşın kartı):** asset başına doku ≤ 512 px, paket başına ≤ 2 adet 1024 px atlas. Doku yerine köşe rengi tercih.
- **Takılma yok:** her köy önbelleğe pişiriliyor (`village_bake`). Yeni glb'ler `MultiMesh` ile tekrar eden parça olarak
  çizilir (fener, çatı kiremidi değil — tüm çatı tek mesh). Tek bina ≤ 12k üçgen, LOD1 ≤ 3k, LOD2 (siluet) ≤ 600.
- **Kanon karakter yok:** Hokage yüzleri, Vadi heykelleri vb. oyunda zaten nasılsa öyle kalır; yeni kanon kişi heykeli ekleme.
- **Duman yok, 2B kart yok, geometrik kabuk yok** (atmosfer bölümündeki sis / yağmur / kar dışındaki efektlerde).
- **İsimler Japonca romaji** (bina, mekân, levha): Türkçe yalnız açıklama. Oyuncuya görünen her yeni yazı `en.json`'a.
- **Dünya oyuncu merkezli değil:** mekânlar gerçek yerinde, oyuncuya göre doğmaz.

### 0.3 Koordinatlar ve KATMANLAR
- **Dünya:** `godot/data/world/world.json` → `x` doğu, `y` güney/kuzey harita ekseni (Game.from_map ile Godot'a). Köy merkezi,
  yarıçap `r`, taban yüksekliği `base` buradan. Bu belgedeki köy koordinatları **köy yereli**: `(x doğu, n kuzey)` metre,
  merkez (0,0) — `build_konoha.gd`'deki `_gy / L()` ile aynı çerçeve. Diğer köylerin kurucusu (`<köy>_b/`) aynı çerçeveyi kullanır.
- **Katman (K) = zemin seviyesi.** Her köyde en az 3, büyük köylerde 5 katman olacak. Katmanlar arası geçiş HER ZAMAN fiziksel:
  merdiven, rampa, köprü, asansör kafesi, halat merdiven, kaya basamağı. Ninja zıplayabilir ama NPC ve yürüyen oyuncu için
  her katmana en az **2 yürünebilir yol** olacak (biri ana merdiven, biri dolambaçlı yol / arka merdiven).

  | Kod | Anlamı | Tipik yükseklik (köy tabanına göre) |
  |---|---|---|
  | K-1 | yer altı / dere yatağı / kanal kıyısı / mağara | -4 … -12 m |
  | K0 | ana sokak zemini | 0 m |
  | K1 | teras / set / yükseltilmiş mahalle | +4 … +8 m |
  | K2 | tepe mahallesi / çatı geçitleri / sur üstü | +10 … +20 m |
  | K3 | kayalık / uçurum üstü / kule tepeleri | +25 … +60 m |
  | K4 | zirve / gözetleme (köye göre, Kumo'da +150'ye kadar) | köye özel |

- Her pakette katman haritası Blender'da **basamaklı arazi parçası** (terrain patch) olarak da üretilebilir; ama oyunun
  arazisi `height.bin` + `patch_*.bin`'den gelir. Katman yükseltisi iki yolla yapılır:
  (a) **istinat duvarı + dolgu**: Blender'da duvar mesh'i, arazi yamasıyla (`patches` world.json) yükselti; (b) **yapı üstü**:
  teras platformu kendi mesh'i (altı taş kaide). Hangisi kullanılacağı her köyde yazılı.

### 0.4 Blender → Godot hattı
- **Blender sürümü:** makinedeki Blender (konoha_bina işinde kullanılan). Betikler `blender -b -P <betik.py>` ile koşar.
- **Birim:** 1 Blender birimi = 1 m. Ön yüz −Y (Blender) → Godot +Z'ye dönüşür; kapı yönünü betikte `FRONT` sabitinde tut.
- **Malzeme adları = oyun malzemesi eşlemesi.** Mesh'e Blender'da yalnız şu adlarla malzeme ver; Godot tarafında
  `asset_lib.gd` (mevcut) bu adlara `toon.gdshader` ShaderMaterial atar:
  `M_plaster` (sıva), `M_wood_dark`, `M_wood_light`, `M_roof_tile`, `M_roof_copper`, `M_stone`, `M_stone_dark`, `M_metal`,
  `M_paper` (shōji), `M_cloth` (noren/bayrak, ikincil hareket), `M_glass_dark`, `M_emissive_warm` (fener içi, gece yanar),
  `M_foliage` (yaprak kütlesi, opak, cel), `M_water` (oyunun su shader'ı), `M_vc` (yalnız köşe rengi).
  Ton farkı köşe rengiyle (COLOR_0) verilir: aynı malzemede açık/koyu duvar, kirlenme, ıslaklık.
- **Dosya yeri:** `godot/assets/world_bl/<paket>/<asset>.glb` (+ `_col` düğümü glb içinde). İçe aktarma: `--headless --import`.
  `build.py` paket taramasına girdiğini exe'de doğrula (KURAL: editör görür, exe görmeyebilir).
- **Yerleştirme verisi:** her paket `godot/data/world/layout_<paket>.json` — `[{asset, x, n, k, yaw, s}]`. Köy kurucusu bu
  dosyayı okur, `_gy` ile araziye oturtur (K katmanındaki teras yüksekliği eklenir). **Yer elle kodda yazılmaz.**
- **Önbellek:** köy kodu değişince bake yeniden üretilir (47 sn). Headless bake YASAK.

### 0.5 Kaynak klasörleri
- `köyler/` (Sunagakure, Kumogakure, Iwagakure, Current_Kirigakure, Kazekage_Residence…), `_tmp/kref/` (Kumo/Kiri/Iwa/Suna
  kareleri, `wiki/`), `_tmp/vs/v_<köy>_00.jpg` (köy video kare sayfaları), `_tmp/yt/koy_text.txt` (köy köy anlatım),
  `_tmp/konoha_bina/refs` (Konoha bina kaynakları), `refs/` (silah/kıyafet; burada az iş).
- Eksik kaynak: `naruto.fandom.com/api.php?action=query&prop=images` ile köy sayfasının görselleri; "Storm 4 <köy> stage"
  oyun içi görüntüler yalnız **stil** kaynağı (kopya model değil, kanon yerleşimini animeden al).
- Çok kaynak varsa ortak tasarımı çıkar (anime + manga + Storm), tek birini kopyalama.

### 0.6 Mevcut sistemler (yeniden kurma, değiştir)
`build_konoha.gd` (Konoha kurucu, sokak ağı roads.json "street"), `<köy>_b/` klasörleri (diğer köy kurucuları),
`village_styles.gd` (köy görünüş stilleri, sis noktaları, ışık huzmeleri), `special_buildings.gd`, `kage_hall.gd`,
`hokage_monument.gd`, `facade_kit.gd`, `house_kit.gd`, `house_variety.gd`, `garden_kit.gd`, `farm_kit.gd`, `street_stalls.gd`,
`city_decor.gd`, `city_infill.gd`, `city_landscape.gd`, `canal.gd`, `waterfalls.gd`, `valley_cliffs.gd`, `vegetation.gd`,
`anime_tree.gd`, `grass.gd`, `poi_builder.gd` (346 yol üstü yer), `roadside.gd`, `road_map.gd`, `environment.gd`
(hava/sis), `ambience.gd` (ses), `wildlife.gd`, `village_life.gd` (canlı mekânlar), `interiors.gd` (iç mekânlar).
**Bir binayı Blender'dakiyle değiştirirken:** o binanın kapı noktası, `enter` etkileşimi, `VillageLife.sites` yeri, hedef oku
noktası aynı kalır. Kapı Blender modelinde aynı yerel konuma gelecek şekilde modellenir.

### 0.7 Belgede olmayan bir karar gerekirse
Önce kanon (anime > manga > Storm), sonra "o köyün malzemesi + iklimi + işi" (Suna kerpiç / rüzgâr, Kiri ıslak taş / boru,
Kumo kaya iğnesi / bulut, Iwa oyma taş / maden), sonra doğallık (yol eğimi ≤ 12°, merdiven 17 cm basamak, 30 cm derinlik,
korkuluk 1 m, kapı 2.1 m, kat yüksekliği 3.2 m — karakter boyu 1.7 m'ye göre). Kararı belgeye yaz.

---

## 1. ORTAK ASSET KÜTÜPHANESİ (her köyün kullandığı yapı taşları)

Kod: `A-<grup><no>`. Her biri tek betikte parametreli üretilir (boy, renk, eskime). Köy paketleri bunlardan + kendi özel
binalarından oluşur. Köy özel tarifleri ilgili bölümde.

### A-M MERDİVEN / GEÇİŞ (çok katmanlılığın omurgası)
- **A-M1 Taş yokuş merdiveni** — eğimli arazide sokak merdiveni. Basamak 17x30 cm, her 12 basamakta 1.2 m sahanlık.
  Kenarlarda 40 cm yükseklikte taş bordür, bordürde 4 m'de bir küçük taş fener (A-L3). Basamak ön yüzü bir ton koyu
  (köşe rengi), ortası hafif aşınmış (açık ton bant). Yan duvar arazi içine gömülü taş istinat (A-W1). Genişlik 2.5 / 4 / 6 m.
- **A-M2 Ahşap dış merdiven** — binaya yaslı tek kollu, sahanlıklı, kırmızımsı kahve ahşap; dikmeler 9x9 cm, küpeşte
  yuvarlak, basamak altı açık (arkadan görünür, kalınlık 4 cm). Üst katın engawa'sına (dış koridor) çıkar.
- **A-M3 Kaya oyma basamak** — Iwa/Kumo: kaya yüzüne oyulmuş, düzensiz (±3 cm), kenarı yontulmuş, korkuluk yerine kayaya
  çakılı demir halka + kalın halat. Eğim 35-45°.
- **A-M4 Sarmal kule merdiveni** — Kumo/Ame: silindir gövde dışında dönen, metal korkuluklu, 1.2 m genişlik.
- **A-M5 Halat-tahta asma köprü** — Iwa/Kumo/orman: tahtalar 25 cm, aralık 3 cm, iki ana halat el hizasında, sarkma
  açıklığın %6'sı, uçlarda ahşap kazık + taş takoz. İkincil hareket: rüzgârla hafif salınım (Dangle değil, köprü kendi
  sinüs salınımı, oyuncu üstündeyken çarpışma sabit kalır).
- **A-M6 Taiko-bashi kemer köprü** — Konoha/Yu: kızıl ahşap korkuluk, kavisli yürüyüş yüzeyi (eğim ≤ 18°), siyah demir
  kapaklı dikme başları (giboshi). Mevcut kanal köprüleriyle aynı yerde değiştirilir.
- **A-M7 Taş kemer köprü** — Iwa/Taki/Kiri: tek / çift kemer, kesme taş, kilit taşı belirgin, üstü düz döşeme.
- **A-M8 Çatı geçidi (ninja yolu)** — Konoha'nın K2 katmanı: binadan binaya uzanan 1 m genişlikte ahşap kiriş yolu, korkuluksuz,
  her 6 m'de dikme. Anime: ninjalar çatılardan koşar → oyunda bu geçitler çatıları birbirine bağlayan görünür yollar.
- **A-M9 Rampa / at arabası yolu** — iki katman arasında yük arabası için 10° rampa, kenarda istinat duvarı.
- **A-M10 Asansör kafesi** — Ame/Kiri: demir kafes, makaralı halat, oyunda F ile katlar arası (iç mekân değil, gerçek hareket).

### A-W DUVAR / SET
- **A-W1 Taş istinat duvarı** — kesme taş (Konoha/Taki) ya da yuvarlak dere taşı (köy/kır): 1.8-6 m yükseklik, %8 içe eğim,
  üstte 30 cm taş başlık, arasında tek tük çimen tutamı (3B yaprak, kart değil), dibinde 1 m çakıl şerit.
- **A-W2 Sıvalı bahçe duvarı** — beyaz sıva, alt 60 cm taş etek, üstte koyu kiremit başlık (Konoha klan konakları).
- **A-W3 Köy suru** — Konoha: 28 m (WALL_H mevcut), açık bej sıva, üstte yürünebilir 3 m yol (K3), iç yüzde 40 m'de bir
  merdiven kulesi (A-M2 büyütülmüş). Dış yüzde dikey koyu yağmur izleri (köşe rengi).
- **A-W4 Kerpiç duvar** — Suna: yuvarlatılmış kenarlı kerpiç, rüzgâr aşındırması (alt kenar içe yenik), kum rengi 3 ton.
- **A-W5 Kaya duvar (doğal)** — uçurum yüzü: Blender'da gürültüyle şekillenen kaya, katmanlı (yatay tabakalar), cel ton.

### A-R ÇATI
- **A-R1 Kiremit beşik çatı** (Konoha evleri): koyu gri-mavi / kızıl kahve / yeşil kiremit; saçak 0.6 m, mahya kalın.
- **A-R2 Kalkan çatı (irimoya)** — tapınak / önemli bina: kıvrık saçak uçları.
- **A-R3 Düz teras çatı** — Konoha çekirdeğinde çoğu bina (anime: düz çatılar + su depoları!), korkuluklu, üstünde **A-P1 su
  deposu**, çamaşır ipi, saksılar. Bu çatılar K2 katmanının yürüme yüzeyi.
- **A-R4 Kubbe** — Suna (kerpiç kubbe, tepede küçük havalandırma), Kumo (beyaz kubbe).
- **A-R5 Bakır yeşili konik çatı** — Kiri kuleleri.
- **A-R6 Kar çatısı** — Shimo/Tetsu: dik eğim (45°), üstünde 20-40 cm kar kütlesi (ayrı mesh, beyaz cel), saçakta buz sarkıtı.

### A-P ÇATI / CEPHE SÜSÜ
- **A-P1 Çatı su deposu** (Konoha simgesi): ahşap fıçı (çap 1.6 m, boy 1.8 m), 3 demir çember, 4 ayaklı sehpa, boru aşağı iner.
  Anime Konoha silüetinin bir numaralı ayrıntısı: çekirdek binaların %60'ında 1-2 adet.
- **A-P2 Noren + dükkân levhası** — kapı üstü kumaş (ikincil hareket), Japonca dükkân adı, ahşap levha.
- **A-P3 Kâğıt fener (chōchin)** — kırmızı / beyaz, gece yanar (`M_emissive_warm`), rüzgârda hafif sallanır.
- **A-P4 Klima/havalandırma kutusu, boru demeti** — Konoha (anime modern dokunuş) ve Ame/Kiri.
- **A-P5 Tel direği + kablolar** — Konoha sokakları: ahşap direk, iki çapraz kol, sarkan kablolar (kablo = ince tüp, sarkma eğrisi).

### A-L AYDINLATMA
- **A-L1 Sokak feneri direği** (ahşap, tepede kâğıt fener). **A-L2 Taş tōrō** (tapınak bahçesi). **A-L3 Küçük taş bordür feneri**.
  **A-L4 Demir sokak lambası** (Ame/Kiri, sarı ışık, gece). Gece ışığı: köy başına ≤ 24 gerçek OmniLight, gerisi emissive.

### A-N DOĞA
- **A-N1 Anime ağacı** — mevcut `anime_tree.gd` cel yaprak kütleleri; Blender'da **yeni türler**: (a) Konoha geniş yapraklı
  (yuvarlak kütle kümeleri), (b) dev ağaç (Ölüm Ormanı, 40-60 m, kökleri yerden 4 m kemer yapar — altından geçilir, köklerin
  üstünde yürünür = K1/K2 orman katmanı), (c) çam (Kumo/Iwa/Shimo), (d) bambu korusu, (e) palmiye-kaktus (Suna dışı vaha),
  (f) mangrov (Kiri kıyısı: sudan çıkan kökler), (g) sakura (Konoha/Yu ilkbahar), (h) karlı köknar (Shimo/Tetsu),
  (i) kuru ölü ağaç (Ame/Kusa sınırı, harabeler).
- **A-N2 Kaya setleri** — köşeli dere kayası, yuvarlak taş, sivri iğne (Kumo, 30-200 m!), tabakalı mesa (Iwa/Suna), lav taşı.
- **A-N3 Çalı / eğrelti / saz** — 3B yaprak kümeleri (kart değil, katlanmış şerit mesh), rüzgârda shader ile salınır.
- **A-N4 Su kenarı** — nilüfer, saz, çakıl kumsal, kıyı kayası, ıslak toprak şeridi.

### A-F MOBİLYA / SOKAK
- A-F1 tezgâh (mevcut `street_stalls` yatai'si korunur), A-F2 bank, A-F3 sandık/fıçı yığını, A-F4 odun yığını, A-F5 çamaşır ipi,
  A-F6 kuyu, A-F7 el arabası, A-F8 ilan panosu (görev ilanları, Japonca kâğıtlar), A-F9 çiçek saksıları, A-F10 bisiklet (Konoha).

---

## 2. KONOHAGAKURE (Ateş Ülkesi) — en ayrıntılı paket

Dünya: (−500, −750), r 1500, taban 8. Kurucu: `build_konoha.gd`. Mevcut yerler (KORU, taşıma): Hokage Kayası kuzeyde
(uçurum n≈1170), çekirdek şehir merkezi (0, 300) yarıçap 780x720, Hokage kulesi (0, tn) (kule = Hokage Konutu),
Akademi (−540, 610), Hastane (545, 251), Hyūga konağı (−1050, 250), Uchiha / Naka Tapınağı (−1020, −640),
ANBU (−480, uçurum−110), polis (Uchiha'nın doğusunda), A-Un ana kapısı + diğer kapılar (`gates`), Ichiraku çarşıda,
Antrenman Alanı 3 (`training_ground.gd`), stadyum (`stadium.gd`), mezarlık (`graveyard.gd`), Naka nehri / kanal (`canal.gd`),
sur dışında göl.

### 2.1 Anime yerleşim özü (kaynak: anime Konoha haritası, Narutopedia "Konohagakure" görselleri, `_tmp/konoha_bina/refs`)
- Köy **çanak gibi**: kuzeyde Hokage Kayası duvarı, köy ona doğru hafifçe yükselir (güney 0 → kuzey +20 m). Kayanın dibi en
  yoğun yer. Uzaktan bakınca: kayanın önünde **iç içe geçmiş, farklı boylarda düz çatılı binalar**, aralardan yeşil ağaç
  tepeleri, çatılarda su depoları, ortada kızıl **Hokage Konutu silindiri** (火), sur dairesi.
- Binalar renkli: krem, bej, açık turuncu, pembe-somon, yeşil-mavi; düz çatı + üstte yuvarlak su depoları + borular.
  Kiremit çatı geleneksel evlerde (dış halka, klan konakları).
- Katmanlar: anime'de Hokage Kayası'nın tepesine **uzun taş merdiven** çıkar (Naruto'nun oturduğu yer, yüzlerin başı),
  kayanın içinde **tahliye sığınağı**, çatılar ninja yolu.

### 2.2 Katman planı (yerel n ekseninde yükselen çanak)
| Katman | Nerede | Nasıl çıkılır |
|---|---|---|
| K-1 | Naka nehri / kanal kıyı yolları (mevcut kanal), kanal boyunca balıkçı iskeleleri, köprü altları | kanal setinde 2 m genişlikte taş basamak inişleri (A-M1 mini) her köprünün iki yanında |
| K0 | sokaklar (roads.json street), çarşı, tören caddesi | — |
| K1 | **Çekirdek kuzey teras** n 650…1000: 6 m yüksek kesme taş istinat duvarı (A-W1) ile yükseltilmiş "Kayaaltı Mahallesi"; Akademi ve Hokage yerleşkesi bu terasın güney ucunda | Tören caddesi ucunda 12 m genişlikte büyük merdiven (A-M1, 3 sahanlık) Hokage yerleşkesinin kapısına; doğuda ve batıda 4 m'lik yokuş sokaklar; yük için A-M9 rampa (x +300) |
| K2 | **Çatı katmanı**: çekirdek şehirde düz teras çatılar (A-R3) + **A-M8 çatı geçitleri** (toplam ~2.5 km, binaları zincirler). Kayaaltı'nda K1 üstü 3-4 katlı bloklar | her blokta dış A-M2 ahşap merdiven; geçitlerin uçlarında yere inen merdiven her 120 m'de |
| K3 | **Hokage Kayası eteği gözetleme yolu** n ≈ 1100, kayanın dibinde 25 m yükselti boyunca uzanan taş seki (yüzlerin çenesi hizasının altı), ANBU girişi | **Kaya Merdiveni** (bkz. 2.4-1) |
| K4 | **Kaya tepesi** (yüzlerin başları, +173 m kayanın üstü): seyir terası, gizli sığınak girişi, orman | Kaya Merdiveni'nin devamı + arka yamaçtan orman patikası |

### 2.3 Mahalleler (bölge karakteri — her biri farklı asset karışımı)
1. **Çekirdek şehir / Shōtengai** (merkez 0,300, r 780x720) — K0+K2. 3-5 katlı düz çatılı renkli bloklar (yeni asset
   **B-K1 Konoha blok binası**: tarif 2.5), zemin katlar dükkân (noren, levha), üst katlarda balkon + çamaşır, çatıda su
   deposu. Sokaklar 8-12 m, tel direkleri (A-P5) ve fenerler. Ichiraku burada (mevcut yerinde), **Yakiniku Q** (yeni,
   2 katlı, büyük kırmızı fener, çekirdeğin doğu çarşısı x ≈ 230, n ≈ 300 yanındaki NAMED_FRONTS yerlerinden biri),
   **Yamanaka çiçekçisi** (tek katlı, önü kova kova çiçek — 3B çiçek kümeleri, x ≈ −170 cadde kenarı).
2. **Kayaaltı (Kage-shita) Mahallesi** (n 650…1000, K1) — en yoğun, en yüksek binalar (5-7 kat, B-K1 uzun varyant),
   dar ara sokaklar, arka merdivenler, sokak üstünden geçen köprü-koridorlar (K2 geçitleri burada en sık). Hokage
   yerleşkesi (mevcut avlu duvarı) ve Akademi bu terasın güney ağzında.
3. **Kanal Mahallesi** (Naka kanalı boyunca, mevcut kanal çizgisi) — K-1/K0: kanala bakan arka cepheler, kanala inen taş
   basamaklar, ahşap balkonlar, saksı bitkileri, A-M6 kemer köprüler, kanal içinde nilüfer + sazlık köşeler, gece suya
   vuran fener ışığı.
4. **Klan bölgeleri** (orta halka, mevcut yerleri):
   - **Hyūga** (−1050, 250): K1 üstüne kurulmuş (konak zaten 3 m kaide) — beyaz sıvalı uzun duvar (A-W2), büyük ahşap
     kapı (kalkan çatılı), içeride karesansui, koi havuzu, antrenman avlusu, engawa. Çevresinde sakin, bakımlı sokak; çam.
   - **Uchiha** (−1020, −640): **ayrı duvarla çevrili** (anime: köyün kenarında), girişte **uchiwa yelpaze armalı** büyük
     beyaz bayrak/perde (kumaş, ikincil hareket), Naka Tapınağı (mevcut), polis binası (mevcut), sokaklar düzgün grid, evlerin
     duvarında uchiwa arması. Kanon: bölge sessiz ve biraz terk edilmiş havada değil — oyunda Uchiha yaşıyor, canlı.
   - **Nara**: köyün dışında Nara Ormanı (landmark, ayrıca) + köy içinde küçük konak (yeni, Hyūga'nın kuzeyi −900, 450):
     geyik çiti, kiremit çatı, ilaç kurutma rafları.
   - **Akimichi**: konak + büyük mutfak bacası (yeni, −780, 60).
   - **Inuzuka**: konak + köpek kulübeleri + veteriner (yeni, 760, −200; kanonda veteriner hastanesi var).
   - **Aburame**: konak, böcek kovanları, kapalı bahçe (yeni, 880, 520).
   - **Yamanaka**: çiçekçi (çarşıda) + ev.
5. **Tören caddesi** (A-Un kapısından çekirdeğe) — 20 m genişlik, iki yanda sakura sırası, kızıl fener direkleri, sur
   kapısında büyük yeşil **A-Un kapı kanatları** (阿 / 吽 kanji'li, 2 kat yükseklikte), yanında **kapı nöbetçi kulübesi**
   (anime: Izumo-Kotetsu masası — masa + çatılı kulübe, jenerik nöbetçiler).
6. **Dış halka** (r 900…1500) — K0 tarla, çiftlik evleri (mevcut farm_kit), koru lekeleri (mevcut), **antrenman alanları**
   (yeni çeşitler: Alan 3 mevcut, + Alan 7 nehir kenarı kayalık, Alan 44 = Ölüm Ormanı landmark'ı), stadyum (mevcut),
   mezarlık (mevcut) + **Anıt Taşı** (kenotaf, Alan 3'te mevcut değilse ekle).
7. **Hastane çevresi** (545, 251) — beyaz büyük bina (mevcut), önünde ambulans yerine sedye arabası, bahçe, bank.

### 2.4 Konoha özel yapılar (Blender'dan yeni)
1. **Kaya Merdiveni (Hokage Kayası'na çıkış)** — x −300 … −200 arası, kayanın batı kenarında. Uçurumun yüzüne yaslı,
   zigzag 9 kol, her kol 40 basamak, kol başı sahanlıklarda taş fener + bank (manzara noktası: oyuncu oturabilir, VillageLife
   "seyir" yeri). Kayadan dışarı taşan taş kaide üstünde, dış kenarda kızıl ahşap korkuluk. K3 sekiye ve K4 tepeye bağlanır.
   Toplam yükselme 173 m; 2. yol: kayanın doğu ucundan orman içinden dolambaçlı patika (toprak + kök basamak).
2. **Kaya tepesi seyir terası** (K4, yüzlerin başlarının arkası): taş döşeme, korkuluk, büyük teleskop (ahşap sehpa),
   **tahliye sığınağının girişi** (kayaya açılmış, çelik kapılı tünel ağzı; F → iç mekân "sığınak" — iç mekân yoksa kapı
   kilitli görünür, levha). Arkasında orman (A-N1 a), patika.
3. **B-K1 Konoha blok binası** — modüler kit: kat modülü 6x8 m (kat yüksekliği 3.2), 2…7 kat, düz çatı + korkuluk; cephe
   seçenekleri: (a) krem sıva + yatay renk bandı, (b) somon sıva + dikey pencere sütunları, (c) açık yeşil + kahve ahşap
   panel, (d) beyaz + mavi bant. Pencereler hafif içe gömük (12 cm), koyu cam, bazılarında açık panjur. Dış ünite kutuları,
   yağmur borusu, yan duvarda A-M2 merdiven. Çatı: 1-2 A-P1 su deposu, boru, çamaşır, anten yok (dönem dışı). Zemin kat
   dükkân varyantı: geniş vitrin, noren, levha. **Komşu bloklar birbirine dayanabilir (bitişik nizam)**, aralarında 1-2 m
   ara sokak. LOD: uzakta tek kutu + çatı silüeti + su depoları.
4. **Hokage Konutu** — mevcut kule korunur; Blender'da yalnız eksik ayrıntılar: çatı korkuluğu, çatıya çıkan dış merdiven
   (anime: çatıda Hokage'ler toplanır), arka taraftaki idari bina blokları (B-K1 beyaz-kırmızı varyant).
5. **A-Un Kapısı** — mevcut kapı yerinde yeniden: iki dev kanat (her biri 9x18 m, koyu yeşil, kenarları kızıl, ortada
   beyaz daire içinde 阿 / 吽), üstte kiremit çatılı kemer kiriş, yanlarda sur bağlantısı, içte nöbet kulübesi.
6. **Su kulesi / su deposu tepesi** — çekirdeğin doğu ucunda (x 700, n 500) 25 m ahşap çatkılı büyük su kulesi (anime arka
   planı), tepesine merdiven, K3 yükseklik noktası (gözetleme).
7. **Çatı geçitleri ağı** — Kayaaltı + çekirdek: binaları 3-4'lü zincir halinde bağlayan A-M8 yolları; sokak üstünden geçen
   yerlerde kapalı köprü-koridor (ahşap, kiremit çatılı, kâğıt pencereli).

### 2.5 Atmosfer
Gündüz sıcak ışık, uçuşan yaprak (3B küçük yaprak parçacığı, yeşil, rüzgâr yönünde), ilkbaharda sakura yaprağı; akşam
fenerler yanar, kanal suyuna yansır; çatılarda kuşlar (wildlife). Ses: cırcır böceği (yaz), çarşı uğultusu. Sis yok (açık köy).

---

## 3. SUNAGAKURE (Rüzgâr Ülkesi)

Dünya (−18220, −13400), r 1100, taban 14, kurucu `suna_b/`, kapılar 96°, 29.5°.

### 3.1 Kanon öz
Köy **dev kaya çanağının (krater) içinde**; dış dünyaya tek dar yarık geçit (iki kaya duvar arası, anime: ana kapı, üstünde
nöbetçiler). Binalar **kerpiç kubbe ve silindir**: yuvarlatılmış köşeler, küçük yuvarlak pencereler, kubbe tepesinde
havalandırma. **Kazekage Binası**: dev yuvarlak soğan gövde, ön yüzde 風, etrafında daha küçük kubbeler. Kum fırtınası.

### 3.2 Katmanlar
| K | Yer | Geçiş |
|---|---|---|
| K-1 | **Rüzgâr altı çarşı**: çanak tabanında yere 4 m gömülü, üstü bezle örtülü kapalı çarşı sokakları (gölge, serin) | dört yönden geniş kerpiç merdiven inişleri |
| K0 | çanak tabanı, kubbe evler | — |
| K1 | kubbe çatıları birbirine bağlayan **kerpiç köprüler** (sokak üstünde kemer) | binaların dış duvarına oyulmuş basamaklar |
| K2 | **Krater iç duvarına oyulmuş evler**: duvar boyunca 3 sıra kaya-ev (kapılar kayaya açılmış), önlerinde 2 m seki | sekiler arası zigzag A-M3 + halat korkuluk, ahşap merdiven iskeleleri |
| K3 | **Krater sırtı nöbet yolu** (duvar üstü, +60 m): çanak boyunca devriye yolu, nöbet kuleleri, rüzgâr bayrakları | Geçit yanındaki iç merdiven + iki asansör kafesi (A-M10) |

### 3.3 Yerleşim
- Kazekage Binası merkez (0, 0) — mevcut; Blender'da yeniden: ana soğan gövde (çap 60 m, 40 m), 4 bağlı küçük kubbe,
  ön yüz 風 kabartma, kubbe tepesinde düz seyir terası (K2). Önünde yuvarlak meydan.
- Ana cadde geçitten Kazekage'ye düz çizgi; iki yanında **kerpiç dükkânlar** (bez tente, kilim, çömlek, baharat çuvalları).
- **Kukla atölyeleri mahallesi** (Suna = kukla): batı tarafı, kapı önlerinde ahşap kukla iskeletleri, asılı uzuvlar (süs).
- **Hastane** (kubbe + kırmızı haç yerine 医 levhası), **Akademi** (geniş alçak kubbe + avlu), **su sarnıcı** (çanak
  ortasında, yer altına inen merdiven, K-1 serin oda — çölde su kıtlığı kanonu).
- Rüzgâr kırıcı **kumaş perdeler** ara sokaklarda (ikincil hareket).

### 3.4 Yeni assetler
- **B-S1 Kerpiç kubbe ev** (tek / iki katlı, kubbe+silindir; pencere: yuvarlak delik + ahşap kafes; kapı: kalın ahşap,
  kemerli; dış merdiven duvara oyulmuş). 5 varyant: boy, kubbe sayısı, renk tonu (kum sarısı → açık kiremit).
- **B-S2 Krater kaya-evi cephesi** (kayaya gömülü ön yüz: kapı + 2 pencere + seki).
- **B-S3 Krater duvarı** (tabakalı kumtaşı, rüzgâr oyukları, A-W5 kum varyantı) — çanak çevresi, iç yüz basamaklı.
- **B-S4 Geçit kapısı** — iki duvar arası 25 m genişlik yarık, üstünde ahşap köprü-nöbet yeri.
### 3.5 Atmosfer
Sürekli ince kum akışı (yer seviyesinde 3B kum şeritleri), fırtına anlarında görüş 60 m (mevcut hava sistemi), sıcak
hava titremesi yalnız uzak ufukta (shader), sarı-turuncu gün batımı. Gece serin mavi, fenerler.

---

## 4. KIRIGAKURE (Su Ülkesi)
Dünya (32040, −7080), r 1000, taban 6, `kiri_b/`.

### 4.1 Kanon öz
Sisli, **göl ve adacıklar üstünde**, sivri kayalar (dağ iğneleri) ve üst üste binmiş binalar. Mizukage Binası: geniş silindir,
ön yüzde 水, üstte kızıl çatı tacı. Binalarda **boru demetleri, su depoları, kafes pencereler**; nemli, yosunlu taş.

### 4.2 Katmanlar
| K | Yer | Geçiş |
|---|---|---|
| K-1 | **Göl seviyesi**: iskeleler, kayık rıhtımı, kazıklı ahşap yollar (sudan 0.5 m yukarıda) | rıhtım merdivenleri |
| K0 | ana adalar (3 büyük ada + çok sayıda küçük) | adalar arası A-M7 taş kemer + ahşap kazıklı köprü |
| K1 | binaların 2. kat **asma yolları** (boru köprüler: boruların üstüne yürüme ızgarası) | A-M2 + metal merdiven |
| K2 | **Kaya iğnelerine yaslı kuleler** (yeşil bakır konik çatı A-R5), sis bulutunun üstü | A-M4 sarmal merdiven, A-M10 asansör |
| K3 | Mizukage tacı seviyesi + iğne tepeleri gözetleme | Mizukage Binası iç merdiveni (dış kapı) |

### 4.3 Yerleşim
- Mizukage Binası (0, 0) ana ada. **Yedi Kılıç anıtı yok** (kanon kişi). **Sis Akademisi** (mezuniyet sınavı kanonu:
  avlulu taş bina, avluda kılıç izleri), **liman** (balıkçı tekneleri, ağ kurutma), **balık pazarı** (K-1 kazıklı
  çarşı), **boru-mahalle** (endüstriyel; buhar YOK, damlayan su var), **sarmaşıklı eski tapınak** (küçük ada).
### 4.4 Yeni assetler
- **B-Ki1 Kiri ev bloğu**: gri-mavi sıva, koyu yeşil kiremit, cephede kalın boru (çap 30 cm, dirsekli), metal balkon, yosun
  (köşe rengi yeşil leke alt kısımlarda).
- **B-Ki2 Kazıklı iskele / ahşap yol** (kazıklar sudan çıkar, su çizgisinde koyu ıslak bant).
- **B-Ki3 Kaya iğnesi** (20-90 m, ince, katmanlı, yosunlu, tepesi bazen ağaçlı).
- **B-Ki4 Bakır konik kule**.
### 4.5 Atmosfer
Yoğun sis (mevcut `VillageStyles.mist_points`), alçak bulut kuşağı K1-K2 arasında (yatay sis katmanı: yükseğe çıkınca
sisin üstüne çıkılır — katmanlılığın atmosfer ödülü), su damlaları, uzak sis düdüğü sesi, gri-mavi ışık.

---

## 5. KUMOGAKURE (Yıldırım Ülkesi)
Dünya (22610, 18390), r 1100, taban 40, `kumo_b/`. Mevcut: ampul Raikage binası, kaya iğneleri (crag variant 200+), sis kuşakları.

### 5.1 Kanon öz
Köy **dev kaya iğnelerinin üstüne ve arasına** kurulu; bulutlar iğnelerin belinde. Raikage Binası en yüksek iğnenin tepesinde
beyaz kubbe 雷. Binalar beyaz-mavi silindir/kubbe, iğneler arası köprüler, kayaya oyulmuş merdivenler, şelaleler.
### 5.2 Katmanlar (en dikey köy — 5 katman zorunlu)
| K | Yükseklik | İçerik | Geçiş |
|---|---|---|---|
| K-1 | vadi tabanı −40 | nehir, şelale havuzları, eski ev kalıntıları, köklü ağaçlar | iğne diplerinden A-M3 |
| K0 | taban | giriş kapısı, pazar, nöbet | — |
| K1 | +30…+50 | alçak iğne tepeleri, konut mahalleleri | A-M3 kaya merdiveni, A-M5 asma köprü |
| K2 | +70…+110 | orta iğneler: akademi, hastane, antrenman platformları (iğne tepesi düzlükleri) | A-M4 sarmal, A-M5 |
| K3 | +130…+160 | Raikage iğnesi + yanındaki 2 iğne: Raikage Binası, şimşek antrenman sahası | Raikage iğnesinin etrafında dönen dev oyma merdiven (anime'deki uzun merdiven) |
| K4 | +180 | gözetleme / bulut üstü | halat merdiven |
### 5.3 Yeni assetler
- **B-Ku1 Kumo silindir ev** (beyaz sıva, mavi bant, yuvarlak çatı terası, kaya kenarına konsol taşma, altında ahşap destekler).
- **B-Ku2 İğne tepesi platformu** (iğnenin tepesini düzleyen taş/ahşap güverte, korkuluk).
- **B-Ku3 Raikage iğnesi oyma merdiveni** (iğneyi saran, korkuluk kayadan oyulmuş).
- **B-Ku4 Şelale** (mevcut `waterfalls.gd` kullan, yeri iğneler arası; görseli o sistemin).
### 5.4 Atmosfer
Bulut kuşağı (K1-K2 arası yatay hareketli sis), uzakta şimşek çakan bulutlar (yalnız ışık + ses, kart yok), rüzgâr, kartal
(wildlife), soğuk mavi ışık.

---

## 6. IWAGAKURE (Toprak Ülkesi)
Dünya (−12670, 17520), r 1100, taban 45, `iwa_b/`. Mevcut: gri taş, kat kat Tsuchikage kulesi, dağ duvarı + şelale.
### 6.1 Kanon öz
Kahverengi-gri **kaya kuleler (sivri tepeler)**, binalar kayaların içine oyulmuş / yamaçlara yapışık, kayalar arası **halat
köprüler**, Tsuchikage kulesi en büyük kaya kütlesinde 土. Kuru, kayalık, maden.
### 6.2 Katmanlar
K-1 maden galerileri (girişler, raylı vagon hattı, iskele) · K0 vadi tabanı çarşı · K1-K2 yamaç evleri (oyma, sekiler) ·
K3 kaya tepeleri arası köprü ağı · K4 Tsuchikage kulesinin tepesi.
Geçiş: A-M3 oyma merdiven her yerde, A-M5 köprüler (en az 12 köprü, ağ gibi), maden asansörü (A-M10 ahşap).
### 6.3 Yerleşim
Tsuchikage kulesi (mevcut, merkez). **Maden girişi** (kuzey yamaç, raylı vagonlar, kaya yığınları), **taş ustası atölyesi**,
**kaya kuleleri arası çarşı köprüsü** (geniş köprü, üstünde tezgâhlar — çok katmanlı pazar), **Akademi** (yamaç terası).
### 6.4 Yeni assetler
B-I1 oyma kaya ev cephesi (kapı + pencere + kemer, kaya içine gömülü, önünde seki) · B-I2 tabakalı kaya kulesi (30-120 m) ·
B-I3 maden girişi (ahşap çatkı, ray) · B-I4 geniş çarşı köprüsü.
### 6.5 Atmosfer
Toz (yere yakın kahverengi zerre), kuru rüzgâr, uzakta kaya düşme sesi, sıcak-gri ışık, şelale (mevcut).

---

## 7. AMEGAKURE (Yağmur Ülkesi)
Dünya (−12460, −120), r 800, taban 5, `ame_b/`. Mevcut: sivri taçlar.
### 7.1 Öz
**Durmayan yağmur**, gölün ortasında **metal-beton kuleler** (gökdelen gibi, tepelerinde sivri taç/çubuklar), dev borular,
endüstriyel. Kuleler sudan yükselir. Alt kat gecekondu, üst kat liderin kulesi (jenerik "Lider Kulesi" — kanon kişi yok).
### 7.2 Katmanlar
K-1 kanallar + su altında kalmış eski sokaklar (sığ, yürünebilir) · K0 göl kıyısı gecekondu (teneke çatı) · K1-K2 kulelerin
dış balkonları, borular üstü yürüme ızgaraları · K3 kule tepeleri, **Lider Kulesi** (en yüksek, ağız benzeri pencere
dizisi — kanondaki yüz-kule jenerik stil), K4 taçlar.
Geçiş: A-M4 sarmal merdivenler, A-M10 asansörler, boru köprüleri.
### 7.3 Yeni assetler
B-A1 Ame kulesi (silindir/kare, 40-120 m, koyu gri, dikey pencere şeritleri, yağmur izi, tepede sivri çubuk tacı) ·
B-A2 dev boru (çap 2-4 m, perçinli, kulelerden göle) · B-A3 teneke gecekondu · B-A4 metal ızgara yürüme yolu.
### 7.4 Atmosfer
Yağmur (her zaman; mevcut hava sistemi, köy içinde 3B yağmur çizgileri), su birikintisi yansımaları, gri ışık, uzak gök
gürültüsü, kule pencerelerinde soğuk ışık.

---

## 8. KÜÇÜK KÖYLER (her biri kendi karakteriyle)

### 8.1 Kusagakure (Çimen Ülkesi) — (−11380, 4410), r 600, `kusa_b/`
Çayırlık tepeler, **dev mantarlı ağaçlar** (mevcut), **hastane** (Kusa'nın kanon yeri, 医). Katman: alçak tepe sekileri
(K0-K1), dev ağaçların köklerinde ve dallarında **ağaç evler** (K2, halat merdiven + spiral basamak gövdeye çakılı),
ağaçlar arası asma köprü. Yeni: B-Ku dev ağaç evi, kök kemerleri. Atmosfer: uzun çimenler dalgalanır, polen zerreleri, ateş böceği gece.

### 8.2 Takigakure (Şelale Ülkesi) — (−6480, 12700), r 650, `taki_b/`
Kanon (anime): köy **dev şelalenin arkasında**, girişi şelalenin içinden geçen gizli yol; köyün ortasında **göl ve gölün
ortasında dev ağaç** (Kahraman Suyu ağacı — Suien işiyle bağlantılı, kanonda anime). Katman: K-1 şelale arkası mağara
yolu (giriş), K0 göl kıyısı, K1 ağaç köklerinin oluşturduğu adacıklar, K2-K3 **dev ağacın dalları üstünde köy binaları**
(gövdeye sarılı merdiven, dallar arası köprü), K4 ağaç tepesi (Kahraman Suyu kaynağı yeri). Mevcut `light_shafts` ışık
huzmeleri korunur. Yeni: B-T1 dev ağaç (gövde çapı 40 m, kökler), B-T2 dal evi, şelale arkası tünel.

### 8.3 Otogakure (Ses Ülkesi) — (2590, 10380), r 500, `oto_b/`
**Yer altı sığınaklı** köy: yüzeyde az bina, taş yılan kemeri (mevcut). Katman: K0 yüzey (pirinç tarlaları arasında
saklı), K-1 / K-2 **yer altı koridorları** (iç mekân değil, açık hava çukurları + kapalı tüneller: büyük kuyulara inen
spiral taş merdiven), laboratuvar girişleri. Yeni: B-O1 yer altı kuyusu (çap 20 m, duvarda kapılar, ortada spiral merdiven).
Atmosfer: alçak sis, yılan heykelleri, loş.

### 8.4 Yugakure (Sıcak Su Ülkesi) — (6260, 10150), r 550, `yu_b/`
**Kaplıca kasabası**: ryokan sokakları, buhar (onsen suyunun üstünde **3B buhar şeritleri**; "duman yok" kuralı efekt
puflarıyla ilgili, kaplıca buharı atmosfer — yine de 2B kart değil, hacimli yavaş şerit mesh), karşılama kapısı (mevcut).
Katman: yamaçta basamaklı ryokanlar (K0-K2, her ryokanın kendi taş merdiveni), en tepede açık hava kaplıcası (K3), dere
boyunca kemer köprüler (A-M6). Yeni: B-Y1 ryokan (2-3 kat, ahşap, kâğıt fenerli), B-Y2 onsen havuzu (kaya kenarlı).

### 8.5 Shimogakure (Don Ülkesi) — (10440, 12410), r 500, `shimo_b/`
Karlı dağ köyü: dik kar çatıları (A-R6), taş temeller, buz sarkıtları, kar çitleri. Katman: dağ yamacına basamaklı
(K0-K2), donmuş şelale (K-1 buz mağarası). Atmosfer: kar yağışı, soluk mavi ışık, rüzgâr.

### 8.6 Tanigakure (Nehirler Ülkesi) — (−6620, −11480), r 500, `tani_b/`
**Vadi köyü** ("Tani" = vadi): dar kanyonun iki yamacına kurulu, ortada nehir. Katman: K-1 nehir kıyısı değirmenleri,
K0-K2 yamaç evleri iki yanda, kanyonun iki tarafı 4 asma köprüyle bağlı. Yeni: B-Ta1 su değirmeni (dönen çark — hareketli parça,
60 FPS video), yamaç evi.

### 8.7 Dalga Kasabası (Nami) — (2020, −18600), r 600, `nami_b/`
**Yoksul balıkçı kasabası, kazıklar üstünde** deniz kıyısında; Büyük Naruto Köprüsü yakında (landmark). Katman: K-1 deniz
(tekne), K0 kazıklı tahta yollar, K1 kıyı tepesi evleri. Yeni: B-N1 kazıklı balıkçı evi (yamalı tahta, ağlar).

### 8.8 Uzushiogakure Harabeleri — (17000, −5800), r 500, `uzushio_b` yok ise `poi/village_ruin.gd`
Adada yıkık köy, **girdaplarla çevrili** (denizde dönen su — mevcut girdap levhaları), girdap (うず) arması her yerde
(kırık duvarlarda kırmızı spiral). Katman: K0 kıyı, K1 yıkık terası, K2 tapınak tepesi (Uzumaki tapınağı — maske odası
kanonu, kinjutsu erişimiyle bağlı). Yeni: yıkık kırmızı-turuncu duvarlar, devrilmiş kuleler, sarmaşık.

### 8.9 Demir Kalesi (Tetsu, samuraylar) — (5040, 31320), r 700
Karlı dağda **Japon kalesi** (tenshu: 5 katlı, beyaz duvar, kıvrık siyah çatılar), taş sur basamakları (K0-K3), kale
kapısı, samuray kışlaları. Katman: kale tepeleri kendi başına katman (her kat çatısı). Atmosfer: kar, ciddi sessizlik.

---

## 9. SİMGE MEKÂNLAR (landmarks, world.json)

| Yer | Konum | Plan |
|---|---|---|
| **Sonun Vadisi** | (1200, 6000) r 900 | Mevcut vadi/şelale/heykeller korunur. Ekle: şelalenin iki yanındaki kayalara çıkan oyma basamaklar (K-1 göl → K3 heykel omuzları), göl kenarında taş adacıklar (atlama yolu), vadi kenarı orman patikası. |
| **Ölüm Ormanı (44. Alan)** | (4300, −3000) r 1400 | **Dev ağaç ormanı** (A-N1 b): 40-60 m ağaçlar, kökler yerden kemer yapar (altından geçilir, üstünde yürünür = K1), dallarda geçitler (K2), yere düşmüş dev gövdeler köprü olur. Merkezde **kule** (sınav kulesi: 5 katlı silindir, kanon), çevresi 44 kapılı tel örgü çit. Dev böcek / kaplan yok (yaratıklar ayrı iş). Atmosfer: loş yeşil ışık, toprak sisi, uzak hayvan sesleri. |
| **Nara Ormanı** | (−5600, 400) | Seyrek yaşlı ağaçlar, geyik sürüleri (wildlife), çayır açıklıkları, ilaç bitkisi bahçesi, Nara bekçi kulübesi. |
| **Gizli Şelale (Sennin)** | (−4200, −9000) | Çok basamaklı şelale (3 kademe), her kademenin göl taşı (K0-K3), şelale arkasında meditasyon mağarası, yosunlu kurbağa taş heykelleri (kurbağa = kanon mekânı Myōboku değil, şelale bölgesi). |
| **Büyük Naruto Köprüsü** | (2000, −14500) | Kanon: denizi geçen büyük köprü. Taş ayaklar, çelik/ahşap üst yapı, korkuluk; altında tekneler; ortasında yapımdan kalma iskele. |
| **Kızıl Bulut Sığınağı** | (−10000, 2600) | Akatsuki mağarası mevcut (Gofū Kekkai). Ekle: mağara önü kayalık geçit, çevrede kayalık sırt (K1-K2), gizli patikalar. |
| **Fırtına Kanyonu** | (19000, 20500) | Derin kanyon, kanyon duvarlarında şimşek izleri (yanık şeritler), dar kaya köprüler, kanyon içi K-2 tabanı. |
| **Haydut Kampı** | (6500, −4500) | Mevcut `bandit_camp.gd`; ekle: kayalık tepe üstü gözetleme, çadırlar arası ahşap platformlar (K1). |
| **Batı Sınır Karakolu** | (−8500, −5500) | Ahşap kale-karakol, gözetleme kuleleri, sınır kapısı. |
| **Arenalar** (5 adet) | world.json | Her biri kendi doğasıyla: kum düzlüğü (kum tepecikleri), kırık taş ovası (eğik taş levhalar, katmanlı), gök gürültüsü platosu (mesa tepeleri), sisli göl (sudan çıkan kayalar = adım taşları), donmuş vadi (buz plakaları). Arena = açık savaş alanı, çok katmanlı (yükseltiler, saklanma). |

---

## 10. VAHŞİ DOĞA (ülke ülke, TÜM harita)

Her ülke kendi **3-4 asset karışımı**: ağaç türü, kaya türü, yer örtüsü, atmosfer. Mevcut `vegetation.gd` / `biome.png`
dağıtımı kullanılır; Blender'dan gelen yeni ağaç/kaya modelleri biyom tablosuna eklenir. **Orman katmanlılığı**: büyük
ormanlarda (Ateş, Şelale, Ölüm Ormanı) ağaç tepe seviyesinde dal-geçitleri (ninjalar ağaçtan ağaca koşar — anime'nin
en tanıdık görüntüsü): dallar kalın (≥ 0.6 m), yatay, çarpışmalı; ağaç başına 2-3 basılabilir dal.

| Ülke | Biyom | Ağaç | Kaya / yer | Katman / özel | Atmosfer |
|---|---|---|---|---|---|
| Ateş | forest | geniş yapraklı yuvarlak kütleler (A-N1 a), yer yer dev ağaç | yosunlu yuvarlak kaya, dere | **ağaç tepesi dal yolları** yollar boyunca; dere kanyonları (K-1) | uçan yapraklar, kuş, sıcak ışık |
| Nehirler | rock | dağınık çam, söğüt (nehir) | gri kaya, nehir çakılı | kanyon ve nehir terasları | hafif sis sabah |
| Rüzgâr | desert | vaha palmiye kümeleri | kum tepeleri (yumuşak dalga), tabakalı mesa, kum oyukları | mesa tepeleri (K2), kum yarıkları (K-1) | kum akışı, sıcak titreme |
| Yağmur | rain | ölü ağaçlar, sazlık | ıslak gri kaya, göller | yarı batık harabeler | sürekli yağmur |
| Çimen | grass | tek tük büyük ağaç, mantar ağacı | yumuşak tepeler | çayır tepeleri | dalgalanan çimen |
| Taş Sınır | rock | çalı | kırık levha kaya | kayalık sırtlar | toz |
| Toprak | rock (dağ 1.0) | dağ çamı | tabakalı kaya iğneleri, mesa | **kanyon labirentleri**, kaya köprüleri | toz, rüzgâr |
| Şelale | forest | yoğun nemli orman, eğrelti | yosun, şelaleler | çok kademeli şelaleler, dev ağaçlar | nem, ışık huzmeleri |
| Ses | rice | dağınık ağaç | pirinç tarlası setleri (**teraslı tarlalar = doğal katmanlar**) | teras tarlalar yamaçta | alçak sis |
| Sıcak Su | grass | sakura, çam | volkanik kaya, sıcak su gölcükleri | onsen gölleri | buhar şeritleri |
| Don | snow | karlı köknar | kar, buz | donmuş göller | kar yağışı |
| Yıldırım | mountain | çam | dev kaya iğneleri | bulut kuşağı, köprüler | şimşek ışığı, bulut |
| Demir | snow | köknar | karlı dağ | yüksek dağ geçitleri | kar fırtınası |
| Kuzey | rock | seyrek çam | çorak taş | buzul yarıkları | soğuk rüzgâr |
| Su | swamp | mangrov | bataklık, adacıklar | **kazıklı yollar, adalar** | yoğun sis |
| Dalga | forest | kıyı çamı | kumsal, kıyı kayası | kıyı falezleri | deniz sesi, martı |
| Girdap | grass | rüzgârla eğilmiş ağaç | harabe taşları | harabe tepesi | girdap sesi |

### 10.1 Yol boyu
24 köy-köy yolu (roads.json): yol kenarında ülkeye göre farklı süs: Ateş'te taş fener + Jizō heykelciği, Rüzgâr'da kum
direkleri + deve kemik süsü (heykel değil, yol işareti taşları), Su'da kazıklı yollar, Yıldırım'da kaya merdivenli dağ yolu,
Toprak'ta kaya köprüler. Ülke sınırlarında **sınır karakolu** (8 adet POI, A-W duvar + kule).

### 10.2 POI kitleri (346 yer, `poi_builder.gd` türleri)
Her tür için Blender kiti, ülkeye göre 3 varyant (malzeme + çatı):
- **inn (14)**: yol hanı — 2 kat ahşap, avlu, ahır, fener. Katman: üst kat engawa + dış merdiven.
- **hamlet (20)**: 4-8 ev, kuyu, tarla, ambar.
- **checkpoint (8)**: kapı, kule, nöbet kulübesi, bariyer.
- **camp (70)**: çadırlar, ateş çukuru (ateş efekti var olan), erzak.
- **ruin (60)**: yıkık duvarlar, devrik sütun, sarmaşık — ülke mimarisine göre (Suna kerpiç harabe, Konoha ahşap harabe).
- **shrine (50)**: torii, küçük tapınak, taş fenerler, taş merdivenli tepe tapınağı (K1-K2).
- **tower (40)**: gözetleme kulesi (ahşap / taş), tepeye merdiven.
- **monument (30)**: dikili taş, anıt taşı (yazısız ya da jenerik kanji).
- **dock (30)**: iskele, kayıklar, ağlar.
- **onsen (24)**: kaya havuz, bambu çit, soyunma kulübesi.

---

## 11. ATMOSFER SİSTEMİ (köy + doğa ortak)
Mevcut `environment.gd` (hava, sis), `village_styles.gd` (mist_points, light_shafts), `ambience.gd` (ses), `wildlife.gd`.
Yeni / genişletme:
1. **Katmanlı sis**: köy başına `fog_layers: [{h0, h1, yoğunluk}]` — Kiri/Kumo bulut kuşağı yükseğe çıkınca altta kalır.
2. **Hava parçacığı türleri** (3B küçük mesh parçacık, kart değil): yaprak (Ateş), sakura (Konoha/Yu ilkbahar), kum (Suna),
   kar (Shimo/Tetsu/Kuzey), yağmur çizgisi (Ame), polen/ateş böceği (Kusa gece), toz (Iwa), su damlası (Kiri).
3. **Işık**: ülke başına gün ışığı rengi (Suna sıcak sarı, Kiri gri-mavi, Kumo soğuk beyaz, Ame karanlık gri, Konoha altın).
4. **Ses alanları**: şelale, çarşı, rüzgâr, deniz — konuma bağlı.
5. **Gece**: köylerde fenerler (A-L), pencerelerin bir kısmı sarı (emissive köşe rengi maskesi), Ame'de soğuk neon-beyaz.

---

## 12. UYGULAMA SIRASI (paketler — tek tek, her biri onaylı)

| # | Paket | İçerik | Kabul ölçütü |
|---|---|---|---|
| P1 | **Ortak kit 1** | A-M1, A-M2, A-M6, A-M8, A-W1, A-R3, A-P1, A-L1, A-P5 | Önizleme sayfaları onaylı; Godot'ta tek test sahnesinde merdiven çıkılıyor, çarpışma doğru |
| P2 | **Konoha B-K1 blok kiti** | 4 cephe × 2-7 kat + dükkân zemini + LOD | Onay + çekirdekte 10 blokla deneme |
| P3 | **Konoha çekirdek + Kayaaltı K1 terası** | teras duvarı, büyük merdiven, blokların yerleşimi (`layout_konoha_core.json`), çatı geçitleri | 2560 FPS ≥ eski - %10; NPC'ler merdivenden çıkıyor |
| P4 | **Hokage Kayası K3-K4** | Kaya Merdiveni, seki, seyir terası, sığınak girişi | Oyuncu yürüyerek tepeye çıkabiliyor |
| P5 | **Konoha klan / kapı / kanal** | A-Un kapısı, Uchiha duvar+bayrak, yeni klan konakları, kanal inişleri, su kulesi | — |
| P6 | **Ateş Ülkesi doğası** | yeni ağaç türleri, dal yolları, dere kanyonları | Orman FPS ölçümü (`test_forest_fps`) |
| P7 | Suna | §3 | |
| P8 | Kumo | §5 | |
| P9 | Kiri | §4 | |
| P10 | Iwa | §6 | |
| P11 | Ame | §7 | |
| P12-P20 | Küçük köyler | §8 sırası: Taki, Yu, Kusa, Oto, Tani, Nami, Shimo, Uzushio, Tetsu | |
| P21 | Simge mekânlar | §9 | |
| P22 | Diğer ülkelerin doğası | §10 | |
| P23 | POI kitleri | §10.2 | |
| P24 | Atmosfer | §11 | |

Her paketten sonra: önce-sonra görüntü (aynı açılar), FPS (yalnız FPS), exe paketinde glb'lerin varlığı, belgeye "YAPILDI".

---

## 13. TESLİM ÖNCESİ DENETİM LİSTESİ (her paket)
- [ ] Kaynak görselle yan yana sayfa var (`Ekran görüntüleri/<tarih>/<paket>_kaynak.png`).
- [ ] Hazır model / doku yok (betik üretimi). `_tmp/world_bl/<paket>/*.py` var.
- [ ] Her ulaşılabilir yüzey katı; görünmez duvar yok (`dbg_invis_probe`); merdivenler yürüyerek çıkılıyor.
- [ ] Her katmana ≥ 2 yürünebilir yol.
- [ ] Üçgen / doku bütçesi (§0.2), VRAM ölçümü (`tests/test_vram.gd`).
- [ ] Gece görünüşü (fenerler) + gündüz.
- [ ] NPC'ler yeni yollarda yürüyor (VillageLife yolları), hedef oku doğru noktayı gösteriyor.
- [ ] Yeni yazılar `en.json`'da; `python tools/i18n_extract.py` temiz.
- [ ] `python tools/gdcheck.py` temiz; köy testi BAKE_ANY olmadan.
- [ ] Belgeye "YAPILDI" + açık kalanlar.
