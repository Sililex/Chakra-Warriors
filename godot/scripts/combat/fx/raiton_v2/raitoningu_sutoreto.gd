extends RefCounted
## 037 Raitoningu Sutorēto v2 (Raiton rehberi kart 037, palet A): yıldırım sarılı düz yumruk.
## Oynanış eskisiyle birebir (raiton_g3.raitoningu_sutoreto): menzil 7, öne atılış (hedef varsa 20, yoksa 5 m/sn), meşguliyet 0.5;
## 0.18 sn sonra çapraz yumruk hareketi, göğüs önü 1.3 m'de 1.8 m vuruş, hasar 1.5 (geri itme 18, ağır, sersemletme 0.5),
## ıslak zemin şoku 1.0, sarsıntı 0.25.
## Görsel: plan/blender/raiton/v2/raitoningu_sutoreto.py → data/fx_raitoningu_sutoreto.bin. Boğumlarda ince halka sıkışır; akım
## omuzdan bileğe yürür (iki kemik arasına her kare gerilir); yalnız gerçek temasta halka hedef yüzeyine basılıp dışa açılır,
## ıskada halka önde dağılır. Atılış boyunca yerde iki ince yanık çizgi.

const ID := "raitoningu_sutoreto"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const A := preload("res://scripts/combat/fx/raiton_v2/r3140_arac.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 7.0)
	var tut := {"c": c}
	if not v.is_empty():
		_hazir(pj, v, tut)
	var d: Vector3 = pj._jump_at(c, tt, 0.0, 20.0 if tt else 5.0)
	pj.busy(c, 0.5)
	var g0: Vector3 = pj.gp(c.global_position)
	pj.after(0.18, func():
		_vur(pj, v, tut, d, g0))


## 0-0.3 sn: boğum halkası sıkışır (yumruk önünde), akım omuzdan bileğe yürür
static func _hazir(pj, v: Dictionary, tut: Dictionary) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var h := A.kanal(v, "halka", "A", {"titre": 0.01, "sik": 26.0})
	var k := A.kanal(v, "kol", "A", {"yuru": 0.0, "titre": 0.015, "sik": 22.0})
	kok.add_child(h)
	kok.add_child(k)
	O.surec(kok, 0.32, func(x: float):
		var cx := A.gecerli(tut, "c")
		if cx == null:
			kok.visible = false
			return
		var el: Vector3 = pj.live_hand(cx, true)
		var om = A.kemik(cx, "RightUpperArm")
		var bi = A.kemik(cx, "RightLowerArm")
		var ileri: Vector3 = (el - bi).normalized() if bi != null and (el - bi).length() > 0.05 else cx.face_dir()
		h.global_transform = Transform3D(Basis.looking_at(ileri, Vector3.UP if absf(ileri.y) < 0.97 else Vector3.RIGHT).scaled(Vector3.ONE * lerpf(1.7, 0.9, clampf(x / 0.18, 0.0, 1.0))), el + ileri * 0.06)
		if om != null:
			A.ara_koy(k, om, el, 1.0)
			k.set_instance_shader_parameter("yuru", clampf(x / 0.18, 0.0, 1.0) * 1.2)
		else:
			k.visible = false
		k.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.1, 0.0, 1.0))
		h.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.12, 0.0, 1.0)))


static func _vur(pj, v: Dictionary, tut: Dictionary, d: Vector3, g0: Vector3) -> void:
	var c := A.gecerli(tut, "c")
	if c == null or not pj.live(c):
		return
	pj.anim(c, "cross", 2.0)
	var at: Vector3 = c.global_position + Vector3.UP * 1.2 + d * 1.3
	var g1: Vector3 = pj.gp(c.global_position)
	if not v.is_empty() and g0.distance_to(g1) > 0.5:   # atılış boyunca yerde iki ince yanık çizgi
		_iz(v, g0, g1)
	A.isik(at, 4.0, 7.0, 0.15)
	RaitonLib.wet_shock(at, 1.0)
	var hs: Array = pj.hit(c, at, 1.8, pj.inf(c, ID, 1.5, {"knock": 18.0, "kind": "heavy", "element": "raiton", "stun": 0.5}))
	if not v.is_empty():
		var hedef: Node3D = null
		for e in hs:
			if is_instance_valid(e) and e is Node3D:
				hedef = e
				break
		_baski(v, at, d, hedef)
	pj.shake(0.25)
	Sfx.play("rai_eda_vurus", at)


static func _iz(v: Dictionary, g0: Vector3, g1: Vector3) -> void:
	var tx = (v.get("t", {}) as Dictionary).get("iz")
	if tx == null:
		return
	var L := g0.distance_to(g1)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = Vector3(1.6, 1.6, L)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = (g0 + g1) * 0.5 + Vector3.UP * 0.3
	var yd := Vector3(g1.x - g0.x, 0, g1.z - g0.z)
	dc.rotation.y = atan2(yd.x, yd.z)
	var tw := dc.create_tween()
	tw.tween_interval(3.5)
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)


## Temas: halka hedef yüzeyine basılır ve dışa açılır; ıska: önde küçük halka dağılır (hedefe kıvılcım bağlanmaz)
static func _baski(v: Dictionary, at: Vector3, d: Vector3, hedef: Node3D) -> void:
	var p := at
	var olc := 0.5
	if hedef:
		var hr: float = float(hedef.get("radius")) if hedef.get("radius") != null else 0.4
		var hp := hedef.global_position
		p = Vector3(hp.x, at.y, hp.z) - Vector3(d.x, 0, d.z).normalized() * hr
		olc = 1.0
	var m := A.kanal(v, "baski", "A", {"yuru": 0.0, "titre": 0.02, "sik": 24.0})
	O.sahne().add_child(m)
	m.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.97 else Vector3.RIGHT), p)
	O.surec(m, 0.35, func(x: float):
		m.scale = Vector3.ONE * olc * (0.5 + 1.1 * (1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 2.0)))
		m.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 1.2)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.27, 0.0, 1.0)))
	if hedef:
		A.kivilcim(p, 10, -d, 70.0, 3.0, 8.0, ["CBF9FF", "4FAFFF"])
