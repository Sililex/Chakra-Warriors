extends Node
## Yol haberi işareti (minik harita + uzak işaret) ve hedefsiz taijutsu hareketleri. Bahçede.
var main: Node
var pl
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/gorev/ht_%s.jpg" % ad), 0.88)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(85.0, true, false, true).timeout.connect(func(): print("DN sure doldu"); get_tree().quit())
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "hair": Color(0.3, 0.3, 0.36), "eye": Color(0.2,0.2,0.2), "skin": Color(0.9,0.75,0.62), "top": Color(0.4, 0.4, 0.5), "pants": Color(0.2,0.2,0.25)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "": await Interiors.inst.exit()
	pl = Game.player
	Game.profile["level"] = 90
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 1, 0))
	await _w(1.5)
	var c: Vector3 = pl.global_position + -pl.face_dir() * 340.0 + pl.face_dir().cross(Vector3.UP) * 60.0
	Encounters.cur = {"kind": "test", "nodes": [], "t": 0.0, "center": c}
	Encounters._marker(c, "?", Color(0.7, 0.9, 1))
	await _w(0.8)
	print("SO haber ", Encounters.haber_yeri(), " yazi ", Encounters.cur["label"].text.replace("\n", " "))
	await _foto("haber_uzak")
	Encounters.cur["center"] = pl.global_position - pl.face_dir() * 20.0
	await _w(0.5)
	await _foto("haber_yakin")
	Encounters.finish(0.1)
	await _w(0.3)
	print("SO bitince ", Encounters.haber_yeri())
	var cam := Camera3D.new()
	main.add_child(cam)
	for id in ["tsuchigumo_hassoku_ken"]:
		pl.respawn(Game.TEST_BAHCE + Vector3(0, 1, 0))
		await _w(0.8)
		var y: Vector3 = pl.face_dir().cross(Vector3.UP)
		cam.global_position = pl.global_position + y * 5.5 + Vector3.UP * 1.8 + pl.face_dir() * 1.5
		cam.look_at(pl.global_position + Vector3.UP * 1.4 + pl.face_dir() * 1.5)
		cam.make_current()
		Jutsu.execute(pl, id, null)
		var im := Image.create(320 * 8, 360, false, Image.FORMAT_RGB8)
		var enh := 0.0
		var y0: float = pl.global_position.y
		for k in 8:
			await RenderingServer.frame_post_draw
			var g := get_viewport().get_texture().get_image()
			g.convert(Image.FORMAT_RGB8)
			g.resize(640, 360)
			im.blit_rect(g, Rect2i(160, 0, 320, 360), Vector2i(320 * k, 0))
			enh = maxf(enh, pl.global_position.y - y0)
			await _w(0.09)
		im.save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/gorev/ht_%s.jpg" % id), 0.88)
		print("SO %s yukseklik %.1f" % [id, enh])
	print("DN bitti")
	get_tree().quit()
