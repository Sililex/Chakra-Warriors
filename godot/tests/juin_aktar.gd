extends SceneTree
## Blender'ın lanetli mühür parçalarını (_tmp/mod/juin/*.json) oyunun ağ dosyalarına çevirir (dünya açılmaz)
func _init() -> void:
	for f in DirAccess.get_files_at("D:/Naruto 3D Game/_tmp/mod/juin"):
		if not f.ends_with(".json"):
			continue
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("D:/Naruto 3D Game/_tmp/mod/juin/" + f))
		var t := SurfaceTool.new()
		t.begin(Mesh.PRIMITIVE_TRIANGLES)
		var v: Array = d["v"]
		for i in v.size() / 3:
			t.set_color(Color(clampf(d["c"][i * 4], 0.0, 1.0), clampf(d["c"][i * 4 + 1], 0.0, 1.0), clampf(d["c"][i * 4 + 2], 0.0, 1.0), clampf(d["c"][i * 4 + 3], 0.0, 1.0)))
			t.set_smooth_group(0)
			t.add_vertex(Vector3(v[i * 3], v[i * 3 + 1], v[i * 3 + 2]))
		for i in d["i"]:
			t.add_index(int(i))
		t.generate_normals()
		print("JA %s %d" % [f, ResourceSaver.save(t.commit(), "res://assets/fx_bl/juin/" + f.replace(".json", ".res"), ResourceSaver.FLAG_COMPRESS)])
	quit()
