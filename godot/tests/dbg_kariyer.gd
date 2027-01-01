extends Node
## Bir köyde akademiden Kage'liğe tek kayıtla rütbe zinciri (KOY=kiri): akademi kapısı -> hoca -> yazılı -> takım sınavı -> bant töreni ->
## pano görevleri -> chūnin / jōnin / ANBU -> adaylık -> yemin -> Kage masası. Her görev adımının yeri de denetlenir. Çıktı "KR ..."
## (Chūnin sınavının içi ayrı: test_sinav_tam)
var main: Node
var pl
var vid := ""
var kotu := 0

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _bak(ok: bool, ne: String) -> void:
	if not ok: kotu += 1
	print("KR %s %s" % ["TAMAM" if ok else "HATA ", ne])

func _process(_d: float) -> void:
	if pl != null and is_instance_valid(pl) and pl.hp > 0.0: pl.hp = pl.max_hp

func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1280, 720)
	im.save_jpg("D:/Naruto 3D Game/_tmp/sinav/foto/kr_%s_%s.jpg" % [vid, ad], 0.88)

func _bekle(f: Callable, sn: float) -> bool:
	var t := 0.0
	while t < sn:
		if f.call(): return true
		await _w(0.25); t += 0.25
	return f.call()

func _yer(p: Vector3) -> String:
	var g := Game.ground_height(p.x, p.z)
	if Game.terrain_height(p.x, p.z) < -0.3: return "suda"
	var sp: PhysicsDirectSpaceState3D = pl.get_world_3d().direct_space_state
	var q := PhysicsShapeQueryParameters3D.new()
	var s := SphereShape3D.new(); s.radius = 0.3; q.shape = s
	q.transform.origin = Vector3(p.x, g + 1.2, p.z); q.collision_mask = 1; q.exclude = [pl.get_rid()]
	return "duvarda" if not sp.intersect_shape(q, 1).is_empty() else ""

## Görevi kabul edilmiş gibi yürütür: her adımın yerine gider, kişiyle konuşur, dövüşü / yolu bitmiş sayar
func _yurut(ad: String) -> void:
	var g := 0
	while not Missions.active().is_empty() and g < 14:
		g += 1
		var s: Dictionary = Missions._cur()
		var k := String(s.get("kind", ""))
		var p := pl.global_position as Vector3
		if s.has("at") and s["at"] != null:
			p = Missions._w(s["at"])
			pl.respawn(Vector3(p.x + 2.0, Game.ground_height(p.x + 2.0, p.z) + 0.3, p.z))
			await _w(1.6)
		if Missions.active().is_empty(): break
		if Missions._cur() != s: continue
		if k == "talk":
			var npc = Missions.npcs.get(String(s.get("npc_id", s.get("npc", {}).get("id", ""))))
			if npc == null or not is_instance_valid(npc):
				_bak(false, "%s / %s: kişi yok" % [ad, String(s["text"]).left(46)])
				Missions._next_step(); await _w(0.4); continue
			var y := _yer(npc.global_position)
			pl.respawn(npc.global_position + Vector3(1.3, 0.2, 0)); await _w(0.7)
			var bul = Missions.talk_target_near(pl.global_position, 4.5)
			_bak(y == "" and bul != null, "%s / %s: kişi %s, konuşulabiliyor %s" % [ad, String(s["text"]).left(46), y if y != "" else "açıkta", bul != null])
			Missions.on_quest_talk(npc)
			for n in 5:
				await _w(0.4)
				if Missions.active().is_empty() or Missions._cur() != s or Hud.last_options.is_empty(): break
				var o: Array = Hud.last_options.duplicate()
				Hud.close_dialog()
				if o[0].get("cb") is Callable: o[0]["cb"].call()
			await _w(0.6)
			if not Missions.active().is_empty() and Missions._cur() == s:
				_bak(false, "%s / %s: konuşma adımı ilerletmedi" % [ad, String(s["text"]).left(46)])
				Missions._next_step()
		else:
			var y2 := _yer(p)
			_bak(y2 != "suda", "%s / %s (%s): yer %s" % [ad, String(s["text"]).left(46), k, y2 if y2 != "" else "açıkta"])
			Hud.close_dialog()
			var rk = null
			for e in Missions.step_nodes:
				if is_instance_valid(e) and e.has_meta("duel_rival"): rk = e
			if rk != null:   # onurlu düello: rakibin canı gerçekten bitirilir, pes etme yolu çalışsın
				rk.die({"dmg": 1.0, "attacker": pl}); await _w(1.0)
				_bak(Missions._cur() != s, "%s / rakip pes etti, adım ilerledi" % ad)
			else:
				Missions._next_step()
		await _w(0.5)
	Hud.close_dialog()

func _toren(rutbe: int, ad: String) -> void:
	var ok: bool = await _bekle(func(): return int(Game.profile["rank"]) == rutbe, 90.0)
	_bak(ok, "%s: rütbe %d, takım %s" % [ad, int(Game.profile["rank"]), LazyFx.g("Gear").equipped(Game.profile, "set").get("name", "yok")])
	await _foto("toren_%d" % rutbe)
	await _bekle(func(): return get_tree().get_nodes_in_group("ceremony").is_empty() and not Hud.last_options.is_empty(), 25.0)
	Hud.close_dialog(); await _w(1.5)

func _pano(rutbe: int) -> void:
	Game.profile["rank"] = rutbe
	var L: Array = Missions.board_missions(vid, true)
	var r := {}
	for m in L: r[String(m["rank"])] = int(r.get(String(m["rank"]), 0)) + 1
	_bak(not L.is_empty(), "pano, rütbe %d: %s" % [rutbe, r])

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	vid = OS.get_environment("KOY") if OS.has_environment("KOY") else "kiri"
	main.creator_state = {"slot": 95, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": vid, "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await _w(3.0)
	while main.loading != null: await _w(0.3)
	pl = main.player
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit(); await _w(1.0)
	WorldDay.auto = false
	Cheats.weather = "clear"
	Game.world.env.time_of_day = 0.42
	var pr: Dictionary = Game.profile
	var evden: Vector3 = Exams.find_point(["academy"])
	print("KR ev çıkışı %s, akademiye %d m" % [pl.global_position.round(), int(pl.global_position.distance_to(evden))])
	print("KR köy %s hedef yazısı: %s" % [Progress.home(), Progress.objective_text().replace("\n", " / ")])
	# --- noktalar
	for k in ["academy", "training", "mission_board", "anbu"]:
		var q: Vector3 = Exams.find_point([k])
		var hc: Vector3 = Game.from_map(Vector2(Game.village(vid)["x"], Game.village(vid)["y"]))
		_bak(q.distance_to(hc) > 1.0, "nokta %s %s merkezden %d m" % [k, q.round(), int(Vector2(q.x - hc.x, q.z - hc.z).length())])
	if OS.has_environment("ATLA"):   # yalnız ANBU -> Kage bölümü
		pr["rank"] = 3; pr["story"] = LazyFx.g("Journal").FREE
		await _ust(pr)
		return
	# --- akademi
	var kapi = null
	for it in Interact.items:
		if String(it.get("alias", "")) == "academy" and not it.get("interior", false) and Game.to_map(it["pos"]).distance_to(Vector2(Game.village(vid)["x"], Game.village(vid)["y"])) < 1500.0: kapi = it
	_bak(kapi != null, "akademi kapısı")
	if kapi != null:
		pl.respawn(kapi["pos"]); await _w(0.6)
		Interiors.inst.enter(kapi)
		await _bekle(func(): return Interiors.inst.inside != "" and not Interiors.inst.busy, 20.0)
		await _w(0.8)
		var hoca := Interact.items.filter(func(i): return i.get("interior", false) and String(i.get("kind", "")) == "academy")
		_bak(Interiors.inst.inside != "" and not hoca.is_empty(), "akademinin içi, sınav hocası %d" % hoca.size())
		await _foto("akademi")
		if not hoca.is_empty(): Progress.interact(hoca[0])
		await _w(0.5)
		_bak(not Hud.last_dialog.is_empty(), "hoca konuşuyor: %s" % Hud.last_dialog.left(70))
		Hud.close_dialog()
	Exams.data = {"written": 1.0, "practical": 0, "targets": 0}
	Exams._academy_results()
	await _w(0.6)
	_bak(Exams.flags().get("academy_passed", false), "yazılı geçildi")
	for b in get_tree().root.find_children("*", "Button", true, false):
		if b.is_visible_in_tree() and String(b.text) != "" and b.get_parent() != null and not b.disabled and get_tree().paused: b.pressed.emit(); break
	await _w(0.6)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit(); await _w(1.0)
	_bak(Interiors.inst.inside == "", "akademiden çıkıldı")
	# --- takım sınavı: gerçek kural, parşömenin başında bekle
	var at: Vector3 = Exams.find_point(["training"])
	pl.respawn(at + Vector3(2, 0.4, 2)); await _w(3.0)
	Exams.bell_start(); await _w(1.0)
	_bak(Exams.cur == "bell", "takım sınavı başladı, takım %d, hoca %s" % [(Exams.data.get("team", []) as Array).size(), Exams.data.get("sensei") != null])
	if Exams.data.has("scroll"):
		var sp: Vector3 = Exams.data["scroll"]
		_bak(_yer(sp + Vector3(0.9, 0, 0)) != "suda", "parşömenin yeri %s" % _yer(sp + Vector3(0.9, 0, 0)))
		await _foto("takim_sinavi")
		var t := 0.0
		while Exams.cur == "bell" and t < 60.0:
			pl.global_position = sp + Vector3(0.9, 0.1, 0); Exams.data["last_hp"] = pl.hp
			await _w(0.1); t += 0.1
		print("KR   parşömen %.1f sn" % t)
	await _toren(1, "bant töreni")
	# --- görevler, terfiler
	pr["level"] = 100
	_pano(1)
	_pano(2)
	pr["rank"] = 1
	Progress.promote(2); await _w(0.5)
	_bak(String(LazyFx.g("Gear").equipped(pr, "set").get("id", "")).contains(vid), "chūnin takımı %s" % LazyFx.g("Gear").equipped(pr, "set").get("name", "yok"))
	pr["missions_done"] = {"D": 10, "C": 10, "B": 10, "A": 10, "S": 6}
	pr["elements"] = ["suiton", "raiton"]
	Exams.jonin_offer(); await _w(0.3)
	_bak(Hud.last_options.size() >= 2, "jōnin başvurusu açık")
	Hud.close_dialog()
	Missions.accept(Exams._jonin_mission()); await _w(0.5)
	await _yurut("jōnin")
	await _toren(3, "jōnin töreni")
	var kon := []
	for i in LazyFx.g("Gear").owned_ids(pr):
		if String(i) in ["set_jonin", "set_chunin", "set_anbu"]: kon.append(i)
	_bak(vid == "konoha" or kon.is_empty(), "başka köyün rütbe takımı verilmedi %s" % str(kon))
	_pano(3)
	await _ust(pr)


func _ust(pr: Dictionary) -> void:
	pr["missions_done"] = {"D": 10, "C": 10, "B": 10, "A": 10, "S": 6}
	pr["level"] = 185
	if OS.get_environment("ATLA") == "2":   # yalnız adaylık -> Kage
		pr["rank"] = 4
		await _aday(pr)
		return
	Exams.anbu_offer(); await _w(0.3)
	_bak(Hud.last_options.size() >= 2, "ANBU daveti açık")
	Hud.close_dialog()
	Missions.accept(Exams._anbu_mission()); await _w(0.5)
	await _yurut("ANBU")
	await _w(1.0); Hud.close_dialog()
	_bak(int(pr["rank"]) == 4, "ANBU rütbesi, takım %s" % LazyFx.g("Gear").equipped(pr, "set").get("name", "yok"))
	await _aday(pr)


func _aday(pr: Dictionary) -> void:
	pr["level"] = 205
	Missions._rep(vid, 400)
	_bak(Kage.candidacy_ready() == "", "adaylık şartı %s" % Kage.candidacy_ready())
	Kage._start_selection(); await _w(0.6)
	pr["cheats"] = pr.get("cheats", {}); pr["cheats"]["god"] = true
	var izle := Timer.new(); izle.wait_time = 0.1; izle.autostart = true; add_child(izle)
	var enaz := [1.0]
	izle.timeout.connect(func():
		if pl.hp / pl.max_hp < enaz[0]:
			enaz[0] = pl.hp / pl.max_hp
			print("KR can %d / %d" % [int(pl.hp), int(pl.max_hp)])
		if int(pr["rank"]) < 6: pr["level"] = 205   # oyun Güç'ü dövüş kaydından yeniden hesaplıyor
		pl.hp = pl.max_hp)   # denek savunmasız durur: yenilip adaylığı düşürmesin
	await _yurut("adaylık")
	await _toren(6, "yemin töreni")
	_bak(Kage.is_kage(), "Kage, şapka %s" % LazyFx.g("Gear").equipped(pr, "kafa").get("name", "yok"))
	_bak((Kage.st()["squads"] as Array).size() > 0 and (Kage.st()["requests"] as Array).size() > 0, "takım %d, istek %d" % [(Kage.st()["squads"] as Array).size(), (Kage.st()["requests"] as Array).size()])
	LazyFx.g("KageDesk").open(); await _w(1.0)
	await _foto("masa")
	print("KR BITTI hata %d" % kotu)
	get_tree().quit()
