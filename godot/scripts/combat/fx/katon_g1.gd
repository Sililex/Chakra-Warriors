extends RefCounted
## Ağızdan üflenen Katonlar: Endan, Dai Endan, Gōen, Gamayu Endan. Görünen alev, yağ, iz ve korlar Blender'dan
## (plan/blender/katon/grup1.py); hasar, süre ve menzil satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const KU = preload("res://scripts/combat/fx/kuchi_fx.gd")


## Endan: topu olmayan üç sert soluk; arkası sivri, önü çatallı. Çarpınca yassılıp dört yana açılır.
static func endan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_endan"
	pj.busy(c, 0.55)
	var tt = pj.tg(c, t, 26.0)
	for k in 3:
		pj.after(k * 0.14, func():
			if pj.live(c):
				var from = KA.agiz(pj, c) + c.face_dir() * 0.5
				var size = 0.9 - k * 0.15
				var s = 1.0 - k * 0.15
				var body_fn = func() -> Node3D:
					var d = KA.kur(ID, "soluk", s, {"hale": 2.6, "hale_guc": 0.25, "dogus": 0.16})
					d.add_child(KA.kor(ID, 26, 0.5, {"bir": false, "yon": Vector3(0, 0.2, 1), "ac": 35.0, "v0": 1.0, "v1": 5.0, "ya": 0.5, "boy": 0.2, "gy": 1.0}))
					d.add_child(KatonGokakyu.isik_kur(2.6, 9.0))
					return d
				var boom_fn = func(p: Vector3, ep: float) -> void:
					var b = s * ep
					var yon = (p - from).normalized()
					KA.koy(pj, KA.kur(ID, "carpma", b, {"hale": 4.5, "hale_guc": 0.5}), p - yon * 0.3, yon)
					KA.isik(pj, p - yon, 6.0 * b, 14.0, 0.6)
					KA.kor_at(pj, ID, p, 40, 0.8, {"yon": -yon + Vector3.UP * 0.6, "ac": 70.0, "v0": 5.0, "v1": 14.0, "boy": 0.26, "gy": -10.0})
					if p.y - KatonLib.floor_at(p).y < 2.5:
						KA.iz(pj, ID, p, Vector2.ONE * 4.4 * b, 5.0)
				LazyFx.g("KatonFXA")._bolt(pj, c, ID, tt, from, size, 30.0, 0.35, {"burn": 2.5}, 1.0 - k * 0.2, 0.1, body_fn, Callable(), boom_fn))
	Sfx.play("fire", c.global_position, 1.2)


## Dai Endan: önce ağızdan sarkan yağ ipi, sonra onu tutuşturan ağır alev sütunu; düştüğü yerde yağ gölü yanar.
static func dai_endan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_dai_endan"
	pj.busy(c, 1.3)
	var d = pj.fwd(c, t)
	var pool_at = pj.gp(c.global_position + d * 12.0)
	pj.after(0.15, func():
		if pj.live(c):
			var m0 = KA.agiz(pj, c)
			KA.koy(pj, KA.kur(ID, "yag", 1.0, {"boy": Vector3(1, KA.agiz_boy(pj, c, m0), 1)}), m0 + d * 0.15, d))
	Sfx.play("water", c.global_position, 0.7)
	pj.after(0.55, func():
		if not pj.live(c):
			return
		pj.anim(c, "push", 1.2)
		var mo = KA.agiz(pj, c)
		KA.koy(pj, KA.kur(ID, "sel", 1.0, {"boy": Vector3(1, KA.agiz_boy(pj, c, mo), 1), "hale": 8.0, "hale_guc": 0.28, "hale_yer": Vector3(0, 0.5, -9)}), mo + d * 0.2, d)
		KA.isik(pj, mo + d * 4.0, 5.0, 14.0, 1.3)
		KA.isik(pj, mo + d * 12.0 + Vector3.UP, 7.0, 20.0, 1.7)
		KA.kor_at(pj, ID, mo + d * 9.0 + Vector3.DOWN * 0.5, 60, 1.1, {"yon": d + Vector3.DOWN * 0.3, "ac": 50.0, "v0": 2.0, "v1": 7.0, "boy": 0.3, "gy": -11.0, "ani": 0.3, "kutu": Vector3(1.5, 0.8, 1.5) + d.abs() * 6.0, "savur": 0.5})
		for k in 3:
			KA.iz(pj, ID, c.global_position + d * (6.0 + k * 5.5), Vector2(5.5 + k, 7.0), 6.0, d, 0.7)
		# --- oynanış (eski kayıttan birebir)
		Combat.hit_zone(c, c.global_position, d, 20.0, 22.0, 3.5, pj.inf(c, ID, 1.6, {"knock": 10.0, "kind": "heavy", "element": "katon", "burn": 4.0}))
		KA.yer_atesi(pj, ID, "gol", pool_at, 1.0, 5.0)
		KA.iz(pj, ID, pool_at, Vector2.ONE * 10.5, 8.0)
		pj.every(5.0, 0.5, func(_i, _k):
			for e in pj.enemies_near(c, pool_at, 4.5):
				if is_instance_valid(e) and not e.is_dead():
					e.take_hit(pj.inf(c, ID, 0.12, {"element": "katon", "burn": 1.0, "knock": 0.0, "kind": "light"})), Callable())
		pj.shake(0.8)
		Sfx.play("fire", c.global_position, 0.6))


## Gōen: ağızdan çıkan alev tepede dokuz kola açılır, perde gibi dökülüp yere değince akar; üfleyen döndükçe perde de döner.
static func goen(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_goen_no_jutsu"
	pj.busy(c, 1.6)
	var d = pj.fwd(c, t)
	pj.anim(c, "push", 1.5)
	var mo = KA.agiz(pj, c)
	var dz = KA.kur(ID, "perde", 1.0, {"boy": Vector3(1, KA.agiz_boy(pj, c, mo), 1), "hale": 11.0, "hale_guc": 0.25, "hale_yer": Vector3(0, 2.0, -9)})
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	dz.tik = func(n: Node3D, dt: float) -> void:
		var c_can: Node3D = VFX.canli(c_kutu)
		if pj.live(c_can) and n.t < 1.5:
			n.global_position = KA.agiz(pj, c_can) + c_can.face_dir() * 0.2
			var f = c_can.face_dir()
			n.rotation.y = lerp_angle(n.rotation.y, atan2(-f.x, -f.z), 1.0 - exp(-7.0 * dt))
	KA.koy(pj, dz, mo + d * 0.2, d)
	dz.add_child(KatonGokakyu.isik_kur(6.0, 24.0, 2.1))
	dz.get_child(-1).position = Vector3(0, 2.5, -9)
	pj.after(0.6, func():
		if pj.live(c):
			var f = c.face_dir()
			KA.kor_at(pj, ID, c.global_position + f * 12.0 + Vector3.UP * 4.0, 90, 1.5, {"yon": Vector3.UP + f * 0.4, "ac": 80.0, "v0": 1.0, "v1": 6.0, "boy": 0.3, "gy": -3.0, "ani": 0.2, "kutu": Vector3(6, 2, 6)})
			KA.isik(pj, c.global_position + f * 16.0 + Vector3.UP * 1.5, 6.0, 18.0, 1.5)
			KA.iz(pj, ID, c.global_position + f * 15.0, Vector2(17, 10), 5.0, f))
	c_kutu = [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(1.5, 0.25, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if pj.live(c_can):
			Combat.hit_zone(c_can, c_can.global_position, c_can.face_dir(), 20.0, 30.0, 4.5, pj.inf(c_can, ID, 0.4, {"knock": 3.0, "kind": "light", "element": "katon", "burn": 1.5})), Callable())
	Sfx.play("fire", c.global_position, 0.7)


## Gamayu Endan: yandan çağrılan Gamabunta yağı önüne püskürtür, yağ yerde koşar; üflenen alev üstünden geçip seli tutuşturur.
static func gamayu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "gamayu_endan"
	const H := 8.0
	pj.busy(c, 1.8)
	var d = pj.fwd(c, t)
	var side = d.cross(Vector3.UP).normalized()
	var toad_at = pj.gp(c.global_position - d * 1.5 + side * 6.0)
	var yon = atan2(-d.x, -d.z)
	KU.muhur(pj, toad_at, yon, 4.0, 0.2, 1.4)
	pj.shake(0.3)
	var kb: Array = KU.yaratik(pj, "toad_boss", H, toad_at, yon)
	var toad: Node3D = kb[0]
	toad.scale = Vector3.ONE * 0.1
	toad.create_tween().tween_property(toad, "scale", Vector3.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var ap: AnimationPlayer = kb[1]
	if ap.has_animation("sk_gamayudan"):
		ap.play("sk_gamayudan", 0.1, 2.2)
	var land = KatonLib.floor_at(c.global_position + d * 6.0)
	pj.after(0.3, func():
		if not is_instance_valid(toad):
			return
		var ag = toad_at + Vector3.UP * H * 0.52 + d * H * 0.34
		var yat = Vector3(land.x - ag.x, 0, land.z - ag.z)
		KA.koy(pj, KA.kur(ID, "yag", 1.0, {"boy": Vector3(1, (ag.y - land.y) / 4.5, yat.length() / 9.0)}), ag, yat)
		pj.after(0.22, func():
			KA.koy(pj, KA.kur(ID, "yagsel"), land + Vector3.UP * 0.04, d))
		Sfx.play("water", toad_at, 0.5))
	pj.after(0.75, func():
		if not pj.live(c):
			return
		pj.anim(c, "push", 1.3)
		var mo = KA.agiz(pj, c)
		KA.koy(pj, KA.kur(ID, "sel", 1.0, {"boy": Vector3(1, KA.agiz_boy(pj, c, mo), 1), "hale": 10.0, "hale_guc": 0.28, "hale_yer": Vector3(0, 0.5, -12)}), mo + d * 0.2, d)
		KA.isik(pj, mo + d * 5.0, 5.0, 16.0, 1.4)
		KA.isik(pj, c.global_position + d * 16.0 + Vector3.UP * 3.0, 8.0, 28.0, 2.2)
		KA.kor_at(pj, ID, c.global_position + d * 14.0 + Vector3.UP * 1.5, 90, 1.4, {"yon": Vector3.UP + d * 0.8, "ac": 45.0, "v0": 3.0, "v1": 11.0, "boy": 0.3, "gy": -2.0, "ani": 0.25, "kutu": Vector3(2, 0.6, 2) + d.abs() * 8.0})
		Combat.hit_zone(c, c.global_position, d, 30.0, 34.0, 5.0, pj.inf(c, ID, 2.4, {"knock": 14.0, "kind": "heavy", "element": "katon", "burn": 5.0}))
		for k in 3:
			var y = c.global_position + d * (8.0 + k * 7.0)
			GroundFX.add(y, "burning", 5.5, 6.0, c)
			pj.after(0.3 + 0.12 * k, func():
				KA.yer_atesi(pj, ID, "gol", y, 1.0, 5.4)
				KA.iz(pj, ID, y, Vector2.ONE * 11.0, 14.0))
		pj.shake(1.2)
		Sfx.play("fire", c.global_position, 0.5))
	pj.after(2.2, func():
		if is_instance_valid(toad):
			var xt = toad.create_tween()
			xt.tween_property(toad, "scale", Vector3.ONE * 0.1, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
			xt.tween_callback(toad.queue_free))
