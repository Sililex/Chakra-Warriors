extends RefCounted
## Ormanda ışık huzmeleri: yerleri plandan gelir (parsel.py: tacın gerçekten açık kaldığı noktalar), yönü ve gücü o anki güneşten.

static var _mat: ShaderMaterial


static func kur(kok: Node3D, l: Array) -> void:
	if l.is_empty():
		return
	if _mat == null:
		_mat = ShaderMaterial.new()
		_mat.shader = load("res://shaders/isik_huzmesi.gdshader")
		_mat.render_priority = 2
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	q.material = _mat
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = q
	mm.instance_count = l.size()
	var o := Vector3(float(l[0][0]), float(l[0][1]), float(l[0][2]))
	var ab := AABB(Vector3.ZERO, Vector3.ONE)
	for i in l.size():
		var p := Vector3(float(l[i][0]), float(l[i][1]) - 0.3, float(l[i][2])) - o
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, p))
		ab = ab.expand(p)
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.custom_aabb = ab.grow(30.0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	kok.add_child(mi)
	mi.global_position = o


static func guncelle(env: Node) -> void:
	if _mat == null or env == null or env.sun == null:
		return
	var g: Vector3 = env.sun.global_transform.basis.z
	var tod: float = env.time_of_day
	var gun := smoothstep(0.24, 0.31, tod) * (1.0 - smoothstep(0.7, 0.76, tod))
	var egik := 1.0 - smoothstep(0.55, 0.98, g.y) * 0.45   # güneş alçakken huzme belirgin
	var kapali: float = env.overcast if "overcast" in env else 0.0
	_mat.set_shader_parameter("gunes", g)
	_mat.set_shader_parameter("guc", 0.34 * gun * egik * (1.0 - clampf(kapali, 0.0, 1.0)))
	_mat.set_shader_parameter("renk", Color(1.0, 0.78, 0.5).lerp(Color(1.0, 0.94, 0.7), smoothstep(0.25, 0.8, g.y)))
