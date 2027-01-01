shader_type spatial;
// Suna-Garasu çarpması: yerden yükselip dışa devrilen kum tacı (UV.x çevre, UV.y yükseklik; yas 0..1)
render_mode blend_mix, cull_disabled, depth_draw_never;
uniform float yas = 0.0;
uniform float guc = 1.0;
varying float dil;
float h1(float n) { return fract(float((uint(int(n) + 512) * 1597334677u) >> 8u) / 65536.0); }
float n1(float x) { float f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(h1(mod(floor(x), 26.0)), h1(mod(floor(x) + 1.0, 26.0)), f); }
void vertex() {
	float a = UV.x * TAU, y = UV.y;
	dil = n1(UV.x * 26.0) * 0.65 + 0.35 * n1(UV.x * 13.0 + 3.0);
	float cik = 1.0 - pow(1.0 - yas, 3.0);
	float boy = (0.55 + 1.35 * dil) * (0.7 + 0.6 * guc) * (cik * 1.25 - yas * yas * 0.95);
	float r = (0.22 + 0.75 * cik + y * y * (0.25 + 0.95 * yas)) * (0.8 + 0.5 * guc);
	VERTEX = vec3(cos(a) * r, max(boy, 0.0) * y - 0.05, sin(a) * r);
	NORMAL = normalize(vec3(cos(a), 0.45, sin(a)));
}
void fragment() {
	float cizgi = 0.5 + 0.5 * sin(UV.x * TAU * 33.0 + sin(UV.y * 9.0 - yas * 8.0) * 2.2);
	float t = n1(UV.x * 26.0 * 3.0 + 7.0) * 0.5 + cizgi * 0.5;
	ALBEDO = mix(vec3(0.24, 0.125, 0.045), vec3(0.62, 0.38, 0.17), t); ROUGHNESS = 0.95; SPECULAR = 0.1;
	EMISSION = vec3(1.0, 0.45, 0.10) * pow(1.0 - UV.y, 2.0) * 3.2 * exp(-yas * 5.0) + ALBEDO * vec3(0.32, 0.16, 0.05);
	ALPHA = clamp(smoothstep(1.0, 0.45, UV.y + (t - 0.5) * 0.5 + yas * 0.45), 0.0, 1.0) * (1.0 - smoothstep(0.55, 1.0, yas)) * smoothstep(0.0, 0.10 + 0.45 * yas, UV.y);
}
