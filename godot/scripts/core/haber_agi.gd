extends RefCounted
## Haber ağı (2026-12-30 kullanıcı: "bizim niye her şeyden haberimiz var, bir haber alma mekanizması lazım; adam nerede bilinmesin,
## peşine düşülsün; jinchūriki'ler köyde durmasın gezsin; çok basit de çok karmaşık da olmasın").
##  · HABER: başka köyde olan, yol boyuyla geçen bir süre sonra ve ancak insan içindeyken duyulur (köy, han, konak). Kendi köyün,
##    adının geçtiği olay ve savaş ilanı anında gelir. Kage'ye istihbarat, bilgi ağı örgütüne ajanlar her yerde ve daha çabuk ulaştırır.
##  · İZ: aranan kaçağın / gezgin jinchūriki'nin tam yeri bilinmez. Ok son bilinen bölgeye gider; oradaki iz sonraki noktayı verir.
##  · TANIK: köy içinde işlenen suç ancak gören varsa bilinir; yoksa kurban kayıp sayılır, birkaç gün sonra soruşturma açılır.
##  · SÖYLENTİ: başarın / başarısızlığın köylünün diline düşer.
## Kayıt: Game.profile["haber_agi"] = {"kuyruk", "iz", "dosya", "soylenti", "bilgi", "gez"}

const KUYRUK_EN := 16
const GUN := 1200.0            # oyunda 1 gün (Aging: 1 yıl = 2 gün = 2400 sn)
const DOST_YER := ["inn", "onsen", "shrine", "hamlet"]   # gezgin jinchūriki'nin uğradığı yerler

static var _ac := false        # kuyruktan çıkan haber yeniden beklemesin
static var _t := 0.0
static var _son := 0.0


static func L():
	return LazyFx.g("Lang")


static func D() -> Dictionary:
	var pr: Dictionary = Game.profile
	if not pr.get("haber_agi") is Dictionary:
		pr["haber_agi"] = {}
	var d: Dictionary = pr["haber_agi"]
	for k in ["kuyruk", "dosya", "soylenti"]:
		if not d.has(k):
			d[k] = []
	for k in ["iz", "bilgi", "gez"]:
		if not d.has(k):
			d[k] = {}
	return d


# ====================================================================== haber
## Ayarlar > "Dünya haberleri": yol (yoldan gelir), yakin (yalnız çevrem), hepsi (anında)
static func tarz() -> String:
	var t := String(Game.settings.get("haber_tarzi", ""))
	if t == "":
		return "yakin" if bool(Game.settings.get("news_near", false)) else "yol"
	return t


## Haber beklemeye alındıysa true: çağıran hiçbir şey göstermez, zamanı gelince aynı kapıdan yeniden verilir
static func beklet(tur: String, metin: String, col: Color, ek := "") -> bool:
	if _ac or Game.profile.is_empty() or Game.player == null or tarz() != "yol":
		return false
	var hepsi := metin + " " + ek
	var ad := String(Game.profile.get("name", ""))
	if ad.length() > 2 and ad in hepsi:
		return false
	var kucuk := hepsi.to_lower()
	for k in ["savaş ilan", "declared war", "ateşkes", "yok oldu"]:   # herkesin duyduğu büyük olay
		if k in kucuk:
			return false
	for f in LazyFx.g("Friends").all().values():
		var fa := String(f.get("name", ""))
		if fa.length() > 2 and fa in hepsi:
			return false
	var uz := -1.0
	var pm: Vector2 = Game.to_map(Game.player.global_position)
	for v in Game.world_info["villages"]:
		var vid := String(v["id"])
		if not String(v["name"]) in hepsi and not WorldPeople.vname(vid) in hepsi:
			continue
		var m := pm.distance_to(Vector2(float(v["x"]), float(v["y"])))
		if vid == Progress.home() and not Orgs.is_rogue() or m < float(v["r"]) * 1.4:
			return false   # kendi köyün / içinde bulunduğun köy: olay burnunun dibinde
		uz = m if uz < 0.0 else minf(uz, m)
	if uz < 0.0:
		if tur == "hud" or not ("akatsuki" in kucuk or "jinch" in kucuk or "kuyruk" in kucuk):
			return false   # nerede olduğu belli olmayan haber yerel sayılır
		if WorldAkatsuki.player_in():
			return false
		uz = 9000.0
	var sure := clampf(uz / 30.0, 120.0, 900.0) * (0.4 if istihbarat() else 1.0)
	var q: Array = D()["kuyruk"]
	if q.any(func(x): return String(x["m"]) == metin):
		return true
	q.append({"tur": tur, "m": metin, "ek": ek, "c": col.to_html(false), "t": Aging.clock() + sure})
	while q.size() > KUYRUK_EN:
		q.pop_front()
	return true


## Kage'nin istihbaratı ya da kendi bilgi ağı örgütün: haber seni bulur
static func istihbarat() -> bool:
	return Kage.is_kage() or (LazyFx.g("PlayerOrg").exists() and String(LazyFx.g("PlayerOrg").D().get("goal", "")) == "joho")


## Haber duyulabilecek yer: köy, han, konak, bina içi
static func insan_ici() -> bool:
	if Interiors.inst != null and Interiors.inst.inside != "":
		return not String(Interiors.inst.inside) in ["rogue_hideout", "lair_cave"]
	var p: Vector3 = Game.player.global_position
	if Crime._village_at(p) != "":
		return true
	var m: Vector2 = Game.to_map(p)
	for q in Game.pois:
		if String(q.get("t", "")) in ["inn", "hamlet", "onsen", "checkpoint"] and absf(float(q["x"]) - m.x) < 90.0 and absf(float(q["y"]) - m.y) < 90.0:
			return true
	return false


static func _ver(x: Dictionary) -> void:
	_ac = true
	var c := Color.html(String(x["c"]))
	match String(x["tur"]):
		"hud": Hud.news(String(x["m"]), String(x["ek"]), c)
		"canavar": TailedBeasts._news(String(x["ek"]), String(x["m"]), c)
		"iliski": WorldRelations._news(String(x["m"]), c)
		"aka": WorldAkatsuki._news(String(x["m"]), String(x["ek"]) == "1")
		_: WorldNews.headline(String(x["m"]), c)
	_ac = false


## Köylüye "neler oluyor" deyince: yoldaki haberlerden biri erkenden duyulur ("" = yok)
static func erken_haber() -> String:
	var q: Array = D()["kuyruk"]
	if q.is_empty():
		return ""
	var x: Dictionary = q.pop_front()
	_ver(x)
	return String(x["m"])


## WorldNews.tick çağırır
static func tick(dt: float) -> void:
	if Game.profile.is_empty() or Game.player == null or Game.paused:
		return
	_t -= dt
	if _t > 0.0:
		return
	_t = 1.0
	_son += 1.0
	var q: Array = D()["kuyruk"]
	if not q.is_empty() and _son >= 8.0 and (tarz() != "yol" or istihbarat() or insan_ici()):
		for x in q:
			if Aging.clock() >= float(x["t"]) or tarz() != "yol":
				q.erase(x)
				_son = 0.0
				_ver(x)
				break
	_dosyalar()
	for x in (D()["soylenti"] as Array).duplicate():
		if Aging.clock() - float(x["t"]) > GUN * 3.0:
			(D()["soylenti"] as Array).erase(x)


# ====================================================================== gezgin jinchūriki
## Taşıyıcının şu an bulunduğu yer: {"x", "z", "ad", "koy": bool}. Yarım-bir buçuk günde bir yer değiştirir; vaktinin üçte birini köyünde
## geçirir. Oyuncu yanındayken ya da dövüşürken yerinden oynamaz.
static func yer(bid: String, h: Dictionary) -> Dictionary:
	var g: Dictionary = D()["gez"]
	var ad := String(h.get("name", ""))
	var x: Dictionary = g.get(bid, {})
	if not x.is_empty() and String(x["kim"]) == ad and String(x["vid"]) == String(h.get("village", "")):
		if Aging.clock() < float(x["t"]) or TailedBeasts.host_fighting(bid):
			return x
		var pp: Vector3 = Game.player.global_position if Game.player != null else Vector3.INF
		if Vector2(pp.x - float(x["x"]), pp.z - float(x["z"])).length() < 900.0:
			return x
	var vid := String(h.get("village", ""))
	var v: Dictionary = Game.village(vid)
	if v.is_empty():
		return {}
	var yeni := {}
	if randf() > 0.34:
		var c := Vector2(float(v["x"]), float(v["y"]))
		var ad2 := String(x.get("ad", ""))
		var ls: Array = Game.pois.filter(func(q): return String(q.get("t", "")) in DOST_YER and String(q.get("name", "")) != ad2 \
			and Vector2(float(q["x"]), float(q["y"])).distance_to(c) < 9000.0)
		if not ls.is_empty():
			var q: Dictionary = ls.pick_random()
			var w: Vector3 = Game.from_map(Vector2(float(q["x"]), float(q["y"])))
			yeni = {"x": w.x, "z": w.z, "ad": String(q.get("name", "")), "koy": false}
	if yeni.is_empty():
		var e: Vector3 = Exams.find_point(["training"], vid)
		yeni = {"x": e.x, "z": e.z, "ad": WorldPeople.vname(vid), "koy": true}
	yeni.merge({"kim": ad, "vid": vid, "t": Aging.clock() + GUN * randf_range(0.5, 1.5)})
	g[bid] = yeni
	(D()["iz"] as Dictionary).erase("jin:" + bid)
	return yeni


## Oyuncu bu taşıyıcının varlığını ve son yerini öğrendi
static func ogren(bid: String) -> Dictionary:
	var h: Dictionary = TailedBeasts.host_of(bid)
	if h.is_empty():
		return {}
	var y := yer(bid, h)
	if y.is_empty():
		return {}
	var b := {"kim": String(h.get("name", "")), "x": y["x"], "z": y["z"], "ad": y["ad"], "t": Aging.clock()}
	(D()["bilgi"] as Dictionary)[bid] = b
	return b


## Taşıyıcı senin dostun, takım arkadaşın ya da örgüt üyen mi: izi sürülmez, köydeki antrenman alanında kopyası durmaz
## (2026-12-30 oyuncu: "takımıma aldığım jinchūriki için hâlâ antrenman alanını gösteriyor")
static func tanidik(bid: String, h: Dictionary) -> bool:
	if h.has("friend") or LazyFx.g("BeastTransfer").unique_name_match(bid, h) != "":
		return true
	var nm := String(h.get("name", ""))
	for id in LazyFx.g("Friends").party_ids():
		if String(LazyFx.g("Friends").all()[id].get("name", "")) == nm:
			return true
	return LazyFx.g("PlayerOrg").exists() and LazyFx.g("PlayerOrg").members().any(func(p): return String(p["name"]) == nm)


## Kendi köyünün jinchūriki'sini bilirsin; başkasını ancak duyunca
static func bilinen(bid: String) -> Dictionary:
	var h: Dictionary = TailedBeasts.host_of(bid)
	var b: Dictionary = (D()["bilgi"] as Dictionary).get(bid, {})
	if h.is_empty() or h.get("rogue", false) or tanidik(bid, h) or LazyFx.g("BeastTransfer").folk_dead(h) \
			or LazyFx.g("Kidnap").holds_host(bid, String(h.get("name", ""))):   # ölmüş ya da senin tuttuğun taşıyıcı dünyada yok: izi de yok
		return {}
	if not b.is_empty() and String(b["kim"]) == String(h.get("name", "")):
		return b
	if String(h.get("village", "")) == Progress.home() and not Orgs.is_rogue():
		return ogren(bid)
	return {}


static func once(t: float) -> String:
	var g := (Aging.clock() - t) / GUN
	return L().t("az önce") if g < 0.15 else L().t("bugün") if g < 1.0 else L().t("%d gün önce") % int(g)


## Dünya haritası: bilinen jinchūriki'nin son duyulan yerine git
static func izle(bid: String) -> void:
	var b := bilinen(bid)
	if b.is_empty():
		return
	Game.profile["waypoint"] = [float(b["x"]), Game.ground_height(float(b["x"]), float(b["z"])), float(b["z"]), L().t("İz: %s") % String(b["kim"]), "iz:" + bid]
	Game.profile["track"] = "waypoint"
	Hud.msg(L().t("%s en son %s civarında görülmüş (%s). Oraya git, izini ara.") % [String(b["kim"]), String(b["ad"]), once(float(b["t"]))], Color(1, 0.8, 0.5), 5.0)


# ====================================================================== iz sürme
## key'in şu anki arama noktası. 0: geniş bölge, 1: dar bölge, 2: tam yer. alan: ilk bölgenin yarıçapı (m)
static func iz_nokta(key: String, gercek: Vector3, alan: float) -> Vector3:
	var iz: Dictionary = D()["iz"]
	var k: Dictionary = iz.get(key, {})
	if k.is_empty() or Vector2(float(k["x"]) - gercek.x, float(k["z"]) - gercek.z).length() > 60.0:
		k = {"x": gercek.x, "z": gercek.z, "n": 0, "s": randi() % 1000}   # yer değişti: iz baştan
		iz[key] = k
	var n := int(k["n"])
	if n >= 2 or alan < 60.0:
		return gercek
	var a := float(k["s"]) * 0.0063 + n * 2.1
	var p: Vector3 = gercek + Vector3(cos(a), 0, sin(a)) * minf(alan, 450.0) * [0.85, 0.4][n]
	var pl: Player = Game.player
	if pl != null:
		var r: float = 45.0 * (1.0 + LazyFx.g("Stats").skill(Game.profile, "sense")) + (45.0 if String(Game.profile.get("clan", "")) in ["inuzuka", "aburame", "hyuga"] else 0.0)
		if Vector2(pl.global_position.x - gercek.x, pl.global_position.z - gercek.z).length() < 90.0 + r:
			k["n"] = 2   # kendisini gördün / duydun
			return gercek
		if Vector2(pl.global_position.x - p.x, pl.global_position.z - p.z).length() < r:
			k["n"] = n + 1
			Hud.msg(_iz_sozu(p, gercek, n), Color(0.85, 0.95, 0.75), 5.0)
			Sfx.play("seal", pl.global_position, 1.3, 0.35)
			return iz_nokta(key, gercek, alan)
	p.y = Game.ground_height(p.x, p.z)
	return p


static func yon(a: Vector3, b: Vector3) -> String:
	var d := b - a
	var i := posmod(roundi(atan2(d.x, -d.z) / (TAU / 8.0)), 8)
	return L().t(["kuzeye", "kuzeydoğuya", "doğuya", "güneydoğuya", "güneye", "güneybatıya", "batıya", "kuzeybatıya"][i])


static func _iz_sozu(p: Vector3, g: Vector3, n: int) -> String:
	var s: String = ["Sönmüş bir kamp ateşi buldun; küller soğuk. Ayak izleri %s gidiyor.", "Ezilmiş ot, taze ayak izi: %s gitmiş. Çok yakında olmalı."][n]
	return L().t(s) % yon(p, g)


## Hedef oku (Missions._apply_track, "iz:<canavar>"): Vector3.INF = iz bitti (artık taşıyıcı değil)
static func hedef(bid: String) -> Vector3:
	var b := bilinen(bid)
	if b.is_empty():
		return Vector3.INF
	if TailedBeasts.host_fighting(bid):   # şu an dövüşüyor: kendisini göster
		return TailedBeasts.where_is(bid)
	var y := yer(bid, TailedBeasts.host_of(bid))
	if y.is_empty():
		return Vector3.INF
	var son := Vector3(float(b["x"]), 0, float(b["z"]))
	var ger := Vector3(float(y["x"]), 0, float(y["z"]))
	if Vector2(son.x - ger.x, son.z - ger.z).length() > 5.0:
		var pl: Player = Game.player
		if pl != null and Vector2(pl.global_position.x - son.x, pl.global_position.z - son.z).length() < 60.0:
			ogren(bid)   # duyulan yerden ayrılmış: buradakiler nereye gittiğini söyler
			Hud.msg(L().t("%s buradan ayrılmış. Görenler %s, %s yönüne gittiğini söylüyor.") % [String(b["kim"]), yon(son, ger), String(y["ad"])], Color(1, 0.8, 0.5), 6.0)
		else:
			son.y = Game.ground_height(son.x, son.z)
			return son
	var npc = TailedBeasts.host_npcs.get(bid)
	if bool(y["koy"]) or npc != null and is_instance_valid(npc) and int((D()["iz"] as Dictionary).get("jin:" + bid, {}).get("n", 0)) >= 2:
		return npc.global_position if npc != null and is_instance_valid(npc) else TailedBeasts.where_is(bid)
	return iz_nokta("jin:" + bid, Vector3(ger.x, Game.ground_height(ger.x, ger.z), ger.z), 280.0)


# ====================================================================== birini sormak (köylü konuşması)
static func sor_secenek(v: Node, nm: String) -> Dictionary:
	return {"label": L().t("Birini arıyorum..."), "cb": func(): _sor_liste(v, nm)}


static func _sor_liste(v: Node, nm: String) -> void:
	var o := []
	for bid in TailedBeasts.LAIRS:
		var b := bilinen(bid)
		if not b.is_empty() and String(b["kim"]) != "":
			o.append({"label": String(b["kim"]), "cb": func(): _sor(v, nm, "jin:" + String(bid), 0)})
	var tb: Dictionary = Missions._tracked_bounty()
	if not tb.is_empty():
		o.append({"label": L().t("Aranan: %s") % String(tb["alias"]), "cb": func(): _sor(v, nm, "bb:%d" % int(tb["id"]), 0)})
	o.append({"label": L().t("Bu civarda bir jinchūriki gören oldu mu?"), "cb": func(): _sor(v, nm, "jin", 0)})
	Hud.dialog(nm, L().t("Kimi arıyorsun?"), o)


## Bilme olasılığı kişiye ve hedefin uzaklığına bağlı; aynı kişi aynı soruya hep aynı cevabı verir. para: verilen Ryō
static func _sor(v: Node, nm: String, key: String, para: int) -> void:
	if Game.player == null:
		return
	var bid := ""
	var g := Vector3.INF
	var tb := {}
	if key == "jin":   # bilinmeyen en yakın taşıyıcı
		var en := 1e9
		for id in TailedBeasts.LAIRS:
			var h: Dictionary = TailedBeasts.host_of(id)
			if h.is_empty() or h.get("rogue", false) or not bilinen(id).is_empty():
				continue
			var y := yer(id, h)
			if y.is_empty():
				continue
			var w := Vector3(float(y["x"]), 0, float(y["z"]))
			if w.distance_to(Game.player.global_position) < en:
				en = w.distance_to(Game.player.global_position)
				bid = id
				g = w
	elif key.begins_with("jin:"):
		bid = key.substr(4)
		var y2 := yer(bid, TailedBeasts.host_of(bid))
		if not y2.is_empty():
			g = Vector3(float(y2["x"]), 0, float(y2["z"]))
	else:
		tb = Missions._tracked_bounty()
		if not tb.is_empty():
			g = Game.from_map(Vector2(tb["hide"][0], tb["hide"][1]))
	if g == Vector3.INF:
		Hud.dialog(nm, L().t("Hiç duymadım. Kusura bakma."), [])
		return
	if para > 0:
		if int(Game.profile.get("ryo", 0)) < para:
			Hud.msg(L().t("Yeterli Ryō yok."), Color(1, 0.5, 0.4))
			return
		Progress.add_ryo(-para)
	var uz := Vector2(g.x - Game.player.global_position.x, g.z - Game.player.global_position.z).length()
	var sans := clampf(0.55 - uz / 16000.0, 0.08, 0.55) + (0.3 if para > 0 else 0.0) + (0.2 if LazyFx.g("Stats").has_unlock(Game.profile, "gossip") else 0.0)
	var zar := float(posmod(hash("%s|%s|%d|%d" % [nm, key, int(g.x), int(g.z)]), 1000)) / 1000.0
	if zar > sans:
		if para > 0:
			Hud.dialog(nm, L().t("Para için sağ ol ama gerçekten bir şey görmedim. Yolculara, hancılara sor."), [])
		else:
			Hud.dialog(nm, L().t("Bilmiyorum... Belki biraz düşünsem hatırlarım."), [{"label": L().t("Al, 300 Ryō"), "cb": func(): _sor(v, nm, key, 300)}, {"label": L().t("Boş ver."), "cb": func(): pass}])
		return
	if bid != "":
		var b := ogren(bid)
		Hud.dialog(nm, L().t("%s mı? İçinde %s olan... %s taraflarında görmüşler. Yanına herkes yaklaşamaz, dikkat et.") % [String(b["kim"]), TailedBeasts._bname(bid), String(b["ad"])],
			[{"label": L().t("İzini sür"), "cb": func(): izle(bid)}, {"label": L().t("Sağ ol."), "cb": func(): pass}])
	else:
		var k := "bb:%d" % int(tb["id"])
		iz_nokta(k, g, float(tb["known"]))
		var iz: Dictionary = (D()["iz"] as Dictionary)[k]
		iz["n"] = mini(2, int(iz["n"]) + 1)
		Hud.dialog(nm, L().t("O tarife uyan biri buradan geçti, %s gitti. Haritandaki arama bölgesi daraldı.") % yon(Game.player.global_position, g), [])


# ====================================================================== tanık ve soruşturma
## Suçu gören var mı: yakındaki kişiler (gündüz 40 m, gece 20 m, arada duvar yoksa) + yoldan geçen olasılığı (köy > yaban, gündüz > gece)
static func tanik(at: Vector3, haric: Node = null) -> bool:
	if Game.player == null:
		return false
	var gece: bool = HomeLife.night()
	var r: float = (20.0 if gece else 40.0) * maxf(0.4, 1.0 - float(LazyFx.g("Stats").skill(Game.profile, "stealth")))
	var sp := Game.player.get_world_3d().direct_space_state
	for n in Game.get_tree().get_nodes_in_group("talkers"):
		if n == haric or not n is Node3D or not is_instance_valid(n) or n.is_queued_for_deletion() or not n.visible or n.get("interior") or n.has_meta("captive"):
			continue
		if n.global_position.distance_to(at) > r:
			continue
		var q := PhysicsRayQueryParameters3D.create(n.global_position + Vector3.UP * 1.6, at + Vector3.UP * 1.2, 1)
		if sp.intersect_ray(q).is_empty():
			return true
	return Crime._village_at(at) != "" and LazyFx.g("Zincir").genel("tanik", 0.12 if gece else 0.35)


## Tanıksız suç: aynı kurbanın suçları tek dosyada toplanır. agir 0..1: kişinin önemi (sivil 0.15 … Kage 0.9)
static func dosya_ac(vid: String, kim: String, puan: int, ne: String, at: Vector3, agir: float) -> void:
	if vid == "" or Game.village(vid).is_empty():
		return
	for x in D()["dosya"]:
		if String(x["kim"]) == kim and String(x["vid"]) == vid:
			x["puan"] = maxi(int(x["puan"]), puan)
			x["ne"] = ne
			return
	(D()["dosya"] as Array).append({"vid": vid, "kim": kim, "puan": puan, "ne": ne, "yer": [at.x, at.y, at.z], "agir": agir, "acik": false,
		"t": Aging.clock() + GUN * randf_range(1.0, 2.5) * (1.3 - agir)})
	Hud.msg(L().t("Kimse görmedi. Ama %s yokluğunu er geç fark eder.") % WorldPeople.vname(vid), Color(0.75, 0.8, 0.95), 5.0)


static func _dosyalar() -> void:
	for x in (D()["dosya"] as Array).duplicate():
		if Aging.clock() < float(x["t"]):
			continue
		var vid := String(x["vid"])
		var evim: bool = vid == Progress.home() and not Orgs.is_rogue()
		if not bool(x["acik"]):
			x["acik"] = true
			x["t"] = Aging.clock() + GUN * randf_range(0.6, 1.4)
			if evim:
				Hud.news(L().t("SORUŞTURMA"), L().t("%s günlerdir kayıp. Köy izini sürüyor.") % String(x["kim"]), Color(0.85, 0.8, 0.6))
			continue
		(D()["dosya"] as Array).erase(x)
		var at := Vector3(float(x["yer"][0]), float(x["yer"][1]), float(x["yer"][2]))
		var ayni: int = int((D().get_or_add("suc_sayi", {}) as Dictionary).get(vid, 0))   # aynı köyde suç biriktikçe ipuçları birleşir
		var p := clampf(0.12 + float(x["agir"]) * 0.5 + ayni * 0.08 + Crime.heat() * 0.003 - float(LazyFx.g("Stats").skill(Game.profile, "stealth")) * 0.3, 0.05, 0.9)
		D()["suc_sayi"][vid] = ayni + 1
		if LazyFx.g("Zincir").genel("sorusturma", p):   # izler dosyadan dosyaya birikir
			Hud.news(L().t("SORUŞTURMA SONUÇLANDI"), L().t("%s: izler %s civarında bulundu ve sana çıktı.") % [String(x["kim"]), Game.region_name(at)], Color(1, 0.45, 0.35))
			soylenti("suc", false)
			x["bulundu"] = true
			LazyFx.g("Kidnap").soruldu(String(x["kim"]), vid)
			Crime.commit(int(x["puan"]), String(x["ne"]), at, vid)
		elif evim:
			Hud.news(L().t("SORUŞTURMA KAPANDI"), L().t("%s: izler %s civarında bitti. Faili bulunamadı.") % [String(x["kim"]), Game.region_name(at)], Color(0.75, 0.8, 0.9))


# ====================================================================== söylenti
const SOZ := {
	"gorev_iyi": ["Zor bir görevden alnının akıyla dönmüşsün, herkes onu konuşuyor.", "Şu büyük görevi bitiren sen misin? Çocuklar oyununu oynuyor."],
	"gorev_kotu": ["Son görevin yarım kalmış diyorlar... Olur öyle, canın sağ olsun.", "Duyduk ki görevi batırmışsın. Millet konuşuyor işte."],
	"uzuv": ["Ne olmuş sana böyle... Savaşta uzvunu kaybeden sendin demek.", "O yarayla hâlâ görev alıyormuşsun. Kimi deli diyor, kimi kahraman."],
	"suc": ["Hakkında kötü şeyler anlatıyorlar. Ben bir şey demedim.", "Çocuğumu senden uzak tutmam söylendi, kusura bakma."]}


static func soylenti(tur: String, iyi: bool) -> void:
	if Game.profile.is_empty():
		return
	var s: Array = D()["soylenti"]
	s = s.filter(func(x): return String(x["m"]) != tur)
	s.append({"m": tur, "iyi": iyi, "t": Aging.clock()})
	D()["soylenti"] = s


static func soylenti_sozu() -> String:
	var s: Array = D()["soylenti"]
	if s.is_empty():
		return ""
	return L().t(String((SOZ.get(String((s.pick_random() as Dictionary)["m"]), [""]) as Array).pick_random()))
