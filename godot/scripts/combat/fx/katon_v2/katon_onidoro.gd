extends RefCounted
## Katon: Onidōrō v2 (Katon rehberi kart 65; kaynak refs/demon_lantern/firephantom2.png, Blood Prison): çevrede süzülen ateş fenerleri
## önce kaş sırtı ve çekik gözlerle, sonra sivri çene ve dişlerle oni yüzüne döner; dörderli üç sürü hâlinde güdümlü saldırır.
## Temasta çene aşağı açılır, yüz dik alev sütununa döner, maske üstten yırtılır.
## Oynanış eskisiyle birebir (katon_fx_oni.gd): 12 fener, 3 dalga, süzülme 1.35 sn, meşguliyet süzülme + 0.3, menzil 40, hız 17,
## yarıçap 0.65, ömür 4, güdüm 3.2, mermi hasarı 6.5 × çarpan, çarpma alanı 2.6 m / 0.35, yanan zemin 1.6 m 4 sn, sarsıntı 0.18.
## Görsel: plan/blender/katon/v2/katon_onidoro.py → data/fx_katon_onidoro.bin. Süzülme ve eğilme her karede (60+ FPS).

const ID := "katon_onidoro"
const BOYA := {
	"yuz": [Vector3(0.17, 0.008, 0.03), Vector3(1.25, 0.13, 0.018), Vector3(2.5, 0.85, 0.04), Vector3(4.8, 3.5, 0.9), {"sik": Vector2(1, 2.4), "kontrast": 1.7, "yirt": 0.4, "kontur": 0.15}],
	"ic": [Vector3(0.45, 0.035, 0.02), Vector3(2, 0.42, 0.02), Vector3(3.2, 1.6, 0.08), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.8, 2.8), "kontrast": 1.0, "yirt": 0.15, "kontur": 0.06}],
	"sutun": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.8, 5.5), "kontrast": 1.9, "yirt": 0.62, "delik": 0.08, "kontur": 0.14}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const N := 12
const WAVES := 3
const HOVER := 1.35
const SPEED := 17.0
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık; kendi 60 kare/sn klibi (yapan.py anahtarları aynen)
const PANIM := {"base": "breath", "bl": "k_katon_onidoro", "pre": 0.7, "post": 0.45, "kendi": true}


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, HOVER + 0.3)
	var m: float = Jutsu._mult(c) * Jutsu._elem_bonus(c, "katon")
	var tt = pj.tg(c, t, 40.0)
	Sfx.play("fire", c.global_position, 0.8, 0.8)
	Sfx.play("wind", c.global_position, 0.5, 0.35)   # asılıyken kısık uğultu
	var uzak := O.kamera_uzak(c.global_position)
	# 1) doğuş: kullanıcının çevresinde süzülen alev başları (farklı boy ve uzaklık; omuz dışına dağılır)
	var lans: Array = []
	var base: Vector3 = c.global_position
	for i in N:
		var a := TAU * float(i) / float(N) + randf_range(-0.2, 0.2)
		var r := randf_range(2.0, 3.6)
		var hgt := randf_range(0.8, 3.4)
		var off := Vector3(cos(a) * r, hgt, sin(a) * r)
		var ln := _fener(v, uzak)
		O.sahne().add_child(ln)
		ln.global_position = base + off * 0.4 + Vector3.UP * 0.4
		ln.scale = Vector3.ONE * 0.15
		var tw := ln.create_tween().set_parallel()
		tw.tween_property(ln, "scale", Vector3.ONE * randf_range(0.85, 1.15), 0.55 + i * 0.03).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_property(ln, "global_position", base + off, 0.7).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		lans.append({"n": ln, "off": off, "a": a, "r": r, "bob": randf() * TAU, "w": i / (N / WAVES)})
	# süzülme (her kare): çevresinde yavaşça döner, inip kalkar; 0.35 sn'den sonra yüz belirir (önce kaş + göz, sonra çene + diş);
	# yüzler hedefe döner; her sürü kalkıştan hemen önce öne eğilir
	var surec := Node.new()
	O.sahne().add_child(surec)
	var son := [0.0]
	var cw = O.zb(c)   # gecikmeli geri çağrılar silinen düğümü (atan, hedef) doğrudan yakalamasın
	var ttw = O.zb(tt)
	var tw_ = O.zb(t)
	O.surec(surec, HOVER + (WAVES - 1) * 0.42 + 0.05, func(x: float):
		var c2 = cw.get_ref()
		var tt2 = ttw.get_ref()
		var dt: float = x - son[0]
		son[0] = x
		var ctr: Vector3 = c2.global_position if pj.live(c2) else base
		var tk := minf(x, HOVER)
		for L in lans:
			if not is_instance_valid(L["n"]):
				continue
			var ln = L["n"]
			if not is_instance_valid(ln) or ln.get_parent() is Projectile:
				continue
			if x <= HOVER:
				var a2: float = float(L["a"]) + tk * 0.55
				var bob: float = sin(tk * 2.4 + float(L["bob"])) * 0.25
				if tk > 0.7:
					var k := 1.0 - pow(0.65, dt / 0.05)   # eski 0.05 sn adımlı 0.35 yaklaşmanın kare başı karşılığı
					ln.global_position = ln.global_position.lerp(ctr + Vector3(cos(a2) * float(L["r"]), float(L["off"].y) + bob, sin(a2) * float(L["r"])), k)
				var yn := Vector3.FORWARD
				if tt2 != null and is_instance_valid(tt2):
					yn = tt2.global_position - ln.global_position
				elif is_instance_valid(c2):
					yn = ctr + c2.face_dir() * 20.0 - ln.global_position
				yn.y *= 0.3
				if yn.length() > 0.5:
					ln.look_at(ln.global_position + yn, Vector3.UP)
			var fc := clampf((tk - 0.35) / 0.5, 0.0, 1.0)
			var kalk: float = HOVER + float(L["w"]) * 0.42
			var egil := clampf(1.0 - (kalk - x) / 0.18, 0.0, 1.0)
			_yuz(ln, fc, egil))
	# 2) sürüler: dörderli üç dalga hedefe; her fener güdümlü mermi, çarptığında büyük alev
	for w in WAVES:
		pj.after(HOVER + w * 0.42, func():
			var c2 = cw.get_ref()
			var tt2 = ttw.get_ref()
			var t2 = tw_.get_ref()
			if not pj.live(c2):
				for L in lans:
					if is_instance_valid(L["n"]):
						(L["n"] as Node3D).queue_free()
				return
			var aim_t = tt2 if (tt2 != null and is_instance_valid(tt2) and not tt2.is_dead()) else pj.tg(c2, t2, 40.0)
			Sfx.play("fire", c2.global_position, 1.1 + w * 0.1, 0.6)
			Sfx.play("whoosh", c2.global_position, 0.9 + w * 0.12, 0.5)
			for j in N / WAVES:
				var idx := w * (N / WAVES) + j
				if idx >= lans.size():
					break
				var L: Dictionary = lans[idx]
				if not is_instance_valid(L["n"]):
					continue
				var ln = L["n"]
				if not is_instance_valid(ln):
					continue
				_launch(pj, c2, aim_t, ln, m, w, v))


## Fener: alev başı + taç + (gizli) maske; "g" alt düğümü eğilme / temas için
static func _fener(v: Dictionary, uzak: float) -> Node3D:
	var root := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	root.add_child(g)
	var F := _boya("yuz")
	g.add_child(O.mi(v, "top", F, {"dalga": 0.05, "salinim": 0.06, "akis": 2.2, "kivir": 0.08}))
	if uzak < 40.0:
		g.add_child(O.mi(v, "tac", F, {"dalga": 0.03, "salinim": 0.1, "akis": 2.8, "kivir": 0.1}))
	if uzak < 15.0:
		var ic := O.mi(v, "ic", _boya("ic"), {"dalga": 0.02, "salinim": 0.0, "ton_kay": 0.1})
		ic.name = "ic"
		g.add_child(ic)
	for ad in ["yuz_ust", "yuz_alt", "goz"]:
		var y := O.mi(v, ad, F, {"dalga": 0.012, "salinim": 0.02, "akis": 1.6, "sonum": 1.0})
		y.name = ad
		g.add_child(y)
	return root


## fc 0..1 yüz belirmesi (ilk yarı kaş + göz, ikinci yarı çene + diş); egil 0..1 kalkış öncesi öne eğilme
static func _yuz(ln: Node3D, fc: float, egil: float) -> void:
	var g: Node3D = ln.get_node_or_null("g")
	if g == null:
		return
	var u := clampf(fc * 2.0, 0.0, 1.0)
	var a := clampf(fc * 2.0 - 1.0, 0.0, 1.0)
	for ad in ["yuz_ust", "goz"]:
		var n: GeometryInstance3D = g.get_node_or_null(ad)
		if n:
			n.set_instance_shader_parameter("sonum", 1.0 - u)
	var al: GeometryInstance3D = g.get_node_or_null("yuz_alt")
	if al:
		al.set_instance_shader_parameter("sonum", 1.0 - a)
	g.scale = Vector3.ONE * (0.8 + 0.2 * fc)
	g.rotation.x = -deg_to_rad(10.0 * fc + 24.0 * egil)   # hedefe dönerken alçalır, kalkıştan önce öne eğilir
	g.position.z = -0.15 * egil


## Fener mermiye döner: önce kısa bir sıçrayış (dağılır), sonra hedefe kıvrılır; arkasında iki kısa alev dili + köz
static func _launch(pj, c: Node3D, tgt, ln: Node3D, m: float, wave: int, v: Dictionary) -> void:
	var from: Vector3 = ln.global_position
	var to: Vector3 = tgt.global_position + Vector3.UP * 1.0 if tgt != null and is_instance_valid(tgt) else from + c.face_dir() * 30.0
	var dirv: Vector3 = (to - from).normalized()
	var side := dirv.cross(Vector3.UP).normalized() * randf_range(-1.0, 1.0)
	var pr := Projectile.new()
	pr.shooter = c
	pr.vel = (dirv + side * 0.6 + Vector3.UP * randf_range(0.2, 0.6)).normalized() * SPEED
	pr.radius = 0.65
	pr.life = 4.0
	pr.homing = tgt if tgt != null and is_instance_valid(tgt) else null
	pr.homing_turn = 3.2
	pr.info = {"dmg": 6.5 * m, "element": "katon", "knock": 2.5, "kind": "light", "hitstop": 0.02, "burn": 2.0, "jutsu": "katon_onidoro"}
	pj.get_tree().current_scene.add_child(pr)
	pr.global_position = from
	ln.get_parent().remove_child(ln)
	pr.add_child(ln)
	ln.position = Vector3.ZERO
	_yuz(ln, 1.0, 0.0)
	var g: Node3D = ln.get_node_or_null("g")
	var uzak := O.kamera_uzak(from)
	if g and uzak < 30.0:
		var iz := O.mi(v, "iz", _boya("sutun"), {"dalga": 0.04, "salinim": 0.2, "akis": 3.6})
		g.add_child(iz)
		var kr := O.kor(8 if uzak < 15.0 else 3, 0.3, Vector3(0, 0.4, 1), 40.0, 0.5, 2.0)
		kr.position = Vector3(0, 0.2, 0.6)
		ln.add_child(kr)
	var yas := [0.0]
	var cw = O.zb(c)   # mermi uçarken atan ölebilir: doğrudan yakalanmaz
	pr.on_tick = func(p: Projectile, dt: float) -> void:
		yas[0] += dt
		if p.vel.length() > 0.1 and absf(p.vel.normalized().y) < 0.98:
			ln.look_at(ln.global_position + p.vel, Vector3.UP)
		if g:   # kalkış eğilmesi ilk 0.2 sn'de düzelir
			g.rotation.x = -deg_to_rad(10.0 + 24.0 * clampf(1.0 - yas[0] / 0.2, 0.0, 1.0))
	pr.on_hit = func(pos: Vector3, hedef: Node3D) -> void:
		var c2 = cw.get_ref()
		var ileri: Vector3 = pr.vel.normalized() if pr.vel.length() > 0.1 else -pr.global_basis.z
		_burst(pj, c2, pos, m, v, ileri, hedef != null)


## Çarpma: kanon "her ateş topu çarptığı anda büyük bir alev": ağız açılır → dik alev sütunu, maske üstten yırtılır; yakındakileri yakar
static func _burst(pj, c: Node3D, pos: Vector3, m: float, v: Dictionary, ileri: Vector3, vurdu: bool) -> void:
	var g: Vector3 = Game.jutsu_floor_at(pos)
	var near_ground: bool = pos.y - g.y < 2.6
	var base := g if near_ground else pos
	_sutun(v, pos, base, near_ground and vurdu, ileri)   # boşa düşen mermide yanığı mermi sistemi bırakır (su buharlaşması dahil)
	if near_ground:
		GroundFX.add(g + Vector3.UP * 0.12, "burning", 1.6, 4.0)
	if pj.live(c):
		pj.hit(c, base + Vector3.UP * 1.0, 2.6, pj.inf(c, "katon_onidoro", 0.35, {"knock": 4.0, "launch": 2.5, "kind": "light", "burn": 1.5}))
	Dangle.blast(pos, 30.0, 4.0)
	pj.shake(0.18)
	Sfx.play("boom", pos, randf_range(0.9, 1.15), 0.55)


static func _sutun(v: Dictionary, pos: Vector3, base: Vector3, yerde: bool, ileri: Vector3) -> void:
	var F := _boya("yuz")
	var uzak := O.kamera_uzak(pos)
	# yüz: çene aşağı açılır (0.08 sn), maske üstten yırtılarak erir, parçalar yukarı kalkar
	var yz := Node3D.new()
	O.sahne().add_child(yz)
	var y0 := pos - ileri * 0.3
	yz.global_position = y0
	var bak := Vector3(ileri.x, 0.0, ileri.z)
	if bak.length() > 0.1:
		yz.look_at(yz.global_position + bak, Vector3.UP)
	var ust := O.mi(v, "yuz_ust", F, {"dalga": 0.02, "salinim": 0.05})
	var gz := O.mi(v, "goz", _boya("ic"), {"ton_kay": 0.3})
	var alt := O.mi(v, "yuz_alt", F, {"dalga": 0.02, "salinim": 0.05})
	var ic := O.mi(v, "ic", _boya("ic"), {"ton_kay": 0.35})
	var cene := Node3D.new()
	cene.position = Vector3(0, -0.3, 0.1)
	yz.add_child(ic)
	yz.add_child(ust)
	yz.add_child(gz)
	yz.add_child(cene)
	cene.add_child(alt)
	alt.position = Vector3(0, 0.3, -0.1)
	O.surec(yz, 0.45, func(x: float):
		var ac := clampf(x / 0.08, 0.0, 1.0)
		cene.rotation.x = deg_to_rad(55.0 * ac)   # çene aşağı
		ic.scale = Vector3.ONE * (1.0 + 0.5 * ac)
		ic.set_instance_shader_parameter("ton_kay", 0.35 + 0.3 * ac)
		var yirt := clampf((x - 0.06) / 0.3, 0.0, 1.0)
		ust.set_instance_shader_parameter("sonum", yirt)   # köşe R = yükseklik: üstten başlar
		gz.set_instance_shader_parameter("sonum", clampf(yirt * 1.6, 0.0, 1.0))
		alt.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.28, 0.0, 1.0))
		ic.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.3, 0.0, 1.0))
		yz.global_position = y0 + Vector3.UP * (0.6 * x))
	if uzak < 25.0:
		for k in 3:
			var pc := O.mi(v, "parca", F, {"salinim": 0.04})
			O.sahne().add_child(pc)
			var p0 := pos + Vector3(randf_range(-0.3, 0.3), 0.35 + randf() * 0.2, randf_range(-0.3, 0.3))
			var hz := Vector3(randf_range(-1.5, 1.5), randf_range(3.0, 5.0), randf_range(-1.5, 1.5))
			pc.global_position = p0
			pc.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
			O.surec(pc, 0.5, func(x: float):
				pc.global_position = p0 + hz * x + Vector3.UP * (-3.0 * x * x)
				pc.rotate_x(0.15)
				pc.set_instance_shader_parameter("isi", 1.0 - x * 1.6)
				pc.set_instance_shader_parameter("sonum", x / 0.5))
	# sütun: ağızdan (yerdeyse yerden) dik yükselir, tepesi dillere ayrılır, kıvrılıp söner
	var st := O.mi(v, "sutun", _boya("sutun"), {"dalga": 0.06, "salinim": 0.12, "akis": 3.4})
	O.sahne().add_child(st)
	st.global_position = base
	st.rotation.y = randf() * TAU
	var s := randf_range(0.9, 1.1)
	st.scale = Vector3(1, 0.05, 1) * s
	var l := O.isik(st, 6.0, 12.0)
	if l:
		l.position = Vector3(0, 1.5, 0)
	O.surec(st, 1.0, func(x: float):
		var buyu := 1.0 - pow(1.0 - clampf(x / 0.14, 0.0, 1.0), 3.0)
		var son := clampf((x - 0.4) / 0.6, 0.0, 1.0)
		st.scale = Vector3(1.0 + 0.25 * son, maxf(0.05, buyu) * (1.0 + 0.15 * son), 1.0 + 0.25 * son) * s
		st.set_instance_shader_parameter("ton_kay", 0.35 * (1.0 - clampf(x / 0.2, 0.0, 1.0)))
		st.set_instance_shader_parameter("isi", 1.0 - 0.7 * son)
		st.set_instance_shader_parameter("kivir", 0.3 * son)
		st.set_instance_shader_parameter("sonum", son * son)
		if l:
			l.light_energy = 6.0 * (1.0 - clampf(x / 0.7, 0.0, 1.0)))
	var kk := O.kor(18 if uzak < 15.0 else (8 if uzak < 40.0 else 2), 0.4, Vector3.UP, 30.0, 3.0, 9.0, true, true)
	O.sahne().add_child(kk)
	kk.global_position = base + Vector3.UP * 0.8
	kk.get_tree().create_timer(1.0).timeout.connect(kk.queue_free)
	if uzak < 20.0:
		var isi := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(2.0, 3.5)
		isi.mesh = q
		isi.material_override = O.isi_mat()
		isi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		O.sahne().add_child(isi)
		isi.global_position = base + Vector3.UP * 2.0
		O.surec(isi, 0.6, func(x: float):
			isi.set_instance_shader_parameter("guc", 1.2 * (1.0 - x / 0.6)))
	if yerde:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
		dc.size = Vector3(4.6, 2.0, 4.6)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = base + Vector3.UP * 0.4
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(randf_range(6.0, 8.0))
		tw.tween_property(dc, "modulate:a", 0.0, 2.0)
		tw.tween_callback(dc.queue_free)
