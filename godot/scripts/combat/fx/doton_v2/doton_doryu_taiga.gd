extends RefCounted
## Doton: Doryū Taiga v2 (Doton rehberi kart 032, palet M): zeminde yatay akan ağır toprak nehri.
## Oynanış eskisiyle birebir (DotonFXC.doryu_taiga): meşguliyet 1.0, "crouch" pozu, every(1.6, 0.2): kişinin önünde 3 → 21 m ilerleyen
## noktada çatlak alanı (2 × destan ölçeği), 3 m küre isabeti hasar 0.25 (knock 10, light, doton, yön) + 3 sn yavaşlama; sarsıntı 0.5.
## Görsel: plan/blender/doton/v2/doton_doryu_taiga.py → data/fx_doton_doryu_taiga.bin. Tek yüksek dalga değil, 23 m'lik uzun akış yatağı:
##   önde ince tabaka çözülürken iki yanda koyu kıyı kalkar; yatak modülleri cephe geçtikçe açılır (1.4 sn), ortadaki üç olukta hızlı
##   çizgiler akar, yanlardaki toprak adaları geride kalır; ucunda alçak, kalın balçık dudağı yuvarlanır. Sürüklenenlerin bacak
##   arkasında V izi açılır ve geç kapanır. 2 sn sonra yatak kıyıdan ortaya kuruyarak söner. Yatak zeminin şekline oturur.

const ID := "doton_doryu_taiga"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const DRAPE := preload("res://scripts/combat/fx/lib/ground_drape.gd")
const L := 23.0
const MOD := 4.0
const ADIM := 3.7

const NEHIR_SH := """
shader_type spatial;
render_mode cull_back;
uniform vec3 c0 : source_color = vec3(0.682, 0.502, 0.322);
uniform vec3 c1 : source_color = vec3(0.439, 0.298, 0.216);
uniform vec3 c2 : source_color = vec3(0.224, 0.169, 0.157);
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
instance uniform float y0 = 0.0;       // modülün akış başından uzaklığı (m)
instance uniform float bas = 99.0;     // akış ucunun uzaklığı (m): ötesi henüz açılmadı
instance uniform float hiz = 2.2;      // oluk çizgilerinin akış hızı
varying vec4 vc;
varying vec2 uv;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() {
	vc = COLOR;
	uv = UV;
	float ic = 1.0 - smoothstep(0.32, 0.4, abs(UV.y - 0.5));
	float t = TIME * 1.4 + evre;
	VERTEX.y += (n3(vec3(VERTEX.x * 0.8, VERTEX.z * 0.6 + t, t * 0.3)) - 0.5) * 0.05 * ic;
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float s = y0 + uv.x * 4.0;                              // akış boyunca (m)
	float x = uv.y - 0.5;                                    // enine (-0.5..0.5)
	float uc = bas - s - 0.35 * sin(x * 9.0 + evre) - 0.25 * abs(x) * 4.0;   // loblu cephe çizgisi
	float uw = max(fwidth(uc), 1e-4);
	{ hd_k *= (hd_ken((uc) - (-uw))); }
	float d = vc.a - sonum * 1.05;
	if (sonum > 0.0) {
		float aw = max(fwidth(d), 1e-4);
		{ hd_k *= (hd_ken((d) - (-aw))); }
	}
	ALPHA = clamp(min(uc / uw, (sonum > 0.0 ? d / max(fwidth(d), 1e-4) : 1.0)) * 0.5 + 0.5, 0.0, 1.0);
	
	float w = clamp(fwidth(vc.r) * 0.75, 1e-4, 0.08);
	vec3 a = mix(c2, c1, smoothstep(0.3 - w, 0.3 + w, vc.r));
	// ortadaki oluklarda hızlı akış çizgileri (yanlar yavaş): uzun açık / koyu tireler
	float ol = 0.0;
	for (int k = -1; k <= 1; k++) {
		float ox = float(k) * 0.18;
		ol = max(ol, 1.0 - hd_sm(0.025, 0.04, abs(x - ox)));
	}
	// akıntı: ortada hızlı, kıyıda yavaş uzayan kuru fırça izleri (tuğla gibi eşit tire değil)
	float hz = hiz * mix(0.35, 1.0, 1.0 - smoothstep(0.10, 0.36, abs(x)));
	float a1 = n3(vec3(s * 0.45 - TIME * hz * 0.45, x * 9.0, evre));
	float a2 = n3(vec3(s * 0.75 - TIME * hz * 0.75, x * 30.0 + a1 * 3.0, evre + 4.0));
	float T = a1 * 0.45 + a2 * 0.55;
	vec3 su = mix(c2 * 0.85, c1, hd_sm(0.40, 0.45, T));
	su = mix(su, mix(c1, c0, 0.55), hd_sm(0.57, 0.62, T));
	su = mix(su, c0 * 1.3, hd_sm(0.70, 0.73, T) * max(ol, 0.35));
	a = mix(a * 0.85, su, ke_ad(0.5, vc.r));
	ALBEDO = a;
	ROUGHNESS = 1.0;

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	float b = mix(0.12, 0.36, smoothstep(-0.05 - w, -0.05 + w, nl));
	b = mix(b, 0.58, smoothstep(0.45 - w, 0.45 + w, nl));
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b;
	float sp = dot(reflect(-LIGHT, NORMAL), VIEW);
	float sw = clamp(fwidth(sp), 1e-3, 0.05);
	SPECULAR_LIGHT += LIGHT_COLOR * ATTENUATION * smoothstep(0.93 - sw, 0.93 + sw, sp) * 0.3;
}
"""

static var _nmat: ShaderMaterial


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	pj.anim(c, "crouch", 1.3)
	var d: Vector3 = pj.fwd(c, t)
	var fl := Vector3(d.x, 0.0, d.z)
	fl = fl.normalized() if fl.length() > 0.001 else Vector3.FORWARD
	if not v.is_empty():
		_nehir(v, c.global_position, fl)
	pj.every(1.6, 0.2, func(_i: int, k: float):
		var q: Vector3 = pj.gp(c.global_position + d * (3.0 + k * 18.0))
		_zone(q, 2.0, 6.0)
		if k < 0.95 and not v.is_empty():
			_kiyi(v, q, fl)
		for e in pj.hit(c, q + Vector3.UP * 0.5, 3.0, pj.inf(c, ID, 0.25, {"knock": 10.0, "kind": "light", "element": "doton", "dir": d})):
			pj.st(e, "slow", 3.0)
			if not v.is_empty():
				_v_iz(v, e, fl), Callable())
	pj.shake(0.5)
	Sfx.play("earth", c.global_position, 0.6)


## Eski oyun tarafı (birebir): çatlak boyu destan ölçeğiyle, 1.5 altı yok
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s := size * VFX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


static func _nehir_mat() -> ShaderMaterial:
	if _nmat == null:
		var sh := Shader.new()
		sh.code = Game.sh(NEHIR_SH)
		_nmat = ShaderMaterial.new()
		_nmat.shader = sh
		var pal: Array = O.AILE["M"]
		for k in 3:
			_nmat.set_shader_parameter("c%d" % k, Color(pal[k]))
	return _nmat


static func _yol(from: Vector3, fl: Vector3, s: float) -> Vector3:
	var side := fl.cross(Vector3.UP)
	var u := s / L
	return Game.jutsu_floor_at(from + fl * (1.2 + s) + side * sin(u * 5.0) * 0.35)


static func _nehir(v: Dictionary, from: Vector3, fl: Vector3) -> void:
	var uzak := O.kamera_uzak(from + fl * 10.0)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = Game.jutsu_floor_at(from)
	var mat := _nehir_mat()
	var moduller: Array = []
	var s := 0.0
	while s < L:
		var p := _yol(from, fl, s)
		var p2 := _yol(from, fl, minf(L, s + MOD))
		var yon := Vector3(p2.x - p.x, 0.0, p2.z - p.z)
		yon = yon.normalized() if yon.length() > 0.01 else fl
		var m := O.mi(v, "yatak", mat, {"y0": s, "bas": 0.0}, false)
		O.sahne().add_child(m)
		m.global_position = p
		m.global_basis = Basis.looking_at(yon, Vector3.UP)
		m.reparent(kok)
		DRAPE.auto(m)
		moduller.append(m)
		s += ADIM
	# yanlarda geride kalan toprak adaları (cephe geçince kalkar)
	var adalar: Array = []
	var side := fl.cross(Vector3.UP)
	for i in (4 if uzak < 40.0 else 2):
		var sa := randf_range(2.0, L - 3.0)
		var yan := (1.0 if i % 2 == 0 else -1.0) * randf_range(1.5, 2.1)
		var ap := _yol(from, fl, sa) + side * yan
		var ad := O.mi(v, "tas_ada%d" % (i % 3), O.tas("T"), {}, true)
		kok.add_child(ad)
		ad.global_position = ap - Vector3.UP * 0.5
		ad.rotation.y = randf() * TAU
		adalar.append([ad, sa, ap])
	# akış ucu: alçak kalın balçık dudağı + önünde yuvarlanan iki kesek
	var cp := O.mi(v, "cephe", O.camur("M", 1.0), {"dalga": 0.06, "akis": 2.6}, uzak < 40.0)
	kok.add_child(cp)
	var yuv: Array = []
	if uzak < 35.0:
		for i in 2:
			var y := O.mi(v, "tas_ada2", O.tas("T"), {}, false)
			kok.add_child(y)
			y.scale = Vector3.ONE * 0.55
			yuv.append([y, (i * 2 - 1) * randf_range(0.6, 1.4), randf() * TAU])
	var ses := {"t": 0.0}
	O.surec(kok, 4.5, func(x: float):
		var ilk := clampf(x / 1.4, 0.0, 1.0)
		var bas := (L + 1.0) * sin(ilk * PI * 0.5)
		var son := clampf((x - 3.4) / 1.0, 0.0, 1.0)
		for m in moduller:
			(m as GeometryInstance3D).set_instance_shader_parameter("bas", bas)
			(m as GeometryInstance3D).set_instance_shader_parameter("sonum", son * son)
		var bp := _yol(from, fl, minf(L, bas))
		var bp2 := _yol(from, fl, minf(L, bas + 0.5))
		var yon := Vector3(bp2.x - bp.x, 0.0, bp2.z - bp.z)
		yon = yon.normalized() if yon.length() > 0.01 else fl
		var cik := clampf(x / 0.2, 0.0, 1.0)
		var bat := clampf((x - 1.4) / 0.45, 0.0, 1.0)
		cp.global_position = bp - yon * 0.2
		cp.global_basis = Basis.looking_at(yon, Vector3.UP) * Basis.from_scale(Vector3(0.6 + 0.4 * cik, maxf(0.03, cik * (1.0 - bat)), 1.0))
		cp.set_instance_shader_parameter("sonum", bat)
		for e in yuv:
			var y: MeshInstance3D = e[0]
			var yp := bp + yon * 0.5 + yon.cross(Vector3.UP) * float(e[1])
			y.global_position = yp + Vector3.UP * (0.25 * (1.0 - bat) - 0.3 * bat)
			y.global_basis = Basis(yon.cross(Vector3.UP).normalized(), -x * 9.0 + float(e[2])) * Basis.from_scale(Vector3.ONE * 0.55)
			y.set_instance_shader_parameter("sonum", bat)
		for e in adalar:
			var ad: MeshInstance3D = e[0]
			var kalk := clampf((bas - float(e[1])) / 2.0, 0.0, 1.0)
			ad.global_position = (e[2] as Vector3) + Vector3.UP * (-0.5 + 0.55 * (1.0 - pow(1.0 - kalk, 3.0)) - 0.4 * son)
			ad.set_instance_shader_parameter("sonum", clampf((x - 3.5) / 0.8, 0.0, 1.0))
		if x - float(ses["t"]) > 0.45 and x < 3.4:   # düşük, sürekli sürtünme
			ses["t"] = x
			Sfx.play("earth", bp, 0.45, 0.3))


## Kıyıdan sıçrayan iki ağır topak + az iki tonlu zerre
static func _kiyi(v: Dictionary, q: Vector3, fl: Vector3) -> void:
	if O.kamera_uzak(q) > 40.0:
		return
	var side := fl.cross(Vector3.UP)
	for s in [-1.0, 1.0]:
		var b := O.mi(v, "damla", O.camur("M", 1.0), {"dalga": 0.02, "akis": 2.0}, false)
		O.sahne().add_child(b)
		var p0: Vector3 = q + side * s * 1.9 + Vector3.UP * 0.4
		var hz: Vector3 = side * s * randf_range(2.0, 3.5) + fl * 2.0 + Vector3.UP * randf_range(2.5, 4.0)
		var yer := Game.jutsu_floor_at(p0 + Vector3(hz.x, 0, hz.z) * 0.7).y + 0.05
		var sc := randf_range(0.9, 1.5)
		b.scale = Vector3.ONE * sc
		O.surec(b, 1.0, func(x: float):
			var pp := p0 + hz * x + Vector3(0, -9.0 * x * x, 0)
			if pp.y < yer:
				pp.y = yer
				b.scale = Vector3(sc * 1.5, sc * 0.4, sc * 1.5)
			b.global_position = pp
			b.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.4, 0.0, 1.0)))
	var z := O.toz(8, 1.2, (fl + Vector3.UP).normalized(), 50.0, 2.0, 4.5, ["AE8052", "704C37"], true, 0.6)
	O.sahne().add_child(z)
	z.global_position = q + Vector3.UP * 0.4
	z.get_tree().create_timer(0.9).timeout.connect(z.queue_free)


## Sürüklenen bacağın arkasında V izi: hemen açılır, kişiyle 0.6 sn sürüklenir, arkadan geç kapanır
static func _v_iz(v: Dictionary, e: Node3D, fl: Vector3) -> void:
	if not is_instance_valid(e) or O.kamera_uzak(e.global_position) > 35.0:
		return
	var m := O.mi(v, "v_iz", O.camur("M", 1.0), {"dalga": 0.015, "akis": 1.5}, false)
	O.sahne().add_child(m)
	var ew: WeakRef = weakref(e)
	var rr := float(e.get("radius")) if e.get("radius") != null else 0.4
	var s := clampf(rr / 0.4, 0.8, 3.0)
	m.global_basis = Basis.looking_at(fl, Vector3.UP) * Basis.from_scale(Vector3.ONE * s)
	var son := {"p": Game.jutsu_floor_at(e.global_position)}
	O.surec(m, 1.6, func(x: float):
		var x2 = ew.get_ref()
		if x < 0.6 and x2 != null and is_instance_valid(x2):
			son["p"] = Game.jutsu_floor_at((x2 as Node3D).global_position)
		m.global_position = (son["p"] as Vector3) + Vector3.UP * 0.12
		m.set_instance_shader_parameter("sonum", clampf((x - 0.9) / 0.7, 0.0, 1.0)))
