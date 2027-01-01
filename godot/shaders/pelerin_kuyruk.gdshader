// Chakra parçaları: kuyruk, kulak, boynuz, pençe, kanat. CUSTOM0 = parçanın orta çizgisi, CUSTOM1 = ondan uzaklık
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, blend_mix, shadows_disabled;
#include "res://shaders/pelerin.gdshaderinc"
uniform vec3 oz : source_color = vec3(1.0, 0.8, 0.5);
uniform vec3 kenar : source_color = vec3(1.0, 0.15, 0.02);
uniform vec3 koyu : source_color = vec3(0.05, 0.008, 0.006);
uniform float dolu = 0.0;      // 2. hâl: koyu ve yoğun
uniform float kum = 0.0;
uniform float gel = 1.0;       // uzama
uniform float boy = 0.0;       // >0 kuyruk: salınım boyu
uniform float faz = 0.0;
uniform float kanat = 0.0;     // çırpış (+1 / -1 taraf)
varying vec3 r;
void vertex() {
	vec3 k = CUSTOM0.xyz; vec3 o = CUSTOM1.xyz; r = VERTEX;
	float g = gel * gel * (3.0 - 2.0 * gel);
	float b = kabarcik(r * 7.0 - vec3(0.0, 0.0, TIME * 0.7), TIME * 0.9).x * (1.0 - kum);
	VERTEX = k * g + o * min(1.0, gel * 1.6) * (1.0 + 0.30 * b * (1.0 - 0.6 * dolu));
	if (boy > 0.0) { float p = UV.y; VERTEX.xy += vec2(sin(TIME * 1.9 + faz - p * 3.2), 0.7 * sin(TIME * 1.5 + faz * 1.7 - p * 2.6)) * boy * 0.16 * p * p * g; }
	if (kanat != 0.0) { VERTEX.y += sin(TIME * 21.0 + faz) * 0.10 * UV.y * UV.y; VERTEX.z -= cos(TIME * 21.0 + faz) * 0.05 * UV.y; }
}
void fragment() {
	if (!FRONT_FACING && kanat == 0.0) { discard; }   // yalnız kanat iki yüzlü (sağ kanat aynalı)
	float rim = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 1.8);
	float ak = pn3(r * vec3(12.0, 12.0, 5.0) - vec3(0.0, 0.0, TIME * 1.7));
	vec3 k = kabarcik(r * 13.0 - vec3(0.0, 0.0, TIME * 0.9), TIME * 0.9);
	float hal = smoothstep(0.0, 0.16, k.x) * (1.0 - smoothstep(0.16, 0.60, k.x)) * (1.0 - k.y) * smoothstep(-0.2, 0.9, k.z) * 0.8;
	vec3 a = mix(kenar * (0.6 + 0.6 * ak), oz, clamp(rim * 0.7 + hal * 0.5, 0.0, 1.0));
	vec3 d = mix(koyu * (0.8 + ak) + kenar * 0.18 * ak, mix(kenar, oz, 0.35) * 1.25, clamp(rim * 0.95 + hal * 0.25, 0.0, 1.0));
	vec3 s = vec3(0.62, 0.47, 0.27) * (0.55 + 0.45 * pn3(r * 150.0) + 0.25 * NORMAL.y) * (1.0 - 0.4 * rim);
	s = mix(s, vec3(0.10, 0.13, 0.34), (1.0 - smoothstep(0.0, 0.035, abs(pn3(r * 9.0) - 0.5))) * 0.7);
	ALBEDO = mix(mix(a, d, dolu), s, kum);
	ALPHA = kanat != 0.0 ? clamp(0.30 + rim * 0.5 + hal * 0.4 + smoothstep(0.42, 0.5, abs(UV.x - 0.5)) * 0.4, 0.0, 0.9) : mix(clamp(0.50 + 0.25 * ak + rim * 0.5, 0.0, 0.95), 1.0, max(dolu, kum));
}
