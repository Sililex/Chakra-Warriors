extends RefCounted
## Fūton: Ryū no Ōshigoto v2 (Fūton rehberi kart 056): rüzgârdan ince uzun ejder kıvrılarak hedefe dalar, çarptığı yerde girdap kopar.
## Oynanış eskisiyle birebir (futon_fx_c.futon_ryu_no_oshigoto): meşguliyet 0.9, hedef 34 m, çıkış başın üstü (2 m) + 1 m önde,
## 0.3 sn sonra mermi (nişan + 0.3 yukarı, hız 16, güdümlü, dönüş 2.0, ömür 3.0, yarıçap 1.3, çarpan 1.6, savurma 14, fırlatma 6, ağır),
## çarpmada sarsıntı 0.6; rüzgâr sesi.
## Görsel: plan/blender/futon/v2/futon_ryu_no_oshigoto.py → data/fx_futon_ryu_no_oshigoto.bin (baş, kaş / bıyık, girdap).
## Hazırlıkta önce kaşlar ve bıyıklar, sonra çene çizilir. Baş dalışı yönetir; gövde (ayrı kök) merminin gerçek izinden her kare kurulan
## şerittir, boyun S kıvrımıyla izler, kuyruk üç ince şeride ayrılır; erken çarpmada iz son geçerli noktada söner. Burun temasında
## boyun kendi üstüne sarılıp yerel girdap olur. Damla / köpük yok.

const ID := "futon_ryu_no_oshigoto"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const D3 := ["4B8589", "A6DFCF", "E4FFF5"]
const IZ_N := 36          # gövde noktası
const IZ_ARA := 0.32      # noktalar arası (m) → ~11 m gövde


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 34.0)
	var from = c.global_position + Vector3.UP * 2.0 + c.face_dir()
	if not v.is_empty():
		_dogus(v, from, c.face_dir())
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var head = Node3D.new()
		var pr = pj.shot(c, from, (pj.aim_at(c, tt, from) + Vector3.UP * 0.3).normalized(), 16.0, head, pj.inf(c, ID, 1.6, {"knock": 14.0, "launch": 6.0, "kind": "heavy", "element": "fuuton"}), tt, false, 3.0, func(p, _h):
			if not v.is_empty():
				_girdap(v, p)
			pj.shake(0.6))
		pr.homing_turn = 2.0
		pr.radius = 1.3
		if not v.is_empty():
			_bas(v, head)
			_govde(pr))
	Sfx.play("wind", c.global_position, 0.9)


## Hazırlık 0.3 sn: çıkış noktasında kaş + bıyık çizilir, sonra çene; mermi başı aynı yerde devralır
static func _dogus(v: Dictionary, from: Vector3, fd: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = from
	fd.y = 0.0
	kok.global_basis = Basis.looking_at(fd.normalized() if fd.length() > 0.1 else Vector3.FORWARD, Vector3.UP)
	var D := O.akim(D3)
	var ks := O.mi(v, "kas", D, {"yuru": 0.0, "akis": 7.0, "bosluk": 0.2, "salinim": 0.04})
	var bs := O.mi(v, "bas", D, {"yuru": 0.0, "akis": 5.0, "bosluk": 0.1})
	kok.add_child(ks)
	kok.add_child(bs)
	O.surec(kok, 0.3, func(x: float):
		ks.set_instance_shader_parameter("yuru", minf(1.05, x / 0.18))
		bs.set_instance_shader_parameter("yuru", clampf((x - 0.12) / 0.16, 0.0, 1.05))
		kok.scale = Vector3.ONE * (0.6 + 0.4 * x / 0.3))


static func _bas(v: Dictionary, head: Node3D) -> void:
	var D := O.akim(D3)
	head.add_child(O.mi(v, "bas", D, {"akis": 5.0, "bosluk": 0.1}))
	head.add_child(O.mi(v, "kas", D, {"akis": 7.0, "bosluk": 0.2, "salinim": 0.05}))
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("wind")
	a.unit_size = 6.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.6))
	a.pitch_scale = 1.5
	a.autoplay = true
	head.add_child(a)


## Gövde: ayrı kökte ImmediateMesh şerit; mermi noktalarından her kare kurulur (S kıvrımı + üç kuyruk şeridi). Mermi bitince söner.
static func _govde(pr: Node3D) -> void:
	var mi := MeshInstance3D.new()
	var im := ImmediateMesh.new()
	mi.mesh = im
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	O.sahne().add_child(mi)
	mi.global_transform = Transform3D.IDENTITY
	var D := O.akim(D3)
	mi.material_override = D
	mi.set_instance_shader_parameter("akis", 6.0)
	mi.set_instance_shader_parameter("bosluk", 0.15)
	var pw: WeakRef = weakref(pr)
	var iz: Array = [pr.global_position]
	var dur := {"son": -1.0}
	O.surec(mi, 8.0, func(x: float):
		var p = pw.get_ref()
		var canli: bool = p != null and is_instance_valid(p) and not p.get("dead")
		if canli:
			var q: Vector3 = p.global_position
			if q.distance_to(iz[0]) >= IZ_ARA:
				iz.push_front(q)
				if iz.size() > IZ_N:
					iz.pop_back()
			else:
				iz[0] = q
		else:
			if dur["son"] < 0.0:
				dur["son"] = x
			var k := clampf((x - dur["son"]) / 0.35, 0.0, 1.0)
			mi.set_instance_shader_parameter("sonum", k)
			if k >= 1.0:
				mi.queue_free()
				return
		_kur(im, iz, x))


static func _kur(im: ImmediateMesh, iz: Array, tm: float) -> void:
	im.clear_surfaces()
	var n := iz.size()
	if n < 3:
		return
	var cam := (Engine.get_main_loop() as SceneTree).root.get_viewport().get_camera_3d()
	var cp: Vector3 = cam.global_position if cam else Vector3.ZERO
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	# şerit: 0 = ana gövde (baştan kuyruğa incelir), 1-2 = kuyruğun son üçte birinde ayrılan ince şeritler
	for s in 3:
		var bas_i := 0 if s == 0 else int(n * 0.55)
		var onc := []
		for i in range(bas_i, n):
			var u := float(i) / float(IZ_N - 1)
			var p: Vector3 = iz[i]
			var tg: Vector3 = (iz[maxi(i - 1, 0)] - iz[mini(i + 1, n - 1)])
			tg = tg.normalized() if tg.length() > 0.001 else Vector3.FORWARD
			var yan := tg.cross(Vector3.UP)
			yan = yan.normalized() if yan.length() > 0.01 else Vector3.RIGHT
			var ust := yan.cross(tg).normalized()
			# boyun S kıvrımı: baştan uzaklaştıkça artan dalga (yan + yukarı), zamanla akar
			var dal := sin(u * 9.0 - tm * 7.0) * 0.55 * smoothstep(0.0, 0.25, u)
			p += yan * dal + ust * cos(u * 7.0 - tm * 6.0) * 0.3 * smoothstep(0.0, 0.3, u)
			var gen := lerpf(0.75, 0.12, u)
			if s > 0:
				var ay := smoothstep(0.55, 1.0, u)
				p += (yan * (1.0 if s == 1 else -1.0) * 0.9 + ust * 0.3) * ay
				gen = 0.14 * (1.0 - u) + 0.04
			# şerit yüzü kameraya dönük (ince kalmasın)
			var bak := (cp - p)
			var w := tg.cross(bak.normalized() if bak.length() > 0.1 else ust).normalized()
			onc.append([p - w * gen * 0.5, p + w * gen * 0.5, u])
		for i in onc.size() - 1:
			var a: Array = onc[i]
			var b: Array = onc[i + 1]
			var ra := clampf(float(a[2]) * 1.1, 0.0, 1.0)
			var rb := clampf(float(b[2]) * 1.1, 0.0, 1.0)
			var g := 1.0 if s == 0 else 0.7
			var aa := 1.0 - 0.6 * float(a[2])
			var ab := 1.0 - 0.6 * float(b[2])
			var ua := float(a[2]) * 6.0
			var ub := float(b[2]) * 6.0
			_v(im, a[0], Color(ra, g, s * 0.3, aa), Vector2(ua, 0.0))
			_v(im, b[0], Color(rb, g, s * 0.3, ab), Vector2(ub, 0.0))
			_v(im, b[1], Color(rb, g, s * 0.3, ab), Vector2(ub, 1.0))
			_v(im, a[0], Color(ra, g, s * 0.3, aa), Vector2(ua, 0.0))
			_v(im, b[1], Color(rb, g, s * 0.3, ab), Vector2(ub, 1.0))
			_v(im, a[1], Color(ra, g, s * 0.3, aa), Vector2(ua, 1.0))
	im.surface_end()


static func _v(im: ImmediateMesh, p: Vector3, col: Color, uv: Vector2) -> void:
	im.surface_set_color(col)
	im.surface_set_uv(uv)
	im.surface_set_normal(Vector3.UP)
	im.surface_add_vertex(p)


## Burun teması: boyun kendi üstüne sarılır → yerel girdap (0.9 sn); yerde çim yatar, zemin renginde toz
static func _girdap(v: Dictionary, p: Vector3) -> void:
	var g: Vector3 = FutonLib.floor_at(p)
	var yerde := p.y - g.y < 4.0
	var base := Vector3(p.x, minf(p.y, g.y + 0.2), p.z) if yerde else p - Vector3.UP * 1.0
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = base
	var m := O.mi(v, "girdap", O.akim(D3), {"yuru": 0.0, "akis": -8.0, "bosluk": 0.25})
	kok.add_child(m)
	O.surec(kok, 0.9, func(x: float):
		var u := x / 0.9
		m.set_instance_shader_parameter("yuru", minf(1.05, u * 3.5))
		m.set_instance_shader_parameter("sonum", clampf((u - 0.5) / 0.5, 0.0, 1.0))
		m.rotation.y = x * 8.0
		kok.scale = Vector3(1.0, 0.5 + 0.6 * minf(1.0, u * 2.5), 1.0))
	Sfx.play("wind", base, 1.4, 0.7)
	if yerde:
		O.YI.ekle(g, 4.0, O.YI.RUZGAR, 0.9, Vector3.ZERO, 1.3)
		var uzak := O.kamera_uzak(g)
		if uzak < 45.0:
			var gc: Color = FutonLib.ground_col(g)
			var z := O.zerre(16 if uzak < 20.0 else 7, 2.0, Vector3.UP, 60.0, 2.0, 5.0, [gc, gc.darkened(0.3)])
			O.sahne().add_child(z)
			z.global_position = g + Vector3.UP * 0.3
			z.get_tree().create_timer(1.3).timeout.connect(z.queue_free)
