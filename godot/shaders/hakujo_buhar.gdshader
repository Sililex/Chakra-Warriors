shader_type spatial;
// Hakujō buharı: kameraya dönen, içi kıvrımlı, sıcak dipli ak yumak
render_mode unshaded, depth_draw_never, shadows_disabled, cull_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform sampler2D dz : hint_depth_texture, filter_nearest;
varying float r;
void vertex() { r = h3(vec3(float(INSTANCE_ID) + 0.5, 3.0, 7.0)); float a = r * TAU; mat4 b = mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	float s = length(MODEL_MATRIX[1].xyz); VERTEX.xy = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * VERTEX.xy; MODELVIEW_MATRIX = VIEW_MATRIX * b * mat4(vec4(s, 0, 0, 0), vec4(0, s, 0, 0), vec4(0, 0, s, 0), vec4(0, 0, 0, 1)); }
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float f = fb(vec3(p * 1.7 + r * 30.0, TIME * 0.35)), d = 1.0 - length(p);
	float a = smoothstep(0.0, 0.75, d + (f - 0.5) * 0.9 * smoothstep(0.0, 0.3, d)) * smoothstep(0.0, 0.25, d);
	float g = fb(vec3((p + vec2(-0.18, 0.22)) * 1.7 + r * 30.0, TIME * 0.35)); float is = 0.5 + 0.5 * clamp((f - g) * 3.5 + 0.5 - p.y * 0.35, 0.0, 1.0);
	float z = texture(dz, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0); float y = clamp((VERTEX.z - v.z / v.w) / 0.45, 0.0, 1.0);
	ALBEDO = mix(vec3(0.62, 0.60, 0.66), vec3(0.98, 0.97, 0.96), is); ALPHA = a * COLOR.a * 0.62 * y;
}
