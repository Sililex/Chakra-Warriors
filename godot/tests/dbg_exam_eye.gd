extends "res://tests/dbg_exam_ground.gd"
## Oyuncu gözünden: her pikselde ÇARPIŞMA / arazi uzaklığı ile ÇİZİLEN uzaklık. Çarpışma daha yakınsa orada görünmez engel var.
## EG_HOSTS=suna,iwa  EG_Q=0 düşük ayar (görüş 0.4)  görüntüler: _tmp/eg_eye/
const EPX := 160
const MAXD := 90.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken",
		"hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.33), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	if OS.get_environment("EG_Q") != "":
		Game.settings["quality"] = int(OS.get_environment("EG_Q"))
		Game.settings["view"] = 0.4
	main._start_new_game()
	await _wait(3.0)
	var t0 := Time.get_ticks_msec()
	while Interiors.inst and (Interiors.inst.busy or Interiors.inst.inside == "") and Time.get_ticks_msec() - t0 < 25000:
		await get_tree().process_frame
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	Hud.visible = false
	print("EG dx11=", Game.dx11, " görüş=", Game.settings["view"], " kalite=", Game.settings["quality"])
	var vp := SubViewport.new()
	vp.size = Vector2i(EPX, EPX)
	vp.world_3d = get_viewport().world_3d
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.use_hdr_2d = true
	add_child(vp)
	var cam := Camera3D.new()
	cam.fov = 80.0
	cam.near = 0.2
	cam.far = 1000.0
	vp.add_child(cam)
	cam.current = true
	var q := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = Vector2(2, 2)
	q.mesh = qm
	q.extra_cull_margin = 16000.0
	var sh := Shader.new()
	sh.code = """shader_type spatial;
render_mode unshaded, fog_disabled, depth_test_disabled, depth_draw_never, cull_disabled;
uniform sampler2D dt : hint_depth_texture, filter_nearest;
uniform int bit = 0;
void vertex() { POSITION = vec4(VERTEX.xy, 1.0, 1.0); }
void fragment() {
	float d = texture(dt, SCREEN_UV).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec3 ndc = vec3(SCREEN_UV * 2.0 - 1.0, d * 2.0 - 1.0);
#else
	vec3 ndc = vec3(SCREEN_UV * 2.0 - 1.0, d);
#endif
	vec4 v = INV_PROJECTION_MATRIX * vec4(ndc, 1.0);
	int code = int(clamp(-v.z / v.w, 0.0, 1023.0) * 32.0);
	ALBEDO = vec3(((code >> bit) & 1) == 1 ? 1.0 : 0.0);
}"""
	var mat := ShaderMaterial.new()
	mat.shader = sh
	mat.render_priority = 127
	q.material_override = mat
	cam.add_child(q)
	q.position = Vector3(0, 0, -5)
	q.layers = 1 << 19
	var own := Camera3D.new()
	own.far = 4000.0
	own.fov = 80.0
	add_child(own)
	own.cull_mask &= ~(1 << 19)
	var dir := "../_tmp/eg_eye"
	DirAccess.make_dir_recursive_absolute(dir)
	var space := get_viewport().world_3d.direct_space_state
	var hosts := OS.get_environment("EG_HOSTS").split(",", false)
	if hosts.is_empty():
		hosts = PackedStringArray(["suna", "iwa"])
	var tag := ("dx" if Game.dx11 else "vk") + str(Game.settings["quality"])
	for host in hosts:
		ChuninExam.host = host
		var c: Vector3 = ChuninExam.forest_center()
		Game.player.visible = false
		main.player.process_mode = Node.PROCESS_MODE_DISABLED
		var by := {}
		var pts := [Vector2(0, 40)]
		for k in 8:
			pts.append(Vector2.from_angle(TAU * k / 8.0) * (150.0 if k % 2 == 0 else 330.0))
		for f in JSON.parse_string(FileAccess.get_file_as_string("res://data/world/features.json")):
			if f["t"] in ["pillar", "spire", "mesa"]:
				var d := Vector2(float(f["x"]) - c.x, -float(f["y"]) - c.z)
				if d.length() < 450.0:
					pts.append(d + Vector2(0, float(f["r"]) + 25.0))
		for pi in pts.size():
			var x: float = c.x + pts[pi].x
			var z: float = c.z + pts[pi].y
			var eye := Vector3(x, Game.ground_height(x, z) + 2.5, z)
			main.player.global_position = eye
			own.global_position = eye
			own.make_current()
			await _wait(7.0 if pi == 0 else 2.0)
			var ic := 0
			for dd in [Vector3.UP, Vector3.RIGHT, Vector3.LEFT, Vector3.FORWARD, Vector3.BACK]:
				if not space.intersect_ray(PhysicsRayQueryParameters3D.create(eye, eye + dd * 400.0, 1)).is_empty():
					ic += 1
			print("EG %s nokta %d merkeze %.0f m, göz %s, çevrili yön %d/5" % [host, pi, pts[pi].length(), eye, ic])
			for yi in 4:
				var rot := Vector3(0.0, yi * PI * 0.5, 0)
				cam.global_position = eye
				cam.rotation = rot
				own.rotation = rot
				await _wait(0.3)
				var codes := PackedInt32Array()
				codes.resize(EPX * EPX)
				for b in 15:
					mat.set_shader_parameter("bit", b)
					for f in 3:
						await RenderingServer.frame_post_draw
					var im := vp.get_texture().get_image()
					for y in range(0, EPX, 4):
						for xx in range(0, EPX, 4):
							if im.get_pixel(xx, y).r > 0.5:
								codes[y * EPX + xx] |= 1 << b
				var bad := 0
				for y in range(0, EPX, 4):
					for xx in range(0, EPX, 4):
						var sp := Vector2(xx + 0.5, y + 0.5)
						var dr := cam.project_ray_normal(sp)
						var fw := -cam.global_basis.z
						var rq := PhysicsRayQueryParameters3D.create(eye, eye + dr * MAXD)
						rq.exclude = [main.player.get_rid()]
						rq.collision_mask = 1
						var hit := space.intersect_ray(rq)
						if hit.is_empty() or hit["position"].distance_to(eye) < 0.4:
							continue
						var pd: float = (hit["position"] - eye).dot(fw)
						if codes[y * EPX + xx] / 32.0 - pd > 1.5:
							bad += 1
							var path := str(hit["collider"].get_path())
							var e: Array = by.get(path, [0, 1e9, Vector3.ZERO])
							e[0] += 1
							if pd < e[1]:
								e[1] = pd
								e[2] = hit["position"]
							by[path] = e
				if bad > 15 or pi >= 9:
					var shot := (get_tree().root.get_texture() as Texture2D).get_image()
					shot.save_jpg("%s/%s_%s_%d_%d.jpg" % [dir, tag, host, pi, yi], 0.85)
				if bad > 0:
					print("EG %s nokta %d yön %d görünmez %d / 1600" % [host, pi, yi, bad])
		var ks := by.keys()
		ks.sort_custom(func(a, b): return by[a][0] > by[b][0])
		for k in ks.slice(0, 15):
			print("EG   %s gövde %s: %s" % [host, k, by[k]])
		print("EG === ", host, " bitti, görünmez gövde ", ks.size())
	print("EG BİTTİ")
	get_tree().quit()
