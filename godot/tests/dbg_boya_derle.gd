extends Node
## Bütün efekt boyalarını gerçekten derletir: hatalı boya SHADER ERROR yazar. LISTE = dosya listesi (satır başına godot/... yolu)
var main: Node


func _ready() -> void:
	await get_tree().process_frame
	var n := 0
	var tut := []
	var root := Node3D.new()
	add_child(root)
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.current = true
	cam.position = Vector3(0, 0, 3)
	for f in FileAccess.get_file_as_string(OS.get_environment("LISTE")).split("\n"):
		var yol := "res://" + String(f).strip_edges().trim_prefix("godot/")
		var kodlar := {}
		if yol.ends_with(".gdshader"):
			kodlar["dosya"] = (load(yol) as Shader).code
		elif yol.ends_with(".gd"):
			var sc: GDScript = load(yol)
			if sc == null:
				print("DERLE yuklenmedi ", yol)
				continue
			var c := sc.get_script_constant_map()
			# yer tutucular (NOISE, COMMON ...): aynı dosyanın ya da ön yüklediği kitaplığın sabiti
			var hv := {"CULLMODE": "cull_back", "BLENDMODE": "blend_mix"}
			for k in c:
				if c[k] is GDScript:
					hv.merge((c[k] as GDScript).get_script_constant_map())
			hv.merge(c, true)
			for y in {"FUIN_LIB": "LIB", "FNOISE": "NOISE", "SNOISE": "NOISE_GLSL", "%NOISE%": "NOISE_FN"}:
				var asil: String = {"FUIN_LIB": "LIB", "FNOISE": "NOISE", "SNOISE": "NOISE_GLSL", "%NOISE%": "NOISE_FN"}[y]
				if not hv.has(y) and hv.get(asil) is String:
					hv[y] = hv[asil]
			if not hv.has("FNOISE"):
				hv["FNOISE"] = LazyFx.g("FutonLib").FNOISE
			for tur in 3:
				for k in c.keys():
					if c[k] is String and String(c[k]).contains("void "):
						var sat := String(c[k]).split("\n")
						for i in sat.size():
							var w := String(sat[i]).strip_edges()
							if w == w.to_upper() and (w.is_valid_identifier() or w == "%NOISE%") and hv.get(w) is String:
								sat[i] = hv[w]
						c[k] = "\n".join(sat)
			for k in c:
				if c[k] is String and String(c[k]).contains("shader_type spatial") and not String(c[k]).contains("%s"):
					kodlar[k] = c[k]
		for k in kodlar:
			print("DERLE ", yol.get_file(), " ", k)
			var sh := Shader.new()
			sh.code = String(kodlar[k]).replace("DEPTHMODE", "depth_draw_opaque").replace("CULLMODE", "cull_back").replace("BLENDMODE", "blend_mix")
			var m := ShaderMaterial.new()
			m.shader = sh
			var mi := MeshInstance3D.new()
			mi.mesh = QuadMesh.new()
			mi.material_override = m
			root.add_child(mi)
			tut.append(mi)
			n += 1
			if n % 12 == 0:
				await get_tree().process_frame
	await get_tree().create_timer(2.0).timeout
	print("DERLE bitti ", n)
	get_tree().quit()
