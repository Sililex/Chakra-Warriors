extends Wedding
## Tanıdıkların düğünü (2027-01-01 kullanıcı: "düğüne de müdahale eder"): nişan → davet → tören → evlilik ya da bozulan düğün.
## Tören oyuncuyu beklemez: saati gelince o olsa da olmasa da başlar. Oradaysan hediye verir, izler ya da itiraz edersin.
## Kayıt: profile["dugunler"] = [{a, b (tanıdıksa), wid (dünya kişisiyse), ad, klan, t, pos, vid, cevap}]

const HAZIRLIK := 720.0      # nişandan törene (gerçek sn)
const HEDIYE := 1000

var e: Dictionary = {}
var groom: Node3D
var saldiri_oldu := false
var _sahne_t := 0.0


static func liste() -> Array:
	if not Game.profile.has("dugunler"):
		Game.profile["dugunler"] = []
	return Game.profile["dugunler"]


static func kaydi(id: String) -> Dictionary:
	for k in liste():
		if String(k["a"]) == id or String(k["b"]) == id:
			return k
	return {}


static func nisanli(id: String) -> bool:
	return not kaydi(id).is_empty()


static func _f(id: String) -> Dictionary:
	return Friends.all().get(id, {})


## Nişan: b = tanıdığın dostun kimliği ya da "" (o zaman köyde gerçekten yaşayan bekâr bir ninja; öyle biri yoksa nişan da yok)
static func nisan(a: String, b := "") -> bool:
	var f := _f(a)
	if f.is_empty() or nisanli(a) or (b != "" and nisanli(b)):
		return false
	var v := String(f.get("village", Progress.home()))
	var k := {"a": a, "b": b, "wid": "", "vid": v, "t": Time.get_unix_time_from_system() + HAZIRLIK, "cevap": ""}
	if b != "":
		k["ad"] = String(_f(b)["name"])
		k["klan"] = String(_f(b).get("clan", ""))
	else:
		var fem := String(f["look"].get("gender", "m")) == "f"
		var y: float = Aging.person_years(f)
		var c: Array = WorldPeople.all().values().filter(func(q): return WorldPeople.uygun(q) and String(q["village"]) == v and bool(q["female"]) != fem \
			and String(q.get("spouse", "")) == "" and int(q.get("rank", 0)) >= 1 and Aging.person_years(q) >= 18.0 and absf(Aging.person_years(q) - y) < 9.0)
		if c.is_empty():
			return false
		var q: Dictionary = c.pick_random()
		q["spouse"] = "fam:" + a   # söz verildi: başkasıyla evlenmez
		k["wid"] = String(q["id"])
		k["ad"] = String(q["name"])
		k["klan"] = String(q.get("clan", ""))
	var p: Vector3 = Exams.find_point(["shrine"], v)
	if p == Vector3.ZERO:
		p = Exams.find_point(["training"], v)
	if p == Vector3.ZERO:
		var vv: Dictionary = Game.village(v)
		p = Game.from_map(Vector2(float(vv["x"]), float(vv["y"])))
	p += Vector3(22, 0, 22)
	var mp: Vector2 = Game.to_map(p)
	k["pos"] = [mp.x, mp.y]
	liste().append(k)
	Friends.log_event(f, "%s ile nişanlandı" % k["ad"])
	f["news"] = "%s ile nişanlandık! Yakında tören var." % k["ad"]
	if b != "":
		Friends.log_event(_f(b), "%s ile nişanlandı" % f["name"])
		_f(b)["news"] = "%s ile nişanlandık! Yakında tören var." % f["name"]
	return true


## Davet edilir misin: seni seven biri evleniyor ve köyüne girebiliyorsun
static func davetli(k: Dictionary) -> bool:
	var bag := int(_f(String(k["a"])).get("bond", 0))
	if String(k["b"]) != "":
		bag = maxi(bag, int(_f(String(k["b"])).get("bond", 0)))
	return bag >= 20 and not Orgs.is_rogue()


static func _davet(k: Dictionary) -> void:
	var dk := maxi(1, int(ceil((float(k["t"]) - Time.get_unix_time_from_system()) / 60.0)))
	k["cevap"] = "soruldu"
	Hud.dialog("Düğün daveti", LazyFx.g("Lang").t("%s ile %s evleniyor ve seni düğünlerine çağırıyor. Tören %d dakika sonra, %s. Gelmezsen de tören yapılır.") % [_f(String(k["a"]))["name"], k["ad"], dk, String(Game.village(String(k["vid"])).get("name", ""))], [
		{"label": "Geleceğim (haritada işaretle)", "cb": func():
			k["cevap"] = "gelecek"
			isaretle(k)
			Hud.close_dialog()},
		{"label": "Gelemem, mutluluklar dilerim", "cb": func():
			k["cevap"] = "gelmeyecek"
			Hud.close_dialog()}])


static func isaretle(k: Dictionary) -> void:
	var p: Vector3 = yeri(k)
	Game.profile["waypoint"] = [p.x, p.y, p.z, "Düğün töreni"]
	Game.profile["track"] = "waypoint"


static func _isaret_sil() -> void:
	var w = Game.profile.get("waypoint")
	if w is Array and w.size() > 3 and String(w[3]) == "Düğün töreni" and not Wedding.pending():
		Game.profile.erase("waypoint")


static func yeri(k: Dictionary) -> Vector3:
	var p: Vector3 = Game.from_map(Vector2(float(k["pos"][0]), float(k["pos"][1])))
	p.y = Game.ground_height(p.x, p.z)
	return p


## Çiftten biri artık evlenemez mi: öldü, kaçtı
static func _engel(k: Dictionary) -> String:
	for id in [String(k["a"]), String(k["b"])]:
		if id != "" and (_f(id).is_empty() or String(_f(id).get("status", "")) != ""):
			return id
	if String(k["wid"]) != "":
		var q: Dictionary = WorldPeople.get_p(String(k["wid"]))
		if q.is_empty() or String(q.get("status", "")) != "":
			return "wid"
	return ""


static func _kapat(k: Dictionary) -> void:
	liste().erase(k)
	_isaret_sil()


## Düğünden önce biri öldü / kaçtı: kalan yas tutar (yas, kaçma ve intikam olaylarının sebebi olur)
static func _yarim_kaldi(k: Dictionary, giden: String) -> void:
	for id in [String(k["a"]), String(k["b"])]:
		if id == "" or id == giden or _f(id).is_empty():
			continue
		var f := _f(id)
		var ad: String = k["ad"] if id == String(k["a"]) else String(_f(String(k["a"])).get("name", ""))
		f["grief"] = true
		Friends.log_event(f, "%s ile düğünü yapılamadı" % ad)
		f["news"] = "%s ile evlenecektik... O gün hiç gelmedi." % ad
		Hud.msg("Haber: %s ile %s'in düğünü yapılamadı." % [f["name"], ad], Color(0.8, 0.8, 0.9), 5.0)
	_soz_boz(k)
	_kapat(k)


static func _soz_boz(k: Dictionary) -> void:
	if String(k["wid"]) != "":
		var q: Dictionary = WorldPeople.get_p(String(k["wid"]))
		if not q.is_empty() and String(q.get("spouse", "")) == "fam:" + String(k["a"]):
			q["spouse"] = ""


## Evlilik kesinleşir. geldin: törende miydin
static func evlendir(k: Dictionary, geldin: bool) -> void:
	var a := String(k["a"])
	var b := String(k["b"])
	var f := _f(a)
	if b != "":
		Friends._wed(a, b)
	else:
		if not f.has("family"):
			f["family"] = []
		f["family"].append({"rel": "Kocası" if String(f["look"].get("gender", "m")) == "f" else "Karısı", "name": k["ad"], "alive": true, "clan": k["klan"], "wid": k["wid"]})
		Friends.log_event(f, "%s ile evlendi" % k["ad"])
		var q: Dictionary = WorldPeople.get_p(String(k["wid"]))
		if not q.is_empty():
			WorldPeople.log_event(q, "%s ile evlendi" % String(f["name"]))
		if geldin:
			Hud.banner("DÜĞÜN", "%s ile %s evlendi!" % [f["name"], k["ad"]], Color(1, 0.85, 0.6))
		else:
			Hud.msg("Haber: %s, %s ile evlendi." % [f["name"], k["ad"]], Color(1, 0.85, 0.6), 5.0)
	for id in [a, b]:
		if id == "":
			continue
		if geldin:
			Friends.add_bond(id, 10)
			Friends.log_event(_f(id), "Düğününe geldin")
			_f(id)["news"] = "Düğünümüze geldiğin için sağ ol. O günü hiç unutmayacağım."
		elif String(k["cevap"]) == "gelecek":
			Friends.add_bond(id, -8)
			_f(id)["news"] = "Geleceğim demiştin. Kapıya baka baka evlendim."
		elif String(k["cevap"]) == "gelmeyecek":
			_f(id)["news"] = "Düğünümüz güzel geçti. Gelemeyeceğini önceden söylemen inceydi."
	_kapat(k)
	Game.save_soon()


## İtirazın / sözün tutma ihtimali: onu ne kadar tanıyor ve sana ne kadar değer veriyorsa
static func ikna_sansi(id: String) -> float:
	var f := _f(id)
	return clampf((int(f.get("bond", 0)) - 50) / 250.0 + int(f.get("love", 0)) / 400.0, 0.02, 0.4)


## Düğün senin yüzünden bozuldu: vazgeçen (id) rahat ya da kırgın, bırakılan sana düşman
static func bozuldu(k: Dictionary, id: String) -> void:
	var f := _f(id)
	var diger := String(k["b"]) if id == String(k["a"]) else String(k["a"])
	var ad: String = k["ad"] if id == String(k["a"]) else String(_f(String(k["a"]))["name"])
	f["olay_t"] = Time.get_unix_time_from_system()
	f["dugun_bozuk"] = f["olay_t"]
	Friends.log_event(f, "Senin sözünle %s ile evlenmekten vazgeçti" % ad)
	f["news"] = "Haklıydın, o düğün yanlıştı. Ama onu öyle bırakmak... kolay olmadı."
	if diger != "" and not _f(diger).is_empty():
		var g := _f(diger)
		Friends.add_bond(diger, -60)
		g["grief"] = true
		g["dugun_bozuk"] = f["olay_t"]
		Friends.log_event(g, "Düğününü bozdun")
		g["news"] = "Düğünümü bozan sensin. Yüzüme nasıl bakıyorsun?"
	elif String(k["wid"]) != "":
		var q: Dictionary = WorldPeople.get_p(String(k["wid"]))
		if not q.is_empty():
			q["grief"] = true
			WorldPeople.log_event(q, "%s ile düğünü bozuldu" % String(f["name"]))
	_soz_boz(k)
	_kapat(k)
	Hud.banner("DÜĞÜN BOZULDU", "%s, %s ile evlenmekten vazgeçti." % [f["name"], ad], Color(1, 0.55, 0.5))
	Game.save_soon()


## Nişanlı dostla konuşma: törenden önce vazgeçirmeyi deneyebilirsin (bir kez)
static func konusma(id: String) -> Array:
	var k := kaydi(id)
	if k.is_empty():
		return []
	var o: Array = [{"label": "Tören alanını haritada göster 💍", "cb": func():
		isaretle(k)
		Hud.close_dialog()}]
	if not k.has("denendi_" + id):
		o.append({"label": "Bu düğünü yapma.", "cb": func():
			k["denendi_" + id] = true
			if LazyFx.g("Zincir").inat(id, "dugun") < ikna_sansi(id):
				Hud.dialog(String(_f(id)["name"]), "...İçimden bir ses de bunu diyordu. Haklısın. Ona ben anlatırım.", [])
				bozuldu(k, id)
			else:
				Friends.add_bond(id, -12)
				Hud.dialog(String(_f(id)["name"]), Lang.t("Bunu duymamış olayım. Kararımı verdim; gelirsen mutlu olurum, gelmezsen de evleneceğim.") + "\n\n" + LazyFx.g("ZincirSoz").neden(_f(id), "dugun"), [])})
	return o


static func adim() -> void:
	if Game.player == null or liste().is_empty():
		return
	var now := Time.get_unix_time_from_system()
	for k in liste().duplicate():
		if is_instance_valid(cur) and cur.get("e") is Dictionary and is_same(cur.get("e"), k):
			continue   # tören kendi akışında
		var en := _engel(k)
		if en != "":
			_yarim_kaldi(k, en)
			continue
		if now >= float(k["t"]):
			evlendir(k, false)
			continue
		if String(k["cevap"]) == "" and davetli(k) and not Hud.dialog_open() and not Missions.quiet() and Game.now() >= Game.player.fight_until:
			_davet(k)
		if now < float(k["t"]) - 150.0 or is_instance_valid(cur) or (Interiors.inst and Interiors.inst.inside != ""):
			continue
		var p := yeri(k)
		if p.distance_to(Game.player.global_position) > 130.0:
			continue
		if not k.get("seen", false):   # yer uzaktan seçilmişti: köy yüklenince düz ve açık bir alana oturtulur
			k["seen"] = true
			if not is_flat(p):
				p = flat_site(p)
				var mp: Vector2 = Game.to_map(p)
				k["pos"] = [mp.x, mp.y]
				if String(k["cevap"]) == "gelecek":
					isaretle(k)
		var w = LazyFx.g("DostDugun").new()
		w.e = k
		w.vid = String(k["vid"])
		w.c = p
		cur = w
		Friends.inst().get_parent().add_child(w)


# ------------------------------------------------------------------ sahne
func _spawn_people() -> void:
	var a := String(e["a"])
	var b := String(e["b"])
	sahne_ids = [a]
	if b != "":
		sahne_ids.append(b)
	var f := _f(a)
	var kl = LazyFx.g("KageAttire").look(vid)
	kl["village"] = vid
	if LazyFx.g("ClanPolitics").player_kage_of(vid):
		kl = ClanWorld.clan_look("", "jonin", vid, false, "adult")
		kl["top_style"] = "kimono"
		officiant = _person(LazyFx.g("Lang").t("Köy Danışmanı"), kl, P(0, -6.6), P(0, 0))
	else:
		officiant = _person(Kage.kage_name(vid), kl, P(0, -6.6), P(0, 0))
		LazyFx.g("KageAttire").hat(officiant.model, vid)
	var la: Dictionary = Friends.look_of(f)
	var a_fem := String(la.get("gender", "m")) == "f"
	var lb: Dictionary
	if b != "":
		lb = Friends.look_of(_f(b))
	else:
		lb = WorldPeople.look_of(WorldPeople.get_p(String(e["wid"])))
		lb["gender"] = "m" if a_fem else "f"
	_tore_kiyafeti(la)
	_tore_kiyafeti(lb)
	var na := _person(String(f["name"]), la, P(0, 15.0) if a_fem else P(0, 12.5), P(0, 0))
	var nb := _person(String(e["ad"]), lb, P(0, 12.5) if a_fem else P(0, 15.0), P(0, 0))
	bride = na if a_fem else nb
	groom = nb if a_fem else na
	for n in [bride, groom]:
		n.set_physics_process(false)
		_oyna(n, "idle", 0.0)
	var l := _aile_listesi(f)
	if b != "":
		l.append_array(_aile_listesi(_f(b)))
	_konuklar(l, sahne_ids.duplicate())
	_gorevliler()
	var ca := String(f.get("clan", ""))
	var cb := String(e["klan"])
	if RIVAL_CLANS.has([ca, cb]) or RIVAL_CLANS.has([cb, ca]):
		objector = _person(ClanWorld.person_name(cb, false), ClanWorld.clan_look(cb, "jonin", vid, false, "adult"), P(5.6, 7.5), P(0, 0))
	# köyde dolaşan bedenleri törene gelmiştir
	for n in get_tree().get_nodes_in_group("talkers"):
		if String(n.get_meta("friend_id", "")) in sahne_ids and n.has_method("vanish"):
			n.vanish()


func _exit_tree() -> void:
	for n in [groom]:
		if is_instance_valid(n):
			n.queue_free()
	super()


func _process(dt: float) -> void:
	_apply_poses(dt)
	_tick_extras(dt)
	_life += dt
	var pl = Game.player
	if pl == null or not is_instance_valid(pl):
		return
	var d: float = pl.global_position.distance_to(c)
	if started and not done and not saldiri_oldu and ((d < 60.0 and Game.now() < pl.fight_until) or not _sag(bride) or not _sag(groom) or not _sag(officiant)):
		saldiri_oldu = true   # törenin ortasında dövüş çıktı
	if not started:
		if d > 260.0:
			queue_free()   # uzaklaştın: tören saatinde sensiz yapılır
		elif Time.get_unix_time_from_system() >= float(e["t"]):
			started = true
			_run()
		return
	if done and (d > 140.0 or _life > 60.0):
		queue_free()


func _orada() -> bool:
	return is_instance_valid(Game.player) and Game.player.global_position.distance_to(c) < 32.0


## Törene soru: cevap beklenir ama tören durmaz (süre dolunca susmuş sayılırsın)
func _sor(baslik: String, yazi: String, secenek: Array, sure: float) -> int:
	if not _orada() or Hud.dialog_open():
		return -1
	var r := [-1]
	var ops: Array = []
	for i in secenek.size():
		ops.append({"label": secenek[i], "cb": func():
			r[0] = i
			Hud.close_dialog()})
	Hud.dialog(baslik, yazi, ops)
	var t := 0.0
	while t < sure and r[0] < 0 and Hud.dialog_open():
		await get_tree().process_frame
		t += get_process_delta_time()
	if r[0] < 0 and Hud.last_dialog == yazi and Hud.dialog_open():
		Hud.close_dialog()
	return r[0]


func _run() -> void:
	var f := _f(String(e["a"]))
	_freeze(officiant)
	drum_on = true
	_pose(drummer, "drum", {"anim": "idle"})
	_say(officiant, "Herkes yerini alsın. Tören başlıyor.", 3.5)
	if _orada() and not Orgs.is_rogue():
		_hediye()
	await _go_w(groom, P(0, -1.8), 1.5)
	await _go_w(groom, P(0.6, -4.3), 1.2)
	if _dagildi():
		return
	_look_at(groom, P(-0.6, 8.0))
	escort = true
	await _go_w(bride, P(0, -1.6), 1.15)
	escort = false
	if _dagildi():
		return
	_side(miko, P(-2.6, -3.2))
	_side(holder, P(3.0, -3.2))
	await _go_w(bride, P(-0.6, -4.3), 1.0)
	if _dagildi():
		return
	drum_on = false
	_clear_pose(drummer)
	_look_at(bride, officiant.global_position)
	_look_at(groom, officiant.global_position)
	_pose(officiant, "offer", {"anim": "idle"})
	_say(officiant, "Bugün %s ile %s'in yolları tek yol oluyor. %s buna tanıktır." % [f["name"], e["ad"], String(Game.village(vid).get("name", "Köy"))], 5.0)
	await _wait(5.0)
	if _dagildi():
		return
	if is_instance_valid(objector):
		await _klan_itirazi()
		if _dagildi():
			return
	_say(officiant, "Bu nikâha itirazı olan varsa şimdi konuşsun.", 4.0)
	await _wait(1.5)
	var s: int = await _sor("Düğün töreni", "Nikâhı kıyan, konuklara bakıyor. İtirazın var mı?", ["Sus", "Durun! Bu nikâh kıyılamaz!"], 12.0)
	if _dagildi():
		return
	if s == 1 and await _itiraz():
		return
	if _dagildi():
		return
	_clear_pose(officiant)
	for n in [groom, bride]:
		_pose(n, "sip", {"anim": "idle"})
		await _wait(3.2)
		if _dagildi():
			return
		_clear_pose(n)
	await _face_each(groom, bride)
	_say(groom, "Seni ve yuvamızı koruyacağıma söz veriyorum.", 3.2)
	await _wait(3.2)
	_say(bride, "Ben de nereye gidersen git, dönüşünü bekleyeceğime.", 3.2)
	await _wait(3.2)
	if _dagildi():
		return
	_pose(officiant, "cheer", {"anim": "idle"})
	_say(officiant, "%s adına sizi evli ilan ediyorum!" % String(Game.village(vid).get("name", "Köy")), 4.0)
	petals.amount = 260
	Sfx.play("applause", c, 1.0, 1.3)
	for i in guests.size():
		if is_instance_valid(guests[i]):
			guests[i].model.position.y = 0.0
			_pose(guests[i], "cheer" if i % 3 == 0 else "applaud", {"anim": "idle", "off": i * 0.7})
	evlendir(e, _orada() and s != 1)
	await _embrace(groom, bride)
	await _wait(3.0)
	_dagil()


## Konuk olarak gelen: hediye (bir kez sorulur)
func _hediye() -> void:
	if e.get("hediye", false):
		return
	e["hediye"] = true
	var r: int = await _sor("Düğün töreni", "Konuklar çifte zarf bırakıyor. Hediye verecek misin?", ["Hediye ver (%d Ryō)" % HEDIYE, "Yalnız izleyeceğim"], 14.0)
	if r != 0:
		return
	if int(Game.profile.get("ryo", 0)) < HEDIYE:
		Hud.msg("Yeterli Ryō yok.", Color(1, 0.6, 0.5))
		return
	Game.profile["ryo"] = int(Game.profile["ryo"]) - HEDIYE
	for id in [String(e["a"]), String(e["b"])]:
		if id != "" and not _f(id).is_empty():
			Friends.add_bond(id, 6)
			Friends.log_event(_f(id), "Düğününde hediye verdin")


## Senin itirazın. true: düğün bozuldu
func _itiraz() -> bool:
	var a := String(e["a"])
	var b := String(e["b"])
	var Zn = LazyFx.g("Zincir")   # sözün hangisine dokunuyorsa o tereddüt eder
	var id := a if b == "" or ikna_sansi(a) - Zn.inat(a, "dugun") >= ikna_sansi(b) - Zn.inat(b, "dugun") else b
	var kisi: Node3D = bride if String(_f(id)["look"].get("gender", "m")) == "f" else groom
	var diger: Node3D = groom if kisi == bride else bride
	var pp: Vector3 = Game.player.global_position
	for n in [bride, groom, officiant]:
		_look_at(n, pp)
	_say(guests[1] if guests.size() > 1 else officiant, "Ne diyor bu?", 3.0)
	await _wait(2.6)
	if saldiri_oldu:
		return false
	if LazyFx.g("Zincir").inat(id, "dugun") < ikna_sansi(id):
		_say(kisi, "...Haklısın. Özür dilerim. Yapamam.", 4.0)
		await _wait(3.0)
		_say(diger, "Bunu unutmayacağım!", 4.0)
		bozuldu(e, id)
		await _go_w(kisi, P(0, 14.0), 2.2)
		_dagil()
		return true
	_say(kisi, "Yeter! Bugünü mahvetmene izin vermem.", 4.0)
	await _wait(3.0)
	_pose(officiant, "halt", {"anim": "idle"})
	_say(officiant, "Sözün duyuldu ve reddedildi. Yerine geç ya da çık.", 4.0)
	for i in [a, b]:
		if i != "":
			Friends.add_bond(i, -25)
			Friends.log_event(_f(i), "Düğününde itiraz ettin")
	await _wait(3.5)
	for n in [bride, groom]:
		_look_at(n, officiant.global_position)
	return false


## Düşman klanlardan evlenenlere aileden itiraz: nikâhı kıyan susturur
func _klan_itirazi() -> void:
	_freeze(objector)
	_say(objector, "Durun! Bu nikâh kıyılamaz!", 3.0)
	await _go_w(objector, P(0.3, 2.0), 2.4)
	_pose(objector, "point", {"anim": "idle"})
	_say(objector, "Atalarımızın kanı kurumadı daha!", 3.5)
	await _wait(3.5)
	_pose(officiant, "halt", {"anim": "idle"})
	_say(officiant, "Yeter! Bu yolda kin değil, iki insanın sözü yürür. Yerine geç ya da çık.", 5.0)
	await _wait(4.0)
	_clear_pose(objector)
	await _go_w(objector, P(6.0, 16.0), 2.2)
	if is_instance_valid(objector):
		objector.vanish()


## Dövüş çıktıysa tören durur, düğün 10 dakika sonraya kalır. true: akış burada biter
func _dagildi() -> bool:
	if not saldiri_oldu:
		return false
	if done:
		return true
	e["t"] = Time.get_unix_time_from_system() + 600.0
	Hud.banner("TÖREN YARIDA KALDI", "Dövüş çıktı, konuklar dağıldı. Düğün sonraya kaldı.", Color(1, 0.6, 0.5))
	_dagil()
	return true


func _dagil() -> void:
	done = true
	_life = 0.0
	drum_on = false
	escort = false
	for g in guests + [officiant, miko, holder, drummer, bride, groom]:
		if _sag(g):
			_clear_pose(g)
			g.set_physics_process(true)
			g.vanish()
