extends RefCounted
## Katon: Suyaki no Jutsu v2 (Katon rehberi kart 46, palet Y): alttan ısınarak fırınlaşan toprak plakaları.
## Oynanış eskisiyle birebir (katon_g6.suyaki / _firin): meşguliyet 0.8, hedef 22 m (yoksa 9 m önde zemin). Raiton Jūroku Chūshibari kafesi
## açıksa kafesin yerinde fırın (2.6 sn, 0.3 sn'de bir kafes içine bağ 0.6 / çamurluya 2.0 + hasar 0.3 yanık 3); yoksa oyuncuya ipucu ve
## yer kavrulur: yanan zemin (3 m, 4 sn), 3 sn boyunca 0.5 sn'de bir 3 m içine yavaşlama 0.8 (çamurluya bağ 1.2) + hasar 0.3 yanık 2.
## Görsel: plan/blender/katon/v2/katon_suyaki.py → data/fx_katon_suyaki.bin. Sınır, hacim ve artık izi ayrı: önce kenardaki kırık kil
## kabuğu, sonra kil plakalarının ek yerleri merkezden dışa sırayla kızarır, ortalar açık kiremit rengine döner ve matlaşır; hedefin
## ayağında sıcak hava çizgileri yükselir. Yavaşlama bitince soğur: önce plaka ortaları, EN SON ek yerlerinin içi kararır; kavruk kil izi kalır.
## Zemin şekli değişmez (plakalar zemine yatırılmış ince kabuk).

const ID := "katon_suyaki"
const BOYA := {
	"hava": [Vector3(0.13, 0.035, 0.008), Vector3(1, 0.27, 0.02), Vector3(2.3, 1, 0.07), Vector3(4.6, 3.6, 1), {"sik": Vector2(0.7, 6), "kontrast": 1.2, "yirt": 0.65, "delik": 0.28, "kontur": 0.04}],
	"ic": [Vector3(0.13, 0.035, 0.008), Vector3(1, 0.27, 0.02), Vector3(2.3, 1, 0.07), Vector3(4.6, 3.6, 1), {"sik": Vector2(2.5, 3), "kontrast": 1.5, "yirt": 0.25, "kontur": 0.12}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
## Y ailesi kızgın katman (açık → koyu)
const PAL := ["FFF0A8", "FFD35D", "FFA22E", "E0701C", "BA5A19", "542A1D"]
const ISIK := Color(1.0, 0.55, 0.2)
const PANIM := {"base": "palm", "bl": "k_katon_suyaki", "pre": 0.3, "post": 0.5, "kendi": true}

## zemine yatırma (her iki gölgelendiricide ortak metin)
const ZEMIN_GLSL := """
uniform float zh[121];        // zemin yükseklik ızgarası (11x11, dünya y - kök y): köşeler her karede zemine yatar (zemin şekli değişmez)
uniform vec4 zg = vec4(0.0, 0.0, 1.0, 0.0);   // x, z: ızgara köşesi (dünya), z: hücre boyu, w: etkin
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
float yatir(vec3 v, mat4 mm) {
	if (zg.w < 0.5) { return 0.0; }
	vec3 wp = (mm * vec4(v, 1.0)).xyz;
	return (zemin(wp.xz) + 0.05) / length(mm[1].xyz);
}
"""

## kil: sahne ışığı alan mat katı; ısı = plakanın kendi sırasına göre (G), ek yeri bandı (R küçük) kızarır, orta açık kiremit
const KIL_SH := """
shader_type spatial;
render_mode cull_disabled, diffuse_toon, specular_disabled;
uniform vec3 kil : source_color = vec3(0.329, 0.165, 0.114);
uniform vec3 kiremit : source_color = vec3(0.729, 0.353, 0.098);
uniform vec3 acik : source_color = vec3(0.80, 0.50, 0.31);
uniform vec3 kor : source_color = vec3(1.0, 0.827, 0.365);
instance uniform float isi = 0.0;    // ısınma ilerlemesi (0..1.4); plaka G sırasıyla tutuşur
instance uniform float sogu = 0.0;   // 0 sıcak, 1 soğudu (orta önce, ek yeri en son)
instance uniform float sonum = 0.0;  // kesik kenarla silinme
instance uniform float evre = 0.0;
""" + ZEMIN_GLSL + """
varying vec3 vc;
void vertex() {
	vc = COLOR.rgb;
	VERTEX.y += yatir(VERTEX, MODEL_MATRIX);
}
void fragment() {
	if (fract(sin(dot(floor(UV * vec2(6.0, 9.0)) + vc.g * 37.0, vec2(12.9898, 78.233))) * 43758.5453) < sonum) { discard; }
	float h = clamp((isi - vc.g) * 3.0, 0.0, 1.0);
	float r = vc.r;
	vec3 col = kil;
	vec3 em = vec3(0.0);
	if (h > 0.5 && r > 0.3) { col = kiremit * 0.8; }
	if (h > 0.9 && r > 0.65) { col = acik; }
	float orta = h * (1.0 - clamp(sogu * 1.6, 0.0, 1.0));
	float kenar = h * (1.0 - clamp(sogu * 1.05 - 0.05, 0.0, 1.0));
	if (r < 0.26 && kenar > 0.25) { col = kiremit; em = kiremit * 0.9; }
	if ((r < 0.12 && kenar > 0.5) || (r < 0.26 && orta > 0.85)) { col = kor; em = kor * 1.3; }
	ALBEDO = col;
	EMISSION = em;
	ROUGHNESS = 1.0;
}
"""
## ek yerlerinin altındaki kızgın katman: ışıksız bantlı akkor (merkezden dışa ısınır, soğurken en son kararır)
const DERZ_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 c0 : source_color = vec3(1.0, 0.941, 0.659);
uniform vec3 c1 : source_color = vec3(1.0, 0.827, 0.365);
uniform vec3 c2 : source_color = vec3(1.0, 0.635, 0.180);
uniform vec3 c3 : source_color = vec3(0.729, 0.353, 0.098);
uniform vec3 c4 : source_color = vec3(0.329, 0.165, 0.114);
instance uniform float isi = 0.0;     // 0 koyu .. 1 akkor
instance uniform float yayil = 0.0;   // ısınan yarıçap (R)
instance uniform float sonum = 0.0;
""" + ZEMIN_GLSL + """
varying vec3 vc;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() {
	vc = COLOR.rgb;
	VERTEX.y += yatir(VERTEX, MODEL_MATRIX);
}
void fragment() {
	if (h3(vec3(floor(UV * 40.0), 1.0)) < sonum) { discard; }
	float lek = n3(vec3(UV.x * 9.0 - TIME * 0.6, UV.y * 30.0, TIME * 0.3));
	float on = clamp((yayil - vc.r) * 6.0, 0.0, 1.0);
	float ton = isi * on * (0.75 + (lek - 0.5) * 0.5);
	vec3 col = c4;
	if (ton > 0.2) { col = c3; }
	if (ton > 0.45) { col = c2; }
	if (ton > 0.65) { col = c1 * 1.1; }
	if (ton > 0.82) { col = c0 * 1.15; }
	ALBEDO = col;
}
"""
static var _kil: ShaderMaterial
static var _derz_sh: Shader


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	# kanon (Zō): Raiton Jūroku Chūshibari'nin on altı sütunlu kafesi dev bir fırına döner, içindeki pişer; çamur kaplı beden sertleşip kilitlenir
	var now = Time.get_ticks_msec() / 1000.0
	for cg in Engine.get_meta("jurokuchu_cages", []):
		if float(cg["until"]) > now and Vector2(at.x - cg["at"].x, at.z - cg["at"].z).length() < float(cg["r"]) + 1.0:
			_firin(pj, c, v, cg["at"], float(cg["r"]))
			return
	if c is Player:   # kanon: fırını Raiton'un on altı sütunlu kafesi kurar; kafes yoksa yalnız yer kavrulur
		Hud.msg("Suyaki fırını için hedef önce Raiton: Jūroku Chūshibari kafesine alınmalı.", Color(1.0, 0.7, 0.4))
	var uzak := O.kamera_uzak(at)
	_zemin(v, at, uzak)
	# --- oynanış
	GroundFX.add(at, "burning", 3.0, 4.0, c)
	pj.every(3.0, 0.5, func(_i, _k):
		var c_l0: Node3D = __cw.get_ref()
		for e in pj.enemies_near(c_l0, at, 3.0):
			if pj.live(e):
				if e.has_method("apply_status"):
					e.apply_status("slow", 0.8)
					if e.has_method("has_status") and e.has_status("mud"):
						e.apply_status("bind", 1.2)   # kanon: üstündeki çamur pişip sertleşir
				pj.hit(c_l0, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c_l0, ID, 0.3, {"knock": 0.0, "kind": "light", "element": "katon", "burn": 2.0}))
				_hava(v, e, uzak), Callable())
	Sfx.play("fire", at, 0.7)


static func _kil_mat() -> ShaderMaterial:
	if _kil == null:
		var sh := Shader.new()
		sh.code = Game.sh(KIL_SH)
		_kil = ShaderMaterial.new()
		_kil.shader = sh
	return _kil


## Kavrulan yer: sınır kabuğu (0-0.15 sn) → plakalar merkezden dışa ısınır (0-0.8 sn) → 3.0 sn'ye dek kızgın → 3.0-4.2 soğuma
## (orta önce, ek yeri en son) → 4.1-4.6 silinir; kavruk iz 3 sn'de bırakılır.
static func _zemin(v: Dictionary, at: Vector3, uzak: float) -> void:
	const R := 3.0
	const SON := 4.6
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	var bas := Basis(Vector3.UP, randf() * TAU)
	var ag := Node3D.new()
	kok.add_child(ag)
	ag.basis = bas.scaled(Vector3.ONE * R)
	var iz := _izgara(at, R * 1.15)
	var kil := ShaderMaterial.new()   # bu atışın kendi zemin ızgarası
	kil.shader = _kil_mat().shader
	kil.set_shader_parameter("zh", iz[0])
	kil.set_shader_parameter("zg", iz[1])
	if _derz_sh == null:
		_derz_sh = Shader.new()
		_derz_sh.code = Game.sh(DERZ_SH)
	var dm := ShaderMaterial.new()
	dm.shader = _derz_sh
	dm.set_shader_parameter("zh", iz[0])
	dm.set_shader_parameter("zg", iz[1])
	var parca := {}
	for ad in (["derz", "plaka", "sinir"] if uzak < 80.0 else ["derz", "plaka"]):
		var m := MeshInstance3D.new()
		m.mesh = (v["m"] as Dictionary)[ad]
		m.custom_aabb = AABB(Vector3(-1.2, -2.0, -1.2), Vector3(2.4, 4.0, 2.4))   # zemine yatırma gölgelendiricide: kırpılmasın
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.material_override = dm if ad == "derz" else kil
		ag.add_child(m)
		parca[ad] = m
	var l := O.isik(kok, 2.5, 8.0, ISIK)
	if l:
		l.position = Vector3.UP * 0.8
	var kz: GPUParticles3D = null
	var __kzw = O.zb(kz)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if uzak < 40.0:
		kz = O.kor(14 if uzak < 20.0 else 6, 2.2, Vector3.UP, 20.0, 1.0, 3.0, false, true)
		__kzw = O.zb(kz)
		(kz.process_material as ParticleProcessMaterial).scale_max = 0.8
		kok.add_child(kz)
		kz.position = Vector3.UP * 0.1
	var isi: MeshInstance3D = null
	if uzak < 25.0:
		isi = MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(6.5, 2.4)
		isi.mesh = q
		isi.material_override = O.isi_mat()
		isi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		kok.add_child(isi)
		isi.position = Vector3.UP * 1.1
	var iz_kondu := [false]
	O.surec(kok, SON, func(x: float):
		var kz_l0: GPUParticles3D = __kzw.get_ref()
		var isin := clampf(x / 0.8, 0.0, 1.0)
		var sogu := clampf((x - 3.0) / 1.2, 0.0, 1.0)
		var sil := clampf((x - 4.1) / 0.5, 0.0, 1.0)
		if parca.has("sinir"):
			(parca["sinir"] as MeshInstance3D).set_instance_shader_parameter("isi", 1.4 * clampf(x / 0.15, 0.0, 1.0))
			(parca["sinir"] as MeshInstance3D).set_instance_shader_parameter("sogu", sogu)
			(parca["sinir"] as MeshInstance3D).set_instance_shader_parameter("sonum", maxf(1.0 - x / 0.15, sil))
		var pl = parca["plaka"]
		pl.set_instance_shader_parameter("isi", 1.4 * isin)
		pl.set_instance_shader_parameter("sogu", sogu)
		pl.set_instance_shader_parameter("sonum", sil)
		var dz = parca["derz"]
		# ek yerlerinin içi: merkezden dışa kızarır, soğurken EN SON kararır
		dz.set_instance_shader_parameter("yayil", 1.2 * isin)
		dz.set_instance_shader_parameter("isi", 1.0 - clampf((sogu - 0.5) / 0.5, 0.0, 1.0))
		dz.set_instance_shader_parameter("sonum", sil)
		if l:
			l.light_energy = 2.5 * isin * (1.0 - sogu)
		if kz_l0 and sogu > 0.0:
			kz_l0.emitting = false
		if isi:
			isi.set_instance_shader_parameter("guc", 1.2 * isin * (1.0 - sogu))
		if x > 3.0 and not iz_kondu[0]:
			iz_kondu[0] = true
			_iz(v, at, R * 2.3, 7.0))


## hedefin ayağında yükselen sıcak hava çizgileri (yalnız görsel, oynanış döngüsünden)
static func _hava(v: Dictionary, e: Node3D, uzak: float) -> void:
	if uzak > 45.0 or not is_instance_valid(e):
		return
	var m := O.mi(v, "hava", _boya("hava"), {"dalga": 0.0, "salinim": 0.04, "akis": 2.0, "ton_kay": 0.1})
	O.sahne().add_child(m)
	var p0: Vector3 = Game.jutsu_floor_at(e.global_position + Vector3.UP)
	m.global_position = p0
	m.rotation.y = randf() * TAU
	O.surec(m, 0.5, func(x: float):
		m.scale = Vector3(2.2, 1.9 * clampf(x / 0.15, 0.1, 1.0), 2.2)
		m.global_position = p0 + Vector3.UP * x * 1.2
		m.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.3, 0.0, 1.0)))


## Fırın (Raiton kafesi + Suyaki, kanon Zō): 16 kil dilim kubbe kurulur, ek yerlerinden içteki kızgın kubbe görünür; 2.6 sn sonra
## çatlayıp dilim dilim dışa savrulur. Oynanış eski _firin'den birebir (kafes yükselişi 0.5'i geçmeden vurmaz).
static func _firin(pj, c: Node3D, v: Dictionary, at: Vector3, r: float) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var dur = 2.6
	var H = 3.6
	var ol = Vector3(r * 1.07, H, r * 1.07)
	var kiln = Node3D.new()
	var __kilnw = O.zb(kiln)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	pj.scene_add(kiln, at)
	var kil := _kil_mat()
	var dil: Array = []
	for k in 16:
		var pv := Node3D.new()
		pv.rotation.y = k * TAU / 16.0
		kiln.add_child(pv)
		var m := O.mi(v, "dilim", kil, {"isi": 1.4, "sogu": 0.0})
		m.scale = ol
		pv.add_child(m)
		dil.append(pv)
	var ic := O.mi(v, "ic", _boya("ic"), {"dalga": 0.01, "salinim": 0.0, "akis": 1.5})
	ic.scale = ol
	kiln.add_child(ic)
	kiln.scale = Vector3(1.0, 0.02, 1.0)
	var tw = kiln.create_tween()
	tw.tween_property(kiln, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(dur)
	tw.tween_callback(func():
		# fırın çatlayıp dilim dilim dışa savrulur
		var top = at + Vector3.UP * H * 0.5
		var kz := O.kor(40, r * 0.5, Vector3.UP, 95.0, 5.0, 13.0, true, true)
		O.sahne().add_child(kz)
		kz.global_position = top
		kz.get_tree().create_timer(1.0).timeout.connect(kz.queue_free)
		var fl := Node3D.new()
		O.sahne().add_child(fl)
		fl.global_position = top
		var lf := O.isik(fl, 10.0, r * 4.0, ISIK)
		O.surec(fl, 0.7, func(x: float):
			if lf:
				lf.light_energy = 10.0 * (1.0 - x / 0.7))
		O.surec(ic, 0.35, func(x: float):
			ic.scale = ol * (1.0 + 0.4 * x / 0.35)
			ic.set_instance_shader_parameter("ton_kay", 0.4)
			ic.set_instance_shader_parameter("sonum", x / 0.35))
		for k in 16:
			var pv: Node3D = dil[k]
			var a = (k + 0.0) * TAU / 16.0
			var dv = Vector3(cos(a), 0, -sin(a))
			var tp = pv.create_tween().set_parallel()
			tp.tween_property(pv, "position", dv * r * randf_range(0.5, 1.1), 0.75).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			tp.tween_property(pv, "rotation", Vector3(dv.z, pv.rotation.y, -dv.x) * Vector3(randf_range(0.9, 1.4), 1.0, randf_range(0.9, 1.4)), 0.75).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			var m: MeshInstance3D = pv.get_child(0)
			var m_kutu := [m]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
			tp.tween_method(func(x: float):
				var m_can = VFX.canli(m_kutu)
				if is_instance_valid(m_can):
					m_can.set_instance_shader_parameter("sogu", x)
					m_can.set_instance_shader_parameter("sonum", clampf((x - 0.75) / 0.25, 0.0, 1.0)), 0.0, 1.0, 1.25)
		pj.shake(0.6))
	tw.tween_interval(1.3)
	tw.tween_callback(kiln.queue_free)
	_iz(v, at, r * 2.6, 8.0)
	var lkok := Node3D.new()
	O.sahne().add_child(lkok)
	lkok.global_position = at + Vector3.UP * H * 0.6
	O.isik(lkok, 7.0, r * 4.0, ISIK)
	O.surec(lkok, dur + 0.4, func(_x: float): pass)
	pj.every(dur, 0.1, func(i, _k):
		var c_l5: Node3D = __cw.get_ref()
		var kiln_l5 = __kilnw.get_ref()
		if not is_instance_valid(kiln_l5) or kiln_l5.scale.y < 0.5:
			return
		if i % 3 == 0:
			for e in pj.enemies_near(c_l5, at, r + 0.3):
				if pj.live(e):
					if e.has_method("apply_status"):
						e.apply_status("bind", 0.6 if not (e.has_method("has_status") and e.has_status("mud")) else 2.0)
					pj.hit(c_l5, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c_l5, ID, 0.3, {"knock": 0.0, "kind": "light", "element": "katon", "burn": 3.0})), Callable())
	Sfx.play("fire", at, 0.6)


## pişmiş kil artığı (kendi dokusu): boy sn kalır, 2 sn'de silinir
static func _iz(v: Dictionary, at: Vector3, boy: float, sure: float) -> void:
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


## Zemin yükseklik ızgarası (11x11, kök yüksekliğine göre): gölgelendirici köşeleri her karede buna yatırır
static func _izgara(at: Vector3, yarim: float) -> Array:
	const N := 11
	var hs := PackedFloat32Array()
	hs.resize(N * N)
	var hucre := yarim * 2.0 / (N - 1)
	for j in N:
		for i in N:
			var w := at + Vector3(-yarim + i * hucre, 1.5, -yarim + j * hucre)
			hs[j * N + i] = Game.jutsu_floor_at(w).y - at.y
	return [hs, Vector4(at.x - yarim, at.z - yarim, hucre, 1.0)]
