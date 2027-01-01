extends Node
## Çekirdek dövüş kuralları (1-7), boş alanda: kurallar tek tek + iki yapay zekâ düellosu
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
	# 1 dinlenme
	pl.chakra = 0.0
	pl._dov = false
	Input.action_press("charge")
	await _w(3.0)
	_s("dinlenme", pl.chakra > pl.max_chakra * 0.18, "%.0f/%.0f" % [pl.chakra, pl.max_chakra])
	pl.fight_until = Game.now() + 4.0
	await _w(0.8)
	var c0: float = pl.chakra
	await _w(1.5)
	_s("dovuste_dolmaz", pl.chakra - c0 < 2.0 and pl.combat.action != "charge", "%.2f" % (pl.chakra - c0))
	Input.action_release("charge")
	# 3 sayaç
	var kalan := 0
	for id in Data.jutsu:
		if not Data.jutsu[id] is Dictionary:
			continue
		var j: Dictionary = Data.jutsu[id]
		if not j.has("bijuu") and String(j.get("virtual", "")) == "" and Combat.jutsu_cd(j) > 0.0:
			kalan += 1
	_s("sayac_yok", kalan == 0, kalan)
	# 4 candan
	pl.hp = pl.max_hp
	pl.chakra = 5.0
	Combat.chakra_ode(pl, 25.0)
	_s("candan_yakar", pl.chakra == 0.0 and pl.hp < pl.max_hp and pl.hp > 1.0, "%.0f/%.0f" % [pl.hp, pl.max_hp])
	pl.hp = pl.max_hp
	pl.chakra = pl.max_chakra
	# 5 denge, okuma, tutuş
	var e = _mk(0, Vector3(0, 0, -2.0))
	e.set_physics_process(false)
	var n := 0
	while not Combat.acik(e) and n < 12:
		Combat._combo_break(pl, e, {"melee": true, "kind": "light"})
		n += 1
	_s("tekrar_okunur", n > 4, "ayni adimla %d vurus" % n)
	_temiz(e)
	n = 0
	while not Combat.acik(e) and n < 12:
		pl.combat.step = n
		Combat._combo_break(pl, e, {"melee": true, "kind": "light"})
		n += 1
	pl.combat.step = 0
	_s("denge_kirilir", n >= 3 and n <= 4, "farkli adimla %d vurus" % n)
	_temiz(e)
	e.guarding = true
	e.state = "guard"
	var h0: float = e.hp
	_s("tutus_blogu_yener", Combat.tutus(pl, e) and not e.guarding and e.hp < h0)
	_s("tutus_bloksuza_islemez", not Combat.tutus(pl, e))
	# 7 tek darbe
	_temiz(e)
	e.statuses.clear()
	e.state = "chase"
	e.chakra = e.max_chakra
	e.facing = pl.facing + PI
	e.global_position = pl.global_position + pl.face_dir() * 3.0
	e.rotation = Vector3.ZERO
	e.level = int(Combat.power_of(pl))
	var hazir: float = Combat.cap_one_shot(e, {"dmg": e.max_hp * 5.0, "attacker": pl})["dmg"] / e.max_hp
	e.set_meta("acik_ms", Time.get_ticks_msec() + 5000)
	var ac: float = Combat.cap_one_shot(e, {"dmg": e.max_hp * 5.0, "attacker": pl})["dmg"] / e.max_hp
	_s("dengi_tek_atmaz", hazir <= 0.61 and ac > 1.0, "hazir %.2f acik %.2f" % [hazir, ac])
	var st0: float = e.stamina
	Combat.dev_izle(e, {})
	await _w(5.3)
	_s("iska_yorar", e.stamina < st0 - 20.0, "%.0f -> %.0f" % [st0, e.stamina])
	e.queue_free()
	# iki yapay zekâ düellosu
	for tur in 4:
		_duello(tur)
	await _w(42.0)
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
	var t := 0.0
	var oz := ""
	while t < 40.0 and is_instance_valid(a) and is_instance_valid(b) and not a.dead and not b.dead:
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
			var y: bool = Combat.acik(x)
			if y and not ac0[i]:
				say["acik"] += 1
			ac0[i] = y
		oz = "guc %s/%s can %.2f/%.2f chakra %.2f/%.2f" % [a.level, b.level, a.hp / a.max_hp, b.hp / b.max_hp, a.chakra / a.max_chakra, b.chakra / b.max_chakra]
	print("DUELLO %d sure=%.1f %s %s" % [tur, t, say, oz])
	for x in [a, b]:
		if is_instance_valid(x):
			x.queue_free()
