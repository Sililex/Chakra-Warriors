extends RefCounted
## Doton: Domu v2 (Doton rehberi kart 055): koyu, yoğun, bedene yapışık sertleşme.
## Oynanış eskisiyle birebir (DotonFXC.domu): meşguliyet 0.5, ayak altında yarık zemin alanı (3, destan ölçeğiyle), oyuncuya 8 sn
## "domu" (zırh 0.85 → kalkan, yakın dövüş 1.4, hız 0.85), ses aynı. Yapay zekâ: aynı görünüş (eskisi gibi buff yalnız oyuncuda).
## Görsel: kişinin KENDİ teni (kaplama gölgelendiricisi bu dosyada): göğüs merkezinden kollara koyu bir sınır yürür (0.6 sn), arkası
## koyu gri-mavi taş ten: geniş mat yüzler, 3 keskin ışık bandı (sahne ışığı), kas hattında iri lekeler (çizik / yarık ağı yok,
## bütün hasara bağışıklık parıltısı yok). Kişi vuruş yaparken kenarlara kısa açık ton gelir. Kesik engellenince (kalkan canı düşer)
## o yerde kuru, açık tonlu sıyırma kıymığı kalır ve birkaç koyu tane dökülür. 8 sn sonunda kararma göğse çekilir (0.5 sn),
## kaplama kaldırılır: kişinin ilk malzemesi aynen kalır. Yenilemede kaplama çoğalmaz (eski kaplama devralınır).
## Parçalar: plan/blender/doton/v2/doton_domu.py → data/fx_doton_domu.bin

const ID := "doton_domu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const SURE := 8.0

const TEN_SH := """
shader_type spatial;
render_mode cull_back, specular_disabled;
uniform vec3 c0 : source_color = vec3(0.671, 0.698, 0.725);
uniform vec3 c1 : source_color = vec3(0.396, 0.404, 0.475);
uniform vec3 c2 : source_color = vec3(0.188, 0.188, 0.224);
uniform vec3 merkez = vec3(0.0);   // göğüs (dünya); her kare güncellenir
uniform float yay = 0.0;           // kaplanan yarıçap (m)
uniform float vurus = 0.0;         // vuruş anı: kenarlara kısa açık ton
varying vec3 wp;
varying vec3 lp;
vec3 h33(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; uint krm_i = (krm_h ^ 2654435769u) * 2246822519u; krm_i ^= krm_i >> 15u; uint krm_j = (krm_i ^ 1640531527u) * 3266489917u; krm_j ^= krm_j >> 14u; return vec3(float(krm_h >> 8u) / 16777216.0, float(krm_i >> 8u) / 16777216.0, float(krm_j >> 8u) / 16777216.0); }
float leke(vec3 p) {
	// iri, yumuşak sınırlı hücre tonu (kas hattında geniş yüz hissi; çizgi yok)
	vec3 i = floor(p); vec3 f = fract(p);
	float d1 = 9.0; vec3 id = vec3(0.0);
	for (int z = -1; z <= 1; z++) for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		vec3 g = vec3(float(x), float(y), float(z));
		vec3 r = g + h33(i + g) - f;
		float d = dot(r, r);
		if (d < d1) { d1 = d; id = i + g; }
	}
	return h33(id * 1.7).x;
}
void vertex() {
	lp = VERTEX;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float d = distance(wp, merkez) - yay;
	float aw = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((aw) - (d))); }
	ALPHA = clamp(-d / aw * 0.5 + 0.5, 0.0, 1.0);
	
	float l = leke(lp * 7.0);
	vec3 a = mix(c1, c1 * 0.86, ke_ad(0.62, l));
	// yürüyen sınır: en ön 6 cm koyu bant
	float bw = max(fwidth(d) * 0.75, 1e-4);
	float sinir = smoothstep(-0.06 - bw, -0.06 + bw, d);
	ALBEDO = mix(a, c2, sinir);
	ROUGHNESS = 1.0;
	float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float fw = max(fwidth(fr) * 0.75, 1e-3);
	EMISSION = c0 * 0.35 * vurus * smoothstep(0.62 - fw, 0.62 + fw, fr);

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	vec3 b = mix(c2, c1, smoothstep(-0.1 - w, -0.1 + w, nl));
	b = mix(b, c0, smoothstep(0.5 - w, 0.5 + w, nl) * 0.7);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b / max(c1, vec3(0.02)) * 0.85;
}
"""

static var _sh: Shader = null


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.5)
	var g: Vector3 = pj.gp(c.global_position)
	_zone(g, 3.0)
	var v := O.yukle(ID)
	_ten(pj, c, v)
	O.YI.ekle(g, 1.6, O.YI.YARIK, 4.0)
	if c is Player:
		Buffs.add("domu", 8.0, {"armor": 0.85, "melee": 1.4, "speed": 0.85, "_name": "Domu", "_desc": "taş ten: fiziksel hasar neredeyse sıfır"})
	Sfx.play("earth", c.global_position, 1.2)


static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s = size * VFX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


## Kişinin kendi ağlarına kaplama (kemiğe iliştirilmiş ek ağlar ve başka kaplaması olanlar hariç); yenilemede eskisini devral
static func _ten(pj, c: Node3D, v: Dictionary) -> void:
	var mdl = c.get("model")
	if mdl == null or not is_instance_valid(mdl) or not (mdl as Node).is_inside_tree():
		return
	var onceki = (mdl as Node).get_meta("domu_ten") if (mdl as Node).has_meta("domu_ten") else null
	if onceki is Dictionary and is_instance_valid(onceki.get("nd")):
		(onceki["st"] as Dictionary)["bas"] = Time.get_ticks_msec() / 1000.0   # yenileme: aynı kaplama, süre baştan
		return
	if _sh == null:
		_sh = Shader.new()
		_sh.code = Game.sh(TEN_SH)
	var m := ShaderMaterial.new()
	m.shader = _sh
	var liste: Array = []
	for x in (mdl as Node).find_children("*", "MeshInstance3D", true, false):
		var gi: MeshInstance3D = x
		if gi.material_overlay != null or not gi.visible:
			continue
		var p = gi.get_parent()
		var ekli := false
		while p != null and p != mdl:
			if p is BoneAttachment3D:
				ekli = true
				break
			p = p.get_parent()
		if ekli:
			continue
		gi.material_overlay = m
		liste.append(weakref(gi))
	if liste.is_empty():
		return
	var gogus = pj.bone_attach(c, "UpperChest")
	var nd := Node.new()
	O.sahne().add_child(nd)
	var st := {"bas": Time.get_ticks_msec() / 1000.0, "t": 0.0, "vur": 0.0, "kalkan": -1.0, "hp": float(c.get("hp")) if c.get("hp") != null else 0.0, "eylem": ""}
	(mdl as Node).set_meta("domu_ten", {"nd": nd, "st": st})
	var cw: WeakRef = weakref(c)
	var gw: WeakRef = weakref(gogus) if gogus else weakref(c)
	var kemikli: bool = gogus != null   # düğümün kendisi yakalanmaz (serbest kalabilir)
	var ndw: WeakRef = weakref(nd)
	var mw: WeakRef = weakref(mdl)
	var bitir := func():
		for w in liste:
			var x = w.get_ref()
			if x != null and is_instance_valid(x) and x.material_overlay == m:
				x.material_overlay = null   # ilk malzeme ve ölçek aynen kalır
		var md = mw.get_ref()
		if md != null and is_instance_valid(md) and md.has_meta("domu_ten"):
			md.remove_meta("domu_ten")
		var gg = gw.get_ref()
		if kemikli and gg != null and is_instance_valid(gg):
			gg.queue_free()
		var n2 = ndw.get_ref()
		if n2 != null and is_instance_valid(n2):
			n2.queue_free()
	O.surec(nd, 60.0, func(_u: float):
		var simdi := Time.get_ticks_msec() / 1000.0
		var x: float = simdi - float(st["bas"])
		var dt := clampf(x - float(st["t"]), 0.0, 0.05)
		st["t"] = x
		var cc = cw.get_ref()
		var gg = gw.get_ref()
		if cc == null or not is_instance_valid(cc) or gg == null or (cc.has_method("is_dead") and cc.is_dead()) or x > SURE:
			bitir.call()
			return
		m.set_shader_parameter("merkez", (gg as Node3D).global_position + Vector3.UP * (0.05 if kemikli else 1.25))
		# 0-0.6 sn göğüsten dışa yürür (1.7 m), son 0.5 sn göğse çekilir
		var ac := 1.0 - pow(1.0 - clampf(x / 0.6, 0.0, 1.0), 2.0)
		var kap := clampf((x - (SURE - 0.5)) / 0.5, 0.0, 1.0)
		m.set_shader_parameter("yay", 1.7 * ac * (1.0 - kap * kap))
		# vuruş anı: kişi saldırıya geçince kenarlara kısa açık ton
		var ey := ""
		if cc is Player:
			ey = String(cc.combat.action)
		elif cc.get("state") != null:
			ey = String(cc.state)
		if ey.contains("attack") and not String(st["eylem"]).contains("attack"):
			st["vur"] = 1.0
		st["eylem"] = ey
		st["vur"] = maxf(0.0, float(st["vur"]) - dt / 0.2)
		m.set_shader_parameter("vurus", float(st["vur"]))
		# engellenen kesik: kalkan canı düştüyse (ya da can) sıyırma çizgisi + koyu taneler
		var vur := false
		var sh: Dictionary = (cc as Node).get_meta("shields", {})
		if sh.has("domu"):
			var kh := float((sh["domu"] as Dictionary).get("hp", 0.0))
			if float(st["kalkan"]) >= 0.0 and kh < float(st["kalkan"]) - 0.01:
				vur = true
			st["kalkan"] = kh
		var hp: float = float(cc.get("hp")) if cc.get("hp") != null else 0.0
		if hp < float(st["hp"]) - 0.01:
			vur = true
		st["hp"] = hp
		if vur and not v.is_empty() and x < SURE - 0.5:
			_siyirma(v, cc as Node3D))
	# başlangıç: göğüsten dökülen koyu taneler (bedenden aşağı)
	if not v.is_empty():
		for i in 5:
			_tane(v, c.global_position + Vector3(randf_range(-0.2, 0.2), randf_range(0.9, 1.5), randf_range(-0.2, 0.2)))


## Kuru sıyırma kıymığı: gövdenin önünde, kesik yönünde yatık; 0.8 sn sonra uçlarından çözülür. Birkaç koyu tane dökülür.
static func _siyirma(v: Dictionary, c: Node3D) -> void:
	var m := O.mi(v, "siyirma%d" % (randi() % 2), O.tas("A"), {}, false)
	O.sahne().add_child(m)
	var fw: Vector3 = c.face_dir() if c.has_method("face_dir") else -c.global_basis.z
	var yan := fw.cross(Vector3.UP).normalized()
	var p: Vector3 = c.global_position + Vector3.UP * randf_range(1.0, 1.45) + fw * 0.17 + yan * randf_range(-0.14, 0.14)
	m.global_position = p
	m.global_basis = Basis.looking_at(fw, Vector3.UP).rotated(fw, randf_range(-1.0, 1.0))
	var mw: WeakRef = weakref(m)
	var cw: WeakRef = weakref(c)
	var ofs: Vector3 = p - c.global_position
	O.surec(m, 0.9, func(x: float):
		var mm = mw.get_ref()
		var cc = cw.get_ref()
		if mm == null or cc == null:
			return
		mm.global_position = (cc as Node3D).global_position + ofs
		mm.set_instance_shader_parameter("sonum", clampf((x - 0.55) / 0.35, 0.0, 1.0)))
	for i in 3:
		_tane(v, p + Vector3(randf_range(-0.05, 0.05), 0, randf_range(-0.05, 0.05)))
	Sfx.play("clink", p, 0.7, 0.35)


## Bedenden dökülen koyu tane: aşağı düşer, yerde çözülür
static func _tane(v: Dictionary, p0: Vector3) -> void:
	var m := O.mi(v, "tane%d" % (randi() % 3), O.tas("A"), {}, false)
	O.sahne().add_child(m)
	m.global_position = p0
	var vel0 := Vector3(randf_range(-0.6, 0.6), randf_range(-0.2, 0.8), randf_range(-0.6, 0.6))
	var yer: float = DotonLib.floor_at(p0).y + 0.02
	var st := {"p": p0, "v": vel0, "t": 0.0, "otur": -1.0}
	var sp := Vector3(randf_range(-8, 8), randf_range(-8, 8), randf_range(-8, 8))
	var mw: WeakRef = weakref(m)
	O.surec(m, 1.4, func(x: float):
		var dt := clampf(x - float(st["t"]), 0.0, 0.05)
		st["t"] = x
		var mm = mw.get_ref()
		if mm == null:
			return
		if float(st["otur"]) < 0.0:
			var vel: Vector3 = st["v"] + Vector3.DOWN * 16.0 * dt
			var q: Vector3 = st["p"] + vel * dt
			mm.rotation += sp * dt
			if q.y < yer:
				q.y = yer
				st["otur"] = x
			st["v"] = vel
			st["p"] = q
			mm.global_position = q
		else:
			mm.set_instance_shader_parameter("sonum", clampf((x - float(st["otur"]) - 0.2) / 0.4, 0.0, 1.0)))
