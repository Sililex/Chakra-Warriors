extends RefCounted
## Katon: Beni Jigumo v2 (Katon rehberi kart 45, palet S): zeminde düzensiz radyal iplikler ve aralarını bağlayan kızıl ağ.
## Oynanış eskisiyle birebir (katon_g5.beni_jigumo): meşguliyet 0.7, ağ 6 m önde (zemin), 5 sn boyunca her 0.4 sn'de 5.6 m içindekilere
## yanık 1.5 + yavaşlama 0.5; hasar yok. Görsel: plan/blender/katon/v2/katon_beni_jigumo.py → data/fx_katon_beni_jigumo.bin.
## Durumlar tek kökten (ağ düğümü + kendi gölgelendiricisi): kurulum (elden yere ince alev ipliği; ana teller merkezden sırayla, sonra
## halkalar; açılan cephe parlak) → hazır (koyu kızıl teller, kavşaklarda nabız atan küçük sıcak düğümler; dikey alev YOK) → tetik
## (ağa basanın ayağına doğru ağ kapanır, oradaki teller dikleşip alev olur) → tüketim (yanan bölge kararır, bir daha parlamaz; sonunda
## ağ kesik kenarla silinir). Ağın köşeleri zemine yatırılır (eğimde teller havada kalmaz).

const ID := "katon_beni_jigumo"
const BOYA := {
	"ip": [Vector3(0.12, 0.004, 0.015), Vector3(0.7, 0.035, 0.018), Vector3(1.5, 0.24, 0.03), Vector3(3.4, 1.7, 0.3), {"sik": Vector2(0.5, 3), "kontrast": 1.2, "yirt": 0.2, "kontur": 0.06}],
	"alev": [Vector3(0.16, 0.004, 0.022), Vector3(1.15, 0.05, 0.018), Vector3(2.2, 0.42, 0.04), Vector3(4.4, 2.7, 0.6), {"sik": Vector2(1, 4.5), "kontrast": 1.7, "yirt": 0.6, "delik": 0.05, "kontur": 0.13}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
## palet S alev dilleri için (açık → koyu)
const PAL := ["FFE9B0", "FFCA63", "F0602A", "D83220", "8E1E1E", "52141D"]
const AG_R := 5.6
const ISIK := Color(1.0, 0.3, 0.15)
const PANIM := {"base": "ground", "bl": "k_katon_beni_jigumo", "pre": 0.3, "post": 0.45, "kendi": true}

const AG_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 koyu : source_color = vec3(0.322, 0.078, 0.114);
uniform vec3 orta : source_color = vec3(0.847, 0.196, 0.125);
uniform vec3 acik : source_color = vec3(1.0, 0.792, 0.388);
uniform vec3 kul : source_color = vec3(0.11, 0.05, 0.05);
uniform float acilis = 0.0;   // kurulum: sıra < acilis görünür (önce ana teller merkezden dışa, sonra halkalar)
uniform float isi = 1.0;      // kurulum parlaklığı (1) -> hazır koyu kızıl (0)
uniform float sonum = 0.0;    // tüketim: kesik kenarla silinme
uniform vec4 tet[8];          // tetik: x, z yerel konum; y sıcaklık 0..1 (eksi = yanmış, bir daha parlamaz); w kapanma yarıçapı (yerel)
uniform float zh[121];        // zemin yükseklik ızgarası (11x11, dünya y - kök y); köşeler gölgelendiricide zemine yatar (her kare)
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
varying vec3 vc;
varying vec3 lp;
float h2(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() {
	vc = COLOR.rgb;
	lp = VERTEX;
	if (zg.w > 0.5) {
		vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		VERTEX.y += (zemin(wp.xz) + 0.04) / length(MODEL_MATRIX[1].xyz);
	}
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
uint hd_u(vec3 hd_vp) { uvec3 hd_vq = floatBitsToUint(hd_vp + vec3(0.5)); uint hd_vh = (hd_vq.x * 1597334677u) ^ ((hd_vq.y ^ (hd_vq.y >> 15u)) * 3812015801u) ^ ((hd_vq.z ^ (hd_vq.z >> 13u)) * 2798796415u); hd_vh = (hd_vh ^ (hd_vh >> 15u)) * 2246822519u; hd_vh = (hd_vh ^ (hd_vh >> 13u)) * 3266489917u; return hd_vh ^ (hd_vh >> 16u); }
float hd_c(vec3 hd_vi) { return float(hd_u(hd_vi) >> 8u) / 16777216.0; }
float hd_g(vec3 hd_vp) { vec3 hd_vi = floor(hd_vp), hd_vf = hd_vp - hd_vi; hd_vf = hd_vf * hd_vf * (3.0 - 2.0 * hd_vf); return clamp((mix(mix(mix(hd_c(hd_vi), hd_c(hd_vi + vec3(1.0, 0.0, 0.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 0.0)), hd_c(hd_vi + vec3(1.0, 1.0, 0.0)), hd_vf.x), hd_vf.y), mix(mix(hd_c(hd_vi + vec3(0.0, 0.0, 1.0)), hd_c(hd_vi + vec3(1.0, 0.0, 1.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 1.0)), hd_c(hd_vi + vec3(1.0, 1.0, 1.0)), hd_vf.x), hd_vf.y), hd_vf.z) - 0.5) * 1.5 + 0.5, 0.0, 1.0); }
float hd_e3(vec3 hd_vp) { return hd_g(hd_vp) * 0.68 + hd_g(hd_vp * 2.3 + vec3(7.0)) * 0.32; }
float hd_e2(vec2 hd_vp) { return hd_e3(vec3(hd_vp, 0.37)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float sira = vc.r + vc.g * 0.22;
	{ hd_k *= (hd_ken((acilis) - (sira))); }
	{ hd_k *= (hd_ken((hd_e2((lp.xz * 60.0)*0.55)) - (sonum))); }
	float on = acilis - sira;
	float ton = vc.b * 0.55;
	ton += ke_ad(0.9, vc.b) * (0.5 + 0.5 * sin(TIME * 3.0 + vc.g * 23.0)) * 0.22;   // düğüm nabzı (yalnız kavşak)
	ton += (1.0 - hd_sm(0.0, 0.1, on)) * 0.55 * isi + 0.2 * isi;              // kurulum cephesi
	bool yandi = false;
	for (int i = 0; i < 8; i++) {
		vec4 t = tet[i];
		float dd = length(lp.xz - t.xz);
		if (t.y > 0.0) {
			ton += t.y * (1.0 - smoothstep(t.w * 0.55, t.w, dd)) * 0.75;
		} else if (t.y < 0.0 && dd < t.w) {
			yandi = true;
		}
	}
	vec3 col = koyu;
	col = mix(col, orta, hd_ken((ton) - (0.42)));
	col = mix(col, acik * 1.15, hd_ken((ton) - (0.78)));
	if (yandi) { col = kul; }
	ALBEDO = col;
	if (hd_k < 0.5) { discard; }
}
"""

static var _sh: Shader
static var _teller := {}   # ana tellerin yerel açı / boy listesi (mesh'ten bir kez çıkar)


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.7)
	var d = pj.fwd(c, t)
	var at = pj.gp(c.global_position + d * 6.0)
	var dur = 5.0
	var hp = pj.hand_pos(c, true)
	var uzak := O.kamera_uzak(at)
	var mat := _boya("alev")
	# elden yere ince alev ipliği (0.2 sn'de uzanır, 0.45 sn yaşar)
	var ip := O.mi(v, "ip", _boya("ip"), {"dalga": 0.0, "salinim": 0.0, "akis": 4.0, "ton_kay": 0.2})
	O.sahne().add_child(ip)
	O.surec(ip, 0.45, func(x: float):
		var c_l0: Node3D = __cw.get_ref()
		var e: Vector3 = pj.hand_pos(c_l0, true) if is_instance_valid(c_l0) else hp
		var hedef: Vector3 = at + Vector3.UP * 0.1
		var yon := hedef - e
		var L := maxf(0.1, yon.length())
		var u := minf(1.0, x / 0.2)
		ip.global_position = e
		ip.global_basis = Basis.looking_at(yon / L, Vector3.UP if absf(yon.y / L) < 0.95 else Vector3.RIGHT).scaled(Vector3(4.0, L * 0.7, L * maxf(0.01, u)))
		ip.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.2, 0.0, 1.0)))
	var st := {"ag": null, "mat": null, "tet": [], "son": {}, "bas": Basis()}
	pj.after(0.18, func():
		var bas := Basis(Vector3.UP, atan2(-d.x, -d.z) + randf_range(-0.4, 0.4))
		var kok := Node3D.new()   # tek kök: kurulum / hazır / tetik / tüketim hep buradan
		O.sahne().add_child(kok)
		kok.global_position = at
		var ag := Node3D.new()
		kok.add_child(ag)
		ag.basis = bas.scaled(Vector3.ONE * AG_R)
		if _sh == null:
			_sh = Shader.new()
			_sh.code = Game.sh(AG_SH)
		var sm := ShaderMaterial.new()
		sm.shader = _sh
		var bos: Array = []
		for i in 8:
			bos.append(Vector4(0, 0, 0, 0))
		sm.set_shader_parameter("tet", bos)
		var iz := _izgara(at, AG_R * 1.1)
		sm.set_shader_parameter("zh", iz[0])
		sm.set_shader_parameter("zg", iz[1])
		for ad in (["isin", "halka", "dugum"] if uzak < 70.0 else ["isin"]):
			var m := MeshInstance3D.new()
			m.mesh = (v["m"] as Dictionary)[ad]
			m.custom_aabb = AABB(Vector3(-1.2, -2.0, -1.2), Vector3(2.4, 4.0, 2.4))   # zemine yatırma gölgelendiricide: kırpılmasın
			m.material_override = sm
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			ag.add_child(m)
		st["ag"] = ag
		st["mat"] = sm
		st["bas"] = bas
		var l := O.isik(kok, 1.6, 9.0, ISIK)
		if l:
			l.position = Vector3.UP * 0.7
		Sfx.play("whoosh", at, 1.4, 0.45)
		var son_x := [0.0]
		O.surec(kok, dur, func(x: float):
			sm.set_shader_parameter("acilis", clampf(x / 0.45, 0.0, 1.0) * 1.3)
			sm.set_shader_parameter("isi", 1.0 - clampf((x - 0.45) / 0.6, 0.0, 1.0))
			sm.set_shader_parameter("sonum", clampf((x - dur + 0.6) / 0.6, 0.0, 1.0))
			if l:
				l.light_energy = lerpf(1.6, 0.35, clampf((x - 0.45) / 0.6, 0.0, 1.0)) * (1.0 - clampf((x - dur + 0.6) / 0.6, 0.0, 1.0))
			_tetik_guncelle(st, maxf(0.0, x - float(son_x[0])))
			son_x[0] = x))
	# --- oynanış
	pj.every(5.0, 0.4, func(_i, _k):
		var c_l3: Node3D = __cw.get_ref()
		for e in pj.enemies_near(c_l3, at, 5.6):
			if pj.live(e) and e.has_method("apply_status"):
				e.apply_status("burn", 1.5)
				e.apply_status("slow", 0.5)
				_tetik(pj, st, v, mat, e, at, uzak), Callable())
	Sfx.play("fire", at, 0.8)


## Tetik (yalnız görsel): ağa basan kişinin ayağına doğru ağ kapanır (0.25 sn), sonra o bölgedeki teller dikleşip alev olur,
## yanan bölge kararır ve bir daha parlamaz. Aynı kişi için 1.2 sn'de bir.
static func _tetik(pj, st: Dictionary, v: Dictionary, mat: Material, e: Node3D, at: Vector3, uzak: float) -> void:
	var __ew = O.zb(e)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var ag = st["ag"]
	if ag == null or not is_instance_valid(ag):
		return
	var now := Time.get_ticks_msec() / 1000.0
	var key := e.get_instance_id()
	if now - float((st["son"] as Dictionary).get(key, -9.0)) < 1.2:
		return
	st["son"][key] = now
	var lp: Vector3 = (st["bas"] as Basis).inverse() * (e.global_position - at) / AG_R
	lp.y = 0.0
	if lp.length() > 1.05:
		return
	for s in st["tet"]:   # yanmış bölge bir daha tutuşmaz
		if float(s["y"]) < 0.0 and Vector2(lp.x - s["x"], lp.z - s["z"]).length() < float(s["w"]):
			return
	var tet: Array = st["tet"]
	if tet.size() >= 8:
		tet.pop_front()
	tet.append({"x": lp.x, "z": lp.z, "y": 0.0, "w": 2.0 / AG_R, "t": 0.0})
	# ayağın iki yanındaki ana teller + aradaki kiriş boyunca dikleşen alevler
	var tl := _tel_acilari(v)
	var r := lp.length()
	var a0 := atan2(lp.z, lp.x)
	var yakin: Array = []
	for q in tl:
		var fa := absf(wrapf(float(q[0]) - a0, -PI, PI))
		yakin.append([fa, q])
	yakin.sort_custom(func(p1, p2): return p1[0] < p2[0])
	var sira := 0
	var uclar: Array = []
	for j in 2:
		var q = yakin[j][1]
		var a := float(q[0])
		var rr := clampf(r, 0.1, float(q[1]) - 0.08)
		var p0 := Vector3(cos(a), 0, sin(a)) * maxf(0.03, rr - 0.11)
		var p1 := Vector3(cos(a), 0, sin(a)) * minf(float(q[1]), rr + 0.11)
		uclar.append(Vector3(cos(a), 0, sin(a)) * rr)
		_tel_alevi(pj, st, v, mat, at, p0, p1, 0.25 + sira * 0.05, uzak)
		sira += 1
	if uzak < 40.0:
		_tel_alevi(pj, st, v, mat, at, uclar[0], uclar[1], 0.33, uzak)
	pj.after(0.25, func():
		var e_l1: Node3D = __ew.get_ref()
		Sfx.play("fire", e_l1.global_position if is_instance_valid(e_l1) else at, 1.5, 0.5)
		if uzak < 40.0:
			var kz := O.kor(10 if uzak < 20.0 else 5, 0.4, Vector3.UP, 30.0, 2.0, 5.0, true, true)
			var gr := Gradient.new()
			gr.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
			gr.colors = PackedColorArray([Color("FFCA63"), Color("D83220"), Color("52141D")])
			var gt := GradientTexture1D.new()
			gt.gradient = gr
			(kz.process_material as ParticleProcessMaterial).color_ramp = gt
			O.sahne().add_child(kz)
			kz.global_position = at + (st["bas"] as Basis) * lp * AG_R + Vector3.UP * 0.2
			kz.get_tree().create_timer(1.0).timeout.connect(kz.queue_free))


## tetik durumlarını gölgelendiriciye yazar: kapanma (0-0.25 sn: yarıçap 2 m → 0.5 m, sıcaklık artar) → alev (0.25-0.9) → yanmış (eksi)
static func _tetik_guncelle(st: Dictionary, dt: float) -> void:
	var sm: ShaderMaterial = st["mat"]
	if sm == null:
		return
	var dizi: Array = []
	for s in st["tet"]:
		s["t"] = float(s["t"]) + dt
		var x := float(s["t"])
		if float(s["y"]) >= 0.0:
			if x < 0.25:
				s["y"] = x / 0.25
				s["w"] = lerpf(2.0, 0.5, x / 0.25) / AG_R
			elif x < 0.9:
				s["y"] = 1.0 - (x - 0.25) / 0.65 * 0.6
				s["w"] = 0.9 / AG_R
			else:
				s["y"] = -1.0
				s["w"] = 1.0 / AG_R
		dizi.append(Vector4(float(s["x"]), float(s["y"]), float(s["z"]), float(s["w"])))
	while dizi.size() < 8:
		dizi.append(Vector4(0, 0, 0, 0))
	sm.set_shader_parameter("tet", dizi)


## tel boyunca (ağ yerelinde p0 → p1) dikleşen kızıl alev dilleri; zemine oturur
static func _tel_alevi(pj, st: Dictionary, v: Dictionary, mat: Material, at: Vector3, p0: Vector3, p1: Vector3, gec: float, uzak: float) -> void:
	var bas: Basis = st["bas"]
	var a: Vector3 = at + bas * p0 * AG_R
	var b: Vector3 = at + bas * p1 * AG_R
	var orta: Vector3 = Game.jutsu_floor_at((a + b) * 0.5 + Vector3.UP)
	var boy := a.distance_to(b)
	if boy < 0.15:
		return
	pj.after(gec, func():
		var m := O.mi(v, "alev", mat, {"dalga": 0.03, "salinim": 0.08, "akis": 3.5})
		O.sahne().add_child(m)
		var yon := Vector3(b.x - a.x, 0, b.z - a.z).normalized()
		var p := Vector3(a.x, orta.y, a.z)
		m.global_position = p
		m.global_basis = Basis.looking_at(yon, Vector3.UP)
		var hedef := Vector3(1.6, randf_range(1.3, 1.8), boy)
		O.surec(m, 0.65, func(x: float):
			var y := 1.0 - pow(1.0 - clampf(x / 0.08, 0.0, 1.0), 3.0)
			m.scale = Vector3(hedef.x, maxf(0.02, hedef.y * y), hedef.z)
			m.set_instance_shader_parameter("isi", 1.0 - clampf((x - 0.2) / 0.4, 0.0, 1.0) * 0.6)
			m.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.3, 0.0, 1.0))))


## ana tellerin yerel açısı (xz) ve boyu: isin mesh'inin köşelerinden (G = tel sırası) bir kez çıkarılır
static func _tel_acilari(v: Dictionary) -> Array:
	if _teller.has("a"):
		return _teller["a"]
	var ar: Array = ((v["m"] as Dictionary)["isin"] as ArrayMesh).surface_get_arrays(0)
	var pv: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]
	var cv: PackedColorArray = ar[Mesh.ARRAY_COLOR]
	var uc := {}
	for k in pv.size():
		var g := int(round(cv[k].g * 9.0))
		var p := pv[k]
		if not uc.has(g) or Vector2(p.x, p.z).length() > Vector2((uc[g] as Vector3).x, (uc[g] as Vector3).z).length():
			uc[g] = p
	var out: Array = []
	for g in uc:
		var p: Vector3 = uc[g]
		out.append([atan2(p.z, p.x), Vector2(p.x, p.z).length()])
	_teller["a"] = out
	return out


## Zemin yükseklik ızgarası (11x11, kök yüksekliğine göre): gölgelendirici köşeleri her karede buna yatırır (eğimde teller havada kalmaz)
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
