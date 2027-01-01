class_name FightingStyles
extends RefCounted
## Dövüş tarzları: silahsızken düz vuruş kombosu klan/yol/bijūya göre değişir (KeyedCombos anahtar kombosu "style_<id>").
## Oyuncu Ustalık sekmesinde ◀ ▶ ile seçer (profile "fight_style"); düşman/NPC klanının tarzıyla dövüşür (aynı kombo, aynı etkiler).
## Kaynak: "clan:<id>" (o klandan olmak), "path:<id>" (yolda ilerlemek), "jin:<bijū>" (jinchūriki), "eye:<göz>",
## "kg:<doğa>" (klansız kekkei genkai: kan soyu, Jinton usta-çırak, Mokuton hücre nakli — doğa bedende uyanmışsa).

## range: "yakın" / "orta" / "uzak" (animeye göre); stop: düşmanın rakibe yanaştığı mesafe (uzakçı yanaşmaz, oradan atar)
const STYLES := {
	"juken": {"name": "Jūken — Yumuşak Yumruk", "key": "style_juken", "src": "clan:hyuga", "range": "yakın", "stop": 1.6,
		"desc": "Seri el: dibine girer, kısa ve hızlı vuruşlarla kilitler. 9 vuruş; bitiriş karına saplama, rakibi sersemletir."},
	"akimichi": {"name": "Baika Kenpō — Akimichi", "key": "style_akimichi", "src": "clan:akimichi", "range": "yakın", "stop": 1.6,
		"desc": "Ağır: az ama ezici vuruş, hafif darbede durmaz. 3 vuruş; bitiriş itme tekmesi, rakibi uzağa savurur."},
	"inuzuka": {"name": "Shikyaku — Dört Ayak", "key": "style_inuzuka", "src": "clan:inuzuka", "range": "yakın", "stop": 1.6,
		"desc": "Seri el: dibine girer, kısa ve hızlı vuruşlarla kilitler. 7 vuruş; bitiriş alçak süpürme, rakibin ayağını yerden keser."},
	"kaguya": {"name": "Shikotsumyaku Dansları — Kaguya", "key": "style_kaguya", "src": "clan:kaguya", "range": "yakın", "stop": 1.6,
		"desc": "Tekmeci: uzun menzilli, dönen tekmeler, havada en çok sürdüren. 5 vuruş; bitiriş dönerek geri tekme, rakibi havaya uçurur."},
	"uchiha": {"name": "Uchiha-ryū — Taijutsu", "key": "style_uchiha", "src": "clan:uchiha", "range": "yakın", "stop": 1.6,
		"desc": "Saf taijutsu, jutsu yok: Sharingan'ın okuduğu açığa karşılık — öndeki elle ters yumruk (Mikiri Uraken), karşılık direkti, arka bacakla yan tekme, böğre döner tekme, sert geri tekme; bitiriş Shishi Rendan'ın topuk inişi (Shishi Otoshi) rakibi yere serer."},
	"hozuki": {"name": "Suika — Hōzuki", "key": "style_hozuki", "src": "clan:hozuki", "range": "yakın", "stop": 1.6,
		"desc": "Tekmeci: uzun menzilli, dönen tekmeler, havada en çok sürdüren. 6 vuruş; bitiriş itme tekmesi, rakibi uzağa savurur."},
	"aburame": {"name": "Kikaichū — Aburame", "key": "style_aburame", "src": "clan:aburame", "range": "yakın", "stop": 1.6,
		"desc": "Karşılayıcı: az ve isabetli vurur, arada açık vermez. 4 vuruş; bitiriş karına saplama, rakibi sersemletir."},
	"jugo": {"name": "Senninka — Jūgo", "key": "style_jugo", "src": "clan:jugo", "range": "yakın", "stop": 1.6,
		"desc": "Ağır: az ama ezici vuruş, hafif darbede durmaz. 4 vuruş; bitiriş aparkat, rakibi havaya uçurur."},
	"yuki": {"name": "Hyōton — Yuki", "key": "style_yuki", "src": "clan:yuki", "range": "yakın", "stop": 1.6,
		"desc": "Tekmeci: uzun menzilli, dönen tekmeler, havada en çok sürdüren. 7 vuruş; bitiriş yüksek döner tekme, rakibi sersemletir."},
	"sabaku": {"name": "Suna — Sabaku", "key": "style_sabaku", "src": "sand:suna", "range": "yakın", "stop": 1.6,
		"desc": "Denge bozan: gövdeye girer, ayağını keser, yere serer. 3 vuruş; bitiriş topuk inişi, rakibi yere çakar."},
	"sakin": {"name": "Sakin — Altın Kum (Rasa)", "key": "style_sakin", "src": "sand:sakin", "range": "yakın", "stop": 1.6,
		"desc": "Ağır: az ama ezici vuruş, hafif darbede durmaz. 3 vuruş; bitiriş itme tekmesi, rakibi uzağa savurur."},
	"satetsu": {"name": "Satetsu — Demir Kum (Üçüncü Kazekage)", "key": "style_satetsu", "src": "sand:satetsu", "range": "yakın", "stop": 1.6,
		"desc": "Ağır: az ama ezici vuruş, hafif darbede durmaz. 5 vuruş; bitiriş alçak süpürme, rakibin ayağını yerden keser."},
	"uzumaki": {"name": "Kongō Fūsa — Uzumaki", "key": "style_uzumaki", "src": "clan:uzumaki", "range": "yakın", "stop": 1.6,
		"desc": "Seri el: dibine girer, kısa ve hızlı vuruşlarla kilitler. 7 vuruş; bitiriş aparkat, rakibi havaya uçurur."},
	"yotsuki": {"name": "Raiton Nintai — Yotsuki", "key": "style_yotsuki", "src": "clan:yotsuki", "range": "yakın", "stop": 1.6,
		"desc": "Ağır: az ama ezici vuruş, hafif darbede durmaz. 6 vuruş; bitiriş topuk inişi, rakibi yere çakar."},
	"yilan": {"name": "Sen'eijashu — Yılan Taijutsu", "key": "style_yilan", "src": "path:yilan", "range": "yakın", "stop": 1.6,
		"desc": "Orochimaru'nun esnek bedeni (Jūnan Kaizō), yılan yok: alçak, kıvrılan gövdeyle açık elle karına saplama (Hebi Kiba), kamçı kroşe, yay çizen dış tekme, böğre döner tekme, geri dönerek kamçı tekme; bitiriş akrobatik Ōja-geri rakibi uçurur."},
	"gama": {"name": "Gama Sennin — Kurbağa", "key": "style_gama", "src": "path:gama", "range": "yakın", "stop": 1.6,
		"desc": "Denge bozan: gövdeye girer, ayağını keser, yere serer. 4 vuruş; bitiriş topuk inişi, rakibi yere çakar."},
	"chidori": {"name": "Chidori — Şimşek Kılıcı", "key": "style_chidori", "src": "path:chidori", "range": "yakın", "stop": 1.6,
		"desc": "Tekmeci: uzun menzilli, dönen tekmeler, havada en çok sürdüren. 5 vuruş; bitiriş aynı bacakla çift tekme, rakibi havaya uçurur."},
	"hiraishin": {"name": "Hiraishin — Uçan Yıldırım", "key": "style_hiraishin", "src": "path:hiraishin", "range": "yakın", "stop": 1.6,
		"desc": "Karşılayıcı: az ve isabetli vurur, arada açık vermez. 4 vuruş; bitiriş topuk inişi, rakibi yere çakar. Vuruşlar arasında rakibin arkasına ya da yanına geçer."},
	"tip": {"name": "Iryō Ninjutsu — Şifacı", "key": "style_tip", "src": "path:tip", "range": "yakın", "stop": 1.6,
		"desc": "Ağır: az ama ezici vuruş, hafif darbede durmaz. 3 vuruş; bitiriş topuk inişi, rakibi yere çakar."},
	"kakuzu": {"name": "Jiongu — Toprak Kini", "key": "style_kakuzu", "src": "path:kakuzu", "range": "yakın", "stop": 1.6,
		"desc": "Ağır: az ama ezici vuruş, hafif darbede durmaz. 4 vuruş; bitiriş geri tekme, rakibi uzağa savurur."},
	"jashin": {"name": "Jashin Ayini", "key": "style_jashin", "src": "path:jashin", "need_item": "uc_tirpan", "range": "yakın-orta", "stop": 3.0,
		"desc": "Hidan'ın yolu: kabloyla fırlayıp geri dönen üç bıçaklı tırpan ve kara mızrak rakibin kanını alır, tırpan savuruşu çevreyi biçer; kan aldıysan ayağınla Jashin çemberini çizersin — çemberdeyken kendi bacağına ve kalbine sapladığın mızrağın yarasını lanetli rakip alır (kendi canından bedel)."},
	"hachibi": {"name": "Hachibi — Ritim ve Mürekkep", "key": "style_hachibi", "src": "path:hachibi", "range": "yakın", "stop": 1.6,
		"desc": "Tekmeci: uzun menzilli, dönen tekmeler, havada en çok sürdüren. 6 vuruş; bitiriş aynı bacakla çift tekme, rakibi havaya uçurur."},
	"silah": {"name": "Buki Kuchiyose — Silah Ustası", "key": "style_silah", "src": "path:silah", "range": "yakın", "stop": 1.6,
		"desc": "Tekmeci: uzun menzilli, dönen tekmeler, havada en çok sürdüren. 6 vuruş; bitiriş alçak süpürme, rakibin ayağını yerden keser."},
	"jin_shukaku": {"name": "Shukaku — Kum Canavarı", "key": "style_jin_shukaku", "src": "jin:shukaku", "range": "yakın", "stop": 1.6,
		"desc": "Ağır: az ama ezici vuruş, hafif darbede durmaz. 4 vuruş; bitiriş topuk inişi, rakibi yere çakar."},
	"jin_matatabi": {"name": "Matatabi — Mavi Alev Kedisi", "key": "style_jin_matatabi", "src": "jin:matatabi", "range": "yakın", "stop": 1.6,
		"desc": "Seri el: dibine girer, kısa ve hızlı vuruşlarla kilitler. 8 vuruş; bitiriş akrobatik tekme, rakibi havaya uçurur."},
	"jin_isobu": {"name": "Isobu — Mercan ve Sis", "key": "style_jin_isobu", "src": "jin:isobu", "range": "yakın", "stop": 1.6,
		"desc": "Denge bozan: gövdeye girer, ayağını keser, yere serer. 4 vuruş; bitiriş topuk inişi, rakibi yere çakar."},
	"jin_son_goku": {"name": "Son Gokū — Yōton", "key": "style_jin_son_goku", "src": "jin:son_goku", "range": "yakın", "stop": 1.6,
		"desc": "Ağır: az ama ezici vuruş, hafif darbede durmaz. 5 vuruş; bitiriş aparkat, rakibi havaya uçurur."},
	"jin_kokuo": {"name": "Kokuō — Futton Tekmeleri", "key": "style_jin_kokuo", "src": "jin:kokuo", "range": "yakın", "stop": 1.6,
		"desc": "Tekmeci: uzun menzilli, dönen tekmeler, havada en çok sürdüren. 5 vuruş; bitiriş dönerek geri tekme, rakibi uzağa savurur."},
	"jin_saiken": {"name": "Saiken — Köpük ve Asit", "key": "style_jin_saiken", "src": "jin:saiken", "range": "yakın", "stop": 1.6,
		"desc": "Denge bozan: gövdeye girer, ayağını keser, yere serer. 5 vuruş; bitiriş alçak süpürme, rakibin ayağını yerden keser."},
	"jin_chomei": {"name": "Chōmei — Kanat ve Pul Tozu", "key": "style_jin_chomei", "src": "jin:chomei", "range": "yakın", "stop": 1.6,
		"desc": "Tekmeci: uzun menzilli, dönen tekmeler, havada en çok sürdüren. 5 vuruş; bitiriş akrobatik tekme, rakibi havaya uçurur."},
	"jin_gyuki": {"name": "Gyūki — Canavar Örtüsü", "key": "style_jin_gyuki", "src": "jin:gyuki", "range": "yakın", "stop": 1.6,
		"desc": "Ağır: az ama ezici vuruş, hafif darbede durmaz. 4 vuruş; bitiriş dönerek geri tekme, rakibi uzağa savurur."},
	"jubi": {"name": "Jūbi no Jinchūriki — On Kuyruk", "key": "style_jubi", "src": "jubi:host", "range": "yakın", "stop": 1.6,
		"desc": "Karşılayıcı: az ve isabetli vurur, arada açık vermez. 6 vuruş; bitiriş güçlü yüksek tekme, rakibi havaya uçurur."},
	"jin_kurama": {"name": "Kurama — Tilki Örtüsü", "key": "style_jin_kurama", "src": "jin:kurama", "range": "yakın", "stop": 1.6,
		"desc": "Seri el: dibine girer, kısa ve hızlı vuruşlarla kilitler. 8 vuruş; bitiriş itme tekmesi, rakibi uzağa savurur."},
	"rinnegan": {"name": "Rikudō — Rinnegan", "key": "style_rinnegan", "src": "eye:rinnegan", "range": "yakın", "stop": 1.6,
		"desc": "Karşılayıcı: az ve isabetli vurur, arada açık vermez. 3 vuruş; bitiriş itme tekmesi, rakibi uzağa savurur."},
	"kagit": {"name": "Shikigami no Mai — Kâğıt", "key": "style_kagit", "src": "path:kagit", "range": "yakın", "stop": 1.6,
		"desc": "Tekmeci: uzun menzilli, dönen tekmeler, havada en çok sürdüren. 4 vuruş; bitiriş güçlü yüksek tekme, rakibi uzağa savurur."},
	"sumi": {"name": "Chōjū Giga — Sumi", "key": "style_sumi", "src": "path:sumi", "range": "yakın", "stop": 1.6,
		"desc": "Tekmeci: uzun menzilli, dönen tekmeler, havada en çok sürdüren. 5 vuruş; bitiriş güçlü yüksek tekme, rakibi havaya uçurur."},
	"akasuna": {"name": "Kugutsu no Jutsu — Akasuna", "key": "style_akasuna", "src": "path:akasuna", "range": "yakın", "stop": 1.6,
		"desc": "Karşılayıcı: az ve isabetli vurur, arada açık vermez. 5 vuruş; bitiriş alçak süpürme, rakibin ayağını yerden keser."},
	"kil": {"name": "Bakuton Geijutsu — Patlayıcı Kil", "key": "style_kil", "src": "path:kil", "range": "yakın", "stop": 1.6,
		"desc": "Seri el: dibine girer, kısa ve hızlı vuruşlarla kilitler. 6 vuruş; bitiriş alçak süpürme, rakibin ayağını yerden keser."},
	"kapi": {"name": "Gōken — Sekiz Kapı", "key": "style_kapi", "src": "path:kapi", "range": "yakın", "stop": 1.6,
		"desc": "Gai ve Lee'nin sert yumruğu: döner Konoha Senpū, alçak Reppū, rakibi havaya kaldıran Shōfū, peşinden sıçrayıp topuk inişi (Kage Buyō); kapılar açılınca alevli yumruk yağmuru (Asakujaku) ve bitiriş kaplan başı hava basıncı (Hirudora)."},
	"nara": {"name": "Kagemane-ryū — Nara", "key": "style_nara", "src": "clan:nara", "range": "yakın", "stop": 1.6,
		"desc": "Karşılayıcı: az ve isabetli vurur, arada açık vermez. 3 vuruş; bitiriş alçak süpürme, rakibin ayağını yerden keser."},
	"hatake": {"name": "Hatake-ryū — Hatake", "key": "style_hatake", "src": "clan:hatake", "range": "yakın", "stop": 1.6,
		"desc": "Karşılayıcı: az ve isabetli vurur, arada açık vermez. 5 vuruş; bitiriş dönerek geri tekme, rakibi uzağa savurur."},
	"sarutobi": {"name": "Sarutobi-ryū — Sarutobi", "key": "style_sarutobi", "src": "clan:sarutobi", "range": "yakın", "stop": 1.6,
		"desc": "Seri el: dibine girer, kısa ve hızlı vuruşlarla kilitler. 7 vuruş; bitiriş arka elle direkt, rakibi uzağa savurur."},
	"senju": {"name": "Senju-ryū — Senju", "key": "style_senju", "src": "clan:senju", "range": "yakın", "stop": 1.6,
		"desc": "Ağır: az ama ezici vuruş, hafif darbede durmaz. 5 vuruş; bitiriş itme tekmesi, rakibi uzağa savurur."},
	"kurosuki": {"name": "Raikō — Kurosuki", "key": "style_kurosuki", "src": "clan:kurosuki", "range": "yakın", "stop": 1.6,
		"desc": "Denge bozan: gövdeye girer, ayağını keser, yere serer. 5 vuruş; bitiriş alçak süpürme, rakibin ayağını yerden keser."},
	"iburi": {"name": "Kemuri Kenpō — Iburi", "key": "style_iburi", "src": "clan:iburi", "range": "yakın", "stop": 1.6,
		"desc": "Seri el: dibine girer, kısa ve hızlı vuruşlarla kilitler. 6 vuruş; bitiriş itme tekmesi, rakibi uzağa savurur."},
	"kamizuru": {"name": "Hachi Tsukai — Kamizuru", "key": "style_kamizuru", "src": "clan:kamizuru", "range": "yakın", "stop": 1.6,
		"desc": "Seri el: dibine girer, kısa ve hızlı vuruşlarla kilitler. 6 vuruş; bitiriş karına saplama, rakibi sersemletir."},
	"kosetsu": {"name": "Yukiashi — Kōsetsu", "key": "style_kosetsu", "src": "clan:kosetsu", "range": "yakın", "stop": 1.6,
		"desc": "Karşılayıcı: az ve isabetli vurur, arada açık vermez. 5 vuruş; bitiriş itme tekmesi, rakibi uzağa savurur."},
	"hibiki": {"name": "Kyōmei Kenpō — Hibiki", "key": "style_hibiki", "src": "clan:hibiki", "range": "yakın", "stop": 1.6,
		"desc": "Seri el: dibine girer, kısa ve hızlı vuruşlarla kilitler. 6 vuruş; bitiriş arka elle direkt, rakibi sersemletir."},
	"amadoku": {"name": "Dokuga — Amadoku", "key": "style_amadoku", "src": "clan:amadoku", "range": "yakın", "stop": 1.6,
		"desc": "Karşılayıcı: az ve isabetli vurur, arada açık vermez. 5 vuruş; bitiriş karına saplama, rakibi sersemletir."},
	"yuzen": {"name": "Yunagare — Yūzen", "key": "style_yuzen", "src": "clan:yuzen", "range": "yakın", "stop": 1.6,
		"desc": "Denge bozan: gövdeye girer, ayağını keser, yere serer. 5 vuruş; bitiriş itme tekmesi, rakibi uzağa savurur."},
	"kazetsuna": {"name": "Tsunawatari-ryū — Kazetsuna", "key": "style_kazetsuna", "src": "clan:kazetsuna", "range": "yakın", "stop": 1.6,
		"desc": "Tekmeci: uzun menzilli, dönen tekmeler, havada en çok sürdüren. 5 vuruş; bitiriş dönerek geri tekme, rakibi havaya uçurur."},
	# klansız kekkei genkai (kan soyu / usta-çırak / hücre nakli): "kg:<doğa>" — o doğa bedeninde uyanmışsa
	"ranton": {"name": "Ranton — Fırtına Işını", "key": "style_ranton", "src": "kg:ranton", "range": "yakın", "stop": 1.6,
		"desc": "Karşılayıcı: az ve isabetli vurur, arada açık vermez. 4 vuruş; bitiriş aparkat, rakibi sersemletir."},
	"yoton": {"name": "Yōton — Lav ve Kireç", "key": "style_yoton", "src": "kg:yoton", "range": "yakın", "stop": 1.6,
		"desc": "Ağır: az ama ezici vuruş, hafif darbede durmaz. 4 vuruş; bitiriş topuk inişi, rakibi yere çakar."},
	"bakuton": {"name": "Bakuton — Jiraiken", "key": "style_bakuton", "src": "kg:bakuton", "range": "yakın", "stop": 1.6,
		"desc": "Ağır: az ama ezici vuruş, hafif darbede durmaz. 5 vuruş; bitiriş arka elle direkt, rakibi uzağa savurur."},
	"shakuton": {"name": "Shakuton — Kavurucu Küreler", "key": "style_shakuton", "src": "kg:shakuton", "range": "yakın", "stop": 1.6,
		"desc": "Tekmeci: uzun menzilli, dönen tekmeler, havada en çok sürdüren. 5 vuruş; bitiriş topuk inişi, rakibi yere çakar."},
	"shoton": {"name": "Shōton — Kristal Kılıç", "key": "style_shoton", "src": "kg:shoton", "range": "yakın", "stop": 1.6,
		"desc": "Tekmeci: uzun menzilli, dönen tekmeler, havada en çok sürdüren. 4 vuruş; bitiriş alçak süpürme, rakibin ayağını yerden keser."},
	"jinton": {"name": "Jinton — Toz Küpü", "key": "style_jinton", "src": "kg:jinton", "range": "yakın", "stop": 1.6,
		"desc": "Karşılayıcı: az ve isabetli vurur, arada açık vermez. 4 vuruş; bitiriş itme tekmesi, rakibi uzağa savurur."},
	"mokuton": {"name": "Mokuton — Yamato Tarzı", "key": "style_mokuton", "src": "kg:mokuton", "range": "yakın", "stop": 1.6,
		"desc": "Denge bozan: gövdeye girer, ayağını keser, yere serer. 5 vuruş; bitiriş topuk inişi, rakibi yere çakar."},
	"koton": {"name": "Kōton — Çelik Yumruk", "key": "style_koton", "src": "kg:koton", "range": "yakın", "stop": 1.6,
		"desc": "Ağır: az ama ezici vuruş, hafif darbede durmaz. 3 vuruş; bitiriş topuk inişi, rakibi yere çakar."},
	"taiton": {"name": "Taiton — Tayfun Eli", "key": "style_taiton", "src": "kg:taiton", "range": "yakın", "stop": 1.6,
		"desc": "Tekmeci: uzun menzilli, dönen tekmeler, havada en çok sürdüren. 5 vuruş; bitiriş güçlü yüksek tekme, rakibi uzağa savurur."},
	"meiton": {"name": "Meiton — Emen Avuç", "key": "style_meiton", "src": "kg:meiton", "range": "yakın", "stop": 1.6,
		"desc": "Karşılayıcı: az ve isabetli vurur, arada açık vermez. 4 vuruş; bitiriş aparkat, rakibi havaya uçurur."},
	"jinton_swift": {"name": "Jinton — Bulanık Hız", "key": "style_jinsoku", "src": "kg:jinton_swift", "range": "yakın", "stop": 1.6,
		"desc": "Seri el: dibine girer, kısa ve hızlı vuruşlarla kilitler. 9 vuruş; bitiriş aparkat, rakibi havaya uçurur."},
	"deiton": {"name": "Deiton — Çamur ve Kil", "key": "style_deiton", "src": "kg:deiton", "range": "yakın", "stop": 1.6,
		"desc": "Denge bozan: gövdeye girer, ayağını keser, yere serer. 4 vuruş; bitiriş alçak süpürme, rakibin ayağını yerden keser."},
}


## Düşmanın bu tarzla yanaştığı mesafe (uzakçı yaklaşmaz)
static func stop_dist(key: String) -> float:
	for id in STYLES:
		if String(STYLES[id]["key"]) == key:
			return float(STYLES[id].get("stop", 1.6))
	return 1.6


static func is_ranged(key: String) -> bool:
	return stop_dist(key) >= 4.0


static func _has_src(p: Dictionary, src: String) -> bool:
	if src.begins_with("clan:"):
		# göz tarzı: nakledilmiş Byakugan Jūken'i, Sharingan Uchiha tarzını açar (klandan olmasan da — Kakashi gibi)
		if src == "clan:hyuga" and Progress.has_eye("byakugan"):
			return true
		if src == "clan:uchiha" and Progress.has_eye("sharingan"):
			return true
		if src == "clan:senju" and Eyes.has_senju_dna(p):   # nakledilmiş Senju hücresi (Yamato/Danzō/Madara) Senju tarzını açar
			return true
		return String(p.get("clan", "none")) == src.substr(5)
	if src.begins_with("sand:"):   # Kazekage ailesi: üç kum soyunun her biri kendi tarzı (oyuncu yaratıcıda soy seçer)
		var ln := String(p.get("sand_line", "suna"))
		if ln == "":
			ln = "suna"
		return String(p.get("clan", "none")) == "sabaku" and ln == src.substr(5)
	if src.begins_with("path:"):   # yolda olmak (LegendPaths durum 4 = JOINED)
		var pd = (p.get("paths", {}) as Dictionary).get(src.substr(5), {}) if p.get("paths") is Dictionary else {}
		return pd is Dictionary and int(pd.get("s", 0)) >= 4
	if src == "jubi:host":   # On Kuyruk'u bedenine çekmiş olmak
		return bool(p.get("jubi_jinchuriki", false))
	if src.begins_with("jin:"):
		return TailedBeasts.player_jinchuriki() == src.substr(4)
	if src.begins_with("eye:"):   # göz tarzı: o göze sahip olmak (Rinnegan — tek göz de yeter)
		return Progress.has_eye(src.substr(4))
	if src.begins_with("kg:"):   # kan soyu / usta-çırak (Jinton) / hücre nakli (Mokuton): doğa bedeninde uyanmış olmalı
		var n = src.substr(3)
		if n in p.get("natures", []) or n in p.get("elements", []):
			return true
		return n == "mokuton" and bool((p.get("flags", {}) as Dictionary).get("senju_cells", false))   # Kök laboratuvarı nakli (Yamato)
	return false


## Klan ve kan soyu tarzı doğuştan gelmez: beden o tekniği taşıyacak güce erince uyanır (Güç 10). Yol / bijū / göz tarzları
## kendi şartıyla açılır (yola girmek, canavarı taşımak, göze sahip olmak). Düşmanlar için de aynı (enemy.gd).
const WAKE_POWER := 10


static func wakes(src: String, level: int) -> bool:
	return level >= WAKE_POWER or not (src.begins_with("clan:") or src.begins_with("kg:") or src.begins_with("sand:"))


## Oyuncunun seçebileceği tarzlar ("" = temel taijutsu her zaman ilk)
static func available(p: Dictionary) -> Array:
	var out = [""]
	for id in STYLES:
		var src0 := String(STYLES[id]["src"])
		if src0.begins_with("jin:") or src0 == "jubi:host":
			continue   # canavar tarzı seçilmez: yalnız dönüşüm (pelerin / chakra modu) açıkken kendiliğinden gelir (Modes.player_style) — 2026-12-08 kullanıcı
		if _has_src(p, String(STYLES[id]["src"])) and wakes(String(STYLES[id]["src"]), int(p.get("level", 1))):
			if STYLES[id].has("need_item") and not String(STYLES[id]["need_item"]) in Gear.owned_ids(p):
				continue   # kanon silahı olmadan bu tarz olmaz (Jashin = üç bıçaklı tırpan)
			out.append(id)
	return out


static func name_of(id: String) -> String:
	return "Temel Taijutsu" if id == "" else String(STYLES.get(id, {}).get("name", id))


## Güç eşiği aşıldığı an: tarz uyanır ve haber verilir (Progress seviye artışında çağırır)
static func on_power(p: Dictionary, old_lv: int, new_lv: int) -> void:
	if old_lv >= WAKE_POWER or new_lv < WAKE_POWER:
		return
	for id in STYLES:
		var src = String(STYLES[id]["src"])
		if (src.begins_with("clan:") or src.begins_with("kg:") or src.begins_with("sand:")) and _has_src(p, src):
			Hud.banner("DÖVÜŞ TARZI UYANDI", "%s — Ninja menüsünden seçebilirsin." % String(STYLES[id]["name"]), Color(1.0, 0.82, 0.45))
			if String(p.get("fight_style", "")) == "":
				p["fight_style"] = id   # ilk uyanan tarz kendiliğinden kuşanılır


## Oyuncunun düz vuruş kombo anahtarı (silahsızken); seçili tarz artık uygun değilse temel
static func player_key(p: Dictionary) -> String:
	var sel = String(p.get("fight_style", ""))
	if sel == "" or not STYLES.has(sel) or not sel in available(p):
		return ""
	return String(STYLES[sel]["key"])


## NPC/düşman: klanının tarzı (oyuncuyla aynı kombo)
static func npc_key(clan: String, jutsu: Array = []) -> String:
	if clan == "sabaku":   # Kazekage ailesi NPC'si: bildiği tekniklerin soyu (kum / altın / demir) kendi tarzını verir
		var line: String = load("res://scripts/combat/style_kazekage.gd").line_of_jutsu(jutsu)
		return {"suna": "style_sabaku", "sakin": "style_sakin", "satetsu": "style_satetsu"}.get(line, "style_sabaku")
	for id in STYLES:
		if String(STYLES[id]["src"]) == "clan:" + clan:
			return String(STYLES[id]["key"])
	return ""


## NPC/düşman: klanı tarz vermiyorsa kekkei genkai doğasının tarzı (Ranton/Yōton/Bakuton/Shakuton/Shōton/Jinton/Mokuton) —
## oyuncu soyla aynı kombo. Doğa: düşmanın elementi ya da bildiği jutsulardan biri o doğadansa.
static func npc_kg_key(element: String, jutsu: Array = []) -> String:
	var nats = [element]
	for jid in jutsu:
		var jv = Data.jutsu.get(String(jid), {})
		if jv is Dictionary:
			nats.append(String(jv.get("element", "")))
	for n in nats:
		if n != "" and STYLES.has(n) and String(STYLES[n]["src"]) == "kg:" + n:
			return String(STYLES[n]["key"])
	return ""
