extends "res://tests/dbg_soen.gd"
func _slot_at(jid: String, sure: float) -> Dictionary:
	var c = pl.combat
	c.cooldowns.clear()
	pl.chakra = pl.max_chakra
	Game.profile["slots"][0] = jid
	var ch: float = pl.chakra
	_tus("slot1", true)
	await _w(sure)
	_tus("slot1", false)
	await _w(1.2)
	var r := {"cd": snappedf(c.cooldowns.get(jid, 0.0), 0.1), "bedel": int(ch - pl.chakra), "boy": snappedf(float(pl.get_meta("yogurma", 0.0)), 0.01)}
	await _w(1.0)
	return r
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "kumo", "element": "katon", "hair_style": "s1" if "m" == "m" else "f1", "hair": Color(0.2, 0.13, 0.08), "top": Color(0.3, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.25), "eyes": Color(0.3, 0.2, 0.1), "eye": Color(0.3, 0.2, 0.1)}
	main._start_new_game()
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(2.5)
	Hud.close_dialog()
	print("DN sandbox=%s" % Game.has_meta("sandbox"))
	Game.remove_meta("sandbox")
	var St = LazyFx.g("Stats")
	var M = LazyFx.g("Mastery")
	var P: Dictionary = Game.profile
	P.get_or_add("mastery", {})
	P.get_or_add("flags", {})
	for guc in [40.0]:
		for k in M.NAMES: P["mastery"][k] = St.npc_avg_mastery(guc)
		P["mastery"]["chakra"] = St.npc_chakra_mastery(guc)
		var s := "DN guc %d:" % guc
		for jid in ["henge", "katon_hosenka_no_jutsu", "katon_goukakyuu", "katon_goka_mekkyaku", "tengai_shinsei"]:
			if not Data.jutsu.has(jid): continue
			P["jcast"] = {}
			var a: float = Combat.jutsu_cd(Data.jutsu[jid], pl)
			P["jcast"] = {jid: 500}
			s += "  %s(%d) yeni %.0f / usta %.0f sn, bedel %.0f" % [jid.left(16), Data.jutsu[jid]["tier"], a, Combat.jutsu_cd(Data.jutsu[jid], pl), PlayerCombat.jutsu_cost(Data.jutsu[jid])]
		print(s)
		s = "DN   havuz / dolum dovuste / sakin:"
		for cl in ["none", "hatake", "uchiha", "uzumaki", "senju", "hoshigaki"]:
			P["clan"] = cl
			var u: float = M.get_v(P, "chakra")
			s += "  %s %.0f / %.1f / %.1f" % [cl, St.max_chakra(P), St.chakra_dolum(u, cl, cl == "senju", 0.0), St.chakra_dolum(u, cl, cl == "senju", 60.0)]
		print(s)
		P["clan"] = "uchiha"
		P["flags"]["senju_cells"] = true
		s = "DN   uchiha + senju hucresi %.0f" % St.max_chakra(P)
		P["flags"].erase("senju_cells")
		print(s)
	for k in M.NAMES: P["mastery"][k] = 40.0
	P["clan"] = "none"
	for b in ["", "shukaku", "isobu", "kurama"]:
		var s2 := "DN jin %s:" % b
		for tr in [50.0]:
			P["jinchuriki"] = b
			if b != "": TailedBeasts.beasts()[b] = {"state": "sealed_player", "trust": tr, "bas": true}
			await _w(0.7)
			s2 += "  guven %.0f havuz %.0f dolum x%.2f" % [St.jin_of(P)[1], pl.max_chakra, pl._jin_dol]
		print(s2)
	P["jinchuriki"] = ""
	await _w(0.7)
	pl.apply_profile_stats()
	pl.max_chakra = 900.0
	var gk := "katon_goukakyuu"
	P["learned"].append(gk)
	P["jcast"] = {}
	print("DN yeni, kisa ", await _slot_at(gk, 0.1))
	print("DN yeni, basili 4 sn ", await _slot_at(gk, 4.0))
	P["jcast"] = {gk: 25}
	print("DN hakim, basili 4 sn ", await _slot_at(gk, 4.0))
	P["jcast"] = {gk: 500}
	print("DN usta, kisa ", await _slot_at(gk, 0.1))
	var c0: int = P["jcast"][gk]
	pl.combat.begin_cast(gk)
	await _w(1.0)
	print("DN beklerken ikinci atis engellendi=%s kalan=%.1f" % [P["jcast"][gk] == c0, pl.combat.cooldowns.get(gk, 0.0)])
	pl.chakra = 0.0
	pl.fight_until = 0.0
	for i in 6:
		print("DN dolum t=%d chakra=%.0f sakin=%.1f" % [i, pl.chakra, pl._sakin])
		await _w(1.0)
	_tus("charge", true)
	var h: float = pl.chakra
	await _w(1.0)
	print("DN C basili 1 sn: +%.1f eylem=%s" % [pl.chakra - h, pl.combat.action])
	_tus("charge", false)
	await _w(0.3)
	var e = _dus(1.6, true)
	e.arch["guard"] = 0.0
	await _w(0.2)
	pl.chakra = 100.0
	Combat.hit_sphere(pl, e.global_position + Vector3.UP, 0.9, {"dmg": 5.0, "melee": true, "kind": "light"})
	print("DN dUz vurus chakra +%.1f" % (pl.chakra - 100.0))
	for lv in [10, 40, 80, 150]:
		e.level = lv
		print("DN dusman guc %d: gokakyu cd %.0f boy %.2f havuz %.0f" % [lv, Combat.jutsu_cd(Data.jutsu[gk], e), Combat.ustalik_boy(e, gk), 80.0 + e._npc_chakra_mastery_cached() * 7.0])
	print("SO BITTI")
	get_tree().quit()
