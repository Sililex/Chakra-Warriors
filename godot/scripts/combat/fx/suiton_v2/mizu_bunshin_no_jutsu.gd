extends RefCounted
## Mizu Bunshin no Jutsu v2 (Suiton rehberi kart 027, palet W): birikintiden dikilen insan boyunda su klonu.
## Oynanış eskisiyle birebir (PathJutsu.p_mizu_bunshin_no_jutsu): meşguliyet 0.5, klon atanın 2.2 m yanında, 0.4 sn'de yem klon
## (decoy, 15; süreli değil, duman yok), sahibi düşer ya da 30 m'den uzaklaşırsa 0.5 sn'lik denetimde silinir; dağılınca savaş suyu 6 m.
## Görsel: plan/blender/suiton/v2/mizu_bunshin_no_jutsu.py → data/fx_mizu_bunshin_no_jutsu.bin. Önce iki ayak izi açılır, su kabuğu
## dizden omza aşağıdan yukarı katılaşır; klon belirdiği karede kabuk tepeden aşağı akar, saç / kıyafet uçlarından son damlalar düşer.
## Dağılmada omuzlar içe katlanır, su ayaklara yığılıp yana açılır. Klonun kendi iskeleti ve ömrü oyunun klonunda (görsel süre eklenmez).

const ID := "mizu_bunshin_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.5)
	var yon: Vector3 = c.face_dir()
	var at = pj.gp(c.global_position + c.face_dir().cross(Vector3.UP) * 2.2)
	var boy := clampf(float(c.get("height")) / 1.8 if c.get("height") != null else 1.0, 0.5, 4.0)
	_yuksel(v, at, yon, boy)
	Sfx.play("water", at, 1.1)
	var cw = weakref(c)
	pj.after(0.4, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var d = pj.decoy(cc, at, 15.0, func(pos):
			var g = pj.gp(pos)
			_coz(v, g, boy)
			SavasSuyu.bas(g, 6.0)
			Sfx.play("water", g, 1.0))
		if d:
			d.set("timed", false)
			d.set_meta("no_smoke", true)   # su kopya suya döner, duman yok
			_damlat(d, boy)
			var w = weakref(d)
			var bag := func(self_fn):
				var x = w.get_ref()
				if x == null or not is_instance_valid(x) or x.get("dead"):
					return
				var c2 = cw.get_ref()
				if c2 == null or not pj.live(c2) or x.global_position.distance_to(c2.global_position) > 30.0:
					x.queue_free()
					return
				pj.after(0.5, func(): self_fn.call(self_fn))
			bag.call(bag))


## 0-0.4: iki ayak izi açılır (çift sıçrama), kabuk aşağıdan yukarı katılaşır; 0.4-0.85: kabuk tepeden akıp ayaklara iner
static func _yuksel(v: Dictionary, at: Vector3, yon: Vector3, boy: float) -> void:
	var iz := O.mi(v, "izler", O.su("W"), {"akis": 0.4, "dalga": 0.02, "kopuk": 1.0})
	O.sahne().add_child(iz)
	iz.global_position = at + Vector3.UP * 0.02
	iz.global_basis = Basis.looking_at(yon, Vector3.UP)
	O.surec(iz, 1.6, func(x: float):
		var e := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 3.0)
		iz.scale = Vector3(0.4 + 0.6 * e, 1.0, 0.4 + 0.6 * e) * boy
		iz.set_instance_shader_parameter("sonum", clampf((x - 1.0) / 0.6, 0.0, 1.0)))
	var b := O.mi(v, "beden", O.su("W"), {"akis": -2.0, "dalga": 0.03, "salinim": 0.0, "kopuk": 1.0})
	O.sahne().add_child(b)
	b.global_position = at
	b.global_basis = Basis.looking_at(yon, Vector3.UP)
	b.scale = Vector3.ONE * boy
	b.set_instance_shader_parameter("sonum", 1.0)
	O.surec(b, 0.85, func(x: float):
		if x < 0.4:
			# dizden omza katılaşır (yüksek A = alt önce görünür)
			var u := x / 0.4
			b.set_instance_shader_parameter("sonum", 1.0 - u * u * (3.0 - 2.0 * u))
			b.set_instance_shader_parameter("akis", -2.0)
		else:
			var u := (x - 0.4) / 0.45
			b.set_instance_shader_parameter("sonum", clampf(u * 1.05, 0.0, 1.0))
			b.set_instance_shader_parameter("akis", 3.0)
			b.global_position = at + Vector3.DOWN * 0.15 * u * boy)
	var d := O.damla(8, 0.25, Vector3.UP, 40.0, 1.5, 3.0, ["C3F4FA", "289BBF"], true)
	O.sahne().add_child(d)
	d.global_position = at + Vector3.UP * 0.1
	d.get_tree().create_timer(1.0).timeout.connect(d.queue_free)


## Klon belirince saç ve kıyafet uçlarından son damlalar (1.2 sn, klona bağlı; klonla birlikte silinir)
static func _damlat(d: Node3D, boy: float) -> void:
	var p := O.damla(10, 0.25 * boy, Vector3.DOWN, 15.0, 0.1, 0.5, ["C3F4FA", "289BBF"], false)
	d.add_child(p)
	p.position = Vector3(0, 1.45 * boy, 0)
	var tut := {"p": p}
	p.get_tree().create_timer(1.2).timeout.connect(func():
		var q = tut.get("p")
		if is_instance_valid(q):
			q.emitting = false)


## Dağılma: omuzlar içe katlanıp ayaklara yığılır (0.3 sn), su yana açılır, ıslak iz kalır
static func _coz(v: Dictionary, g: Vector3, boy: float) -> void:
	var y := O.mi(v, "yigin", O.su("W"), {"akis": 2.5, "dalga": 0.05, "kopuk": 1.0})
	O.sahne().add_child(y)
	y.global_position = g
	y.rotation.y = randf() * TAU
	O.surec(y, 0.45, func(x: float):
		var u := x / 0.45
		y.scale = Vector3((0.5 + 0.8 * u) * boy, maxf(0.05, (1.6 - 1.55 * u * u)) * boy, (0.5 + 0.6 * u) * boy)
		y.set_instance_shader_parameter("sonum", clampf((u - 0.5) / 0.5, 0.0, 1.0)))
	var a := O.mi(v, "yayil", O.su("W"), {"akis": 1.5, "dalga": 0.03, "kopuk": 1.0})
	O.sahne().add_child(a)
	a.global_position = g + Vector3.UP * 0.02
	a.rotation.y = y.rotation.y
	O.surec(a, 1.1, func(x: float):
		var e := 1.0 - pow(1.0 - clampf((x - 0.12) / 0.45, 0.0, 1.0), 2.0)
		a.scale = Vector3(0.2 + 1.3 * e, 1.0, 0.2 + 1.3 * e) * boy
		a.set_instance_shader_parameter("sonum", clampf((x - 0.55) / 0.55, 0.0, 1.0)))
	if O.kamera_uzak(g) < 40.0:
		var d := O.damla(16, 0.4, Vector3.UP, 70.0, 2.0, 5.0, ["C3F4FA", "289BBF"], true)
		O.sahne().add_child(d)
		d.global_position = g + Vector3.UP * 1.0
		d.get_tree().create_timer(1.2).timeout.connect(d.queue_free)
	var tx = (v.get("t", {}) as Dictionary).get("islak")
	if tx:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = tx
		dc.size = Vector3(3.2 * boy, 2.0, 3.2 * boy)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = g + Vector3.UP * 0.4
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(4.0)
		tw.tween_property(dc, "modulate:a", 0.0, 1.5)
		tw.tween_callback(dc.queue_free)
