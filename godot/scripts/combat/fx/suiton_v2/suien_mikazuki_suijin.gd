extends RefCounted
## Suien: Mikazuki Suijin v2 (Suiton rehberi kart 104): yelpaze halinde ayrılan oyuk yeşil hilaller. Palet G.
## Oynanış eskisiyle birebir (suiton_g22.mikazuki_suijin): hedef menzili 30, meşguliyet 0.55, "slash_c" 1.5; 0.08 / 0.16 / 0.24 / 0.32 / 0.40 sn'de
## BEŞ ayrı mermi (sayı sabit görsel değil: her gerçek mermiye bir hilal), hedef yokken açı adımı 0.14, geçerli hedefte 0.10 rad;
## hız 46, yarıçap 1.25, ömür 1.1, hasar 0.32 × klan çarpanı, savurma 7, ağır; isabette ıslak 4 sn.
## Görsel: plan/blender/suiton/v2/suien_mikazuki_suijin.py → data/fx_suien_mikazuki_suijin.bin. Hazırlıkta ön kol boyunca sarmal su sıkışır;
## her çıkışta ayrı hilal kopar (iç kontur düzgün, dış damlalı), kısa kesik kuyruk; temasta uçlar ikişer ince damlaya ayrılır, hedefte kısa parıltı.

const ID := "suien_mikazuki_suijin"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _S():
	return LazyFx.g("SuienFX")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 30.0)
	var fw: Vector3 = pj.fwd(c, tt)
	pj.busy(c, 0.55)
	_S()._face(c, c.global_position + fw)
	pj.anim(c, "slash_c", 1.5)
	var host: Node = _S()._host(c)
	var m: float = _S()._mult(c)
	_sikis(v, pj, c, fw)
	var h := {"c": c, "tt": tt}   # sonra çalışan işlevler düğümleri sözlükten alır (silinmiş yakalama hatası olmasın)
	for k in 5:
		pj.after(0.08 + k * 0.08, func():
			var c1 = h["c"]
			if not is_instance_valid(c1) or not pj.live(c1):
				return
			var t1 = h["tt"]
			if t1 != null and not is_instance_valid(t1):
				t1 = null
			var dir: Vector3 = fw.rotated(Vector3.UP, (k - 2) * 0.14)
			if t1 != null and pj.live(t1):
				var aim: Vector3 = (t1.global_position + Vector3.UP * 1.1) - (c1.global_position + Vector3.UP * 1.3)
				dir = aim.normalized().rotated(Vector3.UP, (k - 2) * 0.1)
			var pr := Projectile.new()
			pr.shooter = c1
			pr.vel = dir * 46.0
			pr.radius = 1.25
			pr.life = 1.1
			pr.info = pj.inf(c1, ID, 0.32 * m, {"knock": 7.0, "kind": "heavy", "element": "suiton", "dir": dir})
			var vis := _hilal(v, k, O.kamera_uzak(c1.global_position))
			vis.rotation.z = (k - 2) * 0.12
			pr.add_child(vis)
			var rz: float = vis.rotation.z
			pr.on_hit = func(pos: Vector3, tgt: Node3D) -> void:
				_dagil(v, pos, dir, rz, tgt)
				if tgt != null:
					pj.st(tgt, "wet", 4.0)
			var yas := [0.0]
			var hv := {"v": vis}
			pr.on_tick = func(_p, dt: float) -> void:
				yas[0] += dt
				if is_instance_valid(hv["v"]):
					_ucus(hv["v"], yas[0])
			host.add_child(pr)
			pr.global_transform = Transform3D(Basis.looking_at(dir, Vector3.UP), c1.global_position + Vector3.UP * 1.3 + dir * 0.9)
			Sfx.play("swing", c1.global_position, 1.3, 0.6)
			Sfx.play("clink", c1.global_position, 1.6 + 0.08 * k, 0.18))   # sıralı cam kesişi


## Ön kol boyunca sıkışan sarmal su (0.45 sn, sağ ele bağlı, her kare)
static func _sikis(v: Dictionary, pj, c: Node3D, fw: Vector3) -> void:
	if v.is_empty():
		return
	var s := O.mi(v, "sikis", O.su("G", 0.6), {"dalga": 0.01, "akis": 6.0, "kopuk": 1.0})
	O.sahne().add_child(s)
	var hc := {"c": c}
	O.surec(s, 0.45, func(x: float):
		var cc = hc["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		var h: Vector3 = pj.hand_pos(cc, true)
		s.global_position = h - fw * 0.35
		s.look_at(s.global_position - fw, Vector3.UP)   # model +Y (oyunda -Z) dirseğe doğru: el -> dirsek
		var u := clampf(x / 0.08, 0.0, 1.0)
		s.scale = Vector3(1.0 - 0.35 * clampf(x / 0.4, 0.0, 1.0), 1.0 - 0.35 * clampf(x / 0.4, 0.0, 1.0), u)
		s.rotation.z += 0.25
		s.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.1, 0.0, 1.0)))


## Hilal + kısa kuyruk (-Z ileri); ilk 0.05 sn'de kopar ve açılır
static func _hilal(v: Dictionary, k: int, uzak: float) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	var mt := O.su("G", 0.6)
	g.add_child(O.mi(v, "hilal", mt, {"dalga": 0.02, "akis": 3.5, "salinim": 0.04, "kopuk": 1.0, "evre": k * 1.7}))
	if uzak < 50.0:
		g.add_child(O.mi(v, "kuyruk", mt, {"dalga": 0.0, "akis": 6.0, "kopuk": 0.0}))
	g.scale = Vector3(0.3, 1.0, 0.3)
	return kok


static func _ucus(vis: Node3D, t: float) -> void:
	var g: Node3D = vis.get_node_or_null("g")
	if g == null:
		return
	var u := clampf(t / 0.05, 0.0, 1.0)
	g.scale = Vector3(0.3 + 0.7 * u, 1.0, 0.3 + 0.7 * u) * (1.0 + 0.03 * sin(t * 37.0))


## Temas: uçlar ikişer ince yeşil damlaya ayrılır + hilalin kısa kırılması; hedefte kısa ıslaklık parıltısı
static func _dagil(v: Dictionary, pos: Vector3, dir: Vector3, rz: float, tgt: Node3D) -> void:
	Sfx.play("water", pos, 1.4, 0.5)
	if v.is_empty() or O.kamera_uzak(pos) > 60.0:
		return
	var b := Basis.looking_at(dir, Vector3.UP).rotated(dir, -rz) if dir.length() > 0.1 else Basis()
	var mt := O.su("G", 0.6)
	var kr := O.mi(v, "hilal", mt, {"dalga": 0.03, "kopuk": 1.0})
	O.sahne().add_child(kr)
	kr.global_transform = Transform3D(b, pos)
	O.surec(kr, 0.18, func(x: float):
		var u := x / 0.18
		kr.scale = Vector3(1.0 + 0.5 * u, 1.0 - 0.6 * u, 1.0 - 0.5 * u)
		kr.set_instance_shader_parameter("sonum", u))
	var yan: Vector3 = b.x
	for s in [-1.0, 1.0]:
		var uc: Vector3 = pos + yan * s * 1.1 - dir * 0.6
		for j in 2:
			var dm := O.mi(v, "damla", mt, {"dalga": 0.0, "kopuk": 1.0})
			O.sahne().add_child(dm)
			dm.global_position = uc
			var vel: Vector3 = (yan * s * (0.6 + 0.5 * j) + dir * 0.3 + Vector3.UP * (0.4 + 0.5 * j)).normalized() * randf_range(5.0, 7.5)
			dm.look_at(uc + vel, Vector3.UP if absf(vel.normalized().y) < 0.95 else Vector3.RIGHT)
			var hiz := [vel]
			O.surec(dm, 0.5, func(x: float):
				hiz[0] += Vector3(0, -14.0, 0) / 60.0
				dm.global_position += (hiz[0] as Vector3) / 60.0
				dm.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.2, 0.0, 1.0)))
	if tgt != null and is_instance_valid(tgt):
		var boy := float(tgt.get("height")) if tgt.get("height") != null else 1.8
		var pa := O.mi(v, "parilti", mt, {"dalga": 0.0, "kopuk": 1.0})
		var hp := Node3D.new()
		tgt.add_child(hp)
		hp.position = Vector3(randf_range(-0.2, 0.2), boy * 0.65, 0.25)
		hp.add_child(pa)
		O.surec(hp, 0.35, func(x: float):
			var u := x / 0.35
			var cam: Camera3D = pa.get_viewport().get_camera_3d() if pa.is_inside_tree() else null
			if cam and cam.global_position.distance_to(pa.global_position) > 0.1:
				pa.global_basis = Basis.looking_at(cam.global_position - pa.global_position, Vector3.UP).rotated(cam.global_basis.z, u * 1.5)
			pa.scale = Vector3.ONE * sin(u * PI) * 1.2)
