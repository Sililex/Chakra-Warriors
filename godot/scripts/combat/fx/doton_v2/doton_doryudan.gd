extends RefCounted
## Doton: Doryūdan v2 (Doton rehberi kart 031, palet D, mermi M): çamur havuzuna bağlı ejder başı.
## Oynanış eskisiyle birebir (jutsu.gd j_doton_doryudan → DotonFXC.doryudan): baş kişinin 2.4 m yanında, 1 m arkasında yerden çıkar
## (0.7 sn), 0.25 sn arayla 5 çamur mermisi: hız 26, yarıçap 0.54, ömür 2.6, yerçekimi 4, hasar 0.35 (doryudan bilgisi); hedef yoksa
## 18 m ileriye. Çatlak alanı 6 × destan ölçeği. Meşguliyet yok (eskisi gibi). Baş sonra 0.5 sn'de toprağa döner.
## Görsel: plan/blender/doton/v2/doton_doryudan.py → data/fx_doton_doryudan.bin. Yüzey yarılır, önce kalın kaşlar ve küt alt çene
## yükselir; boyun halkaları kıvrımlı omurga gibi her karede başa bağlanır (kök hep yarıkta). Her atışta çene açılır, baş biraz geri
## teper; baş mermiyle UÇMAZ. Mermi ağır çamur topu (arkasında damla), çarptığı yerde yassı leke kalır; baş en sonda boyundan gömülür.

const ID := "doton_doryudan"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const DRAPE := preload("res://scripts/combat/fx/lib/ground_drape.gd")
const MENTESE := Vector3(0.0, -0.3, 0.15)   # Blender (0, -0.15, -0.3) → Godot


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var fd: Vector3 = Jutsu._aim_flat(c, t)
	var side := fd.cross(Vector3.UP)
	var base: Vector3 = Game.jutsu_floor_at(c.global_position - fd * 1.0 + side * 2.4)
	var uzak := O.kamera_uzak(base)
	var D := O.tas("D")
	# baş: kafatası + dikenler + dişler + menteşeli çene
	var head := Node3D.new()
	O.sahne().add_child(head)
	head.global_position = base - Vector3.UP * 3.0
	var hg := Node3D.new()   # geri tepme için iç düğüm (bütün baş birlikte)
	head.add_child(hg)
	var parca := ["bas", "tas_boynuz0", "tas_boynuz1", "tas_boynuz2", "tas_dis0", "tas_dis1", "tas_dis2", "tas_dis3"]
	for ad in parca:
		hg.add_child(O.mi(v, ad, D, {}, uzak < 50.0))
	var jaw := Node3D.new()
	hg.add_child(jaw)
	jaw.position = MENTESE
	jaw.add_child(O.mi(v, "cene", D, {}, uzak < 50.0))
	# boyun: başa göre her karede eğri boyunca dizilen halkalar
	var rig := Node3D.new()
	O.sahne().add_child(rig)
	var segs: Array = []
	var n := 12
	for i in n:
		var seg := O.mi(v, "boyun", D, {}, uzak < 40.0 and i % 2 == 0)
		rig.add_child(seg)
		seg.visible = false
		segs.append(seg)
	var hw: WeakRef = weakref(head)
	var hk := {"cam": (Engine.get_main_loop() as SceneTree).root.get_viewport().get_camera_3d(), "t": t, "c": c, "son": c.global_position + fd * 18.0}   # silinebilen nesneler sözlükte
	O.surec(rig, 3.2, func(_x: float):
		var cam = hk["cam"]
		var h = hw.get_ref()
		if h == null or not is_instance_valid(h):
			for s in segs:
				(s as Node3D).visible = false
			return
		var hp: Vector3 = h.global_position
		var back: Vector3 = h.global_basis.z.normalized()
		var p0 := base - Vector3.UP * 2.0
		var p1 := base + Vector3.UP * 2.6
		var p2 := hp + back * 1.8 - Vector3.UP * 1.0
		var p3 := hp + back * 0.9
		var cp: Vector3 = (cam as Node3D).global_position if is_instance_valid(cam) else Vector3(1e9, 1e9, 1e9)
		var fy := base.y - 0.6
		for i in segs.size():
			var seg: MeshInstance3D = segs[i]
			var u := float(i) / float(segs.size() - 1)
			var p := p0.bezier_interpolate(p1, p2, p3, u)
			var pn := p0.bezier_interpolate(p1, p2, p3, minf(u + 0.04, 1.0))
			seg.global_position = p
			var tn := pn - p
			if tn.length() > 0.001:
				var f := tn.normalized()
				var r := lerpf(1.15, 0.9, u)
				seg.global_basis = Basis.looking_at(f, Vector3.UP if absf(f.y) < 0.97 else Vector3.RIGHT) * Basis.from_scale(Vector3(r, r, 1.3))
			seg.visible = p.y > fy and cp.distance_to(p) > 2.5)
	# zemin: yarılan halka + kalkık kesekler + alçak toz (çatlak alanı eskisi gibi)
	_zone(base, 6.0)
	_yarik(v, base, uzak)
	Sfx.play("earth", base)
	var top := base + Vector3.UP * 4.2 + fd * 1.2
	var tw := head.create_tween()
	tw.tween_method(func(k: float):
		var p := (base - Vector3.UP * 3.0).lerp(top, k) + fd.cross(Vector3.UP) * sin(k * PI) * 0.8
		head.global_position = p
		var aim := _hedef(hk, fd, 15.0, 0.0) - p
		if aim.length() > 0.1:
			head.look_at(p + aim, Vector3.UP), 0.0, 1.0, 0.7).set_ease(Tween.EASE_OUT)
	for i in 5:
		tw.tween_callback(func():
			var aimp: Vector3 = _hedef(hk, fd, 18.0, 1.0)
			var dd := (aimp - head.global_position).normalized()
			if is_instance_valid(hk["c"]):
				_spit(pj, v, hk["c"], head, jaw, dd))
		tw.tween_interval(0.25)
	tw.tween_property(head, "global_position:y", base.y - 5.0, 0.5).set_ease(Tween.EASE_IN)
	tw.tween_callback(head.queue_free)


## Nişan noktası: hedef (göğüs) / yoksa kişinin önü (eski satırlarla aynı); silinen nesne sözlükten denetlenir
static func _hedef(hk: Dictionary, fd: Vector3, ileri: float, yuk: float) -> Vector3:
	var tt = hk["t"]
	if tt != null and is_instance_valid(tt):
		return (tt as Node3D).global_position + Vector3.UP * yuk
	var cc = hk["c"]
	if is_instance_valid(cc):
		hk["son"] = (cc as Node3D).global_position + fd * ileri
	return hk.get("son", Vector3.ZERO)


## Eski oyun tarafı (birebir): çatlak boyu destan ölçeğiyle, 1.5 altı yok
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s := size * VFX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


static func _yarik(v: Dictionary, base: Vector3, uzak: float) -> void:
	var y := O.mi(v, "yarik", O.tas("D"), {}, false)
	O.sahne().add_child(y)
	y.global_position = base
	y.rotation.y = randf() * TAU
	O.surec(y, 3.3, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.25, 0.0, 1.0), 3.0)
		y.scale = Vector3(0.4 + 0.6 * u, maxf(0.02, u), 0.4 + 0.6 * u)
		y.set_instance_shader_parameter("sonum", clampf((x - 2.7) / 0.6, 0.0, 1.0)))
	O.YI.ekle(base, 3.0, O.YI.YARIK, 7.0)
	if uzak > 45.0:
		return
	for i in (4 if uzak < 25.0 else 2):
		var a := TAU * (i + randf_range(-0.25, 0.25)) / 4.0
		var dis := Vector3(cos(a), 0, sin(a))
		var k := O.mi(v, "tas_kenar%d" % i, O.tas("D"), {}, true)
		O.sahne().add_child(k)
		var p := Game.jutsu_floor_at(base + dis * randf_range(1.7, 2.3))
		var b0 := Basis(dis.cross(Vector3.UP).normalized(), randf_range(0.35, 0.6)) * Basis(Vector3.UP, randf() * TAU)
		O.surec(k, 3.3, func(x: float):
			var u := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 3.0)
			k.global_position = p + Vector3.UP * (-0.4 + 0.45 * u - 0.5 * clampf((x - 2.6) / 0.7, 0.0, 1.0))
			k.global_basis = b0
			k.set_instance_shader_parameter("sonum", clampf((x - 2.8) / 0.5, 0.0, 1.0)))
	var z := O.toz(24 if uzak < 25.0 else 10, 1.2, Vector3.UP, 55.0, 4.0, 9.0, ["C19668", "846349"], true, 0.9)
	O.sahne().add_child(z)
	z.global_position = base + Vector3.UP * 0.2
	z.get_tree().create_timer(1.3).timeout.connect(z.queue_free)


## Bir atış: damak gerilir, çene açılır, baş 0.25 m geri teper; mermi (eski motor mermisiyle birebir) ağızdan çıkar
static func _spit(pj, v: Dictionary, c: Node3D, head: Node3D, jaw: Node3D, dd: Vector3) -> void:
	if not is_instance_valid(head) or not is_instance_valid(c):
		return
	if is_instance_valid(jaw) and jaw.is_inside_tree():
		var jt := jaw.create_tween()
		jt.tween_property(jaw, "rotation:x", -0.6, 0.07)
		jt.tween_property(jaw, "rotation:x", 0.0, 0.16).set_delay(0.05)
	var g := head.get_child(0) as Node3D
	if g:
		var gt := g.create_tween()
		gt.tween_property(g, "position:z", 0.25, 0.06)
		gt.tween_property(g, "position:z", 0.0, 0.18)
	var pr = Projectile.new()
	pr.shooter = c
	pr.vel = dd * 26.0
	pr.radius = maxf(0.25, 0.9 * 0.6)
	pr.life = 2.6
	pr.info = Jutsu._inf(c, ID, 0.35)
	var ball := O.mi(v, "mermi", O.camur("M", 1.0), {"dalga": 0.04, "akis": 3.0, "sark": 0.04}, false)
	pr.add_child(ball)
	if O.kamera_uzak(head.global_position) < 35.0:
		var dam := O.toz(8, 0.15, Vector3.DOWN, 25.0, 0.3, 1.0, ["704C37", "392B28"], false, 0.45)
		pr.add_child(dam)
	pr.on_hit = func(pos: Vector3, _tg: Node3D) -> void:
		_leke(v, pos)
	pj.get_tree().current_scene.add_child(pr)
	pr.global_position = head.global_position + dd * 1.5
	pr.gravity = 4.0
	Sfx.play("water", head.global_position, 0.55, 0.45)   # boğuk gırtlak + balçık


## Çarpma: çamur ezilip yere yassı leke olarak yapışır (eğime oturur), birkaç ağır topak çevreye düşer
static func _leke(v: Dictionary, pos: Vector3) -> void:
	var g := Game.jutsu_floor_at(pos)
	var uzak := O.kamera_uzak(pos)
	if pos.y - g.y < 1.5:
		var l := O.mi(v, "leke", O.camur("M", 1.0), {"dalga": 0.015, "akis": 0.8}, false)
		O.sahne().add_child(l)
		l.global_position = g
		l.rotation.y = randf() * TAU
		DRAPE.auto(l)
		O.surec(l, 3.4, func(x: float):
			var u := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 3.0)
			l.scale = Vector3(0.3 + 0.7 * u, 1.0, 0.3 + 0.7 * u)
			l.set_instance_shader_parameter("sonum", clampf((x - 2.6) / 0.8, 0.0, 1.0)))
	if uzak > 40.0:
		return
	for i in (4 if uzak < 20.0 else 2):
		var b := O.mi(v, "mermi", O.camur("M", 1.0), {"dalga": 0.03, "akis": 2.0}, false)
		O.sahne().add_child(b)
		var p0 := pos + Vector3.UP * 0.2
		var a := randf() * TAU
		var hiz := Vector3(cos(a) * randf_range(2.0, 4.0), randf_range(2.0, 4.0), sin(a) * randf_range(2.0, 4.0))
		var s := randf_range(0.22, 0.35)
		var yer := Game.jutsu_floor_at(p0 + Vector3(hiz.x, 0, hiz.z) * 0.6).y + 0.05
		b.scale = Vector3.ONE * s
		O.surec(b, 1.2, func(x: float):
			var q := p0 + hiz * x + Vector3(0, -9.0 * x * x, 0)
			if q.y < yer:
				q.y = yer
				b.scale = Vector3(s * 1.4, s * 0.35, s * 1.4)   # yere yapışıp yassılaşır
			b.global_position = q
			b.set_instance_shader_parameter("sonum", clampf((x - 0.8) / 0.4, 0.0, 1.0)))
	Sfx.play("water", pos, 0.8, 0.5)
