shader_type spatial;
// Kaplumbağa Ada: kabuk (büyüme halkalı boynuzsu kaya + yeşil teraslar) ve pullu deri tek çizimde.
// COLOR.rgb ton (temas gölgesi içinde), COLOR.a çimen izni; UV.x tür (0 kabuk, 1 deri, 2 düz), UV.y levha kenarına uzaklık / 50
uniform sampler2DArray dizi : source_color, filter_linear_mipmap_anisotropic, repeat_enable;   // 0 çimen, 1 kabuk, 2 deri (r pul, g ton), 3 yosun
varying vec3 v_p;
varying vec3 v_n;
float hs(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float gr(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hs(i), hs(i + vec2(1.0, 0.0)), f.x), mix(hs(i + vec2(0.0, 1.0)), hs(i + vec2(1.0)), f.x), f.y); }
void vertex() {
	v_p = VERTEX;
	v_n = NORMAL;
	if (UV.x > 0.5) {   // yaşayan ada: yüzgeçler ağır ağır süzülür, baş nefesle inip kalkar (gözler de aynı hareketle)
		float yz = smoothstep(105.0, 190.0, abs(VERTEX.z));
		VERTEX.y += sin(TIME * 0.42 + VERTEX.x * 0.018 + sign(VERTEX.z) * 0.35) * 1.25 * yz + sin(TIME * 0.3) * 0.45 * smoothstep(150.0, 196.0, VERTEX.x);
	}
}
vec3 uc(float k, vec3 p, vec3 w) {
	return texture(dizi, vec3(p.zy, k)).rgb * w.x + texture(dizi, vec3(p.xz, k)).rgb * w.y + texture(dizi, vec3(p.xy * vec2(1.0, -1.0), k)).rgb * w.z;
}
void fragment() {
	vec3 n = normalize(v_n);
	vec3 w = pow(abs(n), vec3(6.0));
	w /= w.x + w.y + w.z;
	vec3 c = COLOR.rgb;
	if (UV.x < 0.5) {
		float e = (1.0 - UV.y) * 50.0;
		e += gr(v_p.xz * 0.21 + v_p.y * 0.13) * 2.6;
		float hu = smoothstep(95.0, 30.0, length(CAMERA_POSITION_WORLD - (MODEL_MATRIX * vec4(v_p, 1.0)).xyz));   // uzakta halkalar titrek çizgiye dönmesin
		float halka = 1.0 - 0.13 * hu * smoothstep(0.34, 0.5, abs(fract(e / 1.7) - 0.5)) * (0.35 + 0.65 * gr(v_p.xz * 0.09));   // büyüme halkaları: seyrek, dalgalı
		c *= uc(1.0, v_p / 17.0, w) * 1.7 * halka;
	} else if (UV.x < 1.5) {
		vec3 t = uc(2.0, v_p / 21.0, w);
		c = mix(vec3(0.62, 0.56, 0.36) * min(1.0, dot(c, vec3(1.0)) * 1.1 + 0.25), c, t.r) * t.g * 1.7;
	}
	float ot = step(0.8, COLOR.a * (n.y + gr(v_p.xz * 0.35) * 0.3 - 0.15)) * step(UV.x, 1.5);
	c = mix(c, texture(dizi, vec3(v_p.xz / 7.0, 0.0)).rgb, ot);
	ALBEDO = c;
	ROUGHNESS = mix(0.95, 0.4, step(1.5, UV.x));
	SPECULAR = mix(0.15, 0.5, step(1.5, UV.x));
}
