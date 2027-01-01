extends Node
## 2560x1440: 4-10 kuyruk modu FPS'i (TEST_ALANI) + düşmanın modu açıp kombo / özel vuruş kullanması
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _fps(t: float) -> float:
	var n0 := Engine.get_process_frames()
	var t0 := Time.get_ticks_usec()
	await _w(t)
	return (Engine.get_process_frames() - n0) * 1e6 / (Time.get_ticks_usec() - t0)
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "kumo", "element": "katon", "hair_style": "s1"}
	main._start_new_game()
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(4.0)
	Hud.close_dialog()
	pl.set("god", true)
	pl.max_chakra = 5000.0
	var BM = LazyFx.g("BijuModes")
	var SG = LazyFx.g("SunaGarasu")
	for b in ["shukaku", "matatabi", "isobu", "son_goku", "kokuo", "saiken", "chomei", "gyuki", "jubi", "kurama"]:
		var e := Enemy.new()
		var a: Dictionary = Enemy.archetype("genin_rival", 0)
		a["level"] = 120
		a["hp"] = 6000.0
		a["aggr"] = 1.0
		a["respawn"] = false
		e.setup(a)
		main.add_child(e)
		e.global_position = pl.global_position + Vector3(3, 0.3, 0)
		e.max_chakra = 3000.0
		e.chakra = 3000.0
		await _w(0.2)
		BM.npc_start(e, b, int(OS.get_environment("KADEME")))
		e.target = pl
		var adim := {}
		var ozel := 0
		var once := false
		var hp0: float = pl.hp
		for _k in (30 if OS.get_environment("KADEME") == "3" else 45):
			await _w(0.1)
			if not is_instance_valid(e): break
			var m = SG.bul(e)
			if m != null:
				if String(m.d_tur) != "": adim[String(m.d_tur)] = true
				var o: bool = String(m.get("faz") if m.get("faz") != null else "") != ""
				if o and not once: ozel += 1
				once = o
		print("SO dusman %s mod=%s kuyruk hareketleri=%s stil=%s" % [b, is_instance_valid(e) and e.has_meta("biju_mode"), adim.keys(), LazyFx.g("Modes").npc_style(e) if is_instance_valid(e) else ""])
		if is_instance_valid(e):
			BM.npc_end(e)
			e.queue_free()
		await _w(0.2)
	print("SO BITTI")
	get_tree().quit()
