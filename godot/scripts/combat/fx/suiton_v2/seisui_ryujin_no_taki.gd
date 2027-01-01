extends RefCounted
## Suien Hiden: Seisui Ryūjin no Taki v2 — Suiton rehberi kart 113: şelale, kutsal havuz, sarılarak yükselen iki ejder ve ortak dalış.
## Oynanış eskisiyle birebir (suiton_g24.seisui_ryujin): menzil 30, hedef noktası (SuienFX._spot, 14 m), meşguliyet 2.4, "seal" 2.2,
## Suien çarpanı (>1 → ölçek 1.3), can bedeli %10 (en az 1 kalır); 0.55 sn havuz isabeti 11×S (0.5 × çarpan, ağır, ıslak 8, yavaş 2.5),
## 2.55 sn ortak dalış isabeti 14×S (2.3 × çarpan, itme 26, fırlatma 14, duraklama 0.16, ıslak 8, sersemletme 0.8 büyük / 1.6),
## sarsıntılar 0.15 / 0.3 / 0.7, SavasSuyu 14 m³, sesler (şelale, yükseliş, 2.1 sn yüklenme, darbe).
## Görsel: plan/blender/suiton/v2/seisui_ryujin_no_taki.py → data/fx_seisui_ryujin_no_taki.bin.
##   0-0.70 şelale: gökte ince yarık → geniş perde, yukarıdan aşağı dolar; 0.55 havuz (gerçek 11×S yarıçap) açılır.
##   0.75-2.05 iki ejder havuzun iki yanından karşı fazda sarmal yükselir (gövde kendi gölgelendiricisiyle sarmal yola bükülür;
##   kafalar 180° ayrık: boynuzlar çarpışmaz). 2.05-2.10 kısa duraklama, kafalar içe döner; 2.10-2.55 ortak dalış, tek merkezde
##   tek taç; zemin dalgası gerçek 14×S yarıçapa yayılır, halkalar büyükten küçüğe sakinleşir. Güçlendirilmiş: ölçek 1.3 (yalnız görsel).

const ID := "seisui_ryujin_no_taki"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const N := 160

static var _yollar := {}    # taraf -> {"p": PackedVector3Array, "u": PackedVector3Array, "ds", "em", "tepe", "yer"}
static var _emat := {}

## Ejder gölgelendiricisi: ortak su malzemesinin (3 bant, kesik köpük, kenar ışığı) aynısı; köşe gövde boyunca (z = baştan uzaklık)
## sarmal yola bükülür. bas_s = başın yol üzerindeki yeri (m). Gövde yılan gibi yana dalgalanır (kafa sabit).
const EJDER_SH := """
shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform vec3 c0 : source_color = vec3(0.031, 0.373, 0.333);
uniform vec3 c1 : source_color = vec3(0.153, 0.737, 0.541);
uniform vec3 c2 : source_color = vec3(0.776, 1.0, 0.859);
uniform vec3 yol[160];
uniform vec3 ust[160];
uniform float ds = 1.0;
uniform float kopuk_esik = 0.6;
instance uniform float bas_s = 0.0;
instance uniform float sonum = 0.0;
instance uniform float kopuk = 1.0;
instance uniform float evre = 0.0;
varying vec4 vc;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() {
	vc = COLOR;
	float s = bas_s - VERTEX.z;
	float L = ds * 159.0;
	float fi = clamp(s / ds, 0.0, 158.999);
	int i = int(floor(fi));
	float f = fi - float(i);
	int i2 = min(i + 2, 159);
	vec3 t0 = yol[i + 1] - yol[i];
	vec3 t1 = yol[i2] - yol[i + 1];
	if (i2 == i + 1) { t1 = t0; }
	vec3 T = normalize(mix(t0, t1, f));
	vec3 p = mix(yol[i], yol[i + 1], f);
	if (s < 0.0) { p = yol[0] + normalize(yol[1] - yol[0]) * s; }
	if (s > L) { p = yol[159] + T * (s - L); }
	vec3 U = normalize(mix(ust[i], ust[i + 1], f));
	U = normalize(U - T * dot(U, T));
	vec3 R = cross(T, U);
	float t = TIME + evre;
	float yan = sin(s * 0.42 - t * 7.0) * 0.4 * smoothstep(2.0, 9.0, VERTEX.z);
	vec3 lp = VERTEX;
	lp.y += (n3(VERTEX * 1.3 + vec3(0.0, 0.0, -t * 3.0)) - 0.5) * 0.12;
	VERTEX = p + R * (lp.x + yan) + U * lp.y;
	NORMAL = normalize(R * NORMAL.x + U * NORMAL.y - T * NORMAL.z);
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = TIME + evre;
	float lek = n3(vec3(UV.x * 18.0 - t * 2.5, UV.y * 5.0, vc.b * 7.0));
	float d = vc.a + (lek - 0.5) * 0.15 - sonum * 1.15;
	float aw = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((d) - (-aw))); }
	ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
	
	float kp = vc.g * kopuk + (lek - 0.5) * 0.35;
	float w = clamp(fwidth(kp) * 0.75, 1e-4, 0.08);
	float fo = smoothstep(kopuk_esik - w, kopuk_esik + w, kp);
	ALBEDO = mix(c1, c2, fo);
	ROUGHNESS = 0.6;
	EMISSION = c2 * fo * 0.25;

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	vec3 b = mix(c0, c1, smoothstep(-0.1 - w, -0.1 + w, nl));
	b = mix(b, mix(c1, c2, 0.45), smoothstep(0.62 - w, 0.62 + w, nl));
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b / max(c1, vec3(0.02)) * 0.85;
	float r = 1.0 - max(dot(NORMAL, VIEW), 0.0);
	float rw = clamp(fwidth(r), 1e-3, 0.05);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * smoothstep(0.78 - rw, 0.78 + rw, r) * max(nl + 0.3, 0.0) * 0.6;
}
"""


static func _S():
	return LazyFx.g("SuienFX")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 30.0)
	var at: Vector3 = _S()._spot(pj, c, tt, 14.0)
	pj.busy(c, 2.4)
	_S()._face(c, at)
	pj.anim(c, "seal", 2.2)
	var m: float = _S()._mult(c)
	var hero := m > 1.0
	var S := 1.3 if hero else 1.0
	if c.get("hp") != null and c.get("max_hp") != null:
		c.hp = maxf(1.0, c.hp - c.max_hp * 0.1)
	_gorsel(at, S, c.global_position)
	Sfx.play("water", at, 0.5, 1.0)
	pj.shake(0.15)
	var h := {"c": c}   # geç çalışan işlevler düğüm yakalamaz (atan silinirse hata yağmuru)
	pj.after(0.55, func():   # yerde kutsal havuz
		pj.shake(0.3)
		var c2 = h["c"]
		if not is_instance_valid(c2) or not pj.live(c2):
			return
		var hits: Array = pj.hit(c2, at + Vector3.UP * 1.5, 11.0 * S, pj.inf(c2, ID, 0.5 * m, {"knock": 0.0, "kind": "heavy", "element": "suiton"}))
		for e in hits:
			pj.st(e, "wet", 8.0)
			pj.st(e, "slow", 2.5))
	pj.after(0.75, func(): Sfx.play("water", at, 0.6, 1.0))
	pj.after(2.1, func(): Sfx.play("charge", at, 0.6, 0.8))
	pj.after(2.55, func():
		var c3 = h["c"]
		if not is_instance_valid(c3) or not pj.live(c3):
			return
		var R := 14.0 * S
		var hits: Array = pj.hit(c3, at + Vector3.UP * 2.0, R, pj.inf(c3, ID, 2.3 * m, {"knock": 26.0, "launch": 14.0, "kind": "heavy", "element": "suiton", "hitstop": 0.16}))
		for e in hits:
			pj.st(e, "wet", 8.0)
			pj.st(e, "stun", 0.8 if _S()._big(e) else 1.6)
		pj.shake(0.7)
		_carp(at, S, R)
		SavasSuyu.bas(at, 14.0)
		Sfx.play("boom", at, 0.6, 1.0)
		Sfx.play("water", at, 0.5, 1.0))


# ------------------------------------------------------------------ yol (yerel, S = 1; düğüm ölçeği S)
static func _yol(taraf: int) -> Dictionary:
	if _yollar.has(taraf):
		return _yollar[taraf]
	var th0 := 0.0 if taraf == 0 else PI
	var ham := PackedVector3Array()
	var r0 := 5.5
	# yer altı düz giriş (kuyruk başta yerin altında bekler)
	for k in 20:
		ham.append(Vector3(cos(th0) * r0, -34.0 + 26.0 * k / 20.0, sin(th0) * r0))
	# sarmal: 1.6 tur, yarıçap 5.5 → 3.7, -8 → 28 m
	var NH := 220
	for k in NH + 1:
		var f := float(k) / NH
		var th := th0 + f * 1.6 * TAU
		var r := r0 - 1.8 * f
		ham.append(Vector3(cos(th) * r, -8.0 + 36.0 * f, sin(th) * r))
	# tepe yayı + dalış: içe dönüp merkeze çakılır, yerin altına devam eder (kafalar yan yana: ±1 m kayık)
	var H := ham[ham.size() - 1]
	var Ht := (H - ham[ham.size() - 2]).normalized()
	var yan := Vector3(1.1 if taraf == 0 else -1.1, 0, 0)
	var kn: Array = [ham[ham.size() - 6], H, H + Ht * 5.0 + Vector3(0, 3.0, 0), yan + Vector3(0, 34.0, 0), yan * 0.5 + Vector3(0, 17.0, 0),
		Vector3(0, 0, 0), Vector3(0, -12.0, 0), Vector3(0, -32.0, 0)]
	var tepe_k := 3
	var yer_k := 5
	var isaret := {}
	for k in range(1, kn.size() - 2):
		var p0: Vector3 = kn[k - 1]
		var p1: Vector3 = kn[k]
		var p2: Vector3 = kn[k + 1]
		var p3: Vector3 = kn[k + 2]
		for j in range(1, 25):
			var u := j / 24.0
			ham.append(0.5 * ((2.0 * p1) + (-p0 + p2) * u + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * u * u + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * u * u * u))
		if k + 1 == tepe_k:
			isaret["tepe"] = ham.size() - 1
		if k + 1 == yer_k:
			isaret["yer"] = ham.size() - 1
	ham.append(Vector3(0, -32.0, 0))
	# yay uzunluğu
	var sl := PackedFloat32Array()
	sl.append(0.0)
	for k in range(1, ham.size()):
		sl.append(sl[k - 1] + ham[k].distance_to(ham[k - 1]))
	var Lt: float = sl[sl.size() - 1]
	var ds := Lt / (N - 1)
	var p := PackedVector3Array()
	var jj := 0
	for k in N:
		var s := k * ds
		while jj < ham.size() - 2 and sl[jj + 1] < s:
			jj += 1
		var f := clampf((s - sl[jj]) / maxf(1e-4, sl[jj + 1] - sl[jj]), 0.0, 1.0)
		p.append(ham[jj].lerp(ham[jj + 1], f))
	# sırt yönü: dışa (sarmal merkezinden) başlar, paralel taşınır
	var ud := PackedVector3Array()
	var T0 := (p[1] - p[0]).normalized()
	var up := Vector3(cos(th0), 0, sin(th0))
	up = (up - T0 * up.dot(T0)).normalized()
	for k in N:
		var T := (p[mini(k + 1, N - 1)] - p[maxi(k - 1, 0)]).normalized()
		up = (up - T * up.dot(T)).normalized()
		ud.append(up)
	# önemli yerler (yay uzunluğu): pool yüzeyine çıkış, tepe, yere çakılış
	var em := 0.0
	for k in ham.size():
		if ham[k].y > -0.4:
			em = sl[k]
			break
	var d := {"p": p, "u": ud, "ds": ds, "em": em, "tepe": sl[int(isaret.get("tepe", 0))], "yer": sl[int(isaret.get("yer", 0))]}
	_yollar[taraf] = d
	return d


static func _ejder_mat(taraf: int) -> ShaderMaterial:
	if _emat.has(taraf):
		return _emat[taraf]
	if not _emat.has("_sh"):
		var sh := Shader.new()
		sh.code = Game.sh(O.boyali(EJDER_SH))
		_emat["_sh"] = sh
	var y := _yol(taraf)
	var mt := ShaderMaterial.new()
	mt.shader = _emat["_sh"]
	var r: Array = O.AILE["G"]
	for k in 3:
		mt.set_shader_parameter("c%d" % k, Color(r[k]))
	mt.set_shader_parameter("yol", y["p"])
	mt.set_shader_parameter("ust", y["u"])
	mt.set_shader_parameter("ds", y["ds"])
	mt.set_shader_parameter("kopuk_esik", 0.6)
	_emat[taraf] = mt
	return mt


## Başın yoldaki yeri (yay uzunluğu) zamana göre: 0.75-2.05 yükseliş, 2.05-2.10 duraklama + içe dönüş, 2.10-2.55 dalış, sonra yere gömülür
static func _bas_s(y: Dictionary, x: float, gecik: float) -> float:
	var em: float = y["em"]
	var tp: float = y["tepe"]
	var yr: float = y["yer"]
	if x < 0.75 + gecik:
		return em - 3.0
	if x < 2.05:
		var u := clampf((x - 0.75 - gecik) / (1.3 - gecik), 0.0, 1.0)
		u = u * u * (3.0 - 2.0 * u)
		return lerpf(em - 3.0, tp - 2.0, u)
	if x < 2.1:
		return lerpf(tp - 2.0, tp, (x - 2.05) / 0.05)
	if x < 2.55:
		var u := (x - 2.1) / 0.45
		return lerpf(tp, yr, u * u)
	return yr + 45.0 * (x - 2.55)


# ------------------------------------------------------------------ görsel
static func _gorsel(at: Vector3, S: float, cpos: Vector3):
	var v := O.yukle(ID)
	if v.is_empty():
		return null
	var G := O.su("G", 0.6)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	var yon := cpos - at
	yon.y = 0.0
	kok.rotation.y = atan2(yon.x, yon.z) if yon.length() > 0.1 else randf() * TAU   # iki baş atanın görüşüne yan yan gelir
	kok.scale = Vector3.ONE * S
	var fall := O.mi(v, "selale", G, {"akis": 6.0, "dalga": 0.15, "salinim": 0.0, "kopuk": 1.0, "sonum": 1.0})
	fall.scale = Vector3(0.06, 1.0, 0.06)
	kok.add_child(fall)
	var pool := O.mi(v, "havuz", G, {"akis": 0.4, "dalga": 0.03, "kopuk": 1.0})
	pool.scale = Vector3.ONE * 0.01
	pool.visible = false
	kok.add_child(pool)
	var ej: Array = []
	for k in 2:
		var e := O.mi(v, "ejder", _ejder_mat(k), {"bas_s": 0.0, "sonum": 0.0, "kopuk": 1.0})
		e.custom_aabb = AABB(Vector3(-16, -40, -16), Vector3(32, 90, 32))
		e.visible = false
		kok.add_child(e)
		ej.append(e)
	var dm: GPUParticles3D = null
	if O.kamera_uzak(at) < 70.0:
		dm = O.damla(24, 3.0, Vector3.UP, 40.0, 4.0, 9.0, ["C6FFDB", "27BC8A"], false)
		(dm.process_material as ParticleProcessMaterial).scale_min = 2.0
		(dm.process_material as ParticleProcessMaterial).scale_max = 4.0
		dm.emitting = false
		kok.add_child(dm)
	O.surec(kok, 4.2, func(x: float):
		# şelale: 0-0.1 ince yarık, 0.1-0.45 perde genişler; yukarıdan aşağı dolar (0-0.6); 2.55'ten sonra son su düşer, kesilir
		var ac := 1.0 - pow(1.0 - clampf((x - 0.08) / 0.37, 0.0, 1.0), 2.0)
		fall.scale = Vector3(lerpf(0.06, 1.0, ac), 1.0, lerpf(0.06, 1.0, ac))
		var dol := 1.0 - clampf(x / 0.6, 0.0, 1.0)
		var bit := clampf((x - 2.55) / 0.55, 0.0, 1.0)
		fall.position.y = -22.0 * bit * bit
		fall.set_instance_shader_parameter("sonum", maxf(dol, bit))
		fall.visible = bit < 1.0
		# havuz: 0.55'te açılır (0.4 sn), 3.3'ten sonra çekilir
		if x >= 0.55:
			pool.visible = true
			var pu := 1.0 - pow(1.0 - clampf((x - 0.55) / 0.4, 0.0, 1.0), 2.0)
			pool.scale = Vector3(maxf(0.01, pu), 1.0, maxf(0.01, pu))
			pool.set_instance_shader_parameter("sonum", clampf((x - 3.3) / 0.9, 0.0, 1.0))
			pool.set_instance_shader_parameter("kopuk", 1.0 + 0.6 * clampf(1.0 - absf(x - 0.75) / 0.2, 0.0, 1.0))
		# ejderler
		for k in 2:
			var e: MeshInstance3D = ej[k]
			var y := _yol(k)
			e.visible = x > 0.7
			e.set_instance_shader_parameter("bas_s", _bas_s(y, x, 0.0 if k == 0 else 0.06))
			e.set_instance_shader_parameter("sonum", clampf((x - 2.62) / 0.6, 0.0, 1.0))
		# çıkışta havuzdan kopan ağır damlalar (0.75-1.3)
		if dm:
			dm.emitting = x > 0.75 and x < 1.3)
	return kok


## Ortak dalışın darbesi: tek taç, gerçek yarıçapa zemin dalgası, büyükten küçüğe sakinleşen halkalar, damlalar, ıslak iz
static func _carp(at: Vector3, S: float, R: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var G := O.su("G", 0.6)
	var uzak := O.kamera_uzak(at)
	var tc := O.mi(v, "tac", G, {"akis": 3.0, "dalga": 0.2, "salinim": 0.3, "kopuk": 1.0})
	O.sahne().add_child(tc)
	tc.global_position = at
	tc.rotation.y = randf() * TAU
	tc.scale = Vector3.ONE * 0.01
	O.surec(tc, 1.1, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.22, 0.0, 1.0), 3.0)
		tc.scale = Vector3(S * (0.4 + 0.75 * u), S * maxf(0.02, u) * (1.0 - 0.35 * clampf((x - 0.4) / 0.7, 0.0, 1.0)), S * (0.4 + 0.75 * u))
		tc.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.65, 0.0, 1.0)))
	var dl := O.mi(v, "dalga", G, {"akis": 2.0, "dalga": 0.15, "salinim": 0.2, "kopuk": 1.0})
	O.sahne().add_child(dl)
	dl.global_position = at + Vector3.UP * 0.05
	dl.rotation.y = randf() * TAU
	dl.scale = Vector3.ONE * 0.01
	O.surec(dl, 1.0, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.45, 0.0, 1.0), 2.5)
		var r := R / 14.0 * lerpf(0.15, 1.0, u)
		dl.scale = Vector3(r, S * lerpf(1.8, 0.5, u), r)
		dl.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.55, 0.0, 1.0)))
	# halkalar: büyükten küçüğe sakinleşir (büyük önce söner)
	for k in 3:
		var hk := O.mi(v, "halka", G, {"akis": 1.0, "dalga": 0.0, "kopuk": 1.0})
		O.sahne().add_child(hk)
		hk.global_position = at + Vector3.UP * 0.08
		hk.rotation.y = randf() * TAU
		var hedef := R * (0.85 - 0.25 * k)
		var omur := 1.5 + 0.45 * k   # büyük halka (k=0) önce söner
		hk.scale = Vector3.ONE * 0.01
		O.surec(hk, 2.6, func(x: float):
			var u := 1.0 - pow(1.0 - clampf((x - 0.15 * k) / 1.2, 0.0, 1.0), 2.0)
			hk.scale = Vector3(maxf(0.01, hedef * u), S * 6.0, maxf(0.01, hedef * u))
			hk.set_instance_shader_parameter("sonum", clampf((x - (omur - 0.6)) / 0.6, 0.0, 1.0)))
	if uzak < 80.0:
		var dm := O.damla(40 if uzak < 35.0 else 16, 4.0 * S, Vector3.UP, 55.0, 9.0, 18.0, ["C6FFDB", "27BC8A"], true)
		(dm.process_material as ParticleProcessMaterial).scale_min = 3.0
		(dm.process_material as ParticleProcessMaterial).scale_max = 6.0
		dm.lifetime = 1.6
		O.sahne().add_child(dm)
		dm.global_position = at + Vector3.UP * 2.0
		dm.get_tree().create_timer(2.2).timeout.connect(dm.queue_free)
	O.YI.ekle(at, R, O.YI.SU, 20.0)
	O.YI.ekle(at, R * 1.2, O.YI.RUZGAR, 1.0, Vector3.ZERO, 1.4)
