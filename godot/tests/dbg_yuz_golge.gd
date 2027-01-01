extends Node
## Yüz gölgesi (liste 61): gerçek güneş altında yüzler, ışık çevrelerinde dönerken. TEST_ALANI=1 ETK=once|sonra SAAT=0.36,0.5
## Satır = karakter, sütun = karakterin güneşe göre dönüşü (kamera hep yüzün önünde, hafif yandan). _tmp/yuzgolge/<ETK>_<saat>.jpg
const N := 9
const P := 250
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "": await Interiors.inst.exit()
	var pl = Game.player
	Cheats.weather = "açık"
	var yer: Vector3 = pl.global_position + Vector3(0, 0, 0)
	var kisi := [
		{"gender": "m", "age": "adult", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.12)},
		{"gender": "f", "age": "adult", "hair_style": "uzun", "hair": Color(0.75, 0.6, 0.3)},
		{"gender": "m", "age": "child", "hair_style": "diken", "hair": Color(0.85, 0.7, 0.25)},
		{"gender": "f", "age": "child", "hair_style": "uzun", "hair": Color(0.25, 0.2, 0.35)},
		{"gender": "m", "age": "adult", "hair_style": "kel", "hair": Color(0.3, 0.2, 0.15)}]
	pl.visible = false
	pl.process_mode = Node.PROCESS_MODE_DISABLED
	Hud.visible = false
	var kam := Camera3D.new()
	main.add_child(kam)
	kam.fov = 17.0
	kam.near = 0.05
	var ms := []
	for k in kisi.size():
		var m = CharacterModel.new()
		main.add_child(m)
		var lk: Dictionary = (pl.model.look as Dictionary).duplicate(true)
		lk.merge(kisi[k], true)
		m.setup(lk)
		m.play("idle")
		m.global_position = yer + Vector3(k * 3.0, 0.0, 0.0)
		ms.append(m)
	await _w(2.0)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://").path_join("../_tmp/yuzgolge"))
	for s in OS.get_environment("SAAT").split(","):
		var W := Image.create(P * N, P * ms.size(), false, Image.FORMAT_RGB8)
		Game.world.env.time_of_day = float(s)
		await _w(0.6)
		var gun: Vector3 = Game.world.env.sun.global_transform.basis.z   # güneşe doğru
		var ga := atan2(gun.x, gun.z)
		for k in ms.size():
			var m = ms[k]
			for i in N:
				Game.world.env.time_of_day = float(s)
				var a: float = ga + PI + (i - (N - 1) / 2.0) * TAU / N   # model -Z'ye bakar: ortadaki sütunda yüz güneşe dönük
				m.rotation.y = a
				var b := Basis(Vector3.UP, a)
				var goz: Vector3 = m.global_transform * m.eye_center_model if "eye_center_model" in m else m.global_position + Vector3(0, 1.55, 0)
				goz = m.global_position + Vector3(0, goz.y - m.global_position.y - 0.012, 0)
				kam.global_position = goz + b * Vector3(0.38, 0.03, -1.15)
				kam.look_at(goz)
				kam.make_current()
				for q in 3: await get_tree().process_frame
				await RenderingServer.frame_post_draw
				var im := get_viewport().get_texture().get_image()
				var h := im.get_height()
				im = im.get_region(Rect2i((im.get_width() - h) / 2, 0, h, h))
				im.resize(P, P, Image.INTERPOLATE_LANCZOS)
				im.convert(Image.FORMAT_RGB8)
				W.blit_rect(im, Rect2i(0, 0, P, P), Vector2i(P * i, P * k))
		W.save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/yuzgolge/%s_%s.jpg" % [OS.get_environment("ETK"), s]), 0.92)
		print("YG %s güneş yüksekliği %.0f derece" % [s, rad_to_deg(asin(clampf(gun.y, -1, 1)))])
	print("YG BITTI")
	get_tree().quit()
