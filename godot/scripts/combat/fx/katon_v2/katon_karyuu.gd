extends RefCounted
## Katon: Karyū Endan v2 (Katon rehberi kart 05, 2026-12-22): uzun boyunlu tek alev ejderi; kaş sırtları geriye yatık, alt çene ince, yele kesik.
## Oynanış eskisiyle birebir (katon_g2.karyuu = Jutsu.j_katon_karyuu): mermi hız 14 (yön + 0.35 yukarı), yarıçap 1.4, ömür 3.5, hedef takibi
## (dönüş 1.6), hasar 28*m, itme 14, kaldırma 5; uçarken yana / yukarı salınım (konum); çarpınca patlama izi (epic) + 4*epic çatlak +
## 4 m ikinci vuruş (10*m, itme 12, kaldırma 4) + sarsıntı 0.6. Meşguliyet yok (eskisi gibi).
## Görsel: plan/blender/katon/v2/katon_karyuu.py → data/fx_katon_karyuu.bin. Baş önderlik eder; boyun (16 halka, ~22 m) başın geçtiği yolu
## gecikmeli izler (S eğrisi), yele dış virajda açılır, göğüsten kuyruğa incelir. Temasta çene kapanır, iki bıyık yana savrulur, boyun halkaları
## sırayla başa yığılır ve sarmal olup yukarı taşar.

const ID := "katon_karyuu"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const BOYA := {
	"sarmal": [Vector3(0.20, 0.010, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1.0, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(7.0, 22.0), "kontrast": 2.0, "yirt": 0.45, "delik": 0.36, "kontur": 0.16}],
	"boyun": [Vector3(0.20, 0.010, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1.0, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.45, 7.0), "kontrast": 1.6, "yirt": 0.0, "faz": 0.0}],
	"govde": [Vector3(0.20, 0.010, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1.0, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(4.0, 7.0), "kontrast": 1.6, "yirt": 0.55, "kontur": 0.14}],
}
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (zorlanan Gōkakyū hareketi yerine kendi 60 kare/sn klibi), 1.0 sn sonrası
const PANIM := {"base": "breath", "bl": "k_katon_karyuu", "pre": 0.7, "post": 1.0, "kendi": true}
const S := 1.45          # baş ölçeği (eski modelle aynı)
const HALKA := 16
const ARA := 1.35        # halkalar arası (m): boyun ~22 m
static var _m := {}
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


## Yürüyen alev (köşe alfası sırasıyla açılır): sarmal yukarı taşarken
static func _mat() -> ShaderMaterial:
	if _m.has("m"):
		return _m["m"]
	var sh := Shader.new()
	sh.code = Game.sh(O.ALEV_SH.replace("varying vec3 vc;", "varying vec3 vc;\nvarying float va;\ninstance uniform float yuru = 2.0;") \
		.replace("vc = COLOR.rgb;", "vc = COLOR.rgb;\n\tva = COLOR.a;") \
		.replace("float yirt = n3", "if (va > yuru + (n3(vec3(UV * 9.0, 1.0)) - 0.5) * 0.06) { discard; }\n\tfloat yirt = n3"))
	var m := ShaderMaterial.new()
	m.shader = sh
	for k in 6:
		m.set_shader_parameter("c%d" % k, Color(O.AILE["F"][k]))
	m.set_shader_parameter("parlak", 1.15)
	_m["m"] = m
	return m


## Hazırlık: göğüs açılırken ağız önünde iki sıcak kaş çizgisi çatallanır (salınımdan önceki son 0.3 sn), boğuk kükreme
static func form(pj, c: Node3D, rt: float) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.after(maxf(0.0, rt - 0.3), func():
		var c_l0: Node3D = __cw.get_ref()
		if not pj.live(c_l0):
			return
		Sfx.play("roar", c_l0.global_position, 0.6, 0.5)
		var kok := Node3D.new()
		O.sahne().add_child(kok)
		var kl := []
		for taraf in [1.0, -1.0]:
			var k := O.mi(v, "kas", _boya(), {"dalga": 0.0, "salinim": 0.02, "akis": 6.0, "ton_kay": 0.2})
			kok.add_child(k)
			k.scale = Vector3(taraf, 1.0, 1.0) * 0.1
			kl.append(k)
		O.surec(kok, 0.32, func(x: float):
			var c_l1: Node3D = __cw.get_ref()
			if not pj.live(c_l1):
				kok.visible = false
				return
			var ag: Vector3 = KA.agiz(pj, c_l1)
			kok.global_position = ag + c_l1.face_dir() * 0.15
			kok.look_at(kok.global_position + c_l1.face_dir(), Vector3.UP)
			var u := clampf(x / 0.22, 0.0, 1.0)
			for k in kl:
				var mk: MeshInstance3D = k
				mk.scale = Vector3(signf(mk.scale.x), 1.0, 1.0) * (0.3 + 1.5 * u)
				mk.set_instance_shader_parameter("sonum", clampf((x - 0.27) / 0.05, 0.0, 1.0))))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var m = Jutsu._mult(c) * Jutsu._elem_bonus(c, "katon")
	Sfx.play("fire", c.global_position, 0.8)
	var mo = Jutsu._mouth(c)
	var d = Jutsu._aim(c, t)
	var uzak := O.kamera_uzak(mo)
	# --- oynanış (Jutsu.j_katon_karyuu'dan birebir)
	var pr = Projectile.new()
	pr.shooter = c
	pr.vel = (d + Vector3.UP * 0.35).normalized() * 14.0
	pr.radius = 1.4
	pr.life = 3.5
	pr.homing = t
	pr.homing_turn = 1.6
	pr.info = {"dmg": 28.0 * m, "element": "katon", "knock": 14.0, "launch": 5.0, "kind": "heavy", "hitstop": 0.08, "kendi_iz": true}
	var bas := _bas(v, uzak)
	pr.add_child(bas)
	var dur := {"yol": [mo], "bitti": false, "at": Vector3.ZERO, "yut": 0.0, "yas": 0.0}
	var t0 = randf() * TAU
	pr.on_tick = func(p: Projectile, dt: float) -> void:
		var side = p.vel.cross(Vector3.UP).normalized()
		p.global_position += side * sin(Time.get_ticks_msec() * 0.007 + t0) * dt * 6.0 + Vector3.UP * cos(Time.get_ticks_msec() * 0.005 + t0) * dt * 2.0
		_ucus(bas, p, dur, dt)
	pr.on_hit = func(pos: Vector3, _tg: Node3D) -> void:
		var c_l1: Node3D = __cw.get_ref()
		var g = Jutsu._ground(pos)
		var e = minf(pr.epic, 1.6)
		dur["bitti"] = true
		dur["at"] = pos
		_carp(v, pos, g, pr.global_basis, e)
		LazyFx.g("KatonFXA")._blast_marks(pos, 1.0 * pr.epic)
		LazyFx.g("KatonFXA")._crack_zone(g, 4.0 * pr.epic, 6.0)
		Combat.hit_sphere(c_l1, pos, 4.0, {"dmg": 10.0 * m, "element": "katon", "knock": 12.0, "launch": 4.0, "kind": "heavy"}, pr.hit_list)
		if Game.world: Game.world.env.add_shake(0.6)
	pj.get_tree().current_scene.add_child(pr)
	pr.global_position = mo + d * 1.5
	dur["pr"] = weakref(pr)
	_boyun(v, dur, uzak)


## Baş (pr çocuğu; -Z ileri): kafatası + ince alt çene (ağız nefesle açılıp kapanır) + iki bıyık; ışık, köz, uğultu
static func _bas(v: Dictionary, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	g.position = Vector3(0, 0, 0.9 * S)   # ense merminin arkasında: burun ucu önde
	kok.add_child(g)
	var F := _boya()
	g.add_child(O.mi(v, "bas", F, {"dalga": 0.03, "salinim": 0.03, "akis": 3.0}))
	var cn := O.mi(v, "cene", F, {"dalga": 0.02, "salinim": 0.02, "akis": 3.0})
	cn.name = "cene"
	cn.position = Vector3(0, -0.12, 0.1)
	g.add_child(cn)
	if uzak < 50.0:
		for taraf in [1.0, -1.0]:
			var b := O.mi(v, "biyik", F, {"dalga": 0.0, "salinim": 0.12, "akis": 4.0})
			b.position = Vector3(0.18 * taraf, 0.0, -1.45)
			b.scale = Vector3(taraf, 1.0, 1.0)
			g.add_child(b)
	g.scale = Vector3.ONE * S * 0.2
	var l := O.isik(kok, 5.0, 16.0)
	if l:
		l.position = Vector3(0, 0.5, 0.5)
	if uzak < 45.0:
		var kr := O.kor(30, 0.8, Vector3(0, 0.3, 1), 50.0, 1.0, 5.0)
		kr.position = Vector3(0, 0, 1.2)
		kok.add_child(kr)
		var a := AudioStreamPlayer3D.new()
		a.stream = Sfx._pick("fire")
		a.unit_size = 7.0
		a.pitch_scale = 0.55
		a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.75))
		a.autoplay = true
		kok.add_child(a)
	return kok


## Her kare: baş ağızdan 0.25 sn'de belirir, çene nefesle açılır; ensenin yolu boyuna kaydedilir
static func _ucus(bas: Node3D, p: Projectile, dur: Dictionary, dt: float) -> void:
	dur["yas"] += dt
	var yas: float = dur["yas"]
	var g: Node3D = bas.get_node_or_null("g")
	if g == null:
		return
	var u := clampf(yas / 0.25, 0.0, 1.0)
	g.scale = Vector3.ONE * S * (0.2 + 0.8 * (1.0 - pow(1.0 - u, 3.0)))
	var cn: Node3D = g.get_node_or_null("cene")
	if cn:
		cn.rotation.x = -deg_to_rad(10.0 + 8.0 * sin(yas * 9.0))
	var ense: Vector3 = g.global_position
	var yol: Array = dur["yol"]
	if yol.is_empty() or (yol[0] as Vector3).distance_to(ense) > 0.2:
		yol.push_front(ense)
		if yol.size() > 260:
			yol.pop_back()


## Yol üzerinde baştan s metre gerideki nokta (yol[0] en yeni)
static func _nokta(yol: Array, s: float) -> Vector3:
	if s <= 0.0:
		return yol[0]
	var top := 0.0
	for i in range(1, yol.size()):
		var a: Vector3 = yol[i - 1]
		var b: Vector3 = yol[i]
		var l := a.distance_to(b)
		if top + l >= s:
			return a.lerp(b, (s - top) / maxf(l, 0.001))
		top += l
	return yol[yol.size() - 1]


## yolun köşesi yuvarlanır: boyun dirsek gibi kırılmaz
static func _yumusak(yol: Array, L: float, s: float) -> Vector3:
	var d := minf(ARA * 1.6, minf(s, L - s))
	if d <= 0.01:
		return _nokta(yol, s)
	return _nokta(yol, s) * 0.34 + (_nokta(yol, s - d) + _nokta(yol, s + d)) * 0.17 + (_nokta(yol, s - d * 0.5) + _nokta(yol, s + d * 0.5)) * 0.16


static func _uzunluk(yol: Array) -> float:
	var top := 0.0
	for i in range(1, yol.size()):
		top += (yol[i - 1] as Vector3).distance_to(yol[i])
	return top


## Boyun: 16 halka başın yolunu gecikmeli izler (S eğrisi), göğüsten kuyruğa incelir; yele dış virajda açılır.
## Temastan sonra halkalar yol boyunca sırayla başa yığılır (40 m/sn) ve orada kaybolur
static func _boyun(v: Dictionary, dur: Dictionary, uzak: float) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var F := _boya()
	var halkalar := []
	var adim := 1 if uzak < 35.0 else 2   # uzakta yarı halka (aralar iki kat)
	for k in range(0, HALKA, adim):
		var h := O.mi(v, "boyun", _boya("boyun"), {"dalga": 0.03, "salinim": 0.0, "akis": 1.6, "evre": -k * 0.45 / (1.6 * 0.55)})   # desen halkadan halkaya sürer
		h.visible = false
		kok.add_child(h)
		var y: MeshInstance3D = null
		if k >= 1 and k <= 8 and k % 2 == 1 and uzak < 45.0:
			var pv := Node3D.new()
			h.add_child(pv)
			y = O.mi(v, "yele", F, {"dalga": 0.02, "salinim": 0.1, "akis": 3.5})
			y.rotation.y = PI
			pv.add_child(y)
		halkalar.append([h, k, y])
	O.surec(kok, 10.0, func(_x: float):
		var yol: Array = dur["yol"]
		if not dur["bitti"] and dur.has("pr") and (dur["pr"] as WeakRef).get_ref() == null:
			dur["bitti"] = true   # mermi çarpmadan silindi: boyun yine başa yığılıp kaybolur
		if yol.size() < 2:
			return
		if dur["bitti"]:
			dur["yut"] = float(dur["yut"]) + 40.0 / 60.0
		var L := _uzunluk(yol)
		var yut: float = dur["yut"]
		var hepsi_bitti := true
		var onceki_yon := Vector3.ZERO
		for e in halkalar:
			var h: MeshInstance3D = e[0]
			var k: int = e[1]
			var s0 := k * ARA - yut
			var s1 := s0 + ARA * adim
			if s0 < 0.0 or s0 > L - 0.1:
				h.visible = false
				if s0 >= 0.0:
					hepsi_bitti = false
				continue
			hepsi_bitti = false
			var a := _yumusak(yol, L, s0)
			var b := _yumusak(yol, L, minf(s1, L))
			if a.distance_to(b) < 0.05:
				h.visible = false
				continue
			h.visible = true
			h.global_position = a
			h.look_at(b, Vector3.UP if absf((b - a).normalized().y) < 0.95 else Vector3.RIGHT)
			var w := S * (0.42 - 0.017 * k)
			if dur["bitti"]:
				w *= clampf(s0 / 2.0, 0.15, 1.0)   # başa yığılırken daralır
			h.scale = Vector3(w, w, a.distance_to(b) * 1.04)
			var yon := (b - a).normalized()
			var y: MeshInstance3D = e[2]
			if y and onceki_yon != Vector3.ZERO:
				var bk := yon - onceki_yon   # viraj: dış taraf bükülmenin tersi
				var dis := h.global_basis.inverse() * (-bk)
				var aci := atan2(dis.x, dis.y) if bk.length() > 0.02 else 0.0
				var pv: Node3D = y.get_parent()
				pv.rotation.z = lerp_angle(pv.rotation.z, -aci * 0.8, 0.2)
				var ac := clampf(bk.length() * 6.0, 0.0, 1.0)
				y.scale = Vector3(1.0, 1.0 + 1.2 * ac, 1.0 + 0.5 * ac) * 1.3
				y.position = Vector3(0, 0.75, -0.4)
			onceki_yon = yon
		if dur["bitti"] and hepsi_bitti:
			kok.queue_free())


## Temas: çene kapanır, iki bıyık yana savrulur; boyun kıvrımları başa yığılıp sarmal olarak yukarı taşar; yerde geniş iz
static func _carp(v: Dictionary, pos: Vector3, g: Vector3, bz: Basis, e: float) -> void:
	var F := _boya()
	var uzak := O.kamera_uzak(pos)
	var yerde := pos.y - g.y < 4.0
	var taban: Vector3 = g if yerde else pos - Vector3.UP * 1.5
	# çene kapanan baş
	var bk := Node3D.new()
	O.sahne().add_child(bk)
	bk.global_position = pos
	var ileri := -bz.z
	ileri.y = clampf(ileri.y, -0.6, 0.6)
	bk.look_at(pos + ileri.normalized(), Vector3.UP)
	var bg := Node3D.new()
	bg.position = Vector3(0, 0, 0.9 * S)
	bg.scale = Vector3.ONE * S
	bk.add_child(bg)
	var bb := O.mi(v, "bas", F, {"dalga": 0.03, "ton_kay": 0.3})
	bg.add_child(bb)
	var cn := O.mi(v, "cene", F, {"dalga": 0.02, "ton_kay": 0.3})
	cn.position = Vector3(0, -0.12, 0.1)
	cn.rotation.x = -deg_to_rad(18.0)
	bg.add_child(cn)
	var by := []
	for taraf in [1.0, -1.0]:
		var b := O.mi(v, "biyik", F, {"salinim": 0.15, "akis": 4.0})
		b.position = Vector3(0.18 * taraf, 0.0, -1.45)
		b.scale = Vector3(taraf, 1.0, 1.0)
		bg.add_child(b)
		by.append([b, taraf])
	O.surec(bk, 0.9, func(x: float):
		var kap := clampf(x / 0.08, 0.0, 1.0)
		cn.rotation.x = -deg_to_rad(18.0 * (1.0 - kap))
		for q in by:   # bıyıklar yana savrulur
			var b: MeshInstance3D = q[0]
			b.rotation.y = float(q[1]) * deg_to_rad(55.0) * clampf((x - 0.04) / 0.2, 0.0, 1.0)
			b.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.4, 0.0, 1.0))
		bg.position = Vector3(0, 2.2 * clampf((x - 0.2) / 0.7, 0.0, 1.0), 0.9 * S)   # baş sarmalla yukarı taşar
		bb.set_instance_shader_parameter("isi", 1.0 - 0.5 * clampf((x - 0.3) / 0.4, 0.0, 1.0))
		bb.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.45, 0.0, 1.0))
		cn.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.4, 0.0, 1.0)))
	# sarmal: yerden başa yığılıp yukarı taşan kıvrımlar (yükseklik sırasıyla açılır)
	var sk := Node3D.new()
	O.sahne().add_child(sk)
	sk.global_position = taban
	sk.rotation.y = randf() * TAU
	var sm := O.mi(v, "sarmal", _boya("sarmal"), {"dalga": 0.06, "salinim": 0.1, "akis": 3.5, "yuru": 0.0})
	sk.add_child(sm)
	sm.scale = Vector3(0.62, 1.0, 0.62) * 1.6 * e
	var l := O.isik(sk, 9.0, 24.0)
	if l:
		l.position = Vector3(0, 3.0, 0)
	O.surec(sk, 1.6, func(x: float):
		var yu := clampf((x - 0.05) / 0.6, 0.0, 1.0)
		sm.set_instance_shader_parameter("yuru", 1.0 - pow(1.0 - yu, 2.0))
		sm.rotation.y = x * 1.6
		sm.set_instance_shader_parameter("isi", 1.0 - 0.6 * clampf((x - 0.6) / 0.6, 0.0, 1.0))
		sm.set_instance_shader_parameter("sonum", clampf((x - 0.85) / 0.75, 0.0, 1.0))
		if l:
			l.light_energy = 9.0 * (1.0 - clampf((x - 0.3) / 1.2, 0.0, 1.0)))
	var kk := O.kor(70 if uzak < 25.0 else (30 if uzak < 50.0 else 8), 1.6, Vector3.UP, 60.0, 5.0, 15.0, true, true)
	(kk.process_material as ParticleProcessMaterial).gravity = Vector3(0, -5.0, 0)
	O.sahne().add_child(kk)
	kk.global_position = taban + Vector3.UP * 1.5
	kk.get_tree().create_timer(1.6).timeout.connect(kk.queue_free)
	Sfx.play("fire", pos, 0.6, 0.9)
	Sfx.play("wind", pos, 0.5, 0.6)
	if yerde:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
		dc.size = Vector3(9.0 * e, 4.0, 9.0 * e)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = g + Vector3.UP * 0.8
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(randf_range(8.0, 10.0))
		tw.tween_property(dc, "modulate:a", 0.0, 2.0)
		tw.tween_callback(dc.queue_free)
		O.YI.ekle(g, 6.0 * e, O.YI.RUZGAR, 0.9, Vector3.ZERO, 1.3)
		O.YI.ekle(g, 3.5 * e, O.YI.YANIK, 12.0)
