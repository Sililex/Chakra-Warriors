shader_type spatial;
// ayak dibinde biriken kumul: dalga sırtları, zemine karışan kenar
render_mode blend_mix, depth_draw_never;
uniform float dolu = 0.0;
varying vec2 q;
void vertex() { q = VERTEX.xz; float r = length(q); VERTEX.y += (0.028 + 0.035 * exp(-pow((r - 0.45) / 0.2, 2.0)) + 0.004 * sin(q.x * 55.0 + 2.2 * sin(q.y * 7.0 + q.x * 3.0))) * dolu * (1.0 - smoothstep(0.6, 1.0, r)); }
void fragment() {
	float r = length(q), d = sin(q.x * 55.0 + 2.2 * sin(q.y * 7.0 + q.x * 3.0));
	ALBEDO = mix(vec3(0.30, 0.165, 0.065), vec3(0.56, 0.34, 0.15), 0.5 + 0.5 * d); ROUGHNESS = 0.95;
	ALPHA = clamp((1.0 - smoothstep(0.35, 0.95, r)) + 0.12 * d * smoothstep(0.3, 0.7, r), 0.0, 1.0) * dolu;
}
