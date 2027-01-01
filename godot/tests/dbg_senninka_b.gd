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
	pl.set_physics_process(true)
	var MD = LazyFx.g("Modes")
	Game.profile["clan"] = "jugo"; Game.profile["level"] = 90; Game.profile["rank"] = 3
	if not "jugo_ofke" in Game.profile["learned"]: Game.profile["learned"].append("jugo_ofke")
	if not Game.profile.has("mastery"): Game.profile["mastery"] = {}
	for q in ["ninjutsu", "taijutsu", "kontrol", "senjutsu"]: Game.profile["mastery"][q] = 90.0
	pl.chakra = 900.0
	MD.select("jugo_ofke")
	print("KAN secili ", MD.selected(), " engel [", MD.lock_reason("jugo_ofke"), "]")
	for ad in ["ilk B", "ikinci B", "ucuncu B"]:
		pl.chakra = 900.0
		MD.tap()
		await _w(3.5)
		print("KAN ", ad, ": asama1 ", Buffs.has("jugo_senninka"), " asama2 ", Buffs.has("jugo_senninka2"), " acik mi ", MD.is_on("jugo_ofke"))
	MD.hold()
	await _w(0.6)
	print("KAN basili B: asama1 ", Buffs.has("jugo_senninka"), " asama2 ", Buffs.has("jugo_senninka2"), " acik mi ", MD.is_on("jugo_ofke"))
	get_tree().quit()
