extends SceneTree
## Sallanan parça hesabı (saç / kumaş) alt-tab'daki uzun ve düzensiz adımlarda geçersiz sayı üretiyor mu; bozulursa kendini toparlıyor mu
func _saglam(sk: Skeleton3D) -> bool:
	for b in sk.get_bone_count():
		var t := sk.get_bone_global_pose(b)
		if not t.is_finite() or t.origin.length() > 50.0: return false
	return true

func _init() -> void:
	await process_frame
	var D = load("res://scripts/actors/dangle.gd")
	var bm := BoxMesh.new()
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, bm.get_mesh_arrays())
	var pts := PackedVector3Array([Vector3(0, 0, 0), Vector3(0, -0.1, 0), Vector3(0, -0.2, 0), Vector3(0, -0.3, 0)])
	for tur in ["yerel", "dis"]:
		var root := Node3D.new(); get_root().add_child(root)
		var d
		if tur == "yerel":
			d = D.make(D.build(am, [{"pts": pts, "stiff": 0.3, "damp": 0.82, "grav": 0.4}], func(_i, v, _s): return [[0, clampf(0.5 - v.y, 0, 3)]]))
			root.add_child(d)
		else:
			var sk := Skeleton3D.new(); root.add_child(sk)
			sk.add_bone("Hips")
			for k in 4:
				sk.add_bone("k%d" % k); sk.set_bone_rest(k + 1, Transform3D(Basis.IDENTITY, pts[k]))
			d = D.make_ext(sk, 0, [{"pts": pts, "b0": 1, "stiff": 0.3, "damp": 0.82, "grav": 0.4}])
			root.add_child(d)
		await process_frame
		for sen in [["60 kare", 0.0167], ["10 kare", 0.1], ["1 sn", 1.0], ["60 sn", 60.0], ["sıfır", 0.0], ["eksi", -0.01]]:
			var bozuk := -1
			for i in 400:
				root.position += Vector3(sin(i * 0.7), 0, cos(i * 0.3)) * minf(absf(float(sen[1])), 1.0) * 5.0
				root.rotation.y = i * 0.9
				d.step(float(sen[1]) if i % 3 != 1 else 0.0167, [[root.position + Vector3(0, -0.2, 0.02), 0.12, false]])
				if bozuk < 0 and not _saglam(d.skel): bozuk = i
			print("SAL %s %s: %s" % [tur, sen[0], "sağlam" if bozuk < 0 else "BOZULDU adım %d" % bozuk])
		var gt: Transform3D = root.transform   # geçersiz çarpışma küresi, sonra doğrudan bozulmuş zincir
		d.step(0.0167, [[Vector3(NAN, 0, 0), 0.1, false]])
		if d.ext_root >= 0: d._p[0][2] = Vector3(NAN, 0, 0)
		else: d.kick(Vector3(NAN, 0, 0))
		for i in 30: d.step(0.0167, [])
		print("SAL %s bozulmuş zincirden sonra: %s" % [tur, "toparladı" if _saglam(d.skel) else "KALICI BOZUK"])
		var X = D.wind   # bir karelik geçersiz girdi: sonra düzeliyor mu
		D.wind = Vector3(NAN, 0, 0)
		d.step(0.0167, [])
		D.wind = X
		for i in 30: d.step(0.0167, [])
		print("SAL %s bir karelik geçersiz girdiden 30 kare sonra: %s" % [tur, "toparladı" if _saglam(d.skel) else "KALICI BOZUK"])
	quit()
