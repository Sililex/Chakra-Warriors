extends RefCounted
## Raiden v2 (Raiton rehberi kart 045): hareket eden iki beden arasında gergin elektrik köprüsü. Palet E.
## Oynanış eskisiyle birebir (raiton_g16.raiden): meşguliyet 1.2, menzil 18, gölge klon (decoy) yan 1.5 m, ömür 1.6, "cast" hareketi;
## 0.35 sn'de atan ve klon hedefin iki yanına (±2.2 yan, +3 ileri) 0.3 sn'de kayar ("dash"); 0.18 sn sonra merkezde 3.2 m:
## bağ 2.2, hasar 1.6 (ağır, sersemletme 0.5, kanama 3), isabet varsa ıslak zemin şoku 1.4 + sarsıntı 0.5; gök gürültüsü.
## Görsel: plan/blender/raiton/v2/raiden.py → data/fx_raiden.bin.
## İki el soketi aynı anda yüklenir; aradaki ip her kare iki eli izler (dallar yalnız yanlardan); temasta ip bir an kalınlaşır;
## uçlardan biri yok olunca ip hemen söner (havada tel kalmaz). İsabet alan hedefe ip sarılır.

const ID := "raiden"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 18.0)
	var d: Vector3 = pj.fwd(c, t)
	var side: Vector3 = d.cross(Vector3.UP).normalized()
	var center: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 7.0)
	var vs := sqrt(maxf(1.0, VFX.yog))
	_el(pj, v, c, 1.2, vs)
	var cl = pj.decoy(c, pj.gp(c.global_position + side * 1.5), 1.6)   # gölge klon
	if cl and cl.get("model"):
		cl.model.play("cast", 0.05, 1.0)
	if cl:
		_el(pj, v, cl, 1.6, vs)
	Sfx.play("chidori", c.global_position, 0.9)
	if cl:
		Sfx.play("chidori", cl.global_position, 1.05, 0.7)
	var kp := Kopru.new()
	kp.kur(pj, v, c, cl, vs)
	O.sahne().add_child(kp)
	var hb := {"c": c, "cl": cl, "kp": kp}
	pj.after(0.35, func():
		var cc = hb["c"]
		if not pj.live(cc):
			return
		var a_end: Vector3 = pj.gp(center - side * 2.2 + d * 3.0)
		var b_end: Vector3 = pj.gp(center + side * 2.2 + d * 3.0)
		cc.create_tween().tween_property(cc, "global_position", a_end, 0.3).set_trans(Tween.TRANS_QUAD)
		pj.anim(cc, "dash", 1.4)
		var cl2 = hb["cl"]
		if cl2 and is_instance_valid(cl2):
			cl2.create_tween().tween_property(cl2, "global_position", b_end, 0.3).set_trans(Tween.TRANS_QUAD)
		pj.after(0.18, func():
			var c3 = hb["c"]
			if not is_instance_valid(c3):
				return
			var hit_any := false
			for e in pj.enemies_near(c3, center, 3.2):
				hit_any = true
				pj.st(e, "bind", 2.2)
				e.take_hit(pj.inf(c3, ID, 1.6, {"knock": 0.0, "kind": "heavy", "element": "raiton", "stun": 0.5, "bleed": 3.0}))
				_sar(v, e, vs)
			if is_instance_valid(hb["kp"]):
				hb["kp"].temas()
			if hit_any:
				var l := Node3D.new()
				O.sahne().add_child(l)
				l.global_position = center + Vector3.UP
				var li := O.isik(l, 5.0, 9.0, Color(0.6, 0.85, 1.0))
				O.surec(l, 0.25, func(x: float):
					if li:
						li.light_energy = 5.0 * (1.0 - x / 0.25))
				RaitonLib.wet_shock(center + Vector3.UP, 1.4)
				pj.shake(0.5)
			Sfx.play("thunder", center, 1.2)))


## El soketi: avuçta sıkışık ışınlar (kemiğe bağlı), süre sonunda söner
static func _el(pj, v: Dictionary, n: Node3D, sn: float, vs: float) -> void:
	var ba = pj.bone_attach(n, "RightHand")
	if ba == null:
		return
	var m := O.mi(v, "el", O.simsek("E", 1.8), {"titre": 0.02, "sik": 28.0, "yuru": 0.0})
	m.scale = Vector3.ONE * vs
	ba.add_child(m)
	O.surec(m, sn, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.1, 0.0, 1.0) * 1.05)
		m.rotation.y = x * 9.0
		m.set_instance_shader_parameter("sonum", clampf((x - sn + 0.12) / 0.12, 0.0, 1.0)))
	pj.free_after(sn + 0.1, ba)


## Hedefe sarılan ip: iki tur sarmal ayaktan göğse yürür, bağ boyunca kalır, söner
static func _sar(v: Dictionary, e: Node3D, vs: float) -> void:
	if not is_instance_valid(e):
		return
	var h := float(e.get("height")) if e.get("height") != null else 1.8
	var s := O.mi(v, "sar", O.simsek("E", 1.6), {"titre": 0.02, "sik": 20.0, "yuru": 0.0})
	e.add_child(s)
	s.scale = Vector3(1, h / 1.8, 1) * maxf(1.0, float(e.get("radius")) / 0.45 if e.get("radius") != null else 1.0)
	O.surec(s, 2.0, func(x: float):
		s.set_instance_shader_parameter("yuru", clampf(x / 0.15, 0.0, 1.0) * 1.05)
		s.set_instance_shader_parameter("guc", 1.0 - 0.4 * clampf(x / 1.0, 0.0, 1.0))
		s.set_instance_shader_parameter("sonum", clampf((x - 1.8) / 0.2, 0.0, 1.0)))


## İki el arasındaki ip: her kare iki ucu izler; uçlardan biri yok olursa hemen söner
class Kopru extends Node3D:
	const OR := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
	var pj
	var aw: WeakRef
	var bw: WeakRef
	var ip: MeshInstance3D
	var kalin: MeshInstance3D
	var yas := 0.0
	var son := -1.0
	var tem := -1.0
	var vs := 1.0

	func kur(pj_, v: Dictionary, a: Node3D, b: Node3D, vs_: float) -> void:
		pj = pj_
		aw = weakref(a)
		bw = weakref(b) if b else weakref(null)
		vs = vs_
		ip = OR.mi(v, "ip", OR.simsek("E", 1.7), {"titre": 0.025, "sik": 26.0, "yuru": 0.0})
		kalin = OR.mi(v, "ip_kalin", OR.simsek("E", 2.0), {"titre": 0.03, "sik": 20.0})
		kalin.visible = false
		add_child(ip)
		add_child(kalin)
		visible = false

	func temas() -> void:
		tem = 0.0

	func _el(n) -> Vector3:
		if n.get("model") != null:
			return pj.live_hand(n, true)
		return n.global_position + Vector3.UP * 1.2

	func _process(dt: float) -> void:
		yas += dt
		var a = aw.get_ref()
		var b = bw.get_ref()
		var kopuk: bool = a == null or b == null or not is_instance_valid(a) or not is_instance_valid(b) or not a.is_inside_tree() or not b.is_inside_tree()
		if (kopuk or yas > 1.4) and son < 0.0:
			son = 0.0
		if son >= 0.0:
			son += dt
			ip.set_instance_shader_parameter("sonum", son / 0.08)
			kalin.visible = false
			if son > 0.08 or kopuk:
				queue_free()
			return
		var p0: Vector3 = _el(a)
		var p1: Vector3 = _el(b)
		var vv := p1 - p0
		if vv.length() < 0.2:
			return
		visible = true
		var up := Vector3.UP if absf(vv.normalized().y) < 0.95 else Vector3.FORWARD
		global_transform = Transform3D(Basis.looking_at(vv.normalized(), up).scaled(Vector3(vs, vs, vv.length())), p0)
		ip.set_instance_shader_parameter("yuru", clampf(yas / 0.12, 0.0, 1.0) * 1.05)
		if tem >= 0.0:
			tem += dt
			kalin.visible = tem < 0.16
			ip.set_instance_shader_parameter("guc", 1.0 + 0.6 * maxf(0.0, 1.0 - tem / 0.16))
