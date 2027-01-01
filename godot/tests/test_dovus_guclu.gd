extends Node
## Çekirdek dövüş kuralları (1-7), boş alanda: kurallar tek tek + iki yapay zekâ düellosu
var main: Node
var biten := 0
var pl

func _s(ad: String, ok: bool, ek = "") -> void:
	print("DOVUS %s %s %s" % ["GECTI" if ok else "KALDI", ad, str(ek)])

func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout

func _mk(i: int, off: Vector3) -> Enemy:
	var a = Enemy.archetype("rogue", i)
	a["level"] = 120
	a["respawn"] = false
	var e = Enemy.new()
	e.setup(a)
	main.add_child(e)
	var dl: Array = (e.arch.get("jutsu", []) as Array).filter(func(q): return Combat.dev_teknik(Data.jutsu.get(q, {})))
	e.max_hp = LazyFx.g("Stats").ninja_hp(120)
	e.hp = e.max_hp
	print("KISI guc ", e.level, " can ", e.max_hp, " chakra ", e.max_chakra, " dev ", dl)
	var p = pl.global_position + off
	p.y = Game.ground_height(p.x, p.z)
	e.global_position = p
	e.home = p
	return e

func _temiz(n: Node) -> void:
	for m in ["denge", "acik_ms", "okuma"]:
		if n.has_meta(m):
			n.remove_meta(m)

class ErrCount extends Logger:
	var mx := Mutex.new()
	var counts := {}
	func _log_error(function: String, file: String, line: int, code: String, rationale: String, _en: bool, error_type: int, bts: Array[ScriptBacktrace]) -> void:
		var msg := rationale if rationale != "" else code
		var lam := msg.contains("Lambda capture")
		if not lam and error_type != ERROR_TYPE_SCRIPT:
			return
		var where := "%s:%d %s" % [file.get_file(), line, function]
		for bt in bts:
			if bt.get_frame_count() > 0:
				where = "%s:%d %s" % [bt.get_frame_file(0).get_file(), bt.get_frame_line(0), bt.get_frame_function(0)]
				break
		if lam and (where.begins_with("clan_jutsu") or where.begins_with("alet_kit")):
			where += " <- " + str(Engine.get_meta("lam_cur", "?"))
		var key := ("LAMBDA " if lam else "SCRIPT " + msg.substr(0, 60) + " ") + where
		mx.lock()
		counts[key] = int(counts.get(key, 0)) + 1
		mx.unlock()


var errs := ErrCount.new()


func _ready() -> void:
	OS.add_logger(errs)
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "top": Color(0.2, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.25), "hair": Color(0.3, 0.2, 0.1), "eye": Color(0.2, 0.2, 0.2), "skin": Color(0.9, 0.75, 0.6), "village": "konoha"}
	main._start_new_game()
	pl = main.player
	await _w(2.0)
	if Interiors.inst and Interiors.inst.has_method("exit"):
		Interiors.inst.exit()
	await _w(1.5)
	# oyuncunun gerçek dev teknik atışı + candan yakma onayı
	Game.profile["skills"] = Game.profile.get("skills", [])
	for d in ["ninjutsu", "chakra", "katon", "taijutsu"]:
		LazyFx.g("Mastery").gain(Game.profile, d, 400.0)
	pl.apply_profile_stats()
	var dev_id := ""
	dev_id = "katon_enshin_bakuha"
	pl.chakra = pl.max_chakra
	pl.combat.begin_cast(dev_id)
	_s("dev_hazirlik", pl.combat.action == "cast" and pl.combat.cast_time >= 1.19, "%s %.2f sn" % [dev_id, pl.combat.cast_time])
	await _w(1.5)
	pl.combat.action = ""
	pl.chakra = 0.0
	pl.hp = pl.max_hp
	pl.combat.begin_cast(dev_id)
	var ilk: String = pl.combat.action
	pl.combat.begin_cast(dev_id)
	_s("candan_onayli", ilk != "cast" and pl.combat.action == "cast" and pl.hp < pl.max_hp, "%.0f/%.0f" % [pl.hp, pl.max_hp])
	await _w(2.5)
	for tur in 4:
		_duello(tur)
	var bek := 0.0
	while biten < 4 and bek < 36.0:
		await _w(0.5)
		bek += 0.5
	for k in errs.counts:
		print("HATASAY %d %s" % [errs.counts[k], k])
	print("DOVUS BITTI")
	get_tree().quit()


func _duello(tur: int) -> void:
	var yer := Vector3(60.0 + 70.0 * (tur % 2), 0, -60.0 + 120.0 * (tur / 2))
	var a = _mk(tur, yer + Vector3(0, 0, -5))
	var b = _mk(tur + 4, yer + Vector3(0, 0, 5))
	b.team = "player"
	var say := {"cast": 0, "attack": 0, "guard": 0, "acik": 0, "dev": 0}
	var son := ["", ""]
	var ac0 := [false, false]
	var olc := {"savur": 0, "degen": 0, "denge_max": 0, "uzak": 0.0, "n": 0, "yakin_can": 0.0, "uzak_can": 0.0}
	var sure_d := {}
	var hp0 := [1.0, 1.0]
	var sw0 := [false, false]
	var hb0 := [0.0, 0.0]
	var t := 0.0
	var bas := Time.get_ticks_msec()
	var oz := ""
	while Time.get_ticks_msec() - bas < 32000 and is_instance_valid(a) and is_instance_valid(b) and not a.dead and not b.dead:
		a.target = b
		b.target = a
		await _w(0.05)
		t += 0.05
		if not is_instance_valid(a) or not is_instance_valid(b):
			break
		var ab := [a, b]
		for i in 2:
			var x = ab[i]
			if x.state != son[i]:
				son[i] = x.state
				if say.has(x.state):
					say[x.state] += 1
				if x.state == "cast" and Combat.dev_teknik(Data.jutsu.get(String(x.get_meta("cast_id", "")), {})):
					say["dev"] += 1
			var sw: bool = bool(x.get_meta("swung", false)) and x.state == "attack"
			if sw and not sw0[i]:
				olc["savur"] += 1
			sw0[i] = sw
			var hb: float = float(x.get_meta("hit_by_t", 0.0))
			if hb != hb0[i]:
				olc["degen"] += 1
				hb0[i] = hb
			var hal: String = x.state
			if x.has_status("stun") or x.has_status("bind") or x.has_status("frozen"):
				hal = "sersem"
			sure_d[hal] = int(sure_d.get(hal, 0)) + 1
			var hr: float = x.hp / x.max_hp
			if hr < hp0[i]:
				olc["yakin_can" if ab[1 - i].state == "attack" else "uzak_can"] += hp0[i] - hr
			hp0[i] = hr
			olc["denge_max"] = maxi(olc["denge_max"], int(Combat.denge(x)))
			var y: bool = Combat.acik(x)
			if y and not ac0[i]:
				say["acik"] += 1
			ac0[i] = y
		olc["uzak"] += a.global_position.distance_to(b.global_position)
		olc["n"] += 1
		oz = "guc %s/%s can %.2f/%.2f chakra %.2f/%.2f" % [a.level, b.level, a.hp / a.max_hp, b.hp / b.max_hp, a.chakra / a.max_chakra, b.chakra / b.max_chakra]
	biten += 1
	olc["uzak"] = snappedf(olc["uzak"] / maxf(1.0, olc["n"]), 0.1)
	print("DUELLO %d sure=%.1f %s %s %s" % [tur, t, say, oz, olc])
	for k in sure_d:
		sure_d[k] = int(round(100.0 * sure_d[k] / maxf(1.0, olc["n"] * 2.0)))
	print("VAKIT %d %s" % [tur, sure_d])
	for x in [a, b]:
		if is_instance_valid(x):
			x.queue_free()
