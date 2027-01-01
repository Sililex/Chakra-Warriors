extends RefCounted
## Katon: Gōkakyū v2 (Katon rehberi kart 03, 2026-12-22): geniş alınlı, tek parça dev ateş topu; önünde üç iri kıvrım, arkasında
## içe kapanan taç, gövdenin arkasında örtüşen kızıl hilaller. Ağızdan çıkan dar boğaz topun alt üçte birine bağlanır.
## Oynanış eskisiyle birebir (KatonFXB.katon_goukakyuu = Jutsu.j_katon_goukakyuu): mermi hız 1.5 → 0.22 sn şişme (3) → 30'a hızlanma (80/sn),
## yarıçap max(1.7, R*0.95), ömür 3.6, hasar 26*m, itme 14, kaldırma 6, yanma 3; zeminden R yükseklikte akar, 0.12 sn'de bir zemin çatlağı;
## çarpınca 0.05 sn sonra patlama izi + çatlak + sarsıntı 1.2 + ekran parlaması + 4 m ikinci vuruş (8*m), 2 yanma vuruşu (0.35 sn, 2*m).
## Görsel: plan/blender/katon/v2/katon_goukakyuu.py → data/fx_katon_goukakyuu.bin.

const ID := "katon_goukakyuu"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const BOYA := {
	"govde": [Vector3(0.20, 0.010, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1.0, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(2.4, 5.0), "kontrast": 1.35, "yirt": 0.50}],
	"alin": [Vector3(1.1, 0.10, 0.015), Vector3(2.5, 0.75, 0.03), Vector3(3.6, 1.9, 0.14), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(2.0, 4.0), "kontrast": 1.0, "yirt": 0.3}],
	"is": [Vector3(0.050, 0.030, 0.032), Vector3(0.115, 0.075, 0.070), Vector3(0.24, 0.15, 0.11), Vector3(0.50, 0.24, 0.10), {"sik": Vector2(5.0, 8.0), "kontrast": 1.0, "delik": 0.26, "kontur": 0.04}],
}
## eski etkin zamanlama aynı (0.8 sn hazırlık / 0.95 sn sonrası); klip 60 kare/sn
const PANIM := {"base": "breath", "bl": "k_katon_goukakyuu", "pre": 0.8, "post": 0.95, "kendi": true}
static var _firca := {}


## Bu tekniğin kendi boyası (kart paleti; şekiller kendi modelinden)
static func _boya(ad := "govde") -> ShaderMaterial:
	if _firca.has(ad):
		return _firca[ad]
	var b: Array = BOYA[ad]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/stil5/firca.gdshader")
	for i in 4:
		m.set_shader_parameter(["koyu", "orta", "acik", "uc_renk"][i], b[i])
	for k in b[4]:
		m.set_shader_parameter(k, b[4][k])
	_firca[ad] = m
	return m


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var m: float = Jutsu._mult(c) * Jutsu._elem_bonus(c, "katon")
	var dir: Vector3 = Jutsu._aim(c, t)
	var start: Vector3 = Jutsu._mouth(c) + dir * 0.9
	var sc := c.get_tree().current_scene
	Sfx.play("fire", start, 0.8, 1.4)
	Sfx.play("wind", start, 0.5, 0.7)   # derin tek nefes
	# --- oynanış (Jutsu.j_katon_goukakyuu'dan birebir)
	var pr = Projectile.new()
	pr.shooter = c
	pr.vel = dir * 1.5
	pr.radius = 1.7
	pr.life = 3.6
	pr.info = {"dmg": 26.0 * m, "element": "katon", "knock": 14.0, "launch": 6.0, "kind": "heavy", "hitstop": 0.09, "burn": 3.0, "kendi_iz": true}
	var g: float = pr.epic
	var R := 1.6 * g   # topun görünen yarıçapı (≈ zemin üstü yüksekliği)
	pr.yog = 1.0
	pr.radius = maxf(1.7, R * 0.95)
	var uzak := O.kamera_uzak(start)
	var top := _top(v, R, uzak)
	pr.add_child(top)
	var bogaz := _bogaz(v, c, R)
	var st = {"age": 0.0, "scar": 0.0, "n": 0, "yol": 0.0}
	var cw = weakref(c)   # gecikmeli geri çağrılar silinen düğümü doğrudan yakalamasın (atan ölebilir, boğaz erken silinir)
	var bw = weakref(bogaz)
	pr.on_tick = func(p: Projectile, dt: float) -> void:
		st["age"] += dt
		if st["age"] < 0.22:
			p.vel = dir * 3.0
		else:
			p.vel = p.vel.move_toward(dir * 30.0, dt * 80.0)
		var gy = Game.jutsu_floor_at(p.global_position).y
		p.global_position.y = lerpf(p.global_position.y, gy + 1.6 * g, minf(1.0, dt * 3.0))
		_ucus(top, bw.get_ref(), cw.get_ref(), p, R, st["age"])
		if p.global_position.y - gy > R * 1.6:
			return
		var gp0 = Vector3(p.global_position.x, gy, p.global_position.z)
		st["scar"] -= dt
		if st["scar"] <= 0.0 and st["age"] > 0.3:
			st["scar"] = 0.12
			LazyFx.g("KatonFXB")._crack_zone(gp0, 2.6 * g, 6.0)
		st["yol"] += p.vel.length() * dt
		if st["yol"] > R * 0.55 and st["age"] > 0.15:   # altındaki yer tutuşur: kısa yanan diller + her ikincide yanık
			st["yol"] = 0.0
			st["n"] = int(st["n"]) + 1
			_yer_yanar(v, p, gp0, R, int(st["n"]), uzak)
	pr.on_hit = func(pos: Vector3, _tg: Node3D) -> void:
		var ge = pr.epic
		var hl: Array = pr.hit_list
		var gp = Game.jutsu_floor_at(pos)
		var yerde: bool = pos.y - gp.y < R * 1.7
		var eng := _patla(v, pos, gp, yerde, dir, R, ge)
		var et = eng.create_tween()
		et.tween_interval(0.05)
		et.tween_callback(func():
			var c2 = cw.get_ref()
			LazyFx.g("KatonFXB")._blast_marks(pos, 1.3 * ge)
			LazyFx.g("KatonFXB")._crack_zone(gp, 3.0 * ge * ge)
			if Game.world:
				Game.world.env.add_shake(1.2)
				Game.world.env.screen_flash(0.15)
			if c2 != null:
				Combat.hit_sphere(c2, pos, 4.0, {"dmg": 8.0 * m, "element": "katon", "knock": 16.0, "launch": 7.0, "kind": "heavy", "burn": 3.0}, hl))
		var ew = weakref(eng)
		Sfx.play("fire", pos, 0.9, 1.0)
		Jutsu._ticks(2, 0.35, func(_k):
			var c3 = cw.get_ref()
			if ew.get_ref() != null and c3 != null:
				Combat.hit_sphere(c3, pos, 3.2 * ge, {"dmg": 2.0 * m, "element": "katon", "knock": 0.0, "kind": "light", "burn": 2.0}, []))
	sc.add_child(pr)
	pr.global_position = Jutsu._mouth(c) + dir * (R * 1.35 + 1.0)


## Top (-Z ileri, yarıçap 1 → R): alın + gövde + üç kıvrım + hilaller + taç; ışık, köz, ısı, uğultu. LOD: uzakta yalnız alın / gövde / taç
static func _top(v: Dictionary, R: float, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	var F := _boya()
	var orta := uzak > 25.0
	var cok := uzak > 60.0
	g.add_child(O.mi(v, "govde", F, {"dalga": 0.05, "salinim": 0.04, "akis": 2.4}))
	var al := O.mi(v, "alin", _boya("alin"), {"dalga": 0.035, "salinim": 0.0, "akis": 3.0, "ton_kay": 0.05})
	al.name = "alin"
	g.add_child(al)
	var tc := O.mi(v, "tac", F, {"dalga": 0.05, "salinim": 0.16, "akis": 3.4})
	tc.name = "tac"
	g.add_child(tc)
	if not cok:
		var kv := O.mi(v, "kivrim", _boya("alin"), {"dalga": 0.04, "salinim": 0.03, "akis": 2.0})
		kv.name = "kivrim"
		g.add_child(kv)
		var hl := O.mi(v, "hilal", F, {"dalga": 0.05, "salinim": 0.06, "akis": 2.8, "isi": 0.85})
		hl.name = "hilal"
		g.add_child(hl)
	g.scale = Vector3.ONE * R * 0.35
	var l := O.isik(kok, 5.0, 18.0 * R / 1.6)
	if l:
		l.position = Vector3(0, 0, R * 0.4)
	if not cok:
		var kr := O.kor(40 if not orta else 16, R * 0.7, Vector3(0, 0.25, 1), 35.0, 2.0, 6.0)
		kr.position = Vector3(0, 0, R * 0.9)
		kok.add_child(kr)
		var a := AudioStreamPlayer3D.new()
		a.stream = Sfx._pick("fire")
		a.unit_size = 8.0
		a.pitch_scale = 0.65
		a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.8))
		a.autoplay = true
		kok.add_child(a)
	if not orta:
		var isi := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(2.6, 2.4) * R
		isi.mesh = q
		isi.material_override = O.isi_mat()
		isi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		isi.position = Vector3(0, R * 0.5, R * 1.2)
		kok.add_child(isi)
	return kok


## Boğaz: ağızdan topun alt üçte birine uzanan dar alev boynu (dünyada; her kare ağız → top), 0.45 sn sonra kopup topa koşar
static func _bogaz(v: Dictionary, c: Node3D, R: float) -> MeshInstance3D:
	var b := O.mi(v, "bogaz", _boya(), {"dalga": 0.03, "salinim": 0.06, "akis": 5.0, "ton_kay": 0.1})
	O.sahne().add_child(b)
	b.global_position = Jutsu._mouth(c)
	b.scale = Vector3(0.01, 0.01, 0.01)
	b.set_meta("kopus", b.global_position)
	var bw = weakref(b)   # boğaz 0.75 sn'de kendisi silinir: zamanlayıcı onu doğrudan yakalamasın
	b.get_tree().create_timer(1.0).timeout.connect(func():
		var bb = bw.get_ref()
		if is_instance_valid(bb):
			bb.queue_free())
	return b


## Her kare: şişme (0-0.22 sn, alın önce açılır), kıvrımlar yanlara devrilir, hilaller ters döner, taç nefes alır; boğaz ağızdan topa
static func _ucus(top: Node3D, b, c, p: Projectile, R: float, yas: float) -> void:
	var g: Node3D = top.get_node_or_null("g")
	if g == null:
		return
	var u := clampf(yas / 0.22, 0.0, 1.0)
	var s := 0.35 + 0.65 * (1.0 - pow(1.0 - u, 3.0)) + 0.06 * sin(u * PI)
	g.scale = Vector3(1.0, 1.0, 1.0 + 0.12 * clampf((yas - 0.22) / 0.3, 0.0, 1.0)) * R * s
	var kv: Node3D = g.get_node_or_null("kivrim")
	if kv:
		kv.rotation.z = yas * 0.9   # öndeki sarı kıvrımlar yanlara devrilir (yüzeyde döner)
	var hl: Node3D = g.get_node_or_null("hilal")
	if hl:
		hl.rotation.z = -yas * 0.6
	var tc: Node3D = g.get_node_or_null("tac")
	if tc:
		tc.scale = Vector3(1.0, 1.0, 1.0 + 0.1 * sin(yas * 11.0))
	if is_instance_valid(b):
		var son: Vector3 = p.global_position + Vector3.DOWN * R * 0.38 + p.global_basis.z * R * 0.55
		var kok: Vector3
		if yas < 0.45 and is_instance_valid(c):
			kok = Jutsu._mouth(c)
			b.set_meta("kopus", kok)
		else:   # kopar: kök topa koşar
			kok = (b.get_meta("kopus") as Vector3).lerp(son, clampf((yas - 0.45) / 0.2, 0.0, 1.0))
			b.set_instance_shader_parameter("sonum", clampf((yas - 0.45) / 0.25, 0.0, 1.0))
		var L := kok.distance_to(son)
		if L < 0.05 or yas > 0.75:
			b.queue_free()
			return
		b.global_position = kok
		b.look_at(son, Vector3.UP if absf((son - kok).normalized().y) < 0.95 else Vector3.RIGHT)
		var k := R * 0.8 * clampf(yas / 0.12, 0.2, 1.0)
		b.scale = Vector3(k, k, L)


## Topun altında yer tutuşur: kısa yanan diller (kendi modeli) + her ikinci adımda yanık izi
static func _yer_yanar(v: Dictionary, p: Projectile, gp0: Vector3, R: float, n: int, uzak: float) -> void:
	var yan: Vector3 = (p.vel as Vector3).cross(Vector3.UP).normalized() * randf_range(-0.45, 0.45) * R
	if uzak < 40.0:
		var k := O.mi(v, "kalan", _boya(), {"dalga": 0.03, "salinim": 0.08, "akis": 3.0})
		O.sahne().add_child(k)
		k.global_position = Game.jutsu_floor_at(gp0 + yan + Vector3.UP * 0.5)
		k.rotation.y = randf() * TAU
		var b := randf_range(0.22, 0.38) * R
		var om := randf_range(0.5, 1.0)
		O.surec(k, om, func(x: float):
			var u := x / om
			k.scale = Vector3.ONE * b * (0.3 + 0.7 * clampf(u / 0.15, 0.0, 1.0)) * Vector3(1, 1.0 - 0.5 * u, 1)
			k.set_instance_shader_parameter("isi", 1.0 - 0.6 * u)
			k.set_instance_shader_parameter("sonum", clampf((u - 0.5) / 0.5, 0.0, 1.0)))
	if n % 2 == 0:
		_iz(v, gp0, R * 0.62 * 2.0, 5.0, 0.7)
	if n % 3 == 0:
		O.YI.ekle(gp0, R * 1.2, O.YI.RUZGAR, 0.7, p.vel.normalized(), 1.0)


static func _iz(v: Dictionary, at: Vector3, cap: float, sn: float, guc := 1.0) -> void:
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
	dc.size = Vector3(cap, 3.0, cap)
	dc.cull_mask = 0xFFFFF
	dc.modulate.a = guc
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.6
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(sn)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)


## Çarpma: çekirdek yüzeye basılır (ezilir) → geniş çanak açılır → taç üstten kapanır, kurum kalır; yerde iz + yanan diller.
## Dönen düğüm en az 1.4 sn yaşar (eski patlama gövdesi gibi yanma vuruşlarının koşulu)
static func _patla(v: Dictionary, pos: Vector3, gp: Vector3, yerde: bool, dir: Vector3, R: float, ge: float) -> Node3D:
	var F := _boya()
	var uzak := O.kamera_uzak(pos)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var merkez: Vector3 = Vector3(pos.x, gp.y, pos.z) if yerde else pos
	kok.global_position = merkez
	var n := Vector3.UP if yerde else -dir.normalized()
	if not yerde:
		var yan := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
		kok.global_basis = Basis(yan, n, yan.cross(n))
	var S := R * 1.25
	# 1) basılan çekirdek: alın + gövde yüzeye ezilir (0-0.1 sn)
	var ez := Node3D.new()
	kok.add_child(ez)
	ez.position = Vector3(0, R * 0.8, 0)
	ez.rotation.x = -PI / 2.0   # alın yüzeye bakar
	var eg := O.mi(v, "govde", F, {"dalga": 0.05, "ton_kay": 0.2})
	var ea := O.mi(v, "alin", _boya("alin"), {"ton_kay": 0.5})
	ez.add_child(eg)
	ez.add_child(ea)
	# 2) çanak (yerde +Y yukarı): 0.04'ten itibaren dışa açılır
	var cn := O.mi(v, "canak", F, {"dalga": 0.06, "salinim": 0.1, "akis": 3.0})
	kok.add_child(cn)
	# 3) taç: üstte, içe kapanarak yukarı yükselir
	var tc := O.mi(v, "tac", F, {"dalga": 0.05, "salinim": 0.14, "akis": 3.4})
	tc.rotation.x = -PI / 2.0
	tc.position = Vector3(0, R * 0.5, 0)
	kok.add_child(tc)
	var l := O.isik(kok, 11.0, 24.0 * ge)
	if l:
		l.position = Vector3(0, R * 0.8, 0)
	var bas := MeshInstance3D.new()
	if uzak < 25.0:
		var q := QuadMesh.new()
		q.size = Vector2(1, 1)
		bas.mesh = q
		bas.material_override = O.isi_mat()
		bas.position = Vector3(0, R, 0)
		kok.add_child(bas)
	O.surec(kok, 1.6, func(x: float):
		var ezil := clampf(x / 0.1, 0.0, 1.0)
		ez.scale = Vector3(1.0 + 0.12 * ezil, 1.0 + 0.12 * ezil, 1.0 - 0.45 * ezil) * R   # alın basılır; düz tabak olmaz
		ez.position.y = R * (0.8 - 0.55 * ezil)
		ea.set_instance_shader_parameter("sonum", clampf((x - 0.03) / 0.09, 0.0, 1.0))
		eg.set_instance_shader_parameter("sonum", clampf((x - 0.04) / 0.10, 0.0, 1.0))
		var ac := 1.0 - pow(1.0 - clampf((x - 0.04) / 0.18, 0.0, 1.0), 3.0)
		var son := clampf((x - 0.5) / 0.8, 0.0, 1.0)
		cn.scale = Vector3(S * (0.2 + 0.95 * ac), S * (0.4 + 0.9 * ac) * (1.0 - 0.4 * son), S * (0.2 + 0.95 * ac))
		cn.set_instance_shader_parameter("kivir", 0.3 * ac)
		cn.set_instance_shader_parameter("isi", 1.0 - 0.6 * clampf((x - 0.22) / 0.4, 0.0, 1.0))
		cn.set_instance_shader_parameter("sonum", son * son)
		# taç: 0.1-0.5 yükselir, 0.35'ten sonra üstten kapanır (eksene toplanır) ve erir
		var yuk := clampf((x - 0.1) / 0.4, 0.0, 1.0)
		var kap := clampf((x - 0.35) / 0.5, 0.0, 1.0)
		tc.scale = Vector3(R * (1.1 - 0.7 * kap), R * (1.1 - 0.7 * kap), R * (0.2 + 1.2 * yuk)) * 0.9
		tc.set_instance_shader_parameter("isi", 1.0 - 0.7 * kap)
		tc.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.6, 0.0, 1.0))
		if bas.mesh:
			bas.scale = Vector3.ONE * R * 3.0 * ac
			bas.set_instance_shader_parameter("guc", 1.5 * (1.0 - clampf(x / 0.4, 0.0, 1.0)))
		if l:
			l.light_energy = 11.0 * (1.0 - clampf(x / 0.9, 0.0, 1.0)))
	# kurum: taç kapanınca üstten yükselen koyu öbek
	if uzak < 50.0:
		for i in 2:
			var d := O.mi(v, "kurum", _boya("is"), {"dalga": 0.05, "salinim": 0.0, "akis": 1.0})
			d.scale = Vector3.ONE * 0.01
			O.sahne().add_child(d)
			var dp := merkez + n * R * (1.2 + i * 0.5) + Vector3(randf_range(-0.5, 0.5), 0, randf_range(-0.5, 0.5)) * R
			d.global_position = dp
			var b0 := R * randf_range(0.55, 0.8)
			var gec := 0.45 + i * 0.15
			O.surec(d, 2.2, func(x: float):
				var u := clampf((x - gec) / 1.6, 0.0, 1.0)
				d.scale = Vector3.ONE * (0.01 if x < gec else b0 * (0.5 + 0.8 * u))
				d.global_position = dp + Vector3.UP * (u * 2.5 * R * 0.6)
				d.set_instance_shader_parameter("sonum", clampf((u - 0.35) / 0.65, 0.0, 1.0)))
	var kk := O.kor(70 if uzak < 20.0 else (30 if uzak < 50.0 else 8), R * 0.5, n, 70.0, 4.0, 12.0, true, true)
	(kk.process_material as ParticleProcessMaterial).gravity = Vector3(0, -7.0, 0)
	O.sahne().add_child(kk)
	kk.global_position = merkez + n * 0.4
	kk.get_tree().create_timer(1.2).timeout.connect(kk.queue_free)
	if yerde:
		_iz(v, gp, R * 1.7 * 2.0, randf_range(10.0, 14.0))
		O.YI.ekle(gp, R * 2.6, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.3)
		O.YI.ekle(gp, R * 1.5, O.YI.YANIK, 12.0)
		if uzak < 45.0:
			for i in 8:   # çarpma yerinde birkaç saniye yanan diller
				var a := i * 2.39996 + randf() * 0.5
				var k := O.mi(v, "kalan", F, {"dalga": 0.03, "salinim": 0.08, "akis": 3.0})
				O.sahne().add_child(k)
				k.global_position = Game.jutsu_floor_at(gp + Vector3(cos(a), 0, sin(a)) * R * randf_range(0.35, 1.5) + Vector3.UP * 0.6)
				k.rotation.y = randf() * TAU
				var b := randf_range(0.2, 0.46) * R
				var om := randf_range(1.8, 4.0)
				O.surec(k, om, func(x: float):
					var u := x / om
					k.scale = Vector3.ONE * b * clampf(x / 0.2, 0.1, 1.0) * Vector3(1, 1.0 - 0.4 * u, 1)
					k.set_instance_shader_parameter("isi", 1.0 - 0.7 * u)
					k.set_instance_shader_parameter("sonum", clampf((u - 0.6) / 0.4, 0.0, 1.0)))
	return kok
