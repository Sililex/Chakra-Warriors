extends "res://tests/dbg_kmod.gd"
## Isırıkla mühür (KISIM=isir) / Edo Tensei bedenleri teknik kullanıyor mu (KISIM=edo, ESKI=1: göz ve klan geri verilmeden)
var say := {}
func _t(s: float) -> void:
	await get_tree().create_timer(s, true).timeout
func _tusk(k: int) -> void:
	var e := InputEventKey.new()
	e.keycode = k
	e.physical_keycode = k
	e.pressed = true
	Input.parse_input_event(e)
func _yer(o: Vector3) -> Vector3:
	var p: Vector3 = pl.global_position + o
	p.y = Game.ground_height(p.x, p.z) + 0.1
	return p
func _dus(lv: int, o: Vector3, klan := "", can := 1.0) -> Enemy:
	var a: Dictionary = ClanWorld.make_enemy(klan, lv, {}) if klan != "" else Enemy.archetype("genin_rival", 0)
	a["respawn"] = false
	a["level"] = lv
	if klan == "":
		a["jutsu"] = []
	var e := Enemy.new()
	e.setup(a)
	e.team = "enemy_test"
	main.add_child(e)
	e.global_position = _yer(o)
	e.home = e.global_position
	if klan != "":
		ClanWorld.after_spawn_enemy(e, klan, lv)
	e.max_hp *= can
	e.hp = e.max_hp
	return e
func _ready() -> void:
	process_priority = 200
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/oyun"
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "konoha", "element": "katon", "hair_style": "s1", "hair": Color(0.08, 0.08, 0.09), "top": Color(0.16, 0.36, 0.2), "pants": Color(0.16, 0.34, 0.2), "eye": Color(0.15, 0.15, 0.15)}
	main._start_new_game()
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _t(3.0)
	Hud.close_dialog()
	main.world.env.time_of_day = 0.42
	Cheats.set_on("god", true)
	Game.profile["level"] = 200
	Game.profile["mastery"] = {}
	for u in LazyFx.g("Mastery").NAMES:
		Game.profile["mastery"][u] = 90.0
	pl.max_chakra = 9000.0
	pl.chakra = 9000.0
	Jutsu.jutsu_prep.connect(func(c, id, _r):
		if c != pl:
			var ad := String(c.display_name)
			if not say.has(ad):
				say[ad] = {}
			say[ad][id] = int(say[ad].get(id, 0)) + 1)
	if OS.get_environment("KISIM") == "edo":
		await _edo()
	else:
		await _isir()
	print("SO BITTI")
	get_tree().quit()
func _bekle(k: Callable, en := 9.0) -> float:
	var t0 := Time.get_ticks_msec()
	while not k.call() and Time.get_ticks_msec() - t0 < en * 1000.0:
		await get_tree().process_frame
	return (Time.get_ticks_msec() - t0) / 1000.0
func _liste() -> bool:
	return get_tree().get_first_node_in_group("juin_secim") != null
func _isir() -> void:
	var F = LazyFx.g("Friends")
	var JG = LazyFx.g("JuinGorunum")
	for j in ["orochimaru_no_juinjutsu", "ten_no_juin", "juin_ni_no_dankai"]:
		(Game.profile["learned"] as Array).append(j)
	var id: String = F.add_person("Kardes", {"gender": "m", "skin": Color(0.9, 0.75, 0.65), "hair": Color(0.1, 0.1, 0.1), "hair_style": "s1", "top": Color(0.6, 0.2, 0.2), "pants": Color(0.2, 0.2, 0.25)}, 1, "patrol", "konoha", Vector3(0, 0, 0))
	F.all()[id]["bond"] = 10
	var e: Enemy = F.inst()._spawn(id)
	await _t(0.6)
	var cf: Vector3 = pl.cam_forward()
	pl.facing = atan2(-cf.x, -cf.z)
	for tur in 2:
		e.global_position = _yer(cf * 3.2)
		e.home = e.global_position
		pl.combat.cooldowns.clear()
		await _t(0.2)
		pl.combat.begin_cast("orochimaru_no_juinjutsu")
		if tur == 0:
			await _t(2.5)
		else:
			await _bekle(func(): return F.all()[id].has("juin"))
			await main.shot("is_1_isirik")
		print("SO bag=%d muhur='%s' can=%.2f" % [F.all()[id]["bond"], JG.muhur_of(e), e.hp / e.max_hp])
		if tur == 0:
			F.all()[id]["bond"] = 60
	await _bekle(_liste)
	var acik := _liste()
	await _t(1.6)
	print("SO liste=%s 1.6 sn sonra hala=%s duraklat=%s fare_kapali=%s" % [acik, get_tree().get_first_node_in_group("juin_secim") != null, get_tree().paused, Game.mouse_cap])
	await main.shot("is_liste")
	_tusk(KEY_5)
	await _t(0.4)
	print("SO secim kayit='%s' beden='%s' duraklat=%s fare_kapali=%s" % [F.all()[id].get("juin", ""), JG.muhur_of(e), get_tree().paused, Game.mouse_cap])
	await _bekle(func(): return e.has_meta("juin1_until"))
	await _t(1.0)
	print("SO birinci asama=%s guc=%.2f" % [e.has_meta("juin1_until"), e.buff_mod("melee")])
	await main.shot("is_birinci")
	e.global_position = _yer(cf * 3.0)
	pl.combat.cooldowns.clear()
	pl.combat.begin_cast("orochimaru_no_juinjutsu")
	await _bekle(func(): return e.has_meta("juin_bicim"))
	await _t(2.0)
	print("SO yeniden isirik: bicim=%s guc=%.2f stil=%s" % [e.get_meta("juin_bicim", "YOK"), e.buff_mod("melee"), LazyFx.g("Modes").npc_style(e)])
	await main.shot("is_ikinci")
	e.queue_free()
	await _t(0.3)
	e = F.inst()._spawn(id)
	var d := _dus(int(e.level) + 5, cf * 9.0, "", 30.0)
	e.global_position = _yer(cf * 4.0)
	e.target = d
	print("SO yeni beden muhur='%s'" % JG.muhur_of(e))
	for q in 14:
		await _t(1.0)
		if q == 4:
			e.hp = e.max_hp * 0.45
		if q in [3, 13]:
			print("SO dovus %d sn: birinci=%s ikinci=%s bicim=%s can=%.2f chakra=%.0f" % [q + 1, e.has_meta("juin1_until"), e.has_meta("juin2_until"), e.get_meta("juin_bicim", "-"), e.hp / e.max_hp, e.chakra])
	await main.shot("is_dovus")
	d.queue_free()
	e.queue_free()
	# oyuncunun kendi mührü: ilk açışta sorar, ikincide sormaz
	for tur in 2:
		pl.combat.cooldowns.clear()
		pl.combat.begin_cast("juin_ni_no_dankai")
		await _t(0.7)
		var li := _liste()
		if li:
			_tusk(KEY_2)
		await _bekle(func(): return pl.has_meta("juin_bicim"))
		await _t(0.5)
		print("SO kendi %d. acis: liste=%s bicim=%s" % [tur + 1, li, pl.get_meta("juin_bicim", "YOK")])
		Buffs.remove("juin2")
		await _t(2.0)
		pl.remove_meta("juin2_until")
		LazyFx.g("Modes").reset_state()
func _edo() -> void:
	var ET = LazyFx.g("EdoTensei")
	var i := 0
	for k in ["uchiha", "hyuga", "nara"]:
		var c := _dus(75, Vector3(6 + i * 3, 0, 6), k)
		await _t(0.4)
		c.arch["name"] = k
		c.display_name = k
		var gz: Dictionary = c.get_meta("eyes", {})
		var js: Array = c.arch.get("jutsu", [])
		c.hp = 0.0
		c.die({"kind": "heavy", "attacker": pl})
		await _t(0.5)
		if not ET.data()["dna"].any(func(b): return String(b["name"]) == k):   # bayılan ölmez: kaydı elle al
			ET.add_dna(c)
		ET.assign(i, int(ET.data()["dna"].filter(func(b): return String(b["name"]) == k)[0]["id"]))
		ET.bind(ET.slot_id(i))
		var e: Enemy = ET.spawn(i, pl, _yer(Vector3(-4 + i * 4, 0, -5)))
		if OS.get_environment("ESKI") != "":
			e.remove_meta("eyes")
			if e.has_node("ClanTrait"):
				e.get_node("ClanTrait").queue_free()
		print("SO %s yasarken goz=%s teknik=%s | edo goz=%s klan=%s teknik=%s chakra=%.0f" % [k, gz, js, e.get_meta("eyes", {}), e.has_node("ClanTrait"), e.arch.get("jutsu", []), e.max_chakra])
		i += 1
	for q in 3:
		_dus(60, Vector3(-6 + q * 6, 0, -14), "", 200.0)
	await _t(30.0)
	for ad in say:
		print("SO 30 sn atilan %s: %s" % [ad, say[ad]])
