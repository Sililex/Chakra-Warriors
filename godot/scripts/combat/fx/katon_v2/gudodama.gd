extends RefCounted
## Gudōdama v2 (Katon rehberi kart 24): pürüzsüz siyah kürelerden uzayan, şekil değiştiren uçlar. Palet O. Köz / turuncu alev yok.
## Oynanış eskisiyle birebir (katon_fx_c.gudodama): meşguliyet 1.2, hedef menzili 30, sırtta 9 küre (aynı yerel konumlar), her biri
## 0.4 + k * 0.09 sn'de kendi yerinden fırlar: hız 36, ömür 1.2, hasar 0.55 (knock 6, heavy); üçte biri (k % 3 == 1) yolda asaya uzar.
## Görsel: plan/blender/katon/v2/gudodama.py → data/fx_gudodama.bin. Kendi gölgelendiricisi: mat siyah gövde, dar kenar ışığı,
## sıvı kıpırtısı; uçuşta küre önce öne uzar, sonra ucu düzleşir (ortak topoloji, köşe gölgelendiricisinde). Arkasında ışığı kesen
## kısa koyu iz; temasta ince halka içeri kapanır, birkaç pul silinir.

const ID := "gudodama"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
## eski etkin zamanlama (palm, 0.4 sn hazırlık / 0.9 sn toparlanma); kendi 60 kare/sn klibi: bilek döner, avuç öne itilir
const PANIM := {"base": "palm", "bl": "k_gudodama", "pre": 0.4, "post": 0.9, "kendi": true}

const KURE_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// arayış küresi paleti: gövde #07070A, ara bant #242432, dar kenar ışığı #C8C9DB (yumuşak geçiş yok)
instance uniform float uzun = 0.0;   // öne uzama (0 küre)
instance uniform float duz = 0.0;    // uzayan ucun düzleşmesi
instance uniform float wob = 0.0;    // sıvı kıpırtısı
instance uniform float kenar = 1.0;  // kenar ışığı gücü (iz: düşük)
instance uniform float sonum = 0.0;  // kesik kenarla silinme
instance uniform float evre = 0.0;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() {
	vec3 v = VERTEX;
	float fw = max(0.0, -v.z);                 // ön yarı (-Z ileri)
	v.xy *= 1.0 - 0.3 * uzun * fw;
	v.z = v.z < 0.0 ? v.z * (1.0 + 1.6 * uzun) : v.z * (1.0 + 0.25 * uzun);
	float uc = (1.0 + 1.6 * uzun) * (1.0 - 0.32 * duz);
	v.z = max(v.z, -uc);                        // düz uç
	v += NORMAL * sin(TIME * 13.0 + v.y * 7.0 + v.x * 5.0 + evre) * wob;
	VERTEX = v;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	{ hd_k *= (hd_ken((n3(VERTEX * 6.0 + vec3(evre))) - (sonum * 1.1 - 0.05))); }
	vec3 col = vec3(0.0021, 0.0021, 0.0030);
	col = mix(col, vec3(0.0176, 0.0176, 0.0319), hd_ken((fr) - (0.62)));
	if (fr > 0.88 && kenar > 0.5) { col = vec3(0.578, 0.584, 0.708); }
	ALBEDO = col;
	if (hd_k < 0.5) { discard; }
}
"""
static var _km: ShaderMaterial


static func kure_mat() -> ShaderMaterial:
	if _km == null:
		var sh := Shader.new()
		sh.code = Game.sh(KURE_SH)
		_km = ShaderMaterial.new()
		_km.shader = sh
	return _km


static func _k(v: Dictionary, ad: String, prm := {}) -> MeshInstance3D:
	var m := O.mi(v, ad, kure_mat(), prm)
	return m


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	# --- oynanış (eski kayıttan birebir)
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 30.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var balls := []
	for k in 9:
		var bb := Node3D.new()   # atış noktası (eski kürenin yerel konumu birebir); görünen küre içinde
		c.add_child(bb)
		var a := PI + (k - 4) * 0.3
		bb.position = Vector3(sin(a) * 1.0, 1.5 + cos(k * 0.7) * 0.25, cos(a) * 0.8 - 0.4)
		var gm := _k(v, "kure", {"wob": 0.08})
		gm.name = "g"
		bb.add_child(gm)
		gm.scale = Vector3.ONE * 0.01
		var gtw := gm.create_tween()
		gtw.tween_interval(k * 0.025)
		gtw.tween_property(gm, "scale", Vector3.ONE * 0.27, 0.22).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
		gtw.tween_method(func(w: float): gm.set_instance_shader_parameter("wob", w), 0.08, 0.012, 0.25)
		balls.append(bb)
	for k in 9:
		# sıradaki küre fırlamadan hemen önce bileğe doğru kabarır, öne uzar (görsel)
		pj.after(maxf(0.0, 0.31 + k * 0.09), func():
			var c_l1: Node3D = __cw.get_ref()
			var bb = balls[k]
			if not is_instance_valid(bb):
				return
			var gm: MeshInstance3D = bb.get_node_or_null("g")
			if gm == null or not pj.live(c_l1):
				return
			bb.look_at(bb.global_position + c_l1.face_dir(), Vector3.UP)
			gm.set_instance_shader_parameter("wob", 0.03)
			gm.create_tween().tween_method(func(x: float): gm.set_instance_shader_parameter("uzun", 0.45 * x), 0.0, 1.0, 0.09))
		pj.after(0.4 + k * 0.09, func():
			var c_l3: Node3D = __cw.get_ref()
			var tt_l3 = __ttw.get_ref()
			if not pj.live(c_l3):
				return
			var bb = balls[k]
			if not is_instance_valid(bb):
				return
			var from: Vector3 = bb.global_position
			bb.queue_free()
			var proj := _govde(v, k % 3 == 1, O.kamera_uzak(from))
			var pr = pj.shot(c_l3, from, pj.aim_at(c_l3, tt_l3, from), 36.0, proj, pj.inf(c_l3, "gudodama", 0.55, {"knock": 6.0, "kind": "heavy"}), null, false, 1.2, func(p, _h):
				_sil(v, p))
			var yas := [0.0]
			pr.on_tick = func(_p, dt: float) -> void:
				yas[0] += dt
				_ucus(proj, yas[0], k % 3 == 1))
	Sfx.play("chakra", c.global_position, 0.5)


## Uçan gövde (-Z ileri): küre (ya da asaya uzayan küre) + kısa koyu iz
static func _govde(v: Dictionary, asa: bool, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var g := _k(v, "kure", {"wob": 0.02})
	g.name = "g"
	g.scale = Vector3.ONE * 0.3
	kok.add_child(g)
	if asa:
		var s := _k(v, "asa")
		s.name = "asa"
		s.rotation.x = 0.0
		s.scale = Vector3(1.0, 1.0, 0.2)
		kok.add_child(s)
	if uzak < 40.0:
		var iz := _k(v, "iz", {"kenar": 0.0, "wob": 0.01})
		iz.name = "iz"
		iz.position = Vector3(0, 0, 0.18)
		iz.scale = Vector3(0.5, 0.5, 0.2)
		kok.add_child(iz)
	return kok


## 0-0.08 sn öne uzar, 0.08-0.16 ucu düzleşir; asalılar 0.12 sn'de asaya uzar (eski ölçek tweeni), küre asanın gövdesine çekilir
static func _ucus(kok: Node3D, t: float, asa: bool) -> void:
	var g: MeshInstance3D = kok.get_node_or_null("g")
	if g:
		g.set_instance_shader_parameter("uzun", clampf(t / 0.08, 0.0, 1.0) * (0.6 if asa else 1.1))
		g.set_instance_shader_parameter("duz", clampf((t - 0.08) / 0.08, 0.0, 1.0))
		if asa:
			g.scale = Vector3.ONE * 0.3 * (1.0 - 0.6 * clampf(t / 0.12, 0.0, 1.0))
	var s: Node3D = kok.get_node_or_null("asa")
	if s:
		var u := clampf(t / 0.12, 0.0, 1.0)
		u = 1.0 + 2.70158 * pow(u - 1.0, 3.0) + 1.70158 * pow(u - 1.0, 2.0)   # TRANS_BACK / EASE_OUT
		s.scale = Vector3(1.0, 1.0, 0.2 + 0.8 * u)
	var iz: Node3D = kok.get_node_or_null("iz")
	if iz:
		iz.scale = Vector3(0.5, 0.5, 0.2 + 0.8 * clampf(t / 0.15, 0.0, 1.0))


## Temas: ince halka içeri kapanır (0.25 sn), çevredeki madde pul pul silinir; ani ses kesilmesi
static func _sil(v: Dictionary, p: Vector3) -> void:
	var M := kure_mat()
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var cam := (Engine.get_main_loop() as SceneTree).root.get_viewport().get_camera_3d()
	var n := (cam.global_position - p).normalized() if cam else Vector3.UP
	var yan := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
	var h := O.mi(v, "halka", M)
	kok.add_child(h)
	h.global_basis = Basis(yan, n, yan.cross(n))   # halka düzlemi kameraya dik
	var ck := O.mi(v, "kure", M, {"wob": 0.05})
	kok.add_child(ck)
	var pl: MeshInstance3D = null
	if O.kamera_uzak(p) < 30.0:
		pl = O.mi(v, "pul", M)
		kok.add_child(pl)
	O.surec(kok, 0.45, func(x: float):
		var u := clampf(x / 0.25, 0.0, 1.0)
		h.scale = Vector3.ONE * 1.5 * (1.0 - u * u) + Vector3.ONE * 0.02
		var w := clampf(x / 0.08, 0.0, 1.0)
		ck.scale = Vector3.ONE * (0.55 * w * (1.0 - clampf((x - 0.08) / 0.17, 0.0, 1.0)) + 0.01)
		if pl:
			pl.scale = Vector3.ONE * (1.0 + 2.5 * x)
			pl.rotation += Vector3(0.05, 0.08, 0.0)
			pl.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.3, 0.0, 1.0)))
	Sfx.play("chakra", p, 0.4, 0.35)
