extends Node3D
## Açılış ısıtması (shader_warm): çağırma bulutu, yer mürekkebi ve parşömen gölgelendiricileri gerçek ağlarıyla bir kez çizilir
const K = preload("res://scripts/combat/fx/kuchi_fx.gd")


func _init() -> void:
	var s: Node = (K.al("bulut/kutle") as PackedScene).instantiate()
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = true
	m.mesh = s.find_children("*", "MeshInstance3D", true, false)[0].mesh
	s.free()
	m.instance_count = 1
	m.set_instance_transform(0, Transform3D.IDENTITY)
	var b := MultiMeshInstance3D.new()
	b.multimesh = m
	b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	b.material_override = _mal("bulut/bulut.gdshader")
	b.material_override.set_shader_parameter("taban", -1e5)
	add_child(b)
	var ar := []
	ar.resize(Mesh.ARRAY_MAX)                          # KuchiFX.muhur ile aynı köşe biçimi
	ar[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(-1, 0, -1), Vector3(1, 0, -1), Vector3(1, 0, 1)])
	ar[Mesh.ARRAY_NORMAL] = PackedVector3Array([Vector3.UP, Vector3.UP, Vector3.UP])
	ar[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1)])
	ar[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2])
	var a := ArrayMesh.new()
	a.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
	var y := MeshInstance3D.new()
	y.mesh = a
	y.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	y.material_override = _mal(K.MUR)
	y.material_override.set_shader_parameter("grow", 1.0)
	add_child(y)
	var p: Node3D = (K.al("parsomen/kisa") as PackedScene).instantiate()
	for mi in p.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			mi.set_surface_override_material(i, _mal(K.PARS))
	add_child(p)


func _mal(sh: String) -> ShaderMaterial:
	var sm := ShaderMaterial.new()
	sm.shader = K.al(sh)
	return sm
