extends Node
var main: Node
var cam: Camera3D
var svp: SubViewport
func _shot(nm: String) -> void:
	await RenderingServer.frame_post_draw
	svp.get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/uclu/%s_%s.png" % [OS.get_environment("CID"), nm])
func _ready() -> void:
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/uclu")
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
	pl.respawn(base + Vector3(70, 0, 40))
	await get_tree().create_timer(2.0).timeout
	var t0 := Time.get_ticks_msec()
	var b = TailedBeast.new()
	b.setup(OS.get_environment("CID"))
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
	cam.fov = 62.0
	main.world.env.time_of_day = 0.42
	svp.add_child(cam)
	cam.current = true
	var rig = b.rig
	var aabb := AABB()
	for mi in rig.find_children("*", "MeshInstance3D", true, false):
		if mi.visible and not String(mi.get_parent().name).begins_with("weak"):
			var ab: AABB = mi.global_transform * mi.get_aabb()
			aabb = ab if aabb.size == Vector3.ZERO else aabb.merge(ab)
	print("SO aabb pos=%s size=%s zemin=%.1f yukseklik=%.1f" % [aabb.position, aabb.size, p.y, rig.height_m])
	var rq := PhysicsRayQueryParameters3D.create(p + Vector3(60, 90, 30), p + Vector3(60, -90, 30))
	var rh: Dictionary = pl.get_world_3d().direct_space_state.intersect_ray(rq)
	print("SO isin zemin=%s" % [rh.get("position", "yok")])
	var views := {"on": Vector3(0, 30, -120), "yan": Vector3(120, 30, 0), "arka": Vector3(-60, 40, 110), "uc4": Vector3(-90, 35, -90)}
	for vn in views:
		cam.global_position = p + views[vn] * float(OS.get_environment("UZ")) + Vector3.UP * 12
		cam.look_at(p + Vector3(0, 52, 0))
		await get_tree().create_timer(0.5).timeout
		await _shot("v_" + vn)
	cam.global_position = p + Vector3(95, 60, -125) * float(OS.get_environment("UZ")) * 0.8
	cam.look_at(p + Vector3(0, 52, 0))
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
	rig.set_process(false)
	cam.global_position = p + Vector3(105, 62, -130) * float(OS.get_environment("UZ")) * 0.8
	cam.look_at(p + Vector3(0, 52, 0))
	svp.size = Vector2i(480, 360)
	for a in rig.bl_ap.get_animation_list():
		rig.bl_ap.play(a)
		var L: float = rig.bl_ap.get_animation(a).length
		for k in 4:
			rig.bl_ap.seek(L * (0.12 + 0.25 * k), true)
			await get_tree().process_frame
			await _shot("k_%s_%d" % [a, k])
	rig.bl_ap.play("idle")
	rig.bl_ap.seek(0.5, true)
	svp.size = Vector2i(1280, 720)
	for mi in rig.find_children("*lava_armor*", "MeshInstance3D", true, false):
		mi.visible = true
		mi.set_blend_shape_value(0, 1.0)
	await _shot("zirh")
	print("SO agiz=%s tepe=%s" % [b.to_local(rig.mouth.global_position), b.to_local(rig.get_meta("head_top").global_position)])
	print("SO BITTI")
	get_tree().quit()
