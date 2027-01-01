extends RefCounted
## Katon: Enben v2 (Katon rehberi kart 69, palet F): elden çıkan tek, uca doğru incelen esnek ateş kırbacı önde geniş bir yay çizer;
## kök kalın, orta S biçiminde, uç parlak; kıvrım dalgası kökten uca akar. Ara temaslarda yana kıvılcım, uç hedefe dolanırsa sarar ve
## gerilir (hedef çekilir); ıskada uçta kısa bir şaklama.
## Oynanış eskisiyle birebir (katon_g5.enben): 16 nokta, 13 m, meşguliyet 0.9, menzil 14, 0.7 sn savrulma, 0.02 sn adımla 1.4 m temas,
## hasar 0.45 × çarpan (knock 3, yanma 4), uç (s > 0.6) hedefe değerse 0.25 sn'de yapanın 2 m önüne çekilir + 0.6 sn sersemleme.
## Görsel: plan/blender/katon/v2/katon_enben.py → data/fx_katon_enben.bin. Kırbaç meshi her karede savrulma eğrisine gölgelendiricide giydirilir
## (paralel taşınan çerçeve: uç bükülürken yüzey ters dönmez, burulmaz).

const ID := "katon_enben"
const BOYA := {
	"sak": [Vector3(0.45, 0.035, 0.02), Vector3(2, 0.42, 0.02), Vector3(3.2, 1.6, 0.08), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1, 4), "kontrast": 1.4, "yirt": 0.5, "kontur": 0.1}],
	"sarim": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.6, 5), "kontrast": 1.7, "yirt": 0.45, "delik": 0.03, "kontur": 0.13}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const WN := 16
const WL := 13.0
const DUR := 0.7
const NP := 24      # görünen eğrinin nokta sayısı (eski görselle aynı: el + 23)
## eski etkin zamanlama (throw stili, 0.25 / 0.5); kendi 60 kare/sn klibi (yapan.py anahtarları aynen)
const PANIM := {"base": "throw", "bl": "k_katon_enben", "pre": 0.25, "post": 0.5, "kendi": true}

const KIRBAC_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 c0 : source_color = vec3(1.0, 0.969, 0.808);
uniform vec3 c1 : source_color = vec3(1.0, 0.894, 0.345);
uniform vec3 c2 : source_color = vec3(1.0, 0.698, 0.110);
uniform vec3 c3 : source_color = vec3(1.0, 0.447, 0.078);
uniform vec3 c4 : source_color = vec3(0.937, 0.224, 0.047);
uniform vec3 c5 : source_color = vec3(0.725, 0.118, 0.043);
uniform vec3 P[24];      // eğri noktaları (dünya)
uniform vec3 A[24];      // geniş eksen (savrulma düzleminde, eğriye dik)
uniform vec3 W[24];      // ince eksen
uniform float sonum = 0.0;
uniform float evre = 0.0;
varying vec3 vc;
varying float vu;

float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	vc = COLOR.rgb;
	float u = clamp(-VERTEX.z, 0.0, 1.0);
	vu = u;
	float f = u * 23.0;
	int i = min(int(f), 22);
	float k = f - float(i);
	vec3 p = mix(P[i], P[i + 1], k);
	vec3 a = normalize(mix(A[i], A[i + 1], k) + vec3(1e-5));
	vec3 w = normalize(mix(W[i], W[i + 1], k) + vec3(1e-5));
	float t = TIME * 1.0 + evre;
	// kesit nefesi (kökten uca akan kabarma) + dillerin titremesi
	float kab = 1.0 + 0.22 * sin(t * 16.0 - u * 26.0) * (0.4 + u);
	float ox = VERTEX.x * kab;
	float oy = VERTEX.y * kab + 0.04 * sin(t * 21.0 + u * 30.0) * u;
	VERTEX = p + a * ox + w * oy;
}

float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = TIME + evre;
	float r = vc.r;
	float lek = n3(vec3(UV.x * 3.0 - t * 5.0, UV.y * 6.0, vc.g * 9.0));
	float ton = vc.b + (lek - 0.5) * 0.4 - r * 0.25 + 0.04;
	float yirt = n3(vec3(UV.x * 5.0 - t * 4.0, UV.y * 9.0, 3.0));
	{ float _d = yirt - (vu * vu * 0.4 - 0.25 + sonum * 1.3); float _w = max(fwidth(_d), 1e-4); { hd_k *= (hd_ken((_d) - (-_w))); } ALPHA = clamp(_d / _w * 0.5 + 0.5, 0.0, 1.0);  }
	vec3 col = c5;
	col = mix(col, c4, hd_ken((ton) - (0.30)));
	col = mix(col, c3, hd_ken((ton) - (0.44)));
	col = mix(col, c2, hd_ken((ton) - (0.58)));
	col = mix(col, c1, hd_ken((ton) - (0.72)));
	col = mix(col, c0, hd_ken((ton) - (0.86)));
	ALBEDO = col * mix(1.0, 1.15, ke_ad(0.58, ton));

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""

static var _sh: Shader = null


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, WL + 1.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if tt != null and c.has_method("face_to"):
		c.face_to(tt.global_position)
	pj.anim(c, "slash_b", 1.3)
	var fw: Vector3 = pj.fwd(c, tt)
	var side: Vector3 = fw.cross(Vector3.UP).normalized()
	var hit_done := {}
	var m: float = Jutsu._mult(c) * Jutsu._elem_bonus(c, "katon")
	var tk := [0.0]
	var wrapped := [false]
	# kırbacın o anki eğrisi: hasar noktaları da görünen gövde de bundan (eskisiyle aynı)
	var egri = func(u: float, n: int, el: Vector3) -> Array:
		var sweep: float = lerpf(-1.1, 1.1, smoothstep(0.1, 0.75, u))
		var pts: Array = [el]
		for k in n:
			var s: float = float(k + 1) / n
			var a: float = sweep - s * 0.55 * sin(u * PI)   # uç geriden gelir (dalga)
			var reach: float = WL * s * smoothstep(0.0, 0.25, u + s * 0.05) * (1.0 - smoothstep(0.82, 1.0, u) * s)
			pts.append(el + (fw * cos(a) - side * sin(a)) * reach + Vector3.UP * (sin(s * 6.0 + u * 12.0) * 0.3 - s * 0.7))
		return pts
	_kirbac(pj, c, v, egri, fw, wrapped)
	_yanik(pj, v, c.global_position, fw)
	pj.every(DUR, 0.02, func(_i, _k):
		var c_l1: Node3D = __cw.get_ref()
		var tt_l1 = __ttw.get_ref()
		tk[0] += 0.02
		if not pj.live(c_l1):
			return
		var u: float = tk[0] / DUR
		var hand: Vector3 = c_l1.global_position + Vector3.UP * 1.3 + fw * 0.5
		var pts: Array = egri.call(u, WN, hand)
		if u > 0.12:
			for k in range(4, pts.size(), 3):
				var p: Vector3 = pts[k]
				var s: float = float(k) / (pts.size() - 1)
				for e in pj.enemies_near(c_l1, p, 1.4):
					if not hit_done.has(e):
						hit_done[e] = true
						var ep: Vector3 = e.global_position + Vector3.UP * 1.1
						_sak(v, ep, side, 1.0)
						e.take_hit(pj.inf(c_l1, ID, 0.45 * m, {"knock": 3.0, "kind": "heavy", "burn": 4.0, "dir": (e.global_position - c_l1.global_position).normalized()}))
						# tek hedefe dolanma: ucu değen hedef kullanıcıya çekilir (kanon kırbaç)
						if e == tt_l1 and not wrapped[0] and s > 0.6:
							wrapped[0] = true
							var to: Vector3 = c_l1.global_position + fw * 2.0
							var tw: Tween = e.create_tween()
							tw.tween_property(e, "global_position", Vector3(to.x, e.global_position.y, to.z), 0.25).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
							pj.st(e, "stun", 0.6)
							_sarim(v, e), Callable())
	Sfx.play("whoosh", c.global_position, 0.8, 0.8)
	Sfx.play("swing_chain", c.global_position, 0.8, 0.6)
	Sfx.play("fire", c.global_position + fw * 4.0, 1.1, 0.7)


## Görünen kırbaç: her kare 24 noktalı eğri (sap gerçek elde, ilk metrelerde hasar eğrisine oturur), paralel taşınan çerçeve
static func _kirbac(pj, c: Node3D, v: Dictionary, egri: Callable, fw: Vector3, wrapped: Array) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if _sh == null:
		_sh = Shader.new()
		_sh.code = Game.sh(KIRBAC_SH)
	var mat := ShaderMaterial.new()
	mat.shader = _sh
	mat.set_shader_parameter("evre", randf() * 10.0)
	var mi := MeshInstance3D.new()
	mi.mesh = (v["m"] as Dictionary).get("kirbac")
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = Game.yol_kutusu()   # köşeler gölgelendiricide dünyaya taşınır
	O.sahne().add_child(mi)
	mi.global_transform = Transform3D.IDENTITY
	var uzak := O.kamera_uzak(c.global_position)
	var uc: GPUParticles3D = null
	var __ucw = O.zb(uc)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if uzak < 40.0:
		uc = O.kor(14 if uzak < 15.0 else 6, 0.15, Vector3.UP, 120.0, 0.5, 3.0)
		__ucw = O.zb(uc)
		O.sahne().add_child(uc)
		uc.global_position = c.global_position + Vector3.UP
	var l := O.isik(mi, 3.0, 7.0)
	var sakladi := [false]
	var P := PackedVector3Array()
	var A := PackedVector3Array()
	var W := PackedVector3Array()
	P.resize(NP)
	A.resize(NP)
	W.resize(NP)
	O.surec(mi, DUR + 0.12, func(x: float):
		var c_l0: Node3D = __cw.get_ref()
		var uc_l0: GPUParticles3D = __ucw.get_ref()
		if not is_instance_valid(c_l0):
			mat.set_shader_parameter("sonum", 1.0)
			return
		var u := minf(1.0, x / DUR)
		var hand: Vector3 = c_l0.global_position + Vector3.UP * 1.3 + fw * 0.5
		var ps: Array = egri.call(u, NP - 1, hand)
		var fark: Vector3 = pj.hand_pos(c_l0, true) - hand
		for i in 6:
			ps[i] += fark * (1.0 - i / 6.0)
		# paralel taşınan çerçeve: ilk dik eksen yukarı; her noktada teğete dik kalacak kadar döndürülür (burulma yok)
		var up := Vector3.UP
		for i in NP:
			var tg: Vector3 = (ps[mini(i + 1, NP - 1)] - ps[maxi(i - 1, 0)])
			tg = tg.normalized() if tg.length() > 1e-4 else fw
			up = (up - tg * up.dot(tg))
			up = up.normalized() if up.length() > 1e-4 else Vector3.UP
			P[i] = ps[i]
			W[i] = up
			A[i] = tg.cross(up).normalized()
		mat.set_shader_parameter("P", P)
		mat.set_shader_parameter("A", A)
		mat.set_shader_parameter("W", W)
		mat.set_shader_parameter("sonum", clampf((x - DUR) / 0.12, 0.0, 1.0))
		if uc_l0 and is_instance_valid(uc_l0):
			uc_l0.global_position = ps[NP - 1]
			if u >= 0.95:
				uc_l0.emitting = false
		if l:
			l.global_position = ps[NP / 2]
			l.light_energy = 3.0 * (1.0 - clampf((x - DUR) / 0.12, 0.0, 1.0))
		# ıskada boşta şaklama: savrulma bitmeden uç hızla döner, kimse sarılmadıysa kısa patlama
		if not sakladi[0] and u >= 0.78:
			sakladi[0] = true
			if not wrapped[0]:
				_sak(v, ps[NP - 1], (ps[NP - 1] - ps[NP - 2]).normalized(), 0.7)
				Sfx.play("hit_chain", ps[NP - 1], 1.6, 0.6))
	if uc:
		uc.get_tree().create_timer(DUR + 1.0).timeout.connect(uc.queue_free)


## Ara temas / şaklama: yana açılan sivri kıvılcım dilleri (0.35 sn)
static func _sak(v: Dictionary, at: Vector3, yon: Vector3, s: float) -> void:
	var n := O.mi(v, "sak", _boya("sak"), {"dalga": 0.03, "salinim": 0.04, "akis": 3.0, "ton_kay": 0.4})
	O.sahne().add_child(n)
	n.global_position = at
	var y := yon.normalized() if yon.length() > 0.01 else Vector3.FORWARD
	n.global_basis = Basis.looking_at(y, Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT)
	var l := O.isik(n, 4.0, 8.0)
	O.surec(n, 0.35, func(x: float):
		var b := 1.0 - pow(1.0 - clampf(x / 0.06, 0.0, 1.0), 3.0)
		n.scale = Vector3.ONE * s * (0.3 + 0.9 * b)
		n.set_instance_shader_parameter("ton_kay", 0.4 * (1.0 - clampf(x / 0.12, 0.0, 1.0)))
		n.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.23, 0.0, 1.0))
		if l:
			l.light_energy = 4.0 * (1.0 - x / 0.35))
	var kk := O.kor(10, 0.15, y, 70.0, 3.0, 9.0, true, true)
	O.sahne().add_child(kk)
	kk.global_position = at
	kk.get_tree().create_timer(0.8).timeout.connect(kk.queue_free)


## Uç hedefe dolanır: göğüs hizasında iki tur sarmal, çekiş boyunca gergin (dar), sonra söner
static func _sarim(v: Dictionary, e: Node3D) -> void:
	var hgt := float(e.get("height")) if e.get("height") != null else 1.8
	var rad := maxf(0.4, float(e.get("radius")) if e.get("radius") != null else 0.5)
	var n := O.mi(v, "sarim", _boya("sarim"), {"dalga": 0.02, "salinim": 0.03, "akis": 4.0, "ton_kay": 0.2})
	e.add_child(n)
	n.position = Vector3(0, hgt * 0.45, 0)
	O.surec(n, 0.7, func(x: float):
		var sar := 1.0 - pow(1.0 - clampf(x / 0.1, 0.0, 1.0), 2.0)
		var ger := clampf((x - 0.1) / 0.2, 0.0, 1.0)
		n.scale = Vector3(rad * (1.6 - 0.45 * ger), hgt * 0.5, rad * (1.6 - 0.45 * ger))
		n.rotation.y = -sar * 3.0
		n.set_instance_shader_parameter("sonum", maxf(1.0 - sar, clampf((x - 0.4) / 0.3, 0.0, 1.0))))


## Savrulma yayının yanık izi (eskisiyle aynı yer ve boy: 8.5 m önde, 19 × 10 m, 4 sn)
static func _yanik(pj, v: Dictionary, at: Vector3, fw: Vector3) -> void:
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("yay")
	dc.size = Vector3(19.0, 3.0, 10.0)
	dc.cull_mask = 0xFFFFF
	dc.modulate.a = 0.0
	O.sahne().add_child(dc)
	dc.global_position = pj.gp(at + fw * 8.5) + Vector3.UP * 0.5
	dc.global_basis = Basis.looking_at(fw, Vector3.UP)
	var tw := dc.create_tween()
	tw.tween_property(dc, "modulate:a", 1.0, 0.4).set_delay(0.15)
	tw.tween_interval(3.0)
	tw.tween_property(dc, "modulate:a", 0.0, 0.8)
	tw.tween_callback(dc.queue_free)
