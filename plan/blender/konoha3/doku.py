"""K3 doku dizisi: 8 katman, 512, dikey serit."""
from PIL import Image
import os
T = 'D:/Naruto 3D Game/_tmp/sehir/tex/'; D = 'D:/Naruto 3D Game/godot/assets/world_bl/konoha2/'; KAT = ['plaster_hi', 'plaster', 'wood', 'flora_rock', 'metal_dark', 'roof_tile', 'concrete', 'duz']; s = Image.new('RGB', (512, 4096), 'white')
for i, k in enumerate(KAT):
    if os.path.exists(T + k + '.img'):
        q = Image.open(T + k + '.img'); print(k, q.size, q.mode); s.paste(q.convert('RGB').resize((512, 512), Image.LANCZOS), (0, i * 512))
s.save(D + 'k3_dizi.png')
open(D + 'k3_dizi.png.import', 'w', newline='\n').write('[remap]\n\nimporter="2d_array_texture"\ntype="CompressedTexture2DArray"\n\n[deps]\n\nsource_file="res://assets/world_bl/konoha2/k3_dizi.png"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=false\ncompress/lossy_quality=0.7\ncompress/uastc_level=0\ncompress/rdo_quality_loss=0.0\ncompress/hdr_compression=1\ncompress/channel_pack=0\nmipmaps/generate=true\nmipmaps/limit=-1\nslices/horizontal=1\nslices/vertical=8\n')
SH = '''shader_type spatial;
%s// Konoha ev seti: ev başına tek çizim. UV2.x = doku katmanı, 1 - UV2.y = çatı parlaklığı (0: çatı değil). Boya: x çatı, y sıva (0 = modelin kendi rengi).
uniform sampler2DArray dizi : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
instance uniform vec4 boya = vec4(0.0);
varying flat vec2 v_b;
varying flat vec3 v_ton;
const vec3 CATI[8] = { vec3(1.0), vec3(0.80, 0.19, 0.05), vec3(0.62, 0.06, 0.04), vec3(0.10, 0.36, 0.17), vec3(0.13, 0.29, 0.49), vec3(0.72, 0.46, 0.06), vec3(0.10, 0.30, 0.33), vec3(0.34, 0.16, 0.08) };
const vec3 SIVA[6] = { vec3(1.0), vec3(1.04, 1.0, 0.90), vec3(1.05, 0.95, 0.74), vec3(0.90, 0.98, 1.05), vec3(1.05, 0.90, 0.80), vec3(0.93, 1.0, 0.88) };
// gece pencere ışığı: bina bina, kat kat değişen sıcak ışık (bazı odalar karanlık); pencere kaydı ve çerçeve koyu kalır
global uniform float g_night;
varying vec3 v_yer;
varying flat float v_toh;
// 2026-12-21 kullanıcı: "tüm lambalar yanıyor, doğal dağıt": oda başına zar (kat 2.8 m x 2.4 m hücre). Odaların ~%60'ı karanlık
// (ışık hiç yok), yananlar kendi parlaklığında, birkaçı soğuk tonlu (lamba farkı). Eskiden her pencere en az %12 yanıyor,
// parlaklık duvar boyunca kayan dalgayla değiştiği için tek pencere yarım yanıyordu.
float hsh(vec3 c) { return fract(sin(dot(c, vec3(12.9898, 78.233, 37.719)) + v_toh * 91.7) * 43758.5453); }
vec3 pencere_isik(vec2 k) {
	vec3 oda_c = floor(vec3(v_yer.x / 2.4, v_yer.y / 2.8, v_yer.z / 2.4));
	float z = hsh(oda_c);
	float yan = step(0.6, z);
	float guc = mix(0.55, 1.0, fract(z * 7.31));
	vec3 ton = mix(vec3(1.0, 0.66, 0.30), vec3(0.85, 0.82, 0.7), step(0.9, fract(z * 13.7)));
	return ton * yan * guc * g_night;
}
void vertex() {
	v_yer = VERTEX;
	v_toh = fract(sin(dot(MODEL_MATRIX[3].xz, vec2(0.129, 0.782))) * 437.58);
	vec4 b = INSTANCE_CUSTOM.w > 0.5 ? INSTANCE_CUSTOM : boya;
	v_b = b.xy;
}
void fragment() {
	vec3 c = COLOR.rgb;
	int k = int(v_b.x + 0.5);
	int s = int(v_b.y + 0.5);
	float ct = 1.0 - UV2.y;
	float ly = floor(UV2.x * 8.0);
	if (ct > 0.05 && k > 0 && k < 8) {
		c = CATI[k] * ct;
	}
	if (ly < 1.5 && s > 0 && s < 6) {
		c *= SIVA[s];
	}
	ALBEDO = texture(dizi, vec3(UV, ly)).rgb * c;
	if (ly > 6.5 && (COLOR.b > COLOR.r * 1.6 || (COLOR.r > 0.88 && COLOR.g > 0.8 && COLOR.b < 0.72))) {   // cam + kâğıt pencere
		EMISSION = 1.5 * pencere_isik(vec2(0.25));
	}
	ROUGHNESS = 0.92;
	SPECULAR = 0.25;
}
'''
for n, r in (('k3', ''), ('k3_yikik', 'render_mode cull_disabled;\n')):
    open(D + n + '.gdshader', 'w', encoding='utf8', newline='\n').write(SH % r)
    m = n.replace('k3', 'K3'); open(D + m + '.tres', 'w', encoding='utf8', newline='\n').write('[gd_resource type="ShaderMaterial" load_steps=3 format=3]\n\n[ext_resource type="Shader" path="res://assets/world_bl/konoha2/%s.gdshader" id="1"]\n[ext_resource type="Texture2DArray" path="res://assets/world_bl/konoha2/k3_dizi.png" id="2"]\n\n[resource]\nresource_name = "%s"\nshader = ExtResource("1")\nshader_parameter/dizi = ExtResource("2")\n' % (n, m))
