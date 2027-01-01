extends Node3D
## Bütün planlı köylerin kapılı binaları: kapı ekseninde (x=0) yürüme yüksekliği + ön duvarın z'si; Kage + ev önden fotoğraf
var main: Node
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var KP = load("res://scripts/world/koy_plan_bl.gd")
	var top := Vector3(0, 5000, 0)
	var cam := Camera3D.new(); add_child(cam); cam.fov = 55; cam.current = true; cam.far = 400
	var gun := DirectionalLight3D.new(); gun.rotation_degrees = Vector3(-40, 25, 0); add_child(gun)
	get_tree().get_root().size = Vector2i(900, 600)
	var gor := {}
	var yal := OS.get_environment("YAL")
	for v in KP.AYAR.keys():
		if yal != "" and v != yal: continue
		var b = KP.new().kur(v)
		var l := {"kage": b.kage_ad}
		for k in b.ODA: l[k] = b.ODA[k]
		for oda in l:
			var nm: String = l[oda]
			if gor.has(v + nm) or (yal != "" and oda != "kage"): continue
			gor[v + nm] = true
			var d: Dictionary = b._model(nm)
			if d["y"] == null: print("KO ", v, " ", oda, " ", nm, " MODEL YOK"); continue
			var kok := Node3D.new(); add_child(kok); kok.position = top
			var mi := MeshInstance3D.new(); mi.mesh = d["y"]; kok.add_child(mi)
			var bd := StaticBody3D.new(); kok.add_child(bd)
			var cs := CollisionShape3D.new(); cs.shape = (d["y"] as Mesh).create_trimesh_shape(); (cs.shape as ConcavePolygonShape3D).backface_collision = true; bd.add_child(cs)
			await get_tree().physics_frame
			await get_tree().physics_frame
			var sp := get_world_3d().direct_space_state
			var bb: AABB = (d["y"] as Mesh).get_aabb()
			# duvar: 1.3 m yüksekten başla, dışarıdan içeri yürü, zemin yükseldikçe yüksel
			var yer := 0.0
			var pr := []
			var duvar := INF
			var z := bb.end.z + 3.0
			while z > bb.position.z:
				var h := sp.intersect_ray(PhysicsRayQueryParameters3D.create(top + Vector3(0, yer + 1.0, z), top + Vector3(0, yer - 6.0, z)))
				var y: float = h["position"].y - top.y if not h.is_empty() else 0.0
				y = maxf(y, 0.0)
				var on := sp.intersect_ray(PhysicsRayQueryParameters3D.create(top + Vector3(0, y + 1.3, z), top + Vector3(0, y + 1.3, z - 0.3)))
				if not on.is_empty(): duvar = on["position"].z - top.z; yer = y; break
				if absf(y - yer) > 0.15: pr.append("%.1f:%.1f" % [z, y])
				yer = y
				z -= 0.25
			print("KO %-8s %-12s %-20s FP on %s aabb on z %.1f | duvar z %.1f zemin y %.1f | %s" % [v, oda, nm, str(b.O2["FP"].get(nm, [])[3]) if b.O2["FP"].has(nm) else "-", bb.end.z, duvar, yer, " ".join(pr.slice(-8))])
			if yal != "":
				var L := []
				var zz := bb.end.z
				while zz > -34.0:
					var h2 := sp.intersect_ray(PhysicsRayQueryParameters3D.create(top + Vector3(0, 60, zz), top + Vector3(0, -1, zz)))
					var h3 := sp.intersect_ray(PhysicsRayQueryParameters3D.create(top + Vector3(0, yer + 8.0 if false else 12.0, zz), top + Vector3(0, -1, zz)))
					L.append("%.0f:%.1f/%.1f" % [zz, h2["position"].y - top.y if not h2.is_empty() else -1.0, h3["position"].y - top.y if not h3.is_empty() else -1.0])
					zz -= 1.0
				print("KO profil ", " ".join(L))
				cam.global_position = top + Vector3(16, 16, 20); cam.look_at(top + Vector3(0, 6, -8))
				await get_tree().process_frame
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("../_tmp/ko_%s_yakin.png" % v)
			if oda in ["kage", "home_player"]:
				var g := clampf(maxf(bb.size.x, 10.0) * 0.75, 12.0, 34.0)
				cam.global_position = top + Vector3(g * 0.35, yer + 7.0, (duvar if duvar < 900 else bb.end.z) + g)
				cam.look_at(top + Vector3(0, yer + 3.0, duvar if duvar < 900 else 0.0))
				await get_tree().process_frame
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png("../_tmp/ko_%s_%s.png" % [v, oda])
			kok.free()
	print("KO BITTI")
	get_tree().quit()
