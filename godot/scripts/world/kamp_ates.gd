extends Node3D
## Yaşayan kamp / meşale ateşi (2026-12-25): dolgun alev dilleri (parlak öz, saydamlaşan uç), kopup yükselen yalımlar, kızaran kor,
## kıvılcımlar ve titreyen ışık. Bütün kamplar CampKit.fire_fx ile bunu kullanır. Parçalar plan/blender/klan5/kampates.py.
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const UZAK := 90.0        # bundan ötede yalnız ışık + alev (kıvılcım ve yalım durur)

const ALEV := """shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
instance uniform float evre = 0.0;
instance uniform float guc = 1.0;
varying vec4 vc; varying vec3 lp;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) { vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
void vertex() {
	vc = COLOR; lp = VERTEX;
	float t = TIME * 1.7 + vc.b * 11.0 + evre;
	float k = vc.r * vc.r;
	VERTEX.x += (n3(vec3(t, vc.r * 2.2 - t * 1.6, vc.b * 7.0)) - 0.5) * 0.42 * k;
	VERTEX.z += (n3(vec3(vc.b * 5.0, t, vc.r * 2.2 - t * 1.6)) - 0.5) * 0.42 * k;
	VERTEX.y *= 0.78 + 0.42 * n3(vec3(t * 1.1, vc.b * 9.0, 0.0));
}
void fragment() {
	float n = n3(vec3(lp.x * 6.0, lp.y * 3.4 - TIME * 3.4, lp.z * 6.0) + vc.b * 13.0 + evre) * 0.62 + n3(vec3(lp.x * 14.0, lp.y * 8.0 - TIME * 5.6, lp.z * 14.0) + evre) * 0.38;
	float yuz = abs(dot(normalize(NORMAL), VIEW));
	float isi = clamp(yuz * 1.15 - vc.r * 0.62 + (n - 0.5) * 0.9 + 0.12, 0.0, 1.0);
	vec3 r = mix(vec3(0.85, 0.12, 0.02), vec3(1.0, 0.42, 0.06), smoothstep(0.05, 0.4, isi));
	r = mix(r, vec3(1.0, 0.8, 0.32), smoothstep(0.35, 0.68, isi));
	r = mix(r, vec3(1.0, 0.97, 0.8), smoothstep(0.68, 0.95, isi));
	ALBEDO = r * mix(1.0, 1.9, isi);
	ALPHA = smoothstep(0.02, 0.42, isi) * smoothstep(1.0, 0.72, vc.r + (0.5 - n) * 0.5) * smoothstep(0.0, 0.1, vc.r + 0.04) * 0.85 * guc;
}
"""
const KOR := """shader_type spatial;
render_mode shadows_disabled;
varying vec4 vc; varying vec3 lp;
void vertex() { vc = COLOR; lp = VERTEX; }
void fragment() {
	float p = 0.5 + 0.5 * sin(TIME * (1.1 + vc.b) + vc.b * 40.0) ;
	float c = 0.5 + 0.5 * sin(lp.x * 60.0 + vc.b * 30.0) * sin(lp.z * 55.0);
	ALBEDO = vec3(0.07, 0.05, 0.05); ROUGHNESS = 1.0;
	EMISSION = mix(vec3(0.7, 0.08, 0.01), vec3(1.0, 0.5, 0.12), p * c) * (0.5 + 1.8 * p * c);
}
"""
static var _m := {}
var boyut := 1.0
var _isik: OmniLight3D
var _alev: MeshInstance3D
var _yalim: Array = []
var _kv: GPUParticles3D
var _t := 0.0
var _kt := 0.0


static func _mat(ad: String) -> ShaderMaterial:
	if not _m.has(ad):
		var s := Shader.new()
		s.code = Game.sh(ALEV if ad == "alev" else KOR)
		var m := ShaderMaterial.new()
		m.shader = s
		_m[ad] = m
	return _m[ad]


func _parca(ad: String, m: String) -> MeshInstance3D:
	var d := MeshInstance3D.new()
	d.mesh = (O.yukle("kampates").get("m", {}) as Dictionary).get(ad)
	d.material_override = _mat(m)
	d.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(d)
	return d


func _ready() -> void:
	var mesale := boyut < 0.6
	_t = randf() * 20.0
	_alev = _parca("alev", "alev")
	_alev.scale = Vector3(1.0, 0.95, 1.0) * boyut * (0.95 if not mesale else 1.0)
	_alev.position.y = 0.06 * boyut
	_alev.set_instance_shader_parameter("evre", _t)
	_alev.visibility_range_end = 260.0
	for i in (3 if not mesale else 1):
		var y := _parca("yalim", "alev")
		y.set_instance_shader_parameter("evre", randf() * 9.0)
		_yalim.append([y, i / 3.0, randf() * TAU])
	if not mesale:
		var k := _parca("sert_kor", "kor")
		k.scale = Vector3.ONE * boyut
		k.visibility_range_end = 60.0
	_kv = GPUParticles3D.new()
	_kv.amount = 16 if not mesale else 6
	_kv.lifetime = 1.7
	_kv.randomness = 0.6
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = 0.16 * boyut
	pm.direction = Vector3.UP
	pm.spread = 16.0
	pm.initial_velocity_min = 0.7 * boyut + 0.2
	pm.initial_velocity_max = 1.9 * boyut + 0.2
	pm.gravity = Vector3(0, 0.35, 0)
	pm.turbulence_enabled = true
	pm.turbulence_noise_strength = 1.1
	pm.turbulence_noise_scale = 2.0
	pm.scale_min = 0.5
	pm.scale_max = 1.3
	var gr := Gradient.new()
	gr.colors = PackedColorArray([Color(2.2, 1.7, 0.8, 1), Color(1.8, 0.6, 0.12, 1), Color(0.6, 0.08, 0.02, 0)])
	gr.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
	var gt := GradientTexture1D.new()
	gt.gradient = gr
	pm.color_ramp = gt
	_kv.process_material = pm
	var bm := BoxMesh.new()
	bm.size = Vector3(0.016, 0.03, 0.016)
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.vertex_color_use_as_albedo = true
	sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	bm.material = sm
	_kv.draw_pass_1 = bm
	_kv.position.y = 0.35 * boyut
	_kv.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_kv)
	_isik = OmniLight3D.new()
	_isik.light_color = Color(1.0, 0.58, 0.27)
	_isik.omni_range = 9.0 * boyut
	_isik.position.y = 0.85 * boyut
	add_child(_isik)


func _process(dt: float) -> void:
	_t += dt
	_kt -= dt
	if _kt <= 0.0:
		_kt = 0.7
		var c := get_viewport().get_camera_3d()
		var yakin := c == null or c.global_position.distance_to(global_position) < UZAK
		_kv.emitting = yakin
		for y in _yalim:
			y[0].visible = yakin
	# ışık alevle birlikte nefes alır; ara sıra çatırdayıp parlar
	var n := sin(_t * 9.1) * 0.10 + sin(_t * 15.7 + 1.3) * 0.07 + sin(_t * 3.3) * 0.09
	_isik.light_energy = (1.9 + n * 2.0) * boyut
	_isik.position.x = sin(_t * 7.3) * 0.05 * boyut
	for y in _yalim:
		var k := fposmod(_t * 0.85 + y[1], 1.0)
		var d: MeshInstance3D = y[0]
		if not d.visible:
			continue
		var a: float = y[2] + floorf(_t * 0.85 + y[1]) * 2.4
		d.position = Vector3(cos(a) * 0.12, 0.65 + 0.75 * k, sin(a) * 0.12) * boyut
		d.scale = Vector3.ONE * boyut * (0.9 - 0.5 * k)
		d.set_instance_shader_parameter("guc", sin(k * PI))
