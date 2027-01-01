shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
void vertex() {
	vec3 y = normalize(MODEL_MATRIX[1].xyz); vec3 o = MODEL_MATRIX[3].xyz;
	vec3 x = normalize(cross(y, CAMERA_POSITION_WORLD - o)); float b = length(MODEL_MATRIX[1].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4(x * b, 0.0), vec4(y * b, 0.0), vec4(cross(x, y) * b, 0.0), vec4(o, 1.0));
}
void fragment() {
	float u = abs(UV.x * 2.0 - 1.0); float v = 1.0 - UV.y;
	float en = sqrt(max(v, 0.0)) * smoothstep(1.0, 0.86, v);
	float g = smoothstep(en, 0.0, u) * smoothstep(0.0, 0.35, v);
	ALBEDO = mix(COLOR.rgb, vec3(1.0), g * g * v * 0.6) * 1.6;
	ALPHA = g * COLOR.a;
}
