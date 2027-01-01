shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// ana kanal sabit, yan dallar sirayla yenilenir; beyaz ince oz, mavi govde, lacivert centik
instance uniform float acil = 0.0; instance uniform float kok = 0.0; instance uniform float tohum = 0.0; instance uniform float guc = 1.0;
float rnd(vec2 p) { p = fract(p * vec2(0.1731, 0.2417)); p += dot(p, p.yx + 27.19); return fract(p.x * p.y * 91.7); }
void fragment() {
	float u = UV.x, a = abs(UV.y * 2.0 - 1.0), kare = floor(TIME * 13.0);
	if (u > acil || u < kok) discard;
	float yan = rnd(vec2(floor(u * 13.0) + tohum * 40.0, kare));
	float w = mix(1.0, 0.45, step(0.62, yan)) * guc * smoothstep(0.0, 0.12, acil - u + 0.02) * smoothstep(0.0, 0.10, u - kok + 0.02);
	if (a > w) discard;
	float r = a / max(w, 0.01);
	vec3 c = mix(vec3(3.2, 4.2, 5.0), vec3(0.16, 0.85, 2.7), smoothstep(0.26, 0.34, r));
	c = mix(c, vec3(0.035, 0.05, 0.42), smoothstep(0.72, 0.80, r));
	ALBEDO = mix(c, vec3(4.2, 4.8, 5.0), smoothstep(0.10, 0.0, acil - u) * step(r, 0.7));
}
