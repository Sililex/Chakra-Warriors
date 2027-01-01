shader_type spatial;
// Lanetli mührün beden parçaları (kanat, boynuz, yumru, ek kol): tenin devamı gibi durur, çatlakları koyu; kanat parmak parmak açılır
render_mode cull_disabled, diffuse_toon, specular_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform vec3 ten : source_color = vec3(0.5, 0.42, 0.42);
uniform vec3 uc : source_color = vec3(0.5, 0.42, 0.42);   // boynuzun açık ucu / kol sargısı
uniform float tur = 0.0;     // 0 ten, 1 kanat, 2 boynuz, 3 kemik (dibinde yırtık deri) / kuyruk
uniform float acik = 1.0;    // kanat: 0 kapalı yumruk, 1 gergin
uniform float yon = 1.0;     // kanat: +1 karakterin solu
uniform float cirp = 0.0;    // parmak uçları gövdenin çırpışını geriden izler
uniform vec2 sal = vec2(0.0);   // kuyruk ucunun yana / yukarı salınımı (m)
uniform float kor = 0.0;     // yeni çıkarken mor kor
varying vec3 lp;
varying vec4 k;
void vertex() {
	lp = VERTEX; k = COLOR;
	if (tur > 2.5) VERTEX.xy += sal * k.b * k.b;
	if (tur > 0.5 && tur < 1.5) {
		vec3 p = vec3(0.50 * yon, 0.30, -0.34), d = VERTEX - p;
		float u = smoothstep(0.10 * k.b, 0.55 + 0.45 * k.b, acik), a = yon * (1.0 - u) * k.b * 2.15, ca = cos(a), sa = sin(a);
		d.xy = vec2(d.x * ca - d.y * sa, d.x * sa + d.y * ca);
		d *= mix(1.0, 0.55 + 0.45 * u, k.g);
		d.z -= k.g * k.g * (cirp * 0.55 + (1.0 - u) * 0.30);
		VERTEX = p + d;
	}
}
void fragment() {
	float n = ns(lp * 26.0), a = clamp(k.r + (n - 0.5) * 0.14, 0.0, 1.0);
	vec3 c = mix(ten * 0.36, ten * 1.10, smoothstep(0.10, 0.72, a));
	if (tur > 2.5) {   // deri kemiğin dibinde düzensiz yırtılır, kenarı koyu
		float y = k.g - 0.30 - (ns(lp * 17.0) - 0.5) * 0.22, s = smoothstep(-0.008, 0.008, y);
		vec3 kem = mix(uc * 0.60, uc, smoothstep(0.18, 0.55, a));
		c = mix(c * (1.0 - 0.6 * smoothstep(-0.05, 0.0, y)), kem * (0.55 + 0.45 * smoothstep(0.0, 0.03, y)), s);
	}
	else if (tur > 1.5) { c = mix(mix(ten * 0.5, uc, smoothstep(0.15, 0.55, a)), uc * 0.55, smoothstep(0.62, 0.72, sin(lp.y * 210.0 + n * 3.0) * 0.5 + 0.5) * 0.35); }
	else if (tur < 0.5) {
		float s = smoothstep(0.5, 0.6, k.g); vec3 b = uc * (0.72 + 0.28 * smoothstep(0.12, 0.35, abs(fract(lp.y * 34.0 + lp.x * 5.0) - 0.5)));
		c = mix(c, b, s);
		c = mix(c, vec3(1.0, 0.78, 0.18), smoothstep(0.5, 0.6, k.b) * k.r); c = mix(c, vec3(0.03, 0.01, 0.01), smoothstep(0.5, 0.6, k.b) * (1.0 - k.r));
	}
	float f = pow(1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0), 3.0);
	ALBEDO = c; ROUGHNESS = 0.85;
	EMISSION = c * 0.05 + vec3(0.42, 0.10, 0.75) * kor * (0.25 + 1.6 * (1.0 - smoothstep(0.1, 0.5, a)) + f);
}
