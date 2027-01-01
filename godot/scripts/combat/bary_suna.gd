extends "res://scripts/combat/kuyruk_mod.gd"
## Shukaku'nun Baryon'u: omuzdan inen tek dev kum kuyruğu. Basılı tut: kuyruk çöl dalgası gibi yükselir, önündeki yere üç kez iner;
## her inişin çakıldığı yerde kum cama döner (kırılana dek durur). Zayıflığı su: ıslak kum camlaşmaz.
const ARA_ := 0.30
var _n := 1
var _v := -1

func ger() -> bool:
	T_VUR = 0.22
	return _gerdir([C.t(0.0, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT), C.t(0.34, 0.60, 30, -12, C.R_SKY, C.L_LOW, F.SHIFT), C.t(60.0, 0.75, 38, -18, C.R_SKY, C.L_LOW, F.SHIFT)], "th_sand", 0.65)


func vur(dmg: float) -> void:
	guc = clampf(et / GER_MAX, 0.0, 1.0)
	_n = 1 + int(guc * 2.01)
	_v = -1
	T_TUT = _n * ARA_ + 0.25
	var L := [C.t(0.0, 0.70, 34, -14, C.R_SKY, C.L_LOW, F.SHIFT)]
	for i in _n:
		L.append(C.t(T_VUR + i * ARA_, 0.85, -22 if i % 2 == 0 else 22, 34, C.R_GROUND if i % 2 == 0 else C.R_SKY, C.L_BACK, F.STEPIN))
		L.append(C.t(T_VUR + i * ARA_ + 0.16, 0.55, 10, -4, C.R_SKY, C.L_LOW, F.SHIFT))
	L.append(C.t(T_VUR + _n * ARA_ + 0.45, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT))
	_savur(dmg, L, T_VUR + _n * ARA_ + 0.45)


func _hedef_yer(i: int) -> Vector3:
	return one(1.9 + i * 1.25)


func _kare(_dt: float) -> void:
	if evre == 1:
		var tt := Vector3(sin(t * 40.0), cos(t * 36.0), 0) * 0.02 * guc
		hedef4.append(egri([Vector3.ZERO, Vector3(-0.10, -0.25, -0.45), Vector3(-0.35, 0.10, -0.95), Vector3(-0.40, 0.75, -1.10), Vector3(-0.20, 1.35, -0.75) + tt, Vector3(0.05, 1.55, -0.15) + tt, Vector3(0.12, 1.25, 0.30) + tt * 1.5]))
		oran4 = 7.0
	elif evre in [2, 3]:
		var z := et - T_VUR if evre == 2 else et
		var i := clampi(int(floor((z + 0.12) / ARA_)), 0, _n - 1)
		var a := z - i * ARA_
		var h := tablo(_hedef_yer(i))
		if a > 0.12 and i < _n - 1:
			h = Vector3(h.x + 0.4, 1.3, 0.4)   # yeniden kalkar
		oran4 = 36.0 if a < 0.12 else 14.0
		hedef4.append(egri([Vector3.ZERO, Vector3(0.05, 0.15, -0.40), Vector3(0.12, 0.85, -0.30), Vector3(0.08, 1.15, 0.45), h.lerp(Vector3(0, 0.7, 0.9), 0.45) + Vector3(0, 0.35, 0), h + Vector3(0, 0.12, -0.15), h]))
		if evre == 3:
			while _v < _n - 1 and et >= (_v + 1) * ARA_:
				_v += 1
				_in(_v)


func _in(i: int) -> void:
	var at := _hedef_yer(i)
	var son := i == _n - 1
	var r := 1.35 + 0.35 * i + 0.5 * guc
	vurus(at + Vector3.UP * 0.6, r, {"dmg": hasar * (0.55 if son else 0.40), "knock": 13.0 if son else 4.0, "launch": 6.0 if son else 2.5, "element": "doton", "hitstop": 0.08})
	Sfx.play("th_sand", at, 0.75 - 0.08 * i)
	Sfx.play("hit_heavy", at, 0.8)
	var SG = LazyFx.g("SunaGarasu")
	SG.Carpma.koy(who, at, r, 0.5 + 0.5 * guc, catlak < 0.5)
	var ps := _kum(260 + 120 * i, 1.3, true)
	ps.direction = Vector3.UP
	ps.spread = 60.0
	ps.initial_velocity_min = 1.5
	ps.initial_velocity_max = 6.5 + i
	ps.scale_amount_max = 2.6
	who.get_parent().add_child(ps)
	ps.global_position = at + Vector3.UP * 0.05
	ps.emitting = true
	who.get_tree().create_timer(2.0).timeout.connect(ps.queue_free)
	sars(0.30 + 0.12 * i)
	if catlak < 0.5:
		SG.Diken.koy(who, at, r, hasar * 0.16)


func _carp() -> void:   # inişler _kare içinde sırayla
	pass
