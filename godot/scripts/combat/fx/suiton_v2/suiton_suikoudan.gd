extends RefCounted
## Suiton: Suikōdan v2 (Suiton rehberi kart 001): tek avcı — kama burun, yüksek sırt yüzgeci, kesintisiz omurga.
## Oynanış eskisiyle birebir (suiton_g1.suikoudan): mermi Jutsu._hand'dan, hız 15 × nişan, yarıçap 1.2, ömür 3.0, hedef takibi 5.0,
## hasar 34 × (çarpan × element bonusu), itme 14, kaldırma 5, ağır, duraklama 0.07. Çarpmada ek hasar yok.
## Görsel: plan/blender/suiton/v2/suiton_suikoudan.py → data/fx_suiton_suikoudan.bin. Kuyruk yatay S çizer (gölgelendiricide, 60+ kare/sn);
## dönüşte gövde gerçek yolun içine bükülür (kuyruk virajı kesmez), dümen suyu dünyada kalan köpük hilalleri (merminin gerçek son konumları).
## Temas: çene kapanır, iki solungaçtan yana su boşalır, kuyruk katlanır, burundan çözülür; temas tacı çarpma normalinde; yerde kısa ıslak leke.

const ID := "suiton_suikoudan"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const MENTESE := Vector3(0.0, -0.20, -0.98)
const SOLUNGAC := Vector3(0.42, -0.02, -0.42)

static var _govde_mat := {}

## kendi gölgelendirici eki: baş sabit, kuyruk yatay S (faz kuyruğa yürür) + viraj bükümü + temas katlanması (Blender önizlemesindekiyle aynı)
const EK_UNI := """
uniform float z0 = -0.75;
instance uniform float yuz = 0.0;
instance uniform float yuz_g = 0.0;
instance uniform float bukum = 0.0;
instance uniform float katla = 0.0;
"""
const EK_VTX := """
	float s_ = max(VERTEX.z - z0, 0.0);
	float w_ = s_ / 2.8;
	VERTEX.x += yuz_g * w_ * w_ * sin(yuz - s_ * 2.0) + bukum * s_ * s_ + katla * w_ * w_ * w_ * 1.2;
	VERTEX.y += katla * w_ * w_ * 0.5;
"""


static func _yuzen(aile) -> ShaderMaterial:
	if not _govde_mat.has(aile):
		var taban := O.su(aile)
		var sh := Shader.new()
		var kod: String = O.SU_SH.replace("varying vec4 vc;", "varying vec4 vc;\n" + EK_UNI)
		kod = kod.replace("\tVERTEX += NORMAL * n * dalga * (0.3 + vc.r);", "\tVERTEX += NORMAL * n * dalga * (0.3 + vc.r);\n" + EK_VTX)
		sh.code = Game.sh(kod)
		var m := ShaderMaterial.new()
		m.shader = sh
		for k in O.UNI:
			m.set_shader_parameter(k, taban.get_shader_parameter(k))
		_govde_mat[aile] = m
	return _govde_mat[aile]


## Köpekbalığı: gövde (yüzen gölgelendirici), alt çene (menteşede), koyu ağız içi + gözler
static func _balik(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	var g := O.mi(v, "govde", _yuzen("D"), {"dalga": 0.035, "akis": 2.2, "kopuk": 1.0, "yuz_g": 0.22})
	g.name = "govde"
	kok.add_child(g)
	var cp := Node3D.new()
	cp.name = "cene"
	cp.position = MENTESE
	cp.rotation.x = deg_to_rad(-26.0)
	cp.add_child(O.mi(v, "cene", O.su("D"), {"dalga": 0.015, "akis": 1.5}))
	kok.add_child(cp)
	var ko := O.mi(v, "koyu", O.su(["081A2C", "0F2E4A", "1B5878"]), {"dalga": 0.0, "kopuk": 0.0})
	ko.name = "koyu"
	kok.add_child(ko)
	return kok


static func _sonum(n: Node, x: float) -> void:
	for ch in n.get_children():
		if ch is MeshInstance3D:
			ch.set_instance_shader_parameter("sonum", x)
		_sonum(ch, x)


## Mühürden sonra (son 0.4 sn): iki avucun önünde su omurgası burundan kuyruğa kurulur (aynı modelin küçüğü), atışta kaybolur
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var bas := maxf(0.0, rt - 0.4)
	var tut := {"c": weakref(c)}   # yapan ölebilir / silinebilir: sonra çalışan işlevler düğümü doğrudan yakalamaz
	pj.after(bas, func():
		var c0: Node3D = (tut["c"] as WeakRef).get_ref()
		if c0 == null or not pj.live(c0):
			return
		var pv := Node3D.new()
		O.sahne().add_child(pv)
		var b := _balik(v)
		b.position = Vector3(0, 0, 1.75)   # burun pivotta: uzama burundan kuyruğa
		pv.add_child(b)
		Sfx.play("water", c0.global_position, 1.4, 0.35)
		var sure := rt - bas
		O.surec(pv, sure, func(x: float):
			var cc: Node3D = (tut["c"] as WeakRef).get_ref()
			if cc == null:
				pv.visible = false
				return
			var u := clampf(x / maxf(sure, 0.05), 0.0, 1.0)
			var el: Vector3 = (pj.hand_pos(cc, true) + pj.hand_pos(cc, false)) * 0.5
			var ileri: Vector3 = cc.face_dir()
			pv.global_position = el + ileri * 0.35
			pv.look_at(pv.global_position + ileri, Vector3.UP)
			var e := 0.12 + 0.2 * u
			pv.scale = Vector3(e, e, e * maxf(0.05, u))
			b.get_node("govde").set_instance_shader_parameter("yuz", x * 9.0)
			_sonum(b, 0.35 * (1.0 - u))))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var m = Jutsu._mult(c) * Jutsu._elem_bonus(c, "suiton")
	# --- oynanış (eski kayıttan birebir)
	var pr = Projectile.new()
	pr.shooter = c
	pr.vel = Jutsu._aim(c, t) * 15.0
	pr.radius = 1.2
	pr.life = 3.0
	pr.homing = t
	pr.homing_turn = 5.0
	pr.info = {"dmg": 34.0 * m, "element": "suiton", "knock": 14.0, "launch": 5.0, "kind": "heavy", "hitstop": 0.07}
	var vs := sqrt(maxf(1.0, float(pr.yog)))   # görsel, yoğrulan chakrayla büyüyen vuruş yarıçapıyla aynı oranda
	var sk: Node3D = _balik(v) if not v.is_empty() else Node3D.new()
	sk.scale = Vector3.ONE * vs
	pr.add_child(sk)
	var uzak := O.kamera_uzak(c.global_position)
	if uzak < 40.0:   # kuyruktan kopan damlalar geride kalır (dünyada)
		var dm := O.damla(18 if uzak < 15.0 else 8, 0.25 * vs, Vector3(0, 0.4, 1), 35.0, 0.6, 2.2, ["C3F4FA", "258BAA"], false)
		dm.position = Vector3(0, 0.1, 1.4 * vs)
		pr.add_child(dm)
	Sfx.play("whoosh", c.global_position, 0.6, 0.7)
	var ck := {"t": 0.0, "faz": 0.0, "buk": 0.0, "yon": Vector3.ZERO, "iz": 0.0, "yer": 0.0}
	pr.on_tick = func(p, dt: float) -> void:
		ck["t"] += dt
		var tt: float = ck["t"]
		var g: MeshInstance3D = sk.get_node_or_null("govde")
		if g == null:
			return
		var hz: float = p.vel.length()
		ck["faz"] += dt * (7.0 + hz * 0.15)
		# viraj: yatay yön değişimi → gövde gerçek yolun içine bükülür (kuyruk dış yaydan dolaşmaz)
		var f := Vector3(p.vel.x, 0, p.vel.z).normalized()
		var w := 0.0
		if ck["yon"] != Vector3.ZERO and dt > 0.0:
			w = (ck["yon"] as Vector3).signed_angle_to(f, Vector3.UP) / dt
		ck["yon"] = f
		ck["buk"] = lerpf(ck["buk"], clampf(-0.5 * w / maxf(hz, 1.0), -0.12, 0.12), minf(1.0, dt * 10.0))
		g.set_instance_shader_parameter("yuz", ck["faz"])
		g.set_instance_shader_parameter("bukum", ck["buk"])
		# dönüşün dış göğüs yüzgecinden köpük sıyrılır (dış yüzgeç kenarında köpük artar)
		g.set_instance_shader_parameter("kopuk", 1.0 + minf(absf(w) * 0.25, 0.8))
		var cp: Node3D = sk.get_node_or_null("cene")
		if cp:
			cp.rotation.x = deg_to_rad(-26.0 + 5.0 * sin(tt * 7.0))
		sk.position.y = sin(tt * 3.0) * 0.1
		# dümen suyu: kuyrukta dünyada kalan köpük hilali (gerçek son konumlar)
		ck["iz"] += dt
		var uz := O.kamera_uzak(p.global_position)
		if ck["iz"] > (0.06 if uz < 15.0 else 0.12) and uz < 45.0 and not v.is_empty():
			ck["iz"] = 0.0
			var iz := O.mi(v, "iz", O.su("D"), {"dalga": 0.03, "akis": -2.5, "kopuk": 1.0})
			O.sahne().add_child(iz)
			iz.global_transform = Transform3D(p.global_basis.orthonormalized().scaled(Vector3.ONE * vs * randf_range(0.85, 1.1)), p.global_position + p.global_basis.z * 1.5 * vs)
			var y0: Vector3 = iz.global_position
			O.surec(iz, 0.42, func(x: float):
				iz.global_position = y0 + Vector3.DOWN * x * 0.8
				iz.set_instance_shader_parameter("sonum", clampf(x / 0.42, 0.0, 1.0)))
		# yere yakın: çimen yolun dışına yatar; suyun üstünde halka (çevre sistemleri)
		ck["yer"] += dt
		if ck["yer"] > 0.08:
			ck["yer"] = 0.0
			var pos: Vector3 = p.global_position
			var wl := WaterWaves.surface_at(pos, 2.0)
			if not is_nan(wl):
				WaterWaves.react(Vector3(pos.x, wl, pos.z), 0.7, "water")
			elif pos.y - Game.terrain_height(pos.x, pos.z) < 1.8:
				O.YI.ekle(Vector3(pos.x, Game.terrain_height(pos.x, pos.z), pos.z), 1.2, O.YI.RUZGAR, 0.6, -p.global_basis.z, 0.7)
	pr.on_hit = func(pos: Vector3, _tg: Node3D) -> void:
		var b: Basis = pr.global_basis.orthonormalized() if is_instance_valid(pr) else Basis()
		_temas(v, sk, pos, b, vs)
		Sfx.play("water", pos)
		Sfx.play("water", pos, 0.55, 0.8)   # derin yarma + çene vurgusu
	O.sahne().add_child(pr)
	pr.global_position = Jutsu._hand(c)


## Temas: +0-0.06 çene kapanır, burun ezilir; +0.04-0.16 kuyruk katlanır, solungaçlardan yana su; burundan çözülür;
## taç çarpma normalinde açılır, +0.22'den çözülür; yerde ıslak leke
static func _temas(v: Dictionary, sk: Node3D, pos: Vector3, b: Basis, vs: float) -> void:
	if v.is_empty():
		return
	var sc := O.sahne()
	var ileri := -b.z
	if is_instance_valid(sk) and sk.is_inside_tree():
		var gt := sk.global_transform
		sk.get_parent().remove_child(sk)
		sc.add_child(sk)
		sk.global_transform = gt
		var g: MeshInstance3D = sk.get_node_or_null("govde")
		var cp: Node3D = sk.get_node_or_null("cene")
		var jets: Array = []
		for s in [1.0, -1.0]:
			var j := O.mi(v, "solungac", O.su("D"), {"dalga": 0.03, "akis": 3.5})
			j.position = Vector3(SOLUNGAC.x * s, SOLUNGAC.y, SOLUNGAC.z)
			j.scale = Vector3(s, 1, 1) * 0.05
			sk.add_child(j)
			jets.append(j)
		var p0 := sk.global_position
		O.surec(sk, 0.62, func(x: float):
			var u := clampf(x / 0.06, 0.0, 1.0)
			if cp:
				cp.rotation.x = deg_to_rad(-26.0 * (1.0 - u))
			if g:
				g.set_instance_shader_parameter("yuz_g", 0.22 * (1.0 - u))
				g.set_instance_shader_parameter("katla", 0.6 * clampf((x - 0.04) / 0.12, 0.0, 1.0))
			sk.global_position = p0 - ileri * 0.35 * vs * u
			_sonum(sk, clampf((x - 0.05) / 0.42, 0.0, 1.0))
			var js := clampf((x + 0.01) / 0.08, 0.05, 1.0)
			for j in jets:
				j.scale = Vector3(signf(j.scale.x), 1, 1) * js
				j.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.3, 0.0, 1.0)))
	# taç: yerde yukarı, havada çarpma normalinde (öne doğru ters)
	var yer := Game.jutsu_floor_at(pos)
	var yerde := pos.y - yer.y < 1.5
	var n := Vector3.UP if yerde else -ileri
	var tc := O.mi(v, "tac", O.su("D"), {"dalga": 0.04, "akis": 2.0, "kopuk": 1.1})
	sc.add_child(tc)
	var yan := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
	var tb := Basis(yan, n, yan.cross(n))
	var tp := (Vector3(pos.x, yer.y, pos.z) if yerde else pos - ileri * 0.3)
	O.surec(tc, 0.72, func(x: float):
		var s := (0.25 + 0.95 * pow(clampf(x / 0.16, 0.0, 1.0), 0.6)) * 1.3 * vs
		tc.global_transform = Transform3D(tb.scaled(Vector3(s, s * (1.0 - 0.25 * clampf((x - 0.22) / 0.5, 0.0, 1.0)), s)), tp)
		tc.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.48, 0.0, 1.0)))
	var uzak := O.kamera_uzak(pos)
	if uzak < 45.0:
		var dm := O.damla(26 if uzak < 15.0 else 10, 0.5 * vs, n + ileri * 0.3, 60.0, 3.0, 8.0)
		sc.add_child(dm)
		dm.global_position = pos
		dm.emitting = true
		dm.get_tree().create_timer(1.4).timeout.connect(dm.queue_free)
	if pos.y - yer.y < 3.0:
		O.YI.ekle(yer, 3.0 * vs, O.YI.SU, 6.0, ileri, 0.8)
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("islak")
		dc.size = Vector3(4.2, 2.0, 4.2) * vs
		dc.cull_mask = 0xFFFFF
		sc.add_child(dc)
		dc.global_position = yer + Vector3.UP * 0.4
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(4.0)
		tw.tween_property(dc, "modulate:a", 0.0, 2.0)
		tw.tween_callback(dc.queue_free)
	var wl := WaterWaves.surface_at(pos, 2.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(pos.x, wl, pos.z), 2.2, "water")
