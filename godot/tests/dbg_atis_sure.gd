extends Node
## Her jutsunun atış süresi (oyuncu, tuşa basıştan salınıma): "AS id|ad|kademe|mühür|stil|pre|süre|dev". Ustalık env NIN (öntanım 60). TEST_ALANI=1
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
	await _w(2.0)
	Hud.close_dialog()
	var nin := float(OS.get_environment("NIN")) if OS.get_environment("NIN") != "" else 60.0
	Game.profile["mastery"] = Game.profile.get("mastery", {})
	Game.profile["mastery"]["ninjutsu"] = nin
	print("AS ustalık ", LazyFx.g("Mastery").get_v(Game.profile, "ninjutsu"), " mühür çarpanı ", LazyFx.g("Mastery").seal_speed(Game.profile))
	var n := 0
	for id in Data.jutsu:
		var j = Data.jutsu[id]
		if not j is Dictionary or String(j.get("shape", "")) == "": continue
		var a = CastAnim.play(Game.player, id, -1.0)
		var tek: float = Combat.dev_hazirlik(j)
		print("AS %s|%s|%d|%d|%s|%.2f|%.2f|%.2f|%s" % [id, String(j.get("name", "")), int(j.get("tier", 2)), a.seals.size(), a.style, float(a.st.get("pre", 0.2)), a.release_t, maxf(tek, a.release_t), String(j.get("learn", ""))])
		a.finish()
		n += 1
		if n % 20 == 0: await get_tree().process_frame
	print("AS BITTI ", n)
	get_tree().quit()
