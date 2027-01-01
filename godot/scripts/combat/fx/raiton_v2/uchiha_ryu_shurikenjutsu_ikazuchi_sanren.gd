extends RefCounted
## Uchiha Ryū Shurikenjutsu "Ikazuchi": Sanren v2 (Raiton rehberi kart 043): üç ardışık elektrikli şuriken. Palet J (silah).
## Oynanış eskisiyle birebir (raiton_g15.ikazuchi_sanren): menzil 30, meşguliyet 0.6, nişan atış anında (_aim_tt), 0 / 0.11 / 0.22 sn
## çıkış, yön sapması -0.55 / 0.55 / 0 rad + yukarı 0.05 / 0.05 / 0.12, hız 34, ömür 1.8, hasar 0.4 (vuruş 3, sersemletme 0.45),
## güdüm 5.0, kendi ekseninde dönüş 30 rad/sn, el hareketi throw / slash_a / throw.
## Görsel: plan/blender/raiton/v2/uchiha_ryu_shurikenjutsu_ikazuchi_sanren.py → data/fx_<id>.bin.
## Her şuriken: metal silüet (ışık alan 3 ton) + kesici kenarı saran ince akım; kendi art izi dünyada kalır ve incelir (öncekine bağlanmaz);
## isabette bağımsız üçgen kıvılcım ve metal tıkı.

const ID := "uchiha_ryu_shurikenjutsu_ikazuchi_sanren"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const METAL := ["A9BCCB", "4F6578", "1E2A36"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 30.0)
	pj.busy(c, 0.6)
	var aim: Vector3 = pj._aim_tt(c, t, tt, Jutsu._hand(c))
	var vs := sqrt(maxf(1.0, VFX.yog))
	for k in 3:
		var hb := {"c": c, "tt": tt}
		pj.after(k * 0.11, func():
			var cc = hb["c"]
			var tt2 = hb["tt"] if is_instance_valid(hb["tt"]) else null
			if not is_instance_valid(cc):
				return
			pj.anim(cc, ["throw", "slash_a", "throw"][k], 2.2)
			var d: Vector3 = aim.rotated(Vector3.UP, [-0.55, 0.55, 0.0][k]) + Vector3.UP * [0.05, 0.05, 0.12][k]
			var root := _suriken(v, vs, k)
			var from: Vector3 = Jutsu._hand(cc)
			var pr = pj.shot(cc, from, d.normalized(), 34.0, root, pj.inf(cc, ID, 0.4, {"knock": 3.0, "element": "raiton", "stun": 0.45}), tt2, false, 1.8)
			pr.on_hit = func(p: Vector3, h) -> void:
				_ucgen(v, p, pr.vel, vs, h)
			pr.homing_turn = 5.0
			pr.spin = Vector3(0, 30, 0)
			var st := {"iz": 0.0, "n": 0}
			pr.on_tick = func(p, dt: float) -> void:
				st["iz"] += dt
				if st["iz"] > 0.03 and O.kamera_uzak(p.global_position) < 45.0:
					st["iz"] = 0.0
					st["n"] += 1
					_iz(v, p, vs, st["n"])
			Sfx.play("throw_kunai", cc.global_position, 1.3)
			Sfx.play("clink", from, 1.25 + 0.15 * k, 0.55))


## Şuriken: metal (yatay) + kenar akımı; ilk 0.06 sn kenar akımı kökten uca yürür (bilekten çıkış)
static func _suriken(v: Dictionary, vs: float, k: int) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.scale = Vector3.ONE * vs * 1.15
	kok.add_child(g)
	var m := O.mi(v, "sert_metal", O.govde(METAL))
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	g.add_child(m)
	var kn := O.mi(v, "kenar", O.simsek("J", 1.7), {"titre": 0.006, "sik": 24.0, "yuru": 0.0, "evre": k * 3.0})
	g.add_child(kn)
	var kn_kutu := [kn]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(_gecici(kok), 0.08, func(x: float):
		var kn_can = VFX.canli(kn_kutu)
		if is_instance_valid(kn_can):
			kn_can.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.05))
	if k == 0:
		O.isik(kok, 0.9, 3.0, Color(0.5, 0.82, 1.0))
	return kok


## surec için kökün altında geçici düğüm (kök silinmesin)
static func _gecici(kok: Node3D) -> Node:
	var n := Node.new()
	kok.add_child(n)
	return n


## Art iz: şurikenin arkasında hız yönünde kısa kırık çizgi, dünyada kalır; 0.14 sn'de incelip söner (ilkinin izi incelir, öbürü kendi merkezinde)
static func _iz(v: Dictionary, p: Projectile, vs: float, n: int) -> void:
	var dir: Vector3 = p.vel
	if dir.length() < 0.1:
		return
	var iz := O.mi(v, "iz", O.simsek("J", 1.3), {"titre": 0.012, "sik": 26.0, "evre": float(n)})
	O.sahne().add_child(iz)
	iz.global_transform = Transform3D(Basis.looking_at(dir.normalized(), Vector3.UP if absf(dir.normalized().y) < 0.98 else Vector3.RIGHT).scaled(Vector3.ONE * vs), p.global_position)
	O.surec(iz, 0.14, func(x: float):
		var u := x / 0.14
		iz.set_instance_shader_parameter("guc", 1.0 - 0.8 * u)
		iz.set_instance_shader_parameter("sonum", u))


## İsabet: kendi yerinde üçgen kıvılcım (temasa dönük, açılıp kapanır) + kısa metal kıvılcım + tık
static func _ucgen(v: Dictionary, p: Vector3, vel: Vector3, vs: float, h) -> void:
	Sfx.play("clink", p, 1.4 + randf() * 0.2, 0.8)
	Sfx.play("zap", p, 1.7, 0.45)
	var n := -vel.normalized() if vel.length() > 0.1 else Vector3.UP
	var u := O.mi(v, "ucgen", O.simsek("J", 2.0), {"titre": 0.015, "sik": 30.0, "yuru": 0.0})
	O.sahne().add_child(u)
	var yan := n.cross(Vector3.UP if absf(n.y) < 0.95 else Vector3.RIGHT).normalized()
	u.global_transform = Transform3D(Basis(yan, n, yan.cross(n)).orthonormalized().rotated(n, randf() * TAU), p + n * 0.05)
	var s0 := vs * (1.0 if h is Node3D else 0.8)
	O.surec(u, 0.22, func(x: float):
		var a := clampf(x / 0.04, 0.0, 1.0)
		u.scale = Vector3.ONE * s0 * (0.4 + 0.6 * a) * (1.0 - 0.3 * clampf((x - 0.08) / 0.14, 0.0, 1.0))
		u.set_instance_shader_parameter("yuru", a * 1.05)
		u.set_instance_shader_parameter("sonum", clampf((x - 0.07) / 0.15, 0.0, 1.0)))
	if O.kamera_uzak(p) < 30.0:
		var kv := O.kivilcim(6, 0.05, n, 60.0, 3.0, 7.0, ["EDFAFF", "6AD4FF"])
		O.sahne().add_child(kv)
		kv.global_position = p
		kv.get_tree().create_timer(0.5).timeout.connect(kv.queue_free)
