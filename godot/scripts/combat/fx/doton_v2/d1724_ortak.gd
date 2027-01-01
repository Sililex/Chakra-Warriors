extends RefCounted
## Doton v2 kart 017-024 yardımcıları (yalnız bu kartların kendi dosyaları kullanır; teknik değil, kayıt bu adı bir jutsu sanmaz).
## Hazır efekt yok: yalnız zemine yatırma gölgelendiricisi (taş malzemesinin zemine serili eşi), zemin eğimine oturtma, savrulan parça
## hareketi (fizik gövdesi yok, her kare) ve uzaklığa göre azalan toz. Görünen her şekil tekniğin kendi Blender modelinden.

const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")

## Zemine serili taş / toprak (kırık çizgisi, yarık, çanak): köşeler her karede zemin ızgarasına yatırılır (zemin şekli değişmez);
## ışık bantları ortak taş malzemesiyle aynı (3 keskin bant, sahne ışığı). instance: sonum (A sırasıyla kesik kenarla), titre, kizar.
const YER_SH := """
shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform vec3 c0 : source_color = vec3(0.816, 0.635, 0.455);
uniform vec3 c1 : source_color = vec3(0.565, 0.4, 0.294);
uniform vec3 c2 : source_color = vec3(0.286, 0.212, 0.184);
uniform float zh[121];
uniform vec4 zg = vec4(0.0, 0.0, 1.0, 0.0);
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
instance uniform float titre = 0.0;
instance uniform float kizar = 0.0;
varying vec4 vc;
float zemin(vec2 w) {
	vec2 f = clamp((w - zg.xy) / zg.z, vec2(0.0), vec2(9.999));
	ivec2 i = ivec2(floor(f));
	vec2 u = f - vec2(i);
	float a = zh[i.y * 11 + i.x];
	float b = zh[i.y * 11 + i.x + 1];
	float c = zh[(i.y + 1) * 11 + i.x];
	float d = zh[(i.y + 1) * 11 + i.x + 1];
	return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}
void vertex() {
	vc = COLOR;
	if (zg.w > 0.5) {
		vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		VERTEX.y += zemin(wp.xz) / max(length(MODEL_MATRIX[1].xyz), 1e-3);
	}
	if (titre > 0.0) {
		float t = TIME * 61.0 + vc.b * 13.0 + evre;
		VERTEX += vec3(sin(t), cos(t * 1.3), sin(t * 0.7 + 1.0)) * titre * (0.3 + vc.r);
	}
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float d = vc.a - sonum * 1.02;
	if (sonum > 0.0) {
		float aw = max(fwidth(d), 1e-4);
		{ hd_k *= (hd_ken((d) - (-aw))); }
		ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
		
	}
	float w = clamp(fwidth(vc.g) * 0.75, 1e-4, 0.08);
	float sirt = smoothstep(0.62 - w, 0.62 + w, vc.g);
	float kok = 1.0 - smoothstep(0.18 - w, 0.18 + w, vc.r);
	ALBEDO = mix(c1, c2, kok * 0.85);
	ALBEDO = mix(ALBEDO, c0, sirt * 0.55);
	ROUGHNESS = 1.0;
	if (kizar > 0.0) { EMISSION = vec3(1.0, 0.45, 0.12) * 2.2 * sirt * kizar; }

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	vec3 b = mix(c2, c1, smoothstep(-0.12 - w, -0.12 + w, nl));
	b = mix(b, c0, smoothstep(0.48 - w, 0.48 + w, nl) * 0.85);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b / max(c1, vec3(0.02)) * 0.85;
}
"""
static var _sh: Shader


## Zemine serili malzeme (her atışın kendi ızgarası): at = kök (düğüm bu y'de, yalnız yaw dönük), yarim = ızgara yarı boyu (m)
static func yer_mat(aile, at: Vector3, yarim: float) -> ShaderMaterial:
	if _sh == null:
		_sh = Shader.new()
		_sh.code = Game.sh(O.tas_boyali(YER_SH))
	var r: Array = O.AILE.get(aile, O.AILE["T"]) if aile is String else aile
	var m := ShaderMaterial.new()
	m.shader = _sh
	for k in 3:
		m.set_shader_parameter("c%d" % k, Color(r[k]))
	var iz := izgara(at, yarim)
	m.set_shader_parameter("zh", iz[0])
	m.set_shader_parameter("zg", iz[1])
	return m


## Zemin yükseklik ızgarası (11x11, kök yüksekliğine göre)
static func izgara(at: Vector3, yarim: float) -> Array:
	const N := 11
	var hs := PackedFloat32Array()
	hs.resize(N * N)
	var hucre := yarim * 2.0 / (N - 1)
	for j in N:
		for i in N:
			var w := at + Vector3(-yarim + i * hucre, 1.5, -yarim + j * hucre)
			hs[j * N + i] = Game.jutsu_floor_at(w).y - at.y
	return [hs, Vector4(at.x - yarim, at.z - yarim, hucre, 1.0)]


## Zemine serili parça: kırpılmasın diye geniş sınır kutusu (köşeler gölgelendiricide yer değiştirir)
static func yer_mi(v: Dictionary, ad: String, mat: ShaderMaterial, kutu: float) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = (v.get("m", {}) as Dictionary).get(ad)
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.custom_aabb = AABB(Vector3(-kutu, -kutu, -kutu), Vector3(kutu, kutu, kutu) * 2.0)
	m.set_instance_shader_parameter("evre", randf() * 10.0)
	return m


## -Z = ileri, Y = zemin normali (dört köşe örneğinden); eğimde levha zemine yatar
static func zemin_baz(at: Vector3, ileri: Vector3, r := 1.5) -> Basis:
	var f := Vector3(ileri.x, 0.0, ileri.z)
	f = f.normalized() if f.length() > 0.01 else Vector3.FORWARD
	var s := f.cross(Vector3.UP).normalized()
	var a := Game.jutsu_floor_at(at + f * r + Vector3.UP)
	var b := Game.jutsu_floor_at(at - f * r + Vector3.UP)
	var c := Game.jutsu_floor_at(at + s * r + Vector3.UP)
	var d := Game.jutsu_floor_at(at - s * r + Vector3.UP)
	var n := (c - d).cross(a - b).normalized()
	if n.y < 0.0:
		n = -n
	if n.y < 0.6:
		n = Vector3.UP
	var z := -(f - n * f.dot(n)).normalized()
	return Basis(n.cross(z).normalized(), n, z)


## Yalnız eğim (yaw yok): Y ekseni zemin normaline yatar
static func egim_baz(at: Vector3, r := 1.0) -> Basis:
	var n := zemin_baz(at, Vector3.FORWARD, r).y
	return Basis(Quaternion(Vector3.UP, n)) if n.dot(Vector3.UP) < 0.9999 else Basis.IDENTITY


## Yatay yön tabanı (yalnız yaw): -Z = ileri
static func yaw_baz(ileri: Vector3) -> Basis:
	var f := Vector3(ileri.x, 0.0, ileri.z)
	f = f.normalized() if f.length() > 0.01 else Vector3.FORWARD
	return Basis.looking_at(f, Vector3.UP)


## Toz / ince kırıntı (opak iki tonlu yassı zerre): uzaklığa göre azalır (uzakta önce toz gider), bitince silinir
static func toz(at: Vector3, adet: int, r: float, yon: Vector3, ac: float, v0: float, v1: float, aile := "T", omur := 0.9, uzak := 0.0, yercekim := -6.0) -> void:
	if uzak > 70.0:
		return
	var n := adet if uzak < 25.0 else (adet / 2 if uzak < 45.0 else adet / 4)
	if n < 1:
		return
	var renk: Array = O.AILE.get(aile, O.AILE["T"])
	var p := O.toz(n, r, yon, ac, v0, v1, [renk[0], renk[1]], true, omur)
	(p.process_material as ParticleProcessMaterial).gravity = Vector3(0, yercekim, 0)
	O.sahne().add_child(p)
	p.global_position = at
	p.emitting = true
	p.get_tree().create_timer(omur + 0.3).timeout.connect(p.queue_free)


## Savrulan iri parça: her kare balistik (fizik gövdesi yok), kendi ekseninde döner; yere değince oturur, son 0.3 sn'de çözülür
static func parca(v: Dictionary, ad: String, mat: Material, p0: Vector3, hiz: Vector3, olcek: float, omur := 1.3, g := 22.0) -> void:
	var m := O.mi(v, ad, mat, {}, false)
	O.sahne().add_child(m)
	m.global_position = p0
	m.scale = Vector3.ONE * olcek
	var eks := Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)).normalized()
	var don := randf_range(6.0, 12.0)
	var b0 := Basis(eks, randf() * TAU)
	var dur := [false, p0, 0.0]
	O.surec(m, omur, func(x: float):
		if not dur[0]:
			var p := p0 + hiz * x + Vector3.DOWN * 0.5 * g * x * x
			var y := Game.terrain_height(p.x, p.z)
			if x > 0.12 and p.y < y + 0.12 * olcek and hiz.y - g * x < 0.0:
				p.y = y + 0.1 * olcek
				dur[0] = true
				dur[1] = p
				dur[2] = x
			m.global_position = p
			m.basis = (b0 * Basis(eks, don * x)).scaled(Vector3.ONE * olcek)
		m.set_instance_shader_parameter("sonum", clampf((x - (omur - 0.3)) / 0.3, 0.0, 1.0)))


## yumuşak adım (0..1)
static func ss(a: float, b: float, x: float) -> float:
	var u := clampf((x - a) / maxf(b - a, 1e-4), 0.0, 1.0)
	return u * u * (3.0 - 2.0 * u)


## geri sekmeli çıkış (0..1, aşar)
static func geri(a: float, b: float, x: float, k := 1.6) -> float:
	var u := clampf((x - a) / maxf(b - a, 1e-4), 0.0, 1.0) - 1.0
	return 1.0 + (k + 1.0) * u * u * u + k * u * u
