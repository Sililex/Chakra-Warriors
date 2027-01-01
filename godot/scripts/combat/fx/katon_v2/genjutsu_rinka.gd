extends RefCounted
## Genjutsu: Rinka v2 (Katon rehberi kart 30, palet I): hedefin çevresinde yanlış perspektifle salınan hayalî ateşler.
## Oynanış eskisiyle birebir (katon_g10.rinka): menzil 18, meşguliyet 0.6, "cast" hareketi 1.2, hedef yoksa biter,
## hedef 3.0 sn sersem + "Korku!" yazısı.
## Görsel: plan/blender/katon/v2/genjutsu_rinka.py → data/fx_genjutsu_rinka.bin. Alev uçları TERS (aşağı akar); halka iki kez çizilir:
## seyrek (alfa kesmeli) dolgu + yarım faz kaymış ayrık kontur. Sersemlik biterken iki kontur tek çizgiye oturup silinir.
## Yanılsama olduğu için gerçek yanık izi, ışık, köz ve fazladan hasar YOK.

const ID := "genjutsu_rinka"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
const SURE := 3.0   # sersemlik süresi (eski kayıt)

const YAN_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// palet I: açık şeftali, kızıl, koyu mor
uniform vec3 c0 : source_color = vec3(1.0, 0.827, 0.604);
uniform vec3 c1 : source_color = vec3(0.855, 0.278, 0.259);
uniform vec3 c2 : source_color = vec3(0.325, 0.129, 0.247);
instance uniform float sonum = 0.0;    // 0 tam, 1 silindi
instance uniform float kontur = 0.0;   // 0 seyrek dolgu, 1 yalnız dış hat
instance uniform float evre = 0.0;
varying vec3 vc;

float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	vc = COLOR.rgb;
	float t = TIME + vc.g * 7.0 + evre;
	float r = vc.r;
	// ters akış: yüzey dalgası yukarıdan aşağı iner; uçlar aşağıda yana salınır (gerçek alevin tersi)
	float n = n3(VERTEX * 2.5 + vec3(0.0, t * 2.2, 0.0)) - 0.5;
	VERTEX += NORMAL * n * 0.07 * (0.3 + r);
	VERTEX.x += sin(t * 5.0 + r * 4.0) * 0.12 * r * r;
	VERTEX.z += cos(t * 4.1 + r * 3.0) * 0.12 * r * r;
	VERTEX.y -= (0.5 + 0.5 * sin(t * 3.0)) * 0.15 * r * r;   // uç aşağı damlar
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = TIME + vc.g * 7.0 + evre;
	float r = vc.r;
	float yirt = n3(vec3(UV.x * 6.0 + t * 2.5, UV.y * 8.0, vc.g * 5.0));
	{ hd_k *= (hd_ken((yirt) - (r * r * 0.5 - 0.2 + sonum * 1.25))); }
	float fr = 1.0 - abs(dot(normalize(NORMAL), normalize(VIEW)));
	if (kontur > 0.5) {
		// ayrık dış hat: yalnız sınır şeridi
		{ hd_k *= (hd_ken((fr) - (0.78))); }
		ALBEDO = c0 * 1.1;
	} else {
		// iç hat keskin; iç dolgu düşük örtü (ekran deseni alfa kesmesi; saydam katman yok)
		if (fr > 0.82) {
			ALBEDO = c0;
		} else {
			vec2 q = floor(FRAGCOORD.xy);
			{ hd_k *= (0.34); }
			float lek = n3(vec3(UV.x * 4.0 + t * 1.6, UV.y * 5.0, vc.g * 9.0));
			float ton = vc.b + (lek - 0.5) * 0.4 - r * 0.4 + 0.1;
			ALBEDO = mix(mix(c2, c1, hd_ken((ton) - (0.3))), c0, hd_ken((ton) - (0.55)));
		}
	}
	if (hd_k < 0.5) { discard; }
}
"""

static var _m: ShaderMaterial = null


static func _mat() -> ShaderMaterial:
	if _m == null:
		var sh := Shader.new()
		sh.code = Game.sh(YAN_SH)
		_m = ShaderMaterial.new()
		_m.shader = sh
	return _m


## Mühürden sonra: göz hizasında çok kısa çift görüntü (baş ve omuz sakin); boğuk ton
static func form(pj, c: Node3D, rt: float) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	O.yukle(ID)
	pj.after(maxf(0.0, rt - 0.18), func():
		var c_l0: Node3D = __cw.get_ref()
		if not pj.live(c_l0):
			return
		var v := O.yukle(ID)
		if v.is_empty():
			return
		var boy := float(c_l0.get("height")) if c_l0.get("height") != null else 1.8
		var goz: Vector3 = c_l0.global_position + Vector3.UP * boy * 0.93 + c_l0.face_dir() * 0.14
		var kok := Node3D.new()
		O.sahne().add_child(kok)
		kok.global_position = goz
		kok.look_at(goz + c_l0.face_dir(), Vector3.UP)
		var a := O.mi(v, "cift", _mat(), {"kontur": 1.0})
		var b := O.mi(v, "cift", _mat(), {"kontur": 1.0})
		kok.add_child(a)
		kok.add_child(b)
		O.surec(kok, 0.22, func(x: float):
			b.position = Vector3(0.035 * sin(x * 30.0), 0.02, 0.0)   # ikinci görüntü kayar
			a.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.1, 0.0, 1.0))
			b.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.1, 0.0, 1.0)))
		Sfx.play("genjutsu", c_l0.global_position, 0.7, 0.35))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.6)
	pj.anim(c, "cast", 1.2)
	if tt == null:
		return
	var v := O.yukle(ID)
	if not v.is_empty():
		_yanilsama(pj, c, tt, v)
	# --- oynanış (eski kayıttan birebir)
	pj.st(tt, "stun", 3.0)
	Combat.popup_text(tt.global_position + Vector3.UP * 2.4, "Korku!", Color(1, 0.6, 0.2))
	Sfx.play("fire", tt.global_position, 0.6)
	Sfx.play("roar", tt.global_position, 1.2)


## Hedefin çevresinde ters akan halka: hedefe bağlı (öldüğünde / silindiğinde kendiliğinden gider); ayak sabit, halka eğik salınır
static func _yanilsama(pj, c: Node3D, tt: Node3D, v: Dictionary) -> void:
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var boy := float(tt.get("height")) if tt.get("height") != null else 1.8
	var s := boy / 1.8
	var uzak := O.kamera_uzak(tt.global_position)
	var kok := Node3D.new()
	tt.add_child(kok)
	kok.position = Vector3.ZERO
	var ev := randf() * 10.0
	var dolgu := O.mi(v, "halka", _mat(), {"kontur": 0.0})
	dolgu.set_instance_shader_parameter("evre", ev)
	kok.add_child(dolgu)
	var hat: MeshInstance3D = null
	if uzak < 45.0:   # uzakta yalnız ana şekil
		hat = O.mi(v, "halka", _mat(), {"kontur": 1.0})
		hat.set_instance_shader_parameter("evre", ev + PI)   # yarım faz kayık ikinci kontur
		kok.add_child(hat)
	kok.scale = Vector3.ONE * 0.01
	Sfx.play("genjutsu", tt.global_position, 0.55, 0.6)
	O.surec(kok, SURE, func(x: float):
		var acil := clampf(x / 0.35, 0.0, 1.0)
		acil = 1.0 - pow(1.0 - acil, 3.0)
		var son := clampf((x - (SURE - 0.45)) / 0.45, 0.0, 1.0)
		# yanlış perspektif: halka bir yana yatıp öbür yana döner, boyu ve eni ters yönde nefes alır
		var w := sin(x * 2.3)
		kok.rotation = Vector3(0.22 * w, x * 0.35, 0.18 * cos(x * 1.7))
		kok.scale = Vector3(1.0 + 0.14 * w, 1.0 - 0.12 * w, 1.0 + 0.14 * w) * s * maxf(0.01, acil)
		if hat:
			# kontur yarım faz kaymış: dolgudan ayrık durur, bitişte tek çizgiye oturur
			var ay := 0.09 * (1.0 - son)
			hat.position = Vector3(ay * sin(x * 4.0), 0.05 * (1.0 - son), ay * cos(x * 4.0))
			hat.scale = Vector3.ONE * (1.0 + 0.05 * (1.0 - son))
			hat.set_instance_shader_parameter("sonum", clampf((son - 0.55) / 0.45, 0.0, 1.0))
		dolgu.set_instance_shader_parameter("sonum", clampf(son / 0.6, 0.0, 1.0)))
	# uzaktan ters yankı
	pj.after(0.5, func():
		var tt_l1: Node3D = __ttw.get_ref()
		if is_instance_valid(tt_l1):
			Sfx.play("genjutsu", tt_l1.global_position, 0.4, 0.35))
