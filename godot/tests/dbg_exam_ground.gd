extends Node
## Sınav alanlarında ÇİZİLEN yükseklik ile YÜRÜNEN yükseklik (arazi + çarpışma) kıyası. Tepeden dik kamera, derinlik dokusu -> yükseklik.
## EG_HOSTS=suna,iwa  EG_STEP=ızgara (m)
var main: Node
const TILE := 120.0
const PX := 240


func _wait(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken",
		"hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.33), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	main._start_new_game()
	await _wait(3.0)
	var t0 := Time.get_ticks_msec()
	while Interiors.inst and (Interiors.inst.busy or Interiors.inst.inside == "") and Time.get_ticks_msec() - t0 < 8000:
		await get_tree().process_frame
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	Hud.visible = false
	print("EG dx11=", Game.dx11, " patches=", Game.patches.size(), " native=", Game._nterr != null)
	var vp := SubViewport.new()
	vp.size = Vector2i(PX, PX)
	vp.world_3d = get_viewport().world_3d
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.use_hdr_2d = true
	add_child(vp)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = TILE
	cam.near = 1.0
	cam.far = 1000.0
	cam.rotation = Vector3(-PI / 2, 0, 0)
	vp.add_child(cam)
	cam.current = true
	var q := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = Vector2(2, 2)
	q.mesh = qm
	q.extra_cull_margin = 16000.0
	var sh := Shader.new()
	# yükseklik farkı 0..1000 m -> R,G iki baytlık kod (renk uzayından bağımsız: siyah / beyaz eşik yerine ikili bit düzlemi)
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
	q.layers = 1 << 19
	cam.add_child(q)
	q.position = Vector3(0, 0, -5)
	cam.cull_mask = 0xFFFFF
	var hosts := OS.get_environment("EG_HOSTS").split(",", false)
	if hosts.is_empty():
		hosts = PackedStringArray(["suna", "iwa", "kumo", "kiri", "konoha"])
	var space := get_viewport().world_3d.direct_space_state
	var own := Camera3D.new()   # ana görünümün kamerası: arazi halkaları ve bölge akışı bunu izler
	own.far = 4000.0
	add_child(own)
	for host in hosts:
		ChuninExam.host = host
		var c: Vector3 = ChuninExam.forest_center()
		main.player.respawn(Vector3(c.x + 60, Game.ground_height(c.x + 60, c.z) + 1.0, c.z))
		main.player.process_mode = Node.PROCESS_MODE_DISABLED
		await _wait(6.0)
		print("EG === ", host, " merkez ", c, " bölge ", Game.region_name(c))
		var tot := 0
		var bad_t := 0
		var bad_c := 0
		var worst: Array = []
		for off in [Vector2(0, 0), Vector2(100, 0), Vector2(-100, 0), Vector2(0, 100), Vector2(0, -100), Vector2(250, 0), Vector2(-250, 0), Vector2(0, 250), Vector2(0, -250), Vector2(270, 270), Vector2(-270, 270), Vector2(270, -270), Vector2(-270, -270)]:
			var cx: float = c.x + off.x
			var cz: float = c.z + off.y
			var gy := Game.ground_height(cx, cz)
			main.player.global_position = Vector3(cx, gy + 1.0, cz)
			var mc := get_viewport().get_camera_3d()
			if mc != own:
				print("EG   kamerayı alan: ", mc.get_path() if mc else "yok", " konum ", mc.global_position if mc else Vector3.ZERO)
			own.global_position = Vector3(cx, gy + 4.0, cz)
			own.make_current()
			cam.global_position = Vector3(cx, gy + 300.0, cz)
			await _wait(1.5)
			mc = get_viewport().get_camera_3d()
			var codes := PackedInt32Array()
			codes.resize(PX * PX)
			for b in 15:
				mat.set_shader_parameter("bit", b)
				for f in 3:
					await RenderingServer.frame_post_draw
				var im := vp.get_texture().get_image()
				for y in range(0, PX, 4):
					for x in range(0, PX, 4):
						if im.get_pixel(x, y).r > 0.5:
							codes[y * PX + x] |= 1 << b
			for y in range(0, PX, 4):
				for x in range(0, PX, 4):
					var wx: float = cx + ((x + 0.5) / PX - 0.5) * TILE
					var wz: float = cz + ((y + 0.5) / PX - 0.5) * TILE
					var seen := cam.global_position.y - codes[y * PX + x] / 32.0
					var th := Game.terrain_height(wx, wz)
					var rq := PhysicsRayQueryParameters3D.create(Vector3(wx, gy + 290.0, wz), Vector3(wx, th - 5.0, wz))
					rq.exclude = [main.player.get_rid()]
					var hit := space.intersect_ray(rq)
					var top := th
					if not hit.is_empty():
						top = maxf(th, hit["position"].y)
					tot += 1
					if th - seen > 1.0:
						bad_t += 1
						worst.append([th - seen, "arazi", Vector2(wx, wz)])
					elif top - seen > 1.0:
						bad_c += 1
						worst.append([top - seen, str(hit["collider"].get_path()), hit["position"]])
			print("EG  ", off, " kamera ana=", mc.global_position.distance_to(Vector3(cx, gy, cz)) if mc else -1.0, " arazi görünmez ", bad_t, " çarpışma görünmez ", bad_c, " / ", tot)
		worst.sort_custom(func(a, b): return a[0] > b[0])
		for i in mini(12, worst.size()):
			print("EG   fark ", worst[i])
		main.player.process_mode = Node.PROCESS_MODE_INHERIT
	print("EG BİTTİ")
	get_tree().quit()
