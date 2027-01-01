shader_type spatial;
render_mode unshaded, blend_mix, cull_back, depth_draw_always, fog_disabled;

// UV.y decreases up the model. A positive offset lifts the sampled field.
// The three rates complete integer cycles every four seconds at speed 1.
uniform sampler2D currents : repeat_enable, filter_linear_mipmap;
uniform float flow_speed : hint_range(0.0, 3.0, 0.01) = 1.0;
uniform float opacity : hint_range(0.0, 1.0, 0.01) = 0.81;
uniform float intensity : hint_range(0.0, 3.0, 0.01) = 1.0;
uniform bool face = false;

uniform float hit_flash = 0.0;
uniform float near_fade = 0.0;   // oyuncunun kendi dev formu kamerayı kapatmasın

void fragment() {
	if (near_fade > 0.0) {
		float k = smoothstep(near_fade * 0.55, near_fade, length(VERTEX));
		if (k < 0.85 && fract(dot(FRAGCOORD.xy, vec2(0.0671, 0.00583)) * 52.98) > k * 0.9 + 0.1) { discard; }
	}
    float phase = TIME * 0.25 * flow_speed;
    vec2 p = UV;
    float warp = texture(currents, vec2(-1.08, 0.90) * p + vec2(0.26, phase)).g - 0.6;
    p.x += warp * 0.070;
    vec4 main = texture(currents, p + vec2(0.0, phase));
    float swirl = texture(currents, p * vec2(-1.67,1.43) + vec2(0.72, phase*2.0)).g;
    float rim = 1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
    float temp = clamp(main.g * 0.78 + swirl * 0.42 - 0.13 + 0.18 * rim * rim, 0.0, 1.0);
    vec3 rgb = mix(vec3(.003, .024, .33), vec3(.002, .205, .99), smoothstep(.18,.52,temp));
    rgb = mix(rgb, vec3(.012, .68, 1.105), smoothstep(.50,.79,temp));
    rgb = mix(rgb, vec3(.52, 1.14, 1.40), smoothstep(.79,1.02,temp));
    if (face) {
        rgb = rgb * vec3(.19, .525, .985) + vec3(.001, .017, .05);
    }
    rgb *= mix(vec3(.38), COLOR.rgb, 0.94) * intensity;
    ALBEDO = OUTPUT_IS_SRGB ? pow(max(rgb,vec3(0.0)),vec3(1.0 / 2.2)) : rgb;
    ALPHA = clamp(opacity + (main.a - 0.66) * (face ? 0.16 : 0.39) + 0.085 * rim, 0.0, 1.0);
	ALBEDO = mix(ALBEDO, vec3(1.0), hit_flash);
}
