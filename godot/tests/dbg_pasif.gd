extends Node
## Pasif kaçak ninja: sıra sayacı dolu kalınca ne olur (A: boş sayaç, B: ışınlanınca donan düşmanlar, C: B'den sonra yeni ninja)
var main: Node
var pl

func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout

func _mk(i: int, off: Vector3, lv := 12) -> Enemy:
	var a: Dictionary = Enemy.archetype("rogue", i)
	a["respawn"] = false
	a["level"] = lv
	var e := Enemy.new()
	e.setup(a)
	main.add_child(e)
	var p: Vector3 = pl.global_position + off
	p.y = pl.global_position.y + 0.1
	e.global_position = p
	e.home = p
	return e

func _yalniz(e: Enemy) -> void:
	for f in get_tree().get_nodes_in_group("fighters"):
		if f != pl and f != e:
			f.remove_from_group("fighters")
	if e.target != pl:
		e.target = pl
		if e.state == "idle":
			e.state = "chase"

func _gor(e: Enemy) -> void:   # oyuncuyu fark etmiş: dövüş başlamış
	e.set_meta("no_stealth", true)
	e.target = pl
	e.state = "chase"

func _sira() -> int:
	return int(Enemy._tok.get(pl.get_instance_id(), 0))

## sn boyunca izler: kaç saldırı, oyuncunun yediği hasar, dönüş açısı; vur = yarım saniyede bir oyuncudan düz vuruş
func _izle(ad: String, e: Enemy, sn: float, vur: bool) -> void:
	var t := 0.0
	var sal := 0
	var son := ""
	var aci := 0.0
	var onceki := 0.0
	var yenen := 0.0
	var verilen := 0.0
	var vurus := 0
	var isabet := 0
	var vt := 0.0
	var durum := {}
	var uzak := 0.0
	var yakin := 0.0
	var blok := 0
	pl.hp = pl.max_hp
	while t < sn and is_instance_valid(e) and not e.dead:
		await get_tree().physics_frame
		var dt: float = get_physics_process_delta_time()
		t += dt
		_yalniz(e)
		if e.state != son:
			son = e.state
			if son == "attack":
				sal += 1
		durum[son] = float(durum.get(son, 0.0)) + dt
		yenen += maxf(0.0, pl.max_hp - pl.hp)
		pl.hp = pl.max_hp
		var v: Vector3 = e.global_position - pl.global_position
		var a := atan2(v.x, v.z)
		uzak = maxf(uzak, v.length())
		if t > 0.1:
			aci += wrapf(a - onceki, -PI, PI)
		onceki = a
		if not vur:
			e.hp = e.max_hp
		vt -= dt
		yakin += dt if v.length() < 2.6 else 0.0
		if vur and vt <= 0.0:
			vt = 0.5
			vurus += 1
			var h0: float = e.hp
			Combat.hit_sphere(pl, e.global_position + Vector3.UP, 1.0, {"dmg": 12.0, "knock": 1.0, "kind": "light", "melee": true})
			if e.guarding:
				blok += 1
			if e.hp < h0:
				isabet += 1
				verilen += h0 - e.hp
			e.hp = e.max_hp
	print("PASIF %s | saldiri %d | oyuncunun yedigi %.0f | donus %.1f tur | vurus %d isabet %d hasar %.0f | dusman mi %s | sira %d | blok %d | dibinde %.1f sn | en uzak %.1f m | durum %s" % [ad, sal, yenen, absf(aci) / TAU, vurus, isabet, verilen,
		str(Combat.hostile(pl, e)) if is_instance_valid(e) else "-", _sira(), blok, yakin, uzak, str(durum)])

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "top": Color(0.2, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	pl = main.player
	await _w(2.0)
	if Interiors.inst and Interiors.inst.has_method("exit"):
		Interiors.inst.exit()
	await _w(1.5)
	var e := _mk(0, Vector3(0, 0, -6.0))
	_gor(e)
	print("PASIF ustalik %.2f sira siniri %d" % [e.skill, e._max_tokens()])
	await _izle("A bos sayac", e, 9.0, false)
	await _izle("A vurarak", e, 5.0, true)
	e.queue_free()
	await _w(0.4)
	print("PASIF A sonrasi sira %d" % _sira())
	# B: düşmanlar vururken uzağa ışınlan
	var yer: Vector3 = pl.global_position
	var es: Array = []
	for i in 6:
		es.append(_mk(i, Vector3(sin(i * 1.05), 0, cos(i * 1.05)) * 4.0, 45))
		_gor(es[i])
	var t0 := Game.now()
	while Game.now() - t0 < 14.0:
		await get_tree().physics_frame
		pl.hp = pl.max_hp
		for f in get_tree().get_nodes_in_group("fighters"):
			if f != pl and not f in es:
				f.remove_from_group("fighters")
		for x in es:
			x.hp = x.max_hp
			x.target = pl
		if _sira() >= (es[0] as Enemy)._max_tokens():
			break
	# üçü atılıp vururken aynı karede uzağa ışınlan
	for x in es:
		if is_instance_valid(x) and not x.dead and not x.has_token and _sira() < 3:
			x.target = pl
			x._lunge()
	var tutan := es.filter(func(x): return is_instance_valid(x) and x.has_token).size()
	print("PASIF B isinlanmadan once sira %d tutan %d" % [_sira(), tutan])
	var uz := yer + Vector3(420, 0, 0)
	uz.y = Game.ground_height(uz.x, uz.z) + 0.5
	pl.global_position = uz
	await _w(5.0)
	print("PASIF B 5 sn sonra sira %d | uzaktakiler %s" % [_sira(), str(es.map(func(x): return [x.state, x.has_token] if is_instance_valid(x) else "silindi"))])
	var y := _mk(1, Vector3(0, 0, -6.0), 45)
	print("PASIF C ustalik %.2f sinir %d can %.0f" % [y.skill, y._max_tokens(), y.max_hp])
	_gor(y)
	await _izle("C yeni ninja", y, 9.0, false)
	await _izle("C vurarak", y, 5.0, true)
	print("PASIF BITTI")
	get_tree().quit()
