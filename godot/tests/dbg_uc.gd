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
	var K = LazyFx.g("Kacis")
	var T = LazyFx.g("Tehlike")
	Combat.quiet = true
	pl.set_physics_process(true)
	Game.profile["rank"] = 2
	var ids: Array = []
	for z in 3:
		ids.append(F.add_person("Dost %d" % z, {"gender": "m"}, 1, "patrol", "konoha", pl.global_position, "x"))
		F.all()[ids[z]]["bond"] = 60
		Aging.set_years(F.all()[ids[z]], 24.0)
	# 3) uzaktaki cagriya gercekten gitmek (900 m) + katile birlikte dovus
	var en: Dictionary = Missions._bb_new("C")
	Missions._bingo()["list"].append(en)
	var h: Dictionary = F.all()[ids[2]]
	F.set_party(ids[2], true)
	var v: Dictionary = Game.village("konoha")
	var c: Vector3 = Game.from_map(Vector2(float(v["x"]), float(v["y"])))
	var hedef: Vector3 = Missions.open_ground(c + Vector3(0, 0, float(v["r"]) + 900.0), 60.0)
	pl.respawn(c + Vector3(0, 30, float(v["r"]) + 100.0))
	await _w(2.0)
	hedef.y = Game.ground_height(hedef.x, hedef.z)
	var mp: Vector2 = Game.to_map(hedef)
	en["hide"] = [mp.x, mp.y]; en["area"] = [mp.x, mp.y]
	var dy: String = F.add_person("Uzaktaki", {"gender": "f"}, 1, "patrol", "konoha", pl.global_position, "x")
	F.all()[dy]["bond"] = 60
	print("KAN cagri basladi ", T.basla(dy, int(en["id"])), " yer ", T.liste())
	cam.current = false
	if pl.cam: pl.cam.make_current()
	var t0 := 0.0
	while t0 < 45.0 and T.sahne.is_empty():
		var yon: Vector3 = hedef - pl.global_position
		yon.y = 0.0
		pl.global_position += yon.normalized() * minf(yon.length(), 16.0)
		pl.global_position.y = Game.ground_height(pl.global_position.x, pl.global_position.z) + 0.3
		t0 += 0.35
		if int(t0 / 0.35) % 8 == 0: print("KAN yol %.0f sn hedefe %.0f m can %d/%d oldu %s iceride %s gorev %s" % [t0, pl.global_position.distance_to(hedef), pl.hp, pl.max_hp, pl.is_dead(), Interiors.inst.inside if Interiors.inst else "-", Missions.quiet()])
		await _w(0.35)
		if Hud.dialog_open():
			print("KAN kus: ", Hud.last_dialog)
			Hud.last_options[0]["cb"].call()
			print("KAN isaret ", Game.profile.get("waypoint"))
	print("KAN varinca sahne ", not T.sahne.is_empty(), " sn %.0f" % t0, " hedefe %.0f m" % pl.global_position.distance_to(hedef))
	if not T.sahne.is_empty():
		pl.hp = 99999.0
		for z in 14:
			await _w(1.0)
			if T.sahne.is_empty(): break
			var b = T.sahne["kacak"]
			var n = T.sahne["dost"]
			var yol = null
			for m in F.inst().members: yol = m["node"]
			if not is_instance_valid(b): break
			print("KAN kacak %d dost %d yoldas %s %.0f m hedefi kacak %s" % [b.hp, n.hp if is_instance_valid(n) else -1, str(is_instance_valid(yol)), yol.global_position.distance_to(b.global_position) if is_instance_valid(yol) else -1.0, str(is_instance_valid(yol) and yol.target == b)])
			if z == 4: await _cek("yetis")
			if z == 12 and not b.is_dead(): b.hp = 0.0; b.die({"src": pl})
		await _w(1.5)
		print("KAN sonuc bag ", F.all()[dy]["bond"], " ", F.all()[dy]["log"][-1], " isaret ", Game.profile.get("waypoint"))
	get_tree().quit()
