extends RefCounted
## Raiton v2 kart 001-010 yardımcısı (teknik değil: kayıt yalnız teknik kimliğiyle arar). Görünen şekiller her tekniğin KENDİ modelinden
## (data/fx_<id>.bin, plan/blender/raiton/v2/<id>.py); burada yalnız malzeme ve yerleştirme araçları.
## Gölgelendirici: ortak simsek kesitinin bu kartlardaki eşi; tek fark beyaz çekirdeğin YEREL olması (rehber E: "kırık mavi omurga ve yerel
## beyaz çekirdek"): kökte geniş, uca doğru daralır, uçlar yalnız mavi + koyu kontur. Önizleme: plan/blender/raiton/v2/r01_yardim.py simsek_mat.

const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")

static var _m := {}

const SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.133, 0.357, 0.843);
uniform vec3 c1 : source_color = vec3(0.392, 0.812, 1.0);
uniform vec3 c2 : source_color = vec3(0.91, 0.988, 1.0);
uniform float parlak = 1.6;
uniform float cekirdek = 0.55;        // çekirdek eşiği (kökte); uca doğru +0.32
uniform float kirik = 0.10;           // keskin köşeli zikzak (m): kanal solucan gibi değil, kırık kırık
uniform float centik = 0.25;
uniform float bogum = 14.0;           // boy boyunca kırık sayısı
instance uniform float sonum = 0.0;   // 0 tam, 1 söndü: önce ince lifler (G düşük), en son ana omurga
instance uniform float yuru = 2.0;    // kökten uca açılış (R ile kesilir)
instance uniform float titre = 0.02;  // kırık titreşimi (m, yerel)
instance uniform float sik = 18.0;    // ince liflerin değişim sıklığı; ana omurga sik/4
instance uniform float evre = 0.0;
instance uniform float guc = 1.0;     // yük: kökte büyüme + çekirdek genişliği
varying vec4 vc;
float h1(float n) { uint krm_h = floatBitsToUint(n) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() {
	vc = COLOR;
	float hz = mix(sik, sik * 0.25, vc.g);
	float adim = floor((TIME + evre) * hz);
	float k = h1(adim + vc.b * 31.0 + floor(vc.r * 9.0) * 7.0) - 0.5;
	float k2 = h1(adim * 1.7 + vc.b * 17.0 + floor(vc.r * 9.0) * 3.0) - 0.5;
	float u = vc.r * (1.0 - vc.r) * 4.0;
	VERTEX += vec3(k, k2, k * k2) * titre * (0.4 + u) * (1.6 - vc.g);
	// keskin köşeli kırık: iki rastgele nokta arası DÜZ çizgi (yumuşak dalga değil); ana omurga seyrek, lif sık yenilenir
	float yer = vc.r * bogum + vc.b * 5.0;
	float ko = floor(yer);
	float kf = yer - ko;
	float zm = floor((TIME + evre) * mix(sik, sik * 0.35, vc.g) * 0.6) * 3.7 + vc.b * 11.0;
	vec3 z0 = vec3(h1(ko * 1.3 + zm), h1(ko * 2.1 + zm + 5.0), h1(ko * 3.7 + zm + 9.0)) - 0.5;
	vec3 z1 = vec3(h1((ko + 1.0) * 1.3 + zm), h1((ko + 1.0) * 2.1 + zm + 5.0), h1((ko + 1.0) * 3.7 + zm + 9.0)) - 0.5;
	VERTEX += mix(z0, z1, kf) * 2.0 * kirik * min(1.0, u * 2.2) * min(1.0, titre * 25.0);
	VERTEX *= mix(1.0, 0.35 + 0.65 * guc, 1.0 - vc.g * 0.5);
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float m0 = 1.0 - abs(UV.y * 2.0 - 1.0);
	float d1 = yuru - vc.r;
	// sönüş: kanal kenarlarından incelir ve boğum boğum kopar (hepsi aynı anda eşikte kalıp taranmış görünmez)
	float kop = hd_sm(0.0, 0.12, sonum);
	float d2 = vc.a + vc.g * 0.6 - sonum * 1.6 - kop * ((1.0 - m0) * 0.45 + h1(floor(vc.r * bogum + vc.b * 5.0) * 2.3 + vc.b * 7.0) * 0.35);
	float d = min(d1, d2);
	float aw = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((d) - (-aw))); }
	ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
	
	float m = 1.0 - abs(UV.y * 2.0 - 1.0);
	float w = clamp(fwidth(m) * 0.75, 1e-4, 0.1);
	float es = cekirdek - vc.g * 0.1 + vc.r * 0.32 + (1.0 - guc) * 0.2;
	float cek = smoothstep(es - w, es + w, m);
	float ana = smoothstep(0.2 - w, 0.2 + w, m);
	vec3 col = mix(c0, c1, ana);
	col = mix(col, c2 * parlak, cek);
	// morumsu lacivert çentik: bazı boğumlarda beyaz çekirdeği çapraz keser
	float yc = vc.r * bogum + vc.b * 5.0;
	float cc = abs(fract(yc) - 0.5 + (UV.y - 0.5) * 0.45);
	float cw = clamp(fwidth(yc), 1e-4, 0.2);
	float kes = (1.0 - smoothstep(0.07 - cw, 0.07 + cw, cc)) * step(1.0 - centik, h1(floor(yc) * 1.9 + vc.b * 13.0));
	col = mix(col, c0 * vec3(0.42, 0.30, 0.55), kes * ana);
	ALBEDO = col;

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""


static func mat(aile = "E", cekirdek := 0.55, parlak := 1.6) -> ShaderMaterial:
	var r: Array = O.AILE.get(aile, O.AILE["E"]) if aile is String else aile
	var key := "%s|%.2f|%.2f" % [str(r), cekirdek, parlak]
	if not _m.has(key):
		if not _m.has("_sh"):
			var sh := Shader.new()
			sh.code = Game.sh(SH)
			_m["_sh"] = sh
		var m := ShaderMaterial.new()
		m.shader = _m["_sh"]
		for k in 3:
			m.set_shader_parameter("c%d" % k, Color(r[k]))
		m.set_shader_parameter("parlak", parlak)
		m.set_shader_parameter("cekirdek", cekirdek)
		O.firca(m, r, {})
		_m[key] = m
	return _m[key]


## Tekniğin kendi kanal parçası
static func kanal(v: Dictionary, ad: String, aile = "E", prm := {}, cekirdek := 0.55) -> MeshInstance3D:
	return O.mi(v, ad, mat(aile, cekirdek), prm)


static func yassi(d: Vector3) -> Vector3:
	var f := Vector3(d.x, 0.0, d.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func bakis(d: Vector3) -> Basis:
	return Basis.looking_at(d, Vector3.UP if absf(d.normalized().y) < 0.98 else Vector3.RIGHT)


## Zemin yanığı (tekniğin kendi dokusu): koyu dallar + içinde ince açık cam damar; damar ilk 1.5 sn kendi ışığıyla soğur, sonra kararır
static func iz(v: Dictionary, doku: String, at: Vector3, en: float, boy: float, omur: float, yon := Vector3.FORWARD) -> Decal:
	var tx = (v.get("t", {}) as Dictionary).get(doku)
	if tx == null:
		return null
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.texture_emission = tx
	dc.emission_energy = 0.9
	dc.size = Vector3(en, 1.6, boy)
	dc.cull_mask = 0xFFFFF
	dc.upper_fade = 0.3
	dc.lower_fade = 0.3
	O.sahne().add_child(dc)
	dc.global_transform = Transform3D(Basis.looking_at(yassi(yon), Vector3.UP), at + Vector3.UP * 0.3)
	var tw := dc.create_tween()
	tw.tween_property(dc, "emission_energy", 0.0, 1.5)
	tw.tween_interval(maxf(0.0, omur - 3.5))
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
	return dc


## Çarpılan bedende tekniğin kendi kırık yayları (köken ayak, 1.75 m boy için üretildi): sn boyunca titrer, sonra önce ince lifler söner
static func sars(v: Dictionary, ad: String, hedef: Node3D, sn: float, aile = "E") -> void:
	if hedef == null or not is_instance_valid(hedef) or not hedef.is_inside_tree() or O.kamera_uzak(hedef.global_position) > 45.0:
		return
	var h = hedef.get("height")
	var k := Node3D.new()
	hedef.add_child(k)
	k.scale = Vector3.ONE * ((float(h) / 1.75) if h != null else 1.0)
	var m := kanal(v, ad, aile, {"titre": 0.03, "sik": 22.0})
	k.add_child(m)
	O.surec(k, sn, func(x: float):
		m.rotation.y = floorf(x * 10.0) * 2.4   # dizilim birkaç karede bir döner (aynı yaylar takılı kalmaz)
		m.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - sn + 0.25) / 0.25, 0.0, 1.0)))


## Temas kıvılcımı (taşta / metalde keskin küçük çizgiler), tek atım
static func kivilcim(at: Vector3, adet: int, yon: Vector3, ac := 70.0) -> void:
	if O.kamera_uzak(at) > 35.0:
		return
	var p := O.kivilcim(adet, 0.1, yon, ac, 3.0, 8.0)
	O.sahne().add_child(p)
	p.global_position = at
	p.get_tree().create_timer(0.6).timeout.connect(p.queue_free)


## Kısa ömürlü yerel ışık (en çok 4: ortak sınır)
static func isik(at: Vector3, enerji: float, menzil: float, sn: float, renk := Color(0.45, 0.75, 1.0)) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = at
	var l := O.isik(n, enerji, menzil, renk)
	O.surec(n, sn, func(x: float):
		if l:
			l.light_energy = enerji * (1.0 - x / sn))
