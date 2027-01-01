extends RefCounted
## Katon: Hikakure no Jutsu v2 (Katon rehberi kart 49, palet F): vücut hatlarını alttan yukarı eriten ince alev perdesi.
## Oynanış eskisiyle birebir (katon_g7.hikakure): meşguliyet 0.4; ayağının altı yanan zeminse 9 sn, değilse 4 sn gizlilik (Buffs, düşman
## atınca ona); 0.3 sn'de model gizlenir, süre bitince görünür. Görsel: plan/blender/katon/v2/katon_hikakure.py → data/fx_katon_hikakure.bin.
## Kişiye bağlı katman (0-0.3 sn): ince alev perdesi ayaktan başa yükselir, yükselen kenar sıcak kontur (önce ayak ve kalça, en son omuz
## ve saç); kişisel ışık görünürlük değişince bırakılır. Dünyada kalan perde (0.3 sn'den sonra): yerinde alttan yukarı erir. Gizliyken
## hiçbir iz / ışık / parçacık yok. Görünürken yeni yerinde kısa ters silüet: perde tepeden ayağa doğru çözülür.

const ID := "katon_hikakure"
const BOYA := {
	"kontur": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.7, 6), "kontrast": 1.4, "yirt": 0.6, "delik": 0.18, "kontur": 0.08}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const PANIM := {"base": "sense", "bl": "k_katon_hikakure", "pre": 0.2, "post": 0.3, "kendi": true}

const PERDE_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 c0 : source_color = vec3(1.0, 0.969, 0.808);
uniform vec3 c1 : source_color = vec3(1.0, 0.894, 0.345);
uniform vec3 c2 : source_color = vec3(1.0, 0.698, 0.110);
uniform vec3 c3 : source_color = vec3(1.0, 0.447, 0.078);
uniform vec3 c4 : source_color = vec3(0.937, 0.224, 0.047);
uniform vec3 c5 : source_color = vec3(0.725, 0.118, 0.043);
instance uniform float seviye = 0.0;   // perde bu yüksekliğe (R, 0 ayak .. 1.2 tepe) kadar var; kenarı sıcak kontur
instance uniform float alt = 0.0;      // bu yüksekliğin altı erimiş (dünyada kalan perde alttan yukarı erir)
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
	VERTEX.x += sin(t * 9.0 + vc.r * 5.0) * 0.025 * vc.r;
	VERTEX.z += cos(t * 7.3 + vc.r * 4.0) * 0.025 * vc.r;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = TIME + vc.g * 7.0 + evre;
	float r = vc.r;
	float n = n3(vec3(UV.y * 5.0 + vc.g * 9.0, r * 7.0 - t * 2.0, vc.g * 3.0));
	float kenar = seviye - r + (n - 0.5) * 0.14;
	{ hd_k *= (hd_ken((kenar) - (0.0))); }
	{ hd_k *= (hd_ken((r) - (alt + (n - 0.5) * 0.14))); }
	float yirt = n3(vec3(UV.y * 7.0 - t * 3.0, r * 9.0, vc.g * 5.0));
	{ hd_k *= (hd_ken((yirt) - (r * r * 0.4 - 0.25))); }
	float lek = n3(vec3(UV.y * 5.0, r * 6.0 - t * 2.4, vc.g * 9.0));
	float ton = vc.b + (lek - 0.5) * 0.42 - r * 0.35 + 0.1;
	if (kenar < 0.07 || (alt > 0.0 && r - alt < 0.06)) { ton = 0.95; }
	vec3 col = c5;
	col = mix(col, c4, hd_ken((ton) - (0.30)));
	col = mix(col, c3, hd_ken((ton) - (0.44)));
	col = mix(col, c2, hd_ken((ton) - (0.58)));
	col = mix(col, c1, hd_ken((ton) - (0.72)));
	col = mix(col, c0 * 1.1, hd_ken((ton) - (0.86)));
	ALBEDO = col;
	if (hd_k < 0.5) { discard; }
}
"""
static var _mat: ShaderMaterial


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.4)
	var on_fire = GroundFX.kind_at(c.global_position) == "burning"
	var dur = 9.0 if on_fire else 4.0
	var base = pj.gp(c.global_position)
	var boy := float(c.get("height")) if c.get("height") != null else 1.8
	var uzak := O.kamera_uzak(base)
	_gizlen(v, c, base, boy, uzak)
	Sfx.play("wind", base, 1.7, 0.35)   # kısa emiş, sonra sessizlik
	Buffs.add("katon_hikakure", dur, {"stealth": 1.0})   # düşman atınca ona gider (Buffs.caster)
	var m = c.get("model")
	if m:
		var mw = O.zb(m)
		var cw = O.zb(c)
		pj.after(0.3, func():
			var m2 = mw.get_ref()
			if is_instance_valid(m2):
				m2.visible = false)
		pj.after(dur, func():
			var m2 = mw.get_ref()
			var c2 = cw.get_ref()
			if is_instance_valid(m2):
				m2.visible = true
				if pj.live(c2):
					var p = pj.gp(c2.global_position)
					_gorun(v, p, boy, O.kamera_uzak(p)))
	Sfx.play("fire", c.global_position, 1.2)


static func _perde_mat() -> ShaderMaterial:
	if _mat == null:
		var sh := Shader.new()
		sh.code = Game.sh(PERDE_SH)
		_mat = ShaderMaterial.new()
		_mat.shader = sh
	return _mat


static func _perde(v: Dictionary, boy: float) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = (v["m"] as Dictionary)["perde"]
	m.material_override = _perde_mat()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.set_instance_shader_parameter("evre", randf() * 10.0)
	m.scale = Vector3(1.1, boy * 0.95, 1.1)
	m.rotation.y = randf() * TAU
	return m


## 0-0.3 sn: kişiye bağlı perde ayaktan başa yükselir (kenar sıcak kontur); 0.3'te gizlenince perde dünyada kalır ve alttan yukarı erir
static func _gizlen(v: Dictionary, c: Node3D, base: Vector3, boy: float, uzak: float) -> void:
	var pd := _perde(v, boy)
	c.add_child(pd)
	var kt: MeshInstance3D = null
	if uzak < 50.0:
		kt = O.mi(v, "kontur", _boya("kontur"), {"dalga": 0.0, "salinim": 0.02, "akis": 4.0, "ton_kay": 0.3})
		c.add_child(kt)
		kt.scale = Vector3(1.15, 1.6, 1.15)
	var l := O.isik(c, 2.2, 6.0)   # kişisel ışık: görünürlük değişince (0.3 sn) bırakılır
	if l:
		l.position = Vector3.UP * boy * 0.5
	var dunyada := [false]
	var cw = O.zb(c)   # kontur ve ışık 0.3 sn'de silinir, kişi ölebilir: doğrudan yakalanmaz
	var ktw = O.zb(kt)
	var lw = O.zb(l)
	O.surec(pd, 0.8, func(x: float):
		var c2 = cw.get_ref()
		var kt2 = ktw.get_ref()
		var l2 = lw.get_ref()
		if x < 0.3:
			if not is_instance_valid(c2):
				return
			var s := 1.2 * (1.0 - pow(1.0 - x / 0.3, 1.6))   # ayak / kalça hızlı, omuz / saç en son
			pd.set_instance_shader_parameter("seviye", s)
			if kt2 and is_instance_valid(kt2):
				kt2.position = Vector3.UP * minf(s, 1.0) * boy * 0.95
			if l2 and is_instance_valid(l2):
				l2.light_energy = 2.2 * (0.5 + 0.5 * x / 0.3)
			return
		if not dunyada[0]:
			dunyada[0] = true
			if l2 and is_instance_valid(l2):
				l2.queue_free()
			if kt2 and is_instance_valid(kt2):
				kt2.queue_free()
			if pd.get_parent() == null or pd.get_parent() is not Node3D or not (pd.get_parent() == O.sahne() or pd.get_parent().name.begins_with("YogurmaTutucu")):
				pd.reparent(O.sahne())
			pd.global_position = Vector3(pd.global_position.x, base.y, pd.global_position.z)
		pd.set_instance_shader_parameter("seviye", 1.2)
		pd.set_instance_shader_parameter("alt", 1.25 * clampf((x - 0.3) / 0.5, 0.0, 1.0)))
	if uzak < 40.0:
		var kz := O.kor(14 if uzak < 20.0 else 6, 0.45, Vector3.UP, 25.0, 1.5, 4.5, true, true)
		O.sahne().add_child(kz)
		kz.global_position = base + Vector3.UP * 0.3
		kz.get_tree().create_timer(1.0).timeout.connect(kz.queue_free)


## görünürken: yeni yerinde kısa ters silüet (perde tepeden ayağa çözülür, kenar sıcak), küçük kor ve ışık
static func _gorun(v: Dictionary, p: Vector3, boy: float, uzak: float) -> void:
	var pd := _perde(v, boy)
	O.sahne().add_child(pd)
	pd.global_position = p
	pd.set_instance_shader_parameter("seviye", 1.2)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p + Vector3.UP * boy * 0.5
	var l := O.isik(kok, 3.0, 7.0)
	O.surec(pd, 0.4, func(x: float):
		pd.set_instance_shader_parameter("seviye", 1.2 * (1.0 - x / 0.4)))
	O.surec(kok, 0.5, func(x: float):
		if l:
			l.light_energy = 3.0 * (1.0 - x / 0.5))
	if uzak < 40.0:
		var kz := O.kor(10 if uzak < 20.0 else 5, 0.5, Vector3.UP, 110.0, 2.0, 6.0, true, true)
		O.sahne().add_child(kz)
		kz.global_position = p + Vector3.UP
		kz.get_tree().create_timer(1.0).timeout.connect(kz.queue_free)
	Sfx.play("fire", p, 1.4, 0.5)
