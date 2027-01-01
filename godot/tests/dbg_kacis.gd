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
	Combat.quiet = true
	var id: String = F.add_person("Dalgin Dost", {"gender": "m"}, 1, "patrol", "konoha", pl.global_position, "x")
	var f: Dictionary = F.all()[id]
	Aging.set_years(f, 24.0)
	for x in [["yas", 60, 50, true], ["kirgin", -20, 50, false], ["sadakat", 40, 30, false], ["guc", 60, 60, false]]:
		f["bond"] = x[1]; f["loyalty"] = x[2]; f["grief"] = x[3]
		print("KAN sebep ", x[0], " = ", K.sebep(f))
	f["grief"] = false
	K.basla(id)
	f["bond"] = 60
	f["kacacak"]["t"] = Time.get_unix_time_from_system() + 200.0
	K.adim()
	var kp: Vector3 = F.where(id)
	var v: Dictionary = Game.village("konoha")
	print("KAN kapida ", K.kapida(f), " yer ", kp, " merkeze ", int(Game.to_map(kp).distance_to(Vector2(float(v["x"]), float(v["y"])))), "/", v["r"], " secenek ", K.konusma(id).map(func(o): return o["label"]))
	pl.respawn(kp + Vector3(6, 1, 6))
	pl.set_physics_process(true)
	for z in 24:
		await _w(1.0)
		var n = null
		for q in get_tree().get_nodes_in_group("talkers"):
			if String(q.get_meta("friend_id", "")) == id: n = q
		if n != null and z > 8:
			print("KAN kapida bedeni var, %.1f m, sn " % n.global_position.distance_to(pl.global_position), z)
			cam.global_position = n.global_position + Vector3(3, 2.2, 6)
			cam.look_at(n.global_position + Vector3.UP * 1.2)
			cam.make_current()
			await _w(1.0)
			await _cek("kacis_kapi")
			break
	cam.global_position = kp + Vector3(0, 7, -24)
	cam.look_at(kp + Vector3(0, 3, 20))
	await _w(1.0)
	await _cek("kacis_kapi2")
	for vid in ["suna", "kiri", "kumo", "iwa", "ame"]:
		var q: Vector3 = K.kapi({"name": "Dost", "village": vid})
		print("KAN ", vid, " kapi ", q, " zemin ", Game.ground_height(q.x, q.z), " islak ", Game.islak(q.x, q.z))
	get_tree().quit()
