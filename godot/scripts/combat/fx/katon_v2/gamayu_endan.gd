extends RefCounted
## Katon: Gamayu Endan v2 (Katon rehberi kart 50, palet Y): geniş, ağır ve yapışkan tek yağ nehri.
## Oynanış eskisiyle birebir (katon_g1.gamayu): meşguliyet 1.8; kurbağa (tek çağrı, eski çağrı mührüyle) kullanıcının yanında belirir,
## 0.3 sn'de yağ tükürür; 0.75 sn'de kullanıcı ateşler: 30 m koni vuruş (2.4 güç, savurma 14, ağır, yanık 5), üç yanan yer (8/15/22 m, 6 sn),
## 2.2 sn'de kurbağa küçülüp gider. Görsel: plan/blender/katon/v2/gamayu_endan.py → data/fx_gamayu_endan.bin.
## Kurbağanın ağzından kalın yağ akışı yere iner, gölcük açılır; kullanıcının alevi kesişim noktasına gider; koyu kehribar alt kat
## araziye yaslanarak öne yayılır (uzunluk gerçek temasla sınırlı: duvar / dik yamaçta durur, kırpılır, doku sıkışmaz), üstte ince sarı
## yarıklar akıntı boyunca tutuşur. Engelde yağ iki kola ayrılıp kıvrılır; etkin bölgede küçük yanma adaları kalır, yakıt bitince söner.

const ID := "gamayu_endan"
const BOYA := {
	"yag": [Vector3(0.13, 0.035, 0.008), Vector3(1, 0.27, 0.02), Vector3(2.3, 1, 0.07), Vector3(4.6, 3.6, 1), {"sik": Vector2(1, 4), "kontrast": 1.8, "yirt": 0.5, "delik": 0.05, "kontur": 0.14}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const KU := preload("res://scripts/combat/fx/kuchi_fx.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
const PANIM := {"base": "breath", "bl": "k_gamayu_endan", "pre": 0.7, "post": 0.8, "kendi": true}
const H := 8.0
const BOY := 30.0          # nehir modelinin dünya ölçeği (m); kısalınca ölçek değişmez, uç kırpılır
const PAL := ["FFF7CE", "FFD35D", "FFB21C", "FF7214", "BA5A19", "542A1D"]
const ISIK := Color(1.0, 0.62, 0.25)

## zemine yatırma: nehir boyunca 25 x yana 5 yükseklik (model birimi); yerel x -0.2..0.2, akış 0..1 (-z)
const ZEMIN_GLSL := """
uniform float zh[125];
uniform float zon = 0.0;
float zemin(vec2 q) {
	vec2 f = clamp(vec2((q.x + 0.2) / 0.1, q.y * 24.0), vec2(0.0), vec2(3.999, 23.999));
	ivec2 i = ivec2(floor(f));
	vec2 u = f - vec2(i);
	float a = zh[i.y * 5 + i.x];
	float b = zh[i.y * 5 + i.x + 1];
	float c = zh[(i.y + 1) * 5 + i.x];
	float d = zh[(i.y + 1) * 5 + i.x + 1];
	return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
"""

## yağ (alt kat, yağ akışı, gölcük, kollar): sahne ışığı alan koyu kehribar; ısındıkça kehribar damarlar akkor
const YAG_SH := """
shader_type spatial;
render_mode cull_disabled, diffuse_toon, specular_toon;
uniform vec3 koyu : source_color = vec3(0.329, 0.165, 0.114);
uniform vec3 kehribar : source_color = vec3(0.729, 0.353, 0.098);
uniform vec3 sari : source_color = vec3(1.0, 0.827, 0.365);
instance uniform float on = 2.0;      // yağın öne ulaştığı yer (akış 0..1)
instance uniform float boy = 2.0;     // gerçek temas sınırı (akış 0..1): ötesi kırpılır
instance uniform float isi = 0.0;     // 0 soğuk yağ, 1 yanan yağ
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
""" + ZEMIN_GLSL + """
varying vec3 lp;
void vertex() {
	lp = VERTEX;
	float ak = -VERTEX.z;
	VERTEX.y += sin(TIME * 2.6 + ak * 40.0 + evre) * 0.0012 * zon;   // ağır, yapışkan kabarma
	VERTEX.y += (zemin(vec2(VERTEX.x, ak)) + 0.0015) * zon;
}
void fragment() {
	float ak = -lp.z;
	float n = n3(vec3(lp.x * 90.0, ak * 60.0, evre));
	float kenar = min(on, boy) - ak + (n - 0.5) * 0.02;
	if (kenar < 0.0) { discard; }
	if (h3(vec3(floor(UV * vec2(30.0, 60.0)), evre)) < sonum) { discard; }
	float akim = n3(vec3(lp.x * 50.0, ak * 14.0 - TIME * 0.5, evre * 3.0));
	vec3 col = koyu;
	vec3 em = vec3(0.0);
	if (akim > 0.6 || kenar < 0.008) { col = kehribar; em = kehribar * 0.6 * isi; }
	if (akim > 0.74 && isi > 0.3) { col = sari; em = sari * 0.9 * isi; }
	ALBEDO = col;
	EMISSION = em;
	ROUGHNESS = 0.35;
}
"""

## üst kat (yarıklar + yarıklardan kalkan diller): ışıksız bantlı alev; tutuşma cephesi akış boyunca ilerler
const UST_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 c0 : source_color = vec3(1.0, 0.969, 0.808);
uniform vec3 c1 : source_color = vec3(1.0, 0.827, 0.365);
uniform vec3 c2 : source_color = vec3(1.0, 0.698, 0.110);
uniform vec3 c3 : source_color = vec3(1.0, 0.447, 0.078);
uniform vec3 c4 : source_color = vec3(0.729, 0.353, 0.098);
instance uniform float tutus = 0.0;   // tutuşma cephesi (akış 0..1)
instance uniform float boy = 2.0;
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
""" + ZEMIN_GLSL + """
varying vec3 vc;
varying vec3 lp;
void vertex() {
	vc = COLOR.rgb;
	lp = VERTEX;
	float ak = -VERTEX.z;
	float r = vc.r;
	float buy = clamp((tutus - ak) * 10.0, 0.0, 1.0) * (1.0 - sonum * 0.7);   // diller cephenin ardında boy atar
	VERTEX.y = mix(0.006, VERTEX.y, buy);
	VERTEX.x += sin(TIME * 8.0 + vc.g * 20.0 + ak * 30.0) * 0.004 * r * r * buy;
	VERTEX.y += (zemin(vec2(VERTEX.x, ak)) + 0.0015) * zon;
}
void fragment() {
	float ak = -lp.z;
	float r = vc.r;
	if (ak > min(tutus, boy)) { discard; }
	float n = n3(vec3(UV.y * 5.0 + vc.g * 9.0, r * 7.0 - TIME * 3.0, ak * 20.0));
	if (n < r * r * 0.55 - 0.2 + sonum * 1.25) { discard; }
	float ton = vc.b + (n - 0.5) * 0.35 - r * 0.4 + 0.15;
	if (vc.b > 0.9) { ton = 0.95 - step(0.72, fract(ak * 70.0 - TIME * 1.5 + vc.g * 3.0)) * 0.3; }   // yarık: akıntı boyunca titrek sarı
	vec3 col = c4;
	if (ton > 0.35) { col = c3; }
	if (ton > 0.5) { col = c2; }
	if (ton > 0.66) { col = c1; }
	if (ton > 0.82) { col = c0 * 1.1; }
	ALBEDO = col;
}
"""
static var _sh := {}


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.8)
	var d = pj.fwd(c, t)
	var side = d.cross(Vector3.UP).normalized()
	var toad_at = pj.gp(c.global_position - d * 1.5 + side * 6.0)
	var yon = atan2(-d.x, -d.z)
	KU.muhur(pj, toad_at, yon, 4.0, 0.2, 1.4)   # kurbağa sözleşmesi: eski çağrı mührü (tek çağrı)
	pj.shake(0.3)
	var kb: Array = KU.yaratik(pj, "toad_boss", H, toad_at, yon)
	var toad: Node3D = kb[0]
	var __toadw = O.zb(toad)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	toad.scale = Vector3.ONE * 0.1
	toad.create_tween().tween_property(toad, "scale", Vector3.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var ap: AnimationPlayer = kb[1]
	if ap.has_animation("sk_gamayudan"):
		ap.play("sk_gamayudan", 0.1, 2.2)
	var land = Game.jutsu_floor_at(c.global_position + d * 6.0)
	var yg := {}
	pj.after(0.3, func():
		var toad_l0: Node3D = __toadw.get_ref()
		if not is_instance_valid(toad_l0):
			return
		var ag = toad_at + Vector3.UP * H * 0.52 + d * H * 0.34
		yg.merge(_yag(v, ag, land, d, O.kamera_uzak(land)))
		Sfx.play("water", toad_at, 0.5))   # kalın sıvı şapırtısı
	pj.after(0.75, func():
		var c_l1: Node3D = __cw.get_ref()
		if not pj.live(c_l1):
			return
		pj.anim(c_l1, "push", 1.3)
		var mo = KA.agiz(pj, c_l1)
		var uzak := O.kamera_uzak(c_l1.global_position + d * 12.0)
		_agiz_alevi(v, mo, land + Vector3.UP * 0.4, uzak)
		_nehir(pj, v, c_l1, d, yg, uzak)
		Combat.hit_zone(c_l1, c_l1.global_position, d, 30.0, 34.0, 5.0, pj.inf(c_l1, ID, 2.4, {"knock": 14.0, "kind": "heavy", "element": "katon", "burn": 5.0}))
		for k in 3:
			var y = c_l1.global_position + d * (8.0 + k * 7.0)
			GroundFX.add(y, "burning", 5.5, 6.0, c_l1)
			pj.after(0.3 + 0.12 * k, func():
				_ada(v, pj.gp(y), k, uzak)
				_iz(v, pj.gp(y), 11.0, 14.0))
		pj.shake(1.2)
		Sfx.play("fire", c_l1.global_position, 0.5))   # uzun tutuşma
	pj.after(2.2, func():
		var toad_l3: Node3D = __toadw.get_ref()
		if is_instance_valid(toad_l3):
			var xt = toad_l3.create_tween()
			xt.tween_property(toad_l3, "scale", Vector3.ONE * 0.1, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
			xt.tween_callback(toad_l3.queue_free))


static func _shader(ad: String, kod: String) -> Shader:
	if not _sh.has(ad):
		var s := Shader.new()
		s.code = Game.sh(kod)
		_sh[ad] = s
	return _sh[ad]


static func _mi(v: Dictionary, ad: String, mat: Material) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = (v["m"] as Dictionary)[ad]
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.set_instance_shader_parameter("evre", randf() * 10.0)
	return m


static func _yon_bazi(ileri: Vector3) -> Basis:
	var f := Vector3(ileri.x, 0.0, ileri.z)
	if f.length() < 0.01:
		f = Vector3.FORWARD
	return Basis.looking_at(f.normalized(), Vector3.UP)


## 0.3 sn: kurbağanın ağzından yere inen kalın yağ akışı (0.22 sn'de yere ulaşır) + inişte açılan gölcük
static func _yag(v: Dictionary, ag: Vector3, land: Vector3, d: Vector3, uzak: float) -> Dictionary:
	var mat := ShaderMaterial.new()
	mat.shader = _shader("yag", YAG_SH)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = ag
	var yat := Vector3(land.x - ag.x, 0.0, land.z - ag.z)
	var dus := maxf(ag.y - land.y, 0.5)
	var akis := _mi(v, "yag", mat)
	kok.add_child(akis)
	akis.basis = _yon_bazi(yat if yat.length() > 0.3 else d).scaled(Vector3(9.0, dus, maxf(yat.length(), 0.5)))
	akis.custom_aabb = AABB(Vector3(-1, -2, -2), Vector3(2, 3, 3))
	var gol := _mi(v, "gol", mat)
	var __golw = O.zb(gol)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	O.sahne().add_child(gol)
	gol.global_position = land + Vector3.UP * 0.05
	gol.scale = Vector3.ONE * 0.2
	gol.visible = false
	O.surec(kok, 1.6, func(x: float):
		var gol_l0 = __golw.get_ref()
		akis.set_instance_shader_parameter("on", clampf(x / 0.22, 0.0, 1.0) * 1.05)
		akis.set_instance_shader_parameter("sonum", clampf((x - 1.1) / 0.5, 0.0, 1.0))   # ateşlenince akış kopar
		if x > 0.2 and is_instance_valid(gol_l0):
			gol_l0.visible = true
			gol_l0.scale = Vector3.ONE * lerpf(0.3, 2.6, 1.0 - pow(1.0 - clampf((x - 0.2) / 0.45, 0.0, 1.0), 2.0))
		if x > 0.45 and is_instance_valid(gol_l0):
			gol_l0.set_instance_shader_parameter("isi", clampf((x - 0.45) / 0.2, 0.0, 1.0)))
	if uzak < 35.0:
		var kz := O.kor(8 if uzak < 20.0 else 4, 0.6, Vector3.UP, 70.0, 1.0, 3.0, true, false)
		O.sahne().add_child(kz)
		kz.global_position = land + Vector3.UP * 0.2
		kz.get_tree().create_timer(1.0).timeout.connect(kz.queue_free)
	return {"gol": gol}


## kullanıcının alevi: ağızdan kesişim noktasına (yağın yere indiği yer) giden kısa akış
static func _agiz_alevi(v: Dictionary, mo: Vector3, hedef: Vector3, uzak: float) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = mo
	var yol := hedef - mo
	var m := O.mi(v, "agiz_alev", _boya("yag"), {"akis": 6.0, "salinim": 0.08})
	kok.add_child(m)
	var b := Basis.looking_at(yol.normalized() if yol.length() > 0.1 else Vector3.FORWARD, Vector3.UP if absf(yol.normalized().y) < 0.95 else Vector3.RIGHT)
	m.basis = b.scaled(Vector3(5.0, 5.0, maxf(yol.length(), 1.0)))
	var l := O.isik(kok, 5.0, 16.0, ISIK)
	if l:
		l.position = yol * 0.6
	O.surec(kok, 0.85, func(x: float):
		m.set_instance_shader_parameter("sonum", clampf((x - 0.55) / 0.3, 0.0, 1.0))
		m.set_instance_shader_parameter("ton_kay", 0.25 * (1.0 - x / 0.85))
		if l:
			l.light_energy = 5.0 * (1.0 - x / 0.85))
	if uzak < 30.0:
		var kz := O.kor(10, 0.4, yol.normalized(), 25.0, 4.0, 9.0, true, true)
		kok.add_child(kz)


## Yağ nehri: gerçek temasla sınırlı uzunluk, araziye yaslanan alt kat, akıntı boyunca tutuşan yarıklar, engelde iki kol
static func _nehir(pj, v: Dictionary, c: Node3D, d: Vector3, yg: Dictionary, uzak: float) -> void:
	var r0: Vector3 = pj.gp(c.global_position + d * 1.5)
	var df := Vector3(d.x, 0.0, d.z).normalized()
	var L := _temas(c, r0, df)
	var engel: bool = L < BOY - 0.5
	var bas := _yon_bazi(df)
	# zemin ızgarası (model birimi): modelin yerel x ekseni boyunca dünyadan ölçülür
	var hs := PackedFloat32Array()
	hs.resize(125)
	var xax: Vector3 = bas.x
	for j in 25:
		for i in 5:
			var w: Vector3 = r0 + df * (j / 24.0 * BOY) + xax * ((-0.2 + i * 0.1) * BOY) + Vector3.UP * 2.0
			hs[j * 5 + i] = (Game.jutsu_floor_at(w).y - r0.y) / BOY
	var alt_m := ShaderMaterial.new()
	alt_m.shader = _shader("yag", YAG_SH)
	alt_m.set_shader_parameter("zh", hs)
	alt_m.set_shader_parameter("zon", 1.0)
	var ust_m := ShaderMaterial.new()
	ust_m.shader = _shader("ust", UST_SH)
	ust_m.set_shader_parameter("zh", hs)
	ust_m.set_shader_parameter("zon", 1.0)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = r0
	kok.basis = bas
	var oran := L / BOY
	var alt := _mi(v, "nehir_alt", alt_m)
	var ust: MeshInstance3D = null
	var parca := [alt]
	if uzak < 90.0:
		ust = _mi(v, "nehir_ust", ust_m)
		parca.append(ust)
	for m in parca:
		kok.add_child(m)
		m.scale = Vector3.ONE * BOY   # ölçek sabit: kısalınca kırpılır, doku sıkışmaz
		m.custom_aabb = AABB(Vector3(-0.25, -0.3, -1.05), Vector3(0.5, 0.6, 1.1))
		m.set_instance_shader_parameter("boy", oran)
	alt.set_instance_shader_parameter("on", 0.0)
	alt.set_instance_shader_parameter("isi", 1.0)
	if ust:
		ust.set_instance_shader_parameter("tutus", 0.0)
	var kol: MeshInstance3D = null
	var __kolw = O.zb(kol)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if engel:
		kol = _mi(v, "kol", ShaderMaterial.new())
		__kolw = O.zb(kol)
		(kol.material_override as ShaderMaterial).shader = _shader("yag", YAG_SH)
		O.sahne().add_child(kol)
		kol.global_position = pj.gp(r0 + df * (L - 0.6)) + Vector3.UP * 0.06
		kol.basis = bas
		kol.scale = Vector3.ONE * 0.1
		kol.visible = false
		kol.set_instance_shader_parameter("isi", 1.0)
	var orta := Node3D.new()
	kok.add_child(orta)
	orta.position = Vector3(0, 3.0, -L * 0.5)
	var l := O.isik(orta, 8.0, 28.0, ISIK)
	if uzak < 40.0:
		var kz := O.kor(40 if uzak < 20.0 else 16, 2.5, Vector3.UP + df * 0.8, 45.0, 3.0, 11.0, true, true)
		O.sahne().add_child(kz)
		kz.global_position = r0 + df * minf(12.5, L * 0.6) + Vector3.UP * 1.5
		kz.get_tree().create_timer(1.6).timeout.connect(kz.queue_free)
	var gol: Node3D = yg.get("gol")
	var __golw = O.zb(gol)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	const ON := 0.45      # yağ seli öne yayılır
	const SON := 6.8
	O.surec(kok, SON, func(x: float):
		var gol_l0: Node3D = __golw.get_ref()
		var kol_l0: MeshInstance3D = __kolw.get_ref()
		var on := clampf(x / ON, 0.0, 1.0)
		on = 1.0 - pow(1.0 - on, 1.6)
		var yanis := 1.0 - clampf((x - 5.0) / 1.0, 0.0, 1.0)   # yakıt biter: diller söner, yağ kararır
		alt.set_instance_shader_parameter("on", on)
		alt.set_instance_shader_parameter("isi", yanis)
		alt.set_instance_shader_parameter("sonum", clampf((x - 6.0) / 0.8, 0.0, 1.0))
		if ust:
			ust.set_instance_shader_parameter("tutus", clampf((x - 0.08) / ON, 0.0, 1.0) * 1.02)
			ust.set_instance_shader_parameter("sonum", 1.0 - yanis)
		if kol_l0 and is_instance_valid(kol_l0) and x > ON * oran:
			kol_l0.visible = true
			var k := clampf((x - ON * oran) / 0.35, 0.0, 1.0)
			kol_l0.scale = Vector3.ONE * lerpf(1.0, 8.0, 1.0 - pow(1.0 - k, 2.0))
			kol_l0.set_instance_shader_parameter("isi", yanis)
			kol_l0.set_instance_shader_parameter("sonum", clampf((x - 6.0) / 0.8, 0.0, 1.0))
		if gol_l0 and is_instance_valid(gol_l0):
			gol_l0.set_instance_shader_parameter("isi", yanis)
			gol_l0.set_instance_shader_parameter("sonum", clampf((x - 6.0) / 0.8, 0.0, 1.0))
		if l:
			l.light_energy = 8.0 * yanis * (0.9 + 0.1 * sin(x * 23.0)))
	kok.tree_exiting.connect(func():
		var gol_l1: Node3D = __golw.get_ref()
		var kol_l1: MeshInstance3D = __kolw.get_ref()
		if kol_l1 and is_instance_valid(kol_l1):
			kol_l1.queue_free()
		if gol_l1 and is_instance_valid(gol_l1):
			gol_l1.queue_free())
	Sfx.play("fire", r0 + df * L * 0.5, 0.6, 0.7)


## Gerçek temas: önde duvar / kaya (dünya katmanı) ya da dik yamaç varsa nehir orada durur
static func _temas(c: Node3D, r0: Vector3, df: Vector3) -> float:
	var L := BOY
	var ss: PhysicsDirectSpaceState3D = c.get_world_3d().direct_space_state if c.is_inside_tree() else null
	if ss:
		var bas0 := r0 + Vector3.UP * 0.8
		var q := PhysicsRayQueryParameters3D.create(bas0, bas0 + df * BOY, 1)
		q.collide_with_areas = false
		var h := ss.intersect_ray(q)
		if not h.is_empty() and not (h["collider"] is CharacterBody3D):
			L = maxf(3.0, bas0.distance_to(h["position"]))
	var onceki := r0.y
	var s := 1.25
	while s < L:
		var y := Game.jutsu_floor_at(r0 + df * s + Vector3.UP * 2.0).y
		if y - onceki > 1.6:   # yağ dik yamaca tırmanmaz
			return maxf(3.0, s - 0.6)
		onceki = y
		s += 1.25
	return L


## etkin bölgede kalan küçük yanma adası: yanan yer bitince (6 sn) söner
static func _ada(v: Dictionary, p: Vector3, k: int, uzak: float) -> void:
	if uzak > 90.0:
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	kok.rotation.y = randf() * TAU
	var m := O.mi(v, "ada%d" % (k % 2), _boya("yag"), {"salinim": 0.12, "akis": 3.0})
	kok.add_child(m)
	m.scale = Vector3.ONE * 4.0
	O.surec(kok, 5.7, func(x: float):
		m.scale = Vector3.ONE * 4.0 * (0.4 + 0.6 * clampf(x / 0.3, 0.0, 1.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 4.9) / 0.8, 0.0, 1.0))
		m.set_instance_shader_parameter("isi", 1.0 - 0.5 * clampf((x - 3.5) / 1.5, 0.0, 1.0)))


## yanmış yağ lekesi (savaş suyu varsa leke yerine su buharlaşır)
static func _iz(v: Dictionary, at: Vector3, boy: float, sure: float) -> void:
	var r := boy * 0.5
	if not SavasSuyu.hepsi.is_empty() and SavasSuyu.buharlastir(at, r, r * r * 1.5) > 0.2:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v.get("t", {}) as Dictionary).get("iz")
	dc.size = Vector3(boy, 2.5, boy)
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.4
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(sure)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
