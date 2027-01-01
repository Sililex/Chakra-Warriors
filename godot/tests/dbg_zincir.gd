extends Node
## Kan sistemi çekimi (test bahçesi): darbe, kesik, duvar, göl
var main: Node
const D := "../_tmp/kan/"
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(D + ad + ".png")
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	get_tree().create_timer(95.0).timeout.connect(func(): get_tree().quit())
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var at: Vector3 = Game.TEST_BAHCE
	at.y = Game.ground_height(at.x, at.z) + 0.1
	await _w(2.0)
	Hud.close_dialog()
	Hud.visible = false
	pl.set_physics_process(false)
	pl.global_position = at
	pl.rotation.y = 0.0
	Game.profile["age"] = 24
	pl.rebuild_model()
	var cam := Camera3D.new()
	cam.fov = 42.0
	main.add_child(cam)
	cam.make_current()
	var Y = LazyFx.g("Yara")
	var b0: Vector3 = at
	var F = LazyFx.g("Friends")
	Combat.quiet = true
	pl.set_physics_process(true)
	var id: String = F.add_person("Aday", {"gender": "m"}, 1, "patrol", "konoha", pl.global_position, "x")
	var f: Dictionary = F.all()[id]
	f["bond"] = 60
	Aging.set_years(f, 24.0)
	var K = LazyFx.g("Kacis")
	for n in ["guc", "yas", "sadakat", "kirgin"]:
		f["kacacak"] = {"neden": n}
		var o := []
		for b in [0, 30, 60, 100]:
			f["bond"] = b
			o.append("%.2f" % K.sans(f))
		print("KAN kacis ", n, " ", o)
	f.erase("kacacak")
	f["bond"] = 60
	f["bond"] = 10
	for z in 200: F.add_bond(id, 1, true, true)
	print("KAN pasif 200 x +1 sonrasi bag ", f["bond"])
	f["bond"] = 10
	var say := 0
	var esik := {}
	while int(f["bond"]) < 100 and say < 300:
		F.add_bond(id, 5, true); F.add_bond(id, 5, true); say += 1
		for e in [30, 55, 60, 80, 100]:
			if int(f["bond"]) >= e and not esik.has(e): esik[e] = say
	print("KAN iyi sohbet sayisi (bag: kacinci) ", esik)
	f["bond"] = 60
	# 3) darbe (Kage degilken)
	var C = LazyFx.g("ClanPolitics")
	pl.respawn(LazyFx.g("VillageFall").flag_pos("konoha") + Vector3(0, 1, 25))
	await _w(3.0)
	var cl: String = C.clans_of("konoha")[0]
	if cl == String(Game.profile.get("clan", "")): cl = C.clans_of("konoha")[1]
	print("KAN darbe ", cl, " quiet ", Missions.quiet(), " kage ", C.player_kage_of("konoha"))
	C.rec("konoha", cl)["plot"] = 1
	C._coup("konoha", cl)
	print("KAN kage ", C.live["kage"].display_name, " ", C.live["kage"].team, " hepsi ", C.live["hepsi"].map(func(e): return [e.display_name, e.team]))
	print("KAN canli ", C.live.get("halk"), " karsi ", C.live.get("nodes", []).size())
	await _w(4.0)
	cam.global_position = LazyFx.g("VillageFall").flag_pos("konoha") + Vector3(0, 9, 26); cam.look_at(LazyFx.g("VillageFall").flag_pos("konoha") + Vector3.UP); cam.make_current()
	await _cek("darbe")
	pl.hp = pl.max_hp
	for e in C.live.get("nodes", []):
		if is_instance_valid(e) and not e.is_dead(): e.queue_free()
	await _w(2.0)
	print("KAN darbe sonu live ", C.live.size(), " plot ", C.rec("konoha", cl)["plot"], " bag ", C.rec("konoha", cl)["rel"])
	# katildigin darbe
	var c2: String = C.clans_of("konoha")[-1]
	C.rec("konoha", c2)["joined"] = true
	pl.hp = pl.max_hp
	C._coup("konoha", c2)
	await _w(2.0)
	print("KAN katilinca yan ", C.live.get("kat"), " karsi ", C.live.get("nodes", []).map(func(e): return [e.display_name, e.team] if is_instance_valid(e) else null))
	for e in C.live.get("nodes", []):
		if is_instance_valid(e): e.queue_free()
	await _w(2.0)
	print("KAN kalan darbe kisisi ", get_tree().get_nodes_in_group("fighters").filter(func(e): return e.has_meta("coup") or e.has_meta("coup_sadik")).size())
	print("KAN yeni kage ", Kage.kage_name("konoha"), " live ", C.live.size())
	get_tree().quit()
