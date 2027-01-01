shader_type spatial;
// Rinpun kanatları: ince saydam zar, içinde ışıklı damarlar; UV = kanat sırası, en
render_mode cull_disabled, unshaded, depth_draw_never, shadows_disabled;
uniform float isi = 1.0;
uniform float catlak = 0.0;
uniform float cirp = 0.10;      // çırpma açısı
uniform float supur = 0.0;      // öne süpürme
uniform float faz = 0.0;
varying vec2 uw;
void vertex() {
	float i = UV.x, y = i < 2.5 ? -1.0 : 1.0, u = COLOR.r; int q = int(mod(i, 3.0) + 0.5); uw = vec2(u, UV.y * 2.0 - 1.0);
	vec3 o = vec3(y * 0.03, -0.0656 * float(q), -0.125), d = VERTEX - o; float f = faz - float(q) * 0.55;
	float a = -(cirp * sin(f)) * y * (0.55 + 0.45 * u), b = supur * (0.6 + 0.4 * sin(f - 0.7)) * y;
	d.xy = vec2(d.x * cos(a) + d.y * sin(a), -d.x * sin(a) + d.y * cos(a)); d.xz = vec2(d.x * cos(b) - d.z * sin(b), d.x * sin(b) + d.z * cos(b)); VERTEX = o + d;
}
void fragment() {
	float u = uw.x, w = uw.y, gn = 0.20 * pow(max(u, 0.001), 0.75) * 1.25 * sqrt(clamp(1.0 - pow(max(0.0, u - 0.72) / 0.281, 2.0), 0.0, 1.0)) + 0.004, yy = u * 1.35 + 0.02, dm = 0.0;
	for (int k = 0; k < 7; k++) { float a = (float(k) / 6.0 - 0.5) * 0.34; float x = (w * gn / yy - a * (1.0 + 0.25 * sin(u * 3.0 + a * 20.0))) * yy; dm = max(dm, exp(-x * x / (0.0036 * 0.0036))); }
	float pt = (fract(u * 17.0 + 2.2 * abs(w) + sin(w * 11.0) * 0.22) - 0.5) / 0.055; dm = max(dm, exp(-pt * pt) * step(0.28, u) * 0.55);
	float kn = exp(-pow((1.0 - abs(w)) * gn / 0.006, 2.0)) + exp(-pow((1.0 - u) * 1.35 / 0.008, 2.0)); dm = clamp(dm + kn, 0.0, 1.0);
	vec3 c = u < 0.55 ? mix(vec3(1.0, 0.62, 0.10), vec3(1.0, 0.30, 0.04), u / 0.55) : mix(vec3(1.0, 0.30, 0.04), vec3(0.45, 1.0, 0.55), (u - 0.55) / 0.45);
	ALBEDO = c * (0.42 + 1.9 * dm) * isi * (1.0 - 0.6 * catlak); ALPHA = clamp(0.20 + 0.78 * dm, 0.0, 1.0);
}
