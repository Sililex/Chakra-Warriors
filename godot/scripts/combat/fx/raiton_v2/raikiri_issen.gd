extends RefCounted
## Raikiri Issen v2 (Raiton rehberi kart 047): kavrayıp yerde sürükleyen Raikiri. Palet E.
## Oynanış eskisiyle birebir (raiton_g14.raikiri_issen, Mangekyō tarzı): menzil 26 (hedef yoksa uyarı), meşguliyet 1.7, kısa koruma 0.5,
## 0.3 sn'de hedefe sıçrama (mesafe - 1.2 - boy*0.2, 0.1 sn); 0.42 sn'de kavrama 0.3 (savunma deler, durma 0.08); dev hedef (boy > 4)
## ya da ölüyse burada biter; sürükleme önü açık kadar (en çok 13 m), 0.85 sn, bağ 1.0, her 3. adımda 0.1 hasar + bağ 0.5;
## sonunda "push" + 0.4 (vuruş 18, kaldırma 4, sersemletme 0.8, durma 0.1), sarsıntı 0.7.
## Görsel: plan/blender/raiton/v2/raikiri_issen.py → data/fx_raikiri_issen.bin.
## Önce dar yaklaşma izi, elde sabit temas noktası; sürüklenen hedefin arkasında kesikli oluk, kıvılcımlar hareketin tersine sıyrılır;
## fırlatmada el bağı kopar, son oluk uçta genişler. İz yalnız hedefin gerçek yolunda (duvar / erken bırakmada hedefi aşmaz).

const ID := "raikiri_issen"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const ZEMIN := ["1A2E5A", "3C7FC8", "BFEFFF"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tgn = Jutsu._tg(c, t, 26.0)
	if tgn == null:
		if c is Player:
			Hud.msg("Raikiri Issen: hedef yok.", Color(0.8, 0.8, 0.8))
		return
	var d: Vector3 = MsArts._turn(c, tgn.global_position)
	var H := float(tgn.get("height")) if tgn.get("height") != null else 1.8
	var big := H > 4.0
	var vs := sqrt(maxf(1.0, VFX.yog))
	pj.busy(c, 1.7)
	MsArts._flicker_guard(c, 0.5)
	MsArts._anim(c, "cast", 1.6)
	var el := _el(pj, v, c, 1.6, vs)
	Sfx.play("chidori", c.global_position, 1.3)
	var wr: WeakRef = weakref(tgn)
	var hb := {"c": c, "el": el}
	MsArts._later(0.3, func():
		var n = wr.get_ref()
		var cc = hb["c"]
		if n == null or n.is_dead() or not MsArts._alive(cc):
			return
		d = MsArts._turn(cc, n.global_position)
		var gap: float = cc.global_position.distance_to(n.global_position)
		MsArts._anim(cc, "dash", 2.0)
		var p0: Vector3 = cc.global_position
		var p1: Vector3 = Jutsu._ground(cc.global_position + d * maxf(0.0, gap - 1.2 - H * 0.2)) + Vector3.UP * 0.05
		_yol(v, p0 + Vector3.UP * 1.0, p1 + Vector3.UP * 1.0, vs)
		MsArts._dash_to(cc, p1, 0.1))
	MsArts._later(0.42, func():
		var n = wr.get_ref()
		var cc = hb["c"]
		if n == null or n.is_dead() or not MsArts._alive(cc):
			return
		n.take_hit(MsArts._inf(cc, ID, 0.3, {"knock": 0.0, "launch": 0.0, "kind": "heavy", "element": "raiton", "hitstop": 0.08, "pierce_guard": true, "dir": d}))
		var kv := _kavra(v, n, vs)
		Sfx.play("zap", MsArts._chest(n), 1.2, 0.8)
		if big or n.is_dead():
			return
		# sürükleme: önündeki açık mesafe kadar (en fazla 13 m)
		var dist: float = minf(13.0, MsArts._free_dist(cc.global_position + Vector3.UP, d, 14.0))
		var p0: Vector3 = cc.global_position
		n.apply_status("bind", 1.0)
		var bg := _bag(v, vs)
		var stt := {"k": 0, "g": Jutsu._ground(p0 + d * 1.1), "son": Vector3.ZERO, "bg": bg, "kv": kv}
		var tw = MsArts._tw()
		tw.tween_method(func(x: float):
			var m = wr.get_ref()
			var c2 = hb["c"]
			if not MsArts._alive(c2) or m == null or m.is_dead():
				return
			var cp: Vector3 = Jutsu._ground(p0 + d * dist * x)
			MsArts._blink(c2, cp + Vector3.UP * 0.05)
			m.global_position = Jutsu._ground(cp + d * 1.1)
			if m is CharacterBody3D:
				m.velocity = Vector3.ZERO
			_bag_yer(pj, stt["bg"], c2, m)
			var step := int(x * 12.0)
			if step != stt["k"]:
				stt["k"] = step
				var g: Vector3 = m.global_position
				var g0: Vector3 = stt["g"]
				if g.distance_to(g0) > 0.3:   # hedefin sürüklendiği kesikli oluk (yalnız gerçek yolunda)
					_oluk(v, g0, g, vs)
					stt["g"] = g
				stt["son"] = g
				_siyrik(g, d)
				if step % 3 == 0:
					m.take_hit(MsArts._inf(c2, ID, 0.1, {"knock": 0.0, "launch": 0.0, "kind": "light", "element": "raiton", "pierce_guard": true}))
					m.apply_status("bind", 0.5), 0.0, 1.0, 0.85).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		tw.tween_callback(func():
			var m = wr.get_ref()
			var c2 = hb["c"]
			_kop(stt["bg"])
			if not MsArts._alive(c2) or m == null or m.is_dead():
				return
			MsArts._anim(c2, "push", 1.8)
			m.take_hit(MsArts._inf(c2, ID, 0.4, {"knock": 18.0, "launch": 4.0, "kind": "heavy", "element": "raiton", "stun": 0.8, "hitstop": 0.1, "dir": d}))
			_son(v, Jutsu._ground(m.global_position), d, vs)
			MsArts._shake(0.7)
			Sfx.play("zap", m.global_position, 0.8)))


## Elde kavrayan pençe (kemiğe bağlı, parmak yönü), sn sonunda söner; düğümü döner (bağın kökü)
static func _el(pj, v: Dictionary, c: Node3D, sn: float, vs: float) -> Node3D:
	var ba = pj.bone_attach(c, "RightHand")
	if ba == null:
		return null
	var m := O.mi(v, "el", O.simsek("E", 1.9), {"titre": 0.02, "sik": 30.0, "yuru": 0.0})
	m.rotation_degrees = Vector3(90, 0, 0)
	m.scale = Vector3.ONE * vs
	ba.add_child(m)
	O.surec(m, sn, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.12, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - sn + 0.1) / 0.1, 0.0, 1.0)))
	pj.free_after(sn + 0.1, ba)
	return m


## Dar yaklaşma izi: başlangıçtan varışa ince çizgi, 0.25 sn'de söner
static func _yol(v: Dictionary, a: Vector3, b: Vector3, vs: float) -> void:
	var L := a.distance_to(b)
	if L < 0.4:
		return
	var y := O.mi(v, "yol", O.simsek("E", 1.5), {"titre": 0.01, "sik": 20.0})
	O.sahne().add_child(y)
	y.global_transform = Transform3D(Basis.looking_at((b - a).normalized(), Vector3.UP).scaled(Vector3(vs, vs, L)), a)
	O.surec(y, 0.3, func(x: float):
		y.set_instance_shader_parameter("sonum", clampf((x - 0.05) / 0.25, 0.0, 1.0)))


## Temas noktası: hedefin göğsünde sabit düğüm (hedefe bağlı), sürükleme boyunca kalır
static func _kavra(v: Dictionary, n: Node3D, vs: float) -> MeshInstance3D:
	var k := O.mi(v, "kavra", O.simsek("E", 2.0), {"titre": 0.02, "sik": 26.0, "yuru": 0.0})
	n.add_child(k)
	var h := float(n.get("height")) if n.get("height") != null else 1.8
	k.position = Vector3(0, h * 0.55, 0)
	k.scale = Vector3.ONE * vs
	O.isik(k, 2.0, 5.0, Color(0.6, 0.85, 1.0))
	O.surec(k, 1.3, func(x: float):
		k.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 1.05)
		k.rotation.y = x * 7.0
		k.set_instance_shader_parameter("sonum", clampf((x - 1.15) / 0.15, 0.0, 1.0)))
	return k


## El ile hedef arası bağ (dünyada; her kare iki ucu izler)
static func _bag(v: Dictionary, vs: float) -> MeshInstance3D:
	var b := O.mi(v, "bag", O.simsek("E", 1.8), {"titre": 0.03, "sik": 28.0})
	b.visible = false
	b.set_meta("vs", vs)
	O.sahne().add_child(b)
	return b


static func _bag_yer(pj, b, c: Node3D, m: Node3D) -> void:
	if b == null or not is_instance_valid(b):
		return
	var a: Vector3 = pj.live_hand(c, true)
	var h := float(m.get("height")) if m.get("height") != null else 1.8
	var e: Vector3 = m.global_position + Vector3.UP * h * 0.55
	var vv := e - a
	if vv.length() < 0.1:
		b.visible = false
		return
	var vs: float = b.get_meta("vs", 1.0)
	b.visible = true
	b.global_transform = Transform3D(Basis.looking_at(vv.normalized(), Vector3.UP if absf(vv.normalized().y) < 0.95 else Vector3.RIGHT).scaled(Vector3(vs, vs, vv.length())), a)


## Bağ kopar: 0.08 sn'de söner, kopma noktasında kısa kıvılcım
static func _kop(b) -> void:
	if b == null or not is_instance_valid(b):
		return
	var bm: MeshInstance3D = b
	if bm.visible and O.kamera_uzak(bm.global_position) < 30.0:
		var kv := O.kivilcim(6, 0.05, Vector3.UP, 90.0, 2.0, 5.0)
		O.sahne().add_child(kv)
		kv.global_position = bm.global_position
		kv.get_tree().create_timer(0.5).timeout.connect(kv.queue_free)
	O.surec(bm, 0.08, func(x: float):
		bm.set_instance_shader_parameter("guc", 1.6)
		bm.set_instance_shader_parameter("sonum", x / 0.08))


## Oluk parçası: hedefin iki yer noktası arasında yerde kesikli kazıma; birkaç saniyede söner, çimen yanar
static func _oluk(v: Dictionary, g0: Vector3, g1: Vector3, vs: float) -> void:
	var L := g0.distance_to(g1)
	var dd := (g1 - g0)
	dd.y = 0.0
	if dd.length() < 0.05:
		return
	var o := O.mi(v, "oluk", O.simsek(ZEMIN, 1.0), {"titre": 0.003, "sik": 6.0})
	O.sahne().add_child(o)
	o.global_transform = Transform3D(Basis.looking_at(dd.normalized(), Vector3.UP).scaled(Vector3(vs, 1, L * 0.8)), g0 + Vector3.UP * 0.03)
	O.surec(o, 4.0, func(x: float):
		o.set_instance_shader_parameter("guc", 1.0 - 0.5 * clampf(x / 0.5, 0.0, 1.0))
		o.set_instance_shader_parameter("sonum", clampf((x - 1.0) / 3.0, 0.0, 1.0)))
	O.YI.ekle((g0 + g1) * 0.5, 0.8, O.YI.YANIK, 6.0)


## Sıyrık: kıvılcımlar hareketin tersine
static func _siyrik(g: Vector3, d: Vector3) -> void:
	if O.kamera_uzak(g) > 35.0:
		return
	var kv := O.kivilcim(5, 0.15, -d + Vector3.UP * 0.4, 30.0, 3.0, 7.0)
	O.sahne().add_child(kv)
	kv.global_position = g + Vector3.UP * 0.1
	kv.get_tree().create_timer(0.5).timeout.connect(kv.queue_free)


## Son: fırlatma noktasında uçta genişleyen yelpaze oluk
static func _son(v: Dictionary, g: Vector3, d: Vector3, vs: float) -> void:
	var s := O.mi(v, "son", O.simsek(ZEMIN, 1.2), {"titre": 0.006, "sik": 10.0, "yuru": 0.0})
	O.sahne().add_child(s)
	var dd := Vector3(d.x, 0, d.z).normalized() if Vector3(d.x, 0, d.z).length() > 0.1 else Vector3.FORWARD
	s.global_transform = Transform3D(Basis.looking_at(dd, Vector3.UP).scaled(Vector3.ONE * vs * 1.4), g + Vector3.UP * 0.03)
	O.surec(s, 5.0, func(x: float):
		s.set_instance_shader_parameter("yuru", clampf(x / 0.1, 0.0, 1.0) * 1.05)
		s.set_instance_shader_parameter("guc", 1.3 - 0.8 * clampf(x / 0.6, 0.0, 1.0))
		s.set_instance_shader_parameter("sonum", clampf((x - 1.5) / 3.5, 0.0, 1.0)))
	O.YI.ekle(g, 2.6 * vs, O.YI.YANIK, 8.0)
