extends Node
## NPC eye fixes: (1) Mangekyō blindness is charged only when a technique is really used, (2) an ally drops Susanoo ~5 s after the
## fight ends and can open it again in the next one. PART=1 only blindness, PART=2 only Susanoo.
var main: Node
var bad := 0


func _ok(what: String, good: bool, info: String) -> void:
	print("NPCEYES %s %s | %s" % ["PASS" if good else "FAIL", what, info])
	if not good:
		bad += 1


func _mk(a: Dictionary, off: Vector3, tg) -> Enemy:
	var e = Enemy.new()
	e.setup(a)
	main.add_child(e)
	var p = main.player.global_position + off
	p.y = Game.ground_height(p.x, p.z)
	e.global_position = p
	e.home = p
	e.target = tg
	e.state = "chase"
	return e


func _arch(hp: float) -> Dictionary:
	var a = Enemy.archetype("rogue", 1)
	a["respawn"] = false; a["hp"] = hp; a["level"] = 45
	a["jutsu"] = []
	return a


func _sus(e: Enemy) -> bool:
	return e.has_meta("ea_susanoo") and is_instance_valid(e.get_meta("ea_susanoo"))


func _diag(tag: String, e: Enemy) -> void:
	print("NPCEYES diag %s paused=%s tree=%s state=%s dead=%s far=%.0f stun=%s grounded=%s" % [tag, Game.paused, get_tree().paused, e.state, e.dead, e.global_position.distance_to(main.player.global_position), e.has_status("stun"), e.grounded])


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.9, 0.45, 0.12), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	main._start_new_game()
	await _wait(1.0)
	while main.get("loading") != null or Interiors.inst.busy:
		await _wait(0.2)
	Hud.close_dialog()
	if Interiors.inst.inside != "":   # a new game starts inside the player's home
		Interiors.inst.abort()
	var pl = main.player
	var v = Game.village("suna")
	pl.respawn(Game.from_map(Vector2(v["x"], v["y"] + float(v["r"]) + 500)))
	await _wait(1.5)
	pl.max_hp = 999999.0
	pl.hp = pl.max_hp
	# 1) every style held out of range of its techniques, then in range
	var part := OS.get_environment("PART")
	for row in [] if part == "2" else [["madara", 20.0, false], ["shisui", 20.0, false], ["obito", 27.0, false], ["kakashi", 27.0, false], ["sasuke", 40.0, false], ["sasuke", 15.0, true], ["madara", 8.0, true]]:
		var m = _mk(_arch(9000.0), Vector3(0, 0, row[1]), pl)
		m.set_meta("ms_style", row[0])
		m.set_meta("eyes", {"kind": 4, "lvl": 3, "ms_style": row[0]})
		m.set_meta("ea_cd", 0.1)
		var at: Vector3 = m.global_position
		var ticks := 0
		for i in 90:
			await get_tree().physics_frame
			if not is_instance_valid(m):
				break
			m.global_position = Vector3(at.x, m.global_position.y, at.z)
			m.target = pl
			if float(m.get_meta("ea_cd", 1.0)) <= 0.0:
				ticks += 1
		var b := float(m.get_meta("ms_blind", 0.0))
		_diag(row[0], m)
		_ok("%s at %d m" % [row[0], int(row[1])], (b >= 0.03 and b < 0.05) if row[2] else b < 0.01 and ticks > 40, "blindness %.4f after 90 frames, %d of them with the eye technique ready" % [b, ticks])
		m.queue_free()
		await _wait(0.3)
	if part == "1":
		print("NPCEYES DONE bad=%d" % bad)
		get_tree().quit()
		return
	# 2) ally with Eternal Mangekyō: fight, end of fight, next fight
	var al = _mk(_arch(9000.0), Vector3(6, 0, 6), null)
	al.team = "player"
	al.set_meta("teammate", true)
	al.set_meta("ms_style", "madara")
	al.set_meta("eyes", {"kind": 5, "lvl": 3, "ms_style": "madara"})
	var foe = _mk(_arch(900000.0), Vector3(10, 0, 10), al)
	al.target = foe
	al.hp = al.max_hp * 0.4
	await _wait(2.0)
	var guard0 := float(al.get_meta("ea_guard0", -1.0))
	_ok("ally opens Susanoo", _sus(al), "chakra %.0f%%" % (100.0 * al.chakra / al.max_chakra))
	await _wait(7.0)
	_ok("stays open while fighting", _sus(al), "after 9 s, chakra %.0f%%, target %s" % [100.0 * al.chakra / al.max_chakra, str(al.target == foe)])
	foe.queue_free()
	var t0 := Game.now()
	while _sus(al) and Game.now() - t0 < 15.0:
		await get_tree().physics_frame
	var took := Game.now() - t0
	_ok("closes after the fight", not _sus(al) and took > 4.0 and took < 7.0, "%.1f s, chakra %.0f%%, target %s" % [took, 100.0 * al.chakra / al.max_chakra, str(al.target)])
	_ok("shield and guard restored", not al.buffs.has("susanoo") and is_equal_approx(float(al.arch["guard"]), guard0), "guard %.2f" % float(al.arch["guard"]))
	var f2 = _mk(_arch(900000.0), Vector3(10, 0, 10), al)
	al.target = f2
	al.hp = al.max_hp * 0.4
	var c0: float = al.chakra / al.max_chakra
	var last: float = al.chakra
	var opened := -1
	for i in 150:
		await get_tree().physics_frame
		if opened < 0 and _sus(al):
			opened = i
		if last - al.chakra > 2.0:   # one-off spending (Susanoo itself drains far less per frame)
			print("NPCEYES spend frame %d: -%.1f of %.0f, state=%s sus=%s" % [i, last - al.chakra, al.max_chakra, al.state, _sus(al)])
		last = al.chakra
	_ok("opens again in the next fight", opened >= 0, "opened at frame %d, chakra %.0f%% -> %.0f%%, locked for %.0f s" % [opened, c0 * 100.0, 100.0 * al.chakra / al.max_chakra, maxf(0.0, float(al.get_meta("ea_sus_next", 0.0)) - Game.now())])
	# 3) running dry still closes it and locks it
	al.chakra = 0.5
	await _wait(1.0)
	_ok("out of chakra closes and locks", not _sus(al) and float(al.get_meta("ea_sus_next", 0.0)) > Game.now() + 20.0, "")
	print("NPCEYES DONE bad=%d" % bad)
	get_tree().quit()
