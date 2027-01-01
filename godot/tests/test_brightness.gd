extends Node
## Parlaklık / gece aydınlığı ayarları: köy sokağı + orman, gece ve gündüz, ortalama parlaklık ve kare (_tmp/bright/<TAG>_*.png);
## ayar menüsünde duraklatılmışken kaydırıcı anında etki ediyor mu, kaydetmeden çıkınca geri dönüyor mu.
var main: Node
var fails := 0
var dir := ""
var tag := ""


func ok(cond: bool, what: String) -> void:
	if not cond:
		fails += 1
	print("%s %s" % ["GECTI" if cond else "KALDI", what])


func _w(t: float) -> void:
	await get_tree().create_timer(t, true).timeout


func shot(nm: String) -> float:
	await _w(0.6)
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1280, 690, Image.INTERPOLATE_BILINEAR)
	im.save_png(dir.path_join(tag + nm + ".png"))
	var s := 0.0
	var n := 0
	var dark := 0
	for y in range(170, 690, 6):   # gök hariç alt bölüm
		for x in range(0, 1280, 6):
			var l := im.get_pixel(x, y).get_luminance()
			s += l
			dark += int(l < 0.06)
			n += 1
	print("PARLAK %-22s ort %.3f koyu %%%.0f" % [nm, s / n, dark * 100.0 / n])
	return s / n


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	dir = ProjectSettings.globalize_path("res://../_tmp/bright")
	tag = OS.get_environment("TAG")
	DirAccess.make_dir_recursive_absolute(dir)
	await get_tree().process_frame
	var s = Game.settings
	var orig = s.duplicate(true)
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	await main._start_new_game()
	await _w(1.5)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		Game.world.env.time_of_day = 0.0
		WorldDay.auto = false
		for nl in [0.5, 1.0, 2.0]:
			s["night_light"] = nl
			await shot("ev_%03d" % int(nl * 100))
		Interiors.inst.exit()
		await _w(3.0)
	Hud.show_game_hud(false)
	WorldDay.auto = false
	var e = Game.world.env
	e.region_weather = "açık"
	e.weather_t = 9999.0
	e.overcast = 0.0
	s["dark_night"] = false
	s["brightness"] = 1.0
	var pl = main.player
	var v = Game.village("konoha")
	for place in ["koy", "orman"]:
		if place == "orman":
			pl.respawn(Game.from_map(Vector2(v["x"] + float(v["r"]) + 300.0, v["y"])))
			await _w(4.0)
		var r := {}
		for c in [["gece_050", 0.0, 0.5, 1.0], ["gece_100", 0.0, 1.0, 1.0], ["gece_200", 0.0, 2.0, 1.0], ["gece_100_p150", 0.0, 1.0, 1.5], ["aksam_100", 0.78, 1.0, 1.0], ["gunduz_050", 0.5, 0.5, 1.0], ["gunduz_100", 0.5, 1.0, 1.0], ["gunduz_p150", 0.5, 1.0, 1.5], ["gunduz_p050", 0.5, 1.0, 0.5]]:
			e.time_of_day = c[1]
			s["night_light"] = c[2]
			s["brightness"] = c[3]
			r[c[0]] = await shot(place + "_" + c[0])
		ok(r["gece_100"] > r["gece_050"] * 1.15 and r["gece_200"] > r["gece_100"] * 1.15, place + ": gece aydınlığı geceyi açıyor")
		ok(r["gece_100"] < r["gunduz_100"] * 0.75, place + ": gece hâlâ gece")
		ok(absf(r["gunduz_100"] - r["gunduz_050"]) < 0.012, place + ": gündüz değişmiyor")
		ok(r["gunduz_p150"] > r["gunduz_100"] * 1.1 and r["gunduz_p050"] < r["gunduz_100"] * 0.9 and r["gece_100_p150"] > r["gece_100"] * 1.1, place + ": parlaklık her saatte etkili")
		s["dark_night"] = true
		e.time_of_day = 0.0
		s["brightness"] = 1.0
		s["night_light"] = 2.0
		await _w(4.0)   # fenerler gündüzden geceye yavaş yanar: yanmaları bitmeden çekilen kare ayarın etkisi sanılıyordu
		var z = await shot(place + "_zifiri_200")
		s["night_light"] = 0.5
		var z2 = await shot(place + "_zifiri_050")
		ok(absf(z - z2) < 0.006, place + ": Zifiri gece etkilenmiyor")
		s["dark_night"] = false
	# yağmurlu gece
	s["brightness"] = 1.0
	e.time_of_day = 0.0
	e.region_weather = "yağmur"
	e.overcast = 0.85
	for nl in [0.5, 1.0, 2.0]:
		s["night_light"] = nl
		await shot("yagmur_%03d" % int(nl * 100))
	e.region_weather = "açık"
	e.overcast = 0.0
	# menü: duraklatılmışken canlı önizleme + geri alma
	s["night_light"] = 1.0
	s["brightness"] = 1.0
	await _w(0.3)
	main.mode = "game"
	main._pause()
	Menus.pause(main)
	await _w(0.3)
	Menus.settings(func(): Menus.pause(main))
	await _w(0.2)
	Menus._set_tab = "graphics"
	Menus.settings(func(): Menus.pause(main))
	await _w(0.4)
	ok(get_tree().paused, "menüde oyun duraklı")
	var sl := []
	for x in Menus._set_bg.find_children("*", "HSlider", true, false):
		if x.max_value > 1.7 and x.min_value == 0.5:
			sl.append(x)
	ok(sl.size() == 2, "iki kaydırıcı menüde (%d)" % sl.size())
	var ex0 = e.env.tonemap_exposure
	var am0 = e.env.ambient_light_energy
	sl[0].value = 1.5
	ok(is_equal_approx(e.env.tonemap_exposure, ex0 * 1.5), "duraklatmada parlaklık anında (%.2f -> %.2f)" % [ex0, e.env.tonemap_exposure])
	sl[1].value = 2.0   # gece aydınlığı da pozlamayı oynatır: parlaklık denetlendikten sonra
	ok(e.env.ambient_light_energy > am0 * 1.3, "duraklatmada gece aydınlığı anında (%.2f -> %.2f)" % [am0, e.env.ambient_light_energy])
	await shot("menu")
	sl[1].drag_started.emit()
	await shot("menu_surukle")
	sl[1].drag_ended.emit(true)
	ok(is_equal_approx(Menus._set_bg.modulate.a, 1.0), "bırakınca menü geri geliyor")
	Menus._settings_revert()
	ok(is_equal_approx(e.env.tonemap_exposure, ex0) and is_equal_approx(e.env.ambient_light_energy, am0), "kaydetmeden çıkınca geri dönüyor")
	for k in orig:
		s[k] = orig[k]
	print("PARLAKLIK TESTI: %s (%d hata)" % ["TEMIZ" if fails == 0 else "HATA VAR", fails])
	get_tree().quit()
