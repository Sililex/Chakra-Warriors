extends Node
## 2026-12-26 dört şikâyet: yoldaki düello / konuşma ateşkesi, gözsüz Susanoo, mühür kapanınca kaybolan beden, bina yıkımı + merdiven
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ok(ad: String, iyi: bool, ek := "") -> void:
	print("DORT %s %s %s" % ["GECTI" if iyi else "KALDI", ad, ek])
func _parca(m: Node) -> int:
	var n := 0
	for x in m.find_children("*", "MeshInstance3D", true, false):
		if x.is_visible_in_tree() and x.mesh != null and not x.is_queued_for_deletion():
			n += 1
	return n
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("res://../_tmp/dort_yik/%s.jpg" % ad, 0.88)
func _goz(id: String) -> void:
	var pr: Dictionary = Game.profile
	for yv in ["sag_goz", "sol_goz"]:
		if id == "":
			pr["equip"].erase(yv)
		else:
			var u := 990000 + (pr["gear"] as Array).size()
			pr["gear"].append({"uid": u, "id": id, "lvl": 3})
			pr["equip"][yv] = u
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/dort_yik"))
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "hair": Color(0.2, 0.15, 0.1), "eye": Color(0.2, 0.15, 0.1), "age": "adult"}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(1.0)
	Hud.close_dialog()
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.45
	var pl = Game.player
	print("DORT HAZIR")
	if OS.get_environment("KISIM") != "yik":
		var kisa: bool = OS.get_environment("KISIM") == "muhur"   # yalnız süreye takılan son durum
		if not kisa:
			# 1) konuşma ateşkesi + düello
			var a := Enemy.archetype("rogue", 0)
			a["respawn"] = false
			var e := Enemy.new()
			e.setup(a)
			get_tree().current_scene.add_child(e)
			e.global_position = pl.global_position + Vector3(20, 0.5, 0)
			e.set_physics_process(false)
			await _w(0.2)
			var h0: bool = Combat.hostile(e, pl)
			Hud.dialog("Deneme", "Cevap bekliyorum.", [{"label": "Tamam", "cb": func(): pass}])
			await _w(0.2)
			var h1: bool = Combat.hostile(e, pl)
			Hud.close_dialog()
			await _w(0.2)
			_ok("konusma", h0 and not h1 and Combat.hostile(e, pl), "once %s acikken %s" % [h0, h1])
			pl.fight_until = Game.now() + 5.0
			Hud.dialog("Deneme", "Dövüş ortası.", [{"label": "Tamam", "cb": func(): pass}])
			await _w(0.2)
			_ok("dovus_ortasi_ateskes_yok", Combat.hostile(e, pl))
			Hud.close_dialog()
			e.queue_free()
			pl.fight_until = 0.0
			var c: Vector3 = pl.global_position + Vector3(0, 0, 12)
			Encounters.cur = {"kind": "duel", "nodes": [], "t": 0.0, "center": c}
			Encounters._start_duel(c)
			var da = Encounters.cur["a"]
			var db = Encounters.cur["b"]
			var hp0: float = pl.hp
			for i in 40:
				await _w(0.1)
				if Hud.dialog_open(): break
			var acildi: bool = Hud.dialog_open()
			await _w(5.0)
			_ok("duello_soru_acikken", acildi and pl.hp >= hp0 and da.target != pl and db.target != pl and Combat.hostile(da, db), "can %.0f/%.0f" % [pl.hp, hp0])
			Hud.close_dialog()
			await _w(3.0)
			_ok("duello_karismayinca", pl.hp >= hp0 and da.target != pl and db.target != pl)
			if is_instance_valid(da) and is_instance_valid(db) and not da.dead and not db.dead:
				Encounters._side(da, db)
				await _w(0.2)
				_ok("duello_taraf", Combat.hostile(db, pl) and not Combat.hostile(da, pl))
			Encounters._abort()
			await _w(0.5)
			# 2) gözsüz Susanoo
			var ey = pl.combat.modes.eyes
			Game.profile["flags"]["ems_susanoo"] = true
			_goz("")
			ey._start_susanoo()
			await _w(0.3)
			_ok("susanoo_gozsuz", not ey.susanoo and not ey._can_susanoo())
			_goz("goz_ems")
			ey._start_susanoo()
			await _w(1.0)
			var ac: bool = ey.susanoo
			_goz("")
			await _w(0.8)
			_ok("susanoo_goz_cikinca", ac and not ey.susanoo, "acildi %s" % ac)
		# 3) mühür
		for bi in (["kaya"] if kisa else ["kanat", "kaya"]):
			for yen in ([true] if kisa else [false, true]):
				Game.profile["juin_form"] = bi
				var p0 := _parca(pl.model)
				LazyFx.g("PathJutsu")
				load("res://scripts/combat/fx/yilan_yolu_v2b.gd").juin_ni_no_dankai(Combat.jutsu.path if Combat.get("jutsu") != null and Combat.jutsu.get("path") != null else get_tree().root.find_child("PathJutsu", true, false), pl, null)
				await _w(2.0)
				var p1 := _parca(pl.model)
				if yen:
					pl.rebuild_model()
					await _w(1.0)
				Buffs.remove("juin2")
				await _w(3.0)
				var p2 := _parca(pl.model)
				_ok("muhur_%s_%s" % [bi, "yenilendi" if yen else "duz"], p2 >= p0 - 1 and pl.model.visible, "parca once %d acik %d sonra %d" % [p0, p1, p2])
				pl.hp = pl.max_hp
				pl.stop_flight()
				await _w(0.5)
	else:
		var VB = LazyFx.g("VillageBlast")
		var kok: Node = LazyFx.g("VillageRuin")._root_of("konoha")
		var ix: Dictionary = VB._index(kok)
		var cam := Camera3D.new()
		cam.far = 3000.0
		cam.fov = 65.0
		get_tree().current_scene.add_child(cam)
		pl.set_physics_process(false)
		var kl := {}
		for k in ix["koru"]:
			for it in ix["koru"][k]:
				kl[it[0].get_ref()] = it[1]
		print("DORT korunan parca ", kl.size())
		# merdivene en yakın bina
		var sec := []
		var gor := {}
		for k in ix["cs"]:
			for it in ix["cs"][k]:
				var cs = it[0].get_ref()
				var yp: Array = cs.get_meta("yapi", [])
				if yp.is_empty() or gor.has(yp[3]) or "sur" in String(yp[0]) or "uzun" in String(yp[0]): continue
				gor[yp[3]] = true
				for q in kl:
					var d := Vector2(yp[3].x - kl[q][0], yp[3].z - kl[q][1]).length()
					if d < 26.0 and absf(float(kl[q][9]) - yp[3].y) < 5.0: sec.append([d, yp, q])
		sec.sort_custom(func(x, y): return x[0] < y[0])
		print("DORT merdiven yakini bina ", sec.size())
		for i in mini(2, sec.size()):
			var yp: Array = sec[i * 5 % sec.size()][1]
			var m: Node = sec[i * 5 % sec.size()][2]
			var p: Vector3 = yp[3]
			var y: Vector3 = Vector3(kl[m][0], p.y, kl[m][1]) - p
			y = (y * Vector3(1, 0, 1)).normalized()
			pl.global_position = p + y * 34.0 + Vector3(0, 2, 0)
			cam.make_current()
			cam.global_position = p + y.rotated(Vector3.UP, 0.7) * 36.0 + Vector3.UP * 21.0
			cam.look_at(p + Vector3.UP * 4.0)
			await _w(4.0)
			await _cek("%d_0" % i)
			var t0 := Time.get_ticks_msec()
			VB.hit(p + Vector3.UP * 3.0, 7.0, WorldDamage)
			var koru_hit := Vector3(kl[m][0], float(kl[m][9]) + 1.0, kl[m][1])
			VB.hit(koru_hit, 4.0, WorldDamage)
			var sag := []   # çevredeki bütün korunan parçalar
			for q in kl:
				if Vector2(p.x - kl[q][0], p.z - kl[q][1]).length() < 45.0: sag.append(q)
			for an in [500, 1100, 1500, 1900, 2600, 4500]:
				while Time.get_ticks_msec() - t0 < an: await get_tree().process_frame
				await _cek("%d_%d" % [i, an])
			_ok("merdiven_%d" % i, is_instance_valid(m) and sag.all(func(q): return is_instance_valid(q) and not q.disabled), "bina %s, yikilan %d, korunan %d" % [yp[0], VB._down.size(), sag.size()])
			print("DORT adsiz yikilan ", VB._down.filter(func(g): return (g["yapi"] as Array).is_empty()).map(func(g): return [g["pos"], snappedf(g["w"], 0.1), snappedf(g["d"], 0.1), snappedf(g["h"], 0.1)]))
			var bul := false
			for g in VB._down:
				if g["pos"].distance_to(p) < 1.0 and is_instance_valid(g.get("rubble")): bul = g["rubble"].visible and g["rubble"].scale.y > 0.9
			_ok("yikik_tam_boy_%d" % i, bul)
			if i == 0:
				VB.SAN.hiz = 12.0
				for g in VB._down: g["t"] = -99.0
				for an in 3:
					await _w(3.2)
					await _cek("%d_onarim_%d" % [i, an])
				await _w(14.0)
				await _cek("%d_onarim_son" % i)
				_ok("onarim_bitti", VB._down.is_empty(), str(VB._down.size()))
				VB.SAN.hiz = 1.0
	print("DORT BITTI")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
