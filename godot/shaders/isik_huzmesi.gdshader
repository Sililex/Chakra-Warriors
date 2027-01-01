shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled, world_vertex_coords;
// Yaprak boşluğundan ormana inen güneş huzmesi: güneş yönünde uzanan, kameraya dönen yumuşak şerit (orman_isik.gd)
uniform vec3 gunes = vec3(0.4, 0.8, 0.3);
uniform vec4 renk : source_color = vec4(1.0, 0.9, 0.62, 1.0);
uniform float guc = 0.0;
varying float uz;
varying float tohum;

void vertex() {
	vec3 p = MODEL_MATRIX[3].xyz;
	vec3 g = normalize(vec3(gunes.x, max(gunes.y, 0.35), gunes.z));
	tohum = fract(p.x * 0.137 + p.z * 0.291);
	float boy = 17.0 + 9.0 * tohum;
	vec3 yan = normalize(cross(g, CAMERA_POSITION_WORLD - p) + vec3(1e-4));
	VERTEX = p + g * (1.0 - UV.y) * boy + yan * (UV.x - 0.5) * (1.6 + 3.2 * fract(tohum * 7.3)) * (1.35 - 0.5 * (1.0 - UV.y));
	uz = distance(CAMERA_POSITION_WORLD, VERTEX);
}

void fragment() {
	float u = UV.x;
	float e = pow(sin(u * PI), 1.7);
	float cizgi = 0.62 + 0.38 * sin(u * 19.0 + tohum * 40.0 + TIME * 0.13) * sin(u * 7.0 - TIME * 0.09 + tohum * 11.0);
	float boy = smoothstep(0.0, 0.3, UV.y) * smoothstep(1.0, 0.72, UV.y);
	float nefes = 0.75 + 0.25 * sin(TIME * 0.35 + tohum * 30.0);
	ALBEDO = renk.rgb;
	ALPHA = clamp(e * cizgi * boy * nefes * guc * smoothstep(3.0, 11.0, uz) * smoothstep(120.0, 70.0, uz), 0.0, 1.0);
}
