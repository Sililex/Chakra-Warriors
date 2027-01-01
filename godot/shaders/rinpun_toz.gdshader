shader_type spatial;
// Rinpun pul tozu: dönerken yanıp sönen küçük pullar; ates = tutuşmuş
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform float ates = 0.0;
varying float r;
void vertex() { r = h3(vec3(float(INSTANCE_ID) + 0.5, 1.0, 5.0)); MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]); }
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float d = 1.0 - (abs(p.x) * 1.5 + abs(p.y)), g = pow(0.5 + 0.5 * sin(TIME * (4.0 + r * 7.0) + r * 60.0), 3.0), y = max(0.0, 1.0 - length(p));
	vec3 c = mix(vec3(0.40, 1.0, 0.50), vec3(1.0, 0.85, 0.40), r); c = mix(c, mix(vec3(1.0, 0.35, 0.05), vec3(1.0, 0.92, 0.55), y), ates);
	float a = mix(smoothstep(0.0, 0.2, d) * (0.25 + 0.75 * g) + y * y * 0.25, y * y * 1.4, ates); ALBEDO = c * (1.0 + g * 1.2 + ates); ALPHA = clamp(a, 0.0, 1.0) * COLOR.a;
}
