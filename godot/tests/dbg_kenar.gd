extends Node
## degisen boyalarin hepsi derleniyor mu: her biri kucuk bir karede cizilir, motor hatayi yazar
var main: Node
func _ready() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://../_tmp/kenar_liste.json"))["items"]
	var sv := SubViewport.new()
	sv.size = Vector2i(64, 64)
	sv.own_world_3d = true
	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(sv)
	var cam := Camera3D.new()
	sv.add_child(cam)
	cam.position.z = 2.0
	var n := 0
	var par := int(OS.get_environment("PAR"))
	var sira := -1
	for k in d:
		sira += 1
		if sira % 3 != par or d[k].get("t") != "code":
			continue
		var sh := Shader.new()
		print("KB ", k)
		sh.code = d[k]["c"]
		var m := ShaderMaterial.new()
		m.shader = sh
		var mi := MeshInstance3D.new()
		mi.mesh = QuadMesh.new()
		mi.material_override = m
		sv.add_child(mi)
		if sh.get_shader_uniform_list().is_empty() and String(sh.code).contains("\nuniform "):
			print("KENAR SUPHELI ", k)
		n += 1
		if n % 12 == 0:
			await get_tree().process_frame
	for i in 30:
		await get_tree().process_frame
	print("KENAR derlenen %d" % n)
	get_tree().quit()
