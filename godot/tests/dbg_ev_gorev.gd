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
	pl.respawn(at)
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
	var K = LazyFx.g("Kin")
	K.ensure() if K.has_method("ensure") else null
	var id: String = K.head()
	print("KAN ev sahibi ", id, " ", F.all().get(id, {}).get("name"))
	if id == "":
		id = F.add_person("Anne", {"gender": "f"}, 1, "patrol", Progress.home(), pl.global_position, "x")
	var f: Dictionary = F.all()[id]
	f["status"] = ""; f["away"] = 0.0; f["party"] = false; f["village"] = Progress.home(); f["ninja"] = true
	for g in [false, true]:
		Game.world.env.time_of_day = 0.05 if g else 0.5
		for j in ["görev", "evde", "nöbet", "antrenman"]:
			f["job"] = j
			print("KAN gece %s is %s -> liste: %s | evde: %s" % [HomeLife.night(), j, F.where_text(id), HomeLife._kin_home(id)])
	get_tree().quit()
