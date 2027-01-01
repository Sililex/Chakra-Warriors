extends RefCounted
## Doton: Nogarenu Kurushimi v2 (Doton rehberi kart 051): çevreyi kapatan kesintisiz kaya halkası.
## Oynanış eskisiyle birebir (PathJutsu.p_doton_kakure_kumo + _wall_block): meşguliyet 1.0, hedef menzili 22 (yoksa 9 m önü),
## 8 duvar bloğu yarıçap 3.2'de dışa bakar; her biri GERÇEK katı (StaticBody3D, kutu 2.8 × 4.5 × 1.2) gecikmesinden sonra 0.3 sn'de
## boyuna büyür, 3.0 sn durur, 0.4 sn'de iner ve silinir (ölçek kökte, eskisi gibi). 0.35 sn'de 3 m içindekiler 3 sn bağlanır,
## hasar 0.6 (savurma yok, ağır). Ses aynı.
## Gecikmeler eskisinin kümesi (0, 0.04 … 0.28): sıra hedefin arkasından başlar, çağırana bakan aralık en son kapanır (kart 051:
## "önde dar aralık bırak, son parçalar yaklaşarak açıklığı kapatsın"). Çarpışma kutusunun yeri / boyu / ömrü değişmedi.
## Görsel: plan/blender/doton/v2/doton_kakure_kumo.py → data/fx_doton_kakure_kumo.bin. Görünen duvar çarpışma kutusuyla aynı ölçü;
## esnemez: kutu boyuna büyürken taş yerin altından KAYARAK çıkar (tepe her an kutunun tepesinde). Çözülme: son birleşimden dışa.

const ID := "doton_kakure_kumo"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 22.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	var v := O.yukle(ID)
	# gecikme sırası: çağırana bakan blok en son (aynı 8 gecikme değeri)
	var dc := c.global_position - at
	dc.y = 0.0
	var on := dc.normalized() if dc.length() > 0.1 else Vector3.FORWARD
	var sira: Array = []
	for k in 8:
		var a = TAU * k / 8.0
		sira.append([-Vector3(cos(a), 0, sin(a)).dot(on), k])
	sira.sort_custom(func(x, y): return x[0] > y[0])
	var gec := {}
	for i in 8:
		gec[sira[i][1]] = i * 0.04
	for k in 8:
		var a = TAU * k / 8.0
		_wall_block(pj, v, at + Vector3(cos(a), 0, sin(a)) * 3.2, Vector3(cos(a), 0, sin(a)), 2.8, 4.5, 3.0, float(gec[k]), k, at)
	var h := {"c": c}   # gecikmeli işlev serbest kalmış düğüm yakalamasın
	pj.after(0.35, func():
		var c2 = h["c"]
		if not is_instance_valid(c2):
			return
		for e in pj.enemies_near(c2, at, 3.0):
			if pj.live(e) and e.has_method("apply_status"):
				e.apply_status("bind", 3.0)
				pj.hit(c2, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c2, ID, 0.6, {"knock": 0.0, "kind": "heavy", "element": "doton"})))
	Sfx.play("earth", at, 0.7)


## Eski _wall_block'un fiziksel kısmı birebir (kök + StaticBody3D + BoxShape3D, kökte ölçek tween'i); görsel kendi modelimiz
static func _wall_block(pj, v: Dictionary, at: Vector3, d: Vector3, w: float, h: float, dur: float, delay: float, k: int, merkez: Vector3) -> Node3D:
	var root = Node3D.new()
	pj.get_tree().current_scene.add_child(root)
	root.global_position = pj.gp(at)
	root.look_at(root.global_position + d, Vector3.UP)
	var sb = StaticBody3D.new()
	var cs = CollisionShape3D.new()
	var sh = BoxShape3D.new()
	sh.size = Vector3(w, h, 1.2)
	cs.shape = sh
	cs.position = Vector3.UP * h * 0.5
	sb.add_child(cs)
	root.add_child(sb)
	root.scale = Vector3(1, 0.02, 1)
	var tw = root.create_tween()
	tw.tween_interval(delay)
	tw.tween_property(root, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_QUAD)
	tw.tween_interval(dur)
	tw.tween_property(root, "scale", Vector3(1, 0.02, 1), 0.4)
	tw.tween_callback(root.queue_free)
	if not v.is_empty():
		_gorsel(pj, v, root, h, dur, delay, k, merkez)
	return root


## Görsel duvar: kökle aynı yer / yön, ölçeksiz; tepe her karede kutunun tepesinde (yerden kayarak çıkar / iner).
## Eğimde etek: dört köşenin zemini okunur, en alçak köşe kadar etek aşağı uzanır (model 0.8 m etekli).
static func _gorsel(pj, v: Dictionary, root: Node3D, h: float, dur: float, delay: float, k: int, merkez: Vector3) -> void:
	var uzak := O.kamera_uzak(root.global_position)
	var gk := Node3D.new()
	O.sahne().add_child(gk)
	gk.global_transform = Transform3D(root.global_basis.orthonormalized(), root.global_position)
	var m := O.mi(v, "sert_duvar%d" % (k % 2), O.tas("S"), {"titre": 0.0})
	gk.add_child(m)
	var b: Basis = gk.global_basis
	var dmin := 0.0
	for sx in [-1.4, 1.4]:
		for sz in [-0.6, 0.6]:
			var q: Vector3 = DotonLib.floor_at(gk.global_position + b.x * sx + b.z * sz)
			dmin = minf(dmin, q.y - gk.global_position.y)
	if dmin < -0.6:   # dik yamaç: etek yere kadar (yalnız alt kısım uzar, yürünür tepe kutuda kalır)
		m.scale = Vector3(1, 1.0 + (-dmin - 0.6) / (h + 0.8), 1)
		m.position.y = (h * (1.0 - m.scale.y))
	var rw: WeakRef = weakref(root)
	var gw: WeakRef = weakref(gk)
	var toplam := delay + 0.3 + dur + 0.4
	var y0 := m.position.y
	var durum := [false, false]
	O.surec(gk, toplam + 0.05, func(x: float):
		var r = rw.get_ref()
		var g = gw.get_ref()
		if g == null:
			return
		var sy: float = r.scale.y if r != null else 0.02
		m.position.y = y0 - h * (1.0 - sy)
		# yükselişte kısa titreme; inerken son birleşimden dışa çözülme
		var yuk := clampf((x - delay) / 0.3, 0.0, 1.0)
		m.set_instance_shader_parameter("titre", 0.025 * (1.0 - yuk) if yuk > 0.0 and yuk < 1.0 else 0.0)
		var cik := clampf((x - (delay + 0.3 + dur)) / 0.4, 0.0, 1.0)
		m.set_instance_shader_parameter("sonum", cik * 0.9)
		if yuk > 0.0 and not durum[0]:
			durum[0] = true
			_cikis(g.global_position, g.global_basis, uzak)
		if cik > 0.0 and not durum[1]:
			durum[1] = true
			_kopar(v, g.global_position, g.global_basis, merkez, uzak))


## Yükseliş: duvar dibinde zemine bastırılmış kırıntı (opak, ayak altında), yerde yarık izi
static func _cikis(p: Vector3, b: Basis, uzak: float) -> void:
	O.YI.ekle(p, 1.6, O.YI.YARIK, 4.0)
	if uzak > 60.0:
		return
	var tz := O.toz(12 if uzak < 25.0 else 5, 1.2, Vector3.UP, 55.0, 1.0, 3.0, ["BA9268", "5A4536"])
	var pm := tz.process_material as ParticleProcessMaterial
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(1.4, 0.1, 0.7)
	O.sahne().add_child(tz)
	tz.global_transform = Transform3D(b, p + Vector3.UP * 0.1)
	tz.get_tree().create_timer(1.0).timeout.connect(tz.queue_free)


## Kilit kalkarken tepe köşesinden iki parça dışa kopup düşer, oturur, çözülür
static func _kopar(v: Dictionary, p: Vector3, b: Basis, merkez: Vector3, uzak: float) -> void:
	if uzak > 45.0:
		return
	var dis := p - merkez
	dis.y = 0.0
	dis = dis.normalized() if dis.length() > 0.1 else -b.z
	var mat := O.tas("S")
	for i in 2:
		var m := O.mi(v, "kaya%d" % randi_range(0, 2), mat, {})
		O.sahne().add_child(m)
		var p0 := p + Vector3.UP * randf_range(2.8, 3.8) + b.x * randf_range(-1.1, 1.1) + dis * 0.6
		m.global_position = p0
		m.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		var st := {"p": p0, "v": dis * randf_range(1.5, 3.0) + Vector3.UP * randf_range(0.5, 1.5), "t": 0.0, "otur": -1.0}
		var yer: float = DotonLib.floor_at(p0 + dis * 1.5).y + 0.2
		var sp := Vector3(randf_range(-5, 5), randf_range(-2, 2), randf_range(-5, 5))
		var mw: WeakRef = weakref(m)
		O.surec(m, 1.5, func(x: float):
			var dt := clampf(x - float(st["t"]), 0.0, 0.05)
			st["t"] = x
			var mm = mw.get_ref()
			if mm == null:
				return
			if float(st["otur"]) < 0.0:
				var vel: Vector3 = st["v"] + Vector3.DOWN * 20.0 * dt
				var q: Vector3 = st["p"] + vel * dt
				mm.rotation += sp * dt
				if q.y < yer:
					q.y = yer
					st["otur"] = x
				st["v"] = vel
				st["p"] = q
				mm.global_position = q
			else:
				mm.set_instance_shader_parameter("sonum", clampf((x - float(st["otur"]) - 0.2) / 0.4, 0.0, 1.0)))
