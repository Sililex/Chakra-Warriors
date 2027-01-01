// Katı parçalar: kemik (1), göz (2), sümük (3), kum (4), kum pençesi (5); tür köşe boyasında
shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/pelerin.gdshaderinc"
uniform vec3 oz : source_color = vec3(1.0, 0.8, 0.4);
uniform vec3 kenar : source_color = vec3(1.0, 0.12, 0.02);
uniform float gel = 1.0;
uniform float boy = 0.0;   // >0: kuyruğun üstündeki kemik, kuyrukla salınır
uniform float faz = 0.0;
varying vec3 r;
varying vec4 c;
void vertex() {
	r = VERTEX; c = COLOR;
	if (boy > 0.0) { float p = UV.y; VERTEX.xy += vec2(sin(TIME * 1.9 + faz - p * 3.2), 0.7 * sin(TIME * 1.5 + faz * 1.7 - p * 2.6)) * boy * 0.16 * p * p; }
}
void fragment() {
	float n = pn3(r * 34.0);
	float y = gel * 1.15 - n;
	if (y < 0.0) { discard; }
	int t = int(round(c.a * 6.0));
	float cuk = 1.0 - smoothstep(0.22, 0.52, c.b);   // oyuk / birleşme yeri
	float rim = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 3.0);
	vec3 a = vec3(0.60, 0.50, 0.36) * (0.86 + 0.18 * pn3(r * vec3(60.0, 26.0, 60.0)));
	ROUGHNESS = 0.55; SPECULAR = 0.3; EMISSION = kenar * (cuk * 0.30 + rim * 0.22) + a * 0.05;
	if (t == 1) { a = mix(a, a * vec3(0.30, 0.16, 0.12), cuk); a = mix(a, a * 1.12, smoothstep(0.62, 0.9, c.b)); }
	else if (t == 2) { a = oz * 0.4; EMISSION = mix(kenar, oz, 0.65) * 2.4; }
	else if (t == 3) { a = mix(vec3(0.80, 0.86, 0.92), kenar, 0.30 + 0.4 * cuk); ROUGHNESS = 0.12; SPECULAR = 0.7; EMISSION = kenar * (0.12 + rim * 0.5); }
	else if (t == 4) { float d = 1.0 - smoothstep(0.0, 0.035, abs(pn3(r * 13.0) - 0.5)); a = mix(vec3(0.66, 0.50, 0.29) * (0.72 + 0.5 * pn3(r * 190.0)), vec3(0.10, 0.13, 0.34), d * 0.8); a *= 1.0 - 0.45 * cuk; ROUGHNESS = 0.95; SPECULAR = 0.08; EMISSION = vec3(0.0); }
	else if (t == 5) { a = vec3(0.30, 0.22, 0.14); ROUGHNESS = 0.5; EMISSION = vec3(0.0); }
	ALBEDO = a;
	EMISSION += mix(kenar, oz, 0.6) * (1.0 - smoothstep(0.0, 0.10, y)) * 2.5 * step(gel, 0.999);
}
