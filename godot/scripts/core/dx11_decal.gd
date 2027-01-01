extends MeshInstance3D
## DirectX 11'de motor Decal düğümünü çizmez (kan, yanık, çukur, dev ayak izi, yağ, su halkası). Aynı kutu bu ağla çizilir: altındaki
## yüzey derinlik dokusundan bulunur, iz oraya yansır. Decal'in kendisi (yer, ölçek, renk, sönme) oyunda aynen kullanılmaya devam eder.

const CODE := """shader_type spatial;
render_mode cull_front, depth_test_disabled, depth_draw_never, shadows_disabled, specular_disabled, blend_mix;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_disable;
uniform vec4 tint : source_color = vec4(1.0);
uniform vec2 fades = vec2(0.3, 0.3);
uniform float nfade = 0.0;
uniform vec2 far_fade = vec2(0.0);
varying mat4 inv_model;
void vertex() { inv_model = inverse(MODEL_MATRIX); }
void fragment() {
	float d = texture(depth_tex, SCREEN_UV).r * 2.0 - 1.0;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0);
	vec3 vp = v.xyz / v.w;
	vec3 p = (inv_model * INV_VIEW_MATRIX * vec4(vp, 1.0)).xyz;
	vec3 n = normalize(cross(dFdx(vp), dFdy(vp)));
	n *= sign(dot(n, -vp));
	if (abs(p.x) > 0.5 || abs(p.y) > 0.5 || abs(p.z) > 0.5) {
		discard;
	}
	vec4 c = textureLod(tex, p.xz + 0.5, 0.0) * tint;
	float yy = p.y * 2.0;
	float f = yy > 0.0 ? pow(1.0 - yy, fades.x) : pow(1.0 + yy, fades.y);
	vec3 up = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	if (nfade > 0.0) {
		f *= smoothstep(nfade, 1.0, dot(n, up) * 0.5 + 0.5);
	}
	if (far_fade.y > 0.0) {
		f *= 1.0 - smoothstep(far_fade.x, far_fade.x + far_fade.y, length(vp));
	}
	ALBEDO = c.rgb;
	NORMAL = up;
	ROUGHNESS = 1.0;
	ALPHA = clamp(c.a * f, 0.0, 1.0);
}
void light() {
	// yüzeyin gölgesi burada okunamıyor: güneş kısık alınır, yoksa gölgedeki kan parlıyordu
	DIFFUSE_LIGHT += LIGHT_COLOR * clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION * (LIGHT_IS_DIRECTIONAL ? 0.4 : 1.0) / PI;
}
"""
static var _sh: Shader
static var _box: BoxMesh
var _m := ShaderMaterial.new()
var _tex: Texture2D


static func attach(d: Decal) -> void:
	if d.has_meta("dx11"):
		return
	d.set_meta("dx11", true)
	if _sh == null:
		_sh = Shader.new()
		_sh.code = Game.sh(CODE)
		_box = BoxMesh.new()
	var mi := new()
	mi.mesh = _box
	mi._m.shader = _sh
	mi._m.render_priority = -20   # izler efektlerin altında
	mi.material_override = mi._m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	d.add_child.call_deferred(mi)


func _process(_dt: float) -> void:
	var d := get_parent() as Decal
	if d == null:
		return
	if scale != d.size:
		scale = d.size
	if _tex != d.texture_albedo:
		_tex = d.texture_albedo
		_m.set_shader_parameter("tex", _tex)
	_m.set_shader_parameter("tint", d.modulate)
	_m.set_shader_parameter("fades", Vector2(d.upper_fade, d.lower_fade))
	_m.set_shader_parameter("nfade", d.normal_fade)
	_m.set_shader_parameter("far_fade", Vector2(d.distance_fade_begin, d.distance_fade_length) if d.distance_fade_enabled else Vector2.ZERO)
