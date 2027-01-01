extends RefCounted
## Katon: Hiuchi Yagura v2 (Katon rehberi kart 59): hedefin çevresinde iç içe yükselen alevli kule (yagura) katları — yanılsama.
## Oynanış eskisiyle birebir (katon_g6.hiuchi_yagura): meşguliyet 0.8, menzil 22 (hedef yoksa çıkmaz), hedef 2.6 sn sersem,
## 2.7 sn boyunca her 0.48 sn'de 0.3 hasar (yanma 1.5), 2.75 sn'de çöküş: 3.5 m 1.2 hasar (savurma 10, kaldırma 6, yanma 3), sarsıntı 0.7.
## Görünüş: önce hedefin altında keskin köşeli taban çizilir (0-0.3 sn), katlar aşağıdan yukarı açılır ve yukarı daralır, saçak köşeleri
## içe bükülüp kalkar; ayrık çift kontur (ikinci, kaydırılmış koyu kopya). İç duvarların çizgili dolgusu yalnız yanılsamanın kurbanı
## oyuncuysa görünür; dışarıdan bakan kule çerçevesini ve baş üstündeki durum işaretini görür. Yanma anlarında iç yüzler aydınlanır.
## Sersemleme bitince katlar üstten alta katlanır, taban halka gibi dışa açılıp söner. Hayali duvarın çarpışması YOK.
## Görsel: plan/blender/katon/v2/katon_hiuchi_yagura.py → data/fx_katon_hiuchi_yagura.bin (palet I, kendi gölgelendiricisi).

const ID := "katon_hiuchi_yagura"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const IS_RENK := Color(1.0, 0.45, 0.35)

## Yanılsama gölgelendiricisi (palet I): üç keskin ton bandı, R'ye göre açılma (uzan), kesik kenarlı sönüş; dolgu kipinde yukarı akan
## seyrek yatay şeritler (alfa kesme, yarı saydamlık yok)
const SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 c0 : source_color = vec3(1.0, 0.827, 0.604);
uniform vec3 c1 : source_color = vec3(0.855, 0.278, 0.259);
uniform vec3 c2 : source_color = vec3(0.325, 0.129, 0.247);
instance uniform float uzan = 1.0;
instance uniform float sonum = 0.0;
instance uniform float ton_kay = 0.0;
instance uniform float salinim = 0.05;
instance uniform float dolgu = 0.0;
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
	// yanılsama titreşimi: yatay kıpırtı yükseldikçe artar, katlar aynı anda aynı yöne gitmez
	VERTEX.x += sin(t * 6.0 + VERTEX.y * 1.7) * salinim * (0.3 + vc.r);
	VERTEX.z += cos(t * 5.1 + VERTEX.y * 1.3) * salinim * (0.3 + vc.r);
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = TIME + vc.g * 7.0 + evre;
	float kenar = n3(vec3(UV.x * 9.0, UV.y * 9.0, t * 2.0));
	{ hd_k *= (hd_ken((uzan + (kenar - 0.5) * 0.06) - (vc.r))); }
	{ float _d = kenar - (sonum * 1.1 - 0.05); float _w = max(fwidth(_d), 1e-4); { hd_k *= (hd_ken((_d) - (-_w))); } ALPHA = clamp(_d / _w * 0.5 + 0.5, 0.0, 1.0);  }
	vec3 col;
	if (dolgu > 0.5) {
		// iç dolgu: yukarı akan ince şeritler, aralar boş
		float s = fract(UV.y * 7.0 - t * 0.55 + vc.g);
		{ hd_k *= (hd_ken((0.22 + ton_kay * 0.25) - (s))); }
		col = mix(c2, c1, hd_ken((0.07) - (s)));
	} else {
		float lek = n3(vec3(UV.x * 4.0 - t * 1.4, UV.y * 5.0, vc.g * 9.0));
		float ton = vc.b + (lek - 0.5) * 0.5 - vc.r * 0.25 + ton_kay;
		col = c2;
		col = mix(col, c1, hd_ken((ton) - (0.38)));
		col = mix(col, c0, hd_ken((ton) - (0.74)));
	}
	ALBEDO = col * (1.0 + 0.25 * ke_ad(0.6, ton_kay));

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""
static var _mat: ShaderMaterial


static func _m() -> ShaderMaterial:
	if _mat == null:
		var sh := Shader.new()
		sh.code = Game.sh(SH)
		_mat = ShaderMaterial.new()
		_mat.shader = sh
	return _mat


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if not tt:
		return
	var at = pj.gp(tt.global_position)
	var v := O.yukle(ID)
	var gor := {}
	if not v.is_empty():
		gor = _kule(pj, c, tt, at, v)
	pj.after(2.75, func():
		var c_l0: Node3D = __cw.get_ref()
		LazyFx.g("KatonFXB")._blast_marks(at + Vector3.UP * 2.0, 2.4)
		pj.hit(c_l0, at + Vector3.UP, 3.5, pj.inf(c_l0, ID, 1.2, {"knock": 10.0, "launch": 6.0, "kind": "heavy", "element": "katon", "burn": 3.0}))
		pj.shake(0.7))
	# --- oynanış (p_katon_hiuchi_yagura'dan birebir)
	if tt.has_method("apply_status"):
		tt.apply_status("stun", 2.6)
	pj.every(2.7, 0.08, func(i, _k):
		var c_l1: Node3D = __cw.get_ref()
		var tt_l1 = __ttw.get_ref()
		if i % 6 == 0 and pj.live(tt_l1):
			gor["yan"] = Time.get_ticks_msec()   # yanma anı: iç yüzler aydınlanır
			pj.hit(c_l1, tt_l1.global_position + Vector3.UP, tt_l1.radius + 0.3, pj.inf(c_l1, ID, 0.3, {"knock": 0.0, "kind": "light", "element": "katon", "burn": 1.5})), Callable())
	Sfx.play("fire", at, 0.8)


## Kule: tek kök, tek zaman çizelgesi (0 = atış). Dönen sözlük yanma anını görüntüye taşır.
static func _kule(pj, c: Node3D, tt: Node3D, at: Vector3, v: Dictionary) -> Dictionary:
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var gor := {"yan": 0}
	var M := _m()
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	var f: Vector3 = (c.global_position - at) * Vector3(1, 0, 1)
	kok.rotation.y = atan2(f.x, f.z) + PI * 0.25 if f.length() > 0.1 else randf() * TAU
	var uzak := O.kamera_uzak(at)
	var kurban: bool = tt is Player   # yanılsamanın içindeki oyuncu iç duvarları görür
	var temel := O.mi(v, "temel", M, {"uzan": 0.0, "salinim": 0.02})
	kok.add_child(temel)
	var katlar: Array = []   # [ana, kontur, dolgu|null, açılış başı, katlanış başı]
	for k in 3:
		var a := O.mi(v, "kat%d" % k, M, {"uzan": 0.0, "salinim": 0.05 + 0.02 * k})
		kok.add_child(a)
		var kn: MeshInstance3D = null
		if uzak < 40.0:   # ayrık çift kontur: biraz büyük, koyu, kendi evresiyle titreyen kopya
			kn = O.mi(v, "kat%d" % k, M, {"uzan": 0.0, "ton_kay": -0.45, "salinim": 0.09})
			kn.scale = Vector3(1.06, 1.0, 1.06)
			kn.position.y = 0.06
			kok.add_child(kn)
		var d: MeshInstance3D = null
		if kurban:
			d = O.mi(v, "dolgu%d" % k, M, {"uzan": 0.0, "dolgu": 1.0, "salinim": 0.03})
			kok.add_child(d)
		katlar.append([a, kn, d, 0.3 + k * 0.16, 2.66 - k * 0.09])
	var tepe := O.mi(v, "tepe", M, {"uzan": 0.0, "salinim": 0.08})
	kok.add_child(tepe)
	# dışarıdan görülen durum işareti: kurbanın başı üstünde dönen küçük kule halkası (kurban oyuncuysa gizli: içerideki görmez)
	var isaret: MeshInstance3D = null
	var __isaretw = O.zb(isaret)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if not kurban:
		isaret = O.mi(v, "isaret", M, {"uzan": 1.0, "ton_kay": 0.1})
		__isaretw = O.zb(isaret)
		O.sahne().add_child(isaret)
		isaret.scale = Vector3.ONE * 0.01
	var l := O.isik(kok, 0.0, 9.0, IS_RENK)
	if l:
		l.position = Vector3(0, 3.0, 0)
	Sfx.play("genjutsu", at, 0.75, 0.6)
	Sfx.play("clink", at, 0.35, 0.45)   # boğuk çan
	pj.after(0.32, func(): Sfx.play("earth", at, 0.55, 0.35))   # katlar kalkarken ahşap gıcırtısı
	var boy: float = float(tt.get("height")) if tt.get("height") != null else 1.8
	var yan0 := {"son": -1.0}
	O.surec(kok, 3.4, func(x: float):
		var isaret_l1: MeshInstance3D = __isaretw.get_ref()
		var tt_l1: Node3D = __ttw.get_ref()
		# yanma anı: iç yüzler ve çerçeve bir an aydınlanır
		var ys := 0.0
		if int(gor["yan"]) != int(yan0["son"]):
			yan0["son"] = gor["yan"]
			yan0["t"] = x
		if yan0.has("t") and x > 0.3:
			ys = clampf(1.0 - (x - float(yan0["t"])) / 0.22, 0.0, 1.0)
		# taban çizimi 0-0.3; çöküşte (2.75) halka gibi dışa açılıp söner
		temel.set_instance_shader_parameter("uzan", clampf(x / 0.3, 0.0, 1.0) * 1.05)
		if x > 2.75:
			var u := clampf((x - 2.75) / 0.5, 0.0, 1.0)
			temel.scale = Vector3(1.0 + 1.5 * (1.0 - pow(1.0 - u, 3.0)), 1.0 - 0.6 * u, 1.0 + 1.5 * (1.0 - pow(1.0 - u, 3.0)))
			temel.set_instance_shader_parameter("sonum", u)
			temel.set_instance_shader_parameter("ton_kay", 0.5 * (1.0 - u))
		for e in katlar:
			var ac := clampf((x - float(e[3])) / 0.22, 0.0, 1.0)
			var kap := clampf((x - float(e[4])) / 0.12, 0.0, 1.0)   # üstten alta katlanış
			var uz := (1.0 - pow(1.0 - ac, 2.0)) * 1.02 * (1.0 - kap)
			for j in 3:
				var m: MeshInstance3D = e[j]
				if m == null:
					continue
				m.set_instance_shader_parameter("uzan", uz)
				m.position.y = (0.06 if j == 1 else 0.0) - kap * 0.6
				if j == 2:
					m.set_instance_shader_parameter("ton_kay", 0.55 * ys)
				elif j == 0:
					m.set_instance_shader_parameter("ton_kay", 0.35 * ys)
		var tac := clampf((x - 0.78) / 0.14, 0.0, 1.0)
		var tkap := clampf((x - 2.5) / 0.1, 0.0, 1.0)
		tepe.set_instance_shader_parameter("uzan", tac * 1.02 * (1.0 - tkap))
		if is_instance_valid(isaret_l1):
			var ia := clampf((x - 0.3) / 0.2, 0.0, 1.0) * (1.0 - clampf((x - 2.55) / 0.15, 0.0, 1.0))
			var hp: Vector3 = tt_l1.global_position if is_instance_valid(tt_l1) else at
			isaret_l1.global_position = hp + Vector3.UP * (boy + 0.45)
			isaret_l1.rotation.y = x * 1.6
			isaret_l1.scale = Vector3.ONE * maxf(0.01, ia)
			isaret_l1.set_instance_shader_parameter("ton_kay", 0.1 + 0.5 * ys)
			if x > 2.75:
				isaret_l1.queue_free()
		if l:
			var ac0 := clampf((x - 0.3) / 0.4, 0.0, 1.0)
			l.light_energy = (2.2 * ac0 + 3.0 * ys) * (1.0 - clampf((x - 2.6) / 0.2, 0.0, 1.0)) + 6.0 * clampf(1.0 - absf(x - 2.8) / 0.25, 0.0, 1.0))
	# çöküş: tabandan kesik uçlu kıvılcımlar dışa savrulur (hasar anıyla aynı, önce değil)
	pj.after(2.75, func():
		if uzak < 40.0:
			var kk := O.kor(18 if uzak < 15.0 else 8, 1.2, Vector3.UP, 80.0, 3.0, 9.0, true, true)
			(kk.process_material as ParticleProcessMaterial).gravity = Vector3(0, -6.0, 0)
			var gr := Gradient.new()
			gr.colors = PackedColorArray([Color("FFD39A"), Color("DA4742"), Color("53213F")])
			var gt := GradientTexture1D.new()
			gt.gradient = gr
			(kk.process_material as ParticleProcessMaterial).color_ramp = gt
			O.sahne().add_child(kk)
			kk.global_position = at + Vector3.UP * 0.6
			kk.get_tree().create_timer(1.0).timeout.connect(kk.queue_free)
		Sfx.play("clink", at, 0.3, 0.5))
	return gor
