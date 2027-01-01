extends Node
## Araç: oyuncu kıyafeti şablonu (yalnız iskelet + bizim örnek kıyafet; beden modeli YOK) -> data/kiyafet_sablon_{m,f}.bin
var main: Node
func _ready() -> void:
	await get_tree().create_timer(6.0).timeout
	var S = load("res://scripts/actors/set_el.gd")
	for g in [["m", "ss_hai_zukin"], ["f", "ss_aiiro_kunoichi"]]:
		var cm = load("res://scripts/actors/character_model.gd").new()
		add_child(cm)
		cm.setup({"gender": g[0], "set_id": g[1]})
		await get_tree().create_timer(1.5).timeout
		var sk: Skin = cm.body_mesh.skin
		var es: Skeleton3D = cm.skel
		var ad := {}
		var fark := 0.0
		for i in sk.get_bind_count():
			var b := es.find_bone(sk.get_bind_name(i)) if String(sk.get_bind_name(i)) != "" else sk.get_bind_bone(i)
			ad[b] = i
			fark = maxf(fark, (es.get_bone_global_rest(b) * sk.get_bind_pose(i)).origin.length())
		var kok := Node3D.new()
		kok.name = "Outfit"
		add_child(kok)
		var ys := Skeleton3D.new()
		ys.name = "Armature"
		kok.add_child(ys)
		ys.owner = kok
		var yeni := {}
		var glob := {}
		for b in es.get_bone_count():
			if not ad.has(b): continue
			var u := es.get_bone_parent(b)
			while u >= 0 and not ad.has(u): u = es.get_bone_parent(u)
			var y := ys.add_bone(es.get_bone_name(b))
			glob[y] = sk.get_bind_pose(ad[b]).affine_inverse()
			yeni[b] = y
			if u >= 0: ys.set_bone_parent(y, yeni[u])
			ys.set_bone_rest(y, (glob[yeni[u]] as Transform3D).affine_inverse() * glob[y] if u >= 0 else glob[y])
			ys.reset_bone_pose(y)
		var m = S.MeshArr.load_lean("res://data/el_bl/t9_%s_%s.res" % [g[1], g[0]])
		var a: Array = m.surface_get_arrays(0)
		var c: PackedColorArray = a[Mesh.ARRAY_COLOR]
		for i in c.size():
			c[i] = Color(c[i].r, c[i].g, c[i].b, 1.0).srgb_to_linear()
		a[Mesh.ARRAY_COLOR] = c
		a[Mesh.ARRAY_TANGENT] = null
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		var mt := StandardMaterial3D.new()
		mt.vertex_color_use_as_albedo = true
		am.surface_set_material(0, mt)
		var mi := MeshInstance3D.new()
		mi.name = "SampleOutfit"
		mi.mesh = am
		var ns := Skin.new()
		for i in sk.get_bind_count():
			var b := es.find_bone(sk.get_bind_name(i)) if String(sk.get_bind_name(i)) != "" else sk.get_bind_bone(i)
			ns.add_named_bind(es.get_bone_name(b), sk.get_bind_pose(i))
		mi.skin = ns
		ys.add_child(mi)
		mi.owner = kok
		mi.skeleton = NodePath("..")
		var d := GLTFDocument.new()
		var st := GLTFState.new()
		d.append_from_scene(kok, st)
		var by := d.generate_buffer(st)
		var f := FileAccess.open("../_tmp/gorev/kiyafet_sablon_%s.bin" % g[0], FileAccess.WRITE)
		f.store_buffer(by.compress(FileAccess.COMPRESSION_GZIP))
		f.close()
		print("SO %s kemik=%d dinlenme farki=%.4f ham=%d KB" % [g[0], ys.get_bone_count(), fark, by.size() / 1024])
	print("SO BITTI")
	get_tree().quit()
