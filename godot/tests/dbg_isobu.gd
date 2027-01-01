extends Node
var main: Node
var cam: Camera3D
var svp: SubViewport
func _shot(nm: String) -> void:
	await RenderingServer.frame_post_draw
	svp.get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/isobu/%s.png" % nm)
func _ready() -> void:
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/isobu")
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	main._start_new_game()
	await get_tree().create_timer(8.0).timeout
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if Interiors.inst.inside != "" and not Interiors.inst.busy:
			Interiors.inst.exit()
		await get_tree().create_timer(1.5).timeout
	var pl = main.player
	pl.max_hp = 1e7; pl.hp = 1e7
	var base := Game.TEST_BAHCE
	pl.respawn(base + Vector3(0, 0, 160))
	await get_tree().create_timer(2.0).timeout
	var t0 := Time.get_ticks_msec()
	var b = TailedBeast.new()
	b.setup("isobu")
	get_tree().current_scene.add_child(b)
	print("SO kurulum %d ms bl=%s" % [Time.get_ticks_msec() - t0, b.rig.bl_ap != null])
	var p := base
	p.y = Game.ground_height(p.x, p.z)
	b.global_position = p
	b.rotation.y = 0.0
	b.set_process(false)
	b.set_physics_process(false)
	svp = SubViewport.new()
	svp.size = Vector2i(1280, 720)
	svp.world_3d = get_viewport().world_3d
	svp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(svp)
	cam = Camera3D.new()
	cam.far = 4000.0
	svp.add_child(cam)
	cam.current = true
	var rig = b.rig
	var aabb := AABB()
	for mi in rig.find_children("*", "MeshInstance3D", true, false):
		if mi.visible and not String(mi.get_parent().name).begins_with("weak"):
			var ab: AABB = mi.global_transform * mi.get_aabb()
			aabb = ab if aabb.size == Vector3.ZERO else aabb.merge(ab)
	print("SO aabb pos=%s size=%s zemin=%.1f yukseklik=%.1f" % [aabb.position, aabb.size, p.y, rig.height_m])
	var views := {"on": Vector3(0, 30, -120), "yan": Vector3(120, 30, 0), "arka": Vector3(-60, 40, 110), "uc4": Vector3(-90, 35, -90)}
	for vn in views:
		cam.global_position = p + views[vn] * 3.4
		cam.look_at(p + Vector3(0, 42, 0))
		await get_tree().create_timer(0.5).timeout
		await _shot("v_" + vn)
	cam.global_position = p + Vector3(210, 110, -330)
	cam.look_at(p + Vector3(0, 42, 0))
	# yürüme: kök kayması ölçümü
	rig.move_speed = 0.6
	var hx := []
	for i in 40:
		await get_tree().create_timer(0.1).timeout
		var l: Vector3 = b.global_transform.affine_inverse() * rig.hips.global_position
		hx.append(l)
		if i == 20:
			print("SO yuruyus anim=%s hiz=%.2f" % [rig.bl_ap.current_animation, rig.bl_ap.speed_scale])
			await _shot("a_walk")
	var mnz := 1e9; var mxz := -1e9
	for l in hx:
		mnz = minf(mnz, l.z); mxz = maxf(mxz, l.z)
	print("SO yuruyus kalca z aralik %.2f..%.2f (kayma yoksa dar)" % [mnz, mxz])
	rig.move_speed = 0.0
	print("SO anims ", rig.bl_ap.get_animation_list())
	for a in ["sk_shell_roll", "sk_chodan_koro", "summon"]:
		if not rig.bl_ap.has_animation(a): print("SO yok ", a); continue
		rig.set_process(false)
		rig.bl_ap.play(a)
		var L: float = rig.bl_ap.get_animation(a).length
		for k in 3:
			rig.bl_ap.seek(L * (0.25 + 0.25 * k), true)
			await get_tree().create_timer(0.15).timeout
			await _shot("s_%s_%d" % [a, k])
		rig.set_process(true)
	for a in ["roar", "tail", "bijudama"]:
		rig.play_action(a, 2.0)
		await get_tree().create_timer(1.0).timeout
		print("SO %s anim=%s" % [a, rig.bl_ap.current_animation])
		await _shot("a_" + a)
		await get_tree().create_timer(1.2).timeout
	print("SO BITTI")
	get_tree().quit()
