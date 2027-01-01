extends Node
## Etek arkası: yandan / arkadan ayakta + koşarken (model ve kamera birlikte ilerler). KIMLER: set_g listesi, CIKTI: klasör
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	var out := OS.get_environment("CIKTI")
	DirAccess.make_dir_recursive_absolute(out)
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "top": Color(0.32, 0.36, 0.42), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	Hud.show_game_hud(false)
	main.player.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	await _w(2.0)
	Hud.close_dialog()
	Hud.visible = false
	main.player.input_locked = 999.0
	main.world.env.time_of_day = 0.5
	Cheats.weather = "clear"
	var cc := Camera3D.new()
	main.add_child(cc)
	cc.current = true
	var en := Environment.new()
	en.background_mode = Environment.BG_COLOR
	en.background_color = Color(0.835, 0.855, 0.865)
	en.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	en.ambient_light_color = Color(0.8, 0.82, 0.86)
	en.ambient_light_energy = 0.9
	cc.environment = en
	cc.projection = Camera3D.PROJECTION_ORTHOGONAL
	cc.size = 2.0
	var yer := Game.TEST_BAHCE + Vector3(30, 1500, 0)
	for ad in OS.get_environment("KIMLER").split(","):
		var g := ad.right(1)
		var sid := ad.left(ad.length() - 2)
		var lk := {"gender": g, "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "eye": Color(0.2, 0.2, 0.2), "skin": Color(0.96, 0.8, 0.66)}
		lk.merge(CharacterModel.default_look(), false)
		Gear.preview_set_look(lk, sid)
		var M := []
		for k in 4:
			var m = CharacterModel.new()
			main.add_child(m)
			m.global_position = yer + Vector3((k - 1.5) * 1.05, 0, 0)
			m.setup(lk)
			m.rotation.y = [PI * 0.5, 0.35, PI * 0.5, 0.35][k]   # yan, arka, koşu yan, koşu arka
			M.append(m)
		cc.global_position = yer + Vector3(0, 0.95, 5.0)
		cc.rotation = Vector3.ZERO
		await _w(0.3)
		for k in 4:
			M[k].play("idle" if k < 2 else "run", 0.0, 1.0, true)
		await _w(1.2)
		for s in 8:
			await _w(0.07)
			await RenderingServer.frame_post_draw
			var im: Image = get_viewport().get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			var w := im.get_width()
			var h := im.get_height()
			var gen := mini(w, int(h / 2.0 * 4.3))
			im = im.get_region(Rect2i((w - gen) / 2, 0, gen, h))
			im.resize(gen / 3, h / 3, Image.INTERPOLATE_LANCZOS)
			im.save_jpg("%s/%s_%d.jpg" % [out, ad, s], 0.9)
		for m in M:
			m.queue_free()
	print("YAN BITTI")
	get_tree().quit()
