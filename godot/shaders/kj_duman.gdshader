shader_type spatial;
render_mode cull_back, specular_disabled;
// Çağırma dumanı / kum bulutu (Blender ağı): iki ton ışık, sonunda yırtılarak erir (animedeki gibi: parça parça delinir, kenarı koyu kalır)
uniform sampler2D tex : source_color, filter_linear_mipmap;
uniform vec3 golge : source_color = vec3(0.72, 0.69, 0.82);
uniform float erime = 0.0;
uniform float tane = 0.55;   // yırtık sıklığı (1/m)
varying vec3 mp;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z);
}
void vertex() { mp = VERTEX; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	vec3 c = texture(tex, UV).rgb;
	if (erime > 0.0) {
		float n = n3(mp * tane) * 0.7 + n3(mp * tane * 2.3 + 7.0) * 0.3;
		float k = n - mix(0.12, 0.95, erime);
		{ hd_k *= (hd_ken((k) - (0.0))); }
		c = mix(golge * c, c, hd_ken((k) - (0.035)));
	}
	ALBEDO = c;
	ROUGHNESS = 1.0;
	if (hd_k < 0.5) { discard; }
}
void light() {
	float l = smoothstep(-0.05, 0.05, dot(NORMAL, LIGHT)) * smoothstep(0.1, 0.6, ATTENUATION);
	if (LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT += LIGHT_COLOR * mix(golge, vec3(1.0), l) / PI;
	else DIFFUSE_LIGHT += LIGHT_COLOR * l * ATTENUATION * 0.5 / PI;
}
