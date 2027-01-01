extends RefCounted
## Gudōkasa v2 (Katon rehberi kart 28): merkez sapından radyal açılan siyah şemsiye. Palet O.
## Oynanış eskisiyle birebir (katon_fx_c.gudokasa): meşguliyet 0.6; şemsiye düğümü yapanın çocuğu (yerel 0, 1.4, 1.4; X'te 90°);
## 5 sn boyunca her 0.06 sn, şemsiyeye 2.8 m'den yakın yabancı mermi silinir; bitişte (yapan yaşıyorsa) önüne hit_zone 7 m / 80° /
## 3 m, hasar 1.0 (knock 14); oyuncuya 5 sn "Arayış Şemsiyesi" (zırh 0.7). Görsel: plan/blender/katon/v2/gudokasa.py → data/fx_gudokasa.bin.
## Küre yassılaşır, kenarından 12 ince kaburga açılır (alt yüz mat, çevre keskin); silinen merminin çöküntüsü yalnız komşu iki kaburgaya
## akar; kapanışta kenar geri sarılır, küre büzülür, öne koyu silme halkaları ve pullar gider.

const ID := "gudokasa"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
## eski etkin zamanlama (two_palm, 0.2 sn hazırlık / 0.5 sn toparlanma); kendi 60 kare/sn klibi: ön kol baş hizasına kalkar
const PANIM := {"base": "two_palm", "bl": "k_gudokasa", "pre": 0.2, "post": 0.5, "kendi": true}

const KASA_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// arayış şemsiyesi: gövde #07070A, kaburga #242432, dar kenar ışığı #C8C9DB; alt yüz mat (kenar ışığı yok)
instance uniform float acik = 0.0;      // 0 kapalı (küreye sarılı) … 1 açık
instance uniform float cokuk = 0.0;     // darbe çöküntüsü
instance uniform float cokuk_a = 0.0;   // çöküntünün açısı (0..1)
instance uniform float wob = 0.0;
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
varying float u_;
varying float kab;
varying float alt_;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() {
	u_ = COLOR.r;
	kab = COLOR.b;
	alt_ = step(NORMAL.y, -0.2);
	float a = clamp(acik, 0.0, 1.0);
	float e = 1.0 - pow(1.0 - a, 3.0);
	vec3 v = VERTEX;
	// açılış: kenar en son açılır, kapanırken önce kenar geri (sapa doğru) sarılır
	float yay = clamp(e * 1.25 - u_ * 0.25, 0.0, 1.0);
	v.xz *= mix(0.1, 1.0, yay);
	v.y -= (1.0 - yay) * u_ * u_ * 0.9;
	// çöküntü: yalnız komşu iki kaburgaya (±1.5 / 12 tur) akar, kenarda en derin
	float d = abs(fract(COLOR.g - cokuk_a + 0.5) - 0.5);
	float f = max(0.0, 1.0 - d / 0.125);
	v.y -= cokuk * f * f * u_ * 0.7;
	v.y += sin(TIME * 16.0 + u_ * 9.0) * wob * u_;
	VERTEX = v;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
uint hd_u(vec3 hd_vp) { uvec3 hd_vq = floatBitsToUint(hd_vp + vec3(0.5)); uint hd_vh = (hd_vq.x * 1597334677u) ^ ((hd_vq.y ^ (hd_vq.y >> 15u)) * 3812015801u) ^ ((hd_vq.z ^ (hd_vq.z >> 13u)) * 2798796415u); hd_vh = (hd_vh ^ (hd_vh >> 15u)) * 2246822519u; hd_vh = (hd_vh ^ (hd_vh >> 13u)) * 3266489917u; return hd_vh ^ (hd_vh >> 16u); }
float hd_c(vec3 hd_vi) { return float(hd_u(hd_vi) >> 8u) / 16777216.0; }
float hd_g(vec3 hd_vp) { vec3 hd_vi = floor(hd_vp), hd_vf = hd_vp - hd_vi; hd_vf = hd_vf * hd_vf * (3.0 - 2.0 * hd_vf); return clamp((mix(mix(mix(hd_c(hd_vi), hd_c(hd_vi + vec3(1.0, 0.0, 0.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 0.0)), hd_c(hd_vi + vec3(1.0, 1.0, 0.0)), hd_vf.x), hd_vf.y), mix(mix(hd_c(hd_vi + vec3(0.0, 0.0, 1.0)), hd_c(hd_vi + vec3(1.0, 0.0, 1.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 1.0)), hd_c(hd_vi + vec3(1.0, 1.0, 1.0)), hd_vf.x), hd_vf.y), hd_vf.z) - 0.5) * 1.5 + 0.5, 0.0, 1.0); }
float hd_e3(vec3 hd_vp) { return hd_g(hd_vp) * 0.68 + hd_g(hd_vp * 2.3 + vec3(7.0)) * 0.32; }
float hd_e2(vec2 hd_vp) { return hd_e3(vec3(hd_vp, 0.37)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	{ hd_k *= ((sonum > 0.0) ? hd_ken((hd_e3((VERTEX * 9.0)*0.55)) - (sonum)) : 1.0); }
	float fr = 1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0);
	vec3 col = vec3(0.0021, 0.0021, 0.0030);
	if (alt_ < 0.5) {
		col = mix(col, vec3(0.0176, 0.0176, 0.0319), hd_ken((kab) - (0.5)));
		if ((fr > 0.82 && u_ > 0.6) || (kab > 0.7 && u_ > 0.93)) { col = vec3(0.578, 0.584, 0.708); }
	}
	ALBEDO = col;
	if (hd_k < 0.5) { discard; }
}
"""
const KURE_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
instance uniform float wob = 0.0;
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() { VERTEX += NORMAL * sin(TIME * 13.0 + VERTEX.y * 7.0 + VERTEX.x * 5.0) * wob; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
uint hd_u(vec3 hd_vp) { uvec3 hd_vq = floatBitsToUint(hd_vp + vec3(0.5)); uint hd_vh = (hd_vq.x * 1597334677u) ^ ((hd_vq.y ^ (hd_vq.y >> 15u)) * 3812015801u) ^ ((hd_vq.z ^ (hd_vq.z >> 13u)) * 2798796415u); hd_vh = (hd_vh ^ (hd_vh >> 15u)) * 2246822519u; hd_vh = (hd_vh ^ (hd_vh >> 13u)) * 3266489917u; return hd_vh ^ (hd_vh >> 16u); }
float hd_c(vec3 hd_vi) { return float(hd_u(hd_vi) >> 8u) / 16777216.0; }
float hd_g(vec3 hd_vp) { vec3 hd_vi = floor(hd_vp), hd_vf = hd_vp - hd_vi; hd_vf = hd_vf * hd_vf * (3.0 - 2.0 * hd_vf); return clamp((mix(mix(mix(hd_c(hd_vi), hd_c(hd_vi + vec3(1.0, 0.0, 0.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 0.0)), hd_c(hd_vi + vec3(1.0, 1.0, 0.0)), hd_vf.x), hd_vf.y), mix(mix(hd_c(hd_vi + vec3(0.0, 0.0, 1.0)), hd_c(hd_vi + vec3(1.0, 0.0, 1.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 1.0)), hd_c(hd_vi + vec3(1.0, 1.0, 1.0)), hd_vf.x), hd_vf.y), hd_vf.z) - 0.5) * 1.5 + 0.5, 0.0, 1.0); }
float hd_e3(vec3 hd_vp) { return hd_g(hd_vp) * 0.68 + hd_g(hd_vp * 2.3 + vec3(7.0)) * 0.32; }
float hd_e2(vec2 hd_vp) { return hd_e3(vec3(hd_vp, 0.37)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	{ hd_k *= ((sonum > 0.0) ? hd_ken((hd_e3((VERTEX * 8.0)*0.55)) - (sonum)) : 1.0); }
	float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec3 col = vec3(0.0021, 0.0021, 0.0030);
	col = mix(col, vec3(0.0176, 0.0176, 0.0319), hd_ken((fr) - (0.62)));
	col = mix(col, vec3(0.578, 0.584, 0.708), hd_ken((fr) - (0.88)));
	ALBEDO = col;
	if (hd_k < 0.5) { discard; }
}
"""
static var _m := {}


static func _mat(ad: String, kod: String) -> ShaderMaterial:
	if not _m.has(ad):
		var sh := Shader.new()
		sh.code = Game.sh(kod)
		var m := ShaderMaterial.new()
		m.shader = sh
		_m[ad] = m
	return _m[ad]


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	# --- oynanış (eski kayıttan birebir)
	pj.busy(c, 0.6)
	var um = Node3D.new()
	var __umw = O.zb(um)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	c.add_child(um)
	um.position = Vector3(0, 1.4, 1.4)
	um.rotation.x = PI * 0.5
	var g := _kur(v, um)
	pj.every(5.0, 0.06, func(_i, _k):
		var c_l0: Node3D = __cw.get_ref()
		var um_l0 = __umw.get_ref()
		if not (pj.live(c_l0) and is_instance_valid(um_l0)):
			return
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if p.get("shooter") != c_l0 and p.global_position.distance_to(um_l0.global_position) < 2.8:
				_vur(v, g, um_l0, p.global_position)
				p.queue_free(), func():
		var c_l0: Node3D = __cw.get_ref()
		var um_l0 = __umw.get_ref()
		if is_instance_valid(um_l0):
			var at = um_l0.global_position
			var fd = c_l0.face_dir()
			_kapan(v, g, at, fd)
			if pj.live(c_l0):
				Combat.hit_zone(c_l0, c_l0.global_position, c_l0.face_dir(), 7.0, 80.0, 3.0, pj.inf(c_l0, "gudokasa", 1.0, {"knock": 14.0, "kind": "heavy"}))
			um_l0.queue_free())
	if c is Player:
		Buffs.add("gudokasa", 5.0, {"armor": 0.7, "_name": "Arayış Şemsiyesi", "_desc": "önden gelen her şey engellenir"})


## Şemsiye görseli (düğümün yerel ekseninde: +Y tepe / düşman yönü, -Y sap / el): küre 0-0.1 sn yassılaşır, 0.06-0.3 sn kasa açılır
static func _kur(v: Dictionary, um: Node3D) -> Dictionary:
	var K := _mat("kasa", KASA_SH)
	var KR := _mat("kure", KURE_SH)
	var kasa := O.mi(v, "kasa", K, {"acik": 0.0, "wob": 0.0})
	um.add_child(kasa)
	var kure := O.mi(v, "kure", KR, {"wob": 0.06})
	um.add_child(kure)
	kure.position = Vector3(0, 0.3, 0)
	kure.scale = Vector3.ONE * 0.05
	var sap := O.mi(v, "sap", KR)
	um.add_child(sap)
	sap.scale = Vector3(1.0, 0.05, 1.0)
	var tw := um.create_tween()
	tw.tween_method(func(x: float):
		var a := clampf(x / 0.1, 0.0, 1.0)
		var b := clampf((x - 0.06) / 0.24, 0.0, 1.0)
		var bk := 1.0 + 2.70158 * pow(b - 1.0, 3.0) + 1.70158 * pow(b - 1.0, 2.0)   # geri tepmeli açılış
		kure.scale = Vector3(0.55, 0.55 * (1.0 - 0.7 * a), 0.55) * (0.1 + 0.9 * a) * (1.0 - b)
		sap.scale = Vector3(1.0, maxf(0.05, a), 1.0)
		kasa.set_instance_shader_parameter("acik", bk)
		kasa.set_instance_shader_parameter("wob", 0.06 * (1.0 - b)), 0.0, 0.35, 0.35)
	Sfx.play("clink", um.global_position, 0.5, 0.7)   # içi boş metal açılışı
	Sfx.play("chakra", um.global_position, 0.6, 0.5)
	return {"kasa": kasa, "kure": kure, "sap": sap, "say": [0]}


## Silinen mermi: o açıda çöküntü (yalnız komşu iki kaburga) → geri yaylanır; temas noktasında küçük siyah damla + pullar; tok yankı
static func _vur(v: Dictionary, g: Dictionary, um: Node3D, p: Vector3) -> void:
	var kasa = g["kasa"]
	if is_instance_valid(kasa):
		var yl := um.to_local(p)
		var a := fposmod(atan2(-yl.z, yl.x) / TAU, 1.0)
		kasa.set_instance_shader_parameter("cokuk_a", a)
		var tw = kasa.create_tween()
		tw.tween_method(func(x: float):
			var e := x / 0.3
			kasa.set_instance_shader_parameter("cokuk", 0.9 * (1.0 - e) * (1.0 - e) * (1.0 if e > 0.08 else e / 0.08)), 0.0, 0.3, 0.3)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var d := O.mi(v, "kure", _mat("kure", KURE_SH), {"wob": 0.05})
	kok.add_child(d)
	var pl: MeshInstance3D = null
	var __plw = O.zb(pl)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if O.kamera_uzak(p) < 30.0:
		pl = O.mi(v, "pul", _mat("kure", KURE_SH))
		__plw = O.zb(pl)
		kok.add_child(pl)
	O.surec(kok, 0.35, func(x: float):
		var pl_l1: MeshInstance3D = __plw.get_ref()
		var u := x / 0.35
		d.scale = Vector3.ONE * (0.35 * sin(minf(1.0, u * 1.4) * PI) + 0.01)
		if pl_l1:
			pl_l1.scale = Vector3.ONE * (0.8 + 2.0 * u)
			pl_l1.rotation += Vector3(0.06, 0.09, 0.0)
			pl_l1.set_instance_shader_parameter("sonum", clampf((u - 0.3) / 0.7, 0.0, 1.0)))
	Sfx.play("chakra", p, 0.35, 0.5)


## Kapanış: kenar geri sarılır (0.2 sn), küre büzülür; öne üç koyu silme halkası + pullar
static func _kapan(v: Dictionary, g: Dictionary, at: Vector3, fd: Vector3) -> void:
	var kasa = g["kasa"]
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	if is_instance_valid(kasa):
		var b = kasa.global_transform
		kasa.get_parent().remove_child(kasa)
		kok.add_child(kasa)
		kasa.global_transform = b
	var blob := O.mi(v, "kure", _mat("kure", KURE_SH), {"wob": 0.1})
	kok.add_child(blob)
	var dalgalar := []
	var uzak := O.kamera_uzak(at)
	for q in (3 if uzak < 40.0 else 1):
		var r := O.mi(v, "dalga", _mat("kure", KURE_SH))
		O.sahne().add_child(r)
		var rp := at + fd * (1.0 + q * 1.8)
		r.global_position = rp
		var n := fd
		var yan := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
		r.global_basis = Basis(yan, n, yan.cross(n))
		r.scale = Vector3.ONE * 0.1
		dalgalar.append([r, rp, 1.6 + q * 1.2, q * 0.06])
	var pl: MeshInstance3D = null
	var __plw = O.zb(pl)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if uzak < 30.0:
		pl = O.mi(v, "pul", _mat("kure", KURE_SH))
		__plw = O.zb(pl)
		O.sahne().add_child(pl)
		pl.global_position = at + fd * 1.0
	var kasa_kutu := [kasa]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(kok, 0.55, func(x: float):
		var kasa_can = VFX.canli(kasa_kutu)
		var pl_l0: MeshInstance3D = __plw.get_ref()
		var a := clampf(x / 0.2, 0.0, 1.0)
		if is_instance_valid(kasa_can):
			kasa_can.set_instance_shader_parameter("acik", 1.0 - a)
			kasa_can.visible = a < 1.0
		var u := clampf((x - 0.15) / 0.25, 0.0, 1.0)
		blob.scale = Vector3.ONE * (1.2 * (1.0 - u * u) * clampf(x / 0.15, 0.3, 1.0) + 0.02) * 0.5
		for e in dalgalar:
			var r: MeshInstance3D = e[0] if is_instance_valid(e[0]) else null
			if not is_instance_valid(r):
				continue
			var w := clampf((x - 0.12 - e[3]) / (0.35 + e[3]), 0.0, 1.0)
			r.visible = w > 0.0
			r.global_position = (e[1] as Vector3) + fd * 1.2 * w
			r.scale = Vector3.ONE * float(e[2]) * (0.2 + 0.8 * w)
			r.set_instance_shader_parameter("sonum", clampf((w - 0.5) / 0.5, 0.0, 1.0))
		if is_instance_valid(pl_l0):
			pl_l0.global_position = at + fd * (1.0 + 5.0 * u)
			pl_l0.scale = Vector3.ONE * (1.0 + 4.0 * u)
			pl_l0.rotation += Vector3(0.05, 0.07, 0.02)
			pl_l0.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.25, 0.0, 1.0)))
	kok.tree_exiting.connect(func():
		var pl_l1: MeshInstance3D = __plw.get_ref()
		for e in dalgalar:
			if is_instance_valid(e[0]):
				e[0].queue_free()
		if is_instance_valid(pl_l1):
			pl_l1.queue_free())
	Sfx.play("chakra", at, 0.45, 0.6)
