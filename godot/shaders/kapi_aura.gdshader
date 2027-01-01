shader_type spatial;
// Ölüm Kapısı'nın aurası: örgü değil hacim. Bedenin kemik kapsüllerinden uzaklık alanı; ışın bu alanı adım adım toplar,
// zeminde ve bedende durur. Kan buharı yukarı akar, koşunca geride kalır; önde seyrek (yüz okunur), arkada yoğun.
render_mode unshaded, cull_front, depth_test_disabled, depth_draw_never, shadows_disabled, blend_premul_alpha, fog_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform sampler2D derin : hint_depth_texture, filter_nearest;
uniform vec4 ka[10];   // kapsül başı + yarıçap
uniform vec4 kb[10];
uniform vec3 yel = vec3(0.0);
uniform float guc = 0.0;
uniform float kabar = 0.0;
uniform float olc = 1.0;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float alan(vec3 p) {   // bedene uzaklık; yukarı yön kısalır (aura yukarı uzar), aşağı ve yan dar
	float d = 9.0;
	for (int i = 0; i < 10; i++) {
		vec3 a = ka[i].xyz, ba = kb[i].xyz - a, q = p - a; float h = clamp(dot(q, ba) / max(dot(ba, ba), 1e-4), 0.0, 1.0);
		q -= ba * h; float y = q.y > 0.0 ? q.y : -q.y; q += yel * min(1.0, length(q)) * 0.012; q.y = q.y > 0.0 ? y * 0.50 : -y * 1.30;
		float e = length(q) - ka[i].w, k = clamp(0.5 + 0.5 * (d - e) / 0.16, 0.0, 1.0); d = mix(d, e, k) - 0.16 * k * (1.0 - k);
	}
	return d;
}
void fragment() {
	vec3 ro = CAMERA_POSITION_WORLD, rd = normalize(wp - ro), im = (inverse(MODEL_MATRIX) * vec4(ro, 1.0)).xyz, id = (inverse(MODEL_MATRIX) * vec4(rd, 0.0)).xyz;
	vec3 t0 = (vec3(-0.5) - im) / id, t1 = (vec3(0.5) - im) / id, tn = min(t0, t1), tf = max(t0, t1);
	float yk = max(0.0, max(tn.x, max(tn.y, tn.z))), uz = min(tf.x, min(tf.y, tf.z));
	float z = texture(derin, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0); uz = min(uz, length(v.xyz / v.w));
	if (uz <= yk) discard;
	float son = uz, orta = dot((ka[0].xyz + kb[0].xyz) * 0.5 - ro, rd), ad = (uz - yk) / 22.0, t = yk + ad * h3(vec3(FRAGCOORD.xy, 1.0)), en = 0.44 * olc * (1.0 + 0.55 * kabar);
	vec3 c = vec3(0.0); float a = 0.0;
	for (int i = 0; i < 22; i++) {
		vec3 p = ro + rd * t; float d = alan(p);
		if (d < en) {
			vec3 q = p / olc; q.xz += 0.10 * vec2(sin(q.y * 4.0 - TIME * 5.1 + q.z * 6.0), cos(q.y * 3.4 - TIME * 4.3 + q.x * 6.0));   // kıvrılarak yükselir
			float n = ns(vec3(q.x * 5.0, q.y * 1.1 - TIME * 2.6, q.z * 5.0)), tel = 1.0 - abs(ns(vec3(q.x * 12.0, q.y * 1.5 - TIME * 4.0, q.z * 12.0)) * 2.0 - 1.0);
			float s = clamp(d / en, 0.0, 1.0), k = n * 0.72 + pow(tel, 3.0) * 0.42, es = mix(0.16, 0.66, sqrt(s));
			float y = smoothstep(es, es + 0.20, k) * pow(1.0 - s, 0.9) * (0.45 + 0.75 * pow(tel, 4.0));
			y *= mix(0.22, 1.0, smoothstep(-0.30, 0.25, t - orta));   // öndeki yarı seyrek
			float al = 1.0 - exp(-y * ad * 8.5 / olc);
			vec3 r = mix(vec3(0.22, 0.0, 0.02), vec3(0.92, 0.02, 0.06), smoothstep(0.02, 0.45, y)); r = mix(r, vec3(1.0, 0.36, 0.34), smoothstep(0.62, 1.05, y) * (1.0 - s)) * (1.0 + 0.7 * y);
			c += (1.0 - a) * al * r; a += (1.0 - a) * al;
			if (a > 0.96) break;
		}
		t += ad;
		if (t > son) break;
	}
	ALBEDO = c * guc; ALPHA = a * guc * 0.88;
}
