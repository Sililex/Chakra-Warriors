shader_type spatial;
// kehribar cam: yüzleri düz, kenarı ışıyan (COLOR.r = kenar, COLOR.g = ton)
render_mode cull_disabled;
uniform float isi = 1.0;
uniform float kirik = 0.0;   // 0 sağlam .. 1 dökülmüş
varying vec3 vc;
void vertex() { vc = COLOR.rgb; if (vc.b < kirik) VERTEX = vec3(0.0); }
void fragment() {
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	NORMAL = n * sign(dot(n, VIEW) + 0.0001);
	vec3 a = mix(vec3(0.15, 0.048, 0.012), vec3(0.52, 0.21, 0.04), vc.g * vc.g);
	ALBEDO = a; ROUGHNESS = 0.22; SPECULAR = 0.45;
	float k = smoothstep(0.80, 1.0, vc.r);
	EMISSION = (a * 0.70 + vec3(1.0, 0.47, 0.10) * k * 2.8) * isi + a * vec3(0.42, 0.24, 0.10);   // soğuk cam da kehribar kalır
}
