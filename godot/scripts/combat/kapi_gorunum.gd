extends Node3D
## Sekiz Kapı'nın görünüşü (oyuncu + düşman aynı). Örgüler Blender'dan (plan/blender/kapi/kapi_enerji.py).
## Kanon: 1-2 aura yok; 3 ten kızarır, gözbebekleri silinir, beden buhar verir; 4 damarlar kabarır; 6 yeşil hat + iki mavi şerit;
## 7 mavi ter buharlaşır; 8 gözeneklerden kan buharı, saç kızarır.
const YOL := "res://assets/fx_bl/kapi/%s.res"
const KEMIK := {3: ["UpperChest", "Hips", "Head", "LeftLowerArm", "RightLowerArm"],
	6: ["UpperChest", "Hips", "Head", "LeftLowerArm", "RightLowerArm", "LeftUpperLeg", "RightUpperLeg", "LeftLowerLeg", "RightLowerLeg"],
	7: ["UpperChest", "Hips", "Head", "LeftLowerArm", "RightLowerArm", "LeftLowerLeg", "RightLowerLeg"],
	8: []}   # 8: örgü yok, hacimli aura (kapi_aura)
## Auranın sardığı kapsüller: kemikten kemiğe, yarıçap
const KAPSUL := [["Hips", "UpperChest", 0.13], ["UpperChest", "Head", 0.12], ["Head", "Head", 0.12], ["LeftUpperArm", "LeftLowerArm", 0.055], ["LeftLowerArm", "LeftHand", 0.05],
	["RightUpperArm", "RightLowerArm", 0.055], ["RightLowerArm", "RightHand", 0.05], ["LeftUpperLeg", "LeftFoot", 0.07], ["RightUpperLeg", "RightFoot", 0.07], ["LeftUpperArm", "RightUpperArm", 0.09]]
const ISIK := {6: Color(0.35, 1.0, 0.45), 7: Color(0.4, 0.7, 1.0), 8: Color(1.0, 0.22, 0.12)}

var c: Node3D
var m = null
var g := 0
var tur := 0
var buhar: ShaderMaterial = null
var damar: ShaderMaterial = null
var aura: MeshInstance3D = null
var st := {"nodes": []}
var isik: OmniLight3D = null
var _guc := 0.0
var _kabar := 0.0
var _yel := Vector3.ZERO
var _son := Vector3.ZERO
var _ara := 0.0
var _bekle := 0.0


static func bul(kim: Node):
	return kim.get_node_or_null("KapiGorunum") if kim != null and is_instance_valid(kim) else null


## Kapı açıldı / değişti: görünüş açık kapıyı kendisi izler, kapılar kapanınca söner
static func kur(kim: Node3D, bekle := 0.0) -> void:
	var k = bul(kim)
	if k == null:
		k = LazyFx.g("KapiGorunum").new()
		k.name = "KapiGorunum"
		k.c = kim
		kim.add_child(k)
	kim.set_meta("kfx_gate_on", true)
	k._ara = 0.0
	k._bekle = bekle   # açılış hareketinin patlama anına kadar yeni kademe görünmez
	k._kabar = 1.0


static func kademe(gg: int) -> int:
	return 0 if gg < 3 else 3 if gg < 6 else gg


static func tarz(gg: int) -> String:
	return "" if gg <= 0 else "style_kapi_" + ("a" if gg <= 3 else "b" if gg <= 6 else "c" if gg == 7 else "d")


func _sok() -> void:
	LazyFx.g("CloakLook").clear(st)
	st = {"nodes": []}
	if is_instance_valid(isik):
		isik.queue_free()
	isik = null
	if is_instance_valid(aura):
		aura.queue_free()
	aura = null
	buhar = null
	damar = null
	_goz(0.0)


func _goz(v: float) -> void:
	if m != null and is_instance_valid(m) and m.get("eye_mat") is ShaderMaterial:
		(m.eye_mat as ShaderMaterial).set_shader_parameter("kapi_ak", v)


func _yap() -> void:
	_sok()
	tur = kademe(g)
	if tur == 0:
		return
	var CL = LazyFx.g("CloakLook")
	buhar = ShaderMaterial.new()
	buhar.shader = load("res://shaders/kapi_buhar.gdshader")
	buhar.set_shader_parameter("tur", tur)
	buhar.render_priority = 2
	for b: String in KEMIK[tur]:
		_tak(CL, "k%d_%s" % [tur, b], b)
	if tur == 6:
		_tak(CL, "k6s_Hips", "Hips")
	if g >= 4 and is_instance_valid(m.body_mesh) and m.body_mesh.mesh is ArrayMesh:
		damar = ShaderMaterial.new()
		damar.shader = load("res://shaders/kapi_damar.gdshader")
		damar.set_shader_parameter("olum", 1.0 if g >= 8 else 0.0)
		var d := MeshInstance3D.new()
		d.mesh = CL._rest_mesh(m.body_mesh.mesh)
		m.skel.add_child(d)
		d.skin = m.body_mesh.skin
		d.skeleton = d.get_path_to(m.skel)
		d.material_override = damar
		d.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		(st["nodes"] as Array).append(d)
	if g >= 8:
		aura = MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3.ONE
		aura.mesh = bm
		var am := ShaderMaterial.new()
		am.shader = load("res://shaders/kapi_aura.gdshader")
		am.render_priority = 3
		aura.material_override = am
		aura.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		aura.top_level = true
		aura.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		if not m.skel.skeleton_updated.is_connected(_aura_son):
			m.skel.skeleton_updated.connect(_aura_son)   # vuruş pozu iskelete sonradan ekleniyor: son pozu izle
		add_child(aura)
		var sm := ShaderMaterial.new()
		sm.shader = load("res://shaders/kapi_sac.gdshader")
		CL._tint_hair(m, st, sm)
	if ISIK.has(tur):
		isik = OmniLight3D.new()
		isik.light_color = ISIK[tur]
		isik.omni_range = 7.0 if tur < 8 else 10.0
		isik.shadow_enabled = false
		isik.position = Vector3(0, 1.0, 0)
		add_child(isik)


func _tak(CL, ad: String, kemik: String) -> void:
	var o: Mesh = load(YOL % ad)
	if o == null or m.skel.find_bone(kemik) < 0:
		return
	var mi: MeshInstance3D = CL._on(m, st["nodes"], kemik, o, Transform3D(Basis.IDENTITY, CL._rest(m, kemik).origin), buhar)
	mi.custom_aabb = AABB(Vector3(-2.5, -2.5, -2.5), Vector3(5, 6, 5))


func _process(dt: float) -> void:
	if c == null or not is_instance_valid(c):
		return
	_ara -= dt
	_bekle -= dt
	if _bekle <= 0.0 and _ara <= 0.0:
		_ara = 0.2
		var yeni: int = LazyFx.g("PathJutsu").gate_level(c)
		if c.has_method("is_dead") and c.is_dead():
			yeni = 0
		var mm = c.get("model")
		if yeni > 0 and mm != null and is_instance_valid(mm) and (yeni != g or mm != m or not is_instance_valid(m.skel)):
			m = mm
			if kademe(yeni) != kademe(g) or yeni >= 4:
				_guc = 0.0
				_kabar = 1.0
			g = yeni
			_yap()
		elif yeni == 0:
			g = 0
		if g >= 3:
			_goz(1.0)
	_guc = move_toward(_guc, 1.0 if g > 0 else 0.0, dt * (2.5 if g > 0 else 1.6))
	_kabar = maxf(move_toward(_kabar, 0.0, dt * 1.6), float(c.get_meta("kfx_gate_pump", 0.0)))   # tekniklerin istediği kabarma
	c.remove_meta("kfx_gate_pump")
	if g == 0 and _guc <= 0.0 and _bekle <= 0.0:
		_sok()
		c.remove_meta("kfx_gate_on")
		queue_free()
		return
	if m == null or not is_instance_valid(m) or not is_instance_valid(m.skel):
		return
	var v: Vector3 = (c.global_position - _son) / maxf(dt, 0.001)
	_son = c.global_position
	_yel = _yel.lerp(v.limit_length(16.0), minf(1.0, dt * 6.0))
	if buhar != null:
		var ileri: Vector3 = m.skel.global_basis.z
		ileri.y = 0.0
		if ileri.length() > 0.05:
			var ol: float = m.skel.global_basis.get_scale().y
			var z := ileri.normalized()
			buhar.set_shader_parameter("yaw", Basis(Vector3.UP.cross(z), Vector3.UP, z).scaled(Vector3.ONE * ol))
		buhar.set_shader_parameter("yel", _yel)
		buhar.set_shader_parameter("guc", _guc * (0.55 + 0.15 * g if tur == 3 else 1.0))
		buhar.set_shader_parameter("kabar", _kabar)
	if aura != null and is_instance_valid(aura):
		_aura_poz()
	if damar != null:
		damar.set_shader_parameter("k", _guc * clampf(0.45 + 0.1 * (g - 4), 0.0, 0.85))
	if isik != null:
		isik.light_energy = _guc * ({6: 0.9, 7: 1.2, 8: 2.2}.get(tur, 0.0)) * (0.85 + 0.15 * sin(Time.get_ticks_msec() * 0.013)) * (1.0 + _kabar)


func _aura_son() -> void:
	if aura != null and is_instance_valid(aura) and m != null and is_instance_valid(m) and is_instance_valid(m.skel):
		_aura_poz()


func _aura_poz() -> void:
	var a: Array[Vector4] = []
	var b: Array[Vector4] = []
	var g3: Transform3D = m.skel.get_global_transform_interpolated()
	var ol: float = g3.basis.get_scale().y
	var kutu := AABB(c.global_position, Vector3.ZERO)
	for q in KAPSUL:
		var i: int = m.skel.find_bone(q[0])
		var j: int = m.skel.find_bone(q[1])
		if i < 0 or j < 0:
			continue
		var p0: Vector3 = g3 * m.skel.get_bone_global_pose(i).origin
		var p1: Vector3 = g3 * m.skel.get_bone_global_pose(j).origin
		if q[0] == q[1]:
			p1 += Vector3.UP * 0.12 * ol
		kutu = kutu.expand(p0).expand(p1)
		a.append(Vector4(p0.x, p0.y, p0.z, float(q[2]) * ol))
		b.append(Vector4(p1.x, p1.y, p1.z, 0.0))
	kutu = kutu.grow(0.75 * ol * (1.0 + 0.5 * _kabar))
	kutu.size.y += 1.0 * ol * (1.0 + 0.5 * _kabar)
	aura.global_transform = Transform3D(Basis.from_scale(kutu.size), kutu.get_center())
	var am: ShaderMaterial = aura.material_override
	am.set_shader_parameter("ka", a)
	am.set_shader_parameter("kb", b)
	am.set_shader_parameter("yel", _yel)
	am.set_shader_parameter("guc", _guc)
	am.set_shader_parameter("kabar", _kabar)
	am.set_shader_parameter("olc", ol)


## Düz vuruş anı: 7-8'de her vuruşun önünden sıkışmış hava fırlar, alt kademelerde yalnız bitirişte (hasarı vuruşun kendisi verir)
static func vur(kim: Node3D, tarz_id: String, i: int) -> void:
	var k = bul(kim)
	if k != null:
		k._kabar = maxf(k._kabar, 0.35)
	var son: bool = i >= preload("res://scripts/combat/tai_styles.gd").son(tarz_id)
	var h: String = tarz_id.right(1)
	if h in ["a", "b"] and not son:
		return
	var mi := MeshInstance3D.new()
	mi.mesh = load(YOL % "basinc")
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/kapi_basinc.gdshader")
	sm.set_shader_parameter("renk", {"d": Vector3(1.0, 0.72, 0.66), "c": Vector3(0.70, 0.88, 1.0)}.get(h, Vector3(0.95, 0.95, 0.92)))
	mi.material_override = sm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	kim.get_tree().current_scene.add_child(mi)
	var yon: Vector3 = kim.face_dir() if kim.has_method("face_dir") else -kim.global_basis.z
	yon.y = 0.0
	yon = yon.normalized()
	var boy: float = {"a": 2.6, "b": 3.0, "c": 6.5 if son else 3.2, "d": 10.0 if son else 4.6}[h]
	var en: float = {"a": 0.9, "b": 1.0, "c": 2.6 if son else 1.25, "d": 3.6 if son else 1.6}[h]
	mi.global_transform = Transform3D(Basis(Vector3.UP.cross(yon) * en, Vector3.UP * en, yon * boy), kim.global_position + Vector3.UP * 1.15 + yon * 0.55)
	var tw := mi.create_tween()
	tw.tween_method(func(t: float): sm.set_shader_parameter("t", t), 0.0, 1.0, 0.42 if son else 0.26)
	tw.tween_callback(mi.queue_free)
