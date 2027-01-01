extends Node
## Yürüyen köylü / yolcu takımı konuşurken duruyor, pencere kapanınca yoluna devam ediyor mu
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ok(ad: String, iyi: bool, ek := "") -> void:
	print("DORT %s %s %s" % ["GECTI" if iyi else "KALDI", ad, ek])
func _yol(n: Node3D, s: float) -> float:
	var p := n.global_position
	await _w(s)
	return Vector2(n.global_position.x - p.x, n.global_position.z - p.z).length()
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "hair": Color(0.2, 0.15, 0.1), "eye": Color(0.2, 0.15, 0.1), "skin": Color(0.96, 0.8, 0.66), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "age": "adult"}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(3.0)
	Hud.close_dialog()
	var pl = Game.player
	print("DORT HAZIR")
	var n := 0
	for rol in ["walker", "kid", "shopper"]:
		var v := Villager.new()
		v.role = rol
		v.display = "Deneme " + rol
		v.look = CharacterModel.default_look()
		v.home = pl.global_position + Vector3(3, 0, 0)
		get_tree().current_scene.add_child(v)
		v.global_position = v.home
		var once := 0.0
		for k in 20:   # yola çıkana dek bekle
			once = await _yol(v, 1.0)
			if once > 0.5: break
		pl.global_position = v.global_position + Vector3(1.8, 0.3, 0)
		Hud.konus(v)
		await _w(0.4)
		var acik: bool = Hud.dialog_open()
		var ara: float = await _yol(v, 4.0)
		var y: Vector3 = pl.global_position - v.global_position
		var bak: float = absf(angle_difference(v.facing, atan2(-y.x, -y.z)))
		Hud.close_dialog()
		var sonra := 0.0
		for k in 15:
			sonra = maxf(sonra, await _yol(v, 1.0))
			if sonra > 0.5: break
		_ok("koylu_" + rol, once > 0.5 and acik and ara < 0.15 and bak < 0.3 and sonra > 0.5, "once %.2f pencere %s konusurken %.2f bakis %.2f kapaninca %.2f" % [once, acik, ara, bak, sonra])
		v.queue_free()
		n += 1
	_ok("koylu_bulundu", n > 0, str(n))
	var ns := []
	for i in 3:
		var m := EncounterNPC.new()
		m.team = "neutral"
		m.display = "Deneme %d" % i
		m.line = "Yoldayız."
		m.mode = "march"
		m.speed = 4.0
		m.look = CharacterModel.default_look()
		m.set_meta("vt", ["deneme", 0, i])
		get_tree().current_scene.add_child(m)
		m.global_position = pl.global_position + Vector3(2.0 + i, 0.3, 2.0)
		m.goal = m.global_position + Vector3(0, 0, 60)
		ns.append(m)
	await _w(0.5)
	var o: float = await _yol(ns[2], 1.0)
	Hud.konus(ns[0])
	await _w(0.3)
	var t0: Vector3 = ns[0].global_position
	var t1: float = await _yol(ns[2], 3.0)
	var t2: float = ns[0].global_position.distance_to(t0)
	Hud.close_dialog()
	await _w(0.8)
	var t3: float = await _yol(ns[0], 1.0)
	_ok("takim", o > 0.5 and t1 < 0.15 and t2 < 0.15 and t3 > 0.5, "once %.2f konusan %.2f arkadasi %.2f kapaninca %.2f" % [o, t2, t1, t3])
	print("DORT BITTI")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
