shader_type spatial;
render_mode cull_back, specular_disabled, depth_prepass_alpha;
// Çağırma bulutu: pürüzsüz kütleler, geniş yumuşak ışık geçişi, kenarı ve yere değdiği yer eriyen yüzey.
// INSTANCE_CUSTOM: x erime 0..1, y tohum, z kütlenin altındaki zemin (düğüme göre m)
uniform vec3 ust : source_color = vec3(1.0);
uniform vec3 alt : source_color = vec3(0.72, 0.7, 0.8);
uniform float taban = 0.0;     // düğümün dünya yüksekliği
uniform float yum = 0.4;       // yere karışma kalınlığı (m)
varying vec3 op;
varying float er;
varying float yuk;
float h3(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float n3(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z);
}
void vertex() {
	float s = INSTANCE_CUSTOM.y * 23.0;
	er = INSTANCE_CUSTOM.x;
	vec3 q = VERTEX * 1.7 + s + vec3(0.0, -TIME * 0.35, 0.0);
	float n = n3(q);
	vec3 g = (vec3(n3(q + vec3(0.08, 0.0, 0.0)), n3(q + vec3(0.0, 0.08, 0.0)), n3(q + vec3(0.0, 0.0, 0.08))) - n) / 0.08;
	VERTEX += NORMAL * (n - 0.5) * 0.34;
	NORMAL = normalize(NORMAL - 0.5 * (g - NORMAL * dot(g, NORMAL)));
	op = VERTEX + s;
	yuk = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y - taban - INSTANCE_CUSTOM.z;
}
void fragment() {
	vec3 nw = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float n = n3(op * 2.3 + vec3(0.0, -TIME * 0.5, 0.0)) * 0.65 + n3(op * 5.1) * 0.35;
	float k = smoothstep(0.04, 0.62, dot(NORMAL, VIEW));
	float a = k * smoothstep(er * 1.35 - 0.35, er * 1.35, n * 0.65 + k * 0.35);
	ALPHA = a * smoothstep(0.0, 1.0, yuk / yum + 0.15);
	ALBEDO = mix(alt, ust, smoothstep(-0.75, 0.65, nw.y + (n - 0.5) * 0.5));
	ROUGHNESS = 1.0;
}
void light() {
	float l = smoothstep(-0.65, 0.7, dot(NORMAL, LIGHT));
	if (LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT += LIGHT_COLOR * mix(0.62, 1.0, l * mix(0.55, 1.0, ATTENUATION)) / PI;
	else DIFFUSE_LIGHT += LIGHT_COLOR * l * ATTENUATION * 0.5 / PI;
}
