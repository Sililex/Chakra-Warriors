class_name YamanakaZihin
## Yamanaka: düşmanı kendi bedenine vurduran iki teknik (2026-12-31, kullanıcı isteği; klanın kanon zihin aktarımı üstüne ÖZGÜN teknikler).
## A Shinran Jishō: chakra sinir telleri hedefin koluna işler, hedef kendini yumruklar; öteki eli bileğini tutup direnir.
## S Shinkai Hōkai: ruh bedenden çıkar, hedefin arkasında dev olarak doğrulur; yer ayna suya döner, dev ne yaparsa hedef kendine yapar,
##   sonunda zihin aynaları kırılır. Bedel (kanon Shintenshin): beden yerde savunmasız, vurulursa teknik kopar; hedefin yarası biraz geri yansır.
## Güçlü irade (boss, kuyruklu canavar, çok güçlü rakip) zihni yarıda dışarı atar. Oyuncu ve yapay zekâ aynı kuralla.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const Z = preload("res://scripts/combat/fx/lib/zincir_lib.gd")
const YM = preload("res://scripts/combat/fx/yamanaka_v2.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const PAL := [Color("3A1F78"), Color("A65CFF"), Color("FBEFFF")]
const SOGUK := [Color("1B2A6B"), Color("5FA8FF"), Color("F2FBFF")]

# hedefin kendine vuruşu: sağ yumruk geriden kendi yüzüne / karnına; sol el bileği yakalar
const KUR_R := {"RightUpperArm": Vector3(-0.80, 0.10, 0.45), "RightLowerArm": Vector3(-0.30, 0.70, 0.62)}
const YUZ_R := {"RightUpperArm": Vector3(-0.35, 0.10, 0.92), "RightLowerArm": Vector3(0.62, 0.68, -0.40)}
const KAR_R := {"RightUpperArm": Vector3(-0.55, -0.70, 0.35), "RightLowerArm": Vector3(0.80, -0.10, 0.10)}
const TUT_L := {"LeftUpperArm": Vector3(0.20, -0.10, 0.96), "LeftLowerArm": Vector3(-0.80, 0.55, 0.10)}
const SAV_L := {"LeftUpperArm": Vector3(0.80, -0.35, 0.10), "LeftLowerArm": Vector3(0.70, 0.30, 0.45)}
const BAS_R := {"RightUpperArm": Vector3(-0.62, 0.20, 0.55), "RightLowerArm": Vector3(0.45, 0.85, -0.15)}   # iki el başı kavrar
const BAS_L := {"LeftUpperArm": Vector3(0.62, 0.20, 0.55), "LeftLowerArm": Vector3(-0.45, 0.85, -0.15)}
const UZAT_R := {"RightUpperArm": Vector3(-0.30, -0.05, 0.95), "RightLowerArm": Vector3(-0.10, 0.15, 0.98)}
const UZAT_L := {"LeftUpperArm": Vector3(0.30, -0.05, 0.95), "LeftLowerArm": Vector3(0.10, 0.15, 0.98)}
const KUC_R := {"RightUpperArm": Vector3(-0.92, 0.10, 0.35), "RightLowerArm": Vector3(-0.35, 0.20, 0.90)}   # dev: kollar iki yandan kapanır
const KUC_L := {"LeftUpperArm": Vector3(0.92, 0.10, 0.35), "LeftLowerArm": Vector3(0.35, 0.20, 0.90)}
const KAP_R := {"RightUpperArm": Vector3(-0.30, 0.00, 0.95), "RightLowerArm": Vector3(0.55, 0.05, 0.80)}
const KAP_L := {"LeftUpperArm": Vector3(0.30, 0.00, 0.95), "LeftLowerArm": Vector3(-0.55, 0.05, 0.80)}

const GURULTU := """
float h2(vec2 p) { uvec2 q = uvec2(ivec2(floor(p)) + 32768); uint n = q.x * 1597334677u ^ q.y * 3812015801u; n = (n ^ (n >> 15u)) * 2246822519u; n ^= n >> 13u; return float(n >> 8u) / 16777215.0; }
float n2(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
"""

## zihin denizi: koyu ayna su, merkezden yayılan halkalar, sinir ağı (yaklaştıkça yanan sinapslar), kırılınca çatlak
const DENIZ_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
instance uniform float ac = 0.0;
instance uniform float vur = 0.0;
instance uniform float kir = 0.0;
instance uniform float fade = 1.0;
""" + GURULTU + """
void fragment() {
	float r = UV.y; float a = UV.x * 6.28318; vec2 p = vec2(cos(a), sin(a)) * r * 9.0;
	float t = TIME;
	vec2 q = p + 0.35 * vec2(n2(p * 0.8 + t * 0.25), n2(p * 0.8 + 7.3 - t * 0.2));
	// sinir ağı: Voronoi kenarları
	float d1 = 9.0, d2 = 9.0; vec2 ic = floor(q * 0.9);
	for (int i = -1; i <= 1; i++) for (int k = -1; k <= 1; k++) {
		vec2 g = ic + vec2(float(i), float(k)); vec2 c = g + 0.15 + 0.7 * vec2(h2(g), h2(g + 31.0));
		float d = length(q * 0.9 - c); if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) { d2 = d; } }
	float ag = d2 - d1; float tel = exp(-ag * 26.0); float hale = exp(-ag * 6.0);
	float akis = 0.35 + 0.65 * smoothstep(0.45, 0.8, n2(q * 0.7 - vec2(t * 0.9, t * 0.4)));
	float hal = pow(0.5 + 0.5 * sin(r * 34.0 - t * 5.0), 10.0) * (1.0 - r);
	float dal = exp(-abs(r - vur * 1.1) * 26.0) * step(0.001, vur) * (1.0 - vur);
	vec3 su = mix(vec3(0.020, 0.012, 0.060), vec3(0.070, 0.035, 0.170), n2(q * 0.6 + t * 0.1));
	vec3 c = su + vec3(0.42, 0.16, 0.95) * (hale * 0.35 + hal * 0.35) * akis + vec3(0.92, 0.80, 1.0) * tel * akis * 0.9 + vec3(0.85, 0.75, 1.0) * dal * 1.6;
	float ck = exp(-abs(fract(UV.x * 11.0 + 0.35 * n2(vec2(r * 9.0, floor(UV.x * 11.0)))) - 0.5) * 60.0 * (0.4 + r)) * smoothstep(r - 0.05, r + 0.05, kir * 1.2);
	c = mix(c, vec3(1.0, 0.95, 1.0) * 1.7, clamp(ck, 0.0, 1.0));
	float kn = ac * (0.90 + 0.10 * n2(vec2(a * 2.5, t * 0.6)));
	ALBEDO = c + vec3(0.75, 0.45, 1.0) * smoothstep(0.10, 0.0, abs(r - kn)) * 0.9 * step(0.02, ac);
	ALPHA = clamp((1.0 - smoothstep(kn - 0.14, kn, r)) * 0.94 * fade, 0.0, 1.0);
}
"""

## ruh: kişinin kendi renkleri üstüne mor ışık; kenarı parlak, bel altı sise karışır
const RUH_SH := """
shader_type spatial;
render_mode unshaded, blend_mix, cull_back, shadows_disabled, depth_draw_never;
instance uniform float a_ = 0.0;
instance uniform float taban = 0.0;
instance uniform float boy = 9.0;
varying vec3 w;
""" + GURULTU + """
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float f = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float y = (w.y - taban) / boy;
	float ak = n2(vec2(w.x + w.z, w.y * 0.6 - TIME * 2.2) * 1.3);
	vec3 c = mix(vec3(0.30, 0.13, 0.72), vec3(0.72, 0.45, 1.0), smoothstep(0.15, 0.6, f + 0.25 * ak));
	c = mix(c, vec3(1.0, 0.95, 1.0), smoothstep(0.62, 0.95, f));
	ALBEDO = c * (0.85 + 0.5 * smoothstep(0.5, 1.0, f));
	ALPHA = a_ * clamp(0.46 + 0.54 * smoothstep(0.30, 0.80, f) + 0.14 * ak, 0.0, 1.0);
}
"""

## ayna parçası: içinde dönen soluk ışık, kırık kenar parlar
const AYNA_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
instance uniform float a_ = 0.0;
instance uniform float parla = 0.0;
instance uniform float tohum = 0.0;
""" + GURULTU + """
void fragment() {
	vec2 u = UV; float k = COLOR.r;
	float ak = n2(u * vec2(2.5, 4.0) + vec2(tohum, TIME * 0.35)); float cz = smoothstep(0.90, 1.0, sin((u.x + u.y * 0.7) * 7.0 + tohum * 5.0 + TIME * 0.5));
	vec3 c = mix(vec3(0.10, 0.06, 0.26), vec3(0.42, 0.34, 0.85), ak) + vec3(0.75, 0.70, 1.0) * cz * 0.35;
	c = mix(c, vec3(1.0, 0.96, 1.0) * 1.4, smoothstep(0.86, 1.0, k)); c += vec3(0.9, 0.6, 1.0) * parla;
	ALBEDO = c; ALPHA = a_ * mix(0.55, 0.95, smoothstep(0.7, 1.0, k));
}
"""


class Ruh extends Node3D:   # dev ruh: kullananın kendi modeli (kemikli, canlı)
	var model
	var height := 1.8
	var radius := 0.4
	var yon := Vector3.FORWARD
	func face_dir() -> Vector3:
		return yon
	func is_dead() -> bool:
		return false


static func _mal(ad: String, kod: String) -> ShaderMaterial:
	return I.cached("ymz_" + ad, func():
		var s := Shader.new()
		s.code = Game.sh(kod)
		var m := ShaderMaterial.new()
		m.shader = s
		return m)


static func _irade(c: Node3D, t: Node3D) -> bool:   # zihni dışarı atabilecek kadar güçlü mü
	if t is Boss or t.is_in_group("tailed_beasts"):
		return true
	var a := _guc(c)
	return _guc(t) > a * 1.6 + 25.0


static func _guc(x: Node3D) -> float:
	return float(Game.profile.get("level", 1)) if x == Game.player else (float(x.get("level")) if x.get("level") != null else 1.0)


## Hedefin kendi kuvvetiyle vuruşu: güçlü olan kendine daha sert vurur
static func _oz(c: Node3D, t: Node3D) -> float:
	return clampf(_guc(t) / maxf(10.0, _guc(c)), 0.75, 1.5)


static func _vur(pj, c: Node3D, t: Node3D, id: String, k: float, agir: bool, pal := PAL) -> float:
	var once: float = float(t.get("hp"))
	t.take_hit(pj.inf(c, id, k * _oz(c, t), {"knock": 0.0, "kind": "light", "hitstop": 0.10 if agir else 0.05, "unblockable": true}))
	var bs: float = pj.body_scale(t)
	var p: Vector3 = I.kemik(t, "Head" if not agir else "UpperChest", 0.6) + (t.face_dir() if t.has_method("face_dir") else Vector3.BACK) * 0.16 * bs
	_carpma(pj, p, (1.5 if agir else 0.9) * bs, pal)
	Sfx.play("hit_heavy" if agir else "punch", p, 0.85, 1.0)
	pj.shake(0.45 if agir else 0.2)
	return maxf(0.0, once - float(t.get("hp")))


## kendine vuruşun çarpması: başın / göğsün üstünden sıçrayan kırık yüz çizgileri ve sinir kıvılcımları
static func _carpma(pj, p: Vector3, s: float, pal := PAL) -> void:
	var kd: Vector3 = I.kam(pj, p)
	var yan := kd.cross(UP).normalized()
	YM.cizgiler(pj, YM._yay(), 7, 0.34, func(i: int, el: float) -> Array:
		var u := el / 0.34
		var a := i * TAU / 7.0 + 0.4
		var d := (yan * cos(a) + UP * sin(a)).normalized()
		var g := 1.0 - pow(1.0 - u, 3.0)
		return [Transform3D((Basis(d, kd, d.cross(kd)).orthonormalized() * Basis(Vector3.RIGHT, i * 0.7)).scaled(Vector3.ONE * s * (0.10 + 0.34 * g)), p + d * s * (0.12 + 0.55 * g)), 1.0 - 0.5 * u, 1.0 - u * u], pal)
	I.sac(pj, I.kiymik_mesh(), pal, p, int(14 * s), 5.5 * s, 0.45, 0.13 * s, {"uzun": 2.4, "r": 0.05})
	var l := OmniLight3D.new()
	l.light_color = pal[1]
	l.light_energy = 3.5 * s
	l.omni_range = 5.0 * s
	pj.scene_add(l, p)
	var tw := l.create_tween()
	tw.tween_property(l, "light_energy", 0.0, 0.28)
	tw.tween_callback(l.queue_free)


## sinir teli: a -> b arası titreyen, dallanan ışık; ucu kolun çevresine dolanır
static func _sinir(pj, a: Callable, b0: Callable, b1: Callable, sure: float, k: int, pal := PAL, en := 0.035) -> void:
	I.serit(pj, sure, en, pal, func(w: float) -> Array:
		var el := w * sure
		var u := smoothstep(0.0, 0.32, el) * (1.0 - smoothstep(sure - 0.25, sure, el))
		if u < 0.02:
			return []
		var A: Vector3 = a.call()
		var B: Vector3 = b0.call()
		var C: Vector3 = b1.call()
		var yan := (B - A).cross(UP).normalized()
		var o := []
		for i in 22:
			var s := i / 21.0
			if s > u:
				break
			if s < 0.72:
				var q := s / 0.72
				var kv := sin(q * PI)
				o.append(A.lerp(B, q) + (yan * sin(q * 7.0 + k * 2.1 + el * 5.0) * 0.16 + UP * (0.35 * cos(k * 1.7) + 0.06 * sin(q * 15.0 - el * 11.0 + k))) * kv)
			else:   # kola dolanan uç
				var q := (s - 0.72) / 0.28
				var ek := (C - B)
				var dy := ek.normalized() if ek.length() > 0.01 else UP
				var n1 := dy.cross(Vector3.RIGHT if absf(dy.x) < 0.9 else UP).normalized()
				var ac := q * TAU * 1.6 + k * TAU / 5.0 + el * 2.0
				o.append(B + ek * q + (n1 * cos(ac) + dy.cross(n1) * sin(ac)) * 0.10)
		return o if o.size() > 1 else [], {"incel": 0.35})


# ------------------------------------------------------------------ A  Shinran Jishō
static func shinran_jisho(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Shinran Jishō: bir düşmanı hedefle", Color(0.8, 0.7, 1))
		return
	pj.busy(c, 2.3)
	pj._face(c, tt)
	J.poz(pj, c, 2.35, 0.3, [J.K(0.0, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.14, 0.30, 0, 6, YM.PEN_R, YM.PEN_L, LG.STEPIN), J.K(0.34, 0.36, 0, 10, UZAT_R, UZAT_L, LG.STEPIN),
		J.K(0.88, 0.34, 8, 8, KUR_R, UZAT_L, LG.STEPIN), J.K(0.98, 0.38, -10, 14, YUZ_R, UZAT_L, LG.STEPIN), J.K(1.32, 0.34, 8, 8, KUR_R, UZAT_L, LG.STEPIN), J.K(1.42, 0.38, -10, 14, YUZ_R, UZAT_L, LG.STEPIN),
		J.K(1.86, 0.40, 14, 4, KUR_R, UZAT_L, LG.LOW), J.K(1.98, 0.50, -14, 20, KAR_R, UZAT_L, LG.LOW), J.K(2.35, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	YM._nefes(tt.global_position)
	var guclu := _irade(c, tt)
	var er: Callable = J.kon(pj, c, "RightHand", 2.4)
	var el: Callable = J.kon(pj, c, "LeftHand", 2.4)
	var ta: Callable = J.kon(pj, tt, "RightUpperArm", 2.4)
	var tb: Callable = J.kon(pj, tt, "RightHand", 2.4)
	var son := 1.15 if guclu else 2.2
	for k in 5:
		var kk := k
		_sinir(pj, func() -> Vector3: return ((er if kk % 2 == 0 else el).call() as Transform3D).origin, func() -> Vector3: return (tb.call() as Transform3D).origin, func() -> Vector3: return (ta.call() as Transform3D).origin, son, kk, PAL, 0.15 if kk == 0 else 0.085)
	var kc := [c]
	var kt := [tt]
	pj.after(0.32, func():
		var y = VFX.canli(kc)
		var x = VFX.canli(kt)
		if y == null or x == null or not pj.live(x):
			return
		pj.st(x, "stun", son - 0.32)
		Combat.popup_text(x.global_position + UP * 2.6 * pj.body_scale(x), "Kolu kendine döndü!", Color(0.8, 0.6, 1))
		YM._bakis(x, 0.8)
		J.poz(pj, x, 1.95, 0.3, [J.K(0.0, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.24, 0.30, 14, -8, KUR_R, TUT_L, LG.LOW), J.K(0.54, 0.32, 18, -10, KUR_R, TUT_L, LG.LOW), J.K(0.64, 0.42, -14, -22, YUZ_R, TUT_L, LG.LOW),
			J.K(0.98, 0.34, 18, -4, KUR_R, TUT_L, LG.LOW), J.K(1.08, 0.46, -18, -26, YUZ_R, SAV_L, LG.LOW), J.K(1.52, 0.30, 20, -6, KUR_R, SAV_L, LG.LOW), J.K(1.62, 0.80, -8, 38, KAR_R, SAV_L, LG.LOW), J.K(1.95, 0.55, 0, 24, KAR_R, J.G_L, LG.LOW)]))
	for q in [[0.96, 0.42, false], [1.40, 0.55, false], [1.94, 1.25, true]]:
		if guclu and q[0] > 1.0:
			break
		pj.after(q[0], func():
			var y = VFX.canli(kc)
			var x = VFX.canli(kt)
			if y != null and x != null and pj.live(y) and pj.live(x):
				_vur(pj, y, x, "shinran_jisho", q[1], q[2])
				if q[2]:
					pj.st(x, "slow", 2.0)
					J.catlak(pj, pj.gp(x.global_position), 1.5, 2.0, 0.0))
	if guclu:
		pj.after(1.15, func():
			var y = VFX.canli(kc)
			var x = VFX.canli(kt)
			if x != null:
				Combat.popup_text(x.global_position + UP * 2.8 * pj.body_scale(x), "İradesi telleri kopardı!", Color(1, 0.8, 0.5))
				_carpma(pj, I.kemik(x, "RightHand", 0.6), 1.0, SOGUK)
			if y != null:
				pj.st(y, "stun", 0.7))


# ------------------------------------------------------------------ S  Shinkai Hōkai
static func _ayna_mesh(k: int) -> Mesh:   # kırık cam parçası: ortası koyu, kenarı işaretli
	return I.cached("ymz_ayna%d" % k, func():
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var r := RandomNumberGenerator.new()
		r.seed = 91 + k * 17
		var P := []
		for i in 7:
			var a := i * TAU / 7.0 + r.randf_range(-0.25, 0.25)
			P.append(Vector3(cos(a) * r.randf_range(0.42, 0.72), sin(a) * r.randf_range(0.95, 1.45), 0))
		for i in 7:
			var a: Vector3 = P[i]
			var b: Vector3 = P[(i + 1) % 7]
			for q in [[Vector3.ZERO, 0.0], [a, 1.0], [b, 1.0]]:
				st.set_color(Color(q[1], 0, 0))
				st.set_uv(Vector2(q[0].x, q[0].y))
				st.add_vertex(q[0])
		return st.commit())


static func _dev_ruh(pj, c: Node3D, p: Vector3, f: Vector3, s: float) -> Node3D:
	var r := Ruh.new()
	r.yon = f
	r.height = 1.8 * s
	pj.get_tree().current_scene.add_child(r)
	r.global_position = p
	r.global_basis = Basis.looking_at(f, UP).scaled(Vector3.ONE * s)
	var m := CharacterModel.new()
	r.add_child(m)
	m.setup((c.model.look as Dictionary).duplicate(true))
	r.model = m
	m.play("idle", 0.0)
	var mt := _mal("ruh", RUH_SH)
	for x in m.find_children("*", "MeshInstance3D", true, false):
		(x as MeshInstance3D).material_overlay = mt
		(x as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return r


static func _ruh_gor(r: Node3D, a: float, taban: float, boy: float) -> void:   # a 0..1 görünürlük
	for x in r.find_children("*", "MeshInstance3D", true, false):
		var g := x as MeshInstance3D
		g.transparency = 0.0 if a > 0.98 else 1.0 - a   # tam görünürken saydamlık yok: saç telleri ve eller saydam geçişte kayboluyordu
		g.set_instance_shader_parameter("a_", 0.86)
		g.set_instance_shader_parameter("taban", taban)
		g.set_instance_shader_parameter("boy", boy)


static func shinkai_hokai(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 24.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Shinkai Hōkai: zihnine gireceğin bir düşman hedefle", Color(0.8, 0.7, 1))
		return
	var guclu := _irade(c, tt)
	var SON := 3.05 if guclu else 5.1
	pj.busy(c, SON + 0.35)
	var d: Vector3 = pj._face(c, tt)
	var ds: float = YM._sure(c, tt)
	J.poz(pj, c, 1.0, 0.3, [J.K(0.0, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.14, 0.26, 0, 2, YM.PEN_R, YM.PEN_L, LG.STEPIN), J.K(0.46, 0.28, 0, 4, YM.PEN_R, YM.PEN_L, LG.STEPIN),
		J.K(0.62, 0.60, -8, 20, YM.DUS_R, YM.PEN_L, LG.STEPIN), J.K(1.0, 1.05, 0, 31, YM.DUS_R, YM.DUS_L, LG.LOW)])
	YM._nefes(c.global_position)
	YM.odak(pj, YM._bas(pj, tt, 1.0), 0.20, 0.45 + ds, 0.30)
	YM.aktar(pj, YM._bas(pj, c, 1.8), 0.40, tt, ds, Callable(), 4)
	var kc := [c]
	var kt := [tt]
	var bs: float = clampf(pj.body_scale(tt), 1.0, 3.0)
	var S := {"bit": false, "hp": float(c.get("hp")), "yara": 0.0}
	var cen: Vector3 = pj.gp(tt.global_position)
	var R := 9.0 * sqrt(bs)
	var T0 := 0.40 + ds
	# yüzü kullanana dönük hedefin ARKASINDA yükselir; hedefe tepeden bakar
	var olc := 7.4 * bs
	var yer := cen + d * 5.4 * bs
	var ruh := _dev_ruh(pj, c, yer - UP * olc * 1.9, -d, olc)
	_ruh_gor(ruh, 0.0, cen.y, 1.8 * olc)
	var kr := [ruh]
	var deniz = I.mi(LazyFx.g("HyugaV2").yer_mesh(pj, cen, R, 0.0, 0.07), _mal("deniz", DENIZ_SH))
	I.koy(pj, deniz, cen)
	var kd := [deniz]
	I.git(deniz, "ac", 0.0, 1.0, 0.7, T0)
	var AY := []
	for k in 8:
		var a := atan2(d.z, d.x) + (-1.0 if k < 4 else 1.0) * (0.62 + (k % 4) * 0.52)   # iki yanda: devin önü açık
		var m = I.mi(_ayna_mesh(k % 4), _mal("ayna", AYNA_SH))
		var o := Vector3(cos(a), 0, sin(a))
		var p: Vector3 = cen + o * (5.0 + 0.9 * sin(k * 2.3)) * sqrt(bs)
		I.koy(pj, m, p)
		m.set_instance_shader_parameter("tohum", k * 1.7)
		m.global_basis = Basis.looking_at(o, UP) * Basis(Vector3.BACK, sin(k * 5.1) * 0.30) * Basis(Vector3.RIGHT, 0.12)
		AY.append([m, p, o, k])
	var kopyalar := []
	var kir := func(patla: bool):   # zihin dünyası biter
		if S["bit"]:
			return
		S["bit"] = true
		for q in AY:
			if is_instance_valid(q[0]):
				if patla:
					I.sac(pj, I.kiymik_mesh(), PAL, (q[0] as Node3D).global_position, 14, 6.0, 0.9, 0.26, {"dus": 6.0, "r": 0.7})
				q[0].queue_free()
		for n in kopyalar:
			if is_instance_valid(n):
				n.queue_free()
		var dz = VFX.canli(kd)
		if dz != null:
			I.git(dz, "kir", 0.0, 1.0, 0.16)
			I.git(dz, "fade", 1.0, 0.0, 0.8, 0.25)
			I.sil(dz, 1.1)
		var g = VFX.canli(kr)
		if g != null:
			var tw: Tween = g.create_tween()
			tw.tween_method(func(u: float):
				var h = VFX.canli(kr)
				if h != null:
					_ruh_gor(h, 1.0 - u, cen.y, 1.8 * olc)
					h.global_position = yer + UP * (u * 1.2 - 0.60 * olc), 0.0, 1.0, 0.55)
			tw.tween_callback(g.queue_free)
		var y = VFX.canli(kc)
		var x = VFX.canli(kt)
		if y != null and x != null:   # ruh bedene döner
			YM.aktar(pj, YM._bas(pj, x, 1.6), 0.05, y, 0.35)
		pj.after(0.40, func():
			var z = VFX.canli(kc)
			if z != null and pj.live(z):
				if z.get("model"):
					z.model.play("idle", 0.25)
				if z is Player:
					z.input_locked = minf(z.input_locked, 0.05)
				if float(S["yara"]) > 0.0:   # kanon: ele geçirilen bedenin yarası sahibine yansır
					z.hp = maxf(1.0, z.hp - minf(float(S["yara"]) * 0.12, z.max_hp * 0.15))
					Combat.popup_text(z.global_position + UP * 2.3, "Yara yansıdı", Color(0.8, 0.6, 1)))
	var ge := [0.0]
	var tw := deniz.create_tween()
	tw.tween_method(func(el: float):
		var g = VFX.canli(kr)
		if g == null or S["bit"]:
			return
		var u := smoothstep(T0 + 0.1, T0 + 1.0, el)
		g.global_position = yer - UP * olc * 1.9 * (1.0 - u) * (1.0 - u) + UP * (sin(el * 1.7) * 0.10 - 0.60 * olc)   # belden yukarısı sudan çıkar
		if el - float(ge[0]) > 0.03 and u < 1.0:
			ge[0] = el
			_ruh_gor(g, 1.0, cen.y, 1.8 * olc)
		for q in AY:
			if is_instance_valid(q[0]):
				var k: int = q[3]
				var v := smoothstep(T0 + 0.25 + k * 0.05, T0 + 0.75 + k * 0.05, el)
				(q[0] as Node3D).global_position = q[1] + UP * (lerpf(-1.6, 1.55, v) + 0.10 * sin(el * 1.4 + k))
				q[0].set_instance_shader_parameter("a_", v), 0.0, SON + 0.4, SON + 0.4)
	# beden yerde savunmasız
	pj.after(0.85, func():
		var y = VFX.canli(kc)
		if y != null and pj.live(y) and not S["bit"]:
			if y.get("model"):
				y.model.play("sit", 0.2)
			S["hp"] = float(y.get("hp"))
			if y is Player:
				y.input_locked = maxf(y.input_locked, SON - 0.6)
			else:
				pj.st(y, "stun", SON - 0.7))
	pj.after(T0, func():
		var x = VFX.canli(kt)
		if x == null or not pj.live(x) or S["bit"]:
			return
		pj.st(x, "stun", SON - T0 + 0.2)
		if x == Game.player:
			I.kenar(pj, Color(0.45, 0.2, 0.9), SON - T0, 0.8)
		Combat.popup_text(x.global_position + UP * 2.7 * bs, "Zihni çöküyor!", Color(0.85, 0.65, 1))
		Sfx.play("genjutsu", x.global_position, 0.6, 1.0)
		YM._titre(pj, x, 0.8)
		var B := T0   # hedefin duruşu devin vuruşlarıyla aynı anda
		J.poz(pj, x, SON - B, 0.3, [J.K(0.0, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.5, 0.45, 0, 22, BAS_R, BAS_L, LG.LOW), J.K(2.00 - B, 0.30, 16, -8, KUR_R, SAV_L, LG.LOW), J.K(2.10 - B, 0.44, -14, -24, YUZ_R, SAV_L, LG.LOW),
			J.K(2.62 - B, 0.30, 18, -4, KUR_R, SAV_L, LG.LOW), J.K(2.72 - B, 0.70, -8, 34, KAR_R, SAV_L, LG.LOW), J.K(3.24 - B, 0.30, 20, -8, KUR_R, SAV_L, LG.LOW), J.K(3.34 - B, 0.50, -20, -30, YUZ_R, SAV_L, LG.LOW),
			J.K(3.9 - B, 0.60, 0, 28, BAS_R, BAS_L, LG.LOW), J.K(4.6 - B, 0.85, 0, 36, BAS_R, BAS_L, LG.LOW), J.K(SON - B, 0.95, 0, 40, BAS_R, BAS_L, LG.LOW)] if not guclu else [J.K(0.0, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.5, 0.45, 0, 22, BAS_R, BAS_L, LG.LOW),
			J.K(2.00 - B, 0.30, 16, -8, KUR_R, SAV_L, LG.LOW), J.K(2.10 - B, 0.44, -14, -24, YUZ_R, SAV_L, LG.LOW), J.K(2.75 - B, 0.4, 0, 10, BAS_R, BAS_L, LG.LOW), J.K(SON - B, 0.2, 0, -14, SAV_R(), SAV_L, LG.FIGHT)]))
	pj.after(0.05, func():   # dev: yükselir, üç kez vurur, sonra elleriyle zihni ezer
		var g = VFX.canli(kr)
		if g != null:
			J.poz(pj, g, SON, 0.3, [J.K(0.0, 0.0, 0, 6, KUC_R, KUC_L, LG.FIGHT), J.K(1.5, 0.0, 0, 12, KUC_R, KUC_L, LG.FIGHT), J.K(1.98, 0.0, 16, 4, KUR_R, KUC_L, LG.FIGHT), J.K(2.10, 0.0, -14, 26, YUZ_R, KUC_L, LG.FIGHT),
				J.K(2.60, 0.0, 18, 6, KUR_R, KUC_L, LG.FIGHT), J.K(2.72, 0.0, -10, 30, KAR_R, KUC_L, LG.FIGHT), J.K(3.22, 0.0, 20, 4, KUR_R, KUC_L, LG.FIGHT), J.K(3.34, 0.0, -20, 28, YUZ_R, KUC_L, LG.FIGHT),
				J.K(4.0, 0.0, 0, 8, KUC_R, KUC_L, LG.FIGHT), J.K(4.42, 0.0, 0, 14, KUC_R, KUC_L, LG.FIGHT), J.K(4.62, 0.0, 0, 34, KAP_R, KAP_L, LG.FIGHT), J.K(SON, 0.0, 0, 34, KAP_R, KAP_L, LG.FIGHT)]))
	for q in [[2.06, 0.55, false], [2.68, 0.70, true], [3.30, 0.70, false]]:
		if guclu and q[0] > 2.5:
			break
		pj.after(q[0], func():
			var y = VFX.canli(kc)
			var x = VFX.canli(kt)
			if S["bit"] or y == null or x == null or not pj.live(y) or not pj.live(x):
				return
			S["yara"] += _vur(pj, y, x, "shinkai_hokai", q[1], q[2])
			if VFX.canli(kd) != null:
				I.git(kd[0], "vur", 0.02, 1.0, 0.55)
			# o anki hâli aynalarda donar
			if kopyalar.size() < 6 and I.kam(pj, cen).length() > 0.0:
				var ana = I.kopya(pj, x, PAL, {})
				kopyalar.append(ana)
				var a0: Array = AY[(kopyalar.size() * 3) % 8]
				if is_instance_valid(a0[0]):
					ana.global_transform = Transform3D(Basis.looking_at(-(a0[2] as Vector3), UP).scaled(Vector3.ONE * 0.95), (a0[1] as Vector3) + UP * 0.25)
					I.git(a0[0], "parla", 1.0, 0.0, 0.5))
	pj.every(SON - 0.9, 0.05, func(i, _k):   # kopma: beden vurulur / iki taraftan biri düşer
		if i < 18 or S["bit"]:
			return
		var y = VFX.canli(kc)
		var x = VFX.canli(kt)
		if y == null or not pj.live(y) or x == null or not pj.live(x):
			kir.call(true)
		elif float(y.get("hp")) < float(S["hp"]) - 0.5:
			kir.call(true)
			(x.get("statuses") as Dictionary).erase("stun")
			pj.st(y, "stun", 0.8)
			Combat.popup_text(y.global_position + UP * 2.4, "Bedenin vuruldu, ruhun geri çekildi!", Color(1, 0.75, 0.6)))
	pj.after(SON - 0.45 if not guclu else SON - 0.2, func():
		var y = VFX.canli(kc)
		var x = VFX.canli(kt)
		if S["bit"]:
			return
		if y == null or x == null or not pj.live(y) or not pj.live(x):
			kir.call(true)
			return
		if guclu:
			Combat.popup_text(x.global_position + UP * 2.8 * bs, "İradesi seni zihninden attı!", Color(1, 0.8, 0.5))
			kir.call(true)
			pj.st(y, "stun", 1.8)
			return
		if VFX.canli(kd) != null:
			I.git(kd[0], "vur", 0.02, 1.0, 0.45)
		S["yara"] += _vur(pj, y, x, "shinkai_hokai", 2.9, true)
		pj.st(x, "stun", 1.2)
		pj.st(x, "slow", 4.0)
		_carpma(pj, I.kemik(x, "Head", 0.7), 3.0 * bs)
		J.catlak(pj, cen, 4.0 * sqrt(bs), 4.0, 0.0)
		Sfx.play("clink", cen, 0.5, 1.2)
		Sfx.play("boom", cen, 1.2, 0.7)
		pj.shake(0.9)
		kir.call(true))


static func SAV_R() -> Dictionary:
	return {"RightUpperArm": Vector3(-0.80, -0.35, 0.10), "RightLowerArm": Vector3(-0.70, 0.30, 0.45)}
