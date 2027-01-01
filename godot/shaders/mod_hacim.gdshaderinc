// Bedeni saran hacim: kemik kapsüllerine uzaklık alanı + ışın kurulumu (geometri aleti; her modun dokusu ve rengi kendi gölgelendiricisinde)
#include "res://shaders/kmod_ns.gdshaderinc"
uniform sampler2D derin : hint_depth_texture, filter_nearest;
uniform vec4 ka[10];
uniform vec4 kb[10];
uniform vec3 yel = vec3(0.0);
uniform float guc = 0.0;
uniform float kabar = 0.0;
uniform float olc = 1.0;
varying vec3 wp;
float alan(vec3 p, float yuk, float asa) {   // yuk: yukarı doğru uzama, asa: aşağı daralma
	float d = 9.0;
	for (int i = 0; i < 10; i++) {
		vec3 a = ka[i].xyz, ba = kb[i].xyz - a, q = p - a; float h = clamp(dot(q, ba) / max(dot(ba, ba), 1e-4), 0.0, 1.0);
		q -= ba * h; q += yel * min(1.0, length(q)) * 0.012; q.y *= q.y > 0.0 ? yuk : asa;
		float e = length(q) - ka[i].w, k = clamp(0.5 + 0.5 * (d - e) / 0.14, 0.0, 1.0); d = mix(d, e, k) - 0.14 * k * (1.0 - k);
	}
	return d;
}
vec2 aralik(vec3 ro, vec3 rd, mat4 mm, float sahne) {   // kutuya giriş / çıkış; sahnenin arkasına geçmez
	mat4 v = inverse(mm); vec3 im = (v * vec4(ro, 1.0)).xyz, id = (v * vec4(rd, 0.0)).xyz, t0 = (vec3(-0.5) - im) / id, t1 = (vec3(0.5) - im) / id, tn = min(t0, t1), tf = max(t0, t1);
	return vec2(max(0.0, max(tn.x, max(tn.y, tn.z))), min(sahne, min(tf.x, min(tf.y, tf.z))));
}
