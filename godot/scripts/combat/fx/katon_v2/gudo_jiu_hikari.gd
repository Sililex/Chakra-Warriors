extends RefCounted
## Gudō jiù Hikari v2 (Katon rehberi kart 63): gidip hedefte genişleyen, ışık saçıp aynı çekirdekle sahibine geri dönen tek siyah küre.
## Oynanış eskisiyle birebir (katon_fx_f.gudo_jiu_hikari): meşguliyet 1.0, menzil 32; 0.35 sn sonra güdümlü küre (hız 30, ömür 1.4,
## 0.4 hasar, savurma 4); varınca 0.35 sn şişer, sonra 7 m 2.2 hasar (savurma 20, kaldırma 6, kalkan deler), çatlak zemin 3 m / 5 sn, sarsıntı 0.9.
## Dönüş görsel: aynı çekirdek küçülüp 0.25 sn sonra 0.5 sn'de sahibine yay çizerek döner (dönüşte ikinci darbe yok).
## Görünüş: açık avucun üstünde tutulan küre; gidişte kenar karanlık, dar kenar ışığı; hedefte ince beyaz yarıklar açılarak yüzeyi doldurur,
## ak ışıma + ışık iğneleri + silinme pulları; yer silinmiş gibi açılır (yanık değil). Kuyruk yönü anlık hızdan; dönüş izi daha ince.
## Görsel: plan/blender/katon/v2/gudo_jiu_hikari.py → data/fx_gudo_jiu_hikari.bin. Palet O gölgelendiricisi burada (kure_mat()), Zangetsu da kullanır.

const ID := "gudo_jiu_hikari"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const ISIN := ["FFFFFF", "FFFFFF", "F2F3FA", "C8C9DB", "C8C9DB", "9C9DB2"]

## Palet O: kesintisiz eğrisel yüzey; neredeyse siyah gövde, dar kenar ışığı (hilal = yalnız bir yanda, hilal_a yönünde),
## yarik: yerel konumdan hücre kenarı ince beyaz yarıklar (0 yok → 1 yüzeyi doldurur), beyaz: ışıma (bütün ton aklaşır)
const KURE_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.784, 0.788, 0.859);
uniform vec3 c1 : source_color = vec3(0.141, 0.141, 0.196);
uniform vec3 c2 : source_color = vec3(0.027, 0.027, 0.039);
instance uniform float yarik = 0.0;
instance uniform float beyaz = 0.0;
instance uniform float hilal = 0.0;
instance uniform float hilal_a = 0.0;
instance uniform float kenar = 1.0;
instance uniform float nabiz = 0.0;
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
varying vec3 lp;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
vec3 h33(vec3 p) { return vec3(h3(p), h3(p + 11.7), h3(p + 23.1)); }
float hucre(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x);
	float d1 = 9.0; float d2 = 9.0;
	for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) for (int c = -1; c <= 1; c++) {
		vec3 g = vec3(float(a), float(b), float(c));
		float d = length(g + h33(i + g) - f);
		if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) { d2 = d; }
	}
	return d2 - d1;
}
void vertex() {
	lp = VERTEX;
	// nabız: yüzey kesintisiz kalır, yalnız hafif kabarır
	VERTEX *= 1.0 + nabiz * 0.06 * sin(TIME * 18.0 + evre);
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
uint hd_u(vec3 hd_vp) { uvec3 hd_vq = floatBitsToUint(hd_vp + vec3(0.5)); uint hd_vh = (hd_vq.x * 1597334677u) ^ ((hd_vq.y ^ (hd_vq.y >> 15u)) * 3812015801u) ^ ((hd_vq.z ^ (hd_vq.z >> 13u)) * 2798796415u); hd_vh = (hd_vh ^ (hd_vh >> 15u)) * 2246822519u; hd_vh = (hd_vh ^ (hd_vh >> 13u)) * 3266489917u; return hd_vh ^ (hd_vh >> 16u); }
float hd_c(vec3 hd_vi) { return float(hd_u(hd_vi) >> 8u) / 16777216.0; }
float hd_g(vec3 hd_vp) { vec3 hd_vi = floor(hd_vp), hd_vf = hd_vp - hd_vi; hd_vf = hd_vf * hd_vf * (3.0 - 2.0 * hd_vf); return clamp((mix(mix(mix(hd_c(hd_vi), hd_c(hd_vi + vec3(1.0, 0.0, 0.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 0.0)), hd_c(hd_vi + vec3(1.0, 1.0, 0.0)), hd_vf.x), hd_vf.y), mix(mix(hd_c(hd_vi + vec3(0.0, 0.0, 1.0)), hd_c(hd_vi + vec3(1.0, 0.0, 1.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 1.0)), hd_c(hd_vi + vec3(1.0, 1.0, 1.0)), hd_vf.x), hd_vf.y), hd_vf.z) - 0.5) * 1.5 + 0.5, 0.0, 1.0); }
float hd_e3(vec3 hd_vp) { return hd_g(hd_vp) * 0.68 + hd_g(hd_vp * 2.3 + vec3(7.0)) * 0.32; }
float hd_e2(vec2 hd_vp) { return hd_e3(vec3(hd_vp, 0.37)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec2 yn = normalize(NORMAL.xy + vec2(0.0001));
	float yan = dot(yn, vec2(cos(hilal_a), sin(hilal_a)));
	float k = kenar * mix(1.0, smoothstep(0.1, 0.6, yan), hilal);
	vec3 col = c2;
	col = mix(col, c1, hd_ken((fr) - (0.55)));
	if (fr > 0.83 - 0.1 * k && k > 0.05) { col = c0; }
	// beyaz yarıklar: hedefte açılır, yüzeyi doldurur
	if (yarik > 0.0) {
		float e = hucre(lp * 3.2 + vec3(evre));
		col = mix(col, vec3(1.0), hd_ken((0.05 + 0.5 * yarik * yarik) - (e)));
	}
	col = mix(col, mix(col, vec3(1.0), ke_ad(0.3, beyaz + fr * 0.5) * beyaz), hd_ken((beyaz) - (0.0)));
	{ hd_k *= ((sonum > 0.0) ? hd_ken((hd_e3((lp * 9.0)*0.55)) - (sonum)) : 1.0); }
	ALBEDO = col * (1.0 + 1.6 * beyaz);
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


static func _kure(v: Dictionary, r: float) -> Node3D:
	var n := Node3D.new()
	var m := O.mi(v, "top", kure_mat(), {})
	m.name = "top"
	m.scale = Vector3.ONE * r
	n.add_child(m)
	return n


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 32.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	# açık avuçtan küreye yön: küre avucun üstünde süzülür
	var bb := _kure(v, 0.32)
	var __bbw = O.zb(bb)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	O.sahne().add_child(bb)
	bb.global_position = c.global_position + c.global_basis * Vector3(0, 1.8, 0.6)
	O.surec(bb, 0.6, func(x: float):
		var c_l0: Node3D = __cw.get_ref()
		if pj.live(c_l0):
			var hp: Vector3 = pj.hand_pos(c_l0, true)
			bb.global_position = bb.global_position.lerp(hp + Vector3.UP * 0.32, minf(1.0, 0.35 + x * 2.0))
		var tp := bb.get_node_or_null("top")
		if tp:
			tp.set_instance_shader_parameter("nabiz", 1.0))
	Sfx.play("chakra", c.global_position, 0.5)
	pj.after(0.35, func():
		var bb_l1 = __bbw.get_ref()
		var c_l1: Node3D = __cw.get_ref()
		var tt_l1 = __ttw.get_ref()
		if not pj.live(c_l1) or not is_instance_valid(bb_l1):
			return
		var from = bb_l1.global_position
		bb_l1.queue_free()
		var proj := _kure(v, 0.45)
		var iz := O.mi(v, "iz", kure_mat(), {"kenar": 0.6})
		iz.scale = Vector3(0.42, 0.42, 1.6)
		proj.add_child(iz)
		var pr = pj.shot(c_l1, from, pj.aim_at(c_l1, tt_l1, from), 30.0, proj, pj.inf(c_l1, ID, 0.4, {"knock": 4.0, "kind": "heavy"}), tt_l1, false, 1.4, func(p, _h):
			var c_l2: Node3D = __cw.get_ref()
			_hedefte(pj, c_l2, v, p))
		var son := {"p": from}
		var iz_kutu := [iz]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pr.on_tick = func(q, dt: float) -> void:
			var iz_can = VFX.canli(iz_kutu)
			# kuyruk anlık hızdan (dünya yönü): mermi dönse de iz gerçek gidişin tersine uzar
			var vel: Vector3 = (q.global_position - son["p"]) / maxf(dt, 0.001)
			son["p"] = q.global_position
			if vel.length() > 1.0 and is_instance_valid(iz_can):
				iz_can.global_basis = Basis.looking_at(vel.normalized(), Vector3.UP if absf(vel.normalized().y) < 0.95 else Vector3.RIGHT) * Basis.from_scale(Vector3(0.42, 0.42, clampf(vel.length() / 30.0, 0.3, 1.0) * 1.6))
		Sfx.play("whoosh", from, 0.7, 0.6))


## Hedefte: küre durur, titreyerek şişer ve ince beyaz yarıklar yüzeyi doldurur (0.35 sn) → ışıma + hasar → aynı çekirdek küçülüp döner
static func _hedefte(pj, c: Node3D, v: Dictionary, p: Vector3) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var hold := _kure(v, 0.45)
	var __holdw = O.zb(hold)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	O.sahne().add_child(hold)
	hold.global_position = p
	var tp: MeshInstance3D = hold.get_node("top")
	Sfx.play("chakra", p, 1.6, 0.6)   # artan tiz ses
	var tw := hold.create_tween()
	tw.tween_method(func(x: float):
		var hold_l0 = __holdw.get_ref()
		var u := x / 0.35
		hold_l0.scale = Vector3.ONE * (1.0 + 0.6 * u * u * u)   # eski: üstel hızlanan şişme 1 → 1.6
		tp.set_instance_shader_parameter("yarik", u)
		tp.set_instance_shader_parameter("nabiz", 0.5 + u), 0.0, 0.35, 0.35)
	tw.tween_callback(func():
		var c_l1: Node3D = __cw.get_ref()
		var hold_l1 = __holdw.get_ref()
		_isima(v, p)
		# --- oynanış (eski kayıttan birebir)
		GroundFX.add(Game.jutsu_floor_at(p) + Vector3.UP * 0.1, "cracked", 3.0, 5.0)
		pj.hit(c_l1, p, 7.0, pj.inf(c_l1, ID, 2.2, {"knock": 20.0, "launch": 6.0, "kind": "heavy", "pierce_guard": true, "hitstop": 0.1}))
		pj.shake(0.9)
		Sfx.play("boom", p, 0.7)
		hold_l1.queue_free()
		_donus(pj, c_l1, v, p))


## Ak ışıma: aynı küre gövdesi aklaşıp genişler (r 1.2 → 7), ışık iğneleri saçılır, silinme pulları, halka; yer silinmiş gibi açılır
static func _isima(v: Dictionary, p: Vector3) -> void:
	var uzak := O.kamera_uzak(p)
	var g := _kure(v, 1.0)
	O.sahne().add_child(g)
	g.global_position = p
	var gt: MeshInstance3D = g.get_node("top")
	gt.set_instance_shader_parameter("beyaz", 1.0)
	gt.set_instance_shader_parameter("yarik", 1.0)
	var isin := O.mi(v, "isin", O.alev(ISIN, 1.4), {"dalga": 0.0, "salinim": 0.0, "akis": 0.0, "ton_kay": 0.6})
	O.sahne().add_child(isin)
	isin.global_position = p
	isin.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	var hl := O.mi(v, "halka", O.alev(ISIN, 1.2), {"dalga": 0.0, "salinim": 0.0, "ton_kay": 0.4})
	O.sahne().add_child(hl)
	hl.global_position = Vector3(p.x, maxf(p.y - 0.3, Game.jutsu_floor_at(p).y + 0.15), p.z)
	var l := O.isik(g, 9.0, 20.0, Color(1, 1, 0.92))
	O.surec(g, 0.55, func(x: float):
		var u := clampf(x / 0.55, 0.0, 1.0)
		g.scale = Vector3.ONE * lerpf(1.2, 7.0, 1.0 - pow(1.0 - u, 3.0))
		gt.set_instance_shader_parameter("beyaz", 1.0 - u * 0.6)
		gt.set_instance_shader_parameter("sonum", clampf((u - 0.45) / 0.55, 0.0, 1.0))
		if l:
			l.light_energy = 9.0 * (1.0 - clampf(x / 0.4, 0.0, 1.0)))
	O.surec(isin, 0.35, func(x: float):
		var u := x / 0.35
		isin.scale = Vector3.ONE * 7.0 * (0.3 + 0.9 * (1.0 - pow(1.0 - u, 2.0)))
		isin.set_instance_shader_parameter("sonum", clampf((u - 0.4) / 0.6, 0.0, 1.0)))
	O.surec(hl, 0.6, func(x: float):
		var u := x / 0.6
		hl.scale = Vector3.ONE * 9.0 * (0.2 + 0.8 * (1.0 - pow(1.0 - u, 3.0)))
		hl.set_instance_shader_parameter("sonum", u))
	if uzak < 40.0:
		for i in (18 if uzak < 15.0 else 8):
			var pl := O.mi(v, "pul", O.duz_mat(Color(0.55, 0.55, 0.6)), {})
			O.sahne().add_child(pl)
			var d := Vector3(randf_range(-1, 1), randf_range(-0.2, 1), randf_range(-1, 1)).normalized()
			var p0 := p + d * randf_range(0.5, 2.0)
			pl.global_position = p0
			pl.rotation = Vector3(randf() * TAU, randf() * TAU, randf() * TAU)
			var sp := randf_range(3.0, 7.0)
			var dn := Vector3(randf_range(-6, 6), randf_range(-6, 6), randf_range(-6, 6))
			O.surec(pl, 0.9, func(x: float):
				pl.global_position = p0 + d * sp * x + Vector3.UP * (0.6 * x - 2.0 * x * x)
				pl.rotation += dn / 60.0
				pl.scale = Vector3.ONE * (1.0 - x / 0.9) * 2.0)
	var yer := Game.jutsu_floor_at(p)
	if p.y - yer.y < 3.0:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v.get("t", {}) as Dictionary).get("yarik")
		dc.size = Vector3(9.0, 3.0, 9.0)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = yer + Vector3.UP * 0.5
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(6.0)
		tw.tween_property(dc, "modulate:a", 0.0, 2.0)
		tw.tween_callback(dc.queue_free)
		O.YI.ekle(yer, 4.5, O.YI.YARIK, 8.0)


## Dönüş: ışımanın içinden aynı çekirdek (küçük) 0.25 sn bekler, 0.5 sn'de yay çizerek sahibine döner; ince iz; ikinci darbe yok
static func _donus(pj, c: Node3D, v: Dictionary, p: Vector3) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var back := _kure(v, 0.3)
	O.sahne().add_child(back)
	back.global_position = p
	var iz := O.mi(v, "iz", kure_mat(), {"kenar": 0.5})
	iz.scale = Vector3(0.18, 0.18, 0.9)
	back.add_child(iz)
	iz.visible = false
	var onceki := {"p": p}
	O.surec(back, 0.75, func(x: float):
		var c_l0: Node3D = __cw.get_ref()
		if x < 0.25:
			return
		var u := (x - 0.25) / 0.5
		if is_instance_valid(c_l0) and pj.live(c_l0):
			back.global_position = p.lerp(c_l0.global_position + Vector3.UP * 1.8, u) + Vector3.UP * sin(u * PI) * 1.5
		var vel: Vector3 = back.global_position - onceki["p"]
		onceki["p"] = back.global_position
		if vel.length() > 0.005:
			iz.visible = true
			iz.global_basis = Basis.looking_at(vel.normalized(), Vector3.UP if absf(vel.normalized().y) < 0.95 else Vector3.RIGHT) * Basis.from_scale(Vector3(0.18, 0.18, 0.9)))
	pj.after(0.25, func(): Sfx.play("chakra", p, 0.45, 0.4))   # geri sarım
