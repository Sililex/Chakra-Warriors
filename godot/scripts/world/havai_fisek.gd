extends Node3D
## Havai fişek (köy şenliği): roket titreyen bir ışıkla yükselir, tepede açılır. Her tür kendi uçuşuyla: küre (krizantem), söğüt
## (altın teller süzülüp sarkar), halka (halka + göbek), çıtır (açılınca çıtırdayan uçlar), arma (köyün işareti gökte çizilir).
## Kıvılcımlar shaders/fisek.gdshader'da uçar. Ses gerçek uzaklıktan gecikir.
const TUR := {
	"kure": {"n": 260, "r": 31.0, "s": 2.5, "g": 2.4, "o": 2.8, "en": 1.25, "iz": 1.6},
	"sogut": {"n": 210, "r": 25.0, "s": 1.9, "g": 5.0, "o": 4.8, "en": 0.95, "iz": 2.6},
	"halka": {"n": 170, "r": 30.0, "s": 2.5, "g": 2.0, "o": 2.8, "en": 1.35, "iz": 1.2},
	"citir": {"n": 280, "r": 27.0, "s": 3.0, "g": 2.8, "o": 3.3, "en": 1.1, "iz": 0.9, "parla": 1.0},
	"arma": {"n": 380, "r": 30.0, "s": 3.2, "g": 0.6, "o": 4.8, "en": 1.5, "iz": 0.05}}
static var _quad: ArrayMesh
var _m: ShaderMaterial
var _t := -1.0
var _o := 3.0
var _isik: OmniLight3D


static func _kare() -> ArrayMesh:
	if _quad == null:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for q in [Vector3(-0.5, 0, 0), Vector3(0.5, 0, 0), Vector3(0.5, 1, 0), Vector3(-0.5, 0, 0), Vector3(0.5, 1, 0), Vector3(-0.5, 1, 0)]:
			st.add_vertex(q)
		_quad = st.commit()
	return _quad


## yer: roketin çıktığı zemin; tepe: açıldığı yükseklik (m); vid: arma türünde köy
static func at(ust: Node, yer: Vector3, tepe: float, tur: String, renk: Color, renk2: Color, vid := "") -> void:
	var f: Node3D = load("res://scripts/world/havai_fisek.gd").new()
	f.top_level = true
	ust.add_child(f)
	f.global_position = yer
	f._ucur(tepe, tur, renk, renk2, vid)


static func _uzak(p: Vector3) -> float:
	var c := Game.get_viewport().get_camera_3d()
	return c.global_position.distance_to(p) if c != null else 60.0


## Uzaktaki sesi duyulur tutar: kameraya doğru 40 m'ye çekilmiş yerden, sesin yol süresi kadar gecikerek çalar
func _ses(ad: String, p: Vector3, perde: float, guc: float) -> void:
	var uz := _uzak(p)
	get_tree().create_timer(uz / 340.0, false).timeout.connect(func():
		var c := Game.get_viewport().get_camera_3d()
		if c != null:
			Sfx.play(ad, c.global_position + (p - c.global_position).limit_length(40.0), perde, guc * clampf(110.0 / maxf(uz, 60.0), 0.25, 1.0)))


func _ucur(tepe: float, tur: String, renk: Color, renk2: Color, vid: String) -> void:
	var a := global_position
	var b := a + Vector3(randf_range(-4, 4), tepe, randf_range(-4, 4))
	var roket := MeshInstance3D.new()
	var q := SphereMesh.new()
	q.radius = 0.22
	q.height = 0.44
	q.radial_segments = 8
	q.rings = 4
	roket.mesh = q
	var rm := StandardMaterial3D.new()
	rm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	rm.albedo_color = Color(1.0, 0.86, 0.6)
	rm.emission_enabled = true
	rm.emission = Color(1.0, 0.7, 0.35)
	rm.emission_energy_multiplier = 2.0
	roket.material_override = rm
	add_child(roket)
	_ses("fisek_ucus", a, randf_range(0.9, 1.12), 0.7)
	var iz := _bulut(26, func(_i): return [Vector3(randf_range(-0.09, 0.09), -randf_range(0.1, 0.4), randf_range(-0.09, 0.09)), Color(1.0, 0.72, 0.36), Color(randf_range(0.4, 1.0), randf_range(0.6, 1.0), randf(), 0.8)])
	var im: ShaderMaterial = iz.material_override
	im.set_shader_parameter("yaricap", 9.0)
	im.set_shader_parameter("omur", 0.5)
	im.set_shader_parameter("en", 0.5)
	var t := 0.0
	var sure := 1.35
	while t < sure:
		await get_tree().process_frame
		t += get_process_delta_time()
		var k := minf(1.0, t / sure)
		roket.global_position = a.lerp(b, 1.0 - (1.0 - k) * (1.0 - k)) + Vector3(sin(t * 21.0), 0, cos(t * 17.0)) * 0.12
		im.set_shader_parameter("merkez", roket.global_position)
		iz.global_position = roket.global_position
		im.set_shader_parameter("t", fmod(t, 0.5))
	roket.queue_free()
	iz.queue_free()
	_ac(b, tur, renk, renk2, vid)


func _bulut(n: int, tarif: Callable) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = _kare()
	mm.instance_count = n
	for i in n:
		var d: Array = tarif.call(i)
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, d[0]))
		mm.set_instance_color(i, d[1])
		mm.set_instance_custom_data(i, d[2])
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.top_level = true
	mi.custom_aabb = AABB(Vector3.ONE * -45.0, Vector3.ONE * 90.0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/fisek.gdshader")
	mi.material_override = m
	add_child(mi)
	return mi


func _ac(p: Vector3, tur: String, renk: Color, renk2: Color, vid: String) -> void:
	var T: Dictionary = TUR[tur]
	var n := int(T["n"])
	var nok: Array = _arma_nokta(vid, n) if tur == "arma" else []
	if tur == "arma" and nok.is_empty():
		tur = "kure"
		T = TUR[tur]
		n = int(T["n"])
	n = nok.size() if tur == "arma" else n
	var c := Game.get_viewport().get_camera_3d()
	var bak: Vector3 = (c.global_position - p).normalized() if c != null else Vector3.BACK
	bak.y = 0.0
	bak = bak.normalized()
	var sag := Vector3.UP.cross(bak).normalized()
	var egim := Basis(Vector3(randf() - 0.5, 0.0, randf() - 0.5).normalized(), randf_range(0.3, 1.1))
	var iz := float(T["iz"])
	var mi := _bulut(n, func(i: int):
		var y := 1.0 - 2.0 * (i + 0.5) / n
		var a := i * 2.39996
		var d := Vector3(cos(a) * sqrt(1.0 - y * y), y, sin(a) * sqrt(1.0 - y * y))
		var r := renk if randf() < 0.8 else renk.lightened(0.3)
		var hz := randf_range(0.92, 1.05)
		match tur:
			"kure":
				if i % 3 == 0:   # iç kat: ikinci renk
					hz *= 0.52
					r = renk2
			"halka":
				if i % 5 == 0:
					hz *= 0.3
					r = renk2
				else:
					d = egim * Vector3(cos(a), 0, sin(a))
			"arma":
				d = sag * (nok[i] as Vector2).x + Vector3.UP * (nok[i] as Vector2).y
				hz = 1.0
				r = renk if randf() < 0.85 else renk2
		return [d, r, Color(hz, randf_range(0.78, 1.0), randf(), clampf(iz * randf_range(0.7, 1.0) / 2.6, 0.0, 1.0))])
	mi.global_position = p
	_m = mi.material_override
	for k in [["merkez", p], ["yaricap", T["r"]], ["surtunme", T["s"]], ["agirlik", T["g"]], ["omur", T["o"]], ["en", T["en"]], ["parla", T.get("parla", 0.0)], ["t", 0.0]]:
		_m.set_shader_parameter(k[0], k[1])
	_o = float(T["o"])
	_t = 0.0
	_ozek(p, renk)
	_isik = OmniLight3D.new()   # köyün damlarına ve zemine vuran ışık
	_isik.top_level = true
	_isik.shadow_enabled = false
	_isik.light_color = renk.lerp(Color.WHITE, 0.35)
	_isik.omni_range = 130.0
	_isik.omni_attenuation = 0.7
	add_child(_isik)
	_isik.global_position = p
	_ses("fisek_pat", p, randf_range(0.88, 1.12), 1.0)
	if tur == "citir":
		get_tree().create_timer(0.8, false).timeout.connect(_ses.bind("fisek_cit", p, randf_range(0.9, 1.1), 0.8))


## Açılma anının parlaması: kameraya dönük yumuşak ışık, üçte bir saniyede söner
func _ozek(p: Vector3, renk: Color) -> void:
	if _ozek_doku == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.12, 0.42, 1.0])
		g.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.62), Color(1, 1, 1, 0.13), Color(1, 1, 1, 0)])
		_ozek_doku = GradientTexture2D.new()
		_ozek_doku.gradient = g
		_ozek_doku.fill = GradientTexture2D.FILL_RADIAL
		_ozek_doku.fill_from = Vector2(0.5, 0.5)
		_ozek_doku.fill_to = Vector2(1.0, 0.5)
		_ozek_doku.width = 128
		_ozek_doku.height = 128
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.disable_fog = true
	m.albedo_texture = _ozek_doku
	m.albedo_color = renk.lerp(Color.WHITE, 0.4)
	var q := QuadMesh.new()
	q.size = Vector2(30, 30)
	var mi := MeshInstance3D.new()
	mi.mesh = q
	mi.material_override = m
	mi.top_level = true
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	mi.global_position = p
	var tw := mi.create_tween()
	tw.tween_property(m, "albedo_color", Color(renk.r * 0.6, renk.g * 0.6, renk.b * 0.6, 0.0), 0.42).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tw.tween_callback(mi.queue_free)


static var _ozek_doku: GradientTexture2D


func _process(dt: float) -> void:
	if _t < 0.0:
		return
	_t += dt
	_m.set_shader_parameter("t", _t)
	_isik.light_energy = 2.4 * exp(-_t * 2.2)
	if _t > _o + 0.1:
		queue_free()


## Köy işaretinin noktaları (birim, ortası 0): resmin dolu piksellerinden eşit aralıklı örnek
static var _arma := {}
static func _arma_nokta(vid: String, en_cok: int) -> Array:
	if _arma.has(vid):
		return _arma[vid]
	var out := []
	var tx: Texture2D = CharacterModel.symbol_texture(vid)
	if tx != null:
		var im := tx.get_image()
		if im.is_compressed():
			im.decompress()
		var w := im.get_width()
		var h := im.get_height()
		var dolu := []
		var ad := maxi(1, int(maxi(w, h) / 64.0))
		for y in range(0, h, ad):
			for x in range(0, w, ad):
				if im.get_pixel(x, y).a > 0.5:
					dolu.append(Vector2(x - w * 0.5, h * 0.5 - y) / (maxi(w, h) * 0.5))
		var a0 := Vector2(9, 9)   # işaret resmin içinde küçük duruyorsa bütün alana yayılır
		var a1 := -a0
		for q in dolu:
			a0 = a0.min(q)
			a1 = a1.max(q)
		var bl := maxf(0.01, maxf(a1.x - a0.x, a1.y - a0.y) * 0.5)
		for i in dolu.size():
			dolu[i] = ((dolu[i] as Vector2) - (a0 + a1) * 0.5) / bl
		var adim := maxf(1.0, float(dolu.size()) / en_cok)
		var k := 0.0
		while k < dolu.size():
			out.append(dolu[int(k)])
			k += adim
	_arma[vid] = out
	return out
