extends RefCounted
## Fūton: Ōkakeami v2 (Fūton rehberi kart 046, palet B): gökten alçalan geniş rüzgâr ağı; alandakileri yere bastırıp 3 sn kilitler.
## Oynanış eskisiyle birebir (futon_fx_c.futon_okakeami + _great_net): meşguliyet 1.0, hedef 30 m (yoksa 14 m ileri);
## 0.35 sn'de ağ iner, 0.3 sn sonra 8 m içindekilere bağ 3 sn + hasar 0.6 (savurmasız, hafif); 3 sn boyunca 0.4 sn'de bir hasar 0.15;
## sarsıntı 0.6.
## Görsel: plan/blender/futon/v2/futon_okakeami.py → data/fx_futon_okakeami.bin. Hedefin 12 m üstünde içe kıvrılan akım kolları toplanır;
## baklava gözlü ağ oradan iner: ORTASI önce sarkıp yere değer, köşeler ardından (bu dosyadaki ağ gölgelendiricisi, R = merkezden uzaklık);
## yere değince düğümlerde kısa toz kabarması, sonra gergin kenarlar; yakalananların üstüne kısa dikey bastırma çizgileri.
## İleri giden küçük ağdan (Kakeami) düşey baskıyla ayrılır.

const ID := "futon_okakeami"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const R := 8.0
const HOLD := 3.0
const YUK := 12.0

## Fūton akım şeridinin bu tekniğe özgü eşi: köşe R'si merkezden uzaklık → "cokus" ilerledikçe önce orta, sonra kenar iner
const AG_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.322, 0.494, 0.51);
uniform vec3 c1 : source_color = vec3(0.741, 0.91, 0.871);
uniform vec3 c2 : source_color = vec3(0.945, 1.0, 0.973);
instance uniform float sonum = 0.0;
instance uniform float cokus = 1.0;   // 0 tepede, 1 tamamen yerde
instance uniform float yuk = 0.0;     // tepe yüksekliği (yerel birim)
instance uniform float akis = 3.0;
instance uniform float bosluk = 0.4;
instance uniform float titre = 0.0;   // yerde gergin titreşim (yerel birim)
instance uniform float evre = 0.0;
varying vec4 vc;
float h1(float n) { uint krm_h = floatBitsToUint(n) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() {
	vc = COLOR;
	float f = clamp(cokus * 1.8 - vc.r * 0.8, 0.0, 1.0);
	f = f * f * (3.0 - 2.0 * f);
	VERTEX.y += yuk * (1.0 - f) + sin(TIME * 31.0 + vc.r * 9.0 + evre) * titre * vc.r * (1.0 - vc.r) * 4.0;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = TIME + vc.b * 5.0 + evre;
	float s = UV.x * 6.0 - t * akis;
	float uz = mix(0.35, 0.95, h1(floor(s) + vc.b * 13.0));
	float d = min((uz - fract(s)) * 0.6 + (1.0 - bosluk) - 0.55, vc.a + vc.g * 0.4 - sonum * 1.4);
	float m = 1.0 - abs(UV.y * 2.0 - 1.0);
	d = min(d, m + 0.05);
	float aw = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((d) - (-aw))); }
	ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
	
	float w = clamp(fwidth(m) * 0.75, 1e-4, 0.1);
	vec3 col = mix(c0, c1, smoothstep(0.25 - w, 0.25 + w, m));
	ALBEDO = mix(col, c2, smoothstep(0.6 - w, 0.6 + w, vc.g * m + 0.25 * m));

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""
static var _am: ShaderMaterial


static func _ag_mat() -> ShaderMaterial:
	if _am == null:
		var sh := Shader.new()
		sh.code = Game.sh(AG_SH)
		_am = ShaderMaterial.new()
		_am.shader = sh
	return _am


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 30.0)
	var at: Vector3 = tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0
	if not v.is_empty():
		_topla(v, pj.gp(at) + Vector3.UP * YUK)
	var h := {"c": c}   # gecikmeli çağrılar düğümü doğrudan tutmaz (silinirse hata yağmuru)
	pj.after(0.35, func(): _in(pj, v, h, at))
	Sfx.play("wind", at, 0.7)


static func _in(pj, v: Dictionary, h: Dictionary, at: Vector3) -> void:
	var g: Vector3 = pj.gp(at)
	if not v.is_empty():
		_ag(pj, v, g)
	pj.after(0.3, func(): _bastir(pj, v, h, g))
	pj.shake(0.6)


## Eski _great_net oynanışı satır satır (0.3 sn sonra)
static func _bastir(pj, v: Dictionary, h: Dictionary, g: Vector3) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null:
		return
	for e in pj.enemies_near(c, g, R):
		if pj.live(e) and e.has_method("apply_status"):
			e.apply_status("bind", HOLD)
			pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(c, ID, 0.6, {"knock": 0.0, "kind": "light", "element": "fuuton"}))
			if not v.is_empty():
				_baski(v, e.global_position)
	pj.every(HOLD, 0.4, func(_i, _k): _sik(pj, h, g), Callable())


static func _sik(pj, h: Dictionary, g: Vector3) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null:
		return
	for e in pj.enemies_near(c, g, R):
		if pj.live(e):
			pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, ID, 0.15, {"knock": 0.0, "kind": "light", "element": "fuuton"}))


## Tepede toplanma: 7 m genişlikten içe kıvrılan kollar 0.35 sn'de daralıp döner
static func _topla(v: Dictionary, p: Vector3) -> void:
	var m := O.mi(v, "topla", O.akim("B"), {"bosluk": 0.2, "akis": 8.0, "yuru": 0.0})
	O.sahne().add_child(m)
	m.global_position = p
	m.extra_cull_margin = 2.0
	O.surec(m, 0.42, func(x: float):
		var u := clampf(x / 0.35, 0.0, 1.0)
		var s := lerpf(7.0, 2.5, u * u)
		m.global_basis = Basis(Vector3.UP, -u * 2.4) * Basis.from_scale(Vector3(s, 1, s))
		m.set_instance_shader_parameter("yuru", clampf(x / 0.15, 0.0, 1.0) * 2.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.32) / 0.1, 0.0, 1.0)))
	Sfx.play("whoosh", p, 0.6, 0.6)


## Ağ: yerde konumlanır, gölgelendirici 12 m'den indirir (0.3 sn: orta önce, köşeler sonra); 3 sn gergin titrer, 0.4 sn'de söner
static func _ag(_pj, v: Dictionary, g: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = g + Vector3.UP * 0.12
	kok.scale = Vector3(R, 1, R)
	kok.rotation.y = randf() * TAU
	var ag := O.mi(v, "ag", _ag_mat(), {"cokus": 0.0, "yuk": YUK, "bosluk": 0.35, "akis": 4.0})
	var dg := O.mi(v, "dugum", _ag_mat(), {"cokus": 0.0, "yuk": YUK, "bosluk": 0.0, "akis": 0.0})
	for m in [ag, dg]:
		m.extra_cull_margin = YUK + 1.0
		kok.add_child(m)
	var dur := {"vurdu": false}
	var sure := 0.3 + HOLD + 0.4
	O.surec(kok, sure, func(x: float):
		var u := clampf(x / 0.3, 0.0, 1.0)
		var k := u * u
		var son := clampf((x - 0.3 - HOLD) / 0.4, 0.0, 1.0)
		var titre := 0.0
		if x > 0.3:
			titre = 0.06 * exp(-(x - 0.3) * 6.0) + 0.012
		for m in [ag, dg]:
			(m as GeometryInstance3D).set_instance_shader_parameter("cokus", k)
			(m as GeometryInstance3D).set_instance_shader_parameter("titre", titre)
			(m as GeometryInstance3D).set_instance_shader_parameter("sonum", son)
		if u >= 1.0 and not dur["vurdu"]:
			dur["vurdu"] = true
			_carp(g))
	O.YI.ekle(g, R, O.YI.RUZGAR, HOLD, Vector3.ZERO, 1.0)


## Yere değiş: düğüm halkalarında kısa toz kabarması (zemin rengi), basık darbe
static func _carp(g: Vector3) -> void:
	Sfx.play("th_palm", g, 0.5, 0.9)
	Sfx.play("wind", g, 0.5, 0.6)
	var uzak := O.kamera_uzak(g)
	if uzak > 50.0:
		return
	var gc: Color = FutonLib.ground_col(g)
	var renk := [gc.to_html(false), gc.darkened(0.3).to_html(false)]
	var n := 9 if uzak < 25.0 else 4
	for i in n:
		var p := g
		if i > 0:
			var a := TAU * i / float(n - 1)
			p = g + Vector3(cos(a), 0, sin(a)) * R * (0.45 if i % 2 == 0 else 0.85)
		var z := O.zerre(8 if uzak < 25.0 else 5, 0.6, Vector3.UP, 70.0, 1.5, 3.5, renk)
		O.sahne().add_child(z)
		z.global_position = Vector3(p.x, Game.terrain_height(p.x, p.z) + 0.1, p.z)
		z.get_tree().create_timer(1.1).timeout.connect(z.queue_free)


## Yakalananın üstüne üç kısa dikey bastırma çizgisi (3.2 m'den 0.3 m'ye iner)
static func _baski(v: Dictionary, p: Vector3) -> void:
	for k in 3:
		var m := O.mi(v, "baski", O.akim("B"), {"bosluk": 0.0, "akis": 10.0, "yuru": 0.0})
		O.sahne().add_child(m)
		var off := Vector3(randf_range(-0.5, 0.5), 0.0, randf_range(-0.5, 0.5))
		m.global_position = p + off + Vector3.UP * 3.2
		var d0 := k * 0.05
		O.surec(m, 0.4 + d0, func(x: float):
			var u := clampf((x - d0) / 0.25, 0.0, 1.0)
			m.global_position = p + off + Vector3.UP * lerpf(3.2, 1.6, u)
			m.scale = Vector3(1, 1.4 + 0.2 * u, 1)
			m.set_instance_shader_parameter("yuru", u * 2.0)
			m.set_instance_shader_parameter("sonum", clampf((x - d0 - 0.25) / 0.15, 0.0, 1.0)))
