shader_type spatial;
// Suna-Garasu çarpma izi: camlaşmış yer + ışıklı, soğuyunca kararan ışınsal çatlaklar (UV -1..1)
render_mode blend_mix, depth_draw_never;
uniform float kor = 1.0;
uniform float tohum = 0.0;
float h1(float n) { return float(((uint(int(n) + 64) * 1597334677u) ^ 2654435769u) * 2246822519u >> 8u) / 16777215.0; }
void fragment() {
	vec2 q = UV * 2.0 - 1.0; float r = length(q), a = atan(q.y, q.x) / TAU + 0.5, c = 0.0;
	for (int i = 0; i < 11; i++) { float f = float(i), s = h1(f + tohum); float yon = (f + s * 0.8) / 11.0 + 0.034 * (abs(fract(r * 2.7 + s * 5.0) - 0.5) * 2.0 - 0.5) + 0.012 * (abs(fract(r * 7.3 + s * 9.0) - 0.5) * 2.0 - 0.5);
		float d = abs(fract(a - yon + 0.5) - 0.5) * TAU * r, uz = 0.55 + 0.42 * h1(f * 3.0 + 5.0 + tohum);
		c = max(c, (1.0 - smoothstep(0.35, 1.0, d / (0.045 * max(1.0 - r / uz, 0.001)))) * step(r, uz)); }
	float cam = 1.0 - smoothstep(0.12, 0.62, r + 0.05 * sin(a * TAU * 7.0));
	ALBEDO = mix(vec3(0.20, 0.085, 0.025), vec3(0.035, 0.016, 0.008), c); ROUGHNESS = mix(0.95, 0.6, cam); SPECULAR = 0.12;
	EMISSION = vec3(1.0, 0.42, 0.08) * (c * 3.0 + cam * 0.35) * kor;
	ALPHA = clamp(max(c * 0.95, cam * 0.62), 0.0, 1.0);
}
