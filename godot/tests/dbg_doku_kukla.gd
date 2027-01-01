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
	var a: Dictionary = Enemy.archetype("genin_rival", 0); a["respawn"] = false; a["xp"] = 0
	var e := Enemy.new(); e.setup(a); main.add_child(e); e.global_position = at + Vector3(0, 0, -16); e.home = e.global_position
	e.max_hp = 5000.0; e.hp = 5000.0
	await _w(0.3)
	for hal in ["kuklali", "kuklasiz"]:
		var u = null
		if hal == "kuklali":
			u = ClanConstruct.spawn(pl, "puppet", 1, {"tier": 2, "dmg_k": 1.0})[0]
			await _w(0.5)
			u.global_position = e.global_position + Vector3(4, 0, 0)
			u.tgt = e
			await _w(0.4)
		pl.global_position = at
		var sayi0: int = get_tree().root.find_children("*", "Node3D", true, false).size()
		var h0: float = e.hp
		var oc: Vector3 = pl.global_position
		var kyer = u.global_position if u != null else null
		cam.global_position = at + Vector3(13, 6, -8); cam.look_at(at + Vector3(0, 1, -10)); cam.make_current()
		PathJutsu.cast_path(pl, "shirogane_doku_kiri", e)
		for z in [0.7, 0.9]:
			await _w(z)
			await _cek("doku_%s_%d" % [hal, int(z * 10)])
		await _w(1.6)
		var k2 = u.global_position if u != null and is_instance_valid(u) else null
		print("KAN DOKU ", hal, " oyuncu-dusman %.1f m, dusman can kaybi %.0f" % [oc.distance_to(e.global_position), h0 - e.hp], " kukla oncesi ", kyer, " sonrasi ", k2)
		if u != null and is_instance_valid(u): u.vanish()
		await _w(1.0)
		e.global_position = at + Vector3(0, 0, -16)
	get_tree().quit()
