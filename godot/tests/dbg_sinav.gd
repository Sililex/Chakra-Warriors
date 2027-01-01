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
	Combat.quiet = true
	var S = LazyFx.g("Sinav")
	var hep := []
	for n in 8:
		var r := 1 if n < 4 else 0
		var cal := 2 if n % 2 == 1 else 0
		var id: String = F.add_person("A%d" % n, {"gender": "m"}, r, "patrol", "konoha", pl.global_position, "x")
		var f: Dictionary = F.all()[id]
		f["bond"] = 60
		S.basla(id)
		f["sinav"]["calis"] = cal
		S._kur(id)
		var q: Vector3 = pl.global_position + Vector3((n % 4) * 55.0 - 82.0, 0.2, (n / 4) * 60.0 - 30.0)
		S.sahne["dost"].global_position = q + Vector3(-5, 0, 0)
		S.sahne["hoca"].global_position = q + Vector3(5, 0, 0)
		S.sahne["dost"].home = q
		S.sahne["hoca"].home = q
		hep.append([r, cal, S.sahne["dost"], S.sahne["hoca"]])
		S.sahne = {}
	Engine.time_scale = 2.0
	for z in 4:
		await get_tree().create_timer(18.0).timeout
		for x in hep:
			print("KAN %d sn rutbe %d calis %d: aday %.2f hoca %.2f" % [(z + 1) * 18, x[0], x[1], x[2].hp / x[2].max_hp if is_instance_valid(x[2]) else -1.0, x[3].hp / x[3].max_hp if is_instance_valid(x[3]) else -1.0])
	get_tree().quit()
