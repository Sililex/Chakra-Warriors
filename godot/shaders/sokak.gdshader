shader_type spatial;
render_mode cull_disabled;
// Köy sokak eşyaları (plan/blender/sokak2): köyün bina atlasını kullanır, parça başına tek çizim.
// UV2.x = doku katmanı; UV2.y = tür: .1 duran, .3 sallanan (fener ipi, kurutulan balık), .5 sallanan + ışıklı, .7 bez, .9 duran + ışıklı (kor).
// COLOR.a = 1 - salınım. Gece fenerleri yanar; kapalı havalı köyde (gunduz) gündüz de yanar.
uniform sampler2DArray dizi : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float gunduz = 0.2;      // gündüz fener parlaklığı (0..1)
uniform float parlak = 1.9;
global uniform float g_night;
varying flat float v_isik;
varying flat float v_kor;

void vertex() {
	float tur = 1.0 - UV2.y;      // glTF çıkışı V'yi ters çevirir
	float w = 1.0 - COLOR.a;
	vec3 yer = MODEL_MATRIX[3].xyz;
	float t = TIME;
	if (tur > 0.2 && tur < 0.6) {          // kancadan sallanır: ağır, birbirinden farklı sarkaç
		float f = yer.x * 0.7 + yer.z * 0.9 + floor(VERTEX.x * 0.9 + 40.5) * 1.9;
		vec2 a = vec2(sin(t * 1.5 + f), cos(t * 1.13 + f * 1.4)) * (0.6 + 0.4 * sin(t * 0.23 + f * 0.3)) * w;
		VERTEX.xz += a * vec2(0.16, 0.11);
		VERTEX.y += dot(a, a) * 0.02;
	} else if (tur > 0.6 && tur < 0.8) {   // bez: kumaş boyunca yürüyen dalga
		vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		float g = 0.55 + 0.45 * sin(t * 0.31 + yer.x * 0.05 + yer.z * 0.07);
		float d = sin(p.x * 2.3 + p.z * 2.1 - t * 2.6) * 0.6 + sin(p.x * 4.9 - p.z * 3.7 + p.y * 2.0 - t * 4.1) * 0.25;
		VERTEX += NORMAL * d * w * g * 0.13;
		VERTEX.y += w * g * 0.03 * sin(t * 1.9 + p.x + p.z);
	}
	v_isik = (tur > 0.4 && tur < 0.6) || tur > 0.8 ? 1.0 : 0.0;
	v_kor = tur > 0.8 ? 1.0 : 0.0;
}

void fragment() {
	vec3 c = texture(dizi, vec3(UV, float(int(UV2.x * 4.0)))).rgb * COLOR.rgb;
	ALBEDO = c;
	ROUGHNESS = 0.95;
	SPECULAR = 0.2;
	if (v_isik > 0.5) {
		float tit = 1.0 - 0.07 * sin(TIME * 7.0 + NODE_POSITION_WORLD.x) * sin(TIME * 3.1 + NODE_POSITION_WORLD.z);
		float g = mix(max(gunduz, v_kor * 0.7), 1.0, g_night) * tit;
		EMISSION = c * mix(vec3(1.0), vec3(1.0, 0.86, 0.66), 0.6) * parlak * g;
		ALBEDO = c * (1.0 - 0.75 * g);
	}
}
