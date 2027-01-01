class_name TsuchigumoV2
## Tsuchigumo klanı (klan 310-318): ipek, toprak ve doğa enerjisi. Gerilen lif düzleşir, gevşek bölüm sarkar; yük düğümden düğüme geçer.
## Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const A = preload("res://scripts/combat/fx/lib/ag_lib.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const PAL := A.PAL
const DOGA := [Color("8A5A2C"), Color("E0A95A"), Color("FFF1CC")]
const DIZ_R := {   # sağ diz yukarı
	"LeftUpperLeg": Vector3(0.12, -0.97, 0.10), "LeftLowerLeg": Vector3(0.03, -0.96, -0.26), "LeftFoot": Vector3(0.05, -0.6, 0.80),
	"RightUpperLeg": Vector3(-0.12, 0.22, 0.97), "RightLowerLeg": Vector3(-0.02, -0.80, -0.60), "RightFoot": Vector3(-0.02, -0.92, 0.10)}
const DIZ_L := {
	"RightUpperLeg": Vector3(-0.12, -0.97, 0.10), "RightLowerLeg": Vector3(-0.03, -0.96, -0.26), "RightFoot": Vector3(-0.05, -0.6, 0.80),
	"LeftUpperLeg": Vector3(0.12, 0.22, 0.97), "LeftLowerLeg": Vector3(0.02, -0.80, -0.60), "LeftFoot": Vector3(0.02, -0.92, 0.10)}
const TOPUK := {   # iki topuk aşağı, dizler hafif kırık
	"LeftUpperLeg": Vector3(0.10, -0.90, 0.42), "LeftLowerLeg": Vector3(0.04, -0.98, 0.18), "LeftFoot": Vector3(0.04, -0.10, 0.99),
	"RightUpperLeg": Vector3(-0.10, -0.90, 0.42), "RightLowerLeg": Vector3(-0.04, -0.98, 0.18), "RightFoot": Vector3(-0.04, -0.10, 0.99)}
const E_R := {"RightUpperArm": Vector3(-0.12, 0.16, 0.98), "RightLowerArm": Vector3(0.82, 0.10, -0.55)}   # dirsek önde
const E_L := {"LeftUpperArm": Vector3(0.12, 0.16, 0.98), "LeftLowerArm": Vector3(-0.82, 0.10, -0.55)}
const YERE_R := {"RightUpperArm": Vector3(-0.38, -0.72, 0.58), "RightLowerArm": Vector3(0.05, -0.95, 0.30)}   # avuç yerde
const YERE_L := {"LeftUpperArm": Vector3(0.38, -0.72, 0.58), "LeftLowerArm": Vector3(-0.05, -0.95, 0.30)}
const YUK_R := {"RightUpperArm": Vector3(-0.12, 0.90, 0.42), "RightLowerArm": Vector3(0.02, 0.99, 0.14)}   # kol yukarı
const YUK_L := {"LeftUpperArm": Vector3(0.12, 0.90, 0.42), "LeftLowerArm": Vector3(-0.02, 0.99, 0.14)}

const MUHUR_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color;
uniform vec3 c1 : source_color;
uniform vec3 c2 : source_color;
instance uniform float yuk = 0.0;
instance uniform float ac = 0.0;
instance uniform float fade = 1.0;
instance uniform float kir = 0.0;
float h1(float x) { uint krm_h = floatBitsToUint(x) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float r = UV.y;
	float a = UV.x * 6.28318;
	float w = fwidth(r) + 0.001;
	float iz = 0.0;
	float is = 0.0;
	for (int i = 0; i < 3; i++) {      // üç kesintili halka
		float fi = float(i);
		float R = 0.44 + 0.24 * fi;
		float bol = 5.0 + 2.0 * fi;
		float ya = fract(UV.x * bol + fi * 0.37);
		float dolu = hd_sm(0.02, 0.05, ya) * smoothstep(0.80 - 0.05 * fi, 0.76 - 0.05 * fi, ya);
		float kal = 0.008 + 0.008 * sin(ya * 3.14159);
		float c = smoothstep(kal + w, kal - w, abs(r - R)) * dolu * smoothstep(fi * 0.22, fi * 0.22 + 0.12, ac);
		iz = max(iz, c);
		float no = (floor(UV.x * bol + fi * 0.37) + 0.5) / bol;     // yük düğümden düğüme
		is = max(is, c * hd_sm(0.0, 0.05, yuk * 3.0 - fi - fract(no) * 0.98));
		vec2 q = vec2((ya - 0.90) / bol * 6.28318 * R, r - R);
		float d = smoothstep(0.024 + w, 0.024 - w, length(q)) * smoothstep(fi * 0.22, fi * 0.22 + 0.12, ac);
		iz = max(iz, d);
		is = max(is, d * hd_sm(0.0, 0.03, yuk * 3.0 - fi - fract(no) * 0.98));
	}
	float bk = abs(fract(UV.x * 8.0) - 0.5) / 8.0 * 6.28318;     // merkez: sekiz kırık bacaklı düğüm
	float dirs = r < 0.20 ? bk * r : abs(bk - (r - 0.20) * 1.1) * r;
	float m = smoothstep(0.0075 + w, 0.0075 - w, dirs) * hd_sm(0.35, 0.32, r) * ke_ad(0.07, r) * smoothstep(0.0, 0.2, ac);
	m = max(m, smoothstep(0.058 + w, 0.058 - w, r));
	iz = max(iz, m);
	is = max(is, m * hd_sm(0.0, 0.1, yuk));
	float n = h1(floor(UV.x * 90.0) + floor(r * 24.0) * 7.0);
	iz *= ke_ad(kir * 1.05, n);
	vec3 col = mix(c0, mix(c1, c2, smoothstep(0.75, 1.0, is) * 0.55 * hd_sm(0.12, 0.0, abs(r - yuk * 0.95)) + 0.12), is);
	ALBEDO = col;
	ALPHA = iz * fade * mix(0.80, 0.96, is);
}
"""


static func _el(pj, c: Node3D, sag := true) -> Callable:
	var kc := [c]
	var son := [pj.hand_pos(c, sag)]
	return func() -> Vector3:
		var x = VFX.canli(kc)
		if x != null:
			son[0] = pj.hand_pos(x, sag)
		return son[0]


static func _ses(p: Vector3, g := 1.0) -> void:   # gergin tel + derin rezonans
	Sfx.play("clink", p, 0.45, 0.30 * g)
	Sfx.play("th_shadow", p, 0.70, 0.55 * g)


static func _muhur(pj, p: Vector3, r: float, pal := DOGA) -> MeshInstance3D:
	var n = I.mi(LazyFx.g("HyugaV2").yer_mesh(pj, p, r, 0.0, 0.07), A._boya("muhur", MUHUR_SH, pal))
	I.koy(pj, n, p)
	return n


# ------------------------------------------------------------------ 310 Tenchi Kaibyaku
static func tsuchigumo_tenchi_kaibyaku(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 4.0)
	var hp0 = float(c.get("hp"))
	var at: Vector3 = pj.gp(c.global_position)
	J.poz(pj, c, 4.15, 3.9, [J.K(0.0, 0.2, 0.0, 2.9, J.G_R, J.G_L, LG.FIGHT), J.K(0.28, 0.95, 0.0, 22.9, YERE_R, YERE_L, LG.LOW),
		J.K(1.6, 1.0, 0.0, 26.4, YERE_R, YERE_L, LG.LOW), J.K(2.8, 0.97, 0.0, 24.1, YERE_R, YERE_L, LG.LOW),
		J.K(3.85, 1.0, 0.0, 27.5, YERE_R, YERE_L, LG.LOW), J.K(4.15, 0.25, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	# sırttaki işaret çözülür, üç kıvrım omurgadan yere akıp halkaları açar
	var kc := [c]
	for q in 3:
		pj.after(0.10 + q * 0.16, func():
			I.serit(pj, 0.75, 0.085, DOGA, func(u: float) -> Array:
				var x = VFX.canli(kc)
				if x == null:
					return []
				var f: Vector3 = x.face_dir()
				var o := []
				for i in 18:
					var s := clampf(u * 1.7 - 0.7 + i / 17.0 * 0.7, 0.0, 1.0)
					var ya := q * TAU / 3.0 + s * 4.2
					var r := lerpf(0.10, 1.0 + 0.5 * q, s * s)
					o.append(x.global_position + UP * lerpf(1.05, 0.10, smoothstep(0.0, 0.75, s)) - f * 0.22 * (1.0 - s) + Vector3(cos(ya), 0, sin(ya)) * r * smoothstep(0.1, 0.6, s))
				return o, {"sa": func(u: float, _s): return smoothstep(0.0, 0.1, u) * smoothstep(1.0, 0.7, u)}))
	var m = _muhur(pj, at, 4.6)
	I.git(m, "ac", 0.0, 1.0, 0.75, 0.30)
	I.git(m, "yuk", 0.0, 1.0, 3.3, 0.55)
	# yavaşça kalkan taş ve toprak; kesilirse olduğu yerden düşer
	var durum := {"d": 0, "t": 0.0}
	var n := 34
	var T := []
	for i in n:
		var a := randf() * TAU
		var r := sqrt(randf()) * 4.0 + 0.7
		var p: Vector3 = pj.gp(at + Vector3(cos(a), 0, sin(a)) * r)
		T.append({"p": p, "y0": p.y, "h": randf_range(0.5, 2.3), "b": randf_range(0.3, 2.4), "s": randf_range(0.05, 0.15), "r": randf() * TAU, "v": 0.0, "k": p})
	var tas = I.suru(pj, preload("res://scripts/combat/fx/lib/kum_lib.gd").topak(1), Y.YER, n, 5.2, func(i: int, u: float) -> Array:
		var el := u * 5.2
		var q: Dictionary = T[i]
		var p: Vector3 = q["k"]
		if durum["d"] == 0:
			var k := smoothstep(0.0, 1.0, clampf((el - q["b"]) / 1.6, 0.0, 1.0))
			p = (q["p"] as Vector3) + UP * (q["h"] * k + 0.06 * k * sin(el * 2.2 + q["r"]))
		elif durum["d"] == 1:   # başarı: göğse çekilir
			var x = VFX.canli(kc)
			p = p.lerp((x.global_position if x != null else at) + UP * 0.9, 0.16)
		else:
			q["v"] += 14.0 / 60.0
			p.y = maxf(q["y0"] + 0.04, p.y - q["v"] / 60.0)
		q["k"] = p
		var so := 1.0
		if durum["d"] > 0:
			so = 1.0 - smoothstep(0.0 if durum["d"] == 1 else 0.6, 0.45 if durum["d"] == 1 else 1.0, el - durum["t"])
		var g := smoothstep(q["b"] - 0.1, q["b"] + 0.2, el)
		return [Transform3D(Basis.from_euler(Vector3(q["r"] + el * 0.7, q["r"] * 2.0, el * 0.5)).scaled(Vector3(1, 0.75, 0.9) * maxf(0.001, q["s"] * g * so)), p), 0.55, 1.0])
	tas.material_override = preload("res://scripts/combat/fx/lib/kum_lib.gd").mat("tane", {}, Y.YER)
	var km := [m]
	var bitir := func(ok: bool, el: float) -> void:
		if durum["d"] != 0:
			return
		durum["d"] = 1 if ok else 2
		durum["t"] = el
		var x = VFX.canli(km)
		if x == null:
			return
		if ok:
			I.git(x, "fade", 1.0, 0.0, 0.8, 0.5)
			I.sil(x, 1.35)
		else:
			I.git(x, "yuk", 0.4, 0.0, 0.12)
			I.git(x, "kir", 0.0, 1.0, 0.5, 0.08)
			I.sil(x, 0.62)
	var tick = func(i, _k):
		var x = VFX.canli(kc)
		if durum["d"] != 0:
			return
		if x == null or not pj.live(x) or float(x.get("hp")) < hp0 - 1.0:
			bitir.call(false, i * 0.12)
			Sfx.play("th_clay", at, 0.7, 0.8)
			return
		if i % 3 == 0:
			var a := randf() * TAU
			var o := Vector3(cos(a), 0, sin(a))
			Y._toz(pj, pj.gp(at + o * randf_range(1.2, 4.0)) + UP * 0.15, randf_range(0.5, 0.9), 1.7, UP * randf_range(0.7, 1.4), Y.YER, 0.34)
		if i % 8 == 4:
			Sfx.play("th_shadow", at, 0.55 + i * 0.012, 0.40)
	var done = func():
		var x = VFX.canli(kc)
		if x == null or not pj.live(x):
			bitir.call(false, 4.0)
			return
		if float(x.get("hp")) < hp0 - 1.0:
			bitir.call(false, 4.0)
			if x is Player:
				Hud.msg("Toplama bozuldu — vuruldun.", Color(1, 0.6, 0.45))
			return
		bitir.call(true, 4.0)
		x.set_meta("dohatsuten_until", Time.get_ticks_msec() / 1000.0 + 60.0)
		for q in 5:   # halkaların yükü gövdeye toplanır
			var ya := q * TAU / 5.0
			I.serit(pj, 0.5, 0.10, DOGA, func(u: float) -> Array:
				var y = VFX.canli(kc)
				if y == null:
					return []
				var o := []
				for i in 14:
					var s := clampf(u * 1.6 - 0.6 + i / 13.0 * 0.6, 0.0, 1.0)
					var b := ya + s * 2.4
					o.append(y.global_position + Vector3(cos(b), 0, sin(b)) * 4.2 * (1.0 - s) * (1.0 - s) + UP * lerpf(0.10, 1.0, s * s))
				return o)
		I.nokta(pj, UP * 1.0, 0.75, DOGA, 0.10, 0.10, 0.45, {"ana": x})
		_ses(at, 1.3)
		if x is Player:
			Hud.msg("Doğa enerjisi toplandı: Dohatsuten 60 sn hazır.", Color(1.0, 0.85, 0.5), 5.0)
	pj.every(4.0, 0.12, tick, done)
	Sfx.play("wind", c.global_position, 0.6, 0.6)


# ------------------------------------------------------------------ 311 Kumo Shibari
static func tsuchigumo_kumo_shibari(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var id = "tsuchigumo_kumo_shibari"
	var tt = pj.tg(c, t, 20.0)
	pj._face(c, tt)
	J.poz(pj, c, 0.60, 0.05, [J.K(0.0, 0.30, -20.1, 2.9, J.V_R, J.G_L, LG.PIVOT), J.K(0.12, 0.34, -24.1, 4.6, J.V_R, J.C_L, LG.PIVOT),
		J.K(0.34, 0.30, -17.2, 2.9, J.V_R, J.G_L, LG.PIVOT), J.K(0.60, 0.12, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var nk = pj._tg_nature(c)
	var from: Vector3 = pj.hand_pos(c)
	var dir: Vector3 = pj.aim_at(c, tt, from)
	var net := Node3D.new()
	var w = A.ag(1.15, 15, 10, 5)
	net.add_child(w)
	w.set_instance_shader_parameter("acil", 0.05)
	I.git(w, "acil", 0.05, 1.0, 0.30, 0.03).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	I.git(w, "kabar", -0.75, -0.18, 0.40)   # ortası geride, kenarları önde: hedefe ağzını açar
	var tw := w.create_tween()
	tw.tween_property(w, "rotation:z", 2.4, 0.9)
	var kw := [net]
	var son := [from]
	var el := _el(pj, c)
	A.tel(pj, el, func() -> Vector3:
		var x = VFX.canli(kw)
		if x != null and x.is_inside_tree():
			son[0] = x.global_position
		return son[0], 0.55, {"ger": func(e): return 1.0 - smoothstep(0.22, 0.5, e), "sark": 0.30, "uz": func(_e): return 1.0})
	pj.shot(c, from, dir, 26.0, net, pj.inf(c, id, 0.5 * nk, {"knock": 0.0, "kind": "heavy", "hitstop": 0.04}), tt, false, 1.2, func(p, h):
		if h and is_instance_valid(h) and pj.live(h):
			A.sarili(pj, h, dir, 2.4 * nk)
			pj.st(h, "bind", 2.0 * nk)
			Sfx.play("whoosh", p, 0.6)
			_ses(p)).radius = 0.6
	Sfx.play("whoosh", from, 1.3)


# ------------------------------------------------------------------ 312 Kumo Ito Tsuri
static func tsuchigumo_kumo_ito_tsuri(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var id = "tsuchigumo_kumo_ito_tsuri"
	var tt = pj.tg(c, t, 18.0)
	pj._face(c, tt)
	if tt == null:
		pj.anim(c, "throw", 1.6)
		return
	# atış → dirsek geriye → diz
	J.poz(pj, c, 0.85, 0.06, [J.K(0.0, 0.28, -22.9, 4.6, J.V_R, J.G_L, LG.PIVOT), J.K(0.10, 0.32, -22.9, 3.4, J.V_R, J.C_L, LG.PIVOT),
		J.K(0.20, 0.62, 40.1, -5.7, J.C_R, J.V_L, LG.SHIFT), J.K(0.32, 0.55, 35.5, -2.9, J.C_R, J.G_L, LG.SHIFT),
		J.K(0.41, 0.05, -14.3, -10.3, J.C_R, J.C_L, DIZ_R), J.K(0.52, 0.08, -11.5, -8.0, J.C_R, J.C_L, DIZ_R),
		J.K(0.85, 0.20, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var nk = pj._tg_nature(c)
	var cw = weakref(c)
	var kt := [tt]
	var bs: float = pj.body_scale(tt)
	var son := [tt.global_position + UP * 1.1 * bs]
	A.tel(pj, _el(pj, c), func() -> Vector3:
		var x = VFX.canli(kt)
		if x != null:
			son[0] = x.global_position + UP * 1.1 * bs
		return son[0], 0.55, {"en": 0.060, "sark": 0.20, "ger": func(e): return smoothstep(0.10, 0.20, e) * (1.0 - smoothstep(0.42, 0.48, e))})
	pj.after(0.08, func():   # lifin ucu göğüste yassılır
		var x = VFX.canli(kt)
		if x != null and pj.live(x):
			var y: Vector3 = x.global_position - (cw.get_ref().global_position if cw.get_ref() != null else x.global_position + Vector3.BACK)
			var w = A.ag(0.42 * bs, 9, 3, 2)
			w.set_instance_shader_parameter("govde", Vector3(0.24, 0.42, 0.18) * bs)
			w.set_instance_shader_parameter("sar", 0.75)
			y.y = 0.0
			y = y.normalized() if y.length() > 0.05 else Vector3.FORWARD
			x.add_child(w)
			w.global_transform = Transform3D(Basis.looking_at(y, UP), x.global_position + UP * 1.12 * bs - y * 0.20 * bs)
			I.git(w, "acil", 0.0, 1.0, 0.09).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			I.git(w, "coz", 0.0, 1.0, 0.3, 0.55)
			I.sil(w, 0.9))
	var tick = func(i, _k):
		var cc = cw.get_ref()
		var x = VFX.canli(kt)
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		if x is CharacterBody3D:
			var v: Vector3 = cc.global_position - x.global_position
			v.y = 0
			x.velocity = v.normalized() * clampf((v.length() - 1.2) / 0.1, 0.0, 26.0)
		if i % 3 == 0:
			Y._toz(pj, pj.gp(x.global_position) + UP * 0.12, 0.45, 0.5, UP * 0.3, Y.YER, 0.5)
	var done = func():
		var cc = cw.get_ref()
		var x = VFX.canli(kt)
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var f: Vector3 = cc.face_dir()
		var hp: Vector3 = x.global_position + UP * 1.0
		I.nokta(pj, hp - f * 0.25, 0.55, PAL, 0.02, 0.05, 0.14, {"yildiz": 1.0})
		var R: Vector3 = f.cross(UP)
		for q in 2:   # dizin iki yanından kıvrılan basınç
			var s := -1.0 if q == 0 else 1.0
			I.serit(pj, 0.24, 0.12, PAL, func(u: float) -> Array:
				var o := []
				for i in 10:
					var a := lerpf(0.2, 1.9, i / 9.0)
					o.append(hp + R * s * sin(a) * (0.35 + 0.9 * u) + f * (cos(a) * 0.5 - 0.1 + 0.5 * u) + UP * 0.25 * u)
				return o, {"sa": func(u: float, _s): return 1.0 - u})
		Y._toz(pj, pj.gp(x.global_position) + UP * 0.2, 0.9, 0.55, f * 0.8, Y.YER, 0.6)
		Sfx.play("punch", x.global_position, 0.8)
		x.take_hit(pj.inf(cc, id, 1.3 * nk, {"knock": 10.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.08, "dir": f}))
	pj.every(0.4, 1.0 / 30.0, tick, done)
	Sfx.play("whoosh", c.global_position, 1.5)
	pj.after(0.18, func(): _ses(son[0], 1.2))


# ------------------------------------------------------------------ 313 Tsuchigumo Ana
static func tsuchigumo_ana(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var id = "tsuchigumo_ana"
	var tt = pj.tg(c, t, 20.0)
	var d = pj._face(c, tt)
	J.poz(pj, c, 0.65, 0.05, [J.K(0.0, 0.80, 0.0, 22.9, YERE_R, YERE_L, LG.LOW), J.K(0.14, 0.95, 0.0, 28.6, YERE_R, YERE_L, LG.LOW),
		J.K(0.24, 0.60, 14.3, 5.7, J.C_R, YERE_L, LG.LOW), J.K(0.65, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var nk = pj._tg_nature(c)
	var cw = weakref(c)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 7.0)
	var bs: float = pj.body_scale(tt) if tt else 1.0
	var r := 1.15 * bs
	var kal: float = 1.8 * nk
	I.leke(pj, at, r * 1.02, [Color("0B0706"), Color("170E0A"), Color("2B1B12")], 0.07, 0.3 + kal, 0.35)
	# kapak: tek kenardan (arkadan) kalkar, hızla kapanır; bacakların önünde aralık kalır
	var k = A.toprak("kapan", at)
	I.koy(pj, k, at + d * r + UP * 0.02)
	k.global_basis = Basis.looking_at(-d, UP).scaled(Vector3(r, r, r))
	var kk := [k]
	var b0: Basis = k.global_basis
	var aci := func(v: float) -> void:
		var x = VFX.canli(kk)
		if x != null:
			x.global_basis = Basis(d.cross(UP).normalized(), v) * b0
	var tw: Tween = k.create_tween()
	tw.tween_method(aci, 0.0, -1.45, 0.12).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_interval(0.03)
	tw.tween_method(aci, -1.45, -0.30, 0.07).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_method(aci, -0.42, -0.30, 0.10)
	tw.tween_interval(maxf(0.1, kal - 0.10))
	tw.tween_property(k, "position:y", k.position.y - 0.55 * r, 0.40).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(k.queue_free)
	# karşı çene: çukurun ön dudağı kabarıp kapağa kenetlenir
	pj.after(0.17, func():
		var q = A.toprak("kapan", at)
		I.koy(pj, q, at - d * r * 1.02 - UP * 0.45 * r)
		q.global_basis = Basis.looking_at(d, UP).scaled(Vector3(r, r, r * 0.55))
		var qt: Tween = q.create_tween()
		qt.tween_property(q, "position:y", q.position.y + 0.43 * r, 0.06)
		qt.tween_interval(kal)
		qt.tween_property(q, "position:y", q.position.y - 0.4 * r, 0.40)
		qt.tween_callback(q.queue_free))
	for q in 7:   # kapağı yere bağlayan ipek lifler gerilir
		var a := (q - 3) * 0.24
		var yn: Vector3 = (-d).rotated(UP, a)
		A.tel(pj, func() -> Vector3: return at + yn * r * 0.98 + UP * 0.04, func() -> Vector3:
			var x = VFX.canli(kk)
			return x.global_transform * Vector3(sin(a) * 0.9, -0.05, -1.0 - cos(a) * 0.9) if x != null else at, 0.20, {"en": 0.030, "uz": func(_e): return 1.0})
	Y._tas(pj, at + UP * 0.2, 9, 5.0, 0.13)
	Sfx.play("earth", at, 1.1)
	var snap = func():
		J.catlak(pj, at, r * 1.7, kal, 0.0)
		for q in 6:
			var o := Vector3(cos(q * TAU / 6.0), 0, sin(q * TAU / 6.0))
			Y._toz(pj, pj.gp(at + o * r * 0.9) + UP * 0.2, 0.75, 0.6, o * 0.9 + UP * 0.2, Y.YER, 0.6)
		Sfx.play("th_clay", at, 0.6, 1.0)
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, at, 1.6):
			pj.st(e, "bind", 1.8 * nk)
			e.take_hit(pj.inf(cc, id, 1.2 * nk, {"knock": 0.0, "kind": "heavy", "bleed": 2.0, "hitstop": 0.08}))
	pj.after(0.22, snap)


# ------------------------------------------------------------------ 314 Kumo no Su
static func tsuchigumo_kumo_no_su(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var id = "tsuchigumo_kumo_no_su"
	var tt = pj.tg(c, t, 16.0)
	var d = pj._face(c, tt)
	J.poz(pj, c, 0.60, 0.10, [J.K(0.0, 0.45, 0.0, -5.7, J.C_R, J.C_L, LG.SHIFT), J.K(0.10, 0.85, 0.0, 24.1, J.V_R, J.V_L, LG.LOW),
		J.K(0.32, 0.80, 0.0, 20.6, YERE_R, YERE_L, LG.LOW), J.K(0.60, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var nk = pj._tg_nature(c)
	var cw = weakref(c)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 5.0)
	var R = 4.5
	for q in 2:   # iki avuçtan ağın ortasına ipek
		A.tel(pj, _el(pj, c, q == 0), func() -> Vector3: return at + UP * 0.2, 0.36, {"sark": 0.10, "ger": func(e): return smoothstep(0.0, 0.2, e)})
	var w = A.yerde(pj, at, R, 8.0)
	for q in 15:   # dış ipler yere çakılır
		var a := q * TAU / 15.0
		pj.after(0.24 + 0.012 * q, func():
			var p: Vector3 = pj.gp(at + Vector3(cos(a), 0, -sin(a)) * R * 0.98)
			I.leke(pj, p, 0.16, PAL, 0.05, 7.7, 0.4)
			if q % 3 == 0:
				Y._toz(pj, p + UP * 0.08, 0.32, 0.4, UP * 0.2, Y.YER, 0.5))
	Sfx.play("whoosh", at, 0.7)
	pj.after(0.3, func(): _ses(at, 1.2))
	var kw := [w]
	pj.every(8.4, 1.0 / 60.0, func(_i, _k):
		var x = VFX.canli(kw)
		var cc = cw.get_ref()
		if x != null and cc != null:
			A.bastir(x, pj.enemies_near(cc, at, R), R))
	var stuck = {}
	pj.every(8.0, 0.25, func(_i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, at, R):
			pj.st(e, "slow", 0.5)
			var key = e.get_instance_id()
			if not stuck.has(key):
				var ke := [e]
				var f := randf() * TAU
				for q in 3:   # bileğe yapışan lifler
					var yer: Vector3 = pj.gp(e.global_position + Vector3(cos(f + q * 2.1), 0, sin(f + q * 2.1)) * 0.55) + UP * 0.08
					A.tel(pj, func() -> Vector3:
						var y = VFX.canli(ke)
						return y.global_position + UP * 0.30 if y != null else yer, func() -> Vector3: return yer, 1.4, {"en": 0.035, "sark": 0.05})
				stuck[key] = 1
			if stuck[key] == 1 and e.global_position.distance_to(at) < R * 0.4:
				stuck[key] = 2
				pj.st(e, "bind", 1.2 * nk)
				var x = VFX.canli(kw)
				if x != null:
					I.git(x, "nabiz", 1.0, 0.0, 0.25)
				_ses(e.global_position)
				e.take_hit(pj.inf(cc, id, 0.5 * nk, {"knock": 0.0, "kind": "light", "hitstop": 0.0})))


# ------------------------------------------------------------------ 315 Shizen Kōsoku
static func tsuchigumo_shizen_kosoku(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var id = "tsuchigumo_shizen_kosoku"
	var tt = pj.tg(c, t, 20.0)
	var d = pj._face(c, tt)
	pj._yama_seal(c)
	var nk = pj._tg_nature(c)
	var cw = weakref(c)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 7.0)
	var from: Vector3 = pj.gp(c.global_position + d * 0.6)
	var sd: Vector3 = d.cross(UP).normalized()
	var bs: float = pj.body_scale(tt) if tt else 1.0
	var hold: float = 2.0 * nk
	var L := from.distance_to(at)
	for q in 2:   # tek damar gider, hedefin önünde ikiye bölünüp iki yana dolanır
		var s := -1.0 if q == 0 else 1.0
		I.serit(pj, 1.1, 0.26, DOGA, func(u: float) -> Array:
			var k := clampf(u * 1.1 / 0.27, 0.0, 1.0)
			var o := []
			for i in 27:
				var z := i / 26.0 * k
				var p: Vector3
				if z < 0.62:
					var y := z / 0.62
					p = from.lerp(at - d * 1.7 * bs, y) + sd * (sin(y * 7.0) * 0.22 * minf(1.0, L * 0.2) * sin(y * PI) + s * 0.05)
				else:
					var a := (z - 0.62) / 0.38 * 2.0
					p = at + (-d * cos(a) + sd * s * sin(a)) * lerpf(1.7, 1.15, a * 0.5) * bs
				p.y = Game.jutsu_floor_at(p).y + 0.07
				o.append(p)
			return o, {"yer": true, "sa": func(u: float, _s): return smoothstep(1.0, 0.45, u)})
	Sfx.play("th_shadow", from, 0.8, 0.7)
	var cift := 2 if nk > 1.01 else 1
	for kat in cift:
		for q in 2:
			var s := -1.0 if q == 0 else 1.0
			pj.after(0.10 + 0.05 * kat, func():
				var k = A.toprak("kelepce", at)
				var yb: Basis = Basis(sd * s, UP, (sd * s).cross(UP)).rotated(UP, 0.0 if kat == 0 else 1.35)
				var o: Vector3 = pj.gp(at + yb.x * 1.05 * bs)
				I.koy(pj, k, o)
				var olc := Vector3(1.06, 1.05 + 0.35 * kat, 1.2) * bs
				var kk := [k]
				var ayar := func(v: float) -> void:   # menteşeden içe kapanır
					var x = VFX.canli(kk)
					if x != null:
						x.global_transform = Transform3D(Basis(yb.z, -1.25 * (1.0 - v)) * yb.scaled_local(olc), o - UP * 0.5 * (1.0 - v) * bs)
				ayar.call(0.0)
				var tw: Tween = k.create_tween()
				tw.tween_method(ayar, 0.0, 0.35, 0.10)
				tw.tween_method(ayar, 0.35, 1.0, 0.10).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
				tw.tween_interval(hold)
				tw.tween_method(ayar, 1.0, -0.1, 0.40).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
				tw.tween_callback(k.queue_free)
				I.git(k, "enerji", 1.0, 0.18, 0.6, 0.20)
				I.git(k, "coz", 0.0, 1.0, 0.35, 0.22 + hold)
				Y._tas(pj, o + UP * 0.2, 5, 4.0, 0.12, UP)
				Y._toz(pj, o + UP * 0.2, 0.7, 0.6, UP * 0.4, Y.YER, 0.6))
	Sfx.play("earth", at, 0.8)
	pj.after(0.3, func():
		var cc = cw.get_ref()
		Sfx.play("th_clay", at, 0.55, 1.0)
		if cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, at, 1.8):
			pj.st(e, "bind", 2.0 * nk)
			I.nokta(pj, e.global_position + UP * 1.0 * bs - d * 0.45, 0.35, DOGA, 0.02, 0.05, 0.16, {"yildiz": 1.0})
			e.take_hit(pj.inf(cc, id, 0.8 * nk, {"knock": 0.0, "kind": "heavy", "hitstop": 0.06})))


# ------------------------------------------------------------------ 316 Dokugumo no Mure
static func tsuchigumo_dokugumo(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var id = "tsuchigumo_dokugumo"
	var tt = pj.tg(c, t, 16.0)
	var d = pj._face(c, tt)
	J.poz(pj, c, 0.68, 0.10, [J.K(0.0, 0.35, 17.2, 0.0, J.C_R, J.G_L, LG.SHIFT), J.K(0.10, 0.55, -20.1, 12.6, {"RightUpperArm": Vector3(-0.10, -0.45, 0.88), "RightLowerArm": Vector3(0.02, -0.40, 0.92)}, J.C_L, LG.PIVOT),
		J.K(0.42, 0.62, -17.2, 16.0, {"RightUpperArm": Vector3(-0.10, -0.50, 0.86), "RightLowerArm": Vector3(0.02, -0.52, 0.85)}, J.C_L, LG.PIVOT),
		J.K(0.68, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var nk = pj._tg_nature(c)
	var cw = weakref(c)
	var kt := [tt] if tt else [null]
	var sd: Vector3 = d.cross(UP).normalized()
	var avuc := _el(pj, c)
	var n := 15
	var T := []
	for i in n:
		T.append({"kol": i % 3 - 1, "b": i * 0.020, "s": randf_range(0.62, 0.95), "o": randf_range(-0.22, 0.22), "a": randf() * TAU, "h": randf_range(0.25, 1.25), "ilk": Vector3.INF, "yer": Vector3.INF, "son": Vector3.INF, "adim": 0.0})
	var hedef := [tt.global_position if tt else c.global_position + d * 8.0]
	var bs: float = pj.body_scale(tt) if tt else 1.0
	A.orumcekler(pj, n, 1.75, func(i: int, el: float):
		var q: Dictionary = T[i]
		var e: float = el - q["b"]
		if e < 0.04:
			return null
		var x = VFX.canli(kt)
		if x != null:
			hedef[0] = x.global_position
		if q["ilk"] == Vector3.INF:
			q["ilk"] = avuc.call()
			q["yer"] = pj.gp((q["ilk"] as Vector3) + d * 0.55 + sd * (q["kol"] * 0.35 + q["o"]))
		var p: Vector3
		var y := UP
		var ile: Vector3 = d
		if e < 0.16:   # avuçtan yere iner
			var u := (e - 0.04) / 0.12
			p = (q["ilk"] as Vector3).lerp(q["yer"], u)
			p.y = lerpf(q["ilk"].y, q["yer"].y, u * u)
		elif e < 0.62:   # üç kola ayrılıp koşar, hedefte birleşir
			var u := (e - 0.16) / 0.46
			var b: Vector3 = hedef[0]
			p = (q["yer"] as Vector3).lerp(b, u) + sd * (q["kol"] * 1.55 * sin(u * PI) + q["o"] + 0.10 * sin(u * 19.0 + q["a"]))
			p = pj.gp(p)
		else:   # bacaktan tırmanır; ısırdıktan sonra dökülür
			var u := clampf((e - 0.62) / 0.32, 0.0, 1.0)
			var dis := Vector3(cos(q["a"]), 0, sin(q["a"]))
			var dus := smoothstep(1.15, 1.45, el)
			p = hedef[0] + dis * (0.20 + 0.25 * dus) * bs + UP * (0.10 + q["h"] * u) * bs * (1.0 - dus * dus)
			y = dis.lerp(UP, dus).normalized()
			ile = UP if dus < 0.5 else dis
		if q["son"] != Vector3.INF:
			var v: Vector3 = p - q["son"]
			q["adim"] += v.length() * 16.0
			if v.length() > 0.004 and e < 0.62:
				ile = v.normalized()
		q["son"] = p
		var z: Vector3 = -ile
		z = (z - y * z.dot(y)).normalized()
		var bb := Basis(y.cross(z), y, z).scaled(Vector3.ONE * q["s"] * minf(1.0, 0.3 + e * 6.0))
		var mor := 0.25 + 1.4 * smoothstep(0.82, 1.0, sin(el * 11.0 - i * 0.55))   # mor nokta sıradan sıraya gezer
		return [Transform3D(bb, p), q["adim"], 1.0, mor, smoothstep(1.35, 1.72, el)])
	Sfx.play("th_bugs", c.global_position, 0.9, 1.0)
	var bite = func():
		var cc = cw.get_ref()
		var x = VFX.canli(kt)
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		Sfx.play("bite", x.global_position, 1.3)
		var bp: Vector3 = x.global_position + UP * 1.05 * bs
		pj.hit(cc, bp, 0.95 * bs + 0.2, pj.inf(cc, id, 1.0 * nk, {"knock": 1.0, "kind": "light", "burn": 5.0, "hitstop": 0.03}))
		const ZHR := [Color("341A42"), Color("8A46A8"), Color("DDB0F0")]
		for q in 6:   # ısırık başı küçük mor kabarcık
			var a: float = T[q]["a"]
			var o := Vector3(cos(a), 0, sin(a))
			var pp: Vector3 = x.global_position + (o * 0.27 + UP * (0.15 + T[q]["h"])) * bs
			pj.after(q * 0.03, func():
				I.nokta(pj, pp, 0.13, ZHR, 0.03, 0.10, 0.25)
				I.serit(pj, 0.5, 0.045, ZHR, func(u: float) -> Array: return [pp, pp + Vector3.DOWN * 0.18 * u, pp + Vector3.DOWN * 0.34 * u + o * 0.02], {"sa": func(u: float, _s): return 1.0 - u}))
		pj.st(x, "slow", 2.5)
		x.take_hit(pj.inf(cc, id, 0.7 * nk, {"knock": 0.0, "kind": "heavy", "hitstop": 0.05}))
	pj.after(0.75, bite)


# ------------------------------------------------------------------ 317 Hassoku Ken
static func tsuchigumo_hassoku_ken(pj, c: Node3D, t: Node3D) -> void:
	const ID := "tsuchigumo_hassoku_ken"
	var tt = pj.tg(c, t, 8.0)
	pj.busy(c, 1.3)
	if tt == null:   # hedef yok: sekiz vuruş boşa sayılır
		for k in 8:
			pj.after(0.05 + k * 0.12, func():
				if pj.live(c):
					pj.anim(c, ["jab", "cross"][k % 2], 3.2)
					pj.hit(c, c.global_position + Vector3.UP + c.face_dir(), 1.1, pj.inf(c, "tsuchigumo_hassoku_ken", 0.2, {"knock": 1.0, "kind": "light"})))
		return
	var nk = pj._tg_nature(c)
	var cw = weakref(c)
	var tw = weakref(tt)
	pj._jump_at(c, tt, 0.0, 10.0 if tt.global_position.distance_to(c.global_position) > 2.2 else 1.0)
	var asa_r := {"RightUpperArm": Vector3(-0.10, -0.30, 0.95), "RightLowerArm": Vector3(0.05, -0.80, 0.60)}
	var asa_l := {"LeftUpperArm": Vector3(0.10, -0.30, 0.95), "LeftLowerArm": Vector3(-0.05, -0.80, 0.60)}
	# [çömelme, dönüş, omurga, sağ kol, sol kol, bacaklar] : dirsek, dirsek, diz, diz, avuç, avuç, diz, iki avuç yere
	var V := [[0.25, -0.75, 0.05, E_R, J.C_L, LG.PIVOT], [0.25, 0.75, 0.05, J.C_R, E_L, LG.PIVOT_L], [0.05, -0.30, -0.12, J.C_R, J.G_L, DIZ_R],
		[0.05, 0.30, -0.12, J.G_R, J.C_L, DIZ_L], [0.35, -0.65, 0.12, J.V_R, J.C_L, LG.PIVOT], [0.35, 0.65, 0.12, J.C_R, J.V_L, LG.PIVOT_L],
		[0.02, -0.45, -0.18, YUK_R, J.C_L, DIZ_R], [0.85, 0.0, 0.50, asa_r, asa_l, LG.LOW]]
	var KY := [J.K(0.0, 0.35, 34.4, 0.0, J.C_R, J.G_L, LG.SHIFT)]
	for k in 8:
		var v: Array = V[k]
		KY.append(J.K(0.2 + k * 0.11, v[0], rad_to_deg(v[1]), rad_to_deg(v[2]), v[3], v[4], v[5]))
	KY.append(J.K(1.12, 0.80, 0.0, 26.4, asa_r, asa_l, LG.LOW))
	KY.append(J.K(1.30, 0.20, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT))
	J.poz(pj, c, 1.30, 0.2, KY)
	const YON := [[1.0, 0.55, 1.25], [-1.0, 0.55, 1.25], [0.9, -0.55, 0.75], [-0.9, -0.55, 0.75], [1.1, 0.05, 1.10], [-1.1, 0.05, 1.10], [0.6, -0.9, 0.95], [0.0, 1.3, 0.5]]
	for k in 8:
		pj.after(0.2 + k * 0.11, func():
			var cc = cw.get_ref()
			var x = tw.get_ref()
			if cc == null or x == null or not pj.live(cc) or not pj.live(x):
				return
			var f: Vector3 = pj._face(cc, x)
			if cc is CharacterBody3D:
				cc.velocity = f * clampf((cc.global_position.distance_to(x.global_position) - 1.3) / 0.1, 0.0, 12.0)
			var last: bool = k == 7
			var bs: float = pj.body_scale(x)
			var R: Vector3 = f.cross(UP)
			var y: Array = YON[k]
			var kok: Vector3 = cc.global_position + UP * (1.25 if y[1] > -0.2 else 0.75) + R * y[0] * 0.20
			var uc: Vector3 = x.global_position + UP * y[2] * bs - f * 0.28 * bs
			var dir: Vector3 = R * y[0] * 0.95 + UP * y[1] * 0.75
			# örümcek bacağı gibi: kökten dışa kırılıp uca saplanan yay
			var yl := func(u: float) -> Array:
				var o := []
				var bas := maxf(0.0, u * 1.5 - 0.5)
				var son := minf(1.0, u * 4.0)
				if son - bas < 0.03:
					return []
				for i in 15:
					var s := lerpf(bas, son, i / 14.0)
					var diz: Vector3 = kok.lerp(uc, 0.42) + dir
					o.append(kok.lerp(diz, s).lerp(diz.lerp(uc, s), s))
				return o
			I.serit(pj, 0.20 if not last else 0.30, 0.15 if not last else 0.24, PAL, yl, {"sa": func(u: float, s: float): return (1.0 - smoothstep(0.55, 1.0, u)) * smoothstep(0.0, 0.5, s)})
			I.nokta(pj, uc, 0.24 if not last else 0.5, PAL if not last else DOGA, 0.01, 0.045, 0.06 if not last else 0.2, {"yildiz": 1.0})   # tek net uç
			Sfx.play("punch", x.global_position, 1.0 + k * 0.04)
			if last:
				var g: Vector3 = pj.gp(x.global_position)
				J.catlak(pj, g, 2.6, 3.0, 0.0)
				Y._tas(pj, g + UP * 0.2, 10, 5.0, 0.13)
				for q in 8:   # yerde sekiz bacak izi
					var a := (q + 0.5) * TAU / 8.0
					var o := Vector3(cos(a), 0, sin(a))
					var yn := o.cross(UP) * (0.22 if q % 2 == 0 else -0.22)
					I.serit(pj, 0.55, 0.16, DOGA, func(u: float) -> Array:
						var z := minf(1.0, u * 5.0)
						var pp := []
						for i in 8:
							var s := i / 7.0 * z
							var p: Vector3 = g + o * (0.35 + 1.75 * s) + yn * sin(s * PI)
							p.y = Game.jutsu_floor_at(p).y + 0.08
							pp.append(p)
						return pp, {"yer": true, "sa": func(u: float, _s): return 1.0 - smoothstep(0.35, 1.0, u)})
					Y._toz(pj, pj.gp(g + o * 1.1) + UP * 0.15, 0.6, 0.6, o * 1.0 + UP * 0.2, Y.YER, 0.55)
				Sfx.play("earth", g, 1.0, 0.8)
				_ses(g, 0.8)
				pj.shake(0.35)
			x.take_hit(pj.inf(cc, ID, (0.8 if last else 0.17) * nk, {"knock": 2.0 if last else 0.3, "launch": -6.0 if last else 0.0, "stun": 0.5 if last else 0.1, "kind": "heavy" if last else "light", "hitstop": 0.1 if last else 0.02, "pierce_guard": last})))


# ------------------------------------------------------------------ 318 Ito Tobi Otoshi
static func tsuchigumo_ito_tobi_otoshi(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 1.2)
	var id = "tsuchigumo_ito_tobi_otoshi"
	var d = pj._face(c, tt)
	var nk = pj._tg_nature(c)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 8.0)
	var p0: Vector3 = c.global_position
	var cw = weakref(c)
	var kc := [c]
	J.poz(pj, c, 1.15, 0.8, [J.K(0.0, 0.55, 0.0, -2.9, YUK_R, J.C_L, LG.SHIFT), J.K(0.10, 0.10, -8.6, -6.9, YUK_R, J.C_L, TOPUK),
		J.K(0.34, 0.15, 0.0, 5.7, {"RightUpperArm": Vector3(-0.30, 0.55, 0.78), "RightLowerArm": Vector3(0.05, 0.92, 0.38)}, YUK_L, LG.HOP),
		J.K(0.52, 0.30, 0.0, 20.1, J.G_R, J.G_L, LG.HOP), J.K(0.64, 0.05, 0.0, -5.7, {"RightUpperArm": Vector3(-0.80, 0.55, 0.10), "RightLowerArm": Vector3(-0.60, 0.78, 0.10)}, {"LeftUpperArm": Vector3(0.80, 0.55, 0.10), "LeftLowerArm": Vector3(0.60, 0.78, 0.10)}, TOPUK),
		J.K(0.80, 0.95, 0.0, 22.9, YERE_R, YERE_L, LG.LOW), J.K(0.95, 0.90, 0.0, 19.5, YERE_R, YERE_L, LG.LOW), J.K(1.15, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var kanca: Vector3 = p0.lerp(at, 0.55) + UP * 13.0
	# yukarı gerilen tel; bırakılınca boşalıp düşer
	A.tel(pj, _el(pj, c), func() -> Vector3: return kanca, 0.52, {"en": 0.065, "sark": 0.06, "ger": func(e): return smoothstep(0.04, 0.10, e), "uz": func(e): return clampf(e / 0.09, 0.0, 1.0),
		"sa": func(u: float, s: float): return (1.0 - smoothstep(0.55, 1.0, s)) * smoothstep(1.0, 0.92, u)})
	pj.after(0.50, func():
		var a0: Vector3 = pj.hand_pos(c) if is_instance_valid(c) else at + UP * 5.0
		I.serit(pj, 0.7, 0.05, PAL, func(u: float) -> Array:
			var o := []
			for i in 16:
				var s := i / 15.0
				o.append(a0.lerp(kanca, s * 0.6) + Vector3(sin(s * 9.0 + u * 5.0) * 0.35 * u, -5.0 * u * u * (1.2 - s), cos(s * 7.0 + u * 4.0) * 0.35 * u))
			return o, {"sa": func(u: float, s: float): return (1.0 - u) * (1.0 - s)}))
	var m = c.get("model")
	var km := [m]
	var mp: Vector3 = m.position if m != null else Vector3.ZERO
	var cevir := func(a: float) -> void:   # göbek ekseninde takla
		var x = VFX.canli(km)
		if x != null:
			x.rotation.x = a
			x.position = mp + UP * 0.95 - Basis(Vector3.RIGHT, a) * (UP * 0.95)
	var iz := []
	I.serit(pj, 0.95, 0.42, PAL, func(_u: float) -> Array:
		var x = VFX.canli(kc)
		if x != null and iz.size() < 400:
			iz.append(x.global_position + UP * 0.35)
		return iz.slice(maxi(0, iz.size() - 9)), {"incel": 0.0, "sa": func(u: float, s: float): return s * 0.75 * smoothstep(0.60, 0.68, u) * smoothstep(1.0, 0.86, u)})
	var swing = func(_i, k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var top: Vector3 = at + UP * 5.4
		var p: Vector3
		if k < 0.6:
			var u: float = k / 0.6
			p = p0.lerp(at, smoothstep(0.0, 1.0, u)) + UP * sin(u * PI * 0.5) * 5.4
		else:
			var u: float = (k - 0.6) / 0.4
			p = top.lerp(at, u * u)
		cc.global_position = p
		cevir.call(TAU * smoothstep(0.42, 0.72, k))
		if cc is CharacterBody3D:
			cc.velocity = Vector3.ZERO
	var land = func():
		cevir.call(0.0)
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		LazyFx.g("SarutobiV2").cukur(pj, at, 1.25, 3.0)
		for q in 2:   # iki topuk izi
			I.leke(pj, at + d.cross(UP).normalized() * (0.18 if q == 0 else -0.18), 0.20, [Color("120B08"), Color("2A1A12"), Color("5A412C")], 0.04, 2.6, 0.5, d * 0.7)
		Sfx.play("boom", at, 0.8)
		pj.shake(0.45)
		for e in pj.enemies_near(cc, at, 2.6):
			e.take_hit(pj.inf(cc, id, 1.6 * nk, {"knock": 6.0, "launch": -4.0, "kind": "heavy", "stun": 0.6, "hitstop": 0.1}))
	pj.every(0.8, 1.0 / 60.0, swing, land)
	Sfx.play("whoosh", p0, 1.4)
	_ses(p0, 1.2)
