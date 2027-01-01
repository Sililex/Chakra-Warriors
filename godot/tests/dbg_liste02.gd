extends Node
## 2027-01-01 listesi 2: iskele kıyısı, yol mekânları, hoca, kukla, yeniden kurma yeri, cephe, Henge, evlilik, hapis, Ironman (KOY = köy)
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s, true).timeout
func ok(b: bool, a: String) -> void:
	print("L02 %s %s" % ["GECTI" if b else "KALDI", a])
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://../_tmp/liste01/g_%s.png" % ad)
var cam: Camera3D
func _foto(ad: String, hedef: Vector3, uz: Vector3) -> void:
	cam.global_position = hedef + uz
	cam.global_position.y = maxf(cam.global_position.y, Game.ground_height(cam.global_position.x, cam.global_position.z) + 1.5)
	cam.look_at(hedef + Vector3.UP * 1.2)
	cam.make_current()
	await _w(0.7)
	await _cek(ad)
func _git(p: Vector3, s := 4.0) -> void:
	main.player.global_position = Vector3(p.x, Game.ground_height(p.x, p.z) + 1.0, p.z)
	main.player.velocity = Vector3.ZERO
	await _w(s)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var koy := OS.get_environment("KOY") if OS.get_environment("KOY") != "" else "suna"
	var kisim := OS.get_environment("KISIM")
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": koy, "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1), "ironman": true}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	var pl = main.player
	get_tree().create_timer(80.0, true).timeout.connect(func(): print("L02 SURE"); get_tree().quit())
	cam = Camera3D.new()
	cam.far = 6000.0
	cam.fov = 65.0
	get_tree().current_scene.add_child(cam)
	Hud.visible = false
	if kisim != "2":
		# kukla + asili kutuk + hoca
		var tp: Vector3 = Exams.find_point(["training"])
		var ap: Vector3 = Exams.find_point(["academy"])
		print("L02 talim ", tp, " akademi ", ap, " merkez ", VillageFall.center(koy) if false else LazyFx.g("VillageFall").center(koy))
		await _git(tp + Vector3(3, 0, 3), 6.0)
		for yer in [["talim", tp], ["akademi", ap]]:
			var ku := 0
			var ma := 0
			for n in get_tree().get_nodes_in_group("fighters"):
				if n is TrainingDummy and n.global_position.distance_to(yer[1]) < 60.0:
					if n is TsuriMaruta:
						ma += 1
					else:
						ku += 1
			print("L02 %s: kukla %d asili %d" % [yer[0], ku, ma])
		await _foto(koy + "_talim", tp, Vector3(14, 9, 16))
		if koy == "konoha":
			var q: Vector3 = Game.konoha_bl.O + Vector3(650.0 + 18.3, 7.0, 800.0 - 17.0)
			await _git(q + Vector3(0, 0, 4), 3.0)
			await _foto("kutuk", q, Vector3(-3, 2.5, 9))
			for n in get_tree().get_nodes_in_group("fighters"):
				if n is TsuriMaruta and n.global_position.distance_to(q) < 2.0:
					n.take_hit({"dmg": 20.0, "dir": Vector3(0, 0, -1), "knock": 4.0, "attacker": pl, "melee": true})
					await _w(0.25)
					ok(absf(n.th.x) + absf(n.th.y) > 0.05, "asili kutuk sallaniyor %s" % n.th)
			await _cek("kutuk2")
		var TA = null
		for n in get_tree().root.find_children("*", "", true, false):
			if n.get_script() != null and String(n.get_script().resource_path).ends_with("takim_antrenman.gd"):
				TA = n
		for gun in 2:
			var k: Dictionary = TA.kayit()
			k["gun"] = gun + 1
			k["konu"] = "dovus"
			k["konu_gun"] = gun + 1
			k["son"] = 0
			TA._dagil()
			Game.world.env.time_of_day = 0.3
			k["tod"] = 0.3
			await _w(3.0)
			if gun == 0:
				await _git(TA._yer + Vector3(6, 0, 6), 4.0)
			print("L02 hoca gun %d: gorev var %s rutbe %d koyde %s yer %s" % [gun, Missions.quiet(), TA.rutbe(), TA._koyde(), TA._yer])
			ok(is_instance_valid(TA.hoca), "sabah hocasi geldi")
			if is_instance_valid(TA.hoca):
				ok(absf(TA.hoca.global_position.y - Game.ground_height(TA.hoca.global_position.x, TA.hoca.global_position.z)) < 1.5, "hoca zeminde, uzaklik %.0f" % TA.hoca.global_position.distance_to(tp))
				await _foto(koy + "_hoca", TA.hoca.global_position, Vector3(5, 3, 6))
		var fl: Vector3 = LazyFx.g("VillageFall").flag_pos(koy)
		await _git(fl + Vector3(3, 0, 0), 4.0)
		fl = LazyFx.g("VillageFall").flag_pos(koy)
		var b: Node3D = load("res://scripts/core/village_fall.gd").RebuildFlag.new()
		b.vid = koy
		get_tree().current_scene.add_child(b)
		b.global_position = fl
		await _foto(koy + "_sancak", fl, Vector3(9, 7, 12))
		b.queue_free()
		print("L02 bitti")
		get_tree().quit()
		return
	# ---- 2. kısım: dünya
	var t0 := Time.get_ticks_msec()
	for v in Game.world_info["villages"]:
		var t1 := Time.get_ticks_msec()
		var sh: Array = Missions._shore(String(v["id"]))
		if sh.is_empty():
			print("L02 kiyi YOK ", v["id"], " ms ", Time.get_ticks_msec() - t1)
		else:
			var w: Vector3 = Missions._w(sh)
			print("L02 kiyi %s n %d su %d uzak %.0f ms %d" % [v["id"], Missions._shores[String(v["id"])].size(), Missions.iskele_yonu(w)[1], w.distance_to(LazyFx.g("VillageFall").center(String(v["id"]))) , Time.get_ticks_msec() - t1])
	t0 = Time.get_ticks_msec()
	for pid in LegendPaths.PATHS:
		var s: Dictionary = LegendPaths.PATHS[pid]["site"]
		var c := {}
		for cc in Game.world_info["countries"]:
			if cc["id"] == s["country"]:
				c = cc
		var p: Vector2 = Game.saha_yeri(Vector2(float(c["x"]), float(c["y"])) + s["off"])
		for k in 6:
			if Game.terrain_height(p.x, -p.y) > 2.0:
				break
			p = p.lerp(Vector2(float(c["x"]), float(c["y"])), 0.3)
		var y: Vector2 = LegendPaths._duz_yer(p)
		print("L02 yol %s egim %.1f -> %.1f kayma %.0f" % [s["kind"], LegendPaths._egim(p, 60.0), LegendPaths._egim(y, 60.0), p.distance_to(y)])
	print("L02 yol ms ", Time.get_ticks_msec() - t0)
	# evlilik
	Friends.all()["es1"] = {"name": "Eski Es", "status": "öldü", "bond": 100}
	Game.profile["spouse"] = "es1"
	ok(Friends.spouse_id() == "", "olen es evliligi bitirir")
	Friends.all()["es1"]["status"] = ""
	ok(Friends.spouse_id() == "es1", "yasayan es")
	Game.profile.erase("spouse")
	Friends.all().erase("es1")
	# hapis
	for p in WorldPeople.all().values():
		if WorldDay._free(p):
			LazyFx.g("Capture").npc_jail(p, String(p["village"]), "deneme")
			p["missing"] = false
			ok(not WorldDay._free(p), "hapisteki koy isine secilmez")
			p.erase("jailed")
			break
	# dostca / hoca
	pl.set_meta("bout_t", Game.now())
	pl.hp = 0.0
	Progress.on_player_died()
	ok(pl.hp > 0.0 and not is_instance_valid(DeathScene.cur), "dostca dovuste olunmez")
	pl.set_meta("bout_t", -99.0)
	var e := Enemy.new()
	e.setup(Enemy.archetype("rogue", 0))
	get_tree().current_scene.add_child(e)
	e.global_position = pl.global_position + Vector3(3, 0, 0)
	e.team = "enemy"
	e.set_physics_process(false)
	await _w(0.3)
	ok(not Progress._hocan_yendi(), "yabanciya yenilmek normal")
	e.set_meta("slain_fid", "sq_sensei")
	ok(Progress._hocan_yendi(), "hocana yenilmek kalici olum degil")
	e.queue_free()
	# Henge
	var f: Dictionary = Orgs.flags()
	f["rogue"] = true
	f["rogue_from"] = "konoha"
	var vl := Villager.new()
	vl.role = "walker"
	vl.look_extra = {"village": "konoha", "band": Color(0.15, 0.25, 0.5), "band_style": "head", "whole": true}
	get_tree().current_scene.add_child(vl)
	vl.global_position = pl.global_position + Vector3(0, 0, 3)
	var once: bool = Orgs._hunter(vl)
	Buffs.add("henge", 25.0, {"stealth": 1.0})
	print("L02 henge: once saldirgan ", once, " selam ", vl._greeting())
	ok(not Orgs._hunter(vl), "Henge'de ninja tanimaz")
	vl.talk()
	await _w(0.3)
	ok(Hud.dialog_open(), "Henge'de konusma acilir")
	Hud.close_dialog()
	Buffs.remove("henge")
	f["rogue"] = false
	vl.queue_free()
	# iskele
	var koy2: String = Progress.home()
	var sh2: Array = Missions._shore(koy2)
	if not sh2.is_empty():
		Missions.accept({"title": "Deneme", "rank": "D", "village": koy2, "giver": "x", "brief": "x", "steps": [{"kind": "points", "at": [0.0, 0.0] if false else Missions._spot(koy2, 120, 420), "n": 3, "work": "fish", "site": "fish_dock", "label": "x", "text": "x"}]})
		var at: Array = Missions.active()["steps"][0]["at"]
		print("L02 iskele at ", at, " su ", Missions.iskele_yonu(Missions._w(at))[1])
		await _git(Missions._w(at) + Vector3(4, 0, 4), 7.0)
		var yon: Vector3 = Missions.iskele_yonu(Missions._w(at))[0]
		await _foto("iskele", Missions._w(at) + yon * 3.0, yon.rotated(Vector3.UP, 1.3) * 13.0 + Vector3.UP * 5.0)
		Missions.fail("x")
		await _w(1.0)
	# cephe
	WorldRelations.D()["war"] = {"iwa|konoha": {"front": "kusa", "t": 0.0, "dead": {"iwa": 0, "konoha": 0}}}
	var WF = LazyFx.g("WarFront")
	var cc2: Vector3 = WF.center_of("iwa|konoha")
	print("L02 cephe merkez ", cc2)
	await _git(cc2 + Vector3(20, 0, 20), 8.0)
	var say := {}
	if not WF.cur.is_empty():
		for sd in WF.cur["nodes"]:
			say[sd] = (WF.cur["nodes"][sd] as Array).size()
	print("L02 cephe ", say, " gonderilen ", WF.cur.get("sent", {}))
	ok(say.size() == 2 and say.values().min() > 0, "cephede iki taraf da var")
	await _foto("cephe", cc2, Vector3(30, 18, 34))
	print("L02 bitti")
	get_tree().quit()
