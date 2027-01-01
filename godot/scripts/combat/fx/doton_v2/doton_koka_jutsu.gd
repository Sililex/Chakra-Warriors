extends RefCounted
## Doton: Kōka Jutsu v2 (Doton rehberi kart 034, palet A): bedenin KENDİ yüzeyinde gri-mavi sertleşme (kabuk / zırh yok, silüet aynı).
## Oynanış eskisiyle birebir (DotonFXC.koka_jutsu): yarık bölgesi (3.0, destan ölçekli) ayak altında ve (2.5) beden yerinde; oyuncuysa
## "koka" etkisi 12 sn (zırh 0.68, hız 0.8) + sendelememe 12 sn. Kaplama 0.55 sn'de ayaktan başa yürür, 12 sn kalır, 0.6 sn'de baştan
## ayağa çekilir (doğal renk baştan gelir). Görsel: kendi gölgelendiricisi (sahne ışığı alan 3 bant, kas yönünde uzayan ince yarıklar,
## ilerleyen koyu sınır çizgisi) bedenin kendi ağlarına üst katman olarak giydirilir; yenilemede katman çoğalmaz (süre tazelenir),
## bitince yalnız kendi katmanı kalkar (ilk malzeme ve ölçek değişmez). Hazırlık: ayak çevresinden taş pulları deriye sıçrar,
## ayak çevresinde ince basınç levhaları kalkıp iner (plan/blender/doton/v2/doton_koka_jutsu.py → data/fx_doton_koka_jutsu.bin).

const ID := "doton_koka_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const VX = preload("res://scripts/combat/vfx.gd")   # yalnız destan ölçeği (epic) okunur

const DERI_SH := """
shader_type spatial;
render_mode cull_back, specular_disabled;
uniform vec3 c0 : source_color = vec3(0.671, 0.698, 0.725);
uniform vec3 c1 : source_color = vec3(0.396, 0.404, 0.475);
uniform vec3 c2 : source_color = vec3(0.188, 0.188, 0.224);
uniform float on = -0.2;      // sertleşme sınırı (modelin yerel boyu, m): altı taş
uniform float cell = 6.0;
varying vec3 lp;
vec3 h33(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; uint krm_i = (krm_h ^ 2654435769u) * 2246822519u; krm_i ^= krm_i >> 15u; uint krm_j = (krm_i ^ 1640531527u) * 3266489917u; krm_j ^= krm_j >> 14u; return vec3(float(krm_h >> 8u) / 16777216.0, float(krm_i >> 8u) / 16777216.0, float(krm_j >> 8u) / 16777216.0); }
// iki en yakın hücre farkı: ince yarık çizgisi
vec2 vor(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p);
	float d1 = 9.0; float d2 = 9.0; float id = 0.0;
	for (int z = -1; z <= 1; z++) for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		vec3 g = vec3(float(x), float(y), float(z));
		vec3 o = h33(i + g);
		vec3 r = g + o - f;
		float d = dot(r, r);
		if (d < d1) { d2 = d1; d1 = d; id = o.x; } else if (d < d2) { d2 = d; }
	}
	return vec2(sqrt(d2) - sqrt(d1), id);
}
void vertex() {
	float s = max(length(MODEL_MATRIX[0].xyz), 0.0001);
	lp = VERTEX * s;
	VERTEX += NORMAL * 0.003 / s;   // hacim sabit: yalnız yüzeyin hemen üstü
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float dal = sin(lp.x * 19.0 + lp.z * 13.0) * 0.035;
	{ hd_k *= (hd_ken((on + dal) - (lp.y))); }
	// kas yönü: hücreler boyuna uzun (kol / bacak boyunca yarık), gövdede hafif çapraz
	vec2 v = vor(lp * vec3(cell, cell * 0.38, cell) + vec3(0.0, lp.x * 1.3, 0.0));
	float w = max(fwidth(v.x), 1e-4);
	float yarik = 1.0 - smoothstep(0.045 - w, 0.045 + w, v.x);
	float sirt = (1.0 - smoothstep(0.1 - w, 0.1 + w, v.x)) * (1.0 - yarik);
	vec3 col = c1 * (0.93 + 0.12 * v.y);
	col = mix(col, c0, sirt * 0.45);
	col = mix(col, c2, yarik * 0.9);
	// ilerleyen sınır: ince koyu çizgi (geçiş keskin)
	float bw = max(fwidth(lp.y), 1e-4);
	col = mix(col, c2, 1.0 - smoothstep(0.028 - bw, 0.028 + bw, on + dal - lp.y));
	ALBEDO = col;
	ROUGHNESS = 1.0;
	if (hd_k < 0.5) { discard; }
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	vec3 b = mix(c2, c1, smoothstep(-0.1 - w, -0.1 + w, nl));
	b = mix(b, c0, smoothstep(0.5 - w, 0.5 + w, nl) * 0.85);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b / max(c1, vec3(0.02)) * 0.85;
}
"""

static var _sh: Shader = null


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	var g: Vector3 = pj.gp(c.global_position)
	_zone(g, 3.0)
	_deri(c, 12.0)
	if not v.is_empty():
		_hazirlik(pj, v, c, g)
	# oynanış (klan işleyicisinden birebir)
	if c is Player:
		Buffs.add("koka", 12.0, {"armor": 0.68, "speed": 0.8})
		c.combat.set("poise_t", 12.0)
	_zone(c.global_position, 2.5)
	Sfx.play("earth", c.global_position, 1.0)
	Sfx.play("step_stone", c.global_position, 0.6, 0.7)   # kuru kabuk gerilmesi


## Eski yarık bölgesi (DotonFXC._zone birebir: boy destan ölçeğiyle)
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s := size * VX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


## Bedenin kendi ağlarına üst katman: sınır -0.15 → 2.4 (0.55 sn), bekle, 2.4 → -0.15 (0.6 sn), kaldır. Yenilemede süre tazelenir.
static func _deri(c: Node3D, dur: float) -> void:
	var mdl = c.get("model")
	if mdl == null or not is_instance_valid(mdl) or not (mdl as Node).is_inside_tree():
		return
	var st: Dictionary = (mdl as Node).get_meta("koka_v2", {})
	var m: ShaderMaterial = st.get("m")
	var list: Array = st.get("list", [])
	if m == null:
		if _sh == null:
			_sh = Shader.new()
			_sh.code = Game.sh(DERI_SH)
		m = ShaderMaterial.new()
		m.shader = _sh
		m.set_shader_parameter("on", -0.15)
		list = []
		for mi in (mdl as Node).find_children("*", "MeshInstance3D", true, false):
			var gm: MeshInstance3D = mi
			if gm.material_overlay != null or not gm.visible or _ekli(gm, mdl):
				continue
			gm.material_overlay = m
			list.append(weakref(gm))
		if list.is_empty():
			return
		st = {"m": m, "list": list}
		(mdl as Node).set_meta("koka_v2", st)
	var eski = st.get("tw")
	if eski is Tween and (eski as Tween).is_valid():
		(eski as Tween).kill()
	var tw := (mdl as Node).create_tween()
	st["tw"] = tw
	var t_in := 0.55
	var t_out := 0.6
	tw.tween_property(m, "shader_parameter/on", 2.4, t_in).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_interval(maxf(0.1, dur - t_in - t_out))
	tw.tween_property(m, "shader_parameter/on", -0.15, t_out).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		for w in list:
			var x = w.get_ref()
			if x != null and is_instance_valid(x) and x.material_overlay == m:
				x.material_overlay = null
		if is_instance_valid(mdl):
			(mdl as Node).remove_meta("koka_v2"))


## Kemiğe iliştirilmiş ek (silah, aksesuar) mı: beden değil, kaplanmaz
static func _ekli(n: Node, mdl: Node) -> bool:
	var p := n.get_parent()
	while p != null and p != mdl:
		if p is BoneAttachment3D:
			return true
		p = p.get_parent()
	return false


## Hazırlık: altı ince basınç levhası ayak çevresinde dışa yatık kalkar (0.12 sn), 0.9 sn durur, 0.35 sn'de iner; yedi pul yerden
## deriye sıçrar (0.25 sn, kavisli); ayak altında ince yarık izi ve az iki tonlu toz
static func _hazirlik(pj, v: Dictionary, c: Node3D, g: Vector3) -> void:
	var mat := O.tas("A")
	var uzak := O.kamera_uzak(g)
	var H := {"c": c}   # sonradan çalışan süreç düğümü sözlükten alır
	for i in 6:
		var a := TAU * (i + randf_range(-0.2, 0.2)) / 6.0
		var out := Vector3(cos(a), 0, sin(a))
		var p: Vector3 = pj.gp(g + out * 0.85)
		var sl := O.mi(v, "tas_levha%d" % (i % 3), mat, {}, uzak < 25.0)
		O.sahne().add_child(sl)
		var x := Vector3.UP.cross(out).normalized()
		sl.global_basis = Basis(x, Vector3.UP, out).rotated(x, 0.35) * Basis().scaled(Vector3.ONE * randf_range(0.8, 1.1))
		var gec := i * 0.03
		O.surec(sl, gec + 0.12 + 0.9 + 0.35, func(tt: float):
			var u := clampf((tt - gec) / 0.12, 0.0, 1.0)
			var d := clampf((tt - gec - 1.02) / 0.35, 0.0, 1.0)
			var e := 1.0 - pow(1.0 - u, 3.0)
			sl.global_position = p - Vector3.UP * 0.6 * (1.0 - e) - Vector3.UP * 0.6 * d * d
			sl.set_instance_shader_parameter("titre", 0.01 if u < 1.0 else 0.0))
	for i in 7:
		var a := randf() * TAU
		var p0: Vector3 = pj.gp(g + Vector3(cos(a), 0, sin(a)) * randf_range(1.0, 1.8)) + Vector3.UP * 0.05
		var fl := O.mi(v, "tas_pul%d" % (i % 3), mat, {}, false)
		O.sahne().add_child(fl)
		fl.global_position = p0
		fl.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		var yan := Vector3(cos(a) * 0.2, randf_range(0.3, 1.5), sin(a) * 0.2)
		var dn := Vector3(randf_range(-14, 14), randf_range(-14, 14), 0)
		var r0 := fl.rotation
		var gec := i * 0.03
		O.surec(fl, gec + 0.25 + 0.12, func(tt: float):
			var u := clampf((tt - gec) / 0.25, 0.0, 1.0)
			var e := u * u
			var cc = H["c"]
			var hedef: Vector3 = (cc.global_position if is_instance_valid(cc) else p0) + yan
			fl.global_position = p0.lerp(hedef, e) + Vector3.UP * sin(u * PI) * 0.6
			fl.rotation = r0 + dn * u * 0.25
			fl.scale = Vector3.ONE * (1.0 - 0.6 * clampf((tt - gec - 0.25) / 0.12, 0.0, 1.0)))
	O.YI.ekle(g, 1.8, O.YI.YARIK, 3.0)
	if uzak < 40.0:
		var tz := O.toz(8 if uzak < 18.0 else 3, 0.6, Vector3.UP, 60.0, 0.8, 2.0, ["B8B4AC", "6A6670"], true, 0.8)
		O.sahne().add_child(tz)
		tz.global_position = g + Vector3.UP * 0.05
		tz.emitting = true
		tz.get_tree().create_timer(1.1).timeout.connect(tz.queue_free)
