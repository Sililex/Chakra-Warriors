extends Node
## Parlaklık ayarı zihin dünyasında da geçerli mi: girişte, oyun sürerken ve çıkıştan sonra
var main: Node
var bad := 0


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func ok(c: bool, t: String) -> void:
	bad += 0 if c else 1
	print(("GECTI " if c else "KALDI ") + t)


func _lum(nm: String) -> float:
	await _w(0.4)
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.save_png("../_tmp/bright/mind_%s.png" % nm)
	im.convert(Image.FORMAT_RGB8)
	im.resize(64, 36, Image.INTERPOLATE_LANCZOS)
	var s := 0.0
	for y in 36:
		for x in 64:
			s += im.get_pixel(x, y).get_luminance()
	print("PARLAK zihin %s %.3f" % [nm, s / 2304.0])
	return s / 2304.0


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.9, 0.45, 0.12), "bottom": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "village": "konoha", "age": "adult"}
	main._start_new_game()
	await _w(4.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	var old = Game.settings["brightness"]
	Game.settings["brightness"] = 1.5
	Game.profile["jinchuriki"] = "kurama"
	TailedBeasts.enter_mindscape()
	await _w(2.5)
	var e = main.player.cam.environment
	ok(e != null and is_equal_approx(e.tonemap_exposure, 1.5), "girişte ayar uygulanıyor")
	var hi: float = await _lum("150")
	Game.settings["brightness"] = 1.0
	Game.world.env.refresh_look()
	ok(e != null and is_equal_approx(e.tonemap_exposure, 1.0), "oyun içinde değişince uygulanıyor")
	var lo: float = await _lum("100")
	ok(hi > lo * 1.1, "görüntü gerçekten aydınlanıyor")
	TailedBeasts.exit_mindscape()
	await _w(2.0)
	ok(main.player.cam.environment == null, "çıkışta dünya görünümüne dönüyor")
	Game.settings["brightness"] = old
	print("ZIHIN PARLAKLIK: %s" % ("TEMIZ" if bad == 0 else "%d HATA" % bad))
	Game.delete_slot(96)
	Game.profile = {}
	get_tree().quit()
