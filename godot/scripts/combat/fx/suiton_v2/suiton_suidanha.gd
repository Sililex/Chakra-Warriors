extends RefCounted
## Suiton: Suidanha v2 (Suiton rehberi kart 043): kıl kadar ince kesici basınç çizgisi.
## Oynanış eskisiyle birebir (suiton_g2.suidanha): meşguliyet 1.0, hedef 22 m, 0.8 sn'de -0.5 → +0.5 rad savrulma (1/30 sn adım),
## her 4. adımda 20 m / 5° / 3 m kesme bölgesi (hasar 0.68, knock 3, heavy, kanama 3; her hedef bir kez).
## Görsel: plan/blender/suiton/v2/suiton_suidanha.py → data/fx_suiton_suidanha.bin. Ağızda küçük beyaz kama, düz çekirdek + akan kesik
## kenar püskürtüsü; engelde doku sıkışmadan kesilir (çözülme sınırı), uzakta çizgi kalınlaşır (kaybolmaz); temasta yüzeyde keskin
## yarım ay + dik ince sis; zeminde ince ıslak yarıklar (eski yerlerinde). Görsel kesik kalıcı yıkım yapmaz.

const ID := "suiton_suidanha"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
const BOY := 20.0


static func _agiz(c: Node3D) -> Vector3:
	var ba = KA.agiz_bagla(c)
	if ba != null and (ba as Node3D).is_visible_in_tree():
		var p: Vector3 = ba.global_position
		if p.distance_to(c.global_position) < 4.0 and p.y > c.global_position.y + 0.3:
			return p + ba.global_basis.y.normalized() * 0.06 + c.face_dir() * 0.2
	return c.global_position + Vector3.UP * 1.55 + c.face_dir() * 0.4


static func _yon(n: Node3D, d: Vector3) -> void:
	var y := d.normalized()
	n.global_basis = Basis.looking_at(y, Vector3.UP if absf(y.y) < 0.98 else Vector3.RIGHT)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 22.0)
	var d = pj.fwd(c, tt)
	var cut: Array = []
	var cw = weakref(c)
	# --- oynanış (eskisiyle aynı adımlar)
	pj.every(0.8, 1.0 / 30.0, func(i, k):
		var cc: Node3D = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var dd = d.rotated(Vector3.UP, lerpf(-0.5, 0.5, k))
		if i % 4 == 0:
			var from := _agiz(cc)
			_yarik(pj, v, pj.gp(from + dd * randf_range(13.0, 17.0)), dd)
			cut.append_array(Combat.hit_zone(cc, cc.global_position, dd, 20.0, 5.0, 3.0, pj.inf(cc, "suiton_suidanha", 0.68, {"knock": 3.0, "kind": "heavy", "element": "suiton", "bleed": 3.0}), cut)), Callable())
	# --- görsel: kare kare (60+) jet
	var J := O.su("J", 0.6)
	var beam := Node3D.new()
	O.sahne().add_child(beam)
	var mo0 := _agiz(c)
	beam.global_position = mo0
	_yon(beam, d.rotated(Vector3.UP, -0.5))
	var g := Node3D.new()
	beam.add_child(g)
	var jet := O.mi(v, "jet", J, {"akis": 6.0, "dalga": 0.0, "kopuk": 1.0})
	var pk := O.mi(v, "puskurtu", J, {"akis": 9.0, "dalga": 0.01, "salinim": 0.0, "kopuk": 1.0})
	var kama := O.mi(v, "kama", J, {"akis": 0.0, "dalga": 0.0})
	g.add_child(jet)
	g.add_child(pk)
	g.add_child(kama)
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("water")
	a.unit_size = 6.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.6))
	a.pitch_scale = 1.9
	a.autoplay = true
	beam.add_child(a)
	var son := [0.0, 0.0]   # son temas efekti zamanı, sis zamanı
	O.surec(beam, 1.0, func(x: float):
		var cc: Node3D = cw.get_ref()
		if cc == null or not pj.live(cc):
			beam.visible = false
			return
		var k := clampf(x / 0.8, 0.0, 1.0)
		var dd: Vector3 = d.rotated(Vector3.UP, lerpf(-0.5, 0.5, k))
		var from := _agiz(cc)
		beam.global_position = from
		_yon(beam, dd)
		# doğuş 0.06 sn: kama önde belirir, çekirdek fırlar; bitiş 0.8-1.0: kökten kopup uca çekilir
		var uz := _engel(cc, from, dd)
		var dogus := clampf(x / 0.06, 0.0, 1.0)
		var L := uz * dogus
		var s := (1.0 - L / BOY) / 1.15
		if x > 0.8:
			s = lerpf(s, 1.0, (x - 0.8) / 0.2)
		jet.set_instance_shader_parameter("sonum", s)
		pk.set_instance_shader_parameter("sonum", s + 0.05)
		kama.scale = Vector3.ONE * (1.0 - clampf((x - 0.8) / 0.12, 0.0, 1.0)) * (0.6 + 0.4 * dogus)
		# uzakta kıl çizgi kaybolmasın: kalınlık kamera mesafesiyle artar
		var cu := O.kamera_uzak(from + dd * L * 0.5)
		var kal := clampf(cu / 14.0, 1.0, 4.0)
		jet.scale = Vector3(kal, 1.0, kal)
		pk.scale = Vector3(minf(kal, 2.0), 1.0, minf(kal, 2.0))
		# temas: engelde yarım ay + dik sis (havada bitiyorsa yalnız uç damlası)
		if x < 0.8 and dogus >= 1.0 and x - son[0] > 0.1:
			son[0] = x
			var uc := from + dd * L
			if uz < BOY - 0.05:
				_temas(pj, v, uc, dd, x - son[1] > 0.2)
				if x - son[1] > 0.2:
					son[1] = x
			else:
				var dm := O.damla(6, 0.2, Vector3.UP - dd * 0.4, 50.0, 2.0, 5.0, ["E1FFFF", "40C5DE"], true)
				O.sahne().add_child(dm)
				dm.global_position = uc
				dm.get_tree().create_timer(0.8).timeout.connect(dm.queue_free))
	Sfx.play("water", c.global_position, 1.2)


## Jetin engelde kesildiği uzaklık (dünya ışını + zemin taraması); engel yoksa 20 m
static func _engel(c: Node3D, from: Vector3, dd: Vector3) -> float:
	var uz := BOY
	var q := PhysicsRayQueryParameters3D.create(from, from + dd * BOY, 1)
	if c is CollisionObject3D:
		q.exclude = [(c as CollisionObject3D).get_rid()]
	var h := c.get_world_3d().direct_space_state.intersect_ray(q)
	if not h.is_empty():
		uz = from.distance_to(h["position"])
	var s := 0.5
	while s < uz:
		var p := from + dd * s
		if p.y < Game.terrain_height(p.x, p.z):
			uz = s
			break
		s += 0.5
	return uz


## Temas: yüzey boyunca keskin yarım ay (0.25 sn) + dik ince sis (0.6 sn); damla
static func _temas(pj, v: Dictionary, uc: Vector3, dd: Vector3, sis: bool) -> void:
	var g: Vector3 = pj.gp(uc)
	var yerde := uc.y - g.y < 0.6
	var n := Vector3.UP if yerde else -dd.normalized()
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = uc + n * 0.02
	var ileri := dd.normalized() if yerde else Vector3.UP
	var x_ := n.cross(ileri).normalized()
	if x_.length() < 0.1:
		x_ = Vector3.RIGHT
	kok.global_basis = Basis(x_, n, x_.cross(n))
	var ya := O.mi(v, "yarim_ay", O.su("J", 0.6), {"akis": 3.0, "dalga": 0.02, "kopuk": 1.0})
	kok.add_child(ya)
	O.surec(kok, 0.28, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.1, 0.0, 1.0), 2.0)
		ya.scale = Vector3(0.4 + 0.8 * u, 0.3 + 0.9 * u, 0.4 + 0.8 * u)
		ya.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.18, 0.0, 1.0)))
	if sis and O.kamera_uzak(uc) < 40.0:
		var s := O.mi(v, "sis", O.su("K", 0.6), {"akis": 1.0, "dalga": 0.03, "salinim": 0.04})
		O.sahne().add_child(s)
		s.global_position = (Vector3(uc.x, g.y, uc.z) if yerde else uc)
		s.rotation.y = atan2(dd.x, dd.z) + PI * 0.5
		O.surec(s, 0.65, func(x: float):
			s.global_position += Vector3.UP * 0.6 / 60.0
			s.scale = Vector3(1.0, 0.4 + 0.8 * minf(1.0, x / 0.2), 1.0)
			s.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.45, 0.0, 1.0)))
	var dm := O.damla(8, 0.15, n + Vector3.UP * 0.5, 40.0, 2.0, 4.5, ["E1FFFF", "40C5DE"], true)
	O.sahne().add_child(dm)
	dm.global_position = uc
	dm.get_tree().create_timer(0.8).timeout.connect(dm.queue_free)
	if yerde:
		var wl := WaterWaves.surface_at(g, 1.0)
		if not is_nan(wl):
			WaterWaves.react(Vector3(g.x, wl, g.z), 0.6, "water")


## Zeminde ince ıslak yarık (eski iz yerinde, kesiğe dik): 4 sn sonra boyuna kapanır
static func _yarik(pj, v: Dictionary, g: Vector3, dd: Vector3) -> void:
	var m := O.mi(v, "yarik", O.su(["0E1A20", "24414C", "6FA8B5"], 0.7), {"akis": 0.0, "dalga": 0.0})
	O.sahne().add_child(m)
	m.global_position = g + Vector3.UP * 0.02
	var y := dd.cross(Vector3.UP).normalized()
	m.global_basis = Basis.looking_at(y, Vector3.UP)
	O.surec(m, 4.6, func(x: float):
		var k := clampf((x - 4.0) / 0.6, 0.0, 1.0)
		m.scale = Vector3(1.0 - 0.9 * k, 1.0, 1.0 - 0.2 * k)
		m.set_instance_shader_parameter("sonum", k))
