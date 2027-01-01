// 2. hâl bedeni: koyu, yoğun chakra (kum: Shukaku); içinden canavarın rengi damar damar akar
shader_type spatial;
render_mode cull_back;
#include "res://shaders/pelerin.gdshaderinc"
uniform vec3 oz : source_color = vec3(1.0, 0.7, 0.4);
uniform vec3 kenar : source_color = vec3(1.0, 0.12, 0.02);
uniform vec3 koyu : source_color = vec3(0.05, 0.008, 0.006);
uniform float kum = 0.0;
uniform float gel = 1.0;
uniform float sis = 0.010;
uniform vec3 orta = vec3(0.0, 0.95, 0.0);
varying vec3 r;
void vertex() { r = CUSTOM0.xyz; VERTEX += NORMAL * sis * (0.6 + 0.8 * pn3(r * 11.0 - vec3(0.0, TIME * 0.9, 0.0)) * (1.0 - kum)); }
void fragment() {
	float y = gel * 1.5 - length(r - orta) + (pn3(r * 22.0) - 0.5) * 0.14;
	if (y < 0.0) { discard; }
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.6);
	float kal = 1.0 - smoothstep(0.13, 0.27, length((r - orta) * vec3(0.8, 1.0, 1.0)));   // kalça: beden hattı seçilmez, tek parça koyu chakra
	rim *= 1.0 - kal; NORMAL = normalize(mix(NORMAL, VIEW, kal * 0.95));
	float ak = pn3(r * vec3(9.0, 5.0, 9.0) - vec3(0.0, TIME * 0.7, 0.0)) * 0.65 + pn3(r * 19.0 - vec3(0.0, TIME * 1.2, 0.0)) * 0.35;
	float dam = 1.0 - smoothstep(0.0, 0.045, abs(ak - 0.52));
	float yan = 1.0 - smoothstep(0.0, 0.10, y);
	float tane = pn3(r * 160.0);
	ALBEDO = mix(koyu * (0.7 + 0.7 * ak), koyu * (0.72 + 0.5 * tane), kum);
	ROUGHNESS = mix(0.42, 0.95, kum); SPECULAR = mix(0.45, 0.1, kum) * (1.0 - kal);
	EMISSION = (kenar * (rim * 0.95 + dam * 0.42 * (0.5 + 0.5 * sin(TIME * 2.1 + r.y * 5.0))) + kenar * 0.012) * (1.0 - kum * 0.93) + mix(kenar, oz, 0.6) * yan * 2.2 * step(gel, 0.999);
}
