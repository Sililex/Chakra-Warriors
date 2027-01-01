extends Node
## Oyunla gelen 18 dil: yükleme süresi, kalıp eşleme, yazı tipi (kutu çıkıyor mu), Ayarlar görüntüsü, Türkçe'ye dönüş
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s, true).timeout
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await _w(1.0)
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/oyun"
	main.creator_state = {"slot": 97, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await _w(3.0)
	Hud.close_dialog()
	var eski = Game.settings.get("lang", "")
	var liste: Array = Lang.kodlar()
	print("DL kodlar ", liste)
	var ilk: String = String(Data.jutsu["katon_gokakyu_no_jutsu"]["desc"]) if Data.jutsu.has("katon_gokakyu_no_jutsu") else ""
	var resim := OS.get_environment("DILLER").split(",")
	for k in liste:
		if k == "tr":
			continue
		var t0 := Time.get_ticks_usec()
		Game.settings["lang"] = k
		Lang.apply(k)
		var ms := (Time.get_ticks_usec() - t0) / 1000.0
		print("DL %s %s %d ms | %s | %s | %s | %s | %s" % [k, Lang.adi(k), ms, Lang.t("Ayarlar"), Lang.t("Konuş: Hana"), Lang.t("Yuva 3\nGün 12").replace("\n", "/"), Lang.t("yakın dövüş"), String(Data.jutsu.get("katon_gokakyu_no_jutsu", {}).get("desc", "")).left(50)])
		var f: Font = load("res://scripts/ui/ui.gd").font()
		var ts := TextServerManager.get_primary_interface()
		var sh := ts.create_shaped_text()
		ts.shaped_text_add_string(sh, Lang.t("Oyun akarken belirli aralıkla kaydeder. Dövüş sırasında kaydetmez, dövüş bitince kaydeder."), f.get_rids(), 20)
		var bos := 0
		for g in ts.shaped_text_get_glyphs(sh):
			if not (g["font_rid"] as RID).is_valid():
				bos += 1
		print("DL   kutu=%d" % bos)
		if k in resim:
			Menus._set_tab = "general"
			Menus.settings(func(): Menus.pause(main))
			await _w(0.7)
			await main.shot("dil_ayar_" + k)
			Hud.close_dialog()
			Menus.ninja_menu(main, "modes")
			await _w(0.7)
			await main.shot("dil_oyun_" + k)
			Hud.close_dialog()
	Lang.apply("tr")
	print("DL tr geri: %s | %s" % [Lang.t("Ayarlar"), String(Data.jutsu["katon_gokakyu_no_jutsu"]["desc"]) == ilk if ilk != "" else "?"])
	Lang.apply("en")
	print("DL en geri: ", Lang.t("Ayarlar"))
	Game.settings["lang"] = eski
	print("DL BITTI")
	get_tree().quit()
