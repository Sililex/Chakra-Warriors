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
	var C = Cheats
	var yol0 := {}
	for pid in LegendPaths.PATHS: yol0[pid] = LegendPaths.state(pid)
	var v0: int = Game.profile["visited"].size(); var g0: int = Progress.gizli_yerler().size()
	var n: int = C.open_travel()
	var ayni := true
	for pid in LegendPaths.PATHS: ayni = ayni and LegendPaths.state(pid) == yol0[pid]
	print("KAN koy ", v0, " -> ", Game.profile["visited"].size(), " / ", Game.world_info["villages"].size(), "  gizli yer ", g0, " -> ", Progress.gizli_yerler().size(), "  bildirilen ", n, "  yol gorevleri ayni ", ayni)
	print("KAN ikinci basis yeni yer ", C.open_travel())
	var bozuk := 0
	for gy in Progress.gizli_yerler():
		if not (gy["git"] as Vector3).is_finite() or (gy["git"] as Vector3).length() < 1.0: bozuk += 1
	print("KAN varis noktasi bozuk ", bozuk, " adlar ", Progress.gizli_yerler().map(func(x): return x["name"]))
	get_tree().quit()
