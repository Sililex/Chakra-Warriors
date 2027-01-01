extends Node3D
## Yılanlı sarnıç: kuru havuzda dolaşan küçük yılanlar (model: plan/blender/yilan_ini/yilan.py). Havuz kenarına yaklaşana döner,
## 1.3 m içine gireni ısırır: az can + kısa zehir. İnin sahibine dokunmazlar.
const MODEL := "res://assets/world_bl/yilan_ini/yi_yilan.glb"
const SAYI := 7
const HAVUZ := 2.45   # havuzun iç yarıçapı
const KIVRIM := """shader_type spatial;
render_mode cull_back;
instance uniform float yol = 0.0;
instance uniform float kalk = 0.0;
void vertex() {
	float t = 0.86 - VERTEX.z;                 // bas +Z ucunda 0
	float g = smoothstep(0.0, 0.5, t);
	float a = 9.0 * t - yol;
	VERTEX.x += sin(a) * 0.085 * g;
	float b = smoothstep(0.55, 0.0, t);
	VERTEX.y += kalk * b * 0.34;
	VERTEX.z -= kalk * b * 0.10;
}
void fragment() { ALBEDO = COLOR.rgb; ROUGHNESS = 0.5; SPECULAR = 0.35; }"""
var _y: Array = []


func kur(orta: Vector3) -> void:
	global_position = orta
	var sh := Shader.new()
	sh.code = Game.sh(KIVRIM)
	var mt := ShaderMaterial.new()
	mt.shader = sh
	for i in SAYI:
		var n: Node3D = (load(MODEL) as PackedScene).instantiate()
		add_child(n)
		var gi: MeshInstance3D = n.find_children("*", "MeshInstance3D", true, false)[0]
		gi.material_override = mt
		gi.extra_cull_margin = 0.5
		var a := TAU * i / SAYI
		n.position = Vector3(cos(a), 0.05, sin(a)) * Vector3(1.6, 1, 1.6)
		n.scale = Vector3.ONE * randf_range(0.8, 1.15)
		_y.append({"n": n, "g": gi, "yon": a + PI * 0.5, "yol": randf() * TAU, "kalk": 0.0, "bek": randf_range(0.5, 2.0), "faz": randf() * TAU})


func _process(dt: float) -> void:
	var pl = Game.player
	if pl == null or Game.paused:
		return
	var dost: bool = LegendPaths.sahip()
	var p: Vector3 = pl.global_position - global_position
	p.y = 0.0
	for y in _y:
		var n: Node3D = y["n"]
		var q: Vector3 = n.position * Vector3(1, 0, 1)
		var uz := q.distance_to(p)
		var gor: bool = uz < 3.6 and not dost
		var hedef: float
		if gor:
			hedef = atan2(p.z - q.z, p.x - q.x)
		elif q.length() > HAVUZ - 0.75:
			hedef = atan2(-q.z, -q.x) + sin(y["faz"]) * 0.7
		else:
			hedef = float(y["yon"]) + sin(Game.now() * 0.6 + float(y["faz"])) * 0.8
		y["yon"] = rotate_toward(float(y["yon"]), hedef, dt * (3.5 if gor else 1.1))
		var hiz := 0.0 if gor and uz < 1.2 else (0.9 if gor else 0.32)
		var yeni := q + Vector3(cos(y["yon"]), 0, sin(y["yon"])) * hiz * dt
		if yeni.length() > HAVUZ - 0.5:
			yeni = yeni.normalized() * (HAVUZ - 0.5)
		n.position = Vector3(yeni.x, 0.05, yeni.z)
		n.rotation.y = PI * 0.5 - float(y["yon"])
		y["yol"] = float(y["yol"]) + dt * (1.2 + hiz * 9.0)
		y["kalk"] = move_toward(float(y["kalk"]), 1.0 if gor else 0.0, dt * 2.5)
		y["g"].set_instance_shader_parameter("yol", y["yol"])
		y["g"].set_instance_shader_parameter("kalk", y["kalk"])
		y["bek"] = float(y["bek"]) - dt
		if gor and uz < 1.3 and float(y["bek"]) <= 0.0 and not pl.is_dead() and absf(pl.global_position.y - global_position.y) < 1.2:
			y["bek"] = 2.5
			y["kalk"] = 0.0
			pl.take_hit({"dmg": 12.0, "kind": "light", "dir": Vector3(p.x - q.x, 0, p.z - q.z).normalized()})
			pl.apply_status("poison", 4.0)
