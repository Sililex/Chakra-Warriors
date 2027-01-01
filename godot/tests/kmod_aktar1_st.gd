extends SceneTree
## _tmp/mod/akt/bin/*.bin -> assets/fx_bl/kmod/*.res (4-10 kuyruk modlarının kuyruk / baş örgüleri)

func _init() -> void:
	var d := "D:/Naruto 3D Game/_tmp/mod/akt/bin1/"
	for f in DirAccess.get_files_at(d):
		var b := FileAccess.get_file_as_bytes(d + f)
		var nv := b.decode_s32(0)
		var ni := b.decode_s32(4)
		var ny := b.decode_s32(8)
		var o := 12
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		var al := func(n: int) -> PackedFloat32Array:
			var r := b.slice(o, o + n * 4).to_float32_array()
			return r
		var v: PackedFloat32Array = al.call(nv * 3); o += nv * 12
		var n: PackedFloat32Array = b.slice(o, o + nv * 12).to_float32_array(); o += nv * 12
		var k: PackedFloat32Array = b.slice(o, o + nv * 16).to_float32_array(); o += nv * 16
		var u: PackedFloat32Array = b.slice(o, o + nv * 8).to_float32_array(); o += nv * 8
		var ix: PackedInt32Array = b.slice(o, o + ni * 4).to_int32_array(); o += ni * 4
		var y: PackedFloat32Array = b.slice(o, o + ny * 12).to_float32_array()
		var V := PackedVector3Array(); var N := PackedVector3Array(); var K := PackedColorArray(); var U := PackedVector2Array(); var Y := PackedVector3Array()
		for i in nv:
			V.append(Vector3(v[i * 3], v[i * 3 + 1], v[i * 3 + 2])); N.append(Vector3(n[i * 3], n[i * 3 + 1], n[i * 3 + 2]).normalized())
			K.append(Color(k[i * 4], k[i * 4 + 1], k[i * 4 + 2], k[i * 4 + 3])); U.append(Vector2(u[i * 2], u[i * 2 + 1]))
		for i in ny: Y.append(Vector3(y[i * 3], y[i * 3 + 1], y[i * 3 + 2]))
		a[Mesh.ARRAY_VERTEX] = V; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_COLOR] = K; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_INDEX] = ix
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		m.set_meta("yol", Y)
		print("SO kaydet ", f, " ", ResourceSaver.save(m, "res://assets/fx_bl/kmod/" + f.replace(".bin", ".res"), ResourceSaver.FLAG_COMPRESS), " ", nv)
	print("SO BITTI")
	quit()
