extends RefCounted
## Suiton grup 1: Suiryūdan, Suijinheki, Suikōdan, Daibakufu, Teppōdama. Görünen su, köpük, damla ve ıslaklık Blender'dan
## (plan/blender/suiton/grup1.py; su boyası plan/blender/suiton/madde.py + shaders/suiton). Kare dizisi oynatıcısı Katon'unki
## (katon_alev.gd); hasar, süre, menzil, mermi satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


## Yapanın gerçek ağzı (kafa kemiği); kemik yoksa eski sabit yer
static func _agiz(h: Node, c: Node3D) -> Vector3:
	var ba = KA.agiz_bagla(c)
	if ba != null and (ba as Node3D).is_visible_in_tree():
		var p: Vector3 = ba.global_position
		if p.distance_to(c.global_position) < 4.0 and p.y > c.global_position.y + 0.3:
			return p + ba.global_basis.y.normalized() * 0.06 + c.face_dir() * 0.2
	return h._mouth(c) if h.has_method("_mouth") else h._mouth_pos(c)


static func _yerde(p: Vector3, h := 2.5) -> bool:
	return p.y - KatonLib.floor_at(p).y < h


static func _yassi(d: Vector3) -> Vector3:
	var f := Vector3(d.x, 0.0, d.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


# ================================================================ Suiryūdan
## Yapanın önünde yerden kabaran su burularak göğe sütun olur, içinden uzun su ejderi çıkar: önce kıvrılarak yükselir,
## sonra hedefe dalar; gövdesi başın izinden akar. Çarptığı yerde taç gibi açılan dev su sıçraması.
static func suiryuudan(js, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suiryuudan"
	const S := 1.6
	var m = js._mult(c) * js._elem_bonus(c, "suiton")
	Sfx.play("water", c.global_position)
	var fd = js._aim_flat(c, t)
	var start = js._ground(c.global_position + fd * 2.5) + Vector3.UP * 2.6
	var src = start - Vector3.UP * 2.6
	KA.koy(js, KA.kur(ID, "kaynak"), src, fd)
	KA.kor_at(js, ID, src + Vector3.UP * 0.5, 50, 1.2, {"yon": Vector3.UP, "ac": 55.0, "v0": 4.0, "v1": 10.0, "ya": 1.8, "boy": 0.3, "gy": -11.0})
	# --- oynanış (eski kayıttan birebir)
	var pr = Projectile.new()
	pr.shooter = c
	pr.vel = Vector3.UP * 12.0 + fd * 8.0
	pr.radius = 1.8
	pr.life = 3.5
	pr.homing = t
	pr.homing_turn = 3.0
	pr.info = {"dmg": 30.0 * m, "element": "suiton", "knock": 16.0, "launch": 9.0, "kind": "heavy", "hitstop": 0.08}
	var bas := Node3D.new()
	bas.add_child(KA.kur(ID, "kafa", S, {"dogus": 0.3}))
	bas.add_child(KA.kur(ID, "goz", S, {"dogus": 0.3}))
	bas.add_child(KA.kor(ID, 36, 0.8, {"bir": false, "yon": Vector3(0, 0.3, 1), "ac": 70.0, "v0": 1.5, "v1": 4.0, "ya": 1.4, "boy": 0.28, "gy": -9.0}))
	pr.add_child(bas)
	var age = {"t": 0.0, "prev": start}
	var tw_ = weakref(t) if t else null   # hedef / yapan uçuş sırasında ölebilir: yakalanan düğüm serbest kalınca her karede hata basmasın
	var cw_ = weakref(c)
	pr.on_tick = func(p: Projectile, dt: float) -> void:
		var hd: Node3D = tw_.get_ref() if tw_ else null
		var cs: Node3D = cw_.get_ref()
		age["t"] += dt
		# baş: hedefe dalarken üstünde kemer çizip yukarıdan iner (yalnız görünüş; çarpma mermide)
		var lift = 0.0
		if age["t"] > 0.55 and hd != null:
			lift = clampf((p.global_position.distance_to(hd.global_position) - 3.0) * 0.5, 0.0, 6.5) * clampf((age["t"] - 0.55) / 0.3, 0.0, 1.0)
		var vp = p.global_position + Vector3.UP * lift
		var mv = vp - (age["prev"] as Vector3)
		bas.global_position = vp
		if mv.length() > 0.05:
			bas.look_at(vp + mv, Vector3.UP if absf(mv.normalized().y) < 0.98 else Vector3.RIGHT)
		age["prev"] = vp
		if age["t"] < 0.55:   # kullanıcının önünde kıvrılarak yükselir, sonra hedefe dalar
			p.vel = (Vector3.UP * 14.0 + fd.cross(Vector3.UP) * cos(age["t"] * 8.0) * 12.0 + fd * 6.0)
			return
		p.homing_turn = 6.0
		if hd == null and cs != null and p.life < 2.8:
			p.vel = p.vel.lerp(js._aim(cs, null) * 26.0, 0.05)
		p.vel = p.vel.normalized() * minf(30.0, p.vel.length() + 0.6)
	pr.on_hit = func(pos: Vector3, _tg: Node3D) -> void:
		var g = KatonLib.floor_at(pos)
		var at = g if pos.y - g.y < 5.0 else pos - Vector3.UP * 1.5
		KA.koy(js, KA.kur(ID, "carpma", minf(pr.epic, 1.5)), at, _yassi(pos - c.global_position))
		KA.kor_at(js, ID, at + Vector3.UP * 1.5, 120, 1.6, {"yon": Vector3.UP, "ac": 65.0, "v0": 6.0, "v1": 15.0, "ya": 2.2, "boy": 0.36, "gy": -14.0})
		if pos.y - g.y < 5.0:
			KA.iz(js, ID, g, Vector2.ONE * 15.0, 9.0)
		Combat.hit_sphere(c, pos, 4.5, {"dmg": 12.0 * m, "element": "suiton", "knock": 14.0, "launch": 6.0, "kind": "heavy"}, pr.hit_list)
		Sfx.play("water", pos, 0.8)
		if Game.world: Game.world.env.add_shake(0.6)
	js.get_tree().current_scene.add_child(pr)
	pr.global_position = start
	bas.global_position = start
	KA.iz_govde(js, ID, "boyun", bas, S, 22.0, 1.0, 0.3)


# ================================================================ Suijinheki
const SED_SN := 2.4


## Ağızdan yere püskürtülen su yapanın çevresinde göğe sed olur (yapanla birlikte gider); gelen mermiyi yutar, ateşi söndürür.
## Süre dolunca sed dışa devrilip yere yayılır.
static func suijinheki(js, c: Node3D) -> void:
	const ID := "suiton_suijinheki"
	Sfx.play("water", c.global_position, 0.9)
	var g0 := KatonLib.floor_at(c.global_position)
	var mo := _agiz(js, c)
	KA.koy(js, KA.kur(ID, "puskurme", 1.0, {"boy": Vector3(1, clampf((mo.y - g0.y) / 1.5, 0.6, 2.5), 1)}), mo, _yassi(c.face_dir()))
	var root := Node3D.new()
	KatonLib.put(js, root, g0)
	var tk := {"t": 0.0, "yuk": false, "sed": false, "cok": false}
	var tw := root.create_tween()
	var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	tw.tween_method(func(_u: float) -> void:
		var c_g: Node3D = VFX.canli(c_k)
		var dt := root.get_process_delta_time()
		tk["t"] += dt
		var tt: float = tk["t"]
		if is_instance_valid(c_g):
			root.global_position = Vector3(c_g.global_position.x, KatonLib.floor_at(c_g.global_position).y, c_g.global_position.z)
		if tt >= 0.3 and not tk["yuk"]:
			tk["yuk"] = true
			root.add_child(KA.kur(ID, "yuksel"))
			KA.kor_at(js, ID, root.global_position + Vector3.UP * 0.3, 40, 0.9, {"yon": Vector3.UP, "ac": 40.0, "v0": 4.0, "v1": 9.0, "kutu": Vector3(2.8, 0.2, 2.8), "boy": 0.28, "gy": -10.0})
		if tt >= 0.85 and not tk["sed"]:
			tk["sed"] = true
			root.add_child(KA.kur(ID, "sed", 1.0, {"omur": SED_SN - 0.55, "sonme": 0.08}))
		if tt >= SED_SN + 0.3 and not tk["cok"]:
			tk["cok"] = true
			root.add_child(KA.kur(ID, "cokus"))
			KA.iz(js, ID, root.global_position, Vector2.ONE * 11.0, 6.0)
			KA.kor_at(js, ID, root.global_position + Vector3.UP * 3.0, 60, 1.1, {"yon": Vector3.UP, "ac": 80.0, "v0": 3.0, "v1": 8.0, "kutu": Vector3(3.0, 1.5, 3.0), "boy": 0.3, "gy": -12.0}), 0.0, 1.0, SED_SN + 1.1)
	tw.tween_callback(root.queue_free)
	# tepeden savrulan köpük damlaları
	for q in 8:
		js.get_tree().create_timer(0.9 + q * 0.2).timeout.connect(func():
			if is_instance_valid(root):
				var a = randf() * TAU
				KA.kor_at(js, ID, root.global_position + Vector3(cos(a) * 3.0, 5.4, sin(a) * 3.0), 14, 0.8, {"yon": Vector3(cos(a), 1.0, sin(a)), "ac": 30.0, "v0": 3.0, "v1": 6.0, "boy": 0.26, "gy": -11.0}))


## Seddin mermiyi yuttuğu nokta: sedden dışa fışkıran damlalar (ateşle çarpışınca buhar sesi)
static func sed_carpis(js, p: Vector3, c: Node3D, effect: String) -> void:
	var out = (p - (c.global_position + Vector3.UP)).normalized()
	KA.kor_at(js, "suiton_suijinheki", p, 24, 0.7, {"yon": out + Vector3.UP * 0.4, "ac": 50.0, "v0": 3.0, "v1": 7.0, "boy": 0.3, "gy": -10.0})
	if effect == "steam":
		Sfx.play("fire", p, 0.6, 0.5)
	Sfx.play("water", p, 1.4)


# ================================================================ Suikōdan
## Yerden üç kol burularak ele toplanır (atış öncesi görünüş).
static func suikoudan_hazirlik(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suikoudan"
	var d = pj.fwd(c, t)
	var g = pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "cikis"), g, _yassi(d))


## Saydam mavi köpekbalığı hedefe yüzer, ağzı açılıp kapanır; ısırınca şişip suya çözülür.
static func suikoudan(j, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suikoudan"
	var m = j._mult(c) * j._elem_bonus(c, "suiton")
	# --- oynanış (eski kayıttan birebir)
	var pr = Projectile.new()
	pr.shooter = c
	pr.vel = j._aim(c, t) * 15.0   # anime Kisame: köpekbalığı görünür hızla yüzerek gelir
	pr.radius = 1.2
	pr.life = 3.0
	pr.homing = t
	pr.homing_turn = 5.0
	pr.info = {"dmg": 34.0 * m, "element": "suiton", "knock": 14.0, "launch": 5.0, "kind": "heavy", "hitstop": 0.07}
	var sk := Node3D.new()
	sk.add_child(KA.kur(ID, "balik", 1.0, {"dogus": 0.2}))
	sk.add_child(KA.kur(ID, "goz", 1.0, {"dogus": 0.2}))
	sk.add_child(KA.kor(ID, 40, 0.6, {"bir": false, "yon": Vector3(0, 0.6, 1), "ac": 55.0, "v0": 1.5, "v1": 4.5, "ya": 0.8, "boy": 0.24, "gy": -9.0}))
	pr.add_child(sk)
	var ck = {"t": 0.0}
	pr.on_tick = func(_p: Projectile, dt: float) -> void:
		ck["t"] += dt
		var tt = float(ck["t"])
		sk.position.y = sin(tt * 3.0) * 0.12
		sk.rotation.z = sin(tt * 2.2) * 0.08
	pr.on_hit = func(pos: Vector3, _tg: Node3D) -> void:
		var b: Basis = pr.global_basis if is_instance_valid(pr) else Basis()
		KA.koy(j, KA.kur(ID, "carpma"), pos, -b.z)
		KA.kor_at(j, ID, pos, 60, 1.0, {"yon": (-b.z + Vector3.UP).normalized(), "ac": 75.0, "v0": 4.0, "v1": 10.0, "ya": 0.9, "boy": 0.3, "gy": -12.0})
		if _yerde(pos, 3.0):
			KA.iz(j, ID, pos, Vector2.ONE * 7.0, 6.0)
		Sfx.play("water", pos)
	j.get_tree().current_scene.add_child(pr)
	pr.global_position = j._hand(c)


# ================================================================ Daibakufu
## Önde yerden dev koyu girdap yükselir, öne devrilip sel dalgasına döner; dalga yapanın önünden ileri koşar, geçtiği yeri
## sel yatağı kaplar. Oynanış: 0,8 sn'de girdap çarpması + dalganın süpürdüğü küreler (eski _great_wave ile aynı sayılar).
static func daibakufu(js, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_daibakufu_no_jutsu"
	var dir: Vector3 = js._aim_flat(c, t)
	var start: Vector3 = js._ground(c.global_position + dir * 14.0)   # sütun oyuncu kamerasını yutmasın
	Sfx.play("water", start, 0.6)
	KA.koy(js, KA.kur(ID, "sutun"), start, dir)
	KA.kor_at(js, ID, start + Vector3.UP * 12.0, 90, 1.6, {"yon": Vector3.UP + dir * 0.6, "ac": 50.0, "v0": 5.0, "v1": 12.0, "kutu": Vector3(4, 2, 4), "boy": 0.45, "gy": -12.0, "ani": 0.4})
	js.get_tree().create_timer(0.8).timeout.connect(func():
		if not is_instance_valid(c):
			return
		var d = js._jd(ID).duplicate()
		d["tier"] = 5
		_sel(js, c, d, js._aim_flat(c, t))
		var yk := Combat.yogurma(c)
		js.get_tree().create_timer(1.1).timeout.connect(func():   # sel yatağının sonunda su kalır (CLAUDE.md 26), kendi sel görüntüsüyle
			var at: Vector3 = start + dir * 14.0
			var g := KA.koy(js, KA.kur(ID, "sel", 1.0, {"dogus": 0.3, "boy": Vector3(1.3, 1.0, 1.3)}), KatonLib.floor_at(at), dir)
			SavasSuyu.bas(at, 260.0 * yk, g))
		Combat.hit_sphere(c, start + dir * 10.0 + Vector3.UP, 20.0, js._inf(c, ID, 1.4, {"knock": 22.0, "launch": 6.0}))
		if Game.world: Game.world.env.add_shake(1.2))


static func _sel(js, c: Node3D, d: Dictionary, dir: Vector3) -> void:
	const ID := "suiton_daibakufu_no_jutsu"
	var tier = int(d.get("tier", 2))
	var vr = JutsuEngine.vary(d)
	var w = (5.0 + tier * 2.0) * vr["size"]
	var dist = (14.0 + tier * 3.0) * maxf(1.0, vr["size"] * 0.8)
	var inf = JutsuEngine.info(c, d, 1.0, {"knock": 14.0 + tier * 2})
	var start: Vector3 = js._ground(c.global_position + dir * 2.0)
	var dalga := KA.kur(ID, "dalga", 1.0, {"omur": 1.0, "sonme": 0.3, "dogus": 0.2, "boy": Vector3(w / 16.0, 1.0, 1.0)})
	KA.koy(js, dalga, start + dir * 2.0, dir)
	var hit = []
	var st = {"i": 0, "sel": 0}
	var tw = dalga.create_tween()
	var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	var dalga_kutu := [dalga]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(k: float):
		var dalga_can = VFX.canli(dalga_kutu)
		var c_g: Node3D = VFX.canli(c_k)
		st["i"] += 1
		var p = start + dir * k * dist
		if is_instance_valid(dalga_can):
			dalga_can.global_position = Game.jutsu_floor_at(p + dir * 2.0)
		while float(st["sel"]) * 7.0 + 4.0 < k * dist:   # dalganın ardında akan sel yatağı
			var q = start + dir * (float(st["sel"]) * 7.0 + 2.0)
			KA.koy(js, KA.kur(ID, "sel", 1.0, {"omur": 2.4 - k, "sonme": 0.6, "dogus": 0.15, "boy": Vector3(w / 16.0, 1.0, 1.0)}), KatonLib.floor_at(q), dir)
			KA.iz(js, ID, q, Vector2(w, 8.0), 7.0, dir)
			st["sel"] += 1
		if st["i"] % 5 == 0:
			KA.kor_at(js, ID, p + dir * 2.5 + Vector3.UP * 3.5, 16, 0.8, {"yon": (dir + Vector3.UP * 0.7).normalized(), "ac": 30.0, "v0": 4.0, "v1": 8.0, "kutu": Vector3(w * 0.4, 0.5, 0.5), "boy": 0.4, "gy": -12.0})
		if is_instance_valid(c_g):
			hit.append_array(Combat.hit_sphere(c_g, p + Vector3.UP, w * 0.5, inf, hit)), 0.0, 1.0, 1.0)
	Sfx.play("water", start, 0.6)


# ================================================================ Teppōdama
## Ağızdan tükürülen iri, tanecikli su topu; arkasından serpinti savrulur, çarpınca yıldız gibi tırtıklı sıçrama.
static func teppodama(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_teppodama"
	pj.busy(c, 0.8)
	var mo := _agiz(pj, c)
	var from = mo + c.face_dir() * 1.1
	KA.koy(pj, KA.kur(ID, "agiz"), mo, c.face_dir())
	var look = func(s: float) -> Node3D:
		var core = Node3D.new()
		core.add_child(KA.kur(ID, "top", s / 3.0, {"dogus": 0.15}))
		return core
	var launched = func(pr: Projectile, _dir: Vector3) -> void:
		pr.add_child(KA.kor(ID, 40, 0.5, {"bir": false, "yon": Vector3(0, 0.3, 1), "ac": 40.0, "v0": 1.0, "v1": 3.0, "ya": 1.0, "boy": 0.3, "gy": -10.0}))
	var impact = func(p: Vector3, dir: Vector3) -> void:
		KA.koy(pj, KA.kur(ID, "carpma"), p, dir)
		KA.kor_at(pj, ID, p, 60, 0.9, {"yon": -dir + Vector3.UP * 0.5, "ac": 80.0, "v0": 6.0, "v1": 13.0, "ya": 1.0, "boy": 0.3, "gy": -12.0})
		if _yerde(p):
			KA.iz(pj, ID, p, Vector2.ONE * 8.0, 5.0)
	LazyFx.g("SuitonFXA")._water_bolt(pj, c, ID, pj.tg(c, t, 26.0), from, 3.0, 22.0, 1.8, {"knock": 20.0, "launch": 3.0}, 2.0, 0.3, look, launched, impact)
	pj.shake(0.3)
	Sfx.play("water", c.global_position, 0.6)
