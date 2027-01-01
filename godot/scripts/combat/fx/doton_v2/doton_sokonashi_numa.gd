extends RefCounted
## Doton: Sokonashi Numa v2 (Doton rehberi kart 030, palet M): içeri çöken ağır bataklık.
## Oynanış eskisiyle birebir (DotonFXB.sokonashi_numa): meşguliyet 0.8, "crouch" pozu, hedef 20 m (yoksa 8 m ileri), çatlak alanı
## (7 × destan ölçeği, 9 sn → en çok 5 sn), every(8.5, 0.3): 6 m içindeki düşmanlara 0.5 sn bağ + 1.0 sn yavaşlama, balçık sesi.
## Görsel: plan/blender/doton/v2/doton_sokonashi_numa.py → data/fx_doton_sokonashi_numa.bin. Üç ayrı durum:
##   hazır (0-0.6 sn): merkezin altında koyu tabaka açılır, çevresi açık nemli; kenar dudağı kalkar.
##   etkin (0.6-8.6 sn): damarlar yavaşça merkeze çekilir (dönme YOK: huni değil), büyük kabuk adaları merkezde alçalıp gömülür,
##     kenardaki kuru parçalar ağır ağır batar; içindekilerin bacağına ağır balçık halkası sarılır.
##   bitiş (8.6-9.2 sn): damarlar kapanır, merkezden iri hava cebi kabarıp patlar, yüzey kenardan içe kurur; geride yeni tetik gibi
##     görünen kalıntı kalmaz. Havuz zeminin şekline oturur (eğimde de).

const ID := "doton_sokonashi_numa"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const DRAPE := preload("res://scripts/combat/fx/lib/ground_drape.gd")

const BATAK_SH := """
shader_type spatial;
render_mode cull_back;
uniform vec3 c0 : source_color = vec3(0.682, 0.502, 0.322);
uniform vec3 c1 : source_color = vec3(0.439, 0.298, 0.216);
uniform vec3 c2 : source_color = vec3(0.224, 0.169, 0.157);
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
instance uniform float damar = 1.0;    // damar genişliği (kapanışta 0)
instance uniform float cek = 0.0;      // damarların merkeze çekilmesi (zamanla artar)
instance uniform float dalga = 0.03;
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
	float t = TIME * 0.6 + evre;
	VERTEX.y += (n3(VERTEX * 0.9 + vec3(0.0, t, t * 0.4)) - 0.5) * dalga * smoothstep(0.1, 0.5, UV.x) * (1.0 - smoothstep(0.85, 0.92, UV.x));
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float d = vc.a - sonum * 1.05;
	if (sonum > 0.0) {
		float aw = max(fwidth(d), 1e-4);
		{ hd_k *= (hd_ken((d) - (-aw))); }
		ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
		
	}
	float r = uv.x;
	float w = clamp(fwidth(vc.r) * 0.75, 1e-4, 0.08);
	vec3 a = mix(c2, c1, smoothstep(0.22 - w, 0.22 + w, vc.r));
	a = mix(a, mix(c1, c0, 0.55), smoothstep(0.86 - w, 0.86 + w, vc.r));
	// damarlar: merkeze doğru akan koyu ince hilaller (açısal desen, zamanla içe kayar; dönmez)
	float k = uv.y * 11.0 + 0.9 * sin(r * 7.0 + evre) + (r + cek) * 2.2;
	float p = abs(fract(k) - 0.5);
	float pw = max(fwidth(k), 1e-4);
	float bant = smoothstep(0.16, 0.3, r) * (1.0 - hd_sm(0.78, 0.86, r));
	float dm = (1.0 - smoothstep(0.035 * damar - pw, 0.035 * damar + pw, p)) * bant * step(0.4, n3(vec3(floor(k), r * 3.0 + cek, evre)));
	// koyu, ağır yüz: merkeze doğru esneyen kalın kıvrımlar ve kısa ıslak parıltı (dönmez)
	float a1 = n3(vec3((r + cek) * 3.0, uv.y * 14.0, evre));
	float a2 = n3(vec3((r + cek) * 6.5, uv.y * 34.0 + a1 * 3.0, evre + 3.0));
	float T = a1 * 0.5 + a2 * 0.5 - (1.0 - r) * 0.12;
	vec3 su = mix(c2 * 0.55, mix(c1, c2, 0.45), hd_sm(0.38, 0.43, T));
	su = mix(su, c1, hd_sm(0.55, 0.60, T));
	su = mix(su, c0 * 1.2, hd_sm(0.69, 0.72, T));
	a = mix(su, a * 0.8, hd_sm(0.88, 0.93, r));
	a = mix(a, c2 * 0.45, dm);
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
	float s = dot(reflect(-LIGHT, NORMAL), VIEW);
	float sw = clamp(fwidth(s), 1e-3, 0.05);
	SPECULAR_LIGHT += LIGHT_COLOR * ATTENUATION * smoothstep(0.93 - sw, 0.93 + sw, s) * 0.3;
}
"""

static var _bmat: ShaderMaterial


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	pj.anim(c, "crouch", 1.3)
	var tt = pj.tg(c, t, 20.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 8.0)
	if not v.is_empty():
		_havuz(v, at)
	_zone(at, 7.0, 9.0)
	var collars := {}
	pj.every(8.5, 0.3, func(_i: int, _k: float):
		if not v.is_empty() and O.kamera_uzak(at) < 40.0:
			for j in 2:
				var a := randf() * TAU
				_kabarcik(v, at + Vector3(cos(a), 0, sin(a)) * randf_range(0.5, 5.0), randf_range(0.22, 0.38), 0.5)
		var seen := {}
		for e in pj.enemies_near(c, at, 6.0):
			pj.st(e, "bind", 0.5)
			pj.st(e, "slow", 1.0)
			var id: int = e.get_instance_id()
			seen[id] = true
			if v.is_empty():
				continue
			if not collars.has(id) or not is_instance_valid(collars[id]):
				collars[id] = _yaka(v, e)
			var cl: Node3D = collars[id]
			cl.create_tween().tween_property(cl, "global_position", pj.gp(e.global_position) + Vector3.UP * 0.05, 0.28)
		for id in collars.keys():
			if not seen.has(id):
				var cl2 = collars[id]
				if is_instance_valid(cl2):
					_yaka_birak(cl2)
				collars.erase(id), func():
		for id in collars.keys():
			if is_instance_valid(collars[id]):
				_yaka_birak(collars[id])
		collars.clear())
	Sfx.play("water", at, 0.5)
	Sfx.play("earth", at, 0.45, 0.5)   # derin balçık emişi


## Eski oyun tarafı (birebir): çatlak boyu destan ölçeğiyle, 1.5 altı yok
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s := size * VFX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


static func _batak() -> ShaderMaterial:
	if _bmat == null:
		var sh := Shader.new()
		sh.code = Game.sh(BATAK_SH)
		_bmat = ShaderMaterial.new()
		_bmat.shader = sh
		var pal: Array = O.AILE["M"]
		for k in 3:
			_bmat.set_shader_parameter("c%d" % k, Color(pal[k]))
	return _bmat


static func _havuz(v: Dictionary, at: Vector3) -> void:
	var uzak := O.kamera_uzak(at)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	var hv := O.mi(v, "havuz", _batak(), {}, false)
	kok.add_child(hv)
	hv.scale = Vector3(0.05, 1.0, 0.05)
	DRAPE.auto(hv)
	# adalar: merkez çevresinde, zamanla merkeze kayıp alçalır
	var adalar: Array = []
	for i in (3 if uzak < 45.0 else 1):
		var a := randf() * TAU
		var r0 := randf_range(1.6, 3.6)
		var ad := O.mi(v, "ada%d" % i, O.tas("M"), {}, false)
		kok.add_child(ad)
		ad.rotation.y = randf() * TAU
		adalar.append([ad, a, r0, randf_range(0.7, 1.1)])
	var taslar: Array = []
	if uzak < 35.0:
		for i in 5:
			var a := TAU * (i + randf_range(-0.3, 0.3)) / 5.0
			var ts := O.mi(v, "tas_kenar%d" % (i % 3), O.tas("T"), {}, true)
			kok.add_child(ts)
			ts.rotation = Vector3(randf_range(-0.2, 0.2), randf() * TAU, randf_range(-0.2, 0.2))
			taslar.append([ts, Vector3(cos(a), 0, sin(a)) * randf_range(4.9, 5.6), randf_range(0.8, 1.2)])
	var bitis := {"kab": false}
	O.surec(kok, 9.25, func(x: float):
		var buyu := 1.0 - pow(1.0 - clampf(x / 0.6, 0.0, 1.0), 3.0)
		hv.scale = Vector3(maxf(0.05, buyu), 1.0, maxf(0.05, buyu))
		var akt := clampf((x - 0.6) / 8.0, 0.0, 1.0)
		hv.set_instance_shader_parameter("cek", akt * 0.9)
		hv.set_instance_shader_parameter("damar", 1.0 - clampf((x - 8.3) / 0.5, 0.0, 1.0))
		hv.set_instance_shader_parameter("sonum", clampf((x - 8.65) / 0.6, 0.0, 1.0))
		for e in adalar:
			var ad2: MeshInstance3D = e[0]
			var r := lerpf(float(e[2]), 0.4, akt * akt) * buyu
			var q := at + Vector3(cos(float(e[1]) + akt * 0.15), 0, sin(float(e[1]) + akt * 0.15)) * r
			var yer := Game.jutsu_floor_at(q).y
			var bat := 0.32 * pow(akt, 1.3) * (1.4 - r / 4.0)   # merkeze yaklaştıkça daha çok batar
			ad2.global_position = Vector3(q.x, yer - bat, q.z)
			ad2.scale = Vector3.ONE * float(e[3]) * maxf(0.01, buyu)
			ad2.set_instance_shader_parameter("sonum", clampf((x - 8.2) / 0.6, 0.0, 1.0))
		for e in taslar:
			var ts2: MeshInstance3D = e[0]
			var q2 := at + (e[1] as Vector3) * buyu
			ts2.global_position = Vector3(q2.x, Game.jutsu_floor_at(q2).y + 0.08 - 0.3 * akt * float(e[2]), q2.z)
			ts2.scale = Vector3.ONE * maxf(0.01, clampf((x - 0.2) / 0.4, 0.0, 1.0))
			ts2.set_instance_shader_parameter("sonum", clampf((x - 8.4) / 0.5, 0.0, 1.0))
		if x >= 8.35 and not bitis["kab"]:
			bitis["kab"] = true
			_kabarcik(v, at, 1.0, 0.75)
			Sfx.play("water", at, 0.35, 0.6))


## Hava kabarcığı: balçıktan kubbe kabarır, çeperi gerilip patlar (kesik kenarla açılır), dibinde kısa koyu halka
static func _kabarcik(v: Dictionary, p: Vector3, s: float, sure: float) -> void:
	var k := O.mi(v, "kabarcik", O.camur("M", 1.0), {"dalga": 0.02, "akis": 2.0}, false)
	O.sahne().add_child(k)
	var g := Game.jutsu_floor_at(p)
	k.global_position = g + Vector3.UP * 0.02
	k.rotation.y = randf() * TAU
	O.surec(k, sure, func(x: float):
		var u := x / sure
		var kab := clampf(u / 0.7, 0.0, 1.0)
		k.scale = Vector3(s * (0.4 + 0.6 * kab), s * maxf(0.02, kab * kab), s * (0.4 + 0.6 * kab))
		k.set_instance_shader_parameter("sonum", clampf((u - 0.72) / 0.28, 0.0, 1.0)))
	if s > 0.6 and O.kamera_uzak(p) < 40.0:
		k.get_tree().create_timer(sure * 0.75).timeout.connect(func():
			var z := O.toz(10, 0.4 * s, Vector3.UP, 45.0, 1.5, 3.2, ["AE8052", "392B28"], true, 0.6)
			O.sahne().add_child(z)
			z.global_position = g + Vector3.UP * 0.3 * s
			z.get_tree().create_timer(0.9).timeout.connect(z.queue_free))


## Batan bacağı saran ağır balçık halkası (kişinin boyuna göre)
static func _yaka(v: Dictionary, e: Node3D) -> Node3D:
	var cl := O.mi(v, "yaka", O.camur("M", 1.0), {"dalga": 0.025, "akis": 1.2, "sark": 0.02}, false)
	O.sahne().add_child(cl)
	cl.global_position = Game.jutsu_floor_at(e.global_position) + Vector3.UP * 0.05
	var rr := float(e.get("radius")) if e.get("radius") != null else 0.4
	var s := clampf(rr / 0.4, 0.8, 4.0)
	cl.rotation.y = randf() * TAU
	cl.scale = Vector3(s, 0.05, s)
	cl.create_tween().tween_property(cl, "scale", Vector3(s, s, s), 0.25).set_trans(Tween.TRANS_BACK)
	return cl


static func _yaka_birak(cl: Node3D) -> void:
	if not is_instance_valid(cl) or cl.has_meta("birak"):
		return
	cl.set_meta("birak", true)
	var p0 := cl.global_position
	O.surec(cl, 0.4, func(x: float):
		cl.global_position = p0 - Vector3.UP * 0.25 * x / 0.4
		(cl as GeometryInstance3D).set_instance_shader_parameter("sonum", x / 0.4))
