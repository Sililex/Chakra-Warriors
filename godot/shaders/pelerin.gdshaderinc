// Canavar pelerini (iki hâl) ortak gürültüleri: tamsayı karma (kare kare bölünme olmaz)
float ph3(ivec3 p) { uint n = uint(p.x) * 1597334677u ^ uint(p.y) * 3812015801u ^ uint(p.z) * 2798796415u; n = (n ^ (n >> 15u)) * 2246822519u; n ^= n >> 13u; return float(n & 0xffffffu) / 16777215.0; }
float pn3(vec3 p) {
	ivec3 i = ivec3(floor(p)); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(ph3(i), ph3(i + ivec3(1, 0, 0)), f.x), mix(ph3(i + ivec3(0, 1, 0)), ph3(i + ivec3(1, 1, 0)), f.x), f.y),
		mix(mix(ph3(i + ivec3(0, 0, 1)), ph3(i + ivec3(1, 0, 1)), f.x), mix(ph3(i + ivec3(0, 1, 1)), ph3(i + ivec3(1, 1, 1)), f.x), f.y), f.z);
}
// kaynayan kabarcık: x = merkeze yakınlık (0 dış .. 1 orta), y = ömrü (doğar, şişer, patlar), z = üst yanı (parlama tek taraflı hilal)
vec3 kabarcik(vec3 p, float t) {
	ivec3 i = ivec3(floor(p - 0.5)); vec3 en = vec3(0.0);
	for (int k = 0; k < 8; k++) {
		ivec3 c = i + ivec3(k & 1, (k >> 1) & 1, (k >> 2) & 1);
		float h = ph3(c); float o = fract(t * (0.35 + h * 0.4) + h * 7.0);
		vec3 m = vec3(c) + 0.5 + (vec3(ph3(c + 31), ph3(c + 57), ph3(c + 91)) - 0.5) * 0.5;
		float d = 1.0 - length(p - m) / (0.12 + 0.42 * o);
		if (d > en.x) { en = vec3(d, o, clamp((p.y - m.y) / 0.3, -1.0, 1.0)); }
	}
	return en;
}
