extends Node
## Konoha arenasının glb'sinden gelen çarpışma parçaları: ad, üçgen, kutu; (0.7 rad, r=40) noktasında hangi parça var
func _ready() -> void:
	await get_tree().process_frame
	var n: Node3D = (load("res://assets/world_bl/konoha/konoha_exam_arena.glb") as PackedScene).instantiate()
	add_child(n)
	await get_tree().physics_frame
	await get_tree().physics_frame
	for co in n.find_children("*", "CollisionObject3D", true, false):
		if "tree" in String(co.name) or "tree" in String(co.get_parent().name):
			continue
		for cs in co.find_children("*", "CollisionShape3D", true, false):
			var sh: Shape3D = cs.shape
			var fc: int = (sh as ConcavePolygonShape3D).get_faces().size() / 3 if sh is ConcavePolygonShape3D else -1
			var bb := AABB()
			if fc > 0:
				var f := (sh as ConcavePolygonShape3D).get_faces()
				bb = AABB(f[0], Vector3.ZERO)
				for v in f:
					bb = bb.expand(v)
			print("ACOL ", co.name, " / ", co.get_parent().name, " ", sh.get_class() if sh else "yok", " üçgen ", fc, " kutu ", bb.position.round(), bb.end.round(), " kapalı ", cs.disabled)
	var css := n.find_children("*", "CollisionShape3D", true, false)
	for tur in ["olduğu gibi", "çift yüz"]:
		if tur == "çift yüz":
			for cs in css:
				(cs.shape as ConcavePolygonShape3D).backface_collision = true
			await get_tree().physics_frame
			await get_tree().physics_frame
		for ac in [0.7, 1.6, 4.4]:
			var s := ""
			for r in range(38, 54, 2):
				var q := Vector3(sin(ac) * r, 17.5, -57.0 + cos(ac) * r)
				var h := n.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(q, q - Vector3.UP * 20.0))
				s += " %d:%s" % [r, "-" if h.is_empty() else "%.1f" % h["position"].y]
			print("ACOL ", tur, " ", ac, s)
	var q0 := Vector3(sin(0.7) * 42.0, 17.5, -57.0 + cos(0.7) * 42.0)
	for cs in css:
		var f := (cs.shape as ConcavePolygonShape3D).get_faces()
		for k in range(0, f.size(), 3):
			var hh = Geometry3D.ray_intersects_triangle(cs.global_transform.affine_inverse() * q0, Vector3.DOWN, f[k], f[k + 1], f[k + 2])
			if hh != null:
				print("ACOL üçgen ", cs.get_parent().name, " y ", snappedf(hh.y, 0.1), " yön ", (f[k + 1] - f[k]).cross(f[k + 2] - f[k]).normalized().snapped(Vector3.ONE * 0.1), " katman ", cs.get_parent().collision_layer)
	print("ACOL ayar ", ProjectSettings.get_setting("physics/3d/physics_engine"))
	get_tree().quit()
