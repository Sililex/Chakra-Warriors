extends "res://tests/dbg_kmod.gd"
## Açık modun dövüş dışı sakin duruşu: her mod 1 kare + kaydın adı; sonra vurunca dövüş duruşuna geçiyor mu
var _f: FileAccess
func _ready() -> void:
	process_priority = 200
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/sakin"
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "konoha", "element": "katon", "hair_style": "s1", "hair": Color(0.08, 0.08, 0.1), "top": Color(0.3, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.25), "outfit": "", "eyes": Color(0.3, 0.2, 0.1)}
	main._start_new_game()
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(2.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.world.env.time_of_day = 0.42
	_f = FileAccess.open("D:/Naruto 3D Game/_tmp/mod/sakin.txt", FileAccess.WRITE)
	cc = Camera3D.new()
	main.add_child(cc)
	cc.fov = 38.0
	cc.make_current()
	pl.max_hp = 5000.0
	_k = [28.0, 4.4, 1.4, 1.0]
	var M = pl.combat.modes
	for b in ["shukaku", "gyuki", "kurama"]:
		_taze()
		LazyFx.g("BijuModes").stop()
		Game.profile["jinchuriki"] = "" if b == "jubi" else b
		Game.profile["jubi_jinchuriki"] = b == "jubi"
		if b == "kurama":
			LazyFx.g("NinjutsuFXC").kyubi_chakura_modo(LazyFx.g("PathJutsu").get_pinst(), pl, null)
		else:
			LazyFx.g("BijuModes").start(1)
		await _olc("cm_" + b)
	LazyFx.g("BijuModes").stop()
	Game.profile["jinchuriki"] = ""
	Game.profile["jubi_jinchuriki"] = false
	for g in [3, 6, 3]:
		_taze()
		M.gates = g
		M._gate_look(g)
		await _olc("kapi_%d" % g)
	M.gates = 0
	M._gate_look(0)
	_f.store_line("BITTI")
	_f.flush()
	get_tree().quit()
func _taze() -> void:
	pl.hp = pl.max_hp
	pl.max_chakra = 9000.0
	pl.chakra = 9000.0
	pl.yakin_until = 0.0
	pl.fight_until = 0.0
func _olc(ad: String) -> void:
	await _w(1.7)
	pl.yakin_until = 0.0
	await _w(0.6)
	var once: String = pl.model.fstyle
	await main.shot(ad)
	var ha := String(pl.combat.action)
	var t0 := Time.get_ticks_usec()
	pl.combat.attack()
	var kod := (Time.get_ticks_usec() - t0) / 1000.0
	var en := 0.0
	var kn := 0
	while Time.get_ticks_usec() - t0 < 400000:
		var a := Time.get_ticks_usec()
		await get_tree().process_frame
		kn += 1
		en = maxf(en, (Time.get_ticks_usec() - a) / 1000.0)
	var hb := String(pl.combat.action)
	await _w(0.25)
	_f.store_line("%s | stil %s | sakin %s | vurunca %s | once [%s] sonra [%s] yakin %.1f vurus kod %.0f ms en uzun kare %.0f (%d kare)" % [ad, LazyFx.g("Modes").player_style(), once, pl.model.fstyle, ha, hb, pl.yakin_until - Game.now(), kod, en, kn])
	_f.flush()
	await _w(0.35)
