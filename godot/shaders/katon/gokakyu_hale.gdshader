shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Gōkakyū'nun çevresine vuran turuncu ışık (alev değil, yalnız parıltı). Anime boya (CLAUDE.md 25): iki keskin halka, yumuşak sis yok
instance uniform float guc = 1.0;
uniform sampler2D derin : hint_depth_texture, filter_nearest;
uniform vec3 renk = vec3(0.9, 0.22, 0.02);
void vertex() {
	float s = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2] * s, MODEL_MATRIX[3]);
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float k = max(0.0, 1.0 - r);
	ALBEDO = renk;
	// zemin / duvar kesiği görünmesin
	vec4 p = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(derin, SCREEN_UV).r, 1.0);
	float hv = k * k * guc * smoothstep(0.0, 4.0, VERTEX.z - p.z / p.w);
	ALPHA = hd_ken((hv) - (0.22)) * 0.45 + hd_ken((hv) - (0.55)) * 0.4;
}
