extends Node
## Blender'ın mod parçalarını (_tmp/mod/mod2/*.json) oyunun ağ dosyalarına çevirir (dünya açılmaz). ON=ten_,rik_ : yalnız bu önekler
var main: Node
func _ready() -> void:
	var kl := OS.get_environment("KLASOR") if OS.get_environment("KLASOR") != "" else "mod2"
	var on := OS.get_environment("ON").split(",", false)
	for f in DirAccess.get_files_at("D:/Naruto 3D Game/_tmp/mod/" + kl):
		if not f.ends_with(".json") or (not on.is_empty() and not Array(on).any(func(o): return f.begins_with(o))):
			continue
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("D:/Naruto 3D Game/_tmp/mod/" + kl + "/" + f))
		var t := SurfaceTool.new()
		t.begin(Mesh.PRIMITIVE_TRIANGLES)
		t.set_custom_format(0, SurfaceTool.CUSTOM_RGB_FLOAT)
		t.set_custom_format(1, SurfaceTool.CUSTOM_RGB_FLOAT)
		var v: Array = d["v"]
		for i in v.size() / 3:
			var p := Vector3(v[i * 3], v[i * 3 + 1], v[i * 3 + 2])
			var k := Vector3(d["k"][i * 3], d["k"][i * 3 + 1], d["k"][i * 3 + 2])
			t.set_uv(Vector2(d["uv"][i * 2], d["uv"][i * 2 + 1]))
			t.set_color(Color(d["c"][i * 4], d["c"][i * 4 + 1], d["c"][i * 4 + 2], d["c"][i * 4 + 3]))
			t.set_custom(0, Color(k.x, k.y, k.z))
			t.set_custom(1, Color(p.x - k.x, p.y - k.y, p.z - k.z))
			t.set_smooth_group(-1 if int(d.get("duz", 0)) == 1 else 0)
			t.add_vertex(p)
		for i in d["i"]:
			t.add_index(int(i))
		t.generate_normals()
		print("KA %s %d" % [f, ResourceSaver.save(t.commit(), "res://assets/fx_bl/" + kl + "/" + f.replace(".json", ".res"), ResourceSaver.FLAG_COMPRESS)])
	get_tree().quit()
