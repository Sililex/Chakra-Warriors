extends Node
## 2026-12-22 oyuncu geri bildirimi: kuyruklu canavar modelleri (Kurama, Matatabi, Kokuō, Saiken) oyun içi denetim görüntüleri.
## IDS=kurama,kokuo ... ; her canavar açık arazide durur (bekleme duruşu, sonra dondurulur), birkaç açıdan çekilir -> _tmp/bj1222/oyun/<id>_<aci>.png
var main: Node
var cam: Camera3D
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _process(_dt: float) -> void:
	if cam and is_instance_valid(cam) and not cam.current:
		cam.current = true
func _shot(n: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../_tmp/bj1222/oyun/%s.png" % n))
func _look(from: Vector3, to: Vector3, fov := 50.0) -> void:
	cam.global_position = from
	cam.fov = fov
	cam.look_at(to, Vector3.UP)
	await _w(0.15)
func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/bj1222/oyun"))
	await get_tree().process_frame
	main.creator_state = {"slot": 97, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.9, 0.4, 0.1), "bottom": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "village": "konoha", "age": "adult"}
	main._start_new_game()
	await _w(6.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.world.env.time_of_day = 0.45
	var pl = main.player
	var v = Game.village("suna")
	pl.respawn(Game.from_map(Vector2(float(v["x"]) + float(v["r"]) + 700.0, float(v["y"]))) + Vector3(0, 1, 0))
	await _w(5.0)
	pl.max_hp = 1e9; pl.hp = 1e9
	var at: Vector3 = pl.global_position
	pl.global_position = at + Vector3(-300, 0, 0)
	cam = Camera3D.new()
	cam.far = 4000.0
	get_tree().current_scene.add_child(cam)
	var ids := OS.get_environment("IDS").split(",") if OS.get_environment("IDS") != "" else PackedStringArray(["kurama", "matatabi", "kokuo", "saiken"])
	for id in ids:
		var b = TailedBeast.new()
		b.setup(id)
		get_tree().current_scene.add_child(b)
		b.global_position = at
		b.home = at
		b.make_ally(pl, 600.0)
		await _w(2.5)
		b.global_position = at
		b.rotation = Vector3.ZERO
		await _w(1.0)
		b.process_mode = Node.PROCESS_MODE_DISABLED
		await _w(0.3)
		var h: float = float(b.height)
		var fw: Vector3 = -b.global_transform.basis.z.normalized()
		var rt: Vector3 = b.global_transform.basis.x.normalized()
		var c: Vector3 = b.global_position + Vector3(0, h * 0.45, 0)
		var hd: Vector3 = b.rig.head.global_position if b.rig.head else c + fw * h * 0.4
		print("BJ %s boy %.1f bas %s" % [id, h, str(hd - b.global_position)])
		await _look(c + fw * h * 2.2 + Vector3(0, h * 0.25, 0), c, 50.0); await _shot("%s_on" % id)
		await _look(c + (fw + rt).normalized() * h * 2.2 + Vector3(0, h * 0.35, 0), c, 50.0); await _shot("%s_34" % id)
		await _look(c + rt * h * 2.4 + Vector3(0, h * 0.1, 0), c, 50.0); await _shot("%s_yan" % id)
		await _look(c - fw * h * 2.2 + Vector3(0, h * 0.55, 0), c, 50.0); await _shot("%s_arka" % id)
		await _look(c + (rt - fw).normalized() * h * 2.0 + Vector3(0, h * 0.3, 0), c, 50.0); await _shot("%s_arka34" % id)
		var fc := hd + fw * h * 0.08
		await _look(fc + fw * h * 0.75 + Vector3(0, h * 0.05, 0), fc, 40.0); await _shot("%s_yuz" % id)
		await _look(fc + (fw * 0.75 + rt * 0.6).normalized() * h * 0.75 + Vector3(0, h * 0.06, 0), fc, 40.0); await _shot("%s_yuz34" % id)
		await _look(fc + rt * h * 0.8, fc, 40.0); await _shot("%s_yuzyan" % id)
		b.queue_free()
		await _w(0.5)
	get_tree().quit()
