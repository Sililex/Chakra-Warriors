extends RefCounted
## Çoklu mermi Katonları: Hōsenka, Hōsenka Tsumabeni, Gōenka, Homuranagase, Homura Ryūsei. Alev, şuriken, kaya, patlama, iz
## ve korlar Blender'dan (plan/blender/katon/grup3.py); hasar, hız, sayı ve zamanlar eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _don() -> Vector3:
	return Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU)


## İnen parçanın ilerisi düşüş yönüne bakar; yer = u -> nokta
static func _yolda(n: Node3D, yer: Callable, sn: float, son: Callable) -> void:
	var st := {"p": yer.call(0.0)}
	var tw := n.create_tween()
	var n_k := [n]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	tw.tween_method(func(u: float) -> void:
		var n_g: Node3D = VFX.canli(n_k)
		if not is_instance_valid(n_g):
			return
		var p: Vector3 = yer.call(u)
		var v: Vector3 = p - st["p"]
		n_g.global_position = p
		if v.length() > 0.01:
			n_g.look_at(p + v, Vector3.UP if absf(v.normalized().y) < 0.98 else Vector3.RIGHT)
		st["p"] = p, 0.0, 1.0, sn)
	tw.tween_callback(func():
		son.call()
		n.queue_free())


## Hōsenka: içinde şuriken dönen, yassı ve uzun kuyruklu beş alev tohumu; çarpınca beş kabuk dilimine yarılır.
static func housenka(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_housenka"
	KA.kor_at(pj, ID, KA.agiz(pj, c) + c.face_dir() * 0.3, 16, 0.4, {"yon": c.face_dir(), "ac": 30.0, "v0": 3.0, "v1": 8.0, "ya": 0.08, "boy": 0.14, "gy": 0.0})
	# --- oynanış (Jutsu.j_katon_housenka'dan birebir)
	var m = Jutsu._mult(c) * Jutsu._elem_bonus(c, "katon")
	var dir = Jutsu._aim(c, t)
	Sfx.play("fire", c.global_position, 1.3)
	for i in 5:
		var d = dir.rotated(Vector3.UP, deg_to_rad(-24 + i * 12)) + Vector3.UP * randf_range(0.0, 0.15)
		var pr = Projectile.new()
		pr.shooter = c
		pr.vel = d.normalized() * 22.0
		pr.radius = 0.6
		pr.life = 2.2
		pr.homing = t
		pr.homing_turn = 2.5
		pr.info = {"dmg": 8.0 * m, "element": "katon", "knock": 3.0, "kind": "light", "hitstop": 0.02, "burn": 1.5}
		pr.add_child(KA.kur(ID, "tohum", 0.95, {"hale": 1.9, "hale_guc": 0.22, "dogus": 0.14}))
		var star = KA.kur(ID, "yildiz")
		pr.add_child(star)
		pr.add_child(KatonGokakyu.isik_kur(1.5, 6.0))
		var star_kutu := [star]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pr.on_tick = func(_p: Projectile, dt: float) -> void:
			var star_can = VFX.canli(star_kutu)
			if is_instance_valid(star_can):
				star_can.rotate_object_local(Vector3.UP, dt * 28.0)
		pr.on_hit = func(pos: Vector3, _tg: Node3D) -> void:
			var e = minf(pr.epic, 1.6)
			KA.koy(pj, KA.kur(ID, "carpma", 0.95 * e, {"hale": 2.8, "hale_guc": 0.35}), pos, pr.vel)
			KA.isik(pj, pos, 3.5, 8.0, 0.45)
			LazyFx.g("KatonFXA")._blast_marks(pos, 0.45 * pr.epic)
			KA.kor_at(pj, ID, pos, 18, 0.6, {"yon": -pr.vel.normalized() + Vector3.UP * 0.5, "ac": 80.0, "v0": 3.0, "v1": 9.0, "boy": 0.18, "gy": -8.0})
			if pos.y - KatonLib.floor_at(pos).y < 1.6:
				KA.iz(pj, ID, pos, Vector2.ONE * 2.4 * e, 3.0)
		pj.get_tree().current_scene.add_child(pr)
		pr.global_position = Jutsu._mouth(c) + d * 0.6


## Tsumabeni: kanca alevlerin sardığı altı şuriken; sıyrılınca ince alev giyip hedefe kıvrılır, kancalar havada açılıp söner.
static func tsumabeni(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_hosenka_tsumabeni"
	var FC = LazyFx.g("KatonFXC")
	FC._eyes(pj, c, 1.5)
	var tt = pj.tg(c, t, 34.0)
	pj.busy(c, 0.9)
	pj.anim(c, "cast_out", 1.3)
	Sfx.play("fire", c.global_position, 1.1)
	var aim = pj._aim_tt(c, t, tt, Jutsu._mouth(c))
	for k in 6:
		pj.after(k * 0.07, func():
			if not is_instance_valid(c):
				return
			var d = (aim.rotated(Vector3.UP, (k - 2.5) * 0.17) + Vector3.UP * randf_range(0.0, 0.12)).normalized()
			var mo = Jutsu._mouth(c) + d * 0.6
			var kn = Node3D.new()
			kn.add_child(KA.kur(ID, "kanca", 1.0, {"hale": 2.0, "hale_guc": 0.25, "dogus": 0.15}))
			kn.add_child(KatonGokakyu.isik_kur(1.5, 6.0))
			var fpr = pj.shot(c, mo, d, 20.0, kn, pj.inf(c, ID, 0.18, {"knock": 3.0, "element": "katon", "burn": 2.0}), null, false, 1.6, func(p, _h):
				KA.koy(pj, KA.kur(ID, "carpma", 1.0, {"hale": 2.4, "hale_guc": 0.35}), p, _don())
				KA.isik(pj, p, 3.0, 8.0, 0.4)
				KA.kor_at(pj, ID, p, 16, 0.6, {"yon": Vector3.UP, "ac": 180.0, "v0": 3.0, "v1": 8.0, "boy": 0.2, "gy": -5.0})
				if p.y - KatonLib.floor_at(p).y < 1.6:
					KA.iz(pj, ID, p, Vector2.ONE * 2.2, 3.0)
				FC._blast_marks(p, 0.5))
			fpr.gravity = 4.0
			fpr.radius = 0.6
			# içindeki şuriken: alevle birlikte gider, sonra sıyrılıp alev kuyruğuyla hedefe kıvrılır
			var sh = Node3D.new()
			var yl = KA.kur(ID, "yildiz", 1.1)
			sh.add_child(yl)
			var spr = pj.shot(c, mo, d, 20.0, sh, pj.inf(c, ID, 0.3, {"knock": 4.0, "element": "katon", "burn": 4.0}), null, false, 2.0, func(p, _h):
				KA.kor_at(pj, ID, p, 12, 0.5, {"yon": Vector3.UP, "ac": 120.0, "v0": 3.0, "v1": 8.0, "boy": 0.16, "gy": -8.0})
				if p.y - KatonLib.floor_at(p).y < 1.2:
					KA.iz(pj, ID, p, Vector2.ONE * 1.1, 3.0))
			spr.radius = 0.35
			var yl_kutu := [yl]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
			spr.on_tick = func(_p, dt: float) -> void:
				var yl_can = VFX.canli(yl_kutu)
				if is_instance_valid(yl_can):
					yl_can.rotate_object_local(Vector3.UP, dt * 35.0)
			pj.after(0.28, func():
				if is_instance_valid(spr) and not spr.dead:
					spr.homing = tt
					spr.homing_turn = 7.0
					spr.vel = spr.vel.normalized() * 38.0
					if is_instance_valid(sh):
						sh.add_child(KA.kur(ID, "giysi", 1.1, {"hale": 1.3, "hale_guc": 0.2, "dogus": 0.1}))))


## Gōenka: sekiz iri top; yere değen kat kat açılan dev alev çiçeği olur.
static func goenka(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_goenka"
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 26.0)
	for k in 8:
		pj.after(k * 0.08, func():
			if pj.live(c):
				var side = c.face_dir().cross(Vector3.UP) * ((k - 3.5) * 0.45)
				var from = KA.agiz(pj, c) + side * 0.3 + Vector3.UP * (0.15 * (k % 2))
				var body_fn = func() -> Node3D:
					var r = KA.kur(ID, "top", 1.0, {"hale": 3.0, "hale_guc": 0.2, "dogus": 0.2})
					if k % 2 == 0:
						r.add_child(KatonGokakyu.isik_kur(2.6, 9.0))
					return r
				var boom_fn = func(p: Vector3, ep: float) -> void:
					var g = KatonLib.floor_at(p)
					var b = 0.85 * ep
					KA.koy(pj, KA.kur(ID, "cicek", b, {"hale": 4.5, "hale_guc": 0.3, "hale_yer": Vector3(0, 1.2, 0)}), g if p.y - g.y < 2.6 else p - Vector3.UP * 0.8, _don())
					if k % 2 == 0:
						KA.isik(pj, p + Vector3.UP, 6.0, 15.0, 1.1)
					KA.kor_at(pj, ID, p, 22, 1.0, {"yon": Vector3.UP, "ac": 70.0, "v0": 3.0, "v1": 9.0, "ya": 0.8, "boy": 0.28, "gy": -3.0})
					KA.iz(pj, ID, p, Vector2.ONE * 6.6 * b, 6.0)
				LazyFx.g("KatonFXA")._bolt(pj, c, ID, tt, from, 1.1, 28.0, 0.35, {"burn": 2.0}, 0.9, 0.04, body_fn, Callable(), boom_fn))
	Sfx.play("fire", c.global_position, 0.7)


## Homuranagase: loblu üç top göğe fırlatılır, dokuz ateş topu üç telli kuyruklarla geri yağar; yerde loblu halkalar patlar.
static func homuranagase(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_homuranagase"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 28.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0)
	for k in 3:
		var a0 = KA.agiz(pj, c)
		var sky = c.global_position + Vector3.UP * 14.0 + Vector3(randf_range(-2, 2), 0, randf_range(-2, 2))
		var fb = KA.kur(ID, "top", 0.75, {"hale": 2.2, "hale_guc": 0.2, "dogus": 0.12})
		KatonLib.put(pj, fb, a0)
		_yolda(fb, func(u: float) -> Vector3: return a0.lerp(sky, u), 0.4, func():
			KA.kor_at(pj, ID, sky, 24, 0.9, {"yon": Vector3.UP, "ac": 180.0, "v0": 4.0, "v1": 10.0, "boy": 0.3, "gy": -6.0})
			KA.isik(pj, sky, 4.0, 18.0, 0.6))
	for k in 9:
		pj.after(0.6 + k * 0.12, func():
			var q = at + Vector3(randf_range(-5, 5), 0, randf_range(-5, 5))
			var start = q + Vector3(randf_range(-4, 4), 16.0, randf_range(-4, 4))
			var end = pj.gp(q) + Vector3.UP * 0.5
			var fb = KA.kur(ID, "top", 1.15, {"hale": 3.0, "hale_guc": 0.22})
			if k % 2 == 0:
				fb.add_child(KatonGokakyu.isik_kur(2.6, 10.0))
			KatonLib.put(pj, fb, start)
			_yolda(fb, func(u: float) -> Vector3: return start.lerp(end, u * u), 0.35, func():
				var g = pj.gp(q)
				KA.koy(pj, KA.kur(ID, "carpma", 0.95, {"hale": 4.2, "hale_guc": 0.35, "hale_yer": Vector3(0, 1, 0)}), g, _don())
				KA.kor_at(pj, ID, g + Vector3.UP * 0.6, 30, 0.9, {"yon": Vector3.UP, "ac": 65.0, "v0": 5.0, "v1": 13.0, "ya": 0.6, "boy": 0.28, "gy": -13.0})
				KA.isik(pj, g + Vector3.UP, 5.0, 12.0, 0.7)
				KA.iz(pj, ID, g, Vector2.ONE * 5.6, 6.0)
				LazyFx.g("KatonFXA")._bolt_marks(pj, g + Vector3.UP * 0.5, 1.2, 1.0)
				pj.hit(c, g + Vector3.UP, 3.0, pj.inf(c, ID, 0.45, {"knock": 8.0, "launch": 4.0, "kind": "heavy", "element": "katon", "burn": 2.0}))))
	Sfx.play("fire", c.global_position, 0.8)


## Homura Ryūsei: gökte ateşten bir göz açılır; içinden kor çatlaklı kayalar uzun alevle yağar, her biri krater halkası açar.
static func homura_ryusei(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_homura_ryusei"
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 30.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0)
	var sky = at + Vector3.UP * 30.0 - pj.fwd(c, t) * 6.0
	var a0 = KA.agiz(pj, c)
	var orb = KA.kur(ID, "alev", 0.9, {"hale": 3.0, "hale_guc": 0.2, "dogus": 0.1})
	KatonLib.put(pj, orb, a0)
	_yolda(orb, func(u: float) -> Vector3: return a0.lerp(sky, 1.0 - (1.0 - u) * (1.0 - u)), 0.33, func():
		KatonLib.put(pj, KA.kur(ID, "gok", 1.4, {"hale": 14.0, "hale_guc": 0.4}), sky)
		KA.isik(pj, sky - Vector3.UP * 3.0, 10.0, 42.0, 1.6))
	# --- oynanış (p_katon_homura_ryusei'den birebir: 12 düşüş, 12 m yarıçap, 0.5 sn iniş)
	for k in 12:
		pj.after(0.35 + k * 0.11 + randf() * 0.06, func():
			var ang = randf() * TAU
			var q = pj.gp(at + Vector3(cos(ang), 0, sin(ang)) * sqrt(randf()) * 9.0)
			var rr = randf_range(0.85, 1.2)
			var m = KA.kur(ID, "alev", rr, {"hale": 3.2, "hale_guc": 0.2})
			var ky = KA.kur(ID, "kaya", rr * 1.1)
			ky.rotation = Vector3(randf(), randf(), randf()) * TAU
			m.add_child(ky)
			if k % 3 == 0:
				m.add_child(KatonGokakyu.isik_kur(3.0, 12.0))
			var start = sky + Vector3(randf_range(-2.5, 2.5), randf_range(-1.0, 1.0), randf_range(-2.5, 2.5))
			pj.scene_add(m, start)
			var end = q + Vector3.UP * 0.5
			_yolda(m, func(u: float) -> Vector3: return start.lerp(end, u * u), 0.5, func():
				KA.koy(pj, KA.kur(ID, "carpma", 1.0, {"hale": 5.0, "hale_guc": 0.35, "hale_yer": Vector3(0, 1, 0)}), q, _don())
				KA.kor_at(pj, ID, q + Vector3.UP * 0.5, 26, 1.0, {"yon": Vector3.UP, "ac": 55.0, "v0": 6.0, "v1": 14.0, "ya": 0.6, "boy": 0.3, "gy": -15.0, "savur": 0.4})
				KA.isik(pj, q + Vector3.UP, 5.0, 14.0, 0.7)
				KA.iz(pj, ID, q, Vector2.ONE * 7.0, 7.0)
				LazyFx.g("KatonFXB")._blast_marks(q + Vector3.UP * 0.6, 2.2)
				LazyFx.g("KatonFXB")._crack_zone(q, 4.0)
				pj.hit(c, q + Vector3.UP, 4.2, pj.inf(c, ID, 0.55, {"knock": 10.0, "launch": 4.0, "kind": "heavy", "element": "katon", "burn": 2.0}))
				pj.shake(0.35)))
	Sfx.play("fire", c.global_position, 0.6)
