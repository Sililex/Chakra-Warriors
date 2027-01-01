extends Node
## Güç dövüşten + büyük zafer + liderin Susanoo'ya cevabı (boş alanda)
var main: Node
var pl

func _s(ad: String, ok: bool, ek = "") -> void:
	print("DOVUS %s %s %s" % ["GECTI" if ok else "KALDI", ad, str(ek)])

func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout

func _mk(i: int, off: Vector3) -> Enemy:
	var a = Enemy.archetype("rogue", i)
	a["respawn"] = false
	var e = Enemy.new()
	e.setup(a)
	main.add_child(e)
	var p = pl.global_position + off
	p.y = Game.ground_height(p.x, p.z)
	e.global_position = p
	e.home = p
	return e

func _temiz(n: Node) -> void:
	for m in ["denge", "acik_ms", "okuma"]:
		if n.has_meta(m):
			n.remove_meta(m)

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "top": Color(0.2, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.25), "hair": Color(0.3, 0.2, 0.1), "eye": Color(0.2, 0.2, 0.2), "skin": Color(0.9, 0.75, 0.6), "village": "konoha"}
	main._start_new_game()
	pl = main.player
	await _w(2.0)
	if Interiors.inst and Interiors.inst.has_method("exit"):
		Interiors.inst.exit()
	await _w(1.5)
	var M = LazyFx.g("Mastery")
	var pr: Dictionary = Game.profile
	pr["mastery"] = {}
	for k in ["ninjutsu", "taijutsu", "chakra", "dayaniklilik"]:
		pr["mastery"][k] = 100.0
	M.refresh_level(pr)
	# kazanç: rakipsiz / zayıf / dengi / güçlü
	var art := []
	for lv in [0, 40, 100, 150]:
		M._rakip_t = -99.0
		if lv > 0:
			M.rakip_gor(float(lv))
		var v0: float = pr["mastery"]["ninjutsu"]
		M.gain(pr, "ninjutsu", 1.0)
		art.append(snappedf(float(pr["mastery"]["ninjutsu"]) - v0, 0.001))
	_s("kazanc_rakibe_gore", art[0] < art[2] * 0.1 and art[1] < art[2] * 0.2 and art[3] > art[2] * 1.2, "kukla/zayif/dengi/guclu %s" % [art])
	# gerçek vuruş rakibi kaydediyor mu
	var e = _mk(0, Vector3(0, 0, -3.0))
	e.set_physics_process(false)
	e.level = 90
	M._rakip_t = -99.0
	e.take_hit({"dmg": 1.0, "melee": true, "kind": "light", "attacker": pl})
	_s("vurus_rakibi_yazar", absf(M._rakip_lv - 90.0) < 1.0 and Game.now() - M._rakip_t < 2.0, M._rakip_lv)
	# zafer: ilk kez sıçratır, ikincide ve zayıf rakipte işlemez
	var g0: int = M.power(pr)
	M.zafer(pr, "deneme:kage", 130.0)
	var g1: int = M.power(pr)
	M.zafer(pr, "deneme:kage", 130.0)
	M.zafer(pr, "deneme:zayif", 20.0)
	_s("buyuk_zafer", g1 > g0 and M.power(pr) == g1, "%d -> %d" % [g0, g1])
	# liderin çekişi: yakında tutar, uzakta boşa çıkar
	var A = load("res://scripts/core/world_akatsuki.gd")
	A.duel = e
	e.statuses.clear()
	for tur in 2:
		pl.max_chakra = 500.0
		pl.chakra = 500.0
		Buffs.add("susanoo", 30.0, {})
		Combat.set_shield(pl, "susanoo", 1000.0, false)
		e.state = "chase"
		e.global_position = pl.global_position + Vector3(0, 0, -5.0)
		A._cekis_t = 0.0
		A._duel_cekis()
		if tur == 1:
			e.global_position = pl.global_position + Vector3(0, 0, -30.0)
		await _w(1.6)
		var sh: Dictionary = (pl.get_meta("shields", {}) as Dictionary).get("susanoo", {})
		var kalkan: float = float(sh.get("hp", -1.0))
		if tur == 0:
			_s("lider_ceker", pl.chakra < 460.0 and kalkan < 750.0, "chakra %.0f kalkan %.0f" % [pl.chakra, kalkan])
		else:
			_s("uzaklasinca_bosa", pl.chakra > 480.0 and kalkan > 900.0, "chakra %.0f kalkan %.0f" % [pl.chakra, kalkan])
	A.duel = null
	print("DOVUS BITTI")
	get_tree().quit()
