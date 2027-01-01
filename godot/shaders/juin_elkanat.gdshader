shader_type spatial;
// Lanetli mührün el kanadı: köşe rengindeki deri + kıvrım gölgesi giyenin mühür tenine boyanır, sahnenin ışığını alır
render_mode cull_disabled, diffuse_toon, specular_disabled;
uniform vec3 ten : source_color = vec3(0.62, 0.51, 0.49);
uniform float kor = 0.0;     // yeni çıkarken mor kor
void fragment() {
	vec3 taban = vec3(0.347, 0.219, 0.202);   // modelin boyandığı ten (doğrusal)
	vec3 c = COLOR.rgb * mix(vec3(1.0), ten / taban, smoothstep(0.006, 0.06, COLOR.r));
	float r = 1.0 - clamp(abs(dot(normalize(NORMAL), VIEW)), 0.0, 1.0);
	c = mix(c, vec3(0.014, 0.008, 0.022), 0.85 * smoothstep(0.72, 0.98, r));
	ALBEDO = c;
	ROUGHNESS = 0.85;
	EMISSION = c * 0.12 + vec3(0.42, 0.10, 0.75) * kor * (0.25 + r * r);
}
