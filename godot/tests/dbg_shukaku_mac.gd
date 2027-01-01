extends Node
## hauw 2026-12-27: turnuvada / idmanda rakip Shukaku'ya dönüşüyor, afiş tekrarlıyor, vurulmuyor, tırmanılmıyor.
var main: Node
var afis := 0
func _w(t: float) -> void: await get_tree().create_timer(t, true, false, true).timeout
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.33), "top2": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17), "top_style": "ceket", "pants_style": "ninja", "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	Hud.close_dialog()
	for i in 40:
		if Interiors.inst.inside == "" and not Interiors.inst.busy: break
		if not Interiors.inst.busy: Interiors.inst.exit()
		await _w(0.3)
	var pl = main.player
	TailedBeasts.beasts()["shukaku"] = {"state": "host", "host": {"name": "Hyuga Naozumi"}}
	for tur in ["mac", "idman", "gercek", "eski_hal"]:
		pl.respawn(Game.TEST_BAHCE + Vector3(0, 0.5, 0))
		pl.hp = pl.max_hp
		var a := Enemy.archetype("rogue", 0)
		a["no_world"] = true
		a["name"] = "Hyuga Naozumi"
		a["beast"] = "shukaku"
		var e := Enemy.new()
		e.setup(a)
		e.set_meta("jin_ok", true)
		if tur in ["mac", "eski_hal"]:
			Combat.mac_var = true
			pl.set_meta("mac_takim", 0)
			e.set_meta("mac_takim", 1)
		if tur == "idman": e.set_meta("spar", true)
		main.add_child(e)
		e.global_position = pl.global_position + Vector3(0, 0, -14)
		e.target = pl
		await _w(0.5)
		if tur == "eski_hal":
			load("res://scripts/actors/enemy_jin.gd")._full_transform(e, "shukaku")
		else:
			for i in 8:
				e.hp = e.max_hp * 0.08
				load("res://scripts/actors/enemy_jin.gd").tick(e)
				await _w(0.15)
		var b = e.get_meta("jin_form") if e.has_meta("jin_form") else null
		var gec := 0
		var onceki := false
		for i in 240:
			await get_tree().process_frame
			pl.hp = pl.max_hp
			if b != null and is_instance_valid(b):
				if b.aggro and not onceki: gec += 1
				onceki = b.aggro
		var can0: float = b.hp if b != null else e.hp
		if b != null:
			var hd: Vector3 = b.global_position + Vector3.UP * b.height * 0.4
			Combat.hit_sphere(pl, hd, 3.0, {"dmg": 50.0})
			print("SM %s dev beden VAR, uyanma sayisi %d, oyuncuya dusman %s, vurus isledi %s" % [tur, gec, Combat.hostile(b, pl), b.hp < can0])
			b.queue_free()
		else:
			e.hp = e.max_hp
			Combat.hit_sphere(pl, e.global_position + Vector3.UP, 2.0, {"dmg": 5.0})
			print("SM %s dev beden yok, pelerin %d, vurus isledi %s" % [tur, int(e.get_meta("jin_lvl", 0)), e.hp < e.max_hp])
		e.queue_free()
		Combat.mac_var = false
		if pl.has_meta("mac_takim"): pl.remove_meta("mac_takim")
		Hud.boss_bar(null)
		await _w(0.4)
	print("SM BITTI")
	get_tree().quit()
