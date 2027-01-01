// Rüzgâr kütlesi (ref fuuton2.png, Temari): yarı saydam soluk gri-beyaz gövde, akış yönünde uzanan ve hafif kıvrılan
// yoğun beyaz hız çizgileri; kenarları yumuşak söner. Nesne uzayında +Z = akış.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_mix;

uniform vec4 base_col : source_color = vec4(0.86, 0.9, 0.93, 1.0);
uniform vec4 line_col : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform vec4 shade_col : source_color = vec4(0.62, 0.68, 0.72, 1.0);
uniform float speed = 3.0;
uniform float density = 1.0;   // çizgi sıklığı (m başına)
uniform float alpha = 1.0;     // genel görünürlük (sönme)
uniform float reach = 20.0;    // kütle boyu (öne/arkaya sönme)

varying vec3 lp;

float hash(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float vn(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}

void vertex() { lp = VERTEX; }

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float fres = 1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0);
	float z = lp.z;
	// kıvrılan çizgiler: kesit açısı + akış boyunca yavaş dönen kıvrım
	float ang = atan(lp.y - 2.0, lp.x);
	float curl = ang * 3.0 + sin(z * 0.18 - TIME * 1.4) * 1.4 + z * 0.05;
	float lane = fract(curl * density * 1.6 + vn(vec2(curl * 2.0, z * 0.1)) * 0.6);
	float thin = 1.0 - hd_sm(0.0, 0.08, abs(lane - 0.5));
	// çizgiler parça parça akar (uzun beyaz yalazlar ileri kayar)
	float seg = vn(vec2(floor(curl * density * 1.6) * 7.1, z * 0.12 - TIME * speed * 0.35));
	float lines = thin * smoothstep(0.35, 0.55, seg);
	// gövde: soluk, gölgeli taraf hafif koyu; kenar ve uçlarda söner
	vec3 col = mix(base_col.rgb, shade_col.rgb, smoothstep(0.2, 0.9, fres) * 0.5 + vn(vec2(ang * 2.0, z * 0.2 - TIME)) * 0.15);
	col = mix(col, line_col.rgb, lines);
	float ends = hd_sm(0.0, 0.12, z / max(reach, 0.1)) * (1.0 - smoothstep(0.75, 1.0, z / max(reach, 0.1)));
	float a = (0.32 + lines * 0.65) * (1.0 - smoothstep(0.55, 1.0, fres) * 0.7) * ends * alpha;
	ALBEDO = col;
	ALPHA = clamp(a, 0.0, 1.0);
}
