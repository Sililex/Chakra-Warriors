# YENİ DÜNYA — GENEL İLKELER (2026-12-15)

> Kullanıcının isteği (2026-12-15): "Önce planlama. Şehirler katmanlı (dümdüz değil, bazı binalar yukarıda, merdivenle çıkılır),
> çok çeşitli, peyzajı düzgün, Naruto evrenine uygun. Harita en baştan: dağ bayır, şelale, animedeki tarzı yakalayan ağaçlar,
> atmosfer efektleri. Her yer aynı görünmesin (eski haritada orman hep aynı, mağaralar ve efsane yolları elle yapılmadığı için
> kötü). HEDEF: her şey Blender ile elle, güzel. Asset sayısı önemli değil, köylerin HEPSİ güzel olacak. Sonra iç mekânlar:
> hepsi farklı, planlanıp asset'leri yapılacak."
>
> ChatGPT paketleri (CW02 / CW04) ve `plan/DUNYA_PLANI.md` (2026-12-14) bu belgeyle GEÇERSİZ. Onaylı Blender kütüphanesi
> (`_tmp/assets/glb`, 501 parça) KALIR; bu plan onun üstüne ekler.

## Dosyalar
| Dosya | İçerik |
|---|---|
| 00_GENEL.md | ilkeler, katman dili, kalite çıtası |
| 01_HARITA.md | kıta, ülkeler, yer şekilleri, biyom alt bölgeleri, simge yerler, mağaralar, efsane yolu mekânları |
| 02_KONOHA.md … 07_AME.md | beş büyük köy + Ame: katman planı, mahalleler, simge yapılar, peyzaj, atmosfer, asset listesi |
| 08_KUCUK_KOYLER.md | Kusa, Taki, Oto, Yu, Shimo, Tani, Nami, Uzushio, Hoshi, Tetsu, Tanzaku |
| 09_IC_MEKANLAR.md | her bina türünün iç mekânı, köye göre farkları |
| 10_ASSET_LISTESI.md | var olan + yapılacak tüm assetler, kod numarasıyla |
| 11_IS_SIRASI.md | uygulama sırası ve her adımın doğrulaması |

## 0. Katlar yerin şeklinden DOĞAR (kullanıcı 2026-12-15: "bazı binalar dedim diye saçma sapan yapma, doğal ve güzel belirle")
- Önce arazi, sonra köy. Kat = arazinin gerçek yer şekli (nehir vadisi, yamaç, kayalık sırtı, kaya iğnesi, krater duvarı).
  Bina "yukarıda" çünkü orası doğal olarak yüksek; hiçbir bina sırf çeşit olsun diye direğe / kuleye kaldırılmaz.
- Kat sınırı doğal bir şeydir: yar, nehir sekisi, kaya bandı, eski taş set. Düz arazide yapay set kurulmaz; az eğimli yerde
  köy de az katlıdır (Konoha'nın güneyi neredeyse düz, kuzeyi kayalığa doğru yükselir).
- Her katın NEDENİ yazılır: "neden burada yaşanıyor?" (su kıyısı → balıkçı / değirmen; yamaç güneşi → bahçe ve evler;
  kayalık tepesi → gözetleme, yönetim, kutsal yer; yar dibi → serin depo, atölye).
- Kat sayısı ve yüksekliği yer şeklinden okunur; plan dosyalarında her kat için "yer şekli" sütunu var.
- Geçişler insanların gerçekten yürüyeceği yerde: en kısa doğal yol (sırt üstü, dere yatağı, yar yarığı). Merdiven yar
  yarığına, rampa yamaç boyunca kıvrılır; köprü yalnız gerçekten bir boşluğun (nehir, yarık) üstünde.
- Kontrol sorusu (her köy bitince): "Bu bina neden burada, neden bu yükseklikte?" sorusunun cevabı yoksa bina oradan kalkar.

## 1. Katman dili (her köyde aynı kelimeler)
- **Kat (K0, K1, K2…)**: köyün yürünebilir yükseklik düzlemleri. K0 en alt (nehir kıyısı / vadi tabanı / liman).
  Bir köyde en az 3, büyük köylerde 4-6 kat. Katlar arası fark 6-30 m.
- **Geçiş**: katları bağlayan elle yapılmış yapı. Türler:
  - merdiven (taş / ahşap / kayaya oyulmuş; 12 basamakta sahanlık, korkuluk),
  - rampa yol (araba / yük yolu, en çok 1:8 eğim, kıvrımlı),
  - köprü (katlar arası yarığın üstünden: kemer, asma, boru köprü),
  - asansör / makara (Kumo, Iwa, Ame: kafes asansör, maden asansörü),
  - çatı yolu (bir kattan alttakinin çatısına iniş: Konoha ve Kiri'nin "çatıdan çatıya" ninja yolu).
- **Teras / set**: katın kenarını tutan duvar (taş set, kaya, ahşap kazık). Set dibinde gölgeli dar sokak, set üstünde balkon / bahçe.
- Her katın kendi **karakteri** olur (üst kat yönetim + simge, orta kat çarşı, alt kat zanaat / kıyı / yoksul mahalle…).
- Kural: köyün HİÇBİR noktasından bakınca ufuk düz bir çizgi olmamalı. Uzakta köyün üst katı ya da fon dağı görünür.

## 2. Çeşitlilik kuralları (eski haritanın hatası)
1. **Kalıp ev yok.** Her köyde ev ailesi en az 6 ana gövde × 3 çatı × 3 kat sayısı × eklentiler (balkon, depo, dükkân altı,
   çamaşır ipi, su tankı, saksı) ile birleşir. Yan yana iki ev aynı birleşim olamaz (yerleştirici denetler).
2. **Orman tek tip değil.** Her ülkenin en az 3 ayrı orman / doğa türü var (01_HARITA §4). Aynı ağaç türü bir bölgede
   en çok %40. Ağaç yaşı (fidan → dev) ve yoğunluk kümeli; açıklık, devrik ağaç, kaya, dere, yosun kümesi elle serpilir.
3. **Mağaralar elle.** Her mağara Blender'da ayrı model: giriş, en az 2 oda, bir dikey bölüm (kuyu / rampa), ışık kaynağı
   (tavan deliği, kristal, ateş), su (damla, gölcük). Hiçbir mağara aynı kalıptan çoğaltılmaz.
4. **Efsane yolu mekânları elle.** 14 yolun her biri kendi mekânında, kendi ana modeliyle (01_HARITA §7). Bugünkü
   `PathLairs` kutu salonlarının hepsi Blender modeliyle değişir.
5. **Yol kenarı boş kalmaz.** Ana yol boyunca her 300-600 m'de bir "olay": çay durağı, taş fener, sınır taşı, köprü, mezar,
   terk edilmiş kamp, çiftlik, şelale manzarası. Bunlar biyoma göre seçilir (`sig_*` ve `rural_*` setleri + yeniler).

## 3. Kalite çıtası (her asset için)
- Kaynak önce: anime karesi / wiki görseli yan yana konmadan modelleme yok (`refs/<köy>`, `köyler/`, `_tmp/kref`, naruto.fandom).
- Blender'da betikle (bpy) sıfırdan; hazır model / mağaza dokusu yok. Doku Blender'da üretilen el boyaması tarzı (onaylı kütüphane ile aynı hat).
- Çarpışma görselin kendi şeklinden (`-col` alt nesnesi). Ulaşılabilir her yüzey katı, görünmez duvar yok.
- Asılı / esnek / dönen parçalar animasyonlu (fener sallanır, bez dalgalanır, çark döner, su akar). Mantık denetimi: asset
  gerçekte nasıl işliyorsa öyle (çarkta su akar, fenerin kancası ve ışığı var).
- Önizleme: 4 açı + yakın çekim sayfası; hareketli parça varsa 60 FPS video. Kullanıcıya YALNIZ gerçek görünüşlü toplu
  sayfa gösterilir (gri maket / test sahnesi gösterilmez).
- Oyunda: 2560x1380 ölçümle, gece ve gündüz, yürüyerek merdiven çık, çatıya zıpla. VRAM: arkadaş kartı 4 GB → köy başına
  doku bütçesi 220 MB, ortak doku atlası kullanılır.

## 4. Atmosfer ortak listesi (her köy kendi karışımını seçer)
Güneş huzmesi (ağaç / bulut arası), sis kuşağı (dağ yamacında yatay), alçak bulut (Kumo), yağmur + su halkası (Ame),
kum şeridi (Suna), yaprak / sakura / momiji / ginkgo düşüşü, kelebek, ateş böceği (gece, dere kıyısı), kuş sürüsü, toz zerresi
(iç mekân ışık huzmesinde), kar, buhar (Yu kaplıcaları), şelale serpintisi + gökkuşağı. Var olan `atm_*` assetleri kullanılır,
eksikler 10_ASSET_LISTESI §ATM.
