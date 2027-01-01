# Chakra Warriors (eski adı Shinobi Yolu) — çalışma kılavuzu

Godot 4.7.2 projesi (`godot/`), GDScript. Naruto evreninde açık dünya ninja oyunu; kanon karakter yok.
Ayrıntılı kurallar ve süren işler hafıza dizininde (`MEMORY.md` dizini); burası yalnız her oturumda gereken çekirdek.

## THIS IS A PERSONAL FORK (these rules override anything below)
- Owner: Sililex. Always reply in **English**.
- `upstream` = the original game (Sokucushindo/Chakra-Warriors): fetch only, never push, open PRs or publish releases there.
- `origin` = the fork (Sililex/Chakra-Warriors). Work on `my-game`; `main` is an untouched mirror of `upstream/main`, never commit to it.
- "güncelle" does NOT publish here. Never run `tools/github_release.py`. Commit and push to `my-game` only when asked.
- "merge upstream" = `git fetch upstream` -> `git switch main` -> `git merge --ff-only upstream/main` -> `git push origin main`
  -> `git switch my-game` -> `git merge -X ignore-cr-at-eol main` (upstream mixes line endings), resolve conflicts, run `python tools/gdcheck.py`, report what changed.
- Keep merges easy: put new things in new files with small hooks into existing ones; no reformatting, renaming or tidying of
  upstream code; one commit per feature.
- Never commit Godot's automatic `.import` changes; stage files by name, not `git add -A`.
- `_tmp/` is not in git, so helpers mentioned below (`_tmp/hd.py`, `_tmp/instr.py`, `_tmp/run_ht.sh`) may not exist in this clone.

## Dizin
- `godot/scripts/` oyun kodu (`core`, `actors`, `world`, `combat`…), `godot/tests/` test betikleri, `godot/data/` veri
- `tools/` yardımcı betikler ve Godot konsol exe'si (`tools/Godot_v4.7.2-stable_win64_console.exe`)
- `_tmp/` tüm geçici dosyalar, ölçüm çıktıları, test görüntüleri (C: sürücüsüne yazma)
- `refs/` referans görseller, `Ekran görüntüleri/` kullanıcıya gösterilecek kontrol görüntüleri

## Komutlar
```bash
python tools/gdcheck.py                 # sözdizimi denetimi (~25 sn) — her .gd değişikliğinden sonra, koşudan ÖNCE
python build.py test                    # test exe
python build.py main                    # ana exe (yalnız "güncelle" denince)

# test koşusu (godot/ içinden; hd.py pencereyi ayrı Windows masaüstünde açar: ekrana gelmez, ses kapalı; 200 = süre sınırı sn)
BAKE_ANY=1 python ../_tmp/hd.py 200 ../_tmp/cikti.txt --log-file "../_tmp/test_godot.log" --path . --resolution 2560x1440 \
  -- --test=res://tests/TEST.gd

# takılma ölçümü
python _tmp/instr.py                    # her _process'i sarar; iş bitince MUTLAKA: python _tmp/instr.py off
TAG=X PROFV=1 bash _tmp/run_ht.sh       # 16 / 70 / 300 m/sn; 10 dakikayı aşar → hızları ayrı koş
```
- `BAKE_ANY=1`: Konoha kodu değişmiş olsa bile eski köy önbelleğini kullanır (açılış 47 → 7 sn). Köy yapısını / çarpışmasını
  denetleyen testlerde KULLANMA (eski köyü görürsün). Geliştirme önbelleği `_tmp/bake_dev/`, yayınlanan oyununki ayrı.
- Oyun / dünya testlerinde `--headless` YASAK (köy önbelleğini bozar). Yalnız `gdcheck` headless çalışır.
- İlk koşunun çıktısında önce `Parse Error` / `SCRIPT ERROR` ara; hatalı betikle uzun ölçüm boşa gider.
- Aynı anda tek Godot. Takılan testi 2 dakikada kes.
- FPS / performans ölçümü oyuncunun çözünürlüğünde (2560x1440 tam ekran; kullanıcının ekran görüntüleri bu boyutta, eski 1380 yanlıştı) ve oyuncunun oyunu KAPALIYKEN yapılır; 1280'de ya da iki oyun açıkken çıkan sayı yanıltır.
- Her Godot koşusunda `--log-file` ver (yukarıdaki gibi): vermezsen oyunun kayıt klasörüne yazar ve 30 dosya sınırı yüzünden
  kullanıcının oynadığı oturumun FPS kaydını siler.

## "güncelle" = yayın (UPSTREAM ONLY: do not run in this fork)
`python build.py main` → commit → `git push origin HEAD:main` → `python tools/github_release.py "notlar"`
(paketi kendisi hazırlar: `tools/make_pack.py`; launcher yalnız değişen blokları indirir. `make_zip.py` yalnız elden zip vermek için).
`launcher/sabit/` elle değiştirilmez: her yeni launcher dosyası Defender'da yeniden tanınmak zorunda kalır. Sürüm notu İNGİLİZCE, oyuncu gözüyle (iç değişken adı yok).
"güncelle" denmeden yayınlama, commit atma.

## Çalışma kuralları
1. Kullanıcıya her zaman İngilizce yaz (fork); iç değişken / işlev adı yazma, oyundaki karşılığını söyle.
2. Sorma, yap. Açık karar gerektirmeyen her şeyde kendi kararını ver, sonunda kısaca bildir.
3. Alt ajan kullanma; işi doğrudan ve sırayla yap.
4. Godot pencereleri kullanıcının ekranına gelmez: oyun testleri yalnız `_tmp/hd.py` ile açılır (`--position 9000,0` işe yaramıyor; konsol exe'sini doğrudan çağırma).
5. Küçük hata = küçük düzeltme: ölç, o değeri kare kare yazan yeri bul, yalnız onu değiştir. Çalışan pozlara / yaklaşıma dokunma.
6. Küçük düzeltmede test yağdırma: sayıyla çöz, tek kısa doğrulama.
7. Her görsel değişiklik birkaç açıdan görüntüyle, her mekanik oyun içi akışla doğrulanır; doğrulanamayanı açıkça söyle.
   "Animeye benziyor" gibi doğrulanmamış iddia yok.
8. Kaynak varsa (video / foto / wiki) önce ona bak ve onu uygula; kafadan tasarlama. Birden çok kaynak varsa ortak tasarımı çıkar.
9. Kanon önce: jutsu / klan / yol mekaniği animedeki gibi işler (şart, bedel, zayıflık). Denge için yalnız sayılar oynar;
   genel oyun kuralı kanonla çakışırsa anime kazanır.
10. Her jutsu kendine özgü görünüş ve mekanik; renk değiştirilmiş kalıp, görünür geometrik kabuk, her efekte duman yok.
    MUTLAK: hiçbir jutsu HAZIR EFEKTE dayanmaz (ortak çarpma / akış / mermi / duman, başka doğanın yardımcısı: çamura su,
    kara şimşeğe şimşek...). Görünen her şey o tekniğin kendi kodunda, kaynaktan, sıfırdan üretilir. Teslimden önce grep ile kontrol.
11. Önce oyunda o işi yapan sistemi bul ve onu kullan (yeni paralel sistem kurma).
12. Her mekanik değişiklik yapay zekâ için de geçerli (bekleme süresi, sersemletme, silah bonusu…).
13. Dünya oyuncu merkezli değil: düşman oyuncuya göre ölçeklenmez, olay kişinin gerçek yerinde olur, görev sırasında araya olay / doğuş girmez.
14. Çeşitlilik sabit listeden değil dünya verisinden; her akış uçtan uca tüm köylerde denenir.
15. Zorluk şikâyetinde ilgili sayıyı düşür; genel sınır / formül kuralı ekleme, düşmanı topluca zayıflatma.
16. İsimler Japonca romaji (jutsu, örgüt, eşya); Türkçe yalnız açıklama ve konuşmada.
17. Yeni menü seçenekleri ◀ ▶ seçici; karo / çip satırı yok.
18. Çarpışma görselin kendi şeklinden; ulaşılabilir her kaya / yapı katıdır. Görünmez duvar bırakma.
19. Vücut değiştiren teknikler gerçek kemikleri büyütür / biçimlendirir; kutu-küre el yok. Sarkan parçalar (saç, kumaş) ikincil hareketli.
20. Hazır model / doku eklenince exe paketine girdiğini doğrula (editör görür, exe görmeyebilir); arkadaşın kartı 4 GB — doku bütçesine dikkat.
21. Oyun iki dilli (Türkçe + İngilizce): oyuncuya görünen her yeni / değişen yazı (pencere, konuşma, afiş, menü, ipucu) aynı işte
   `godot/data/i18n/en.json`'a İngilizcesiyle eklenir (dosya biçimi: satır başına bir kayıt). Teslimden ve "güncelle"den önce
   `python tools/i18n_extract.py --denetle` TEMİZ olmalı (ana derleme de bunu koşar; romaji / iç yazıysa tek tek `--ic "yazı" "gerekçe"`), çeviri eşleştiricisi değiştiyse `test_lang_compose.gd`; oyunu İngilizce açıp yarım çeviri ("Bu is now...") kalmadığına bakılır.

22. Blender'dan çıkan HER model malzeme başına tek parça (pencere/çerçeve/kiremit ayrı nesne yasak); ayrı kalan yalnız animasyonlu,
   yaprak/bitki, saydam ve çarpışma. Performansı oyun içinde parça silerek / görünme sınırıyla bina gizleyerek yamama.
   Performans değişikliği exe'ye girmeden önce 2560x1440'de FPS ölçülür.

23. SORUN KAYNAĞINDA ÇÖZÜLÜR: hata nerede doğuyorsa (Blender çıkışı, model, veri, plan) orada düzeltilir; oyun koduna
   sonradan telafi yaması (çalışırken birleştirme, gizleme, silme, renk düzeltme) yazılmaz. Önce "bu sorun nerede doğuyor?" sorusu,
   cevap oyun dışındaysa oyun koduna dokunma.

24. HARİTA DOĞAL ARAZİ + ELLE KANON YERLER (kullanıcı kararı 2026-12-20; 1580 parseli tek tek elle yapmak yerine):
   - Arazi bütün dünyada su aşınmasından: `plan/dogal.py` (~7 dk, ülke başına kuvvet / sev / tavan tabloları) → kumul `plan/kumul.py` →
     bitki, dere, kaya `plan/parsel.py` (~25 dk, 2315 kare). Her ülkenin kendi arazi kuvveti ve hissi var; her yer orman değil.
   - Sebepsiz eşya yok: yabani karede yalnız arazi + bitki; köprü yalnız yol dereyi kesince; yol vadi tabanından geçer; dik yamaçta ağaç yok.
   - Animedeki önemli yerler ve köy çevreleri elle: `plan/parseller/pNN_ad.py` (kalite ölçüsü Konoha kapısının önündeki vadi ve Saklı Orman),
     önce anime referansı, kopya tasarım yok, deftere satır (`plan/parseller/DEFTER.md`).
     Yaz: `python plan/parsel.py --el` → `python plan/parsel_el_yaz.py` (yalnız o kareler değişir).
   - Kontrol: `_tmp/sehir/ulke_nokta.py` her ülkeden bakış noktası verir → `_tmp/sehir/nokta.sh` ile oyun görüntüsü (kullanıcı oynarken değil) →
     OYUN etiketli, kalan eksikleri yazan görüntü kullanıcının ekranında açılır (`tools/goster.py`).

25. EFEKT TARZI = MODERN (kullanıcı kararı 2026-12-24: "kuralı kaldır, güzel görünmüyor"; eski "katı ve net, bulanık yok" kuralı KALKTI):
   beyaza yakın parlak öz → renge dönen yumuşak kenar, ışıma, zemine vuran ışık, çarpmada kıvılcım / çatlak / kalan iz. Yarı saydam katman,
   yumuşak geçiş ve gerektiğinde duman SERBEST. Şekiller bizim kendi tasarımımız; hazır paket / başka oyunun efekti kopyalanmaz.
   Teslimden önce oyun içi yakın video.

26. JUTSU = SAVAŞ ALANINI DEĞİŞTİREN ARAÇ (kullanıcı kararı 2026-12-21: "kural öyle olsun, kanona uyacağız"): jutsu "yaklaş-vur-hasar-belki
   sersemlet" kalıbı değil. Yarattığı şey (su, ateş, duvar, çamur, sis, buz, krater) SAYAÇLA DEĞİL KENDİ DOĞASIYLA biter: su akar, çukura dolar,
   dakikalarca kalır, ateşle buharlaşır; ateş yakıt bitince ya da suyla söner; duvar kırılana dek durur; sis rüzgârla dağılır.
   (Bu, yaratılan şeyin ömrü içindir; ATIŞ beklemesi vardır, aşağıya bak.) Büyük teknik = uzun mühür, çok chakra. Jutsular çarpışır
   (çok chakra kazanır), birbirini besler (ıslak + şimşek, ateş + rüzgâr), dünya şartı ister (büyük Suiton su ister, Doton yer ister).
   Hepsi yapay zekâ için de aynı. Bu madde chakra sistemiyle (C = yoğurma, dövüşte dolum yok, bitince candan yer, kontrol bedeli belirler,
   düşman kendi chakrasıyla; hafıza chakra-system-rework) ve güç sistemiyle (güç dövüşten, S rütbe en az Güç 150, rütbeler kanondan,
   hafıza power-balance-feedback) BİRLİKTE tek iş olarak uygulanır.
   ATIŞ BEKLEMESİ GERİ GELDİ (kullanıcı kararı 2026-12-30: "cooldown olmaması oyunu bozmuş"): süre = rütbe x dal ustalığı x o tekniği kaç kez attığın.
   C chakra DOLDURMAZ (yalnız meditasyon); dolumu chakra kontrolü belirler, dövüşten uzaklaşınca yavaş yavaş hızlanır; değen düz vuruş chakra getirir.
   Havuz klana göre (`data/clans.json` reserve / regen). Yeni jutsu küçük başlar, 10-25 atışta tam boya gelip basılı tutma açılır.

27. BLENDER = 60 FPS (kullanıcı kararı 2026-12-22): Blender'dan çıkan her efekt / animasyon oyunda 60 kare/sn oynar (15 kare/sn "ağır çekim");
   kit parca() anahtar kareler arasını 1/60 sn ara karelerle doldurur. Dosya boyutu bunun için sorun sayılmaz.

28. HER ÖNEMLİ MEKANİK HOW TO'YA (kullanıcı kararı 2026-12-25: "böyle önemli mekanikler nasıl çalıştığı falan, onları how to ya ekle, kural
   olarak koy bunu"): yeni ya da değişen her önemli mekanik AYNI İŞTE oyunun rehberine (how to) kart olarak girer ya da var olan kartı güncellenir:
   ne işe yarar, nasıl başlar, neye bağlı, bedeli / kaybetme yolu, hangi tuş / pencere. Türkçe + İngilizce
   (`godot/data/howto/board_tr.json`, `board_en.json`; Türkçe yazma yolu `_tmp/howto/tr_yaz.py`). Kartı olmayan mekanik bitmiş sayılmaz.

29. KIYAFETTEKİ KÖY PLAKASI = OYUNCUNUN KÖYÜ (kullanıcı kararı 2026-12-29: "bizim oyundaki köy neyse onun logosu gelsin", "kural olarak da koyalım"):
   kıyafetin üstündeki alın bandı tipi metal plaka (kemer, göğüs, pazı, ön kol) modelde BOŞ yapılır; işareti oyun, alın bandının kullandığı
   aynı köy işaretinden giyenin köyüne göre koyar (köy değişince değişir, kaçakta çizik). Yeni işaret çizilmez, modele sabit işaret gömülmez.
   Küçük kemer / kayış tokasına konmaz. Yeni plakalı set eklenince plaka listesine yazılır (`python plan/blender/kiyafet/plaka.py`). NPC için de aynı.

## Tuzaklar
- Dosyalar CRLF; betikle yamalarken satır sonunu koru.
- `PackedStringArray.any()` yok → `Array(...)` ile sar. İş parçacığında `surface_get_arrays` çöker → köşe dizilerini önbellekten ver.
- Paketli diziler paylaşılır; önbellekten verirken derin kopya.
- `character_model.gd` içinde `PROF` korumalı geçici satırlar var (PROFA, PROFB, PROFG, DBG*): zararsız, o dosyada iş yaparken temizlenebilir.
