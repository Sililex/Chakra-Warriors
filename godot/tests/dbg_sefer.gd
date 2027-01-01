extends Node
## Gece seferleri uçtan uca (TEST_ALANI=1). SEFER=talim,harita,iz,derin | KURAL=1: erken dönüş kuralı
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _bos() -> void:
	var g := 0
	while MissionWork.I().busy_run and g < 2400:
		await get_tree().process_frame
		g += 1
	if g >= 2400: print("SEFER   IS TAKILDI")

func _yer(a: Array) -> Vector3:
	return Game.from_map(Vector2(float(a[0]), float(a[1])))

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "suiton", "village": "konoha", "hair_style": "kısa", "hair": Color(0.3, 0.3, 0.36), "top": Color(0.4, 0.42, 0.46), "skin": Color(0.95, 0.8, 0.68), "eye": Color(0.4, 0.5, 0.6)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.3)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	Cheats.weather = "açık"
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 1, 0))
	await _w(1.0)
	MissionWork.test_auto = true
	var K = LazyFx.g("Kamp").I()
	Game.profile["story_done"] = true
	for tur in OS.get_environment("SEFER").split(",", false):
		Game.world.env.time_of_day = 0.4
		Game.profile["active_mission"] = {}
		var m: Dictionary = Missions._q_sefer("konoha", tur)
		m["rank"] = {"talim": "D", "derin": "B"}.get(tur, "C")
		m["village"] = "konoha"
		var c: Array = m["steps"][1]["at"]
		var b := Game.to_map(Game.TEST_BAHCE)
		var k := Vector2(b.x - float(c[0]) + 40.0, b.y - float(c[1]) + 30.0)
		var ilk: Array = (m["steps"][0]["at"] as Array).duplicate()
		for i in range(1, m["steps"].size()):   # bütün yerler deneme alanına kayar
			if m["steps"][i].has("at"):
				m["steps"][i]["at"] = [float(m["steps"][i]["at"][0]) + k.x, float(m["steps"][i]["at"][1]) + k.y]
		Missions.accept(m)
		m = Missions.active()
		var son: Dictionary = m["steps"][-1]
		print("SEFER ", tur, " baslik ", LazyFx.g("Lang").t(String(m["title"])), " adim ", m["steps"].map(func(x): return x["kind"]), " son yer ", son.get("at", "-") == ilk, " kisi ", son.get("npc", {}).get("name", "-"))
		son["at"] = [b.x + 12.0, b.y + 8.0]
		var t0 := Time.get_ticks_msec()
		var tekrar := 0
		var onceki := -1
		while not Missions.active().is_empty() and Time.get_ticks_msec() - t0 < 100000:
			var i := int(Missions.active()["step"])
			var s: Dictionary = Missions._cur()
			tekrar = tekrar + 1 if i == onceki else 0
			if i != onceki:
				print("SEFER   ", i, " ", s.get("kind", ""), " ", s.get("is", ""), " n ", s.get("n", ""), " | ", LazyFx.g("Lang").t(String(s.get("text", ""))).left(70), " | saat ", snappedf(Game.world.env.time_of_day, 0.01))
			onceki = i
			if tekrar > 14:
				print("SEFER   ADIM GECMIYOR ", i, " noktalar ", K.noktalar.map(func(x): return x["is"]))
				break
			match String(s.get("kind", "")):
				"goto":
					var q := _yer(s["at"])
					pl.global_position = q + Vector3.UP * 1.0
				"points", "collect":
					if s.get("work", "") == "kamp":
						await _w(0.4)
						if Time.get_ticks_msec() % 3 == 0: pass
						await _kamp(K, pl, String(s["is"][0]))
					else:
						var L: Array = Interact.items.filter(func(x): return x.get("qkey", "") == Missions._key())
						if not L.is_empty():
							pl.global_position = (L[0]["pos"] as Vector3) + Vector3(0.6, 0.4, 0.6)
							await _w(0.2)
							Missions.on_interact(L[0])
							await get_tree().process_frame
							await _bos()
				"kill":
					pl.global_position = _yer(s["at"]) + Vector3(0, 1.0, 6)
					await _w(0.8)
					for e in get_tree().get_nodes_in_group("enemies"):
						if is_instance_valid(e) and not e.dead and e.global_position.distance_to(pl.global_position) < 70.0:
							e.take_hit({"dmg": 99999.0, "attacker": pl, "dir": Vector3.FORWARD})
				"talk":
					var id = s.get("npc_id", s.get("npc", {}).get("id", ""))
					var n = Missions.npcs.get(id)
					if n == null or not is_instance_valid(n):
						pl.global_position = _yer(s["at"]) + Vector3(0, 1, 3)
					else:
						pl.global_position = n.global_position + Vector3(0, 0.3, 1.8)
						await _w(0.2)
						n.talk()
						await _w(0.5)
						for tur2 in 3:
							if Hud.dialog_open():
								print("SEFER   konusma: ", String(Hud.last_dialog).left(110).replace("\n", " "))
								_sec()
								await _w(0.4)
			await _w(0.35)
		print("SEFER ", tur, " BITTI ", Missions.active().is_empty(), " sn ", int((Time.get_ticks_msec() - t0) / 1000.0), " para ", int(Game.profile["ryo"]), " beceri ", Game.profile.get("survival", {}), " gece ", Game.profile.get("kamp", {}).get("gece", "-"), " ogrenilen ", Game.profile["learned"].filter(func(x): return String(x).begins_with("hayatta_")))
		Hud.close_dialog()
		if not Game.profile.get("kamp", {}).is_empty():
			await _w(1.2)
			K.topla(true)
			await _w(0.3)
	if OS.get_environment("KURAL") != "":
		await _kural(K, pl)
	print("SEFER HEPSI BITTI")
	get_tree().quit()

func _sec() -> void:
	var l: Array = Hud.find_children("*", "Button", true, false).filter(func(x): return x.is_visible_in_tree())
	if not l.is_empty():
		l[0].pressed.emit()

func _kural(K, pl) -> void:
	var m: Dictionary = Missions._q_sefer("konoha", "talim")
	m["rank"] = "D"
	m["village"] = "konoha"
	Missions.accept(m)
	var S: Script = K.get_script()
	var v: Dictionary = Game.village("konoha")
	pl.global_position = Game.from_map(Vector2(v["x"], v["y"])) + Vector3.UP * 60.0
	Game.profile["active_mission"]["step"] = 0
	S.call("_sefer_bak", 30.0)
	print("SEFER kural yola cikmadan ", not Missions.active().is_empty())
	Game.profile["active_mission"]["step"] = 3
	S.call("_sefer_bak", 10.0)
	print("SEFER kural 10 sn iceride ", not Missions.active().is_empty())
	pl.global_position = Game.TEST_BAHCE + Vector3.UP
	S.call("_sefer_bak", 1.0)
	pl.global_position = Game.from_map(Vector2(v["x"], v["y"])) + Vector3.UP * 60.0
	S.call("_sefer_bak", 10.0)
	S.call("_sefer_bak", 10.0)
	print("SEFER kural cikip girince sayac sifir ", not Missions.active().is_empty())
	S.call("_sefer_bak", 10.0)
	print("SEFER kural 30 sn sonra dustu ", Missions.active().is_empty())
	pl.global_position = Game.TEST_BAHCE + Vector3.UP
	await _w(0.5)

func _kamp(K, pl, ad: String) -> void:
	if Game.profile.get("kamp", {}).is_empty():
		return
	pl.global_position = K._yer() + Vector3(1.6, 0.6, 1.6)
	match ad:
		"gece":
			for e in K.avlar:
				if is_instance_valid(e) and not e.dead and e.kind == "domuz":
					e.take_hit({"dmg": 9999.0, "attacker": pl, "dir": Vector3.FORWARD})
			await _w(0.4)
			Game.world.env.time_of_day = maxf(Game.world.env.time_of_day, 0.8) if Game.world.env.time_of_day > 0.3 else Game.world.env.time_of_day
			K._is(K._uyu)
		"ates": K._is(K._ates_yak)
		"cadir": K._is(K._cadir_isi)
		"pisir": K._is(K._pisir)
		"av":
			var p = null
			for a in K.avlar:
				if is_instance_valid(a) and not a.dead and a.kind != "domuz":
					p = a
			if p == null:
				await _isle(K, "et" if K.noktalar.any(func(x): return x["is"] == "et") else "iz")
				return
			p.global_position = pl.global_position + Vector3(2, 0, 2)
			await _w(0.2)
			p.take_hit({"dmg": 999.0, "attacker": pl, "dir": Vector3.FORWARD})
			await _w(0.8)
			await _isle(K, "et")
			return
		_: await _isle(K, ad)
	await get_tree().process_frame
	await _bos()

func _isle(K, ad: String) -> void:
	for it in K.noktalar:
		if String(it["is"]) == ad:
			K.isle(it)
			await get_tree().process_frame
			await _bos()
			return
