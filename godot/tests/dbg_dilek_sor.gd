extends Node
## Canavarla bağ (liste 46): güven, dilekler, mod şartları, zihin dünyası, menü. TEST_ALANI=1; DIL=en. -> _tmp/bag/*.jpg, "DS" satırları
const BijuBag := preload("res://scripts/core/biju_bag.gd")   # canavarla bağ
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _cek(ad: String) -> void:
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	im.resize(1280, 1280 * im.get_height() / im.get_width())
	im.save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/dilek/%s.jpg" % ad), 0.9)
func _kafes(ad: String) -> void:
	var cam := Camera3D.new()
	cam.fov = 60
	main.add_child(cam)
	cam.global_position = TailedBeasts.mind.global_position + Vector3(9, 6, -8)
	cam.look_at(TailedBeasts.mind.global_position + Vector3(0, 12, -50))
	cam.environment = LazyFx.g("Mindscape").env()
	cam.current = true
	Hud.show_game_hud(false)
	await _w(0.3)
	cam.current = true
	await _cek(ad)
	cam.queue_free()
	Hud.show_game_hud(true)
	await _w(0.2)
func _s(ad: String, ok: bool, ek = "") -> void:
	print("DS %s %s %s" % ["GECTI" if ok else "KALDI", ad, str(ek)])
func _yaz_dialog(ad: String) -> void:
	print("DS pencere %s: %s | %s" % [ad, String(Hud.last_dialog).replace("\n", " / "), str(Hud.last_options.map(func(o): return LazyFx.g("Lang").t(String(o["label"]))))])
func _bas(yazi: String) -> bool:
	for o in Hud.last_options:
		if String(o["label"]) == yazi or LazyFx.g("Lang").t(String(o["label"])) == yazi:
			Hud.close_dialog()
			(o["cb"] as Callable).call()
			return true
	return false
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://").path_join("../_tmp/dilek"))
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.35, 0.2, 0.1), "face": 0}
	main._start_new_game()
	await _w(1.0)
	while main.loading != null: await _w(0.3)
	await _w(1.0)
	Hud.close_dialog()
	if OS.get_environment("DIL") == "en":
		Game.settings["lang"] = "en"
		LazyFx.g("Lang").apply("en")
	var pl = Game.player
	var TB = TailedBeasts
	Game.profile["level"] = 120
	Game.profile["rank"] = 4
	pl.max_chakra = 3000.0
	pl.chakra = 3000.0
	TB.make_jinchuriki("kurama", true)
	await _w(0.5)
	pl.global_position = Vector3(3000, Game.ground_height(3000, 2500) + 0.2, 2500)
	await _w(0.6)
	var b: Dictionary = BijuBag.kayit("kurama")
	b["trust"] = 1.0
	Game.profile["missions_active"] = Game.profile.get("missions_active", [])
	print("DS durum menude: ", BijuBag.dilek_durumu("kurama"))
	TB.enter_mindscape()
	await _w(2.5)
	TB._mind_dialog()
	await _w(0.5)
	_yaz_dialog("dileksiz")
	await _cek("1_sor")
	for tur in 3:
		var once: float = TB.trust()
		_s("sorunca dilek %d" % tur, _bas("Benden ne istiyorsun?") and not BijuBag.dilek("kurama").is_empty(), BijuBag.dilek("kurama"))
		await _w(0.4)
		_yaz_dialog("dilekli")
		if tur == 0: await _cek("2_dilek")
		var d := BijuBag.dilek("kurama")
		if d.has("yer"):
			_s("yer bedene gore", Vector2(float(d["yer"][0]) - 3000.0, float(d["yer"][2]) - 2500.0).length() < 4600.0, d["yer"])
		_s("dilek varken sorma yok", not _bas("Benden ne istiyorsun?"))
		BijuBag.ilerle("kurama", 99.0)
		_s("guven artti", TB.trust() > once + 8.0, TB.trust())
		TB._mind_dialog()
		await _w(0.2)
		_s("hemen sorunca bekletir", _bas("Benden ne istiyorsun?") and BijuBag.dilek("kurama").is_empty())
		await _w(0.2)
		_yaz_dialog("bekle")
		if tur == 0: await _cek("3_bekle")
		Game.profile["clock"] = Aging.clock() + 360.0
		Hud.close_dialog()
		TB._mind_dialog()
		await _w(0.2)
	_bas("Benden ne istiyorsun?")
	_s("reddet", _bas("Bunu yapamam") and BijuBag.dilek("kurama").is_empty() and BijuBag.bekleme_dk("kurama") == 3, BijuBag.bekleme_dk("kurama"))
	Hud.close_dialog()
	LazyFx.g("ClanPolitics").advisor_report("konoha")
	await _w(0.4)
	_yaz_dialog("danisman")
	await _cek("4_danisman")
	print("DS BITTI")
	get_tree().quit()
