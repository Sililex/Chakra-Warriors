shader_type spatial;
// Enkō lavı: 0 sütun, 1 göl, 2 savrulan parça, 3 toprak altı çatlak
render_mode cull_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform int tur = 0;
uniform float u = 0.0;
uniform float boy = 3.0;
uniform float yari = 1.2;
uniform float soguk = 0.0;
varying vec3 w;
void vertex() {
	if (tur == 0) {
		float t = VERTEX.y + 0.5, a = atan(VERTEX.z, VERTEX.x), y = min(1.0, u / 0.20), d = smoothstep(0.35, 1.15, u);
		float h = t * boy * (1.0 - pow(1.0 - y, 2.0)) * (1.0 - d * d * 0.96);
		float g = yari * (0.52 + 0.55 * pow(1.0 - t, 3.0) + 0.30 * smoothstep(0.65, 0.95, t) * (0.4 + d)) * (1.0 - 0.35 * d * (1.0 - t));
		g *= 0.72 + 0.62 * fb(vec3(cos(a) * 1.9, h * 1.5 - u * 7.0, sin(a) * 1.9)); g *= length(VERTEX.xz);
		VERTEX = vec3(cos(a) * g, h + (fb(vec3(cos(a) * 3.0, 5.0, sin(a) * 3.0 + u)) - 0.4) * boy * 0.55 * t, sin(a) * g);
		w = vec3(cos(a) * 2.0, h * 1.3 - u * 5.5, sin(a) * 2.0);
	} else w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	float k, al = 1.0;
	if (tur == 0) { NORMAL = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); if (dot(NORMAL, VIEW) < 0.0) NORMAL = -NORMAL; k = 1.0 - smoothstep(0.34, 0.58, fb(w * vec3(2.6, 1.3, 2.6))) * (0.80 + 0.20 * smoothstep(0.3, 1.1, u)); }
	else if (tur == 1) {
		float r = UV.y * 1.15, a = UV.x * TAU, kn = 0.80 + 0.32 * (fb(vec3(cos(a) * 2.2, sin(a) * 2.2, 3.0) + w * 0.3) - 0.5) * 2.0;
		kn *= min(1.0, 0.25 + u * 3.0); if (r > kn) discard;
		vec3 p = vec3(w.xz * 1.9, u * 0.16 * (1.0 - soguk)); p.xy += vec2(ns(p * 1.3), ns(p * 1.3 + 9.0)) * 0.9;
		float d1 = 9.0, d2 = 9.0; vec2 c = floor(p.xy);
		for (int i = -1; i < 2; i++) for (int j = -1; j < 2; j++) { vec2 q = c + vec2(float(i), float(j)); vec2 o = q + vec2(h3(vec3(q, 1.0)), h3(vec3(q, 2.0))); float d = distance(o, p.xy); if (d < d1) { d2 = d1; d1 = d; } else d2 = min(d2, d); }
		k = (1.0 - smoothstep(0.02, 0.20, d2 - d1)) * (1.0 - soguk) + smoothstep(0.55, 0.0, r) * 0.55 * (1.0 - smoothstep(0.0, 0.5, soguk)); k = max(k, smoothstep(0.10, 0.0, kn - r) * 0.7 * (1.0 - soguk));
		NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(ns(p * 6.0) - 0.5, 1.6, ns(p * 6.0 + 4.0) - 0.5)), 0.0)).xyz); al = smoothstep(0.0, 0.05, kn - r);
	} else if (tur == 2) k = 0.35 + 0.65 * ns(w * 9.0);
	else { float g = 0.30 + 0.35 * ns(w * 5.0), i = 1.0 - abs(UV.y) / g; if (i < 0.0 || UV.x > u * 5.5) discard; k = i * exp(-u * 1.2) * 1.4; al = min(1.0, i * 4.0) * (1.0 - smoothstep(2.0, 3.0, u)); }
	k = clamp(k, 0.0, 1.0);
	ALBEDO = mix(vec3(0.030, 0.020, 0.018), vec3(0.35, 0.03, 0.005), k); ROUGHNESS = mix(0.92, 0.4, k);
	EMISSION = mix(vec3(0.9, 0.05, 0.004), mix(vec3(1.0, 0.15, 0.01), vec3(1.0, 0.50, 0.10), smoothstep(0.70, 1.0, k)), smoothstep(0.1, 0.55, k)) * k * (tur == 0 ? 1.25 : 1.9); ALPHA = al;
}
