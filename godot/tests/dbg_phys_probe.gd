extends Node
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var hm := HeightMapShape3D.new()
	hm.map_width = 11
	hm.map_depth = 11
	var d := PackedFloat32Array()
	d.resize(121)
	d.fill(5.0)
	hm.map_data = d
	cs.shape = hm
	cs.scale = Vector3(2, 1, 2)
	sb.add_child(cs)
	get_tree().current_scene.add_child(sb)
	sb.global_position = Vector3(5000, 0, 5000)
	var sb2 := StaticBody3D.new()
	var c2 := CollisionShape3D.new()
	var bm := BoxMesh.new()
	var cp := ConcavePolygonShape3D.new()
	cp.set_faces(bm.get_faces())
	c2.shape = cp
	sb2.add_child(c2)
	get_tree().current_scene.add_child(sb2)
	c2.global_transform = Transform3D(Basis(), Vector3(5020, 3, 5000))
	var sb3 := StaticBody3D.new()
	var c3 := CollisionShape3D.new()
	var hm3 := HeightMapShape3D.new()
	hm3.map_width = 11
	hm3.map_depth = 11
	hm3.map_data = d
	c3.shape = hm3
	sb3.add_child(c3)
	get_tree().current_scene.add_child(sb3)
	sb3.global_position = Vector3(5040, 0, 5000)
	for i in 30:
		await get_tree().physics_frame
	var ss := get_viewport().get_world_3d().direct_space_state
	for p in [Vector3(5000, 0, 5000), Vector3(5008, 0, 5003), Vector3(5020, 0, 5000), Vector3(5040, 0, 5000)]:
		var r := ss.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, 100, 0), p - Vector3(0, 100, 0)))
		print("PROBE ", p, " -> ", r.get("position"))
	get_tree().quit()
