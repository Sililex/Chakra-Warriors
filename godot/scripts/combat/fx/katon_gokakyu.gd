class_name KatonGokakyu
extends RefCounted
## Katon: Gōkakyū no Jutsu görünüşü (yalnız bu tekniğin). Alev gövdeleri Blender'dan kare kare gelir
## (plan/blender/katon/gokakyu.py → assets/fx_bl/katon/gokakyu_*.glb, birim = topun yarıçapı, ileri = -Z);
## köşedeki hız iki kare arasını 60 FPS'te akıtır, shaders/katon/gokakyu.gdshader boyar.
## Sıra: ağızdan ince kama → kabarıp dolan top → kuyruklu uçuş → dört yana kıvrılan patlama → yerde kalan küçük alevler.

const YOL := "res://assets/fx_bl/katon/gokakyu_%s.glb"
const KARE := {"top": 16, "nefes": 18, "patlama": 34, "kalan": 12}
const KATMAN := {"top": 10, "nefes": 5, "patlama": 9, "kalan": 4}   # üst üste alev katmanı sayısı
const SURE := {"top": 1.0, "nefes": 0.75, "patlama": 1.55, "kalan": 0.8}
static var _kareler := {}
static var _mat := {}
static var _hale_mat: ShaderMaterial
static var _kor_mesh: Mesh


static func kareler(ad: String) -> Array:
	if _kareler.has(ad):
		return _kareler[ad]
	var l: Array = []
	var ps: PackedScene = load(YOL % ad)
	var n := ps.instantiate()
	var ms := n.find_children("*", "MeshInstance3D", true, false)
	ms.sort_custom(func(a, b): return String(a.name) < String(b.name))
	for m in ms:
		l.append((m as MeshInstance3D).mesh)
	n.free()
	_kareler[ad] = l
	return l


static func boya(ad: String) -> ShaderMaterial:
	if _mat.has(ad):
		return _mat[ad]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/katon/gokakyu.gdshader")
	m.set_shader_parameter("dil_boy", {"top": 0.28, "nefes": 0.20, "patlama": 0.24, "kalan": 0.18}[ad])
	m.set_shader_parameter("akis", ["top", "nefes", "patlama", "kalan"].find(ad))
	# değerler oyunun AgX eğrisinin tersinden: ekranda krem / altın sarısı / turuncu / kızıl / koyu kor çıkar
	m.set_shader_parameter("c_beyaz", Vector3(4.1, 3.1, 0.35))
	m.set_shader_parameter("c_sari", Vector3(1.9, 0.86, 0.01))
	m.set_shader_parameter("c_turuncu", Vector3(1.32, 0.30, 0.006))
	m.set_shader_parameter("c_kizil", Vector3(0.85, 0.105, 0.012))
	m.set_shader_parameter("c_kor", Vector3(0.30, 0.034, 0.018))
	_mat[ad] = m
	return m


## Kare dizisi oynatıcı
class Dizi extends Node3D:
	var ad := ""
	var mi := MeshInstance3D.new()
	var hale: MeshInstance3D
	var kabuk: Array = []     # gövdenin üstündeki alev katmanları (aynı kare, farklı uzaklık)
	var kl: Array = []
	var zaman: Array = []     # karelerin anları (sn)
	var sure := 1.0
	var dongu := true
	var t := 0.0
	var hiz := 1.0
	var olcek := 1.0
	var kip := ""
	var omur := -1.0          # kalan alev: bu kadar yanar, sonra söner

	func _ver(ad_: String, v: float) -> void:
		mi.set_instance_shader_parameter(ad_, v)
		for k in kabuk:
			k.set_instance_shader_parameter(ad_, v)

	func _process(dt: float) -> void:
		ilerle(dt)

	func ilerle(dt: float) -> void:
		t += dt
		var u := t * hiz
		if dongu:
			u = fmod(u, sure)
		elif u >= sure:
			queue_free()
			return
		var i := 0
		if dongu:
			i = mini(int(u / sure * kl.size()), kl.size() - 1)
		else:
			while i + 1 < zaman.size() and float(zaman[i + 1]) <= u:
				i += 1
		if i >= kl.size():
			mi.visible = false
		else:
			if mi.mesh != kl[i]:
				mi.mesh = kl[i]
				for k in kabuk:
					k.mesh = kl[i]
			_ver("ara", maxf(0.0, u - float(zaman[i])))
		match kip:
			"top":
				# ağızdan şişer: hızlı dolar, hafif taşar, oturur; arkası ağza yakın kalır
				var b := clampf(t / 0.30, 0.0, 1.0)
				var s := 1.0 - pow(1.0 - b, 2.6) + 0.10 * sin(b * PI) * b
				s = lerpf(0.10, 1.0, s)
				mi.scale = Vector3.ONE * olcek * s
				mi.position = Vector3(0, 0, (1.0 - s) * olcek * 0.85)
				_ver("isi", 0.25 * (1.0 - b) + 0.03 * sin(t * 21.0))
				if hale:
					hale.position = mi.position
					hale.scale = Vector3.ONE * olcek * 4.6 * s
					hale.set_instance_shader_parameter("guc", 0.30 + 0.03 * sin(t * 27.0))
			"patlama":
				var b := u / sure
				_ver("isi", 0.06 * (1.0 - smoothstep(0.0, 0.10, b)) - 0.18 * smoothstep(0.45, 0.95, b))
				_ver("yirt", smoothstep(0.78, 1.0, b))
				if hale:
					hale.scale = Vector3.ONE * olcek * lerpf(4.0, 8.0, 1.0 - pow(1.0 - minf(1.0, b * 4.0), 3.0))
					hale.set_instance_shader_parameter("guc", 0.55 * pow(1.0 - b, 2.2))
			"nefes":
				_ver("isi", 0.12)
			"kalan":
				var a := clampf(t / 0.18, 0.0, 1.0)
				var z := 1.0 - clampf((t - omur) / 0.5, 0.0, 1.0)
				if z <= 0.0:
					queue_free()
					return
				mi.scale = Vector3(olcek * (0.5 + 0.5 * a), olcek * a * z, olcek * (0.5 + 0.5 * a)) * (0.4 + 0.6 * z)
				_ver("isi", -0.35 * (1.0 - z))


static func _dizi(ad: String, R: float, dongu: bool) -> Dizi:
	var d := Dizi.new()
	d.name = "Gokakyu_" + ad
	d.ad = ad
	d.kip = ad
	d.kl = kareler(ad)
	d.sure = SURE[ad]
	d.dongu = dongu
	d.olcek = R
	for i in d.kl.size() + (0 if dongu else 1):
		match ad:
			"patlama":
				d.zaman.append(pow(i / 33.0, 1.25) * d.sure * 0.97 + (0.012 if i > 0 else 0.0))
			"nefes":
				d.zaman.append((i + 0.6) * d.sure / KARE[ad] if i > 0 else 0.0)
			_:
				d.zaman.append(i * d.sure / KARE[ad])
	d.mi.material_override = boya(ad)
	d.mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	d.mi.custom_aabb = AABB(Vector3(-4, -4, -5), Vector3(8, 9, 10))
	d.mi.scale = Vector3.ONE * R
	d.add_child(d.mi)
	for k in KATMAN[ad]:
		var m := MeshInstance3D.new()
		m.material_override = d.mi.material_override
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.custom_aabb = d.mi.custom_aabb
		m.set_instance_shader_parameter("katman", (k + 1.0) / KATMAN[ad])
		d.mi.add_child(m)
		d.kabuk.append(m)
	d._ver("tohum", randf())
	return d


static func _hale(d: Dizi) -> void:
	if _hale_mat == null:
		_hale_mat = ShaderMaterial.new()
		_hale_mat.shader = load("res://shaders/katon/gokakyu_hale.gdshader")
		_hale_mat.render_priority = -1
	var q := MeshInstance3D.new()
	q.mesh = QuadMesh.new()
	q.material_override = _hale_mat
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	d.add_child(q)
	d.hale = q


static func top_kur(R: float) -> Dizi:
	var d := _dizi("top", R, true)
	_hale(d)
	d.add_child(_kor(70, 0.75, Vector3(0, 0, 1), 60.0, 1.0, 5.0, R * 0.8, 0.28 * R / 3.0, false, 1.5))
	d.ilerle(0.0)
	return d


static func nefes_kur(R: float) -> Dizi:
	var d := _dizi("nefes", R, false)
	d.add_child(_kor(36, 0.5, Vector3(0, 0, -1), 16.0, 6.0, 15.0, 0.12, 0.16 * R / 3.0, true, 0.0))
	d.ilerle(0.0)
	return d


static func patlama_kur(R: float) -> Dizi:
	var d := _dizi("patlama", R, false)
	_hale(d)
	d.add_child(_kor(130, 1.35, Vector3.UP, 85.0, 7.0, 22.0, R * 0.7, 0.34 * R / 3.0, true, -9.0))
	d.ilerle(0.0)
	return d


## Yerde kalan küçük alev (s = genişlik yarıçapı, m)
static func kalan_kur(s: float, sn: float) -> Dizi:
	var d := _dizi("kalan", s, true)
	d.omur = sn
	d.t = 0.0
	d.hiz = randf_range(0.85, 1.15)
	d.rotation.y = randf() * TAU
	d.ilerle(0.0)
	return d


## Kıvılcım: Blender'daki kıvrık kor pulu, kendi uçuşu
static func _kor(n: int, omur: float, yon: Vector3, ac: float, v0: float, v1: float, ya: float, boy: float, bir: bool, gy: float) -> GPUParticles3D:
	if _kor_mesh == null:
		_kor_mesh = kareler("kor")[0]
	var p := GPUParticles3D.new()
	p.amount = n
	p.lifetime = omur
	p.one_shot = bir
	p.explosiveness = 0.92 if bir else 0.0
	p.local_coords = false
	p.draw_pass_1 = _kor_mesh
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/katon/gokakyu_kor.gdshader")
	p.material_override = m
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.visibility_aabb = AABB(Vector3.ONE * -16, Vector3.ONE * 32)
	p.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Y_TO_VELOCITY
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = ya
	pm.direction = yon
	pm.spread = ac
	pm.initial_velocity_min = v0
	pm.initial_velocity_max = v1
	pm.gravity = Vector3(0, gy, 0)
	pm.damping_min = 2.0
	pm.damping_max = 6.0
	pm.turbulence_enabled = true
	pm.turbulence_noise_strength = 2.5
	pm.turbulence_noise_scale = 3.0
	pm.turbulence_influence_min = 0.05
	pm.turbulence_influence_max = 0.16
	pm.scale_min = boy * 0.45
	pm.scale_max = boy * 1.5
	var c := Curve.new()
	c.add_point(Vector2(0, 0.6)); c.add_point(Vector2(0.15, 1.0)); c.add_point(Vector2(1, 0.0))
	var ct := CurveTexture.new(); ct.curve = c
	pm.scale_curve = ct
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1)); g.set_color(1, Color(1, 1, 1, 0))
	var gt := GradientTexture1D.new(); gt.gradient = g
	pm.color_ramp = gt
	p.process_material = pm
	p.emitting = true
	return p


## Yerde kalan kavruk iz + sönen kor çatlakları (s = yarıçap, m)
static func yanik_kur(s: float, sn: float, kor := 1.0) -> Decal:
	var d := Decal.new()
	d.texture_albedo = load("res://assets/fx_bl/katon/gokakyu_yanik.png")
	d.texture_emission = load("res://assets/fx_bl/katon/gokakyu_yanik_kor.png")
	d.size = Vector3(s * 2.0, 3.0, s * 2.0)
	d.upper_fade = 0.6
	d.lower_fade = 0.6
	d.rotation.y = randf() * TAU
	d.emission_energy = 5.0 * kor
	d.distance_fade_enabled = true
	d.distance_fade_begin = 70.0
	d.distance_fade_length = 20.0
	d.tree_entered.connect(func():
		var tw := d.create_tween()
		tw.tween_property(d, "emission_energy", 0.0, sn * 0.45)
		tw.tween_interval(sn * 0.25)
		tw.tween_property(d, "modulate:a", 0.0, sn * 0.3)
		tw.tween_callback(d.queue_free), CONNECT_ONE_SHOT)
	return d


## Alevin çevreye vuran, titreyen ışığı; sönme süresi verilirse kendini siler
class Isik extends OmniLight3D:
	var t := 0.0
	var guc := 3.0
	var sonme := -1.0

	func _process(dt: float) -> void:
		t += dt
		var k := 1.0 + 0.16 * sin(t * 31.0) + 0.10 * sin(t * 53.0 + 1.3)
		if sonme > 0.0:
			k *= pow(maxf(0.0, 1.0 - t / sonme), 1.6)
			if t >= sonme:
				queue_free()
				return
		light_energy = guc * k


static func isik_kur(guc: float, menzil: float, sonme := -1.0) -> Isik:
	var l := Isik.new()
	l.light_color = Color(1.0, 0.50, 0.16)
	l.guc = guc
	l.light_energy = guc
	l.omni_range = menzil
	l.sonme = sonme
	return l
