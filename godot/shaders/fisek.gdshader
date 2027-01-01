shader_type spatial;
// Havai fişek kıvılcımı (world/havai_fisek.gd): MultiMesh örneğinin yeri = kıvılcımın yönü (birim), COLOR = rengi,
// INSTANCE_CUSTOM = (hız payı, ömür payı, faz, iz boyu). Uçuş zamandan hesaplanır, işlemci çalışmaz.
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, skip_vertex_transform, fog_disabled;
uniform vec3 merkez;
uniform float t = 0.0;
uniform float yaricap = 22.0;
uniform float surtunme = 2.6;
uniform float agirlik = 2.2;
uniform float omur = 2.6;
uniform float en = 0.2;
uniform float parla = 0.0;      // sonda çıtır çıtır yanıp sönme
varying vec4 renk;
varying vec2 olcu;      // kıvılcımın boyu ve eni (m)

vec3 yer(vec3 d, float hiz, float z) {
	float q = 1.0 - exp(-surtunme * z);
	return merkez + d * yaricap * hiz * q - vec3(0.0, agirlik * (z - q / surtunme), 0.0);
}

void vertex() {
	vec3 d = MODEL_MATRIX[3].xyz - merkez;
	float son = omur * INSTANCE_CUSTOM.y;
	float z = clamp(t, 0.0, son);
	vec3 bas = yer(d, INSTANCE_CUSTOM.x, z);
	vec3 arka = yer(d, INSTANCE_CUSTOM.x, max(0.0, z - 0.05 - 0.5 * INSTANCE_CUSTOM.w));
	vec3 kam = INV_VIEW_MATRIX[3].xyz;
	vec3 boy = bas - arka;
	float uz = length(boy);
	vec3 yon = uz > 0.001 ? boy / uz : vec3(0.0, 1.0, 0.0);
	vec3 yan = normalize(cross(yon, kam - bas) + vec3(1e-5));
	float w = max(en * (0.6 + 0.4 * INSTANCE_CUSTOM.w), length(kam - bas) * 0.0032);   // uzaktan da iki pikselden ince kalmaz
	vec3 p = mix(arka, bas + yon * w * 0.5, VERTEX.y) + yan * VERTEX.x * w;
	float k = z / son;
	float s = (1.0 - smoothstep(0.62, 1.0, k)) * step(t, son + 0.001);
	s *= mix(1.0, 0.35 + 0.65 * step(0.45, fract(sin(floor(t * 22.0) * 7.13 + INSTANCE_CUSTOM.z * 91.7) * 43.7)), parla * smoothstep(0.35, 0.6, k));
	vec3 r = pow(COLOR.rgb, vec3(2.2));   // renkler sRGB gelir
	renk = vec4(mix(vec3(1.0, 0.9, 0.75), r, smoothstep(0.0, 0.07, k)) * mix(3.0, 1.9, k), s);
	olcu = vec2(uz + w * 0.5, w);
	UV = vec2(VERTEX.x * 2.0, VERTEX.y);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p, 1.0);
	VERTEX = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	// yuvarlak parlak baş + incelen kuyruk
	float x = UV.x * 0.5 * olcu.y;
	float y = (1.0 - UV.y) * olcu.x - olcu.y * 0.5;
	float d = length(vec2(x, y)) / (olcu.y * 0.5);
	float bas = exp(-d * d * 3.2);
	float oz = exp(-d * d * 22.0);
	float iz = (1.0 - smoothstep(0.05, 0.42, abs(UV.x))) * UV.y * UV.y * hd_ken((y) - (0.0)) * 0.75;
	float a = max(bas * 0.8, iz);
	ALBEDO = renk.rgb + vec3(1.6, 1.5, 1.3) * oz;
	ALPHA = clamp(a * renk.a, 0.0, 1.0) * smoothstep(1.0, 0.75, abs(UV.x));
}
