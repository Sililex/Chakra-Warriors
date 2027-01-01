extends Node
## Akatsuki baştan sona: DUNYA=1 -> yalnız dünya hesabı (kuruluş, alım, para, av, heykel; bahçede de olur).
## Boşsa oyuncu akışı: davet -> kapı -> sınav -> yüzük -> mağara / pano -> ortak -> av -> teslim -> tören -> liderlik -> aday -> ayrılma -> peşine düşme
var main: Node
var WA

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String) -> void:
	for i in 2: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, 900)
	im.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/ak_%s.jpg" % ad, 0.88)

func _yazi() -> String:
	if not Hud.dialog_open(): return "-"
	var s: Array = []
	for l in Hud.dialog_layer.find_children("*", "Label", true, false): s.append(String(l.text).replace("\n", " "))
	for l in Hud.dialog_layer.find_children("*", "RichTextLabel", true, false): s.append(String(l.get_parsed_text()).replace("\n", " "))
	return " | ".join(s).left(420)

func _bas(parca: String) -> bool:
	if not Hud.dialog_open(): return false
	for b in Hud.dialog_layer.find_children("*", "Button", true, false):
		var s: String = b.text
		for l in b.find_children("*", "Label", true, false): s += l.text
		s += " " + String(LazyFx.g("Lang").t(b.text))   # düğme yazısı kaynak dilde durur, çizilirken çevrilir
		if parca.to_lower() in s.to_lower():
			b.pressed.emit()
			return true
	print("AK DÜĞME YOK: ", parca, " | ", Hud.last_options.map(func(o): return LazyFx.g("Lang").t(String(o.get("label", "")))))
	return false

func _durum(e: String) -> void:
	var d: Dictionary = WA.D()
	print("AK %s | lider %s dönem %s üye %d kasa %d yüzük %s av %s heykel %d mühürde %s hain %s ben %s" % [e, d["leader"], d["phase"], WA.members().size(), int(d["funds"]), WA.slot_of("player"), d["assign"], WA.mazo_n(), WA.sealing().map(func(s): return s[0]), d.get("traitor", false), d["me"]])

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "rank": 2}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.5)
	Hud.close_dialog()
	WA = WorldAkatsuki
	if OS.get_environment("DUNYA") == "1":
		if OS.get_environment("IS") == "bitis": _bitis()
		else: _dunya()
		get_tree().quit()
		return
	if OS.get_environment("IS") != "uye": await _zorla()
	else:
		Game.profile["level"] = 150
		Orgs._defect_apply()
	Menus.clear()
	ExamUI._resume()
	print("AK ======== ÜYELİK AKIŞI")
	if Interiors.inst and Interiors.inst.inside != "": await Interiors.inst.exit()
	Game.profile.erase("aka")
	Exams.flags()["akatsuki_member"] = false
	AkatsukiCave.drop()
	await _oyuncu()
	# dağıtma: oyuncu lider olur, dağıtır; dünya turlarından sonra geri gelmemeli
	WA.D()["leader"] = "player"
	WA.D()["slots"][0] = "player"
	WA.birak_dialog(); await _w(0.4)
	_bas("Disband")
	await _w(0.5)
	var pr: Dictionary = Game.profile
	for k in 200:
		pr["clock"] = Aging.clock() + 90.0
		main.find_child("WorldPeople", true, false).world_tick()
	print("AK dağıtıldı, 200 tur sonra var mı ", WA.exists(), " üyelik bayrağı ", Exams.flags().get("akatsuki_member"), " bitiş ", pr.has("aka_end"))
	print("AK BITTI")
	get_tree().quit()

## Kanon yoldan kurdurur: Rinnegan'lı yetim 19 yaşında, arkadaşı ölmüş, yası bitmiş
func _kur() -> void:
	var pr: Dictionary = Game.profile
	pr.erase("aka_end")
	pr["aka_t0"] = Aging.clock() - WA.FOUND_AFTER - 1.0
	WA._ensure_heir()
	var h: Dictionary = WorldPeople.get_p(String(pr.get("aka_heir", "")))
	if h.is_empty() or not WorldPeople.alive(h):
		var cs: Array = WA._candidates(0)
		cs[0]["level"] = 200
		cs[0]["amb"] = {"t": 0.0, "ctrl": [], "want": ""}
	else:
		Aging.set_years(h, 19.0)
		(pr["orphans"] as Dictionary)["grief_t"] = 0.0
	WA._found()

## 36: üyeler bitince örgüt de bitmeli; hapisteki üye yüzüğünü korur; dağılan geri gelmez
func _bitis() -> void:
	var pr: Dictionary = Game.profile
	var W = main.find_child("WorldPeople", true, false)
	_kur()
	var n := 0
	while WA.members().size() < 10 and n < 6000:
		pr["clock"] = Aging.clock() + 60.0; WA._recruit(); n += 1
	_durum("bitiş: kuruldu")
	var ms: Array = WA.members()
	var hp: Dictionary = ms[9]
	hp["jailed"] = {"at": "konoha", "t0": Time.get_unix_time_from_system(), "tries": 0}
	hp["missing"] = true
	WA._cleanup()
	print("AK hapisteki yüzüğü duruyor mu ", WA.slot_of(String(hp["id"])), " ortağı ", WA.partner_of(String(hp["id"])) != "")
	WA.D()["phase"] = "biju"
	print("AK av bilgisi ", Orgs.is_hunting(), " görev üyesi ", WorldPeople.get_p(Orgs.aka_kisi("uye")).get("name"), " lider ", WorldPeople.get_p(Orgs.aka_kisi("lider")).get("name"))
	WA.capture("shukaku", "deneme")
	print("AK ellerindeki ", Orgs.captured())
	# lideri öldür: yerine biri geçmeli
	var lid := String(WA.D()["leader"])
	WorldPeople._die(WorldPeople.get_p(lid), "test")
	WA.world_tick()
	print("AK lider ölünce örgüt var mı ", WA.exists(), " yeni lider ", WA.leader().get("name"), " rinnegan ", WA.leader().get("eye"))
	for q in WA.members(): WorldPeople._die(q, "test")
	print("AK hepsi öldü (biri hapiste), tick öncesi var mı ", WA.exists())
	WA._t = 0.0
	WA.tick(1.0)
	print("AK yarım saniye sonra var mı ", WA.exists(), " bitiş kaydı ", pr.has("aka_end"), " canavar ", TailedBeasts.beasts()["shukaku"].get("state"))
	var geri := false
	var bas := Time.get_ticks_msec()
	var k := 0
	while k < 1500 and Time.get_ticks_msec() - bas < 25000:
		pr["clock"] = Aging.clock() + W.TICK
		W.world_tick(); LazyFx.g("WorldAmbition").world_tick()
		for q in 40: LazyFx.g("WorldAmbition").pump()
		k += 1
		if WA.exists(): geri = true; break
	print("AK %d tur (%.0f yıl) sonra geri geldi mi %s, davet %s, yeni örgütlere yol açık %s" % [k, k * W.TICK / Aging.YEAR, geri, WA.can_invite(), not Orgs.akatsuki_alive()])
	# oyuncu yeniden kurabilir mi
	Orgs.flags()["rogue"] = true
	print("AK ", LazyFx.g("Lang").t("Akatsuki'nin son yüzüğü de sahipsiz kaldı. Kızıl bulutlar dağıldı; örgüt artık yok."))

func _dunya() -> void:
	var pr: Dictionary = Game.profile
	var bas := Time.get_ticks_msec()
	for tur in 3:
		pr.erase("aka")
		pr["aka_t0"] = Aging.clock() - WA.FOUND_AFTER - 1.0
		for id in TailedBeasts.beasts():
			if String(TailedBeasts.beasts()[id].get("state", "")) in ["mazo", "aka_seal"]: TailedBeasts.beasts()[id]["state"] = "wild"
		var t0 := Aging.clock()
		var son := ""
		for i in 1600:   # dünya turu 90 sn; 1600 tur = 60 yıl
			pr["clock"] = Aging.clock() + main.find_child("WorldPeople", true, false).TICK
			main.find_child("WorldPeople", true, false).world_tick()
			LazyFx.g("WorldAmbition").world_tick()
			for k in 40: LazyFx.g("WorldAmbition").pump()
			var d: Dictionary = WA.D()
			var s := "%s|%s|%d|%d" % [d["leader"] != "", d["phase"], WA.members().size(), WA.sealed_n()]
			if s != son:
				son = s
				print("AK dunya %d yıl %.1f %s kasa %d" % [tur, (Aging.clock() - t0) / Aging.YEAR, s, int(d["funds"])])
			if WA.mazo_n() >= 9 or Time.get_ticks_msec() - bas > 18000 * (tur + 1): break   # tur başına 18 sn
		print("AK dunya %d SON yıl %.1f jubi %s" % [tur, (Aging.clock() - t0) / Aging.YEAR, str(LazyFx.g("WorldJubi").D()).left(200)])

## 37: üye olmayan kaçak örgütü zorla alır (önce gözsüz uyarı, sonra Rinnegan'la)
func _zorla() -> void:
	var pr: Dictionary = Game.profile
	var pl = Game.player
	if Interiors.inst and Interiors.inst.inside != "": await Interiors.inst.exit()
	pr["active_mission"] = {}
	pr["level"] = 150
	Orgs._defect_apply()
	_kur()
	var n := 0
	while WA.members().size() < 8 and n < 4000:
		pr["clock"] = Aging.clock() + 60.0; WA._recruit(); n += 1
	Hud.close_dialog()
	_durum("zorla: kuruldu")
	pl.respawn(AkatsukiCave.gate_pos() + Vector3(0, 1.0, 0))
	await _w(5.0)
	AkatsukiCave.broken = true
	var kapi: Array = Interact.items.filter(func(i): return String(i.get("kind", "")) == "aka_gate")
	if kapi.is_empty(): print("AK kapı yok"); return
	WA.gate(kapi[0])
	await _w(0.6)
	print("AK kapıda ", _yazi())
	await _foto("z0")
	_bas("Raid")
	var t := 0.0
	while (Interiors.inst == null or Interiors.inst.inside != "akatsuki_cave") and t < 10.0: await _w(0.5); t += 0.5
	await _w(3.0)
	print("AK zorla içeride ", Interiors.inst.inside, " noktalar ", Interact.items.filter(func(i): return String(i.get("kind", "")).begins_with("aka_")).map(func(i): return i["label"]))
	WA.leader_dialog()
	await _w(0.8)
	print("AK zorla pencere ", _yazi())
	await _foto("z1")
	_bas("I am taking the organization")
	await _w(0.8)
	print("AK gözsüz uyarı ", _yazi())
	_bas("Cancel")
	for id in LazyFx.g("Gear").ITEMS:
		if int((LazyFx.g("Gear").ITEMS[id] as Dictionary).get("eye", {}).get("kind", 0)) == 6: LazyFx.g("Gear").grant(pr, id, "sag_goz"); break
	print("AK rinnegan ", Progress.has_eye("rinnegan"))
	WA.leader_dialog()
	await _w(0.6)
	_bas("I am taking the organization")
	await _w(2.5)
	print("AK düello ", is_instance_valid(WA.duel), " düşman ", Combat.hostile(WA.duel, pl) if is_instance_valid(WA.duel) else "-")
	await _foto("z2")
	if is_instance_valid(WA.duel):
		WA.duel.hp = 1.0
		WA.duel.die({"attacker": pl})
	await _w(2.5)
	_durum("zorla alındı")
	await _foto("z3")
	print("AK üye bayrağı ", Exams.flags().get("akatsuki_member"), " kıyafet ", pr.get("look", {}).get("set_id"))
	LazyFx.g("AkatsukiPanel").open("lider")
	await _w(1.2)
	await _foto("z4")

func _oyuncu() -> void:
	var pr: Dictionary = Game.profile
	var pl = Game.player
	if Interiors.inst and Interiors.inst.inside != "": await Interiors.inst.exit()
	pr["active_mission"] = {}
	pr["level"] = 150
	pr["rank"] = 2
	Orgs._defect_apply()
	Orgs.add_infamy(1200)
	await _w(1.0)
	Hud.close_dialog()
	_kur()
	var n := 0
	while WA.members().size() < 6 and n < 3000:
		pr["clock"] = Aging.clock() + 60.0; WA._recruit(); n += 1
	_durum("kuruldu (%d tur)" % n)
	print("AK davet var mı ", WA.can_invite(), " neden ", WA.why_not())
	if not WA.exists(): return
	# davet
	WA.D().erase("inv_t")
	pl.respawn(Missions.open_ground(WA.cave_pos() + Vector3(600, 0, 600), 20.0))
	await _w(3.0)
	var t := 0.0
	while not Hud.dialog_open() and t < 8.0: await _w(0.5); t += 0.5
	print("AK davet penceresi ", _yazi())
	await _foto("1davet")
	if not _bas("I'll go"): WA.invite_dialog(true); await _w(0.5); print("AK elle ", _yazi())
	await _w(0.5)
	Hud.close_dialog()
	_durum("davet kabul")
	# kapı
	var gp: Vector3 = AkatsukiCave.gate_pos()
	pl.respawn(gp + Vector3(0, 1.0, 0) + Basis(Vector3.UP, WA.cave_yaw()) * Vector3(0, 0, 9.0))
	await _w(6.0)
	pl.yaw = rad_to_deg(atan2(-(AkatsukiCave.ext_at - pl.global_position).x, -(AkatsukiCave.ext_at - pl.global_position).z))
	await _w(1.0)
	await _foto("2kapi")
	print("AK sınayan ", is_instance_valid(WA.recruiter), " uzaklık ", WA.recruiter.global_position.distance_to(pl.global_position) if is_instance_valid(WA.recruiter) else -1.0)
	var kapi: Array = Interact.items.filter(func(i): return String(i.get("kind", "")) == "aka_gate")
	print("AK kapı noktası ", kapi.size(), " ok ", pr.get("waypoint"))
	if kapi.is_empty(): return
	WA.gate(kapi[0])
	await _w(0.8)
	print("AK kapı ", _yazi())
	_bas("Let's fight")
	await _w(3.0)
	Hud.close_dialog()
	await _foto("3sinav")
	var r = WA.recruiter
	print("AK sınavda ", r.team, " düşman mı ", Combat.hostile(r, pl), " durum ", WA.D()["me"])
	r.hp = r.max_hp * 0.45
	await _w(1.5)
	print("AK sınav sonu ", _yazi())
	Hud.close_dialog()
	WA.gate(kapi[0])
	await _w(0.8)
	print("AK lider ", _yazi())
	await _foto("4lider")
	_bas("ring")
	await _w(2.5)
	_durum("katıldı")
	print("AK kıyafet ", pr.get("look", {}).get("set_id"), " ortak ", WorldPeople.get_p(WA.partner_of("player")).get("name", "YOK"))
	await _foto("5yuzuk")
	# mağara içi
	WA.gate(kapi[0])
	t = 0.0
	while (Interiors.inst == null or Interiors.inst.inside != "akatsuki_cave") and t < 10.0: await _w(0.5); t += 0.5
	await _w(3.0)
	print("AK içeride ", Interiors.inst.inside, " noktalar ", Interact.items.filter(func(i): return String(i.get("kind", "")).begins_with("aka_")).map(func(i): return i["label"]))
	await _foto("6magara")
	var AP = LazyFx.g("AkatsukiPanel")
	for tb in ["genel", "kasa", "bingo", "uye", "hedef"]:
		AP.open(tb)
		await _w(1.2)
		await _foto("7pano_" + tb)
		Menus.clear(); ExamUI._resume()
	AP.me()["follow"] = true
	await _w(2.0)
	print("AK ortak yanımda ", is_instance_valid(AP.mate), " ", AP.mate.team if is_instance_valid(AP.mate) else "")
	# av görevi
	WA.D()["phase"] = "biju"
	WA.leader_dialog()
	await _w(0.6)
	print("AK lider menüsü ", _yazi())
	print("AK av iste ", _bas("hunt"))
	await _w(0.5)
	Hud.close_dialog()
	_durum("av verildi")
	var hedef := String((WA.D()["assign"] as Dictionary).get(str(WA.slot_of("player") / 2), ""))
	if hedef != "":
		TailedBeasts.beasts()[hedef]["state"] = "sealed_jar"
		WA.leader_dialog()
		await _w(0.6)
		print("AK teslim ", _bas("hand over") or _bas("deliver"), " ", _yazi())
		await _w(0.5)
		Hud.close_dialog()
		_durum("teslim")
		WA.ritual()
		await _w(4.0)
		await _foto("8toren")
		await _w(9.0)
		_durum("tören bitti")
	Hud.close_dialog()
	# liderlik
	LazyFx.g("Gear").grant(pr, "rinnegan", "sag_goz") if not LazyFx.g("Gear").item("rinnegan").is_empty() else null
	if not Progress.has_eye("rinnegan"):
		for id in LazyFx.g("Gear").ITEMS:
			if int((LazyFx.g("Gear").ITEMS[id] as Dictionary).get("eye", {}).get("kind", 0)) == 6: LazyFx.g("Gear").grant(pr, id, "sag_goz"); break
	print("AK rinnegan ", Progress.has_eye("rinnegan"))
	WA._challenge()
	await _w(3.0)
	print("AK düello ", is_instance_valid(WA.duel), " ", _yazi())
	if is_instance_valid(WA.duel):
		await _foto("9duello")
		print("AK düello düşman mı ", Combat.hostile(WA.duel, pl), " can ", int(WA.duel.max_hp))
		pl.hp = pl.max_hp
		WA.duel.take_hit({"dmg": WA.duel.max_hp * 3.0, "attacker": pl, "dir": Vector3.FORWARD, "kind": "heavy", "true": true})
		if is_instance_valid(WA.duel) and not WA.duel.is_dead(): WA.duel.die({"attacker": pl})
		await _w(3.0)
	_durum("lider miyim")
	AP.open("lider")
	await _w(1.2)
	await _foto("10liderlik")
	Menus.clear(); ExamUI._resume()
	var AR = LazyFx.g("AkaRecruit")
	(WA.D()["slots"] as Array)[9] = ""
	AR.D()["next"] = 0.0
	AR._t = 0.0
	await _w(1.5)
	print("AK aday ", AR.cand().get("name", "YOK"), " ", AR.spot())
	if not AR.cand().is_empty():
		AR.go_self()
		await Interiors.inst.exit()
		pl.respawn(Missions.open_ground(AR.spot() + Vector3(8, 0, 0), 8.0))
		await _w(5.0)
		print("AK aday sahnede ", is_instance_valid(AR.node))
		if is_instance_valid(AR.node):
			AR.talk(); await _w(0.6)
			await _foto("11aday")
			print("AK aday konuşma ", _yazi())
			pl.max_hp = 90000.0; pl.hp = 90000.0
			AR._start_fight(); await _w(2.0)
			print("AK aday dövüş ", AR.fight_left, " ", Combat.hostile(AR.node, pl))
			AR.node.hp = AR.node.max_hp * 0.2
			await _w(1.0)
			print("AK aday sonuç ", _yazi())
			Hud.close_dialog()
			_durum("aday")
	# lider ayrılınca ne oluyor: Rinnegan'lı üye yoksa yalnız dağıtma, varsa devir
	WA.birak_dialog(); await _w(0.5)
	print("AK bırak (gözlü üye yok) ", _yazi(), Hud.last_options.map(func(o): return o["label"]))
	Hud.close_dialog()
	WA.members()[0]["eye"] = [6, 2]
	WA.birak_dialog(); await _w(0.5)
	await _foto("12birak")
	_bas("Hand over")
	await _w(1.0)
	_durum("ayrıldı")
	WA.world_tick()
	await _w(1.0)
	_durum("ayrıldı + dünya turu")
	WA.D().erase("come_cd")
	await _w(1.0)
	print("AK peşimde ", WA.D().get("come"))
	if WA.D().has("come"):
		WA.D()["come"]["at"] = 0.0
		pl.respawn(Missions.open_ground(WA.cave_pos() + Vector3(700, 0, 500), 20.0))
		await _w(5.0)
		print("AK avcılar ", WA.hunters.filter(func(e): return is_instance_valid(e)).map(func(e): return [e.display_name, e.team, int(e.global_position.distance_to(pl.global_position)), Combat.hostile(e, pl)]))
