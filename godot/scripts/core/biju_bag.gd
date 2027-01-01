extends RefCounted
## Canavarla bağ (2026-12-25 kullanıcı: "bijuularla trust sistemini geliştirsene, bişeye bağla"). Güven yaşananlardan gelir, konuşmadan değil
## (2026-12-08: "konuş geç sistemi istemiyorum"):
##   • birlikte savaşmak (pelerin / chakra modu açıkken), onun chakrasıyla ölümden dönmek, görevler, onu avlayanı yenmek
##   • canavarın DİLEKLERİ: her canavar kendi huyuna göre dünyada gerçek bir şey ister (Isobu su, Matatabi gece, Chōmei gökyüzü...)
##   • chakrasını zorla almak, sivil öldürmek, dileğini geri çevirmek, öfke krizi güveni düşürür
## Güvenin bağlı olduğu şeyler: öfke krizi ihtimali ve sızıntı, isteyerek çekilen kuyruk sayısı, pelerinin chakra bedeli, zor anda chakra vermesi,
## Bağ Modu (60), kusursuz jinchūriki: kısmi / doğrudan tam dönüşüm (80), Baryon (100). Kontrol iki yolla gelir: zihin dünyasında yenmek ya da
## güven 80 olunca canavarın kafesi kendi isteğiyle açması. NPC jinchūriki'lerin de aynı ölçekte bağı var (TailedBeasts.host_bond).

const LINK := 60.0
const DOST := 80.0
const TAM := 100.0
const KADEME := [[0.0, "Nefret"], [20.0, "Tahammül"], [40.0, "Saygı"], [60.0, "Ortak"], [80.0, "Dost"], [100.0, "Tek yürek"]]
## O kademede açılan şey
const ACILAN := {
	20: "Kontrolsüzken bile üç kuyruk güvenli: öfke krizi olmaz.",
	40: "Dördüncü kuyruğu isteyerek çekebilirsin; gücünü istediğinde gönülden verir.",
	60: "Bağ Modu açıldı. Sürüm 2 bedenini yakmaz; ağır yaralanınca sana chakrasını verir.",
	80: "Kusursuz jinchūriki: kısmi dönüşüm ve doğrudan tam dönüşüm. Kafesini kendi isteğiyle açar.",
	100: "Baryon Modu'nun yolu açıldı.",
}
## Yeni taşıyıcıyla başlangıç (kanon: Gyūki, Saiken, Chōmei insana yakın; Kurama ve Shukaku nefretle başlar)
const BAS := {"kurama": 0.0, "shukaku": 0.0, "matatabi": 12.0, "isobu": 8.0, "son_goku": 8.0, "kokuo": 8.0, "saiken": 15.0, "chomei": 15.0, "gyuki": 15.0}

## Canavarın huyu: yaşananı nasıl tartar
const HUY := {
	#            birlikte dövüş  ölümden dönüş  görev  avcıyı yenmek  sivil ölümü
	"kurama":   {"dovus": 1.0, "donus": 1.4, "gorev": 0.4, "avci": 1.5, "masum": 0.3},
	"shukaku":  {"dovus": 1.5, "donus": 1.0, "gorev": 0.3, "avci": 1.2, "masum": -0.2},
	"matatabi": {"dovus": 0.8, "donus": 1.0, "gorev": 1.0, "avci": 1.0, "masum": 1.2},
	"isobu":    {"dovus": 0.7, "donus": 1.2, "gorev": 1.0, "avci": 1.0, "masum": 1.0},
	"son_goku": {"dovus": 1.0, "donus": 1.2, "gorev": 1.2, "avci": 1.2, "masum": 1.2},
	"kokuo":    {"dovus": 0.6, "donus": 1.0, "gorev": 1.4, "avci": 1.0, "masum": 1.5},
	"saiken":   {"dovus": 0.4, "donus": 1.0, "gorev": 1.2, "avci": 1.0, "masum": 1.5},
	"chomei":   {"dovus": 0.9, "donus": 1.0, "gorev": 1.0, "avci": 1.0, "masum": 1.2},
	"gyuki":    {"dovus": 1.0, "donus": 1.0, "gorev": 0.9, "avci": 1.0, "masum": 1.0},
}
const HUY_YAZI := {
	"kurama": "Sever: zor dövüşten birlikte dönmeyi, onu avlayanların yenilmesini. Sharingan'dan nefret eder, lafa kanmaz.",
	"shukaku": "Sever: yıkımı ve kanı. Görev, düzen, köy umurunda değil.",
	"matatabi": "Sever: ay ışığını, sessizliği, sözünde duranı. Sivillerin ölmesine katlanamaz.",
	"isobu": "Sever: suyu ve sakinliği. Güvenini ağır ağır verir ama geri almaz.",
	"son_goku": "Sever: adıyla anılmayı, yiğitçe dövüşü, zirveleri. Aşağılanmayı affetmez.",
	"kokuo": "Sever: onurlu işi, açık kırları. Boş yere kan dökülmesinden iğrenir.",
	"saiken": "Sever: yağmuru, suyu, barışı. Dövüşten pek hoşlanmaz.",
	"chomei": "Sever: gökyüzünü, uğuru, neşeyi.",
	"gyuki": "Sever: ritmi, dostluğu, öbür canavarlardan haber almayı.",
}
const KEYIF_YAZI := {
	"kurama": "yüksek dağlarda durmak, Sharingan sahiplerini yenmek",
	"shukaku": "chakrası açıkken düşman yenmek, bina yıkmak",
	"matatabi": "gece, köylerden uzakta sakince durmak",
	"isobu": "suyun üstünde sakince durmak",
	"son_goku": "yüksek dağlarda durmak",
	"kokuo": "köylerden uzak kırlarda sakince dolaşmak; dövüş keyfini kaçırır",
	"saiken": "yağmurda ya da suda sakince durmak; dövüş keyfini kaçırır",
	"chomei": "havada kalmak, yüksek dağlarda durmak",
	"gyuki": "chakrası açıkken düşman yenmek, öbür canavarların yanında durmak",
}
## Yaşanan: taban puan, aynı dönemde (10 dk) en çok kaç puan, günlükteki adı
const OLAY := {
	"dovus": [0.5, 3.0, "Birlikte dövüştünüz"],
	"donus": [3.0, 6.0, "Onun chakrasıyla ölümden döndün"],
	"gorev": [0.6, 1.8, "Görev tamamladın"],
	"avci": [6.0, 12.0, "Onu avlayan birini yendin"],
	"masum": [-4.0, 12.0, "Bir sivili öldürdün"],
	"kriz": [-1.0, 3.0, "Öfke krizi"],
	"zorla": [-3.0, 9.0, "Gücünü zorla aldın"],
	"yendi": [5.0, 99.0, "Onu dürüstçe yendin"],
	"yenildi": [-3.0, 99.0, "Zihninde ona yenildin"],
	"dilek": [9.0, 99.0, "Dileğini yerine getirdin"],
	"dilek_ret": [-2.0, 99.0, "Dileğini geri çevirdin"],
	"keyif": [1.5, 1.5, "Sevdiği yerde vakit geçirdiniz"],
	"yikim": [0.8, 4.0, "Birlikte ortalığı yıktınız"],
	"sharingan": [2.0, 6.0, "Bir Sharingan sahibini yendiniz"],
}
## Huyun ağırlığı: [kazanılan güven x, kaybedilen güven x]. Isobu ağır verir ama geri almaz; Son Gokū aşağılanmayı affetmez
const AGIR := {"isobu": [0.75, 0.35], "son_goku": [1.0, 1.6], "gyuki": [1.15, 1.0]}
const KEYIF_SN := 90.0     # sevdiği yerde bu kadar durunca keyfi dolar
const DONEM := 600.0       # yaşanan sınırlarının dönemi (oyun saati sn)
const DILEK_ARA := 700.0   # bir dilek bitince sonrakine kadar
const DILEK_ILK := 150.0

## Dilekler: [tür, hedef, canavarın sözü]
const DILEK := {
	"kurama": [["sharingan", 1, "O kırmızı gözlerden birini yere ser. Bana onlarla bakanı hiç unutmadım."],
		["cenk", 5, "Chakramı sakınma. Onlara kimin karşısında durduklarını göster."],
		["zirve", 1, "Şu insan kokusundan uzaklaş. Yüksek bir yere çık, dünyaya tepeden bakayım."]],
	"shukaku": [["cenk", 8, "Kan istiyorum! Kum susadı, duymuyor musun?"],
		["ev", 1, "Eski yuvama götür beni. Hapsedilmeden önceki yerime."],
		["cenk", 6, "Sıkıldım! Eğlendir beni, birilerini kır geçir!"]],
	"matatabi": [["gece", 60, "Ay yükselince köylerden uzak bir yerde dur. Gecenin sesini özledim."],
		["kansiz", 480, "Bir süre kimsenin canını alma. Elindeki kokuyu duyuyorum."],
		["kardes", 1, "Kardeşlerimden birinin yanına git. İyi olduklarını bilmek istiyorum."]],
	"isobu": [["su", 60, "Suyun üstünde dur biraz... Dalgaların sesini çok uzun zamandır duymadım."],
		["kansiz", 480, "Gürültü yeter. Bir süre kimseyle ölümüne dövüşme."],
		["ev", 1, "Eskiden yaşadığım yeri görmek istiyorum. Beni oraya götürür müsün?"]],
	"son_goku": [["ad", 1, "Bana 'Dört Kuyruk' diyenlerden bıktım. Zihnime gel, adımı bilip bilmediğini görelim."],
		["zirve", 1, "Dağların zirvesine çık! Su Bilgesi'nin yeri yükseklerdir."],
		["cenk", 5, "Yiğitçe dövüş! Lavımın hakkını ver, geri adım atma."]],
	"kokuo": [["kosu", 1500, "Durup dururken koş. Köylerden uzakta, rüzgâr yüzüne vuracak kadar."],
		["kansiz", 600, "Bir süre kan dökme. Gücün varken elini tutabiliyor musun, göreyim."],
		["ev", 1, "Eskiden otladığım kırları görmek isterim."]],
	"saiken": [["yagmur", 60, "Yağmur yağınca dışarı çık, olur mu? Islanmak ne güzeldi."],
		["kansiz", 480, "Kavga etmeyelim biraz. Lütfen."],
		["su", 45, "Suyun üstünde yürüyelim! Ayaklarını ben de hissediyorum."]],
	"chomei": [["ucus", 25, "Havalan! Zıpla, atla, süzül... ayakların yere değmesin!"],
		["zirve", 1, "Yüksek bir yer bul. Kanatlarım rüzgârı özledi!"],
		["kardes", 1, "Kardeşlerimden birini görmek uğur getirir. Birinin yanına gidelim!"]],
	"gyuki": [["ritim", 3, "Yo! Ritmi kaçırma: art arda üç kişiyi indir, ara verme!"],
		["kardes", 1, "Kardeşlerimden birine uğrayalım. Ne âlemdeler, merak ediyorum."],
		["su", 45, "Denizi özledim, yo. Suyun üstünde biraz takılalım."]],
}
## Türün oyuncuya açıklaması
const TARIF := {
	"sharingan": "Chakrası açıkken bir Sharingan sahibini yen (%d/%d)",
	"cenk": "Pelerin ya da chakra modu açıkken düşman yen (%d/%d)",
	"zirve": "İşaretlenen zirveye çık (%d/%d)",
	"ev": "Eski yuvasına git: haritada işaretli (%d/%d)",
	"gece": "Gece, köylerden uzakta, dövüşmeden dur (%d/%d sn)",
	"kansiz": "Kimseyi öldürmeden zaman geçir (%d/%d sn)",
	"kardes": "Başka bir canavarın ya da jinchūriki'sinin yanına git (%d/%d)",
	"su": "Dövüşmeden suyun üstünde dur (%d/%d sn)",
	"yagmur": "Yağmurda açık havada dur (%d/%d sn)",
	"ucus": "Havada kal (%d/%d sn)",
	"kosu": "Köylerin dışında koş (%d/%d m)",
	"ritim": "Pelerin ya da mod açıkken 20 saniye içinde art arda düşman yen (%d/%d)",
	"ad": "Zihin dünyasında ona adıyla seslen (%d/%d)",
}
## Kademeye göre konuşma (konuşmak güven vermez; ne düşündüğünü öğrenirsin)
const SOZ := {
	0: ["Beni kafese kapatan insanlardan ne farkın var?", "Sesin kulağımı tırmalıyor. Çekil."],
	20: ["Ölürsen ben de ölürüm. O yüzden dikkatli ol, hepsi bu.", "Seni izliyorum. Karar vermedim."],
	40: ["Fena değilsin... bir insana göre.", "Chakramı isterken gözünü kaçırmıyorsun. Bunu gördüm."],
	60: ["Arkanı kolluyorum. Sen de benimkini kolla.", "İkimiz bir olunca karşımızda durmaları zor."],
	80: ["Bu kafes artık bana dar gelmiyor. Çünkü kapısı açık.", "Uzun ömrümde seni gibi az kişi gördüm."],
	100: ["Son nefesine kadar buradayım, ortak.", "Yumruğunu uzat. Söze gerek yok."],
}

static var _kosu := Vector3.INF
static var _vur: Array = []
static var _t := 0.0


static func TB():
	return TailedBeasts


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func ad(id: String) -> String:
	return String(LazyFx.g("BeastModels").INFO.get(id, {}).get("name", id)).split(" — ")[0]


static func renk(id: String) -> Color:
	return LazyFx.g("BeastModels").INFO.get(id, {}).get("chakra", Color(1, 0.6, 0.3))


## Kayıt: bağ alanı yoksa kurulur. Eski kayıtta kontrolü kazanmış oyuncu her şeyi açmıştı: bağı tam sayılır
static func kayit(id: String) -> Dictionary:
	var b: Dictionary = TB().beasts().get(id, {})
	if b.is_empty():
		return b
	if int(b.get("bag_v", 0)) < 1:
		b["bag_v"] = 1
		b["trust"] = TAM if bool(b.get("unbound", false)) else maxf(float(b.get("trust", 0.0)), float(BAS.get(id, 5.0)))
	return b


static func deger(id: String) -> float:
	if id == "" or id == "raiju":
		return 0.0
	return float(kayit(id).get("trust", 0.0))


static func kademe(v: float) -> int:
	var k := 0
	for s in KADEME:
		if v >= float(s[0]) - 0.001:
			k = int(s[0])
	return k


static func kademe_adi(v: float) -> String:
	var k := kademe(v)
	for s in KADEME:
		if int(s[0]) == k:
			return String(s[1])
	return ""


static func sonraki(v: float) -> int:
	for s in KADEME:
		if float(s[0]) > v + 0.001:
			return int(s[0])
	return -1


## Güveni değiştirir; kademe değişirse ne açıldığını / kapandığını söyler
static func ekle(n: float, id := "") -> void:
	if id == "":
		id = TB().player_jinchuriki()
	if id == "" or id == "raiju" or n == 0.0:
		return
	var b := kayit(id)
	if b.is_empty():
		return
	var once := float(b["trust"])
	b["trust"] = clampf(once + n, 0.0, TAM)
	var k0 := kademe(once)
	var k1 := kademe(float(b["trust"]))
	if k0 == k1 or id != TB().player_jinchuriki():
		return
	if k1 > k0:
		Hud.banner(T("%s: %s") % [ad(id).to_upper(), T(kademe_adi(float(b["trust"])))], T(String(ACILAN.get(k1, ""))), renk(id))
		Sfx.play("roar", Game.player.global_position, 0.8, 0.35)
	else:
		Hud.msg(T("%s sana güvenini yitiriyor: %s") % [ad(id), T(kademe_adi(float(b["trust"])))], Color(1, 0.5, 0.4), 4.0)
	Game.save_soon()


## Yaşanan bir şey: huyuna göre tartılır, aynı şeyi tekrarlayıp doldurmak dönem sınırına takılır
static func olay(ev: String, n := 1.0, id := "") -> void:
	if id == "":
		id = TB().player_jinchuriki()
	if id == "" or id == "raiju" or not OLAY.has(ev):
		return
	var b := kayit(id)
	if b.is_empty():
		return
	var o: Array = OLAY[ev]
	var p := float(o[0]) * n * float((HUY.get(id, {}) as Dictionary).get(ev, 1.0))
	var don := int(Aging.clock() / DONEM)
	var s: Dictionary = b.get("don", {})
	if int(s.get("no", -1)) != don:
		s = {"no": don}
	var al := float(s.get(ev, 0.0))
	p = signf(p) * minf(absf(p), maxf(0.0, float(o[1]) - al))
	if AGIR.has(id):
		p *= float(AGIR[id][0 if p > 0.0 else 1])
	s[ev] = al + absf(p)
	b["don"] = s
	if absf(p) < 0.01:
		return
	# son yaşananlar (menüde ve konuşmada): aynı olay üst üste gelirse tek satırda toplanır
	var g: Array = b.get("gunluk", [])
	if not g.is_empty() and String(g[0][0]) == ev:
		g[0][1] = snappedf(float(g[0][1]) + p, 0.1)
	else:
		g.push_front([ev, snappedf(p, 0.1)])
		if g.size() > 5:
			g.resize(5)
	b["gunluk"] = g
	ekle(p, id)


static func modda() -> bool:
	var pl = Game.player
	if pl == null or pl.combat == null or pl.combat.modes == null:
		return false
	var cl = pl.combat.modes.cloak
	return (cl != null and int(cl.level) > 0 and String(cl.ride_id) == "") or LazyFx.g("BijuModes").tier > 0 or Buffs.has("kyubi_chakura") or Buffs.has("barion")


static func on_kill(e: Node) -> void:
	var id: String = TB().player_jinchuriki()
	var pl = Game.player
	if id == "" or pl == null or TB().mind:
		return
	var d := dilek(id)
	var tur := String(d.get("tur", ""))
	if tur == "kansiz":
		d["n"] = 0.0
	if not modda():
		return
	olay("dovus")
	if id in ["shukaku", "gyuki"]:   # biri kanla, öbürü dövüşün ritmiyle keyiflenir
		keyiflen(id, 15.0)
	elif id in ["saiken", "kokuo"]:   # dövüşü sevmeyenin keyfi kaçar
		kayit(id)["keyif"] = maxf(0.0, keyif(id) - 0.12)
	if id == "kurama" and ((e.has_meta("eyes") and int((e.get_meta("eyes") as Dictionary).get("kind", 0)) == 1) or (e is Enemy and String((e.arch as Dictionary).get("clan", "")) == "uchiha")):
		olay("sharingan")
		keyiflen(id, 45.0)
	if pl.hp < pl.max_hp * 0.25:
		olay("donus")
	if e is Enemy and int((e.arch as Dictionary).get("akatsuki", -1)) >= 0:
		olay("avci")
	match tur:
		"cenk":
			ilerle(id, 1.0)
		"sharingan":
			if e.has_meta("eyes") and int((e.get_meta("eyes") as Dictionary).get("kind", 0)) == 1 or (e is Enemy and String((e.arch as Dictionary).get("clan", "")) == "uchiha"):
				ilerle(id, 1.0)
		"ritim":
			var now := Game.now()
			_vur = _vur.filter(func(x): return now - float(x) < 20.0)
			_vur.append(now)
			d["n"] = float(_vur.size())
			ilerle(id, 0.0)


# ------------------------------------------------------------------ keyif: huyunda yazan şeyin sürekli karşılığı
## 0..1. Sevdiği yerde / işte dolar, başka yerde yavaşça söner; dolunca güven verir, doluyken chakrasını cömertçe katar (bedel)
static func keyif(id: String) -> float:
	return float(kayit(id).get("keyif", 0.0))


static func keyiflen(id: String, sn: float) -> void:
	var b := kayit(id)
	if b.is_empty():
		return
	var k0 := float(b.get("keyif", 0.0))
	b["keyif"] = minf(1.0, k0 + sn / KEYIF_SN)
	if float(b["keyif"]) >= 1.0 and k0 < 1.0:
		Hud.msg(T("%s keyifli: chakrasını sana daha kolay veriyor.") % ad(id), renk(id), 4.0)
		olay("keyif", 1.0, id)


## Şu an huyuna uyan bir yerde mi
static func seviyor(id: String, p: Vector3, sakin: bool) -> bool:
	var pl = Game.player
	match id:
		"matatabi":
			return sakin and HomeLife.night() and _uzakta(p)
		"isobu":
			return sakin and (pl.on_water or pl.swimming)
		"saiken":
			return sakin and (CanonRules.rainy() or pl.on_water or pl.swimming)
		"kokuo":
			return sakin and _uzakta(p) and not _yuksekte(p) and not pl.on_water
		"son_goku", "kurama":
			return sakin and _yuksekte(p)
		"chomei":
			return not pl.grounded and not pl.swimming or _yuksekte(p)
		"gyuki":
			return _kardes_yakin(id)
	return false


## Çevresine tepeden bakan yer: yarım km ötedeki sekiz yönün en az altısı 50 m'den çok aşağıda
static func _yuksekte(p: Vector3) -> bool:
	var n := 0
	for a in 8:
		if Game.terrain_height(p.x + cos(a * TAU / 8.0) * 500.0, p.z + sin(a * TAU / 8.0) * 500.0) < p.y - 50.0:
			n += 1
	return n >= 6


## NPC taşıyıcının yılı: canavarın huyu köyünün hâline uyuyorsa bağ büyür, uymuyorsa küser. -1..1
static func koy_keyfi(id: String, vid: String) -> float:
	var savas: bool = not LazyFx.g("WorldRelations").wars_of(vid).is_empty()
	var ev: bool = String(TB().HOME_VILLAGE.get(id, "")) == vid
	var k := 0.25 if ev else 0.0
	match id:
		"shukaku":
			k += 0.5 if savas else -0.3
		"kurama":
			k += 0.2 if savas else 0.0
		"son_goku", "gyuki":
			k += 0.1
		"kokuo", "saiken":
			k += -0.8 if savas else 0.4
		"isobu":
			k += (-0.4 if savas else 0.1) + (0.3 if vid == "kiri" else 0.0)
		"matatabi":
			k += -0.5 if savas else 0.2
		"chomei":
			k += -0.3 if savas else 0.4
	return clampf(k, -1.0, 1.0)


# ------------------------------------------------------------------ dilekler
static func dilek(id: String) -> Dictionary:
	return kayit(id).get("dilek", {})


static func dilek_yazi(id: String) -> String:
	var d := dilek(id)
	if d.is_empty():
		return ""
	return T(String(TARIF[d["tur"]])) % [int(d["n"]), int(d["hedef"])]


static func dilek_soz(id: String) -> String:
	var d := dilek(id)
	return T(String(DILEK[id][int(d["i"])][2])) if not d.is_empty() else ""


static func ilerle(id: String, n: float) -> void:
	var d := dilek(id)
	if d.is_empty():
		return
	d["n"] = float(d["n"]) + n
	if float(d["n"]) < float(d["hedef"]):
		return
	var b := kayit(id)
	isaret_sil(d)
	b.erase("dilek")
	b["dilek_t"] = Aging.clock() + DILEK_ARA
	b["iste_t"] = Aging.clock() + DILEK_ARA * 0.5
	Hud.msg(T("%s dileğini yerine getirdiğini gördü.") % ad(id), renk(id), 5.0)
	olay("dilek", 1.0, id)


## Yeni dilek: aynı dilek art arda gelmez; yer isteyen dilek gerçek bir yer bulamazsa atlanır
static func yeni_dilek(id: String) -> bool:
	if not DILEK.has(id):
		return false
	var b := kayit(id)
	var liste: Array = DILEK[id]
	var sira := range(liste.size())
	sira.shuffle()
	for i in sira:
		if i == int(b.get("dilek_son", -1)):
			continue
		var x: Array = liste[i]
		var d := {"i": i, "tur": String(x[0]), "n": 0.0, "hedef": float(x[1])}
		match d["tur"]:
			"zirve":
				var z := zirve_bul(_yerim())
				if z == Vector3.INF:
					continue
				d["yer"] = [z.x, z.y, z.z]
			"ev":
				var ev: Vector3 = Game.from_map(TB().LAIRS[id])
				d["yer"] = [ev.x, Game.ground_height(ev.x, ev.z), ev.z]
			"kardes":
				if kardes_yeri(id) == Vector3.INF:
					continue
				var kp := kardes_yeri(id)
				d["yer"] = [kp.x, kp.y, kp.z]
			"ad":
				if bool(b.get("adi_bildi", false)):
					continue
		b["dilek"] = d
		b["dilek_son"] = i
		Hud.msg("«" + dilek_soz(id) + "»", renk(id).lightened(0.35), 7.0)
		Hud.msg(T("%s bir şey istiyor: %s") % [ad(id), dilek_yazi(id)], renk(id), 7.0)
		if d.has("yer"):
			isaretle(id)
		Sfx.play("roar", Game.player.global_position, 0.5, 0.15)
		Game.save_soon()
		return true
	return false


## Oyuncunun dünyadaki yeri: zihin dünyasındayken bedeninin durduğu yer
static func _yerim() -> Vector3:
	return TB().mind_return if TB().mind != null else Game.player.global_position


## Zihin dünyasında "Benden ne istiyorsun?": dilek beklenmeden istenebilir (kendiliğinden gelişin yarı süresinde, görev sırasında da).
## Boş dönüş = dilek verildi; doluysa canavarın cevabı (2026-12-27 oyuncu: "tek görev verdi, daha fazlasını isteyemiyorum")
static func sor(id: String) -> String:
	if bekleme_dk(id) > 0:
		return T("Daha yeni istedim. Sabırsızlanma, insan.") + "\n\n" + dilek_durumu(id)
	return "" if yeni_dilek(id) else T("Şu an senden isteyeceğim bir şey yok.")


## Yeni dilek sorulabilene kadar kalan dakika (0: şimdi sorulabilir)
static func bekleme_dk(id: String) -> int:
	return maxi(0, ceili((float(kayit(id).get("iste_t", 0.0)) - Aging.clock()) / 60.0))


static func dilek_durumu(id: String) -> String:
	var dk := bekleme_dk(id)
	return T("Yeni bir dileği yaklaşık %d dakika sonra olur.") % dk if dk > 0 else T("Şu an bir dileği yok: zihin dünyasında ne istediğini sorabilirsin.")


static func reddet(id: String) -> void:
	var b := kayit(id)
	if not b.has("dilek"):
		return
	isaret_sil(b["dilek"])
	b.erase("dilek")
	b["dilek_t"] = Aging.clock() + DILEK_ARA * 0.5
	b["iste_t"] = Aging.clock() + DILEK_ARA * 0.25
	olay("dilek_ret", 1.0, id)


static func isaretle(id: String) -> void:
	var d := dilek(id)
	if not d.has("yer"):
		return
	var y: Array = d["yer"]
	Game.profile["waypoint"] = [y[0], y[1], y[2], T("%s'in dileği") % ad(id)]
	Game.profile["track"] = "waypoint"


static func isaret_sil(d: Dictionary) -> void:
	var w = Game.profile.get("waypoint")
	if d.has("yer") and w is Array and w.size() >= 3 and absf(float(w[0]) - float(d["yer"][0])) < 1.0 and absf(float(w[2]) - float(d["yer"][2])) < 1.0:
		Game.profile.erase("waypoint")


## Çevredeki gerçek en yüksek yer (0.6 – 4 km): oyuncunun bulunduğu yerden belirgin yüksek olmalı
static func zirve_bul(p: Vector3) -> Vector3:
	var en := Vector3.INF
	var h := Game.terrain_height(p.x, p.z) + 60.0
	for r: float in [600.0, 1100.0, 1700.0, 2400.0, 3200.0, 4000.0]:
		for a in 24:
			var q := p + Vector3(cos(a * TAU / 24.0), 0, sin(a * TAU / 24.0)) * r
			var y := Game.terrain_height(q.x, q.z)
			if y > h:
				h = y
				en = Vector3(q.x, y, q.z)
	if en == Vector3.INF:
		return en
	for adim: float in [80.0, 30.0, 12.0]:   # bulunan yamaçtan gerçek tepeye
		for _i in 24:
			var iyi := en
			for a in 8:
				var q: Vector3 = en + Vector3(cos(a * TAU / 8.0), 0, sin(a * TAU / 8.0)) * adim
				var y: float = Game.terrain_height(q.x, q.z)
				if y > iyi.y:
					iyi = Vector3(q.x, y, q.z)
			if iyi == en:
				break
			en = iyi
	return en


## En yakın kardeş canavar: köyünde yaşayan taşıyıcısı ya da inindeki canavarın kendisi
static func kardes_yeri(id: String) -> Vector3:
	var en := Vector3.INF
	var bd := INF
	var pp: Vector3 = _yerim()
	for o in TB().LAIRS:
		if o == id:
			continue
		var q := Vector3.INF
		var h: Dictionary = TB().host_of(o)
		if not h.is_empty():
			var v = Game.village(String(h.get("village", "")))
			if h.get("rogue", false) or h.has("friend") or v.is_empty():
				continue
			q = Exams.find_point(["training"], String(h["village"]))
		elif TB().beast_state(o) == "wild":
			q = Game.from_map(TB().LAIRS[o])
			q.y = Game.ground_height(q.x, q.z)
		if q != Vector3.INF and q.distance_to(pp) < bd:
			bd = q.distance_to(pp)
			en = q
	return en


static func _kardes_yakin(id: String) -> bool:
	var pp: Vector3 = Game.player.global_position
	for o in TB().host_npcs:
		var n = TB().host_npcs[o]
		if o != id and n != null and is_instance_valid(n) and n.global_position.distance_to(pp) < 14.0:
			return true
	for o in TB().spawned:
		var n = TB().spawned[o]
		if o != id and is_instance_valid(n) and n.global_position.distance_to(pp) < 160.0:
			return true
	return false


static func _uzakta(p: Vector3, pay := 1.15) -> bool:
	var m := Game.to_map(p)
	for v in Game.world_info["villages"]:
		if m.distance_to(Vector2(v["x"], v["y"])) < float(v["r"]) * pay:
			return false
	return true


## TailedBeasts her 0.5 sn çağırır
static func tick(dt: float) -> void:
	var id: String = TB().player_jinchuriki()
	var pl = Game.player
	if id == "" or id == "raiju" or pl == null or pl.is_dead() or TB().mind:
		_kosu = Vector3.INF
		return
	var b := kayit(id)
	if b.is_empty():
		return
	var yp: Vector3 = pl.global_position
	if yp.y < 3000.0 and yp.y > -500.0 and seviyor(id, yp, not Combat.tehdit_var(pl, 40.0)):
		keyiflen(id, dt)
	else:
		b["keyif"] = maxf(0.0, float(b.get("keyif", 0.0)) - dt / (KEYIF_SN * 5.0))
	if not b.has("dilek"):
		if not b.has("dilek_t"):
			b["dilek_t"] = Aging.clock() + DILEK_ILK
		if Aging.clock() < float(b["dilek_t"]) or Missions.quiet() or Hud.dialog_open() or Combat.tehdit_var(pl, 60.0):
			return
		if not yeni_dilek(id):
			b["dilek_t"] = Aging.clock() + 120.0
		return
	var d: Dictionary = b["dilek"]
	var p: Vector3 = pl.global_position
	var dis := p.y < 3000.0 and p.y > -500.0   # odalar ve başka boyutlar dünyanın çok dışında kurulur
	var sakin := not Combat.tehdit_var(pl, 40.0)
	match String(d["tur"]):
		"su":
			if dis and sakin and (pl.on_water or pl.swimming):
				ilerle(id, dt)
		"yagmur":
			if dis and CanonRules.rainy():
				ilerle(id, dt)
		"gece":
			if dis and sakin and HomeLife.night() and _uzakta(p):
				ilerle(id, dt)
		"ucus":
			if dis and not pl.grounded and not pl.swimming:
				ilerle(id, dt)
		"kansiz":
			ilerle(id, dt)
		"kosu":
			if dis and _uzakta(p):
				if _kosu != Vector3.INF:
					var yol := Vector2(p.x - _kosu.x, p.z - _kosu.z).length()
					if yol < 60.0:   # ışınlanma sayılmaz
						ilerle(id, yol)
				_kosu = p
			else:
				_kosu = Vector3.INF
		"zirve":
			var z: Array = d["yer"]
			if Vector2(p.x - float(z[0]), p.z - float(z[2])).length() < 25.0 and p.y > float(z[1]) - 8.0:
				ilerle(id, 1.0)
		"ev":
			var e: Array = d["yer"]
			if Vector2(p.x - float(e[0]), p.z - float(e[2])).length() < 120.0:
				ilerle(id, 1.0)
		"kardes":
			if _kardes_yakin(id):
				ilerle(id, 1.0)


# ------------------------------------------------------------------ güvenin savaş karşılığı (BeastCloak / Modes okur)
## Pelerin / tam dönüşümün chakra bedeli: güvenen canavar kendi chakrasını da katar
static func bedel(id: String) -> float:
	return lerpf(1.15, 0.5, deger(id) / TAM) * lerpf(1.0, 0.75, keyif(id))


## Bu kademedeki canavar zor anda ne kadar verir: [can oranı, chakra oranı, bekleme sn] ya da boş
static func yardim(v: float) -> Array:
	if v < LINK:
		return []
	var k := (v - LINK) / (TAM - LINK)
	return [lerpf(0.12, 0.22, k), lerpf(0.25, 0.45, k), lerpf(260.0, 150.0, k)]


# ------------------------------------------------------------------ zihin dünyası
## "Gücünü iste": saygı duyan canavar dönemde bir kez gönülden verir; güvenmeyenden ya da arka arkaya istemek zorla almaktır
static func guc_iste(id: String) -> String:
	var b := kayit(id)
	var don := int(Aging.clock() / DONEM)
	if int(b.get("guc_don", -1)) != don:
		b["guc_don"] = don
		b["guc_n"] = 0
	b["guc_n"] = int(b["guc_n"]) + 1
	var pl = Game.player
	if deger(id) >= 40.0 and int(b["guc_n"]) == 1:
		pl.chakra = pl.max_chakra
		pl.hp = pl.max_hp
		return T("Al bakalım... ama bunu boşa harcama.")
	if int(b["guc_n"]) > 2:
		return T("Yeter! Bir damla daha yok.")
	pl.chakra = pl.max_chakra
	olay("zorla", 1.0, id)
	return T("İstemiyorsun, koparıp alıyorsun. Bunu unutmam.")


static func konusma(id: String) -> String:
	var b := kayit(id)
	var s := T(String((SOZ[kademe(deger(id))] as Array).pick_random()))
	var g: Array = b.get("gunluk", [])
	if not g.is_empty():
		s += "\n\n" + (T("Aklında kalan: %s.") if float(g[0][1]) >= 0.0 else T("Hâlâ kızgın: %s.")) % T(String(OLAY[g[0][0]][2]))
	return s
