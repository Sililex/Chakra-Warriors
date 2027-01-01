extends Node
## DirectX 11 (uyumluluk çizicisi) ile Vulkan'ı aynı kameralardan karşılaştırır. OUT=klasör, SEC=yalnız bu adlar (virgülle).
## Çıktı: "DX11 ..." satırları + OUT/<ad>.jpg
var main: Node
var cam: Camera3D
var out := ""
var sec: PackedStringArray


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _snap(nm: String) -> void:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1280, int(1280.0 * im.get_height() / im.get_width()), Image.INTERPOLATE_LANCZOS)
	im.save_jpg(out.path_join(nm + ".jpg"), 0.9)
	print("DX11 görüntü %s" % nm)


func _want(nm: String) -> bool:
	return sec.is_empty() or nm in sec


func _village(vid: String) -> void:
	var v = Game.village(vid)
	var c := Game.from_map(Vector2(v["x"], v["y"]))
	main.player.respawn(Vector3(c.x, Game.terrain_height(c.x, c.z) + 1.0, c.z))
	main.player.visible = false
	await _w(6.0)
	var r := minf(float(v["r"]), 420.0)
	cam.global_position = Vector3(c.x + r * 0.55, Game.terrain_height(c.x + r * 0.55, c.z + r * 0.55) + 45.0, c.z + r * 0.55)
	cam.look_at(Vector3(c.x, Game.terrain_height(c.x, c.z) + 8.0, c.z), Vector3.UP)
	cam.current = true
	await _w(1.5)


func _ready() -> void:
	out = OS.get_environment("OUT")
	sec = OS.get_environment("SEC").split(",", false)
	DirAccess.make_dir_recursive_absolute(out)
	await get_tree().process_frame
	print("DX11 sürücü=%s yöntem=%s kart=%s api=%s" % [RenderingServer.get_current_rendering_driver_name(), RenderingServer.get_current_rendering_method(),
		RenderingServer.get_video_adapter_name(), RenderingServer.get_video_adapter_api_version()])
	if _want("menu"):
		await _w(6.0)
		await _snap("menu")
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.4, 0.9)}
	await main._start_new_game()
	await _w(3.0)
	Hud.close_dialog()
	if _want("ev"):
		await _w(2.0)
		await _snap("ev")
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _w(3.0)
	WorldDay.auto = false
	var env = main.world.env
	env.time_of_day = 0.42
	if _want("hud"):
		await _w(3.0)
		await _snap("hud")
	Hud.show_game_hud(false)
	cam = Camera3D.new()
	cam.fov = 60.0
	cam.far = 6000.0
	main.add_child(cam)
	for vid in ["konoha", "suna", "kiri", "ame"]:
		if _want(vid):
			await _village(vid)
			await _snap(vid)
	if _want("gece") or _want("aksam"):
		await _village("konoha")
		env.time_of_day = 0.74
		await _w(2.0)
		await _snap("aksam")
		env.time_of_day = 0.95
		await _w(2.0)
		await _snap("gece")
		env.time_of_day = 0.42
	if _want("karakter"):
		main.player.visible = true
		var pl = main.player
		var v = Game.village("konoha")
		var q := Game.from_map(Vector2(float(v["x"]) + float(v["r"]) + 300.0, float(v["y"])))
		q.y = Game.ground_height(q.x, q.z) + 1.0
		pl.respawn(q)
		await _w(4.0)
		var fw: Vector3 = -pl.global_transform.basis.z
		cam.global_position = pl.global_position + fw * 2.6 + Vector3(0.5, 1.5, 0)
		cam.look_at(pl.global_position + Vector3.UP, Vector3.UP)
		cam.current = true
		await _w(0.6)
		await _snap("karakter")
	print("DX11 FPS %d | bellek %d MB | çizim %d" % [Engine.get_frames_per_second(), int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)) / 1048576,
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
	print("DX11 BİTTİ")
	get_tree().quit()
