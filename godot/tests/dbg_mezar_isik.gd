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
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": OS.get_environment("KOY"), "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	get_tree().create_timer(150.0).timeout.connect(func(): get_tree().quit())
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
	var kv := OS.get_environment("KOY")
	var G = LazyFx.g("Graveyard")
	Combat.quiet = true
	for z in 30:
		if G.village_ready(kv): break
		await _w(1.0)
	var gp: Vector3 = G.pos_of(kv)
	pl.respawn(Vector3(gp.x, Game.ground_height(gp.x, gp.z) + 1.0, gp.z + 1.0))
	pl.set_physics_process(false)
	Game.world.env.time_of_day = 0.98
	var g = null
	for z in 40:
		await _w(0.5)
		for n in get_tree().root.find_children("*", "Graveyard", true, false): g = n
		if g != null: break
	print("KAN ", kv, " kuruldu ", g != null, " hazir ", G.village_ready(kv))
	if g == null:
		get_tree().quit(); return
	await _w(3.0)
	var ss = pl.get_world_3d().direct_space_state
	var c: Vector3 = g.global_position
	for n in g.get_children():
		if String(n.scene_file_path).contains("stone_toro"):
			var p: Vector3 = n.global_position
			var sh := SphereShape3D.new(); sh.radius = 0.5
			var q := PhysicsShapeQueryParameters3D.new(); q.shape = sh; q.transform = Transform3D(Basis.IDENTITY, p + Vector3(0, 1.0, 0)); q.exclude = [pl.get_rid()]
			var ad := []
			for h in ss.intersect_shape(q, 8):
				if not n.is_ancestor_of(h["collider"]): ad.append(String(h["collider"].name))
			print("KAN fener ", p - c, " carpan ", ad)
	print("KAN isik kaydi ", Lights._sahip.has("mezarlik:" + kv))
	pl.visible = false
	for a in [["genis", Vector3(0, 9, 24), Vector3(0, 0.5, 0)], ["goz", Vector3(0.3, 1.7, 13), Vector3(0, 1.2, 0)], ["ust", Vector3(0.1, 34, 3), Vector3(0, 0, 2.5)]]:
		cam.fov = 60.0
		cam.global_position = c + a[1]
		cam.look_at(c + a[2])
		cam.make_current()
		Game.world.env.time_of_day = 0.98
		await _w(1.5)
		await _cek("mez_%s_%s" % [kv, a[0]])
	get_tree().quit()
