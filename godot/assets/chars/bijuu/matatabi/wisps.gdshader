shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, fog_disabled;

// Seven animated meshes supply the silhouette. Vary the heat along their length.
uniform sampler2D currents : repeat_enable, filter_linear_mipmap;
uniform float flow_speed : hint_range(0.0, 3.0, 0.01) = 1.0;
uniform float visibility_gain : hint_range(0.0, 2.0, 0.01) = 1.0;

uniform float hit_flash = 0.0;
uniform float near_fade = 0.0;   // oyuncunun kendi dev formu kamerayı kapatmasın

void fragment() {
	if (near_fade > 0.0) {
		float k = smoothstep(near_fade * 0.55, near_fade, length(VERTEX));
		if (k < 0.85 && fract(dot(FRAGCOORD.xy, vec2(0.0671, 0.00583)) * 52.98) > k * 0.9 + 0.1) { discard; }
	}
    float t = TIME * 0.25 * flow_speed;
    vec4 a = texture(currents, UV * vec2(1.53, 1.15) + vec2(.15,t*2.0));
    vec4 b = texture(currents, UV * vec2(-2.4, 2.34) + vec2(-.32,t*3.0));
    float heat = clamp(.73 * a.g + .40 * b.g, 0.0, 1.0);
    float grazing = 1.0 - abs(dot(normalize(NORMAL), VIEW));
    vec3 rgb = mix(COLOR.rgb * vec3(.40,.70,1.1),vec3(.26,1.14,1.42),smoothstep(.54,1.,heat));
    rgb += vec3(.06,.16,.23) * grazing;
    ALBEDO = OUTPUT_IS_SRGB ? pow(max(rgb,vec3(.0)),vec3(1.0 / 2.2)) : rgb;
    ALPHA = clamp(COLOR.a * (.35 + .86 * heat + .35 * grazing) * visibility_gain, 0.0, .87);
	ALBEDO = mix(ALBEDO, vec3(1.0), hit_flash);
}
