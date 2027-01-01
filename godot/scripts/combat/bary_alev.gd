extends "res://scripts/combat/kuyruk_mod.gd"
## Matatabi'nin Baryon'u: iki büyük mavi alev. Basılı tut: alevler arkada birbirine sarılır, beden fırlar; hedefin içinden geçerken iki alev
## çapraz biçer, geçilen yol mavi ateşle yanar (yakıtı bitene / su dökülene dek). Zayıflığı su.
var _bas := Vector3.ZERO
var _yon := Vector3.FORWARD
var _uz := 4.0
var _vurdu_ := {}

func ger() -> bool:
	T_VUR = 0.12
	T_TUT = 0.42
	return _gerdir([C.t(0.0, 0.40, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT), C.t(0.28, 1.05, 0, 34, C.R_BACK, C.L_BACK, F.LOW), C.t(60.0, 1.20, 0, 42, C.R_BACK, C.L_BACK, F.LOW)], "fire", 1.25)


func vur(dmg: float) -> void:
	if not _savur(dmg, [C.t(0.0, 1.20, 0, 42, C.R_BACK, C.L_BACK, F.LOW), C.t(0.12, 0.75, 0, 40, C.R_BACK, C.L_BACK, F.STEPIN), C.t(0.26, 0.60, -20, 22, C.R_SPREAD, C.L_SPREAD, F.STEPIN),
			C.t(0.55, 0.85, 20, 20, C.R_SPREAD, C.L_SPREAD, F.LOW), C.t(0.95, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT)], 0.95):
		return
	kurban = rakip(4.0 + 4.0 * guc)
	_yon = ileri()
	_uz = 3.0 + 3.5 * guc
	if kurban != null:
		var v: Vector3 = kurban.global_position - who.global_position
		v.y = 0.0
		if v.length() > 0.2:
			_yon = v.normalized()
			_uz = minf(_uz + 1.0, v.length() + 1.8)
	_bas = who.global_position
	_vurdu_.clear()
	Sfx.play("fire", who.global_position, 0.8)


func _kare(dt: float) -> void:
	if evre == 1:   # ikisi arkada birbirine sarılır
		for k in NT:
			var L: Array = []
			for i in 7:
				var s := i / 6.0
				var a := s * 6.0 + k * PI + t * (3.0 + 6.0 * guc)
				L.append(Vector3(cos(a) * 0.30 * s, 0.25 * s + sin(a) * 0.30 * s, -1.75 * s))
			hedef4.append(egri(L))
		oran4 = 9.0
	elif evre in [2, 3]:
		var u := clampf((et + (T_VUR if evre == 3 else 0.0) - 0.06) / 0.24, 0.0, 1.0)
		if u > 0.0 and u < 1.0 and who is CharacterBody3D:   # duvara çarparsa durur
			var c: KinematicCollision3D = who.move_and_collide(_yon * (_uz / 0.24) * dt, true)
			if c == null or (c.get_collider() is Node and (c.get_collider() as Node).is_in_group("fighters")):
				who.global_position += _yon * (_uz / 0.24) * dt
			who.velocity.x = 0.0
			who.velocity.z = 0.0
			var y := Game.ground_height(who.global_position.x, who.global_position.z)
			if absf(who.global_position.y - y) < 1.2:
				who.global_position.y = maxf(who.global_position.y, y)
			_bic()
		oran4 = 34.0
		for k in NT:
			var sg := 1.0 if k == 0 else -1.0
			var a := lerpf(2.4, -0.7, u) * sg
			hedef4.append(egri([Vector3.ZERO, Vector3(sin(a) * 0.5, 0.0, cos(a) * 0.5), Vector3(sin(a - 0.3 * sg) * 1.0, 0.05 * sg - 0.1, cos(a - 0.3 * sg) * 1.0), Vector3(sin(a - 0.7 * sg) * 1.45, 0.15 * sg - 0.25, cos(a - 0.7 * sg) * 1.45), Vector3(sin(a - 1.1 * sg) * 1.7, 0.2 * sg - 0.35, cos(a - 1.1 * sg) * 1.7)]))


func _bic() -> void:
	for f in who.get_tree().get_nodes_in_group("fighters"):
		if f == who or not is_instance_valid(f) or f.is_dead() or _vurdu_.has(f.get_instance_id()) or not Combat.hostile(who, f):
			continue
		if f.global_position.distance_to(who.global_position) > 1.9:
			continue
		_vurdu_[f.get_instance_id()] = true
		for i in 2:   # her alev ayrı biçer
			var kim = f
			sonra(0.02 + 0.09 * i, func():
				if is_instance_valid(kim) and not kim.is_dead():
					vurus(kim.global_position + Vector3.UP * 0.9, 0.7, {"dmg": hasar * 0.5, "knock": 1.0 + 8.0 * i, "launch": 1.0 + 4.0 * i, "element": "katon", "burn": 2.0 + 2.0 * guc})
					Sfx.play("hit_heavy", kim.global_position, 1.0 + 0.2 * i)
					_duz_iz(kim.global_position + Vector3.UP, i == 1)
					sars(0.3))


func _duz_iz(at: Vector3, fin: bool) -> void:
	var ps: CPUParticles3D = LazyFx.g("Soen")._kivilcim(110 if fin else 34, 0.7, true)
	ps.spread = 65.0
	ps.initial_velocity_min = 1.0
	ps.initial_velocity_max = 6.0 if fin else 3.5
	ps.scale_amount_max = 2.4
	who.get_parent().add_child(ps)
	ps.global_position = at
	ps.emitting = true
	who.get_tree().create_timer(1.4).timeout.connect(ps.queue_free)


func _carp() -> void:   # geçilen yol yanar
	if catlak > 0.5:
		return
	sonra(0.20, func():
		var n := 2 + int(guc * 2.0)
		for i in n:
			LazyFx.g("Soen").MaviAtes.koy(who, _bas.lerp(who.global_position, (i + 0.5) / n), atan2(_yon.x, _yon.z), 1.1 + 0.5 * guc, hasar * 0.10))
