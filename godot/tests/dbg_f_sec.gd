extends "res://tests/dbg_kmod.gd"
## F seçimi: ceset, takım arkadaşı ve hayvan yan yana; hangisine bakılırsa o. Ayrıca sudaki eski görev / kamp taşınıyor mu
func _bak(h: Vector3) -> void:
	var d: Vector3 = h - pl.global_position
	pl.yaw = rad_to_deg(atan2(-d.x, -d.z))
	for i in 6: await get_tree().process_frame
	await _w(0.35)
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "nara", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.2)
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(1.5)
	Hud.close_dialog()
	var o: Vector3 = pl.global_position
	var ol := []
	for p in [Vector3(1.6, 0, -1.2), Vector3(-1.6, 0, -1.2)]:
		var e = _kukla(3.0)
		e.global_position = o + p
		await _w(0.2)
		e.max_hp = 10.0; e.hp = 1.0
		e.die({"attacker": pl})
		ol.append(e)
	await _w(2.5)
	var t = _kukla(3.0)
	t.team = "player"
	t.set_meta("teammate", true)
	t.set_meta("on_talk", func(): pass)
	t.add_to_group("talkers")
	t.global_position = o + Vector3(0.3, 0, -1.3)
	await _w(0.3)
	pl.global_position = o
	var ad := func(h: Dictionary) -> String:
		return "ceset%d" % ol.find(h["n"]) if h["tur"] == "al" else "arkadas" if h["tur"] == "konus" and h["n"] == t else str(h["tur"])
	for z in [["sag ceset", Hud._f_yeri(ol[0])], ["sol ceset", Hud._f_yeri(ol[1])], ["arkadas", t.global_position]]:
		await _bak(z[1])
		print("SO bakis %s -> %s | yazi '%s' | uzak %.1f" % [z[0], ad.call(Hud.f_hedef(pl)), Hud.prompt_lbl.text if Hud.prompt_box.visible else "-", pl.global_position.distance_to(z[1])])
	await _bak(Hud._f_yeri(ol[0]))
	var ev := InputEventAction.new(); ev.action = "interact"; ev.pressed = true
	Input.parse_input_event(ev)
	await _w(0.4)
	print("SO F basildi: sag ceset yagmalandi ", not ol[0].has_meta("loot"), " sol duruyor ", ol[1].has_meta("loot"))
	print("SO sonra ", ad.call(Hud.f_hedef(pl)))
	var ow = _kukla(5.0)
	ow.skill = 0.2
	ow.set_process(true)
	var h0: float = ow.hp
	for i in 6:
		Jutsu.execute(pl, "oboro_bunshin_no_jutsu", ow)
		await _w(0.8)
		print("SO oboro atis %d klon %d" % [i + 1, get_tree().get_nodes_in_group("fighters").filter(func(x): return x is ShadowClone and not x.dead).size()])
	await _w(2.0)
	print("SO oboro hasar ", h0 - ow.hp)
	print("SO bitti")
	get_tree().quit()
