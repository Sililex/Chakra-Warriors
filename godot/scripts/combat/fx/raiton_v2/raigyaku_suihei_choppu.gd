extends RefCounted
## Raigyaku Suihei Choppu v2 (Raiton rehberi kart 028, palet A): serçe parmak kenarıyla yatay kesiş (kılıç modeli yok). Hazırlıkta el kenarı
## boyunca ince düz akım; kalça dönüşüyle 75° geniş yatay yay (isabet alanının kenarı) sağdan sola açılır; temasta ince beyaz çizgi iki yatay
## kola ayrılır; yere yakınsa kısa düz patlama + çatlak izi.
## Oynanış eskisiyle birebir (raiton_g2.raigyaku_suihei_choppu): hedef 6 m, meşguliyet 0.6, 0.12 sn sıçrayış (hedef varsa 10, yoksa 3),
## 0.25 sn: 3.2 m / 75° / 2.0 m yükseklik alanı x1.3 (knock 10, stun 0.5), sarsıntı 0.4.
## Görsel: plan/blender/raiton/v2/raigyaku_suihei_choppu.py → data/fx_raigyaku_suihei_choppu.bin. Sonraki işler yapanı tutucuyla görür.

const ID := "raigyaku_suihei_choppu"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func _bak(n: Node3D, d: Vector3) -> void:
	if d.length() > 0.01 and n.is_inside_tree():
		var u := d.normalized()
		n.global_basis = Basis.looking_at(u, Vector3.UP if absf(u.y) < 0.98 else Vector3.RIGHT)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 6.0)
	var d: Vector3 = pj._face(c, tt)
	_el(pj, v, c, 0.35)
	pj.busy(c, 0.6)
	var h := {"c": c, "tt": tt}
	pj.after(0.12, func():
		var cc = h["c"]
		if is_instance_valid(cc):
			var t2 = h["tt"]
			var tv = t2 if (t2 != null and is_instance_valid(t2)) else null
			pj._jump_at(cc, tv, 0.0, 10.0 if t2 != null else 3.0))
	pj.after(0.25, func():
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		pj.anim(cc, "slash_b", 1.8)
		var at: Vector3 = cc.global_position + Vector3.UP * 1.2
		_yay(v, at, d)
		var g: Vector3 = pj.gp(cc.global_position + d * 0.4)
		if at.y - g.y < 2.5:
			_yer(v, g, d)
		Combat.hit_zone(cc, cc.global_position, d, 3.2, 75.0, 2.0, pj.inf(cc, ID, 1.3, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.5}))
		for e in pj.enemies_near(cc, cc.global_position + d * 1.6, 2.2):
			if e is Node3D:
				_kol(v, (e as Node3D).global_position + Vector3.UP * 1.2, d)
		pj.shake(0.4)
		Sfx.play("swing_blade", at, 1.2, 0.7)   # tek hava kesişi
		Sfx.play("thunder", cc.global_position, 1.7, 0.6))


## El kenarındaki ince akım (hazırlık; 0.35 sn)
static func _el(pj, v: Dictionary, c: Node3D, sn: float) -> void:
	var ba = pj.bone_attach(c, "RightHand")
	if ba == null:
		return
	pj.free_after(sn + 0.1, ba)
	var m := O.mi(v, "sert_el", O.simsek("A", 1.5), {"yuru": 0.0, "titre": 0.006, "sik": 24.0})
	m.position = Vector3(0, 0.02, 0.02)
	m.rotation.x = PI * 0.5   # parmak yönü: model -Z → kemik +Y
	ba.add_child(m)
	O.surec(m, sn, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.1, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - sn + 0.08) / 0.08, 0.0, 1.0)))


## Geniş yatay yay: yapanın gövde ekseninde, sağdan sola 0.08 sn'de açılır, 0.3 sn'de söner
static func _yay(v: Dictionary, at: Vector3, d: Vector3) -> void:
	var m := O.mi(v, "sert_yay", O.simsek("A", 1.7), {"yuru": 0.0, "titre": 0.02, "sik": 22.0})
	O.sahne().add_child(m)
	m.global_position = at
	_bak(m, Vector3(d.x, 0.0, d.z))
	var l := O.isik(m, 4.0, 8.0)
	if l:
		l.position = Vector3(0, 0, -2.0)
	O.surec(m, 0.38, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.08, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.28, 0.0, 1.0))
		if l:
			l.light_energy = 4.0 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))


## Temas: ince beyaz çizgi iki yatay kola ayrılır
static func _kol(v: Dictionary, p: Vector3, d: Vector3) -> void:
	var m := O.mi(v, "sert_kol", O.simsek("A", 1.8), {"yuru": 0.0, "titre": 0.01, "sik": 26.0})
	O.sahne().add_child(m)
	m.global_position = p
	_bak(m, Vector3(d.x, 0.0, d.z))
	O.surec(m, 0.3, func(x: float):
		m.scale = Vector3(0.4 + 0.8 * clampf(x / 0.08, 0.0, 1.0), 1.0, 1.0)
		m.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.2, 0.0, 1.0)))


static func _yer(v: Dictionary, g: Vector3, d: Vector3) -> void:
	var m := O.mi(v, "sert_patla", O.simsek("A", 1.5), {"yuru": 0.0, "titre": 0.01, "sik": 20.0})
	O.sahne().add_child(m)
	m.global_position = g + Vector3.UP * 0.03
	m.rotation.y = randf() * TAU
	O.surec(m, 0.45, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.08, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.3, 0.0, 1.0)))
	var tx = (v.get("t", {}) as Dictionary).get("yarik")
	if tx != null:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = tx
		dc.size = Vector3(5.2, 2.0, 5.2) * Vector3(VFX.yog, 1.0, VFX.yog)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = g + Vector3.UP * 0.4
		dc.rotation.y = atan2(d.x, d.z) + PI * 0.5
		var tw := dc.create_tween()
		tw.tween_interval(7.0)
		tw.tween_property(dc, "modulate:a", 0.0, 1.5)
		tw.tween_callback(dc.queue_free)
