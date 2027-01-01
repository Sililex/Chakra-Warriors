extends Node
## eski / yeni karma: aynı boya farklı harita noktalarında (sütun: 5, 1000, 5000, -29952 m)
var main: Node
func _ready() -> void:
	var esk := ["float h(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }",
		"float h(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973) * 7.0); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }",
		"float h(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }"]
	var yen := FileAccess.get_file_as_string("res://../_tmp/karma_yeni.txt")
	var sv := SubViewport.new()
	sv.size = Vector2i(1200, 1200)
	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(sv)
	var y := 0
	for k in esk + [yen]:
		var x := 0
		for m in [5.0, 1000.0, 5000.0, -29952.0]:
			var r := ColorRect.new()
			r.size = Vector2(296, 296)
			r.position = Vector2(x * 300, y * 300)
			var sh := Shader.new()
			sh.code = "shader_type canvas_item;\nuniform float o;\n" + k + "\nfloat n(vec3 p) { vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(h(i), h(i + vec3(1.0, 0.0, 0.0)), f.x), mix(h(i + vec3(0.0, 1.0, 0.0)), h(i + vec3(1.0, 1.0, 0.0)), f.x), f.y), mix(mix(h(i + vec3(0.0, 0.0, 1.0)), h(i + vec3(1.0, 0.0, 1.0)), f.x), mix(h(i + vec3(0.0, 1.0, 1.0)), h(i + vec3(1.0, 1.0, 1.0)), f.x), f.y), f.z); }\nvoid fragment() { COLOR = vec4(vec3(n(vec3(o + UV.x * 7.0, 3.3, o * 0.7 + UV.y * 7.0))), 1.0); }"
			var mt := ShaderMaterial.new()
			mt.shader = sh
			mt.set_shader_parameter("o", m)
			r.material = mt
			sv.add_child(r)
			x += 1
		y += 1
	for i in 12:
		await get_tree().process_frame
	sv.get_texture().get_image().save_jpg("res://../_tmp/karma.jpg", 0.93)
	print("KARMA bitti")
	get_tree().quit()
