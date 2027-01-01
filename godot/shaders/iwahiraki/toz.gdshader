shader_type spatial;
render_mode unshaded, shadows_disabled;
// boyanmış iki tonlu toprak bulutu; saydam değil, küçülerek biter
varying vec3 dn;
void vertex() { dn = normalize(mat3(MODEL_MATRIX) * NORMAL); }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float i = dot(normalize(dn), normalize(vec3(0.45, 0.80, 0.35)));
	ALBEDO = mix(vec3(0.13, 0.075, 0.050), mix(vec3(0.27, 0.165, 0.10), vec3(0.46, 0.31, 0.19), hd_sm(0.55, 0.62, i)), hd_sm(-0.02, 0.06, i));
}
