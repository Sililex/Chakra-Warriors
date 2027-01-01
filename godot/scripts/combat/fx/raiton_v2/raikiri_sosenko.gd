extends RefCounted
## Raikiri: Sōsenkō v2 (Raiton rehberi kart 046): iki avuçtan ardışık Raikiri saplaması. Palet E.
## Oynanış eskisiyle birebir (raiton_g14.raikiri_sosenko, Mangekyō tarzı): menzil 22, nişan (8 m yedek), meşguliyet 1.25, "cast";
## 0.36 sn'de hedefe atılma (mesafe - 1.4, önü açık kadar, en çok 22; 0.2 sn); 0.6 / 0.9 sn'de iki saplama ("cross" / "jab"):
## küre göğüs + ileri 1.3, r 2.0; ilk 0.4 (vuruş 0.5, sersemletme 0.6, durma 0.06), son 0.6 (vuruş 15, kaldırma 3, sersemletme 0.4,
## durma 0.1), ikisi de savunma deler; sonda sarsıntı 0.6.
## Görsel: plan/blender/raiton/v2/raikiri_sosenko.py → data/fx_raikiri_sosenko.bin.
## İki elde ayrı sıkışmış kesici (sağ 1.0 sn, sol 1.3 sn); atılmada yerde ikiz oluk; her saplama kendi yerinde kendi kamasını açar
## (iki vuruş tek patlamada birleşmez), ilk kama sönerken ikincisi açılır.

const ID := "raikiri_sosenko"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tgn = Jutsu._tg(c, t, 22.0)
	var aim = MsArts._aim_fn(c, tgn, 8.0)
	var d: Vector3 = MsArts._turn(c, aim.call())
	pj.busy(c, 1.25)
	MsArts._anim(c, "cast", 1.4)
	var vs := sqrt(maxf(1.0, VFX.yog))
	_el(pj, v, c, true, 1.0, vs)
	_el(pj, v, c, false, 1.3, vs)
	Sfx.play("chidori", c.global_position, 1.1)
	var hb := {"c": c}
	MsArts._later(0.36, func():
		var cc = hb["c"]
		if not MsArts._alive(cc):
			return
		var to: Vector3 = aim.call()
		to.y = cc.global_position.y
		var dd: Vector3 = to - cc.global_position
		var dist: float = minf(maxf(0.0, dd.length() - 1.4), MsArts._free_dist(cc.global_position + Vector3.UP, d, 22.0))
		MsArts._anim(cc, "dash", 1.6)
		var g0 := Jutsu._ground(cc.global_position)
		var g1 := Jutsu._ground(cc.global_position + d * dist)
		if dist > 0.5:   # iki elin yeri dağladığı ikiz oluk
			_oluk(v, g0, g1, d, vs)
		MsArts._dash_to(cc, g1 + Vector3.UP * 0.05, 0.2))
	for k in 2:
		MsArts._later(0.6 + k * 0.3, func():
			var cc = hb["c"]
			if not MsArts._alive(cc):
				return
			var dn: Vector3 = MsArts._turn(cc, aim.call())
			MsArts._anim(cc, "cross" if k == 0 else "jab", 1.8)
			var at: Vector3 = cc.global_position + Vector3.UP * 1.1 + dn * 1.3
			var last := k == 1
			Combat.hit_sphere(cc, at, 2.0, MsArts._inf(cc, ID, 0.6 if last else 0.4, {"knock": 15.0 if last else 0.5, "launch": 3.0 if last else 0.0, "kind": "heavy",
				"element": "raiton", "stun": 0.4 if last else 0.6, "hitstop": 0.1 if last else 0.06, "pierce_guard": true, "dir": dn}))
			_kama(v, at - dn * 0.9 + Vector3.UP * (0.12 if k == 0 else -0.1) + dn.cross(Vector3.UP) * (0.15 if k == 0 else -0.15), dn, vs * (1.25 if last else 1.0), last)
			if last:
				var g := Jutsu._ground(at)
				O.YI.ekle(g, 2.2 * vs, O.YI.YANIK, 8.0)
				MsArts._shake(0.6)
			Sfx.play("zap", at, 1.0 + k * 0.2)
			Sfx.play("chidori", at, 1.5 + k * 0.15, 0.5))


## Avuçta sıkışmış kesici: kemiğe bağlı, parmak yönüne (bone +Y) yatık; sağ / sol ayrı süre
static func _el(pj, v: Dictionary, c: Node3D, sag: bool, sn: float, vs: float) -> void:
	var ba = pj.bone_attach(c, "RightHand" if sag else "LeftHand")
	if ba == null:
		return
	var m := O.mi(v, "el", O.simsek("E", 1.9), {"titre": 0.018, "sik": 34.0, "yuru": 0.0, "evre": 0.0 if sag else 5.0})
	m.rotation_degrees = Vector3(90, 0, 0)
	m.scale = Vector3.ONE * vs
	ba.add_child(m)
	O.surec(m, sn, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.12, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("guc", 0.8 + 0.2 * sin(x * 70.0))
		m.set_instance_shader_parameter("sonum", clampf((x - sn + 0.1) / 0.1, 0.0, 1.0)))
	pj.free_after(sn + 0.1, ba)


## İkiz oluk: atılma yolu boyunca yerde iki kırık iz; önden arkaya yanar, birkaç saniyede söner (yanık çimen)
static func _oluk(v: Dictionary, g0: Vector3, g1: Vector3, d: Vector3, vs: float) -> void:
	var L := g0.distance_to(g1)
	var o := O.mi(v, "oluk", O.simsek(["1A2E5A", "3C7FC8", "BFEFFF"], 1.0), {"titre": 0.004, "sik": 8.0, "yuru": 0.0})
	O.sahne().add_child(o)
	var dd := Vector3(d.x, 0, d.z).normalized() if Vector3(d.x, 0, d.z).length() > 0.1 else Vector3.FORWARD
	o.global_transform = Transform3D(Basis.looking_at(dd, Vector3.UP).scaled(Vector3(vs, 1, L)), g0 + Vector3.UP * 0.03)
	O.surec(o, 3.0, func(x: float):
		o.set_instance_shader_parameter("yuru", clampf(x / 0.2, 0.0, 1.0) * 1.05)
		o.set_instance_shader_parameter("guc", 1.0 - 0.5 * clampf(x / 0.6, 0.0, 1.0))
		o.set_instance_shader_parameter("sonum", clampf((x - 0.8) / 2.2, 0.0, 1.0)))
	for k in int(clampf(L / 2.0, 1.0, 6.0)):
		O.YI.ekle(g0.lerp(g1, (k + 0.5) / maxf(1.0, floorf(L / 2.0))), 0.9, O.YI.YANIK, 6.0)


## Kama: temas noktasında öne açılan dar demet (0.05 sn), kısa sürede söner; son vuruşta büyük + ışık
static func _kama(v: Dictionary, p: Vector3, dn: Vector3, s: float, last: bool) -> void:
	var k := O.mi(v, "kama", O.simsek("E", 2.0), {"titre": 0.04, "sik": 30.0, "yuru": 0.0})
	O.sahne().add_child(k)
	k.global_transform = Transform3D(Basis.looking_at(dn, Vector3.UP).scaled(Vector3.ONE * s), p)
	var l := O.isik(k, 4.0 if last else 2.5, 7.0, Color(0.6, 0.85, 1.0))
	O.surec(k, 0.28, func(x: float):
		k.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 1.05)
		k.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.18, 0.0, 1.0))
		if l:
			l.light_energy = (4.0 if last else 2.5) * (1.0 - clampf(x / 0.2, 0.0, 1.0)))
	if O.kamera_uzak(p) < 30.0:
		var kv := O.kivilcim(10 if last else 6, 0.1, dn, 55.0, 3.0, 8.0, ["E8FCFF", "64CFFF"])
		O.sahne().add_child(kv)
		kv.global_position = p + dn * 0.9
		kv.get_tree().create_timer(0.5).timeout.connect(kv.queue_free)
