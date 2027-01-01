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
	var KD = LazyFx.g("KinDrama")
	for v in Game.world_info["villages"].slice(0, 4):
		print("KAN ", v["id"], " ici ", KD.koy_ici(Game.to_world(Vector2(float(v["x"]), float(v["y"])))) if Game.has_method("to_world") else "-")
	Game.profile["level"] = 45
	Game.profile["element"] = "raiton"
	Game.profile["rank"] = 2
	var P = Progress
	for o in P.village_trainer_options("kumo"): print("KAN secenek ", o["label"])
	for o in P.village_trainer_options("kumo"):
		if String(o["label"]).begins_with("Henüz"):
			o["cb"].call()
			print("KAN kilitli:\n", Hud.last_dialog)
	await _w(0.8)
	get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/kan/hoca.png")
	get_tree().quit()
