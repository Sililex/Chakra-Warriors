extends RefCounted
## Tokumu: jōninlere verilen özel dosyalar (oyuncu önerisi 2026-12-24, madde 5: gizli örgüt soruşturması, sıradan ninjanın alamadığı iş).
## · DÜNYA: gerçek bir kaçak, bir köyde gizli örgüt kurar; içeride köyün gerçek ninjalarından birini kazanır (sadakati düşük, yası ya da
##   hırsı olan). Örgüt her birkaç günde bir gerçek iş yapar: ilaç çalar, devriye yolunu satar (biri gerçekten yaralanır), mezar açar,
##   kese kaçırır. Büyürse adam öldürür. Kimse bakmazsa köyün başka bir jōnini dosyayı alır; çözebilir de çözemeyebilir de.
## · DOSYA: beş şüpheli köyün gerçek insanlarıdır. Deliller köstebeğin gerçek hâlinden çıkar (saç, klan, doğa, rütbe, cinsiyet) ve
##   ona yeten en az sayıdadır. İz yalan söylemez, insan söyler: iki tanıktan biri köstebeği kolluyordur; çelişkiyi yüzüne vurursan çözülür.
## · KARAR: yanlış adamı suçlarsan o kişi bunu unutmaz, örgüt yuvasını taşır. Doğruysa tutukla, çift taraflı kullan ya da bırak gitsin.
## · BASKIN: örgütün başı dünyadaki o gerçek kaçaktır; ölürse ölür, yuvayı iyi izlemediysen kaçar ve yeniden kurar.
## Kayıt: Game.profile["tokumu"] = {"seq", "gun", "orgs": [örgüt], "kok": {köy: köstebek}, "cozulen"}
const BUYUK := ["konoha", "suna", "kiri", "kumo", "iwa"]
const AD1 := ["Yoi", "Usu", "Sabi", "Kasumi", "Oboro", "Kuchi", "Haku", "Tama"]
const AD2 := ["garasu", "nezumi", "gumo", "mukade", "kagi", "tōrō", "ito", "suzu"]
const SURE := 14          # dosyanın ömrü (gün)
const DOGA := {"katon": "ateş", "suiton": "su", "fuuton": "rüzgâr", "doton": "toprak", "raiton": "şimşek"}
const DOGA_AD := {"katon": "Katon", "suiton": "Suiton", "fuuton": "Fūton", "doton": "Doton", "raiton": "Raiton"}
const ACIK := ["nobet", "devriye", "hasta", "gorev", "cati"]   # yanında başkası olan iş: o gece için tanığı var


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func WP():
	return WorldPeople


static func D() -> Dictionary:
	if not Game.profile.has("tokumu"):
		Game.profile["tokumu"] = {"seq": 0, "gun": -1, "orgs": [], "kok": {}, "cozulen": 0}
	return Game.profile["tokumu"]


static func bugun() -> int:
	return int(Aging.clock() / WorldDay.DAY)


static func org(id: String) -> Dictionary:
	for o in D()["orgs"]:
		if String(o["id"]) == id:
			return o
	return {}


static func koyde(vid: String) -> Dictionary:
	for o in D()["orgs"]:
		if String(o["vid"]) == vid:
			return o
	return {}


## Jōnin ve üstü; Kage kendi masasından yönetir, kaçağın köyü yok
static func uygun() -> bool:
	return not Game.profile.is_empty() and int(Game.profile.get("rank", 0)) >= 3 and not Kage.is_kage() and not Orgs.is_rogue()


static func dosyam() -> Dictionary:
	if not uygun():
		return {}
	var o := koyde(Progress.home())
	return o if not o.is_empty() and o.has("dosya") else {}


static func acik(o: Dictionary) -> bool:
	return not o.is_empty() and o.has("dosya")


# ====================================================================== dünya
static func nabiz() -> void:
	if Game.profile.is_empty() or not WP().data().get("init", false):
		return
	var g := bugun()
	if int(D()["gun"]) == g:
		return
	if int(D()["gun"]) >= 0 and Missions.quiet():
		return   # görev sırasında olay doğmaz; gün görev bitince işler
	var ilk: bool = int(D()["gun"]) < 0
	D()["gun"] = g
	if ilk:
		return
	for vid in BUYUK:
		if koyde(vid).is_empty():
			var pay := 0.09
			if D()["kok"].has(vid) or (vid == Progress.home() and uygun()):   # köstebeği kalan köy; jōnini dosya bekleyen köy
				pay = 0.24
			if (D()["orgs"] as Array).size() < 4 and LazyFx.g("Zincir").birik(D(), "kur_" + String(vid), pay):
				kur(vid)
	for o in (D()["orgs"] as Array).duplicate():
		_gun(o)


## Örgüt kuracak gerçek kaçak ve köyde kazanacağı gerçek kişi; ikisi de yoksa örgüt de yok
static func kur(vid: String) -> Dictionary:
	var dolu := {}
	for o in D()["orgs"]:
		dolu[String(o["lider"])] = true
	var ls: Array = WP().all().values().filter(func(p): return not dolu.has(String(p["id"])) and _bas_olur(p))
	if ls.is_empty():   # serbest güçlü kaçak yok: köyün küskün bir jōnini bunun için köyünden kopar
		var js: Array = _kisiler(vid).filter(func(p): return int(p["rank"]) >= 2 and int(p["level"]) >= 45 and (int(p.get("loyalty", 60)) < 50 or WorldDay.dream(p) in ["guc", "intikam"]) and WorldDay.friend_of(String(p["id"])) == "")
		if js.is_empty():
			return {}
		var y: Dictionary = js.pick_random()
		WP().defect(y, "Kendi gizli örgütünü kurmak için köyünden kaçtı")
		ls = [y]
	ls.shuffle()
	ls.sort_custom(func(a, b): return int(String(a["village"]) == vid) > int(String(b["village"]) == vid))   # önce o köyden kaçan: yolunu, kapısını bilir
	var k: Dictionary = WP().get_p(String(D()["kok"].get(vid, "")))
	if not _bos(k):
		var ks: Array = _kisiler(vid).filter(func(p): return int(p.get("loyalty", 60)) < 60 or p.get("grief", false))
		if ks.is_empty():
			return {}
		ks.sort_custom(func(a, b): return _zayif(a) > _zayif(b))
		k = ks[randi() % mini(6, ks.size())]
	D()["seq"] = int(D()["seq"]) + 1
	var ad: String = AD1.pick_random() + AD2.pick_random()
	var o := {"id": "t%d" % int(D()["seq"]), "ad": ad, "vid": vid, "tur": ["mal", "sir", "kan", "para"].pick_random(), "lider": String(ls[0]["id"]), "kos": String(k["id"]),
		"guc": 1, "olay": [], "yuva": Missions._spot(vid, 450, 900), "gun": bugun(), "son": -9}
	(D()["orgs"] as Array).append(o)
	WP().log_event(ls[0], "%s adında gizli bir örgüt kurdu" % ad)
	_is(o)
	return o


## Örgüt başı olabilecek gerçek kaçak: Akatsuki'den de senin örgütünden de değil, serbest, güçlü
static func _bas_olur(p: Dictionary) -> bool:
	if not WP().alive(p) or not WP().is_rogue(p) or int(p["level"]) < 45 or p.get("missing", false) or p.has("jailed"):
		return false
	return not WorldAkatsuki.is_member(p) and not p.get("porg", false)


static func _bos(p: Dictionary) -> bool:
	return not p.is_empty() and WorldDay._free(p) and not p.has("jailed")


static func _zayif(p: Dictionary) -> float:
	return 100.0 - float(p.get("loyalty", 60)) + (35.0 if p.get("grief", false) else 0.0) + (25.0 if WorldDay.dream(p) in ["guc", "intikam"] else 0.0)


## Köyde yaşayan, chūnin ve üstü gerçek kişiler (örgüt makamlara yakın birini ister)
static func _kisiler(vid: String) -> Array:
	return WP().all().values().filter(func(p): return String(p["village"]) == vid and int(p["rank"]) >= 1 and _bos(p))


## Örgütün işi: gerçek sonuç + kayıt
static func _is(o: Dictionary) -> void:
	var vid := String(o["vid"])
	var tx := ""
	match String(o["tur"]):
		"mal":
			tx = T("Hastaneye giden ilaç sandıkları gece ambardan kayboldu.")
			var l: Dictionary = WP().get_p(String(o["lider"]))
			if not l.is_empty():
				l["level"] = int(l["level"]) + 1   # paranın aldığı güç
		"sir":
			var h: Array = _kisiler(vid).filter(func(p): return String(p["id"]) != String(o["kos"]))
			if h.is_empty():
				tx = T("Bir devriyenin yolu satılmış.")
			else:
				var y: Dictionary = h.pick_random()
				y["hurt_t"] = Aging.clock() + randf_range(500.0, 900.0)
				WP().log_event(y, "Yolu satılmış bir devriyede pusuya düştü, yaralandı")
				tx = T("Bir devriyenin yolu satılmış: %s pusuda yaralandı.") % String(y["name"])
		"kan":
			tx = T("Mezarlıkta bir mezar açılmış. İçi boş.")
			var l2: Dictionary = WP().get_p(String(o["lider"]))
			if not l2.is_empty():
				WP()._learn(l2)
		"para":
			tx = T("Köyün kasasından çıkan mühürlü kese yerine varmadı.")
	o["son"] = bugun()
	(o["olay"] as Array).append({"gun": bugun(), "tx": tx, "yer": Missions._inside(vid, 0.3, 0.7)})
	while (o["olay"] as Array).size() > 5:
		(o["olay"] as Array).pop_front()
	LazyFx.g("WorldRelations")._news("%s: %s" % [WP().vname(vid), tx], Color(1, 0.75, 0.55))
	if vid == Progress.home() and uygun() and not acik(o):
		var msg: String = T("%s seni çağırıyor: %s Bu iş görev masasında senin adınla duruyor.") % [Kage.kage_name(vid), tx]
		if Game.player != null and LazyFx.g("VillageFall").vid_at(Game.player.global_position, 1.0) == vid and (Interiors.inst == null or Interiors.inst.inside == ""):
			LazyFx.g("ClanIssues").messenger(vid, "", msg, true)
		else:
			Hud.banner(T("ULAK ŞAHİN"), msg, Color(0.8, 0.85, 1.0))


static func _gun(o: Dictionary) -> void:
	var l: Dictionary = WP().get_p(String(o["lider"]))
	if l.is_empty() or not WP().alive(l) or l.has("jailed") or not WP().is_rogue(l):   # başsız kaldı
		_bitir(o, T("%s başsız kaldı ve dağıldı.") % String(o["ad"]))
		return
	var k: Dictionary = WP().get_p(String(o["kos"]))
	if not acik(o) and not _bos(k):
		var ks: Array = _kisiler(String(o["vid"])).filter(func(p): return int(p.get("loyalty", 60)) < 60)
		if ks.is_empty():
			_bitir(o, T("%s köyde tutunamadı, izi kesildi.") % String(o["ad"]))
			return
		o["kos"] = String(ks.pick_random()["id"])
	if bugun() - int(o["son"]) >= 3 and LazyFx.g("Zincir").birik(o, "is", 0.55):
		_is(o)
		if (o["olay"] as Array).size() % 2 == 0:
			o["guc"] = mini(5, int(o["guc"]) + 1)
	if int(o["guc"]) >= 5 and LazyFx.g("Zincir").birik(o, "cinayet", 0.3):   # büyüyen örgüt adam öldürür
		var h: Array = _kisiler(String(o["vid"])).filter(func(p): return int(p["rank"]) <= 2 and String(p["id"]) != String(o["kos"]) and WorldDay.friend_of(String(p["id"])) == "")
		if not h.is_empty():
			var q: Dictionary = h.pick_random()
			WP()._die(q, "%s onu susturdu" % String(o["ad"]))
			LazyFx.g("WorldRelations")._news(T("%s evinde ölü bulundu. Duvarda bir işaret: %s.") % [String(q["name"]), String(o["ad"])], Color(1, 0.55, 0.45))
			o["guc"] = 3
	if acik(o):
		if bugun() - int(o["dosya"]["gun"]) > SURE and Missions.active().get("tokumu", "") != o["id"]:
			o.erase("dosya")
			o["npc"] = bugun()
			Missions._rep(String(o["vid"]), -5)
			Hud.banner(T("DOSYA ELİNDEN ALINDI"), T("%s bekleyemedi. %s dosyası başka bir jōnine verildi.") % [Kage.kage_name(String(o["vid"])), String(o["ad"])], Color(1, 0.65, 0.45))
		return
	# köyün başka jōnini: dosya bir süre sahipsiz kalırsa (senin köyünde sana birkaç gün tanınır)
	var bekle := 6 if String(o["vid"]) == Progress.home() and uygun() else 3
	if bugun() - int(o["gun"]) >= bekle and LazyFx.g("Zincir").birik(o, "iz", 0.1):
		var js: Array = _kisiler(String(o["vid"])).filter(func(p): return int(p["rank"]) >= 2 and String(p["id"]) != String(o["kos"]))
		if js.is_empty():
			return
		var j: Dictionary = js.pick_random()
		if float(j["level"]) * 1.05 >= float(l["level"]):
			WP().log_event(j, "%s örgütünü çökertti" % String(o["ad"]))
			if _bos(k):
				_hapse(k, String(o["vid"]))
			if float(j["level"]) >= float(l["level"]) * 1.2:   # açık farkla üstünse sağ yakalar
				LazyFx.g("Capture").npc_jail(l, LazyFx.g("Capture")._npc_where(l, false), "%s yakaladı" % String(j["name"]))
			_bitir(o, T("%s, %s örgütünü çökertti. İçerideki adam: %s.") % [String(j["name"]), String(o["ad"]), String(k.get("name", "?"))])
		else:
			j["hurt_t"] = Aging.clock() + 800.0
			o["yuva"] = Missions._spot(String(o["vid"]), 450, 900)
			LazyFx.g("WorldRelations")._news(T("%s, %s örgütünün izini sürerken pusuya düştü, yaralı döndü.") % [String(j["name"]), String(o["ad"])], Color(1, 0.7, 0.5))


static func _bitir(o: Dictionary, haber: String) -> void:
	(D()["orgs"] as Array).erase(o)
	if haber != "":
		LazyFx.g("WorldRelations")._news(haber, Color(0.75, 0.9, 1.0))


## Köyün kendi hapishanesi: kaçak değil, köylü tutuklu
static func _hapse(p: Dictionary, vid: String) -> void:
	p["missing"] = true
	p["jailed"] = {"at": vid, "t0": Time.get_unix_time_from_system(), "tries": 0}
	WP().log_event(p, "Köstebek olduğu ortaya çıktı, tutuklandı")
	WorldDay.clear_person(String(p["id"]))


# ====================================================================== şüphelinin görünen özellikleri
static func sac(p: Dictionary) -> String:
	var v = WP().look_of(p).get("hair", Color(0.1, 0.1, 0.1))
	var c: Color = v if v is Color else Color.html(String(v))
	if c.v < 0.27:
		return "siyah"
	if c.s < 0.2:
		return "beyaz" if c.v > 0.72 else "gri"
	if c.h < 0.03 or c.h > 0.94:
		return "kızıl"
	if c.h < 0.115:
		return "kahverengi" if c.v < 0.7 else "turuncu"
	if c.h < 0.19:
		return "sarı" if c.v > 0.5 else "kahverengi"
	if c.h < 0.45:
		return "yeşil"
	return "mavi" if c.h < 0.7 else "mor"


static func ozellik(p: Dictionary, k: String):
	match k:
		"cins": return bool(p["female"])
		"sac": return sac(p)
		"klan": return String(p.get("clan", "")) != ""
		"doga": return String((p["els"] as Array)[0])
		"rutbe": return int(p["rank"]) >= 2
	return null


static func uyar(p: Dictionary, k: String, v) -> bool:
	return String(v) in (p["els"] as Array) if k == "doga" else ozellik(p, k) == v


static func delil_yazi(k: String, v) -> String:
	match k:
		"cins": return T("Tozda dar ve hafif bir ayak izi var: kadın ayağı.") if v else T("Tozda geniş ve ağır bir ayak izi var: erkek ayağı.")
		"sac": return T("Kilidin yayına bir tel saç takılmış. Rengi %s.") % T(String(v))
		"klan": return T("Mühür, klanların çocuklarına öğrettiği usulle çözülmüş. Yapan klanlı biri.") if v else T("Mühür, Akademi'de öğretilen düz usulle çözülmüş. Klanlılar böyle çözmez.")
		"doga": return T("Kapıdaki iz taze: %s chakrası.") % DOGA_AD.get(String(v), String(v))
		"rutbe": return T("Kilit zorlanmamış. Bu kapının anahtarı yalnız jōninlerde var.") if v else T("Jōnin kapısı hiç açılmamış, içeri nöbet penceresinden girilmiş. Yapan chūnin.")
	return ""


static func soz_yazi(k: String, v) -> String:
	match k:
		"cins": return T("Yüzünü görmedim ama fısıldıyordu. Kadın sesiydi.") if v else T("Yüzünü görmedim ama fısıldıyordu. Erkek sesiydi.")
		"sac": return T("Rüzgâr başlığını açtı. Saçı bir an ay ışığında kaldı; rengi %s idi.") % T(String(v))
		"klan": return T("Yanındakine klanının sözünü etti. Hangi klan, duyamadım.") if v else T("Yanındakine, arkamda klan yok benim, dedi. Bunu duydum.")
		"doga": return T("Karanlıkta avucunda bir an %s parladı. Sonra söndürdü.") % T(DOGA.get(String(v), String(v)))
		"rutbe": return T("Yanındaki ona jōnin-san diye seslendi.") if v else T("Yanındaki ona chūnin-san diye seslendi.")
	return ""


## Kartta görünen: oyuncu delille bunu karşılaştırır
static func kart_yazi(p: Dictionary) -> Array:
	var els: Array = (p["els"] as Array).map(func(e): return DOGA_AD.get(String(e), String(e)))
	return [T("Kadın") if p["female"] else T("Erkek"), T(WP().RANK_NAMES[clampi(int(p["rank"]), 0, 3)]),
		(T("%s klanı") % LazyFx.g("ClanPolitics").cn(String(p["clan"]))) if String(p.get("clan", "")) != "" else T("Klansız"),
		T("Saçı %s") % T(sac(p)), T("Doğası %s") % ", ".join(PackedStringArray(els))]


# ====================================================================== dosyanın kurulması
## Olay yeri ilanı asılınca hazırlanır ("taslak"), olay yeri incelenince dosya olur: yerde bulunan izler gerçek delillerdir.
## Dört masum + köstebek: üç delil tek başına yetmez, doğru tanığın sözüyle birlikte yalnız köstebeği bırakır
static func dosya_kur(o: Dictionary) -> bool:
	var k: Dictionary = WP().get_p(String(o["kos"]))
	if not _bos(k):
		return false
	var c: Array = _kisiler(String(o["vid"])).filter(func(p): return String(p["id"]) != String(k["id"]))
	if c.size() < 4:
		return false
	var en := []
	var enp := -1e9
	for deneme in 260:
		c.shuffle()
		var m: Array = c.slice(0, 4)
		var ks := ["cins", "sac", "klan", "doga", "rutbe"]
		ks.shuffle()
		var kalan := m.duplicate()
		var puan := 0.0
		for i in 3:
			var ele := kalan.filter(func(p): return not uyar(p, ks[i], ozellik(k, ks[i])))
			puan += 1.0 if ele.size() in [1, 2] else -2.0
			kalan = kalan.filter(func(p): return uyar(p, ks[i], ozellik(k, ks[i])))
		var son := kalan.filter(func(p): return uyar(p, ks[3], ozellik(k, ks[3])))
		puan += 4.0 if kalan.size() == 1 else (1.0 if kalan.size() == 2 else -3.0)
		puan += 6.0 if son.is_empty() else -8.0 * son.size()
		if puan > enp:
			enp = puan
			en = [m, ks]
	var ks2: Array = en[1]
	var sup: Array = (en[0] as Array).map(func(p): return String(p["id"])) + [String(k["id"])]
	sup.shuffle()
	var delil := []
	for i in 3:
		delil.append([ks2[i], ozellik(k, ks2[i])])
	# yalancı: delillerden birinin tersini söyler (bir masuma uyan değer)
	var yk := ""
	var yv = null
	for i in 3:
		for p in en[0]:
			if not uyar(p, ks2[i], ozellik(k, ks2[i])):
				yk = ks2[i]
				yv = ozellik(p, yk)
	if yk == "":
		yk = "cins"
		yv = not bool(k["female"])
	var bag := ""
	for q in WorldDay._bonds(k):
		if _bos(q) and String(q["village"]) == String(o["vid"]) and not String(q["id"]) in sup:
			bag = String(q["id"])
			break
	var kayit := {}
	for id in sup:
		var p2: Dictionary = WP().get_p(id)
		var a := WorldDay.act_of(p2, "gece")
		if a == "senlik" or (id == String(k["id"]) and a in ACIK):
			a = "ev"
		kayit[id] = a
	o["taslak"] = {"gun": bugun(), "sup": sup, "delil": delil, "soz": [[ks2[3], ozellik(k, ks2[3]), "", true], [yk, yv, bag, false]], "kayit": kayit,
		"bul": {}, "ele": {}, "yuva": 0, "hak": 2, "son": "", "sira": randi() % 2}
	return true


static func _g(o: Dictionary, k: String) -> bool:
	return bool((o["dosya"]["bul"] as Dictionary).get(k, false))


# ====================================================================== görevler
## Görev masasındaki ilan (Missions.board_missions): dosya yoksa olay yeri, varsa sıradaki iz
static func pano(vid: String) -> Array:
	if vid != Progress.home() or not uygun():
		return []
	var o := koyde(vid)
	if o.is_empty() or (o["olay"] as Array).is_empty():
		return []
	if not acik(o):
		return [gorev(o, "yer")] if _taslak(o) else []
	for t in ["yer", "tanik", "kurye"]:
		if not _g(o, t):
			return [gorev(o, t)]
	return [gorev(o, "baskin")] if int(o["dosya"]["yuva"]) > 0 else []


static func _taslak(o: Dictionary) -> bool:
	var t: Dictionary = o.get("taslak", {})
	if not t.is_empty() and String(o["kos"]) in t["sup"] and (t["sup"] as Array).all(func(id): return _bos(WP().get_p(String(id)))):
		return true
	return dosya_kur(o)


static func damga() -> int:
	var o := koyde(Progress.home()) if uygun() else {}
	return 0 if o.is_empty() else hash([o["id"], (o["olay"] as Array).size(), acik(o), (o["dosya"]["bul"] as Dictionary).size() if acik(o) else 0, int(o["dosya"]["yuva"]) if acik(o) else 0]) % 100000


static func gorev(o: Dictionary, tur: String, kim := "") -> Dictionary:
	var vid := String(o["vid"])
	var kage := Missions._inside(vid, 0.0, 0.2)
	var son: Dictionary = (o["olay"] as Array).back()
	var m := {"village": vid, "giver": "Kage", "hook": "Tokumu.done", "tokumu": String(o["id"]), "tis": tur, "rank": "A"}
	var rapor := {"kind": "goto", "at": kage, "r": 18.0, "name": "Kage Kulesi", "text": "Kage'ye rapor ver."}
	match tur:
		"yer":
			m["title"] = T("Tokumu: Olay Yeri")
			m["brief"] = T("%s Bu, adı fısıltıyla söylenen bir örgütün işi: %s. İçeriden biri kapıyı açtı. Kimseye söyleme; dosya yalnız sende. Önce olay yerine bak.") % [String(son["tx"]), String(o["ad"])]
			m["steps"] = [{"kind": "collect", "at": son["yer"], "item": "ipucu", "n": 3, "spread": 9, "work": "clue", "label": "[F] İzi incele", "clues": ["prints", "bandana", "ash"],
				"finds": (o["taslak"]["delil"] as Array).map(func(s): return delil_yazi(String(s[0]), s[1])),
				"text": "Olay yerindeki izleri incele (3)."}]
		"tanik":
			m["title"] = T("Tokumu: İki Tanık")
			m["rank"] = "B"
			m["brief"] = T("O gece sokakta olan iki kişi var. İkisini de dinle. Söyledikleri birbirini tutmuyorsa, hangisinin izlerle çeliştiğine bak.")
			var sz: Array = (o["dosya"]["soz"] as Array).duplicate()
			if int(o["dosya"]["sira"]) == 1:
				sz.reverse()
			var st := []
			for i in 2:
				var s: Array = sz[i]
				var p: Dictionary = WP().get_p(String(s[2]))
				var n: Dictionary = WorldNews._person_npc("tanik%d" % i, p) if _bos(p) else Missions._npc("tanik%d" % i, _tanik_ad(o, i), "civ", vid)
				_ad_yaz(s, String(n["name"]))
				st.append({"kind": "talk", "at": Missions._inside(vid, 0.2, 0.6), "npc": n, "busy": "sweep" if p.is_empty() else "", "text": T("Tanığı dinle: %s.") % String(n["name"]),
					"say": soz_yazi(String(s[0]), s[1]), "choices": [
						{"label": T("Bundan emin misin?"), "reply": T("Karanlıktı ama kör değilim. Söylediğimi söyledim.")},
						{"label": T("Bunu benden başka kimseye anlatma."), "reply": T("Zaten uykum kaçtı. Kime anlatayım?")}]})
			m["steps"] = st
		"kurye":
			var yv: Array = o["yuva"]
			var ta := Missions._near_spot(yv, 190, 240)
			m["title"] = T("Tokumu: Gece Kuryesi")
			m["brief"] = T("%s örgütünün kuryesi gece yarısı köyün dışından geçiyor. Yakalama, izle. Seni yuvaya kendi ayağıyla götürsün. Fark ederse yuva sabaha kalmaz boşalır.") % String(o["ad"])
			m["steps"] = [{"kind": "goto", "at": Missions._near_spot(ta, 25, 40), "r": 14.0, "night": true, "name": T("Kuryenin yolu"), "text": T("Gece kuryenin geçeceği yola git.")},
				{"kind": "tail", "at": ta, "to": yv, "enemy": "rogue", "suspect": {"name": T("Kurye"), "hp": 900.0, "level": 30, "power": 2.0, "flee": true},
					"text": T("Kuryeyi uzaktan izle; arkasına baktığında görüş alanında kalma.")}]
		"yuzles":
			var p3: Dictionary = WP().get_p(kim)
			m["kim"] = kim
			m["title"] = T("Tokumu: Yüzleşme")
			m["brief"] = T("Dosyadaki ad: %s. Yanılıyorsan bunu geri alamazsın.") % String(p3["name"])
			m["steps"] = [{"kind": "talk", "at": Missions._inside(vid, 0.3, 0.65), "npc": WorldNews._person_npc("supheli", p3), "text": T("%s ile yüzleş.") % String(p3["name"]),
				"say": T("Bu saatte, bu yüzle... Hayırdır? Bir şey mi oldu?"), "choices": [
					{"label": T("O gece neredeydin?"), "reply": T("O gece mi? %s. Neden soruyorsun?") % T(savunma(o, kim))},
					{"label": T("%s adını duydun mu?") % String(o["ad"]), "reply": T("...Duymayan kaldı mı? Çocuklar bile fısıldıyor.")}]}]
		"baskin":
			var l: Dictionary = WP().get_p(String(o["lider"]))
			var dy: Dictionary = o["dosya"]
			var kacar: bool = int(dy["yuva"]) < 2 and int(o["guc"]) >= 3   # yuvanın yeri doğrulanmadı ve örgüt büyük: gözcüsü uyarır
			var n2 := clampi(2 + int(o["guc"]), 3, 6)
			if String(dy["son"]) == "cift":
				n2 = n2 + 2 if dy.get("ihanet", false) else maxi(2, n2 - 2)
			m["rank"] = "S"
			m["title"] = T("Tokumu: %s Yuvası") % String(o["ad"])
			m["brief"] = T("Yuvanın yeri elinde. Başlarında Bingo Kitabı'ndan biri var: %s. Bu gece bitsin. Dostlarını yanına alabilirsin.") % String(l.get("name", "?"))
			m["kacti"] = kacar
			m["steps"] = [{"kind": "goto", "at": Missions._near_spot(o["yuva"], 100, 140), "r": 14.0, "night": true, "name": T("Yuvanın yakını"), "text": T("Gece yuvanın yakınına var.")},
				{"kind": "kill", "at": o["yuva"], "enemy": "rogue", "n": n2, "camp": true, "lair": "yuva", "text": T("%s yuvasını dağıt.") % String(o["ad"]),
					"boss": {"name": T("%s vekili") % String(o["ad"]), "hp": 2200.0, "level": 40, "power": 2.5} if kacar else {"name": String(l.get("name", "?")), "person": String(o["lider"])}},
				rapor]
	return m


static func _tanik_ad(o: Dictionary, i: int) -> String:
	var r := RandomNumberGenerator.new()
	r.seed = hash("%s|tanik%d" % [o["id"], i])
	return LazyFx.g("MissionGen")._person(r)


## Tanığın adı söze yazılır (dosyada kim ne dedi görünsün): söz = [özellik, değer, kişi kimliği, doğru mu, ad]
static func _ad_yaz(s: Array, ad: String) -> void:
	while s.size() < 5:
		s.append("")
	s[4] = ad


## Şüphelinin o gece için söylediği yer
static func savunma(o: Dictionary, id: String) -> String:
	return {"nobet": "Kapıda nöbetteydim", "devriye": "Devriyedeydim", "cati": "Çatı nöbetindeydim", "hasta": "Hastanede yatıyordum", "gorev": "Köyde bile değildim, görevdeydim",
		"antrenman": "Sahada tek başıma çalışıyordum", "meyhane": "İçiyordum, yalnız"}.get(String(o["dosya"]["kayit"].get(id, "ev")), "Evdeydim, uyuyordum")


# ====================================================================== sonuçlar (Missions._call_hook)
static func done(m: Dictionary, ok: bool) -> void:
	var o := org(String(m.get("tokumu", "")))
	if o.is_empty():
		return
	var tur := String(m.get("tis", ""))
	if not ok:
		if tur in ["kurye", "baskin"]:
			_tasin(o)
			Hud.msg(T("%s yuvasını taşıdı. İz yeniden sürülecek.") % String(o["ad"]), Color(1, 0.7, 0.5), 6.0)
		return
	if not acik(o):
		if tur != "yer" or not o.has("taslak"):
			return
		o["dosya"] = o["taslak"]
		o["dosya"]["gun"] = bugun()
		o.erase("taslak")
	var d: Dictionary = o["dosya"]
	match tur:
		"yer":
			d["bul"]["yer"] = true
			_bildir(o, T("Üç delil dosyada. Beş kişinin o kapıya eli uzanıyor; biri onların adamı."))
		"tanik":
			d["bul"]["tanik"] = true
			_bildir(o, T("İki söz dosyada. İz yalan söylemez, insan söyler."))
		"kurye":
			d["bul"]["kurye"] = true
			var fl: Dictionary = m.get("flags", {})
			d["yuva"] = maxi(int(d["yuva"]), 1 if fl.get("detected", false) or fl.get("tail_lost", false) else 2)
			_bildir(o, T("Yuvayı gördün, seni kimse görmedi.") if int(d["yuva"]) == 2 else T("Yuvanın yerini biliyorsun ama kurye seni gördü. Başları orada olmayabilir."))
		"yuzles":
			_hukum(o, String(m["kim"]))
		"baskin":
			_son(o, m)


static func _bildir(o: Dictionary, tx: String) -> void:
	Hud.dialog(T("Dosya: %s") % String(o["ad"]), tx, [{"label": T("Dosyayı aç"), "cb": func(): ac()}, {"label": T("Sonra"), "cb": func(): pass}])


static func ac() -> void:
	LazyFx.g("TokumuPanel").ac()


static func _tasin(o: Dictionary) -> void:
	o["yuva"] = Missions._spot(String(o["vid"]), 450, 900)
	if acik(o):
		o["dosya"]["yuva"] = 0
		(o["dosya"]["bul"] as Dictionary).erase("kurye")


## Nöbet defteri: masada okunur; yanında başkası olanlar temize çıkar
static func defter(o: Dictionary) -> void:
	o["dosya"]["bul"]["defter"] = true


static func defter_yazi(o: Dictionary, id: String) -> String:
	var a := String(o["dosya"]["kayit"].get(id, "ev"))
	return {"nobet": T("O gece kapı nöbetinde (yanında eşi var)"), "devriye": T("O gece devriyede (takımı doğruluyor)"), "cati": T("O gece çatı nöbetinde (defterde imzalı)"),
		"hasta": T("O gece hastanede (yatağı dolu)"), "gorev": T("O gece köy dışında, görevde")}.get(a, T("O gece için kaydı yok"))


static func temiz(o: Dictionary, id: String) -> bool:
	return _g(o, "defter") and String(o["dosya"]["kayit"].get(id, "ev")) in ACIK


## Tanığın yüzüne vurmak: yalancıysa çözülür ve yuvayı söyler; doğru söylemişse gücenir
static func yuzune_vur(o: Dictionary, i: int) -> void:
	var s: Array = o["dosya"]["soz"][i]
	o["dosya"]["bul"]["vurdu"] = true
	if bool(s[3]):
		Missions._rep(String(o["vid"]), -4)
		Hud.dialog(String(s[4]), T("Gördüğümü söyledim, karşılığı bu mu? Bir daha kapımı çalma."), [{"label": T("Dosyaya dön"), "cb": func(): ac()}])
		return
	o["dosya"]["bul"]["yalan"] = true
	o["dosya"]["yuva"] = maxi(1, int(o["dosya"]["yuva"]))
	var p: Dictionary = WP().get_p(String(s[2]))
	Hud.dialog(String(s[4]), (T("...Yalan söyledim. Onu korumak istedim, çünkü başka kimsem yok. Adını benden duyamazsın. Ama yerlerini biliyorum; oraya bir kere yemek götürdüm.") if not p.is_empty()
		else T("...Yalan söyledim. Kapıma bir kese bıraktılar, içinde çocuğumun adı yazıyordu. Adını bilmem. Ama nereye gittiklerini gördüm.")), [{"label": T("Dosyaya dön"), "cb": func(): ac()}])


# ====================================================================== hüküm
static func _hukum(o: Dictionary, id: String) -> void:
	var p: Dictionary = WP().get_p(id)
	var d: Dictionary = o["dosya"]
	var vid := String(o["vid"])
	var fid: String = WorldDay.friend_of(id)
	if id != String(o["kos"]):
		p["loyalty"] = maxi(0, int(p.get("loyalty", 60)) - 20)
		WP().log_event(p, "Köstebeklikle suçlandı; suçsuzdu")
		Missions._rep(vid, -8)
		if fid != "":
			LazyFx.g("Friends").add_bond(fid, -15, true)
		d["ele"][id] = true
		d["hak"] = int(d["hak"]) - 1
		o["guc"] = mini(5, int(o["guc"]) + 1)
		_tasin(o)
		var son: bool = int(d["hak"]) <= 0
		var tx := T("Ben mi? ...Bu köy için kanım aktı. Defterini iyi oku, sonra yüzüme bak. Bunu unutmayacağım.")
		if son:
			tx += "\n\n" + T("(İkinci kez yanıldın. %s dosyayı senden aldı.)") % Kage.kage_name(vid)
			o.erase("dosya")
			o["gun"] = bugun()
		else:
			tx += "\n\n" + T("(Yanıldın. Örgüt haberi aldı, yuvasını taşıdı. Bir hakkın kaldı.)")
		Hud.dialog(String(p["name"]), tx, [])
		var ky := _yanimda(String(p["name"]))
		if ky != null:
			ky.line = T("Seninle konuşacak bir şeyim kalmadı.")
		return
	var op := [{"label": T("Tutuklusun. Ellerini göster."), "cb": func(): _tutukla(o, p)},
		{"label": T("Onlara bundan sonra benim yazdığımı götüreceksin."), "cb": func():
			d["son"] = "cift"
			d["yuva"] = 2
			var kc := _yanimda(String(p["name"]))
			if kc != null:
				kc.line = T("Burada görülmeyelim. Yazacağın varsa yaz, götürürüm.")
			d["ihanet"] = LazyFx.g("Zincir").inat(String(p["id"]), "ihanet") < (0.12 if fid != "" or int(p.get("loyalty", 60)) >= 45 else 0.4)
			Hud.dialog(String(p["name"]), T("...Peki. Yuvanın yerini de söylerim, nöbetlerini de. Yeter ki adım taşa yazılmasın."), [{"label": T("Dosyayı aç"), "cb": func(): ac()}])},
		{"label": T("Bu gece köyden çık. Seni görmedim."), "cb": func():
			d["son"] = "kac"
			d["yuva"] = 2
			if fid != "":
				LazyFx.g("Friends").add_bond(fid, 20, true)
			WP().defect(p, "Köstebek olduğu ortaya çıkınca köyünden kaçtı")
			WorldDay.clear_person(String(p["id"]))
			var kk := _yanimda(String(p["name"]))
			if kk != null:
				kk.line = ""
				MissionWork.I().walk_off(kk)
			if not LazyFx.g("HomeLife").night():   # gündüz: kapıdaki nöbetçi görür
				Missions._rep(vid, -15)
				Hud.msg(T("Kapıdaki nöbetçi ikinizi görmüş. Bunu Kage de duydu."), Color(1, 0.65, 0.45), 6.0)
			Hud.dialog(String(p["name"]), T("Bunu neden yaptığını bilmiyorum. Yuva, kuru derenin ardında. Başka borcum kalmasın."), [{"label": T("Dosyayı aç"), "cb": func(): ac()}])}]
	Hud.dialog(String(p["name"]), itiraf(p), op)


## İtiraf, kişinin gerçek hâlinden
static func itiraf(p: Dictionary) -> String:
	if p.get("grief", false):
		var c: Dictionary = WP().get_p(String(p.get("close", "")))
		if not c.is_empty() and not WP().alive(c):
			return T("%s öldüğünde köy bir taş dikti, o kadar. Adını soran tek kişi onlardı. Evet, kapıyı ben açtım.") % String(c["name"])
		return T("Kaybım için köy bir taş dikti, o kadar. Halimi soran tek kişi onlardı. Evet, kapıyı ben açtım.")
	if WorldDay.dream(p) in ["guc", "intikam"]:
		return T("Bu köyde yıllarca sıra bekledim. Onlar bir gecede verdi. Pişman mıyım? Yalnız yakalandığım için.")
	if not LazyFx.g("WorldKin").kids_of(p).is_empty():
		return T("Çocuğumun yolunu, saatini, sınıfını biliyorlardı. Sen olsan ne yapardın? Evet. Bendim.")
	return T("İlk seferinde yalnız bir pencereyi açık bıraktım. İkincide geri dönmek için geçti. Evet. Bendim.")


## Yüzleştiğin kişi: görev bitince de bir süre orada durur
static func _yanimda(ad: String) -> QuestNPC:
	for n in Game.get_tree().get_nodes_in_group("talkers"):
		if n is QuestNPC and n.display == ad and Game.player != null and n.global_position.distance_to(Game.player.global_position) < 60.0:
			return n
	return null


## Karşı koymadı: nöbetçiye teslim edilir (ekran kararır, kişi götürülmüştür)
static func _goturuldu(ad: String) -> void:
	var II = Interiors.inst
	await II._fade(1.0, 0.3)
	var n := _yanimda(ad)
	if n != null:
		n.queue_free()
	await Game.get_tree().create_timer(0.4).timeout
	await II._fade(0.0, 0.4)


static func _tutukla(o: Dictionary, p: Dictionary) -> void:
	var d: Dictionary = o["dosya"]
	var vid := String(o["vid"])
	d["son"] = "tutuk"
	d["yuva"] = maxi(1, int(d["yuva"]))
	if WorldDay.friend_of(String(p["id"])) != "" or int(p.get("loyalty", 60)) >= 45 or LazyFx.g("Zincir").inat(String(p["id"]), "teslim") < 0.35:
		_hapse(p, vid)
		Hud.dialog(String(p["name"]), T("Direnmeyeceğim. ...Aileme kendim anlatsaydım keşke."), [{"label": T("Nöbetçiye teslim et"), "cb": func():
			await _goturuldu(String(p["name"]))
			ac()}])
		return
	var pl = Game.player
	var AN = LazyFx.g("TakimAntrenman").I()
	WorldDay.clear_person(String(p["id"]))
	var g := _yanimda(String(p["name"]))   # konuştuğun kişi dövüşçüye dönüşür, yerinde kopyası kalmaz
	var yer: Vector3 = pl.global_position + Vector3(4, 0.2, 0)
	if g != null:
		yer = g.global_position + Vector3.UP * 0.1
		g.queue_free()
	var e: Enemy = AN._rakip(WP().arch_of(p), yer)
	Hud.banner(T("DİRENİYOR"), T("%s teslim olmuyor. Yakala, öldürme.") % String(p["name"]), Color(1, 0.6, 0.45))
	var s: float = await AN._dovus_bekle(e, 240.0)
	if s >= 1.0:
		_hapse(p, vid)
		Hud.banner(T("KÖSTEBEK YAKALANDI"), String(p["name"]), Color(0.7, 0.95, 0.75))
	else:
		WP().defect(p, "Köstebek olduğu ortaya çıkınca dövüşerek köyünden kaçtı")
		Hud.banner(T("KÖSTEBEK KAÇTI"), T("%s çatıların üstünden kayboldu. Artık bir kaçak.") % String(p["name"]), Color(1, 0.6, 0.45))
	Game.save_soon()


# ====================================================================== baskından sonra
static func _son(o: Dictionary, m: Dictionary) -> void:
	var d: Dictionary = o["dosya"]
	var vid := String(o["vid"])
	var k: Dictionary = WP().get_p(String(o["kos"]))
	var l: Dictionary = WP().get_p(String(o["lider"]))
	var kok: bool = String(d["son"]) == ""
	var tx: String = T("%s artık yok.") % String(o["ad"])
	if m.get("kacti", false):
		tx += " " + T("Ama %s yuvada değildi. Bir gün başka bir adla döner.") % String(l.get("name", "?"))
	else:
		tx += " " + T("Başlarındaki %s de yok artık.") % String(l.get("name", "?"))
	if kok:
		tx += "\n\n" + T("İçerideki adamlarını bulamadın. Kapıyı açan el hâlâ köyde.")
		D()["kok"][vid] = String(o["kos"])
	else:
		D()["kok"].erase(vid)
		if String(d["son"]) == "cift" and _bos(k):
			if d.get("ihanet", false):
				tx += "\n\n" + T("%s onlara geleceğini söylemiş. Seni bekliyorlardı.") % String(k["name"])
				_hapse(k, vid)
			else:
				k["loyalty"] = mini(100, int(k.get("loyalty", 50)) + 25)
				WP().log_event(k, "Köstebekken köyü için çalıştı, bağışlandı")
				tx += "\n\n" + T("%s sözünü tuttu. Adı dosyada kalmayacak.") % String(k["name"])
	tx += "\n\n" + T("Yuvada bir defter buldun. Kimin ne sattığı, kimin ne aldığı yazıyor. Alıcıların başında %s var.") % WP().vname(_alici(vid))
	D()["cozulen"] = int(D()["cozulen"]) + (0 if kok else 1)
	Missions._rep(vid, 6 if kok else 16)
	Progress.add_ryo(1500 if kok else 4000)
	LazyFx.g("Journal").add(T("%s örgütünü çökerttim.") % String(o["ad"]), "milestone")
	_bitir(o, T("%s örgütü çökertildi.") % String(o["ad"]))
	var al := _alici(vid)
	Hud.dialog(Kage.kage_name(vid), tx, [
		{"label": T("Defteri Kage'ye ver"), "cb": func():
			Missions._rep(vid, 10)
			LazyFx.g("WorldRelations").change(vid, al, -5)
			Hud.dialog(Kage.kage_name(vid), T("Bunu masamda tutacağım. %s elçisi bir daha gülümsediğinde önüne koyarım.") % WP().vname(al), [])},
		{"label": T("Defteri alıcısına sat"), "cb": func():
			Progress.add_ryo(6000)
			if LazyFx.g("Zincir").genel("defter", 0.4):
				Missions._rep(vid, -25)
				Hud.dialog(Kage.kage_name(vid), T("Defterin ellerinde olduğunu duydum. Bunu ya kaybettin ya sattın. İkisi de aynı kapıya çıkar."), [])
			else:
				Hud.msg(T("Kimse bir şey sormadı. +6.000 Ryō."), Color(1, 0.85, 0.5), 5.0)},
		{"label": T("Defteri yak: içinde korkutulmuş insanların adları da var"), "cb": func():
			for q in _kisiler(vid).slice(0, 6):
				q["loyalty"] = mini(100, int(q.get("loyalty", 60)) + 8)
			Hud.msg(T("Birkaç kişi o gece rahat uyudu. Köyün sadakati arttı."), Color(0.75, 0.95, 0.8), 6.0)}])
	Game.save_soon()


static func _alici(vid: String) -> String:
	var WR = LazyFx.g("WorldRelations")
	var en := ""
	for v in WR.GREAT:
		if v != vid and (en == "" or WR.rel(vid, v) < WR.rel(vid, en)):
			en = v
	return en
