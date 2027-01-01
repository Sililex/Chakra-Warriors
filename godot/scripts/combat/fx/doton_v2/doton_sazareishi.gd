extends RefCounted
## Doton: Sazareishi v2 (Doton rehberi kart 014, palet T): avuçtan saçılan küçük çakıl kümesi. Önce zeminden ince parçalar bilek yanına
## dar bir hatta toplanır; salınımda farklı köşeleri öne bakan küçük sivri çakıllar kısa açık izlerle ayrı ayrı uçar (tek iri gülle
## silüeti yok); çarptıkları her yüzeyde küçük kuru nokta açılıp kaybolur.
## Oynanış eskisiyle birebir (doton_fx_a.sazareishi): meşguliyet 0.5, menzil 18, 0.12 sn sonra elden 18 mermi (±0.3 rad yatay,
## -0.06..0.08 dikey sapma, hız 30-42, ömür 0.7, hasar 0.07, savurma 1, hafif).
## Görsel: plan/blender/doton/v2/doton_sazareishi.py → data/fx_doton_sazareishi.bin (cakil0..3, iz, nokta). Yön gerçek hızdan
## (mermi kendini hızına çevirir; çakıl kendi içinde döner, iz hep geride).

const ID := "doton_sazareishi"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
static var _nokta_say := 0


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	pj.anim(c, "push", 1.6)
	var tt = pj.tg(c, t, 18.0)
	var from: Vector3 = pj.hand_pos(c, true)
	var dir: Vector3 = pj.aim_at(c, tt, from)
	var uzak := O.kamera_uzak(from)
	var mt := O.tas("T")
	# zeminden ince parçalar bilek yanında dar bir hatta toplanır (0.12 sn)
	if not v.is_empty() and uzak < 45.0:
		var yan := dir.cross(Vector3.UP).normalized()
		for i in 9:
			var g0: Vector3 = pj.gp(c.global_position + Vector3(randf_range(-1.8, 1.8), 0, randf_range(-1.8, 1.8))) + Vector3.UP * 0.05
			var sh := O.mi(v, "cakil%d" % (i % 4), mt)
			O.sahne().add_child(sh)
			sh.global_position = g0
			sh.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
			var hat := yan * ((i - 4) * 0.035) - dir * 0.08
			var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
			O.surec(sh, 0.12, func(x: float):
				var c_g: Node3D = VFX.canli(c_k)
				var u := x / 0.12
				var hp: Vector3 = (pj.hand_pos(c_g, true) if pj.live(c_g) else from) + hat
				sh.global_position = g0.lerp(hp, u * u)
				sh.scale = Vector3.ONE * (1.0 - 0.3 * u))
	pj.after(0.12, func():
		for k in 18:
			var d = dir.rotated(Vector3.UP, randf_range(-0.3, 0.3)) + Vector3.UP * randf_range(-0.06, 0.08)
			var kok := _govde(v, k, uzak) if not v.is_empty() else Node3D.new()
			var pr = pj.shot(c, from, d.normalized(), randf_range(30.0, 42.0), kok, pj.inf(c, "doton_sazareishi", 0.07, {"knock": 1.0, "kind": "light", "element": "doton"}), null, false, 0.7)
			if pr and not v.is_empty():
				var cg: Node3D = kok.get_node_or_null("c")
				var don := Vector3(randf_range(-18, 18), randf_range(-18, 18), randf_range(-12, 12))
				pr.on_tick = func(_p, dt: float) -> void:
					if cg:
						cg.rotation += don * dt
				pr.on_hit = func(p: Vector3, h: Node3D) -> void:
					_nokta(v, p, h, pr.vel))
	Sfx.play("earth", from, 1.8, 0.6)
	pj.after(0.12, func():
		for i in 3:
			Sfx.play("clink", from + dir * (2.0 + i * 3.0), randf_range(1.5, 2.0), 0.25))


## Bir çakıl: sivri gövde (kendi içinde döner) + arkada kısa açık iz (orta / uzakta iz yok)
static func _govde(v: Dictionary, k: int, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var c := O.mi(v, "cakil%d" % (k % 4), O.tas("T"), {}, false)
	c.name = "c"
	c.scale = Vector3.ONE * randf_range(0.8, 1.2)
	c.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	kok.add_child(c)
	if uzak < 25.0 or (uzak < 45.0 and k % 3 == 0):
		var iz := O.mi(v, "iz", O.tas("T"), {}, false)
		iz.scale = Vector3(1.0, 1.0, randf_range(0.6, 1.1))
		kok.add_child(iz)
	return kok


## Çarptığı yüzeyde küçük kuru nokta: yere yatık (yerdeyse) ya da geliş yönüne dik; 0.1 sn açılır, 0.6 sn sonra kesik kenarla kaybolur
static func _nokta(v: Dictionary, p: Vector3, h: Node3D, vel: Vector3) -> void:
	if _nokta_say > 24 or O.kamera_uzak(p) > 40.0:
		return
	_nokta_say += 1
	var m := O.mi(v, "nokta", O.tas("T"), {}, false)
	m.tree_exiting.connect(func(): _nokta_say -= 1)
	if h != null and is_instance_valid(h):
		h.add_child(m)   # bedene değdi: üstünde kalır, onunla gider
		m.global_position = p
	else:
		O.sahne().add_child(m)
		m.global_position = p
	var yer := Game.terrain_height(p.x, p.z)
	var n := Vector3.UP if p.y - yer < 0.35 or h != null else -vel.normalized()
	if h != null:
		n = -vel.normalized()
	var yan := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
	m.global_basis = Basis(yan, n, yan.cross(n)).rotated(n, randf() * TAU)
	m.global_position = p + n * 0.02
	var s := randf_range(0.7, 1.2)
	O.surec(m, 0.75, func(x: float):
		var u := clampf(x / 0.1, 0.0, 1.0)
		m.scale = Vector3(s * (0.3 + 0.7 * u), s, s * (0.3 + 0.7 * u))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.3, 0.0, 1.0)))
