extends "res://tests/dbg_kmod_ai.gd"
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "kumo", "element": "katon", "hair_style": "s1", "eye": Color(0.3, 0.2, 0.1)}
	main._start_new_game()
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(6.0)
	Hud.close_dialog()
	var BM = LazyFx.g("BijuModes")
	print("SO fps modsuz %.0f" % await _fps(2.0))
	for b in ["matatabi"]:
		pl.hp = pl.max_hp
		Game.profile["jinchuriki"] = "" if b == "jubi" else b
		Game.profile["jubi_jinchuriki"] = b == "jubi"
		BM.start(3)
		await _w(2.2)
		print("SO fps %s %.0f" % [b, await _fps(1.5)])
		BM.stop()
		await _w(0.2)
	print("SO fps modsuz son %.0f" % await _fps(1.5))
	Game.profile["jinchuriki"] = ""
	Game.profile["jubi_jinchuriki"] = false
	var e := Enemy.new()
	var a: Dictionary = Enemy.archetype("genin_rival", 0)
	a["level"] = 135
	a["hp"] = 6000.0
	a["respawn"] = false
	a["beast"] = "matatabi"
	e.setup(a)
	main.add_child(e)
	e.global_position = pl.global_position + Vector3(3, 0.3, 0)
	e.set_meta("jin_ok", true)
	e.set_meta("jin_perf", true)
	e.target = pl
	pl.set("god", true)
	await _w(0.3)
	var kay: Dictionary = TailedBeasts.beasts().get("matatabi", {})
	kay["state"] = "host"
	kay["host"] = TailedBeasts._new_host("matatabi", "kumo")
	kay["host"]["control"] = true
	var kim = kay["host"]
	print("SO taşıyıcı bag=%.0f kontrollu=%s guc=%s" % [TailedBeasts.host_bond("matatabi", kim), load("res://scripts/actors/enemy_jin.gd").controlled(e), e.get("level")])
	kim["bag"] = 97.0
	e.hp = e.max_hp * 0.55
	for i in 12:
		await _w(0.4)
		e.target = pl
		LazyFx.g("EnemyJin").tick(e)
		if not is_instance_valid(e) or e.has_meta("bary_used"): break
	print("SO kendi acti=%s mod=%s can=%.2f" % [e.has_meta("bary_used"), e.get_meta("biju_mode") if e.has_meta("biju_mode") else null, e.hp / e.max_hp])
	await _w(2.0)
	print("SO 2 sn sonra can=%.3f" % (e.hp / e.max_hp))
	print("SO BITTI")
	get_tree().quit()
