extends Node
## Beş yeni klan: 1) yapay zekâ her tekniği atıyor mu (5 çift aynı anda), 2) kalkan, sektirme, şifa, kayma, erime ölçümü. TEST_ALANI=1
var main: Node
var atilan := {}

class ErrCount extends Logger:
	var mx := Mutex.new()
	var counts := {}
	func _log_error(function: String, file: String, line: int, code: String, rationale: String, _en: bool, error_type: int, bts: Array[ScriptBacktrace]) -> void:
		var msg := rationale if rationale != "" else code
		var lam := msg.contains("Lambda capture")
		if not lam and error_type != ERROR_TYPE_SCRIPT:
			return
		var where := "%s:%d %s" % [file.get_file(), line, function]
		for bt in bts:
			if bt.get_frame_count() > 0:
				where = "%s:%d %s" % [bt.get_frame_file(0).get_file(), bt.get_frame_line(0), bt.get_frame_function(0)]
				break
		if lam and (where.begins_with("clan_jutsu") or where.begins_with("alet_kit")):
			where += " <- " + str(Engine.get_meta("lam_cur", "?"))
		var key := ("LAMBDA " if lam else "SCRIPT " + msg.substr(0, 60) + " ") + where
		mx.lock()
		counts[key] = int(counts.get(key, 0)) + 1
		mx.unlock()


var errs := ErrCount.new()

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _dusman(p: Vector3, js: Array, grup: String, lv := 90) -> Enemy:
	var ar: Dictionary = Enemy.archetype("rogue", 0)
	ar.merge({"hp": 9e5, "level": lv, "guard": 0.0, "sub": 0.0, "jutsu": js, "tools": false, "respawn": false, "no_clan": true}, true)
	var d := Enemy.new()
	d.setup(ar)
	get_tree().current_scene.add_child(d)
	d.global_position = p
	d.max_hp = 9e5
	d.hp = 9e5
	d.set_meta("faction", grup)
	return d

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(105.0, true, false, true).timeout.connect(func(): print("KAI bekci: sure doldu"); get_tree().quit())
	OS.add_logger(errs)
	await get_tree().process_frame
	var kl := "kosetsu"
	var vid := "shimo"
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": kl, "element": "suiton", "village": vid, "hair_style": "kısa", "hair": Color(0.3, 0.3, 0.36), "top": Color(0.4, 0.42, 0.46), "skin": Color(0.95, 0.8, 0.68), "eye": Color(0.4, 0.5, 0.6)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null:
		await _w(0.3)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	Game.world.env.time_of_day = 0.45
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 1, 0))
	await _w(1.5)
	Game.profile["level"] = 95
	Game.profile["mastery"] = Game.profile.get("mastery", {})
	for k in ["ninjutsu", "chakra", "taijutsu"]:
		Game.profile["mastery"][k] = 200.0
	Hud.show_game_hud(false)
	Combat.quiet = true
	Cheats.weather = "açık"
	pl.max_hp = 9e5
	pl.hp = 9e5
	Jutsu.jutsu_cast.connect(func(c, q): atilan[String(q)] = String(c.get_meta("klan", "oyuncu")) if is_instance_valid(c) else "?")
	var O0: Vector3 = Game.TEST_BAHCE
	if OS.get_environment("KISIM") != "2":
		var cift := []
		var k5 := ["kosetsu", "hibiki", "amadoku", "yuzen", "kazetsuna"]
		for i in 5:
			var ids: Array = ClanWorld.clan_jutsu_ids(k5[i])
			var a := TAU * i / 5.0
			var m := O0 + Vector3(sin(a), 0, cos(a)) * 26.0
			m.y = Game.ground_height(m.x, m.z) + 0.1
			var e := _dusman(m, ids.duplicate(), "konoha")
			e.set_meta("klan", k5[i])
			var d := _dusman(m + Vector3(sin(a), 0, cos(a)) * 7.0, [], "rogue")
			d.set_physics_process(false)
			cift.append({"e": e, "d": d, "ids": ids, "kal": ids.filter(func(q): return OS.get_environment("KALAN") == "" or String(q) in OS.get_environment("KALAN").split(",")), "t": 0.0, "at": m})
		print("KAI dusman mi ", Combat.hostile(cift[0]["e"], cift[0]["d"]), " teknik ", cift.map(func(x): return x["ids"].size()))
		var t0 := Time.get_ticks_msec()
		var iz_t := 0
		while Time.get_ticks_msec() - t0 < int(OS.get_environment("SN") if OS.has_environment("SN") else "42") * 1000 and cift.any(func(x): return not x["kal"].is_empty()):
			await get_tree().physics_frame
			if OS.has_environment("IZLE") and Time.get_ticks_msec() - iz_t > 700:
				iz_t = Time.get_ticks_msec()
				for zi in OS.get_environment("IZLE").split(","):
					var z: Enemy = cift[int(zi)]["e"]
					print("KAI iz %s %.1f durum %s t %.1f birak %.1f teknik %s zorla %s yog %.1f etki %s uzak %.1f chakra %.0f kalan %s" % [zi, (iz_t - t0) / 1000.0, z.state, z.state_t, z.cast_release, z.get_meta("cast_id", "-"), z.get_meta("force_jutsu", "-"), z._yog_k, z.statuses.keys(), z.global_position.distance_to(cift[int(zi)]["d"].global_position), z.chakra, cift[int(zi)]["kal"]])
			for x in cift:
				var e: Enemy = x["e"]
				var d: Enemy = x["d"]
				x["kal"] = x["kal"].filter(func(q): return not atilan.has(q))
				if not is_instance_valid(e) or x["kal"].is_empty():
					continue
				e.hp = e.max_hp
				d.hp = d.max_hp
				e.max_chakra = 600.0   # yoğurma payı bırakma: her teknik normal boyda
				e.chakra = 195.0
				e.stamina = 500.0
				e.target = d
				d.global_position = x["at"] + (d.global_position - x["at"]).normalized() * 7.0
				if e.global_position.distance_to(x["at"]) > 5.0 and e.state != "cast":
					e.global_position = x["at"]
				if e.state != "cast" and not e.has_meta("force_jutsu"):
					e.jgap = 0.0
					e.ranged_cd = 0.0
					e.jcd.clear()
					e._jfail_ids.clear()
					x["i"] = int(x.get("i", -1)) + 1
					e.set_meta("force_jutsu", x["kal"][int(x["i"]) % x["kal"].size()])
				elif e.state != "cast":
					e.jgap = minf(e.jgap, Game.now())
					e.ranged_cd = 0.0
		for x in cift:
			print("KAI ", x["e"].get_meta("klan"), " atilan ", x["ids"].size() - x["kal"].size(), "/", x["ids"].size(), " atilmayan ", x["kal"], " durum ", x["e"].state)
			x["e"].queue_free()
			x["d"].queue_free()
		await _w(1.0)
	if OS.get_environment("KISIM") != "1":
		for a in get_tree().get_nodes_in_group("klan_alan"): a.guc = 0.0
		var KO = load("res://scripts/combat/fx/klan_v2/kosetsu.gd")
		var HI = load("res://scripts/combat/fx/klan_v2/hibiki.gd")
		var YU = load("res://scripts/combat/fx/klan_v2/yuzen.gd")
		var PJ = LazyFx.g("PathJutsu").get_pinst()
		pl.respawn(O0 + Vector3.UP * 0.2)
		await _w(0.6)
		# kırağı kabuğu yapay zekâda
		var e1 := _dusman(O0 + Vector3(0, 0.1, -10), [], "konoha")
		e1.set_physics_process(false)
		KO.shimogoromo(PJ, e1, pl)
		await _w(0.8)
		var s0: float = float((e1.get_meta("shields", {}) as Dictionary).get("kosetsu_shimogoromo", {}).get("hp", -1.0))
		var e2 := _dusman(O0 + Vector3(1.5, 0.1, -10), [], "rogue")
		e2.set_physics_process(false)
		var k1: float = Combat.absorb(e1, s0 * 0.5)
		var k2: float = Combat.absorb(e1, s0 * 0.8)
		await _w(0.4)
		print("KAI kabuk guc ", snappedf(s0, 1), " yari darbe gecen ", snappedf(k1, 1), " kiran darbe gecen ", snappedf(k2, 1), " yandaki dusman etki ", e2.statuses.keys(), " kabuk parcasi kaldi ", e1.model.skel.find_children("*", "BoneAttachment3D", true, false).filter(func(q): return q.get_child_count() == 3 and q.get_child(0) is MeshInstance3D and q.get_child(0).mesh and String(q.get_child(0).mesh.resource_name).contains("pul")).size())
		# ses telleri: mermi geri döner (oyuncu ve yapay zekâ)
		for kim in [pl, e1]:
			var at: Node3D = e1 if kim == pl else pl
			HI.genpeki(PJ, kim, at)
			await _w(0.7)
			var yon: Vector3 = (kim.global_position - at.global_position).normalized()
			var pr = JutsuEngine.spawn_projectile(at, {"element": ""}, at.global_position + Vector3.UP + yon * 1.5, yon, "orb", 0.2, 22.0, {"dmg": 50.0})
			if pr.get_parent() == null: get_tree().current_scene.add_child(pr)
			pr.global_position = at.global_position + Vector3.UP + yon * 1.5
			var don := false
			for i in 60:
				await get_tree().process_frame
				if is_instance_valid(pr) and pr.has_meta("hibiki_s"):
					don = pr.shooter == kim and pr.vel.dot(yon) < 0.0
					break
			print("KAI tel ", "oyuncu" if kim == pl else "yapay zeka", " sektirdi ", don)
		# şifa kaynağı: kendisi + dostu, düşman iyileşmez
		var dost := _dusman(O0 + Vector3(1.6, 0.1, 0.5), [], "konoha")
		dost.set_physics_process(false)
		dost.set("team", pl.get("team"))
		pl.hp = pl.max_hp * 0.4
		dost.hp = dost.max_hp * 0.4
		var pc: float = pl.hp
		var dc: float = dost.hp
		var hs: bool = Combat.hostile(pl, dost)
		YU.iyashi_no_yu(PJ, pl, null)
		await _w(4.0)
		print("KAI sifa oyuncu +%.1f%% yandaki (dusman mi %s) +%.1f%%" % [(pl.hp - pc) / pl.max_hp * 100.0, str(hs), (dost.hp - dc) / dost.max_hp * 100.0])
		dost.queue_free()
		# donmuş zemin: koşan kayar, duran kaymaz; ateşle erir
		for a in get_tree().get_nodes_in_group("klan_alan"): a.guc = 0.0
		await _w(0.3)
		e1.global_position = O0 + Vector3(-2, 0.1, -9)
		e2.global_position = O0 + Vector3(2, 0.1, -9)
		e1.statuses.clear()
		e2.statuses.clear()
		KO.itetsuchi(PJ, pl, e1)
		await _w(0.9)
		e1.velocity = Vector3(5, 0, 0)
		e2.velocity = Vector3.ZERO
		await _w(0.6)
		print("KAI buz kosan ", e1.statuses.keys(), " duran ", e2.statuses.keys())
		var al = get_tree().get_first_node_in_group("klan_alan")
		var g0: float = al.guc if al else -1.0
		if al: load("res://scripts/combat/savas_suyu.gd").buharlastir(al.global_position, 4.0, 1.0)
		await _w(0.2)
		print("KAI buz guc ", snappedf(g0, 0.01), " atesten sonra ", snappedf(al.guc, 0.01) if is_instance_valid(al) else "eridi")
	print("KAI hatalar ", errs.counts)
	print("KAI bitti")
	get_tree().quit()
