extends Node
## Jutsu arama: sorgular, süzgeçler, tuşla yazma, görüntü. DIL=en
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _foto(ad: String) -> void:
	for i in 3: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/gorev/ara_%s%s.jpg" % [OS.get_environment("DIL"), ad]), 0.9)
func _yaz(s: String) -> void:
	for ch in s:
		for bas in [true, false]:
			var e := InputEventKey.new()
			e.unicode = ch.unicode_at(0) if bas else 0
			e.keycode = OS.find_keycode_from_string(ch.to_upper()) if ch != " " else KEY_SPACE
			e.physical_keycode = e.keycode
			e.pressed = bas
			Input.parse_input_event(e)
		await _w(0.03)
func _le() -> LineEdit:
	return main.get_tree().root.find_child("JutsuAra", true, false)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(100.0, true, false, true).timeout.connect(func(): print("DN sure doldu"); get_tree().quit())
	await get_tree().process_frame
	if OS.get_environment("DIL") != "":
		Game.settings["lang"] = OS.get_environment("DIL"); LazyFx.g("Lang").apply(OS.get_environment("DIL"))
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "uchiha", "element": "katon", "village": "konoha", "eye": Color(0.2,0.2,0.2), "skin": Color(0.9,0.75,0.62), "hair_style": "kısa", "hair": Color(0.3, 0.3, 0.36), "top": Color(0.4, 0.4, 0.5)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	Hud.close_dialog()
	var pr: Dictionary = Game.profile
	pr["level"] = 60
	for a in ["goukakyuu", "kage_bunshin", "rasengan", "amaterasu", "shousen"]:
		if Data.jutsu.has(a) and not a in pr["learned"]: pr["learned"].append(a)
	var A = LazyFx.g("JutsuAra")
	var M = LazyFx.g("Menus")
	var t0 := Time.get_ticks_usec()
	A.dizin()
	print("SO dizin ms ", (Time.get_ticks_usec() - t0) / 1000)
	for q in ["ateş duvar", "su b rütbe", "s rank ateş", "uchiha", "kiri buz", "sersemletir", "rasangan", "chidory", "kagebunshin", "gokakyuu", "göğe", "fire ball", "lightning beam", "iyileştir", "parşömenci su duvar", "hiraishin", "kum tabut", "clone", "Amateratsu", "zzzqqq", "sharingan", "orman", "mühürsüz ateş", "su", "su ejderi", "water dragon", "sand coffin", "rasengann", "susano"]:
		t0 = Time.get_ticks_usec()
		var S: Dictionary = A.ara(q, A.dizin().keys(), pr["learned"], false)
		print("SO %-22s %4d %s %d ms  %s" % [q, S["var"].size(), "YAKIN" if S["yakin"] else "", (Time.get_ticks_usec() - t0) / 1000, S["var"].slice(0, 6).map(func(k): return Data.jutsu[k]["name"])])
	for k in ["kat", "doga", "rutbe", "tur", "etki", "durum", "yer", "koy", "klan", "menzil", "muhur", "sira"]:
		var o := []
		for i in A.secenek(k).size():
			A.f = {k: i}
			var tt := Time.get_ticks_usec()
			var n: int = A.ara("", A.dizin().keys(), pr["learned"], false)["var"].size()
			o.append("%s=%d%s" % [A.secenek(k)[i], n, "(%dms)" % ((Time.get_ticks_usec() - tt) / 1000) if i == 0 or k in ["durum", "sira"] else ""])
		print("SO süz ", k, ": ", o)
	A.f = {}
	t0 = Time.get_ticks_msec(); M.ninja_menu(main, "jutsu"); print("SO menu acilis ms ", Time.get_ticks_msec() - t0); t0 = Time.get_ticks_msec(); M._jf_mode = "all"; M.ninja_menu(main, "jutsu"); print("SO kitap acilis ms ", Time.get_ticks_msec() - t0); M._jf_mode = "learned"; M.ninja_menu(main, "jutsu")
	await _w(1.0)
	await _foto("1_acilis")
	_le().grab_focus()
	await _yaz("km rasangan")
	await _w(0.6)
	print("SO menu acik mi: ", _le() != null, " yazi: ", _le().text if _le() else "-")
	for i in 11:
		var e := InputEventKey.new()
		e.keycode = KEY_BACKSPACE; e.pressed = true
		Input.parse_input_event(e)
		await _w(0.02)
	await _yaz("ates duvar")
	await _w(0.7)
	await _foto("2_yazi")
	print("SO odak yerinde: ", _le().has_focus(), " ", _le().text)
	A.acik = true
	A.f = {"doga": 3, "tur": 3}
	M._jf_text = ""
	M.ninja_menu(main, "jutsu", "goukakyuu")
	await _w(0.6)
	await _foto("3_suzgec")
	var sb: Array = main.get_tree().root.find_children("*", "Button", true, false).filter(func(b): return b.clip_text and b.text == M._el_name("suiton"))
	print("SO doga dugmesi ", sb.size())
	if sb.size() > 0: sb[0].pressed.emit()
	await _w(0.5)
	await _foto("4_liste")
	M._jf_mode = "all"
	A.f = {}
	M._jf_text = "rasangan"
	t0 = Time.get_ticks_msec(); M.ninja_menu(main, "jutsu"); print("SO menu acilis ms ", Time.get_ticks_msec() - t0); t0 = Time.get_ticks_msec(); M._jf_mode = "all"; M.ninja_menu(main, "jutsu"); print("SO kitap acilis ms ", Time.get_ticks_msec() - t0); M._jf_mode = "learned"; M.ninja_menu(main, "jutsu")
	await _w(0.6)
	await _foto("5_kitap")
	print("DN bitti")
	get_tree().quit()
