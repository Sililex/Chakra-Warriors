extends Node
## Sekiz Kapı yorgunluğu: taijutsu + yaş; Modlar'dan aç/kapat, jutsu yolu ve düşman
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	await main._start_new_game()
	await _w(1.5)
	Hud.close_dialog()
	var pl = main.player
	var M = LazyFx.g("Modes")
	LegendPaths.set_state("kapi", LegendPaths.JOINED)
	var hata := 0
	# [taijutsu, yaş, kapı, beklenen bitkinlik]
	for v in [[100.0, 30.0, 5, 0.0], [100.0, 30.0, 6, 120.0], [100.0, 30.0, 7, 150.0], [50.0, 30.0, 2, 0.0], [50.0, 30.0, 4, 150.0], [100.0, 13.0, 1, 120.0], [100.0, 15.0, 2, 0.0], [10.0, 30.0, 1, 120.0]]:
		Game.profile["mastery"] = {"ninjutsu": 60.0, "taijutsu": v[0], "chakra": 60.0, "dayaniklilik": 60.0}
		Aging.set_years(Game.profile, v[1])
		pl.apply_profile_stats()
		pl.hp = pl.max_hp
		Buffs.remove("mode_tired")
		M._reopen.clear()
		for k in int(v[2]):
			pl.combat.modes.next_gate()
			await _w(0.35)
		await _w(0.4)
		M.hold()
		await _w(0.8)
		var kal: float = float(Buffs.active["mode_tired"]["t"]) if Buffs.has("mode_tired") and "active" in Buffs else (-1.0 if Buffs.has("mode_tired") else 0.0)
		var ok: bool = Buffs.has("mode_tired") == (v[3] > 0.0) and is_equal_approx(M.kapi_yorgun(pl, v[2]), v[3]) and pl.combat.modes.gates == 0
		hata += 0 if ok else 1
		print("KY %s tai=%d yas=%d kapi=%d alisik=%d bitkin=%s kalan=%.0f bekle=%.0f | %s" % ["OK" if ok else "HATA", v[0], v[1], v[2], M.kapi_alisik(pl), str(Buffs.has("mode_tired")), kal, M.reopen_left("gates"), M.kapi_bilgi()])
	# jutsu yolu (25 sn): usta oyuncu ve usta düşman yorulmaz, zayıf düşman yorulur
	Buffs.remove("mode_tired")
	Game.profile["mastery"]["taijutsu"] = 100.0
	Aging.set_years(Game.profile, 30.0)
	var es := []
	for lv in [100, 20]:
		var e := Enemy.new()
		e.setup(Enemy.archetype("rogue", 1))
		main.actors.add_child(e)
		e.global_position = pl.global_position + Vector3(6 + es.size() * 3, 1, 4)
		e.level = lv
		e.max_hp = 1e6; e.hp = 1e6
		e.set_physics_process(false)
		es.append(e)
	pl.hp = pl.max_hp
	for x in [pl] + es:
		Jutsu.execute(x, "hachimon_tonko_no_jin", null)
	await _w(27.0)
	print("KY jutsu oyuncu bitkin=%s (false) | düşman100 alisik=%d bitkin=%s (false) | düşman20 alisik=%d bitkin=%s (true)" % [str(Buffs.has("mode_tired")), M.kapi_alisik(es[0]), str(es[0].buffs.has("mode_tired")), M.kapi_alisik(es[1]), str(es[1].buffs.has("mode_tired"))])
	M.select("gates")
	pl.combat.modes.gates = 0
	Menus.ninja_menu(main, "modes")
	await _w(1.0)
	get_viewport().get_texture().get_image().save_png("res://../_tmp/kapi_menu.png")
	print("KY BITTI hata=%d" % hata)
	get_tree().quit()
