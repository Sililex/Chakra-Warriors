extends RefCounted
## Raikiri v2 (Raiton rehberi kart 024, palet E): avuç kenarında sıkışmış ince, düz kesici. Hazırlıkta önce avuçta kısa kılcallar,
## sonra bıçak toplanır; hücumda az sayıda uzun tel bileğe geri akar; temasta tek uzun kesik + arkada kısa şok çentiği.
## Oynanış eskisiyle birebir (raiton_g18.raikiri): Sharingan yoksa hasar x0.75 + tünel görüşü (mesaj + zırh cezası 2.5 sn),
## dmg 40*m, knock 16, launch 3, stun 1.2, hitstop 0.14; 0.5 sn hazırlık, 36 m/sn hücum (en çok 0.6 sn), 1.0 m isabet küresi, sarsıntı 1.0.
## Görsel: plan/blender/raiton/v2/raikiri.py → data/fx_raikiri.bin. Kesici her karede hücum yönüne döner (kemik ekseninden bağımsız).

const ID := "raikiri"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func _kare(n: Node, sure: float, fn: Callable) -> void:
	n.create_tween().tween_method(fn, 0.0, sure, sure)


static func _yon(n: Node3D, d: Vector3) -> void:
	if d.length() > 0.01 and n.is_inside_tree():
		n.global_basis = Basis.looking_at(d.normalized(), Vector3.UP if absf(d.normalized().y) < 0.98 else Vector3.RIGHT)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var m = Jutsu._mult(c) * Jutsu._elem_bonus(c, "raiton")
	# kanon: Sharingan olmadan güvenle kullanılamaz (tünel görüşü). Sharingan yoksa: hasar düşük ve karşı darbeye açık
	var has_sh := false
	if c is Player and c.combat and c.combat.modes and c.combat.modes.get("eyes"):
		var ey = c.combat.modes.eyes
		has_sh = ey.active and (ey._kind("sag") in [1, 4, 5] or ey._kind("sol") in [1, 4, 5])
	elif c.has_meta("eyes"):
		has_sh = int(c.get_meta("eyes").get("kind", 0)) in [1, 4, 5]
	if not has_sh:
		m *= 0.75
		if c is Player:
			Hud.msg("Sharingan olmadan Raikiri: tünel görüşü — karşı saldırıya açıksın!", Color(1, 0.7, 0.4), 2.0)
			Buffs.add("tunel_gorus", 2.5, {"armor": 1.4, "_name": "Tünel Görüşü"})
	var info := {"dmg": 40.0 * m, "element": "raiton", "knock": 16.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.14, "stun": 1.2}
	var hand := Node3D.new()
	Jutsu._palm(c, hand)
	var uzak := O.kamera_uzak(c.global_position)
	var E := O.simsek("E", 1.7)
	var ck := O.mi(v, "sert_cekirdek", E, {"guc": 0.2, "titre": 0.012, "sik": 22.0})
	var tel := O.mi(v, "sert_tel", E, {"yuru": 0.0, "titre": 0.03, "sik": 16.0})
	var lif: MeshInstance3D = null
	hand.add_child(ck)
	hand.add_child(tel)
	if uzak < 25.0:
		lif = O.mi(v, "sert_lif", E, {"titre": 0.02, "sik": 26.0})
		hand.add_child(lif)
	var isik := O.isik(hand, 2.6, 7.0)
	Sfx.play("chidori", c.global_position)
	Jutsu._pose_chidori_charge(c)
	var cw: WeakRef = weakref(c)
	var hw: WeakRef = weakref(hand)
	# hazırlık (0.5 sn): ilk %30 yalnız kılcallar, %30-80 bıçak toplanır, son %20 ana omurga tam; teller sona doğru geri akar
	_kare(hand, 0.5, func(x: float):
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(hand):
			return
		_yon(hand, cx.face_dir())
		var g := x / 0.5
		ck.set_instance_shader_parameter("guc", 0.2 + 0.8 * clampf((g - 0.3) / 0.5, 0.0, 1.0))
		ck.scale = Vector3.ONE * (0.35 + 0.65 * clampf((g - 0.3) / 0.5, 0.0, 1.0))
		tel.set_instance_shader_parameter("yuru", clampf((g - 0.8) / 0.4, 0.0, 1.0))
		if lif:
			lif.set_instance_shader_parameter("sonum", clampf((g - 0.3) / 0.6, 0.0, 1.0) * 0.7))
	# elin altında kısa kuru izler (yerdeyse)
	var g0: Vector3 = pj.gp(c.global_position + c.face_dir() * 0.6)
	if c.global_position.y - g0.y < 1.0 and uzak < 40.0:
		var yr := O.mi(v, "sert_yer", E, {"titre": 0.015, "sik": 20.0, "yuru": 0.0})
		O.sahne().add_child(yr)
		yr.global_position = g0 + Vector3.UP * 0.02
		yr.rotation.y = randf() * TAU
		O.surec(yr, 0.6, func(x: float):
			yr.set_instance_shader_parameter("yuru", clampf(x / 0.2, 0.0, 2.0))
			yr.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.25, 0.0, 1.0)))
	var tid: int = t.get_instance_id() if is_instance_valid(t) else 0
	var st := {"t": 0.0, "done": false, "ran": false, "p0": Vector3.ZERO}
	pj.after(0.5, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		st["p0"] = pj.gp(cc.global_position)
		var timer := Timer.new()
		timer.wait_time = 1.0 / 60.0
		cc.add_child(timer)
		timer.timeout.connect(func():
			var cx = cw.get_ref()
			var tt = instance_from_id(tid) if tid != 0 and is_instance_id_valid(tid) else null
			st["t"] += 1.0 / 60.0
			if bool(st["done"]) or cx == null:
				timer.queue_free()
				return
			var d: Vector3
			if cx is Player:
				d = Jutsu._aim_flat(cx, tt)
				cx.facing = atan2(-d.x, -d.z)
			elif tt and is_instance_valid(tt) and not tt.is_dead():
				d = _yassi(tt.global_position - cx.global_position)
			else:
				d = cx.face_dir()
			cx.velocity = d * 36.0
			if cx is Player:
				cx.combat.action = "cast"
				cx.combat.t = -10.0
			if cx.get("model"):
				if not bool(st["ran"]):
					st["ran"] = true
					Jutsu._pose_chidori_run(cx)
				cx.model.play("run", 0.08, 1.9)
			var h0 = hw.get_ref()
			if h0 != null:
				_yon(h0, d)   # kesici öne, teller geriye (hücum yönü)
			var g: Vector3 = pj.gp(cx.global_position)
			if (g - Vector3(st["p0"])).length() > 1.2:   # hücumda dağlanmış oluk (kendi izi)
				var p0: Vector3 = st["p0"]
				_iz(v, "oluk", (p0 + g) * 0.5, Vector3(0.6, 2.0, p0.distance_to(g)), _yassi(g - p0), 6.0)
				st["p0"] = g
			var pt: Vector3 = cx.global_position + Vector3.UP * 1.1 + d * 1.0
			var hits = Combat.hit_sphere(cx, pt, 1.0, info)
			if not hits.is_empty() or float(st["t"]) > 0.6:
				st["done"] = true
				Jutsu._palm_release(cx)
				if cx.get("model") and cx.model.get("overlay"):
					cx.model.overlay.set_pose("cast", 0.0)
				if cx is Player:
					cx.combat.action = ""
				cx.velocity = Vector3.ZERO
				if not hits.is_empty():
					_temas(pj, v, pt, d)
					pj.shake(1.0)
					Sfx.play("boom", pt, 1.2)
				var h = hw.get_ref()
				if h != null:
					var tw2 = h.create_tween()
					tw2.tween_property(h, "scale", Vector3.ONE * 0.01, 0.2)
					tw2.tween_callback(h.queue_free)
				timer.queue_free())
		timer.start())
	# güvenlik: yapan hazırlıkta düşerse yük 2 sn sonra söner (eski görselin ömrü)
	pj.after(2.0, func():
		var h = hw.get_ref()
		if h != null and is_instance_valid(h) and not bool(st["done"]):
			h.queue_free())


static func _yassi(d: Vector3) -> Vector3:
	var f := Vector3(d.x, 0.0, d.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


## Temas: tek uzun kesik (hücuma dik, 0.05 sn'de açılır) + hedefin arkasında kısa şok çentiği + taşta kısa kıvılcım + yanık
static func _temas(pj, v: Dictionary, pt: Vector3, d: Vector3) -> void:
	var E := O.simsek("E", 1.8)
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_position = pt
	_yon(k, d)
	var ks := O.mi(v, "sert_kesik", E, {"yuru": 0.0, "titre": 0.01, "sik": 30.0})
	k.add_child(ks)
	var ce := O.mi(v, "sert_centik", E, {"titre": 0.02, "sik": 24.0})
	ce.position = Vector3(0, 0, -0.9)
	k.add_child(ce)
	var l := O.isik(k, 6.0, 12.0)
	O.surec(k, 0.55, func(x: float):
		ks.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 2.0))
		ks.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.18, 0.0, 1.0))
		ce.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.4, 0.0, 1.0))
		if l:
			l.light_energy = 6.0 * (1.0 - clampf(x / 0.4, 0.0, 1.0)))
	var kv := O.kivilcim(12, 0.15, -d + Vector3.UP * 0.3, 70.0, 3.0, 7.0)
	O.sahne().add_child(kv)
	kv.global_position = pt
	kv.get_tree().create_timer(0.6).timeout.connect(kv.queue_free)
	var g: Vector3 = pj.gp(pt)
	if pt.y - g.y < 2.5:
		_iz(v, "yanik", g, Vector3(4.8, 2.0, 4.8) * VFX.yog, d, 9.0)


## Kendi yer izi (Blender'da üretilen doku): uzun eksen d boyunca
static func _iz(v: Dictionary, doku: String, at: Vector3, boy: Vector3, d: Vector3, sn: float) -> void:
	var tx = (v.get("t", {}) as Dictionary).get(doku)
	if tx == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = boy
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.4
	dc.rotation.y = atan2(d.x, d.z)
	var tw := dc.create_tween()
	tw.tween_interval(sn)
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)
