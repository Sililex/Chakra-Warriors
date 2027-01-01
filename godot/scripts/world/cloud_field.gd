extends Node3D
## Blender bulut modelleri (assets/sky/cloud_*.glb) kamera çevresinde dönen bir alanda: kümülüs (alçak, 600-1100 m),
## sıra bulutu, sirrüs (yüksek 2.200 m). Alan kamerayla birlikte kayar (sarmalanır), bulutlar rüzgârla
## sürüklenir. Gölgelendirici ayarları environment.gd'den her kare (güneş yönü, renkler, kapalılık).
const R := 11000.0
const LIM := 3600.0          # alan yarı genişliği (m)
var cover := 0.55          # 0 açık .. 1 kapalı
var wind := Vector2(6.0, 2.0)
var mat: ShaderMaterial
var mat_ci: ShaderMaterial
var _items: Array = []     # [MeshInstance3D, base Vector2, alt, kind]
var _off := Vector2.ZERO
var _rng := RandomNumberGenerator.new()

const KINDS := {
	"cu_s": {"n": 3, "count": 50, "alt": Vector2(900, 1300), "scale": Vector2(1.8, 2.8)},
	"cu_m": {"n": 3, "count": 34, "alt": Vector2(1000, 1500), "scale": Vector2(1.8, 2.8)},
	"cu_l": {"n": 3, "count": 14, "alt": Vector2(1100, 1600), "scale": Vector2(1.9, 2.8)},
	"cu_w": {"n": 3, "count": 16, "alt": Vector2(1200, 1700), "scale": Vector2(1.8, 2.6)},
	"sc": {"n": 2, "count": 14, "alt": Vector2(800, 1000), "scale": Vector2(2.5, 3.5)},
	"sea": {"n": 2, "count": 40, "alt": Vector2(1300, 1450), "scale": Vector2(4.0, 5.0)},
	"ci": {"n": 2, "count": 8, "alt": Vector2(3200, 3800), "scale": Vector2(3.0, 4.5)},
}


func _ready() -> void:
	_rng.seed = 2026
	mat = ShaderMaterial.new()
	mat.shader = load("res://shaders/cloud_bl.gdshader")
	mat.render_priority = -25   # gökteki en uzak saydam: yakındaki saydamların (yanılsama göğü dahil) hep ardında
	mat.set_shader_parameter("haze_near", 4000.0)
	mat.set_shader_parameter("haze_far", 12000.0)
	mat.set_shader_parameter("soft_edge", 0.4)
	mat_ci = mat.duplicate()
	mat_ci.set_shader_parameter("opacity", 0.35)
	mat_ci.set_shader_parameter("soft_edge", 0.1)
	for k in KINDS:
		var spec: Dictionary = KINDS[k]
		var meshes: Array = []
		for i in int(spec["n"]):
			var ps: PackedScene = load("res://assets/sky/cloud_%s_%d.glb" % [k, i])
			if ps == null:
				continue
			var tmp := ps.instantiate()
			for mi in tmp.find_children("*", "MeshInstance3D", true, false):
				meshes.append((mi as MeshInstance3D).mesh)
			tmp.free()
		if meshes.is_empty():
			continue
		for c in int(spec["count"]):
			var mi := MeshInstance3D.new()
			mi.mesh = meshes[_rng.randi() % meshes.size()]
			mi.material_override = mat_ci if k == "ci" else mat
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.extra_cull_margin = 2000.0
			var sc: float = _rng.randf_range(spec["scale"].x, spec["scale"].y)
			mi.scale = Vector3.ONE * sc
			if k == "ci":
				mi.scale = Vector3(sc, sc * 0.3, sc * 5.0)   # sirrüs: geniş, ince, yumuşak tül
			elif k.begins_with("cu") or k == "sc":
				var st := _rng.randf_range(1.0, 1.5)   # yayvan: yatayda uzat, dikeyde bas
				mi.scale = Vector3(sc * st, sc * _rng.randf_range(0.55, 0.8), sc * _rng.randf_range(0.9, 1.3))
			mi.rotation.y = _rng.randf() * TAU
			add_child(mi)
			var alt: float = _rng.randf_range(spec["alt"].x, spec["alt"].y)
			_items.append([mi, Vector2(_rng.randf_range(-R, R), _rng.randf_range(-R, R)), alt, k, _rng.randf(), mi.scale])


var _dilim := 0
var _son_cp := Vector2.INF
func _process(dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	_off += wind * dt
	var cp := Vector2(cam.global_position.x, cam.global_position.z)
	# bulutlar kilometrelerce ötede: her karede dörtte biri taşınır (0,44 -> 0,11 ms); kurulumda ve ışınlanınca hepsi
	_dilim = (_dilim + 1) % 4
	var hepsi := cp.distance_squared_to(_son_cp) > 400.0
	_son_cp = cp
	for ii in range(0 if hepsi else _dilim, _items.size(), 1 if hepsi else 4):
		var it: Array = _items[ii]
		var mi: MeshInstance3D = it[0]
		var k: String = it[3]
		var sp: float = 0.35 if k == "ci" else 1.0
		var p: Vector2 = it[1] + _off * sp
		# kameraya göre sarmala: her bulut kameranın çevresindeki 2R karede kalır
		var rel := p - cp
		rel.x = fposmod(rel.x + R, 2.0 * R) - R
		rel.y = fposmod(rel.y + R, 2.0 * R) - R
		var d := rel.length()
		# kapalılık: sıra numarası < cover oranı olanlar görünür
		var vis: bool = float(it[4]) < (0.45 + cover * 0.55)
		if k == "sea":
			vis = float(it[4]) < (cover - 0.6) * 2.5   # kapalı hava: gök tavanı
		if k == "ci":
			vis = cover < 0.85
		# çok yakın (başın üstü) ve alan kenarı: görünmez (sarmalama sıçraması görünmesin)
		mi.visible = vis and d < R * 0.97
		# oyuncu kamerası 4 km görür: uzak bulutu kameraya doğru çek + aynı oranda küçült (açısal boy aynı)
		# uzak bulut 3,6 km'ye çekilince 300 m'ye iniyor, dağlara / yere saplanıyordu: ufuktan en az ~9° yukarıda kalır
		var r3 := Vector3(rel.x, maxf(float(it[2]) - cam.global_position.y * 0.4, d * 0.16), rel.y)
		var dl := r3.length()
		var kk := minf(1.0, LIM / maxf(dl, 1.0))
		mi.global_position = cam.global_position + r3 * kk
		mi.scale = (it[5] as Vector3) * kk
		mi.set_instance_shader_parameter("true_dist", dl)


## environment.gd her kare çağırır: güneş yönü + gök rengine göre bulut tonları
## Göğü kaplayan pus (Suna tozu, Ame yağmur örtüsü): bulut pusun ardında kalır; k 0 açık .. 1 pusa karışmış
var _pus := 0.0
func pus(k: float, renk: Color) -> void:
	if k <= 0.0 and _pus <= 0.0:
		return
	_pus = k
	mat.set_shader_parameter("opacity", lerpf(1.0, 0.12, k))
	mat_ci.set_shader_parameter("opacity", lerpf(0.35, 0.0, k))
	for pname in ["lit_col", "mid_col", "shade_col", "rim_col", "haze_col"]:
		var c: Color = (mat.get_shader_parameter(pname) as Color).lerp(renk, k * 0.85)
		mat.set_shader_parameter(pname, c)
		mat_ci.set_shader_parameter(pname, c)


func tint(sun_dir: Vector3, sun_col: Color, horizon: Color, night: float, overcast: float, golden: float) -> void:
	cover = clampf(0.45 + overcast * 0.55, 0.0, 1.0)
	mat.set_shader_parameter("sun_dir", sun_dir)
	var lit := Color(1, 1, 1).lerp(sun_col, 0.35 + golden * 0.4)
	var shade := Color(0.56, 0.64, 0.82).lerp(horizon, 0.25)
	if golden > 0.0:
		shade = shade.lerp(Color(0.62, 0.45, 0.60), golden * 0.6)
	var dim := lerpf(1.0, 0.16, night) * lerpf(1.0, 0.62, overcast)
	var gray := Color(0.62, 0.64, 0.68)
	lit = lit.lerp(gray, overcast * 0.6) * dim
	shade = shade.lerp(gray * 0.7, overcast * 0.6) * dim
	mat.set_shader_parameter("lit_col", lit)
	mat.set_shader_parameter("mid_col", lit.lerp(shade, 0.5))
	mat.set_shader_parameter("shade_col", shade)
	mat.set_shader_parameter("rim_col", Color(1, 0.98, 0.92).lerp(sun_col, 0.5) * dim * 1.1)
	mat.set_shader_parameter("haze_col", horizon)
	for pname in ["sun_dir", "lit_col", "mid_col", "shade_col", "rim_col", "haze_col"]:
		mat_ci.set_shader_parameter(pname, mat.get_shader_parameter(pname))
