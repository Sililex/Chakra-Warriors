shader_type spatial;
// Shinju kökleri: boğumlu açık kabuk, yarıklarda mor öz; emerken öz dibe doğru akar (COLOR = boy, kafes mi, oluk)
render_mode cull_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform float u = 1.0;
uniform float cek = 0.0;
uniform float gev = 0.0;
uniform float kirik = 0.0;
varying vec3 v;
void vertex() {
	v = VERTEX; float t = COLOR.r;
	if (COLOR.g > 0.5) { VERTEX.xz *= mix(1.0 - 0.18 * cek * t, 1.0 + 1.6 * t * t, gev); VERTEX.y = mix(VERTEX.y, sin(t * 2.7) * 0.42 - 0.06 * t, gev); }
	VERTEX.y -= kirik * kirik * 1.2 * h3(vec3(floor(t * 7.0), floor(v.x * 9.0), floor(v.z * 9.0)));
}
void fragment() {
	float t = COLOR.r; if (t > u) discard; if (kirik > 0.0 && ns(v * 7.0) < kirik * 1.1) discard;
	float o = COLOR.b, f = fb(vec3(v.x * 14.0, v.y * 3.0, v.z * 14.0)), oz = smoothstep(0.30, 0.05, o) * (0.25 + 0.75 * ns(v * 6.0));
	float ak = pow(0.5 + 0.5 * sin(t * 22.0 + TIME * 11.0), 5.0) * cek;
	ALBEDO = mix(vec3(0.20, 0.17, 0.20), vec3(0.66, 0.60, 0.58), clamp(o * 0.7 + f * 0.5, 0.0, 1.0)); ROUGHNESS = 0.75;
	EMISSION = vec3(0.45, 0.16, 1.0) * (oz * 0.55 * (1.0 - 0.6 * gev) + ak * 1.5) + vec3(0.7, 0.45, 1.0) * smoothstep(0.08, 0.0, u - t) * step(u, 0.999);
}
