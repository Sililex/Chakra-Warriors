shader_type spatial;
// Sangokō biçmesinin çevreye yaydığı su halkası: taç gibi kalkar, açıldıkça alçalıp yere yayılır (UV.x çevre, UV.y kesit)
render_mode cull_disabled, blend_mix, depth_draw_never, shadows_disabled;
uniform float yas = 0.0;
uniform float boy = 1.0;
void vertex() {
	float a = UV.x * TAU, e = exp(-3.2 * yas), R = (0.55 + 1.95 * (1.0 - e)) * boy, H = 0.55 * boy * e * smoothstep(0.0, 0.06, yas);
	float w = 0.75 + 0.25 * sin(7.0 * a) * sin(3.0 * a + 1.0) + 0.18 * sin(31.0 * a) + 0.12 * sin(57.0 * a + 2.0);
	float v = UV.y, k = min(1.0, H * 7.0), r = R + (v - 0.5) * 0.34 * k, y = sin(PI * pow(v, 0.7)) * H * w;
	VERTEX = vec3(sin(a) * r, COLOR.r * 2.0 - 1.0, cos(a) * r); VERTEX.y = VERTEX.y * r / (2.5 * boy) + y + 0.03;
	NORMAL = normalize(vec3(sin(a), 0.9 * (0.6 - v), cos(a)));
}
void fragment() {
	float fr = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 1.5), kop = smoothstep(0.35, 0.6, UV.y) * (1.0 - smoothstep(0.6, 0.85, UV.y));
	ALBEDO = mix(vec3(0.10, 0.34, 0.44), vec3(0.85, 0.96, 1.0), kop * 0.7); ROUGHNESS = 0.12; EMISSION = vec3(0.25, 0.65, 0.85) * (0.25 + 0.7 * fr + 0.6 * kop) * 0.7;
	ALPHA = clamp(0.35 + 0.5 * fr + 0.4 * kop, 0.0, 0.92) * (1.0 - smoothstep(0.5, 1.15, yas)) * smoothstep(0.0, 0.12, UV.y) * (1.0 - smoothstep(0.88, 1.0, UV.y));
}
