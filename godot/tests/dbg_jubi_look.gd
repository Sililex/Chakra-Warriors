extends Node
## 2026-12-26: yeni On Kuyruk modeli oyunda: dört yandan + yürürken + saldırırken görüntü
var main: Node
func _box_d(b: Node3D, p: Vector3) -> float:
	var best := 1e9
	for c in b.rig.colliders:
		var body = c.get_meta("body") if c.has_meta("body") else c
		if not (body is Node3D) or body.get_child_count() == 0:
			continue
		var sh = body.get_child(0).shape if body.get_child(0) is CollisionShape3D else null
		if not (sh is BoxShape3D):
			continue
		var l: Vector3 = body.global_transform.affine_inverse() * p
		var h: Vector3 = sh.size * 0.5
		var q := Vector3(clampf(l.x, -h.x, h.x), clampf(l.y, -h.y, h.y), clampf(l.z, -h.z, h.z))
		best = minf(best, (body.global_transform * q).distance_to(p))
	return best
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	main._start_new_game()
	await get_tree().create_timer(6.0).timeout
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if Interiors.inst.inside != "" and not Interiors.inst.busy:
			Interiors.inst.exit()
		await get_tree().create_timer(1.5).timeout
	var pl = main.player
	pl.max_hp = 1e7; pl.hp = 1e7
	var base := Missions.open_ground(pl.global_position + Vector3(400, 0, 0), 80.0)
	pl.respawn(base)
	await get_tree().create_timer(1.0).timeout
	var b = TailedBeast.new()
	b.setup("jubi")
	get_tree().current_scene.add_child(b)
	var p := base + Vector3(0, 0, -90)
	p.y = Game.ground_height(p.x, p.z)
	b.global_position = p
	b.home = p
	Hud.show_game_hud(false)
	var cam := Camera3D.new()
	cam.far = 4000.0
	get_tree().current_scene.add_child(cam)
	cam.current = true
	await get_tree().create_timer(2.0).timeout
	print("JL boy=%.1f" % b.height)
	var t := 0.0
	var n := 0
	while t < 26.0:
		pl.hp = 1e7
		var c: Vector3 = b.global_position + Vector3.UP * b.height * 0.45
		var a := t * 0.25
		cam.global_position = c + Vector3(sin(a), 0.25, cos(a)) * b.height * 2.2
		cam.look_at(c, Vector3.UP)
		if fmod(t, 2.0) < 0.05:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("../_tmp/jl_%02d.jpg" % n, 0.85)
			print("JL shot %d atk=%s" % [n, b.atk])
			n += 1
		await get_tree().process_frame
		t += get_process_delta_time()
	Game.delete_slot(95); Game.profile = {}
	get_tree().quit()
