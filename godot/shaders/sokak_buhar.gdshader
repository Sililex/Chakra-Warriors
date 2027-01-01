shader_type spatial;
render_mode shadows_disabled, specular_disabled, ambient_light_disabled, cull_back;
// Kazan / ocak buharı: üç ince, kesintisiz, kıvrılarak yükselen tel; kalınlığı yukarı akan boğumla değişir, iki ucu incelip biter
// (saydamlık yok). Ağ: plan/blender/sokak2/buhar.py (UV2.x tel sırası, UV.y boy)
global uniform float g_night;
varying float v_a;

void vertex() {
	vec3 yer = MODEL_MATRIX[3].xyz;
	float f = fract(sin(dot(yer.xz, vec2(12.9898, 78.233))) * 43758.5453);
	float h = UV.y;
	float d = floor(UV2.x * 3.0);      // tel 0..2
	float t = TIME * 0.55 + f * 7.0 + d * 2.3;
	float nef = 0.5 + 0.5 * sin(t * 0.8 + d * 2.0);                 // tel uzar kısalır
	float boy = mix(0.62, 1.0, nef);
	float bogum = 0.62 + 0.38 * sin(h * 7.0 - t * 3.2);
	vec3 v = VERTEX;
	v.xz *= bogum * (0.7 + 0.5 * h);
	v.y *= boy;
	float a = d * 2.1 + f * 6.0;
	float gen = 0.02 + 0.15 * h;
	float k1 = sin(h * 5.2 - t * 2.0) * gen + sin(h * 9.5 - t * 2.7 + d) * gen * 0.28;
	float k2 = cos(h * 4.3 - t * 1.7 + 1.3) * gen * 0.6;
	v.xz += vec2(cos(a), sin(a)) * (0.10 + k1) + vec2(-sin(a), cos(a)) * k2 + vec2(0.20, 0.08) * h * h;
	v_a = NORMAL.x * 0.6 + NORMAL.y * 0.4;
	VERTEX = v;
}

void fragment() {
	ALBEDO = vec3(0.0);
	vec3 c = mix(vec3(0.62, 0.63, 0.64), vec3(0.80, 0.80, 0.79), step(-0.1, v_a));
	EMISSION = c * mix(0.85, 0.13, g_night);      // gece fenersiz yerde soluk kalır
}
