# Katon planı

Her jutsu kendi Blender betiğinden (plan/blender/katon/), kendi akışıyla. Ortak olan yalnız araçlar: alev_akisi.py (parçacık → alev yüzeyi), kare oynatıcı, çekim betiği.
## KURAL: görüntü ekranda açılmadan önce iki denetim (bütün elementler için)

1. **Referansla yan yana** (`hepsi.py cikti.png ref id...`): tekniği tanıyan özellik duruyor mu? Hayalet hayalet, kül kül, kızıl kızıl kalır. Madde (saydamlık, renk, kalınlık, kenar, akış) kaymışsa önce düzelt.
2. **Biten öteki jutsularla yan yana** (`hepsi.py cikti.png`, yazısız): aynı maddenin başka şekli mi? Öyleyse düzelt. Her jutsunun maddesi `madde.py`'de, yüzeyi `shader_uret.py`'de.

Referanstan bilerek ayrılınan yer sayfanın üstüne tek satırla yazılır.

Durum: [B] Blender bitti · [K] koda bağlandı · [O] oyunda denendi. Durumu durum.json'dan üretir: `python plan/blender/katon/plan_yaz.py`.

## Grup 1 · Ağızdan üflenenler

- **Gōkakyū** `katon_goukakyuu` [B][K][O] · 2,8 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 0:20, 8:03; fandom Grandfire_Ball, Obito; Storm 4
  Animede: Ağızdaki ince kamadan şişen, sarı çekirdekli dev top. Ayıran / yorum: Tek dev kuyruklu top, yerden yelpaze gibi açılan patlama.
- **Endan** `katon_endan` [B][K][ ] · 1,2 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 1:01; meta_v9 9:13
  Animede: Ağızdan çıkıp hedefte üçgen gibi genişleyen yırtık alev püskürtüsü. Ayıran / yorum: Topu yok: kısa, sert, kenarı lime lime tek soluk; duvara çarpınca yassılır.
- **Dai Endan** `katon_dai_endan` [B][K][ ] · 2,2 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 1:11, 6:26
  Animede: Koridoru dolduran, önü yuvarlak, gövdesi pürüzsüz iri alev sütunu. Ayıran / yorum: Yağ koyuluğunda: ağır ağır kabaran, altından yanık yağ damlayan kalın gövde.
- **Gōen** `katon_goen_no_jutsu` [B][K][ ] · 2,4 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 3:37
  Animede: Yukarıdan perde gibi dökülen, yan yana iri alev kolları. Ayıran / yorum: Yan yana 7-9 kol ayrı ayrı iner, yere değince birleşip akar.
- **Gamayu Endan** `gamayu_endan` [B][K][ ] · 2,6 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 5:09
  Animede: Yağ jetinin tutuşmasıyla önü kabaran sarı alev seli. Ayıran / yorum: Önce parlak yağ ipi, sonra üstünde koşan tutuşma; yerde yanan yağ gölü.

## Grup 2 · Ejderler

- **Karyū Endan** `katon_karyuu` [B][K][ ] · 2,4 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 5:36; refs/auto
  Animede: Çatıyı yalayan, yere yakın iki-üç kollu alev nefesi; ucu ejder ağzı. Ayıran / yorum: Gövdesi kıvrılan yelesi alevden tek ejder, hedefe dalarken çenesi açılır.
- **Gōryūka** `katon_goryuka_no_jutsu` [B][K][ ] · 3,0 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 2:42
  Animede: Krater ağzından göğe püsküren, boynuzlu iri ejder başları. Ayıran / yorum: 3-4 iri baş sırayla havaya kalkıp tepeden iner; her başın arkasında kalın alev boyun.
- **Ryūen Hōka** `katon_ryuen_hoka_no_jutsu` [B][K][ ] · 2,6 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 0:49
  Animede: Üçgen dişli, yuvarlak gözlü, kısa kuyruklu çok sayıda ejder başı. Ayıran / yorum: Sürü: 8+ küçük baş farklı yollardan gelir, çarpınca yıldız gibi dağılır.
- **Karyūdan** `katon_karyudan` [B][K][ ] · 1,8 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 6:38
  Animede: Ağızdan çıkan mavi-beyaz köklü ince ışın, ileride dev alev diline açılır. Ayıran / yorum: Kökü mavi; çift sarmal iki alev birbirine dolanıp tek kafada birleşir.
- **Ryūka** `katon_ryuka` [B][K][ ] · 1,8 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 5:52
  Animede: Tel boyunca koşan alev; uçta iri, lobları olan patlama. Ayıran / yorum: İnce tel üstünde ileri doğru kalınlaşan alev; hedefte çiçek gibi açılır.

## Grup 3 · Çoklu mermiler

- **Hōsenka** `katon_housenka` [B][K][ ] · 1,8 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 5:02
  Animede: Yassı, uzun kuyruklu birkaç turuncu alev mermisi, ayrı yaylarda. Ayıran / yorum: Her biri balsam tohumu gibi önce dışa açılır, sonra hedefe kıvrılır.
- **Hōsenka Tsumabeni** `katon_hosenka_tsumabeni` [B][K][ ] · 2,0 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 4:12
  Animede: Havada çiçek gibi açılan, içinde şuriken olan alev kancaları. Ayıran / yorum: Dönen şuriken her alevin içinde görünür; alev pençe gibi geriye kıvrılır.
- **Gōenka** `katon_goenka` [B][K][ ] · 3,0 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 3:12
  Animede: Sisli gökten inen çok sayıda iri top; yere değen taç yaprağı gibi açılır. Ayıran / yorum: Yerdeki patlama çok katlı alev çiçeği (alevden yaprak dizileri).
- **Homuranagase** `katon_homuranagase` [B][K][ ] · 1,6 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 6:08 (bölüm adı Flaming Meteors)
  Animede: Kaçarken elden atılan, çevresi loblu iri sarı top. Ayıran / yorum: Kısa kavisli el atışı; arkasında üç telli kıvılcım kuyruğu.
- **Homura Ryūsei** `katon_homura_ryusei` [B][K][ ] · 3,0 sn · kaynak: ayrı kaynak yok (Homuranagase ile aynı görsel)
  Animede: Göğe çıkan alev göktaşı yağmuru olarak iner. Ayıran / yorum: Özgün: içi kor kaya, dışı uzun alev; düşünce krater halkası.

## Grup 4 · Alan ve duvar

- **Gōka Mekkyaku** `katon_goka_mekkyaku` [B][K][ ] · 3,2 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 0:00
  Animede: Ufku kaplayan alev dalgası, içinde kıvrık ejder ağzı gibi girdaplar. Ayıran / yorum: Kıyı dalgası gibi tepesi öne devrilen alev duvarı.
- **Gōka Messhitsu** `katon_goka_messhitsu` [B][K][ ] · 3,2 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 3:50
  Animede: Tek jetten yayılıp ormanı kaplayan kızıl deniz. Ayıran / yorum: Duvar değil taban: yerden kabaran, kök gibi dallanan kızıl alev denizi.
- **Enryūheki** `katon_enryuheki` [B][K][ ] · sürekli sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 6:32
  Animede: Yerden halka olup ikiliyi çevreleyen dolgun alev çemberi. Ayıran / yorum: Çemberi gerçek bir alev ejderi çizer, kuyruğunu ısırınca duvar kalkar.
- **Kaenbu** `katon_kaenbu` [B][K][ ] · 2,6 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 5:23
  Animede: Gaz bulutu tutuşur: boynuz gibi kıvrılan alev kolları. Ayıran / yorum: Önce ince puslu ısı, sonra içten dışa zincirleme tutuşma.
- **Bakufū Ranbu** `katon_bakufu_ranbu` [B][K][ ] · 3,2 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 2:19
  Animede: Gökte sarmal alev halkaları, sonra disk, çarpınca yelpaze gibi uzun kollar. Ayıran / yorum: Galaksi gibi dönen disk yere iner, 8 uzun kola ayrılır.

## Grup 5 · Hortum ve bağ

- **Gōka Senpū** `katon_goka_senpu` [B][K][ ] · 3,0 sn · kaynak: refs/auto (Great Fire Whirlwind), fandom görseli
  Animede: Çok parçalı dev alev kasırgası. Ayıran / yorum: İki katlı: içte hızlı sarı boru, dışta ağır kızıl kollar.
- **Kaen Senpū** `katon_kaen_senpu` [B][K][ ] · 2,0 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 2:58
  Animede: Gül gibi sarmal yapraklı dönen alev topu, kollar savurur. Ayıran / yorum: Beden çevresinde gül biçimli dönen disk, kollar spiral açılır.
- **Hobaku-en** `katon_hobaku_en` [B][K][ ] · 2,4 sn · kaynak: refs/auto, fandom Flame_Capture
  Animede: Parlak sarı alev ipi yılan gibi dolanıp bağlar. Ayıran / yorum: İp hedefe üç tur dolanır, düğüm yerinde parlar.
- **Enben** `katon_enben` [B][K][ ] · 1,2 sn · kaynak: kaynak yok (fandom sayfası yok)
  Animede: Elden çıkan uzun esnek alev kırbacı. Ayıran / yorum: Özgün: örgülü iki alev lifi, uçta şaklama kıvılcımı, yay izinde kısa perde.
- **Beni Jigumo** `katon_beni_jigumo` [B][K][ ] · sürekli sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 1:35
  Animede: Yerde örümcek gibi yayılan çizgiler, sonra duvar gibi alev. Ayıran / yorum: Kor çizgileri ağ örer; basılan göz sırayla parlar.

## Grup 6 · Yer altı, fırın, kül

- **Enshin Bakuha** `katon_enshin_bakuha` [B][K][ ] · 2,6 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 7:51
  Animede: Yerden fırlayan kızgın kayalar, sarı ışık, geride derin çukur. Ayıran / yorum: Yer önce çatlaktan parlar, göbek kabarır, sütun patlar.
- **Suyaki** `katon_suyaki` [B][K][ ] · 3,0 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 1:49
  Animede: Kubbe fırının ağzından görünen alev; çamur çatlayıp pişer. Ayıran / yorum: Hedef çevresinde toprak fırın, ağzından alev soluğu.
- **Hiuchi Yagura** `katon_hiuchi_yagura` [B][K][ ] · 2,6 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 7:36
  Animede: Alev direği + çevresinde parlak halkalar, alevden canavar. Ayıran / yorum: Alevden kafes kule, tepesinde aslan başı belirir.
- **Haisekishō** `sarutobi_haisekisho` [B][K][ ] · 2,8 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 1:19
  Animede: Gri kül bulutu, diş çakması, karnabahar gibi sarı patlama. Ayıran / yorum: Tutuşma bulutun içinden damar damar yürür.
- **Haijingakure** `katon_haijingakure_no_jutsu` [B][K][ ] · sürekli sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 4:47
  Animede: Kor benekli boğucu kül perdesi. Ayıran / yorum: Külün içinde nabız gibi atan kor damarları.

## Grup 7 · Damga ve hayalet

- **Tenrō** `katon_tenro` [B][K][ ] · 1,6 sn · kaynak: refs/auto, fandom Tenrou1-2
  Animede: Göğse basılan avuç, kızıl damga parlaması. Ayıran / yorum: Damga göğüste alev harfleri olarak yazılır, sonra içe çekilir.
- **Gōka Tenrō** `katon_goka_tenro` [B][K][ ] · 2,6 sn · kaynak: fandom Great_Fire_Heavenly_Prison
  Animede: Damgayla bütün bedenin alev alması. Ayıran / yorum: Alev damgadan uzuvlara damar gibi yayılır, sonra bedeni sarar.
- **Onidōrō** `katon_onidoro` [B][K][ ] · 3,4 sn · kaynak: fandom Firephantom2
  Animede: Havada süzülen, oni yüzlü hayalet alevler. Ayıran / yorum: Boynuzsuz, yalnız yüz; yarı saydam kızıl, çizgileri parlak, üstü aleve karışır.
- **Karura** `katon_karura` [B][K][ ] · 2,6 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 2:05
  Animede: Üç kızıl ışın birleşip sivri gagalı kızıl kuş / ejder başı olur. Ayıran / yorum: Üç ışın örülüp kanat açar (kuş kalır); yassı, neredeyse düz kırmızı boya, sarı yok.
- **Hikakure** `katon_hikakure` [B][K][ ] · sürekli sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 4:05
  Animede: İnsan boyunda durgun alev, içinde saklanan beden. Ayıran / yorum: Beden yukarıdan aşağı aleve dönüşür, geriye ısı titremesi kalır.

## Grup 8 · Küçükler

- **Enshōdan** `katon_enshodan` [B][K][ ] · 1,6 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 6:20; refs/auto
  Animede: Havada ağızdan atılan, kuyruklu, hücreli sarı mermiler. Ayıran / yorum: Tırmanır, tepede bir an asılı kalır, dalar.
- **En'arare** `katon_enarare` [B][K][ ] · 2,0 sn · kaynak: video: _tmp/yt/katon.mp4 (pAnZzrPdQkA) 7:15
  Animede: Tavandan inen ok biçimli ince alevler. Ayıran / yorum: İki uçlu ok alevler yere saplanıp kısa süre yanar.
- **Kibaku Enjin** `katon_kibaku_enjin` [B][K][ ] · 3,0 sn · kaynak: meta c5_1463duhAlUw 0:46 (Hanzō); refs/auto
  Animede: Yere dizili patlayıcı kâğıt halkası, ardından alev sütunları. Ayıran / yorum: Kâğıtlar halka sırasıyla tutuşur, içe doğru kapanır.
- **Tenka** `katon_tenka` [B][K][ ] · 1,4 sn · kaynak: kaynak yok (fandom sayfası yok)
  Animede: Hedefin yeri bir anda tutuşur. Ayıran / yorum: Özgün: önce yerde ateş-mühür noktası, sonra aşağıdan sarmal yukarı tek alev.

## Grup 9 · Adı Katon olmayanlar 1

- **Bashōsen: Hi no Maki** `bashosen_hi_no_maki` [B][K][ ] · 2,4 sn · kaynak: _tmp/katon/b/bashosen_5.png
  Animede: Yeri kaplayan, kendi üstüne kıvrılan alev nehri. Ayıran / yorum: Yay biçimli tek dev nehir, içinde sarı girdap çizgisi.
- **Goton Dairendan** `goton_dairendan_no_jutsu` [B][K][ ] · 1,8 sn · kaynak: refs/auto
  Animede: Beş doğa aynı hedefte. Ayıran / yorum: Ateş, rüzgâr, su, şimşek, toprak beş ayrı madde.
- **Kimen no Bakuen** `kimen_no_bakuen` [B][K][ ] · 1,9 sn · kaynak: refs/auto
  Animede: Kakuzu maskelerinin ateş ve rüzgârı. Ayıran / yorum: İki ak kil maske kara iplikle; rüzgâr halkaları patlamayı sarar.
- **Uzusenpūhi** `uzusenpuhi_no_jutsu` [B][K][ ] · 1,9 sn · kaynak: refs/auto
  Animede: Alev perdesi yumrukla fırtınaya döner. Ayıran / yorum: Dingin perde, sonra dümdüz ak-sarı tarama çizgileri.
- **Fūton: Gamayu Endan** `futon_gamayu_endan` [B][K][ ] · 2,0 sn · kaynak: kare yok (fandom yazısı)
  Animede: Yağ + rüzgâr + ateş. Ayıran / yorum: Esmer yağ topağı, ak rüzgâr burgusu, yağlı alev.
- **Senpō: Goemon** `senpo_goemon` [B][K][ ] · 1,8 sn · kaynak: refs/yasli_kurbaga, refs/fx/senpo_goemon
  Animede: Omuzdaki iki yaşlı kurbağa, kaynar yağ seli. Ayıran / yorum: Üç ağızdan üç madde; kurbağalar kendi Blender modeli.
- **Gokashin'ensen** `senpo_gokashin_ensen` [B][K][ ] · 1,9 sn · kaynak: _tmp/katon/b/gokashin_2.png
  Animede: Arkada göğe yükselen ak-sarı alev duvarı. Ayıran / yorum: Beş dev taç yaprağı, ucu göğe kıvrık.
- **Uchiha Kaenjin** `uchiha_kaenjin` [B][K][ ] · 7,5 sn · kaynak: refs/auto
  Animede: Kızıl kare perde bariyeri. Ayıran / yorum: Arkası görünen kan kızılı dört perde.
- **Higasa no Mai** `uchiha_ryu_higasa_no_mai` [B][K][ ] · 0,8 sn · kaynak: refs/fx/uchiha_ryu_higasa_no_mai
  Animede: Güneş halesi yayı. Ayıran / yorum: Keskin yay ve ince ikinci hâle.

## Grup 10 · Adı Katon olmayanlar 2

- **Kumo-ryū Kaengiri** `kumo_ryu_kaengiri` [B][K][ ] · 1,3 sn · kaynak: refs/auto
  Animede: Geniş, yumuşak sarı alev halkası. Ayıran / yorum: Ak kesik + içi boş sapsarı halka.
- **Tenrō Kaken** `tenro_kaken` [B][K][ ] · 1,6 sn · kaynak: kare yok
  Animede: Mavi girdaptan alev kılıcı. Ayıran / yorum: Kökü mavi, kurt dişi gibi tırtıklı kılıç.
- **Sanmai no Shinka** `sanmai_no_shinka` [B][K][ ] · 12 sn · kaynak: refs/auto
  Animede: Ak-sarı, kızıl kabaran gerçek ateş. Ayıran / yorum: Önü açık manto, sırtta üç tepe.
- **Genjutsu: Rinka** `genjutsu_rinka` [B][K][ ] · 3,2 sn · kaynak: refs/auto
  Animede: Alevden kaslı, kurt başlı iblis. Ayıran / yorum: Kas ve yüz hatları çizgili altın gövde.
- **Byōen Hōka** `byoen_hoka` [B][K][ ] · 3 sn · kaynak: refs/auto
  Animede: Matatabi ağzından benekli turuncu top. Ayıran / yorum: Turuncu top, mavi alev kuyruk, yerde mavi halka.
- **Nezumi Kedama** `nezumi_kedama` [B][K][ ] · 1,5 sn · kaynak: refs/auto
  Animede: Mavi alev içinde kara, benekli fare. Ayıran / yorum: Kara dikenli kıl yumağı, saydam mavi kılıf.
- **Sōtō Kaenken** `kuchiyose_sototo_kaenken` [B][K][ ] · 1,6 sn · kaynak: kare yok
  Animede: Hōzuki bekçi köpeği çağrısı. Ayıran / yorum: Alev dişleri çene gibi kapanır; gerçek çağrı, eski mühür.

## Kapsam dışı (yapılmadı)

- Amaterasu / Enton (siyah alev): amaterasu, amaterasu_entenka, amaterasu_zanka, enton_kagutsuchi, enton_yasaka_no_magatama, enton_honoikazuchi, enton_kagutsuchi_no_tsurugi, susanoo_kagutsuchi_no_yumiya
- Gudōdama / Rikudō: gudodama, gudokasa, bocho_gudodama, gudo_jiu_hikari, zangetsu
- Susanoo (ayrı yenilemede yapılacak, dokunulmadı): susanoo_kaien, susanoo_gokakyu
