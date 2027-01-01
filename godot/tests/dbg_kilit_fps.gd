extends Node
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "eye": Color(0.3, 0.2, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.68)}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Lang.apply("en")
	var pl = Game.player
	pl.max_hp = 900000.0
	pl.hp = 900000.0
	var b = load("res://scripts/actors/tailed_beast.gd").new()
	b.setup("matatabi")
	main.add_child(b)
	b.global_position = pl.global_position + Vector3(0, 0, -60)
	await _w(0.3)
	pl.combat.lock_target = b
	for tur in 2:
		var ks := []
		var g := 0.0
		while g < 7.0:
			await get_tree().process_frame
			var d := get_process_delta_time() / maxf(0.01, Engine.time_scale)
			g += d
			ks.append(d * 1000.0)
			if pl.combat.action == "": pl.combat.attack()
		ks.sort()
		print("KAN kare ortanca %.1f ms, %%95 %.1f, en kotu %.1f" % [ks[ks.size() / 2], ks[int(ks.size() * 0.95)], ks[-1]], " savasci ", get_tree().get_nodes_in_group("fighters").size())
	for ad in ["govde", "seyrek", "parcalar", "yakin", "sec", "hit"]:
		var t := Time.get_ticks_usec()
		for k in 20:
			b.rig._gv_kare = -1; b.rig._sy_kare = -1; b.rig._pk_kare = -1; b._yk.clear()
			match ad:
				"govde": b.rig.govde()
				"seyrek": b.rig.seyrek()
				"parcalar": b.rig.parcalar()
				"yakin": b.yakin_yer(pl)
				"sec": b.parca_sec(pl)
				"hit": b.hit_test(pl.global_position, 0.3)
		print("KAN us ", ad, " ", (Time.get_ticks_usec() - t) / 20)
	get_tree().quit()
