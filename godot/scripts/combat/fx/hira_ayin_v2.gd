class_name HiraAyinV2
## Efsane Yolu: Uçan Yıldırım (099-106), Chidori kılıç / hücum (111, 113), Jashin ayini (115-117, 119, 120). Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const N = preload("res://scripts/combat/fx/namikaze_v2.gd")
const SU = preload("res://scripts/combat/fx/silah_ustasi.gd")
const KB = preload("res://scripts/combat/fx/kurbaga_v2.gd")
const YB = preload("res://scripts/combat/fx/yilan_yolu_v2b.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const ALT := [Color("A8741E"), Color("F4C440"), Color("FFF6D0")]
const MAV := [Color("1C4E9C"), Color("6AB8F4"), Color("F4FCFF")]
const SIM := [Color("16306E"), Color("4E9CFF"), Color("F6FCFF")]
const KAN := [Color("4A0710"), Color("B3152A"), Color("F0665C")]
const KARA := [Color("0B0A0D"), Color("1E1B22"), Color("4D4653")]
const FIL := [Color("8E8674"), Color("E4DCC6"), Color("FFFDF2")]


# ---------------------------------------------------------------- tek ağda düz parlak biçimler (kama, dörtgen, yay)
const DUZ_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.3);
uniform vec3 c1 : source_color = vec3(0.6);
uniform vec3 c2 : source_color = vec3(1.0);
varying float al;
varying float ton;
void vertex() { al = COLOR.a; ton = COLOR.r; }
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float e = UV.y;                                  // 0 kenar .. 1 öz
	if (al < 0.01) { discard; }
	vec3 c = mix(c0, c1, smoothstep(0.02, 0.24, e));
	c = mix(c, c2 * 1.2, smoothstep(0.42, 0.62, e));
	ALBEDO = mix(c, c0 * 0.35, ke_ad(ton, 0.05));
	ALPHA = al * hd_sm(0.0, 0.08, e + 0.03);
}
"""


static func _duz(pal: Array) -> ShaderMaterial:
	return I.cached("hra_duz" + pal[1].to_html(), func(): return Y._mal(DUZ_SH, "hra_duz", pal))


static func _uclu(st: SurfaceTool, L: Array) -> void:   # [[nokta, öz], ...] üçgen listesi
	for q in L:
		st.set_uv(Vector2(0, q[1]))
		st.add_vertex(q[0])


static func _ag(ad: String, fn: Callable) -> ArrayMesh:
	return I.cached("hra_" + ad, func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		fn.call(st)
		return st.commit())


static func _kama_ag() -> ArrayMesh:   # iki ucu sivri, bir yanı kalın kama; +Y boyunca, 1 m
	return _ag("kama", func(st):
		var n := 16
		for i in n:
			var F := []
			for q in 2:
				var s := (i + q) / float(n)
				var w := 0.5 * pow(sin(s * PI), 0.8) * (0.35 + 0.65 * s)
				var x := 0.34 * sin(s * PI)
				F.append([Vector3(x - w * 0.55, s - 0.5, 0), Vector3(x, s - 0.5, 0), Vector3(x + w * 0.20, s - 0.5, 0)])
			for k in 2:
				var a: Vector3 = F[0][k]
				var b: Vector3 = F[0][k + 1]
				var c: Vector3 = F[1][k + 1]
				var d: Vector3 = F[1][k]
				var e0 := 0.0 if k == 0 else 1.0
				var e1 := 1.0 if k == 0 else 0.0
				_uclu(st, [[a, e0], [b, e1], [c, e1], [a, e0], [c, e1], [d, e0]]))


static func _dort_ag() -> ArrayMesh:   # içi boş dörtgenin bir köşesi: iki kısa kol (+X, +Y)
	return _ag("kose", func(st):
		for y in [[Vector3.RIGHT, UP], [UP, Vector3.RIGHT]]:
			var a: Vector3 = y[0]
			var b: Vector3 = y[1]
			_uclu(st, [[Vector3.ZERO, 1.0], [a, 0.1], [b * 0.34 + a * 0.34, 0.4], [Vector3.ZERO, 1.0], [b * 0.34 + a * 0.34, 0.4], [b * 0.30, 0.6]]))


static func _suru(pj, ag: Mesh, pal: Array, n: int, dur: float, fn: Callable) -> void:
	var x: MultiMeshInstance3D = I.suru(pj, ag, pal, n, dur, func(i: int, u: float) -> Array: return fn.call(i, u * dur))
	x.material_override = _duz(pal)


## Kama: p'de d'ye bakan düzlemde, eğim açılı; açılır, sonra kendi içine kapanır
static func _kama(pj, p: Vector3, d: Vector3, egim: float, boy: float, dur := 0.26, pal := ALT, en := 1.0) -> void:
	var ys := d.cross(UP).normalized()
	var y := (UP * cos(egim) + ys * sin(egim)).normalized()
	var z := d.normalized()
	var x := y.cross(z).normalized()
	_suru(pj, _kama_ag(), pal, 1, dur, func(_i: int, el: float) -> Array:
		var u := el / dur
		var ac := 1.0 - pow(1.0 - clampf(u / 0.28, 0.0, 1.0), 3.0)
		var ka := smoothstep(0.45, 1.0, u)
		return [Transform3D(Basis(x * boy * 1.05 * en * ac * (1.0 - ka), y * boy * (0.35 + 0.65 * ac) * (1.0 - 0.25 * ka), z), p + y * boy * 0.18 * ka), 0.9, 1.0 - 0.3 * ka])


## Dört altın köşe: ac(el) 0 içeride .. 1 dışarıda
static func _koseler(pj, yer: Callable, bas: Basis, boy: float, dur: float, ac: Callable, son := Callable()) -> void:
	_suru(pj, _dort_ag(), ALT, 4, dur, func(i: int, el: float) -> Array:
		var a: float = ac.call(el, i)
		if a < 0.01:
			return SU._gizli()
		var sx := 1.0 if i % 2 == 0 else -1.0
		var sy := 1.0 if i < 2 else -1.0
		var p: Vector3 = yer.call()
		var o := p + bas.x * sx * boy * 0.5 * a + bas.y * sy * boy * 0.5 * a
		if son.is_valid():
			var q: Array = son.call(el, i, o)
			o = q[0]
			a *= float(q[1])
		return [Transform3D(Basis(-bas.x * sx * boy * 0.42 * a, -bas.y * sy * boy * 0.42 * a, bas.z), o), 0.9, 1.0])


static func _dik(pj, p: Vector3, h: float, dur: float) -> void:   # ince dik ışık gövdeye daralır
	I.serit(pj, dur, 0.46, ALT, func(u: float) -> Array:
		var a := lerpf(0.0, 0.42, smoothstep(0.25, 1.0, u))
		var P := []
		for i in 9:
			P.append(p + UP * lerpf(a * h, (1.55 - a * 1.55) * h, i / 8.0))
		return P if u < 0.96 else [])


## Eski silüet merkezinden içeri kesilir (iki yarı dar çizgiye toplanır)
static func _silinen(pj, c: Node3D) -> void:
	var g: Node3D = I.kopya(pj, c, ALT, {"fade": 0.95})
	if g == null:
		return
	var tw := g.create_tween()
	tw.tween_property(g, "scale", Vector3(0.04, 1.05, 0.04), 0.13).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_CUBIC)
	tw.tween_callback(g.queue_free)


static func _git(c: Node3D, p: Vector3, bak = null) -> void:   # yalnız yer değiştirme + yön; iz yok
	c.global_position = p
	if c is CharacterBody3D:
		c.velocity = Vector3.ZERO
	if c.has_method("reset_physics_interpolation"):
		c.reset_physics_interpolation()
	if bak != null and "facing" in c:
		var v: Vector3 = (bak as Vector3) - p
		v.y = 0.0
		if v.length() > 0.02:
			c.facing = atan2(-v.x, -v.z)
			if c.get("model"):
				c.model.rotation.y = c.facing


static func _ayaktan(pj, c: Node3D) -> void:   # yenisi ayak gölgesinden açılır
	var p: Vector3 = pj.gp(c.global_position)
	I.leke(pj, p, 0.62, [Color("191307"), Color("4B3410"), Color("A8741E")], 0.05, 0.16, 0.14)
	var m = c.get("model")
	if m != null and is_instance_valid(m):
		var by: float = float(m.age_scale) if "age_scale" in m else 1.0
		m.scale = Vector3(by * 0.55, by * 0.06, by * 0.55)
		var tw = m.create_tween()
		tw.tween_property(m, "scale", Vector3(by * 0.92, by * 1.06, by * 0.92), 0.08).set_ease(Tween.EASE_OUT)
		tw.tween_property(m, "scale", Vector3.ONE * by, 0.05)
	N.ses(p)


# ------------------------------------------------------------------ 099 Hiraishin Kunai
const OMUZ := {"RightUpperArm": Vector3(-0.80, 0.30, -0.35), "RightLowerArm": Vector3(-0.15, 0.80, 0.55)}
const FIRLAT := {"RightUpperArm": Vector3(-0.20, 0.05, 0.98), "RightLowerArm": Vector3(0.15, -0.10, 0.98)}

static func form_hiraishin_kunai(pj, c: Node3D, rt: float) -> void:   # üç uç omuz yanında net görünür
	N.kunai_el(pj, c, rt + 0.03)


static func hiraishin_kunai(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.5)
	J.poz(pj, c, 0.8, 0.02, [J.K(0.0, 0.24, -30, -6, OMUZ, J.G_L, LG.SHIFT), J.K(0.07, 0.34, 24, 16, FIRLAT, J.C_L, LG.STEPIN), J.K(0.38, 0.30, 20, 12, FIRLAT, J.C_L, LG.STEPIN), J.K(0.8, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	# oyuncu: kunai nişangâhın gösterdiği yere gider; yalnız kilitli ya da nişangâhın tam üstündeki düşmana yönelir (PathJutsu.hira_hedef)
	var tt = PathJutsu.hira_hedef(c, "hiraishin_kunai") if c is Player else pj.tg(c, t, 30.0)
	var from: Vector3 = pj.hand_pos(c, true)
	var k := N.kunai(1.25)
	var yon: Vector3 = (c.aim_point(400.0) - from).normalized() if c is Player and tt == null else pj.aim_at(c, tt, from)
	var pr = pj.shot(c, from, yon, 40.0 if tt != null else 70.0, k, pj.inf(c, "hiraishin_kunai", 1.0, {"knock": 2.0, "kind": "light", "saplanir": true}), tt, false, 3.2, func(p: Vector3, h):
		# kanon (Minato): kunainin mühür formülü işarettir; ıskalarsa saplandığı yerde KALIR ve işaret olur (oyuncu 2026-12-12)
		if h and is_instance_valid(h) and h.has_method("apply_status"):
			h.apply_status("marked", 30.0)
			h.set_meta("hiraishin_by", c.get_instance_id())
			N.isaret(pj, h, c.global_position, 1.6)
			N.kivil(pj, p, -(p - from).normalized(), 0.9)
			return
		if not pj.live(c):
			return
		var yn := (p - from).normalized()
		var duz := Vector3(yn.x, 0, yn.z).normalized()
		var at: Vector3 = pj.gp(p - duz * 0.5)
		var duvar := false                                                # duvara saplandıysa orada kalır, işaret de duvarın önündedir
		if p.y - at.y > 0.9:
			var dq := PhysicsRayQueryParameters3D.create(p - yn * 0.5, p + yn * 0.6, 1)
			duvar = not c.get_world_3d().direct_space_state.intersect_ray(dq).is_empty()   # PathJutsu düz Node: dünya atandan
		if not duvar:
			at = pj.gp(p)
		var k3 := N.kunai(1.25)
		pj.get_tree().current_scene.add_child(k3)
		if duvar:
			k3.global_position = p - yn * 0.12
			k3.look_at(p + yn, UP if absf(yn.y) < 0.95 else Vector3.RIGHT)
			at = Vector3(p.x, maxf(p.y - 0.9, at.y), p.z) - duz * 0.7
		else:
			k3.global_position = at + UP * 0.22 - yn * 0.05
			k3.look_at(k3.global_position + (yn * 0.55 + Vector3.DOWN).normalized(), UP)
		var b := k3.rotation                                              # saplanınca kısa titrer, yüzeye oturur
		var tk := k3.create_tween()
		for i in 4:
			tk.tween_property(k3, "rotation", b + Vector3(0.12, 0, 0.05) * (1.0 if i % 2 == 0 else -1.0) * (1.0 - i * 0.24), 0.035)
		tk.tween_property(k3, "rotation", b, 0.04)
		if duvar:
			N.kivil(pj, p, -yn, 0.7)
		else:
			N.muhur(pj, at + UP * 0.05, yn, 0.50, 0.5, true)
			Y._tas(pj, at, 4, 2.2, 0.05)
		var mk: Array = c.get_meta("hira_marks", [])   # kanon: mühür silinmez; yalnız altıncı kunai en eskisinin yerine geçer
		mk.append({"pos": at, "node": k3, "ic": PathJutsu.hira_ic()})
		while mk.size() > 5:
			var old: Dictionary = mk.pop_front()
			if old.get("node") != null and is_instance_valid(old["node"]):
				old["node"].queue_free()
		c.set_meta("hira_marks", mk))
	pr.spin = Vector3(0, 0, 26.0)
	_uc_izi(pj, pr, 0.95)
	Sfx.play("throw", c.global_position, 1.3)


static func _uc_izi(pj, pr: Node3D, dur: float) -> void:   # açık çizgi yalnız orta uçtan akar
	var kp := [pr]
	var H := []
	I.serit(pj, dur, 0.17, ALT, func(_u: float) -> Array:
		var x = VFX.canli(kp)
		if x != null:
			H.append(x.global_position - x.global_basis.z.normalized() * 0.26)
			if H.size() > 9:
				H.pop_front()
		elif H.size() > 0:
			H.pop_front()
		return H.duplicate() if H.size() > 2 else [])


# ------------------------------------------------------------------ 100 Hiraishingiri
static func _kilic(c: Node3D, dur: float, boy := 1.0) -> Node3D:   # oyundaki kılıç, elde
	var m = c.get("model")
	var k = m.hold_temp("kusanagi", dur, "Right") if m != null and m.has_method("hold_temp") else null
	return k


static func hiraishingiri(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 30.0)
	pj.busy(c, 0.5)
	if tt == null:
		return
	var KAL := {"RightUpperArm": Vector3(0.10, -0.85, 0.50), "RightLowerArm": Vector3(0.90, -0.30, 0.10)}
	var CEK := {"RightUpperArm": Vector3(-0.80, 0.10, 0.55), "RightLowerArm": Vector3(-0.95, 0.12, 0.15)}
	var KN := {"LeftUpperArm": Vector3(0.45, -0.85, 0.15), "LeftLowerArm": Vector3(-0.35, -0.55, 0.60)}
	J.poz(pj, c, 0.75, 0.08, [J.K(0.0, 0.40, 46, 14, KAL, KN, LG.LOW), J.K(0.07, 0.40, 46, 14, KAL, KN, LG.LOW), J.K(0.14, 0.34, -40, 8, CEK, J.C_L, LG.STEPIN), J.K(0.42, 0.32, -46, 6, CEK, J.C_L, LG.STEPIN), J.K(0.75, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	_kilic(c, 0.62)
	var start: Vector3 = c.global_position
	var away: Vector3 = tt.global_position - start
	away.y = 0.0
	var d: Vector3 = away.normalized() if away.length() > 0.05 else c.face_dir()
	var end: Vector3 = pj.gp(tt.global_position - d * 1.2)
	N.aci(pj, start + UP * 1.0, d, true, 0.9)                                  # içe bakan altın çentik kapanır
	_silinen(pj, c)
	_git(c, end, tt.global_position)
	if c is Player:
		c.combat.face_to(tt)
	N.ses(end)
	N.aci(pj, end + UP * 1.05 - d * 0.1, -d, false, 0.75)                       # ters çentikten kılıç çıkar
	pj.after(0.08, func():
		if pj.live(c):
			var hp: Vector3 = tt.global_position if pj.live(tt) else c.global_position + d * 1.2
			var ys: Vector3 = d.cross(UP).normalized()
			LazyFx.g("IntonV2").ciz(pj, hp + UP * 0.82 - ys * 1.35 - d * 0.35, hp + UP * 1.38 + ys * 1.45 - d * 0.35, 0.24, 0.36, [Color("8C6A2C"), Color("FFE9A8"), Color("FFFFFF")], 0.12)
			var hs: Array = pj.hit(c, hp + UP if pj.live(tt) else c.global_position, 1.6, pj.inf(c, "hiraishingiri", 1.7, {"knock": 8.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.1}))
			if not hs.is_empty():
				N.kivil(pj, hp + UP * 1.1 - d * 0.3, ys, 0.9))


# ------------------------------------------------------------------ 101 Hiraishin Ranbu
static func hiraishin_ranbu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.2)
	var list: Array = pj.enemies_near(c, c.global_position, 18.0)
	var tt = pj.tg(c, t, 18.0)
	if tt and not list.has(tt):
		list.push_front(tt)
	list = list.slice(0, 6)
	var start: Vector3 = c.global_position
	var A := {"RightUpperArm": Vector3(-0.90, 0.25, 0.10), "RightLowerArm": Vector3(-0.60, 0.55, 0.50)}
	var B := {"RightUpperArm": Vector3(0.05, 0.05, 0.99), "RightLowerArm": Vector3(0.70, -0.15, 0.68)}
	var KS := [J.K(0.0, 0.24, 40, 4, A, J.C_L, LG.SHIFT)]
	for k in list.size():                                                 # omuz çevirme, sonra her durakta karşı yönden savruş
		KS.append(J.K(0.1 + k * 0.16, 0.34, (38 if k % 2 == 0 else -38), 10, A if k % 2 == 0 else B, J.C_L, LG.STEPIN))
		KS.append(J.K(0.17 + k * 0.16, 0.36, (-34 if k % 2 == 0 else 34), 12, B if k % 2 == 0 else A, J.C_L, LG.STEPIN))
	KS.append(J.K(0.55 + list.size() * 0.16, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT))
	J.poz(pj, c, 0.55 + list.size() * 0.16, 0.17, KS)
	N.kunai_el(pj, c, 0.45 + list.size() * 0.16)
	for k in list.size():
		var kl := [list[k]]
		pj.after(0.1 + k * 0.16, func():
			var e = VFX.canli(kl)
			if not (pj.live(c) and pj.live(e)):
				return
			var prev: Vector3 = c.global_position
			var v: Vector3 = (e.global_position - prev) * Vector3(1, 0, 1)
			var d: Vector3 = v.normalized() if v.length() > 0.05 else c.face_dir()
			_kama(pj, prev + UP * 1.0, d, 0.0, 1.5, 0.16, ALT, 0.6)                        # önceki kama kapanır
			var to: Vector3 = pj.gp(e.global_position - d * 1.2)
			_git(c, to, e.global_position)
			N.ses(to, 0.7)
			var son: bool = k == list.size() - 1
			var eg: float = [0.9, -0.55, 1.45, -1.15, 0.35, -0.9][k]
			_kama(pj, e.global_position + UP * I.boy(e) * 0.58 - d * 0.45, d, eg, 3.6 if son else 2.1, 0.34 if son else 0.20, ALT, 1.25 if son else 1.0)
			N.kivil(pj, e.global_position + UP * 1.1, d, 0.9 if son else 0.6)
			e.take_hit(pj.inf(c, "hiraishin_ranbu", 0.9, {"knock": 6.0, "kind": "heavy", "bleed": 1.5})))
	pj.after(0.2 + list.size() * 0.16, func():
		if pj.live(c):
			N.aci(pj, c.global_position + UP, start - c.global_position, true, 0.7)
			_git(c, start)
			N.aci(pj, start + UP, c.face_dir(), false, 0.7))
	Sfx.play("blade", c.global_position, 1.3)


# ------------------------------------------------------------------ 102 Hiraishin: Ni no Dan
static func hiraishin_ni_no_dan(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 30.0)
	var KES := {"RightUpperArm": Vector3(-0.75, 0.55, 0.35), "RightLowerArm": Vector3(-0.35, 0.90, 0.25)}
	var KE2 := {"RightUpperArm": Vector3(0.15, -0.35, 0.92), "RightLowerArm": Vector3(0.65, -0.60, 0.45)}
	J.poz(pj, c, 1.15, 0.40, [J.K(0.0, 0.24, -30, -6, OMUZ, J.G_L, LG.SHIFT), J.K(0.07, 0.34, 24, 16, FIRLAT, J.C_L, LG.STEPIN), J.K(0.30, 0.26, 10, 6, FIRLAT, J.C_L, LG.STEPIN), J.K(0.36, 0.30, -34, -4, KES, J.C_L, LG.STEPIN), J.K(0.44, 0.44, 34, 22, KE2, J.C_L, LG.LOW), J.K(0.70, 0.40, 30, 16, KE2, J.C_L, LG.LOW), J.K(1.15, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var from: Vector3 = pj.hand_pos(c, true)
	var kun := N.kunai(1.25)
	var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 40.0, kun, pj.inf(c, "hiraishin_ni_no_dan", 0.3, {"knock": 1.0, "kind": "light"}), null, false, 0.9)
	pr.spin = Vector3(0, 0, 22.0)
	var kp := [pr]
	var son := [from]
	_koseler(pj, func() -> Vector3:                                              # sapta yanan küçük dörtgen
		var x = VFX.canli(kp)
		if x != null:
			son[0] = x.global_position + x.global_basis.z.normalized() * 0.16
		return son[0], Basis.IDENTITY.rotated(UP, c.facing if "facing" in c else 0.0), 0.34, 0.36, func(el: float, _i: int) -> float: return smoothstep(0.0, 0.05, el) * (1.0 + 0.15 * sin(el * 60.0)))
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var x = VFX.canli(kp)
		var dest: Vector3 = x.global_position if x != null else (tt.global_position if tt and pj.live(tt) else c.global_position + c.face_dir() * 10.0)
		var start: Vector3 = c.global_position
		var d := (dest - start) * Vector3(1, 0, 1)
		d = d.normalized() if d.length() > 0.05 else c.face_dir()
		var B := Basis(d.cross(UP).normalized(), UP, -d)
		_silinen(pj, c)
		_koseler(pj, func() -> Vector3: return start + UP * 0.95, B, 1.5, 0.24, func(el: float, _i: int) -> float: return smoothstep(0.0, 0.10, el) * (0.55 + 0.6 * el / 0.24) * (1.0 - smoothstep(0.15, 0.24, el)))      # ilk geçiş: dışa açılır
		_git(c, pj.gp(dest), tt.global_position if tt and pj.live(tt) else null)
		N.ses(c.global_position)
		N.muhur(pj, pj.gp(dest) + UP * 0.06, d, 0.5, 0.2, true)
		var kc := [c]
		var yer := func() -> Vector3:
			var y = VFX.canli(kc)
			return y.global_position + UP * 0.95 if y != null else dest
		_koseler(pj, yer, B, 1.5, 0.74, func(el: float, i: int) -> float:                 # dönüşte köşeler sırayla içeri katlanır
			return smoothstep(0.0, 0.07, el) * (1.0 - smoothstep(0.34 + 0.07 * i, 0.44 + 0.07 * i, el) * (1.0 if i < 3 else 0.62)) * (1.0 - smoothstep(0.66, 0.74, el)), func(el: float, i: int, o: Vector3) -> Array:
			if i < 3:
				return [o, 1.0]
			var q := smoothstep(0.42, 0.64, el)                                       # son köşe topukta kapanır
			var y = VFX.canli(kc)
			var h: Vector3 = y.global_position + UP * 0.12 - y.face_dir() * 0.18 if y != null else o
			return [o.lerp(h, q), 1.0])
		if tt and pj.live(tt):
			if c is Player:
				c.combat.face_to(tt)
			pj.after(0.06, func():
				if not pj.live(c) or not pj.live(tt):
					return
				var hp: Vector3 = tt.global_position + UP * I.boy(tt) * 0.58
				_kama(pj, hp - d * 0.4, d, -0.75, 2.4, 0.24)
				pj.hit(c, tt.global_position + UP, 2.0, pj.inf(c, "hiraishin_ni_no_dan", 1.8, {"knock": 10.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.1}))))


# ------------------------------------------------------------------ 103 Hiraishin no Jutsu
static func hiraishin_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var from: Vector3 = c.global_position
	var sec: Dictionary = PathJutsu.hira_sec(c, t)   # işaretli kişi ya da saplı kunai: hangisine bakıyorsan (işaretsize gidilmez)
	var tg = sec.get("tg")
	var A := {"RightUpperArm": Vector3(-0.25, -0.35, 0.90), "RightLowerArm": Vector3(0.35, 0.90, 0.25)}
	J.poz(pj, c, 0.55, 0.05, [J.K(0.0, 0.14, 0, 4, A, J.G_L, LG.FIGHT), J.K(0.06, 0.36, 14, 14, A, J.C_L, LG.STEPIN), J.K(0.30, 0.30, 8, 8, J.G_R, J.G_L, LG.STEPIN), J.K(0.55, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	_silinen(pj, c)
	if tg:
		var yn: Vector3 = (tg.global_position - from)
		var behind: Vector3 = tg.global_position + yn.normalized() * 1.6
		N.isaret(pj, tg, from, 0.35)                                             # seçilen mühür kısa çizgiyle cevap verir
		var ci: Vector3 = tg.global_position + UP * I.boy(tg) * 0.62
		LazyFx.g("IntonV2").ciz(pj, ci - UP * 0.28, ci + UP * 0.34, 0.16, 0.10, ALT)
		_git(c, Jutsu._ground(behind), tg.global_position)
		var dd: Vector3 = tg.global_position - c.global_position
		dd.y = 0.0
		dd = dd.normalized() if dd.length() > 0.02 else c.face_dir()
		if Combat.hostile(c, tg):
			tg.take_hit(Jutsu._inf(c, "hiraishin_no_jutsu", 1.6, {"knock": 10.0, "dir": dd, "attacker": c, "hitstop": 0.12}))
		_kama(pj, tg.global_position + UP * I.boy(tg) * 0.58 - dd * 0.4, dd, 1.1, 1.7, 0.20)
	else:
		var dir: Vector3 = Jutsu._aim_flat(c, t)
		# baktığın yöne en yakın saplı kunaine ışınlanırsın (kanon: işaretten işarete); kunai yoksa kısa sıçrama
		var mk: Vector3 = sec.get("pos", Vector3.INF)
		if mk != Vector3.INF:
			LazyFx.g("IntonV2").ciz(pj, mk + UP * 0.05, mk + UP * 0.6, 0.16, 0.10, ALT)
		if c is Player and mk != Vector3.INF and mk.distance_to(from) > 350.0:   # uzak işaret: çevresi yüklenir, sonra belirir
			var mn = c.get_tree().current_scene
			if mn.has_method("hira_git"):
				await mn.hira_git(mk + UP * 0.1)
				if not pj.live(c):
					return
		_git(c, mk + UP * 0.1 if mk != Vector3.INF else Jutsu._ground(c.global_position + dir * 18.0))
	_ayaktan(pj, c)
	_dik(pj, c.global_position, I.boy(c), 0.24)
	Sfx.play("whoosh", c.global_position, 1.8)


# ------------------------------------------------------------------ 104 Hiraishin Rasengan
## Küreye çapraz sarılı mavi lifler; dönüş fazı saatten gelir, ışınlanınca sıçramaz
static func _lifler(pj, c: Node3D, r: float, dur: float) -> void:
	var kc := [c]
	KB.teller(pj, dur, 4, func(k: int, el: float) -> Array:
		var x = VFX.canli(kc)
		if x == null:
			return []
		var fz := Combat.saat_ms() * 0.014
		var o: Vector3 = _ras_yer(x)
		var B := Basis.from_euler(Vector3(0.9 if k % 2 == 0 else -0.9, k * 0.8, 0.4 * k))
		var P := []
		for i in 15:
			var a := i / 14.0 * 3.9 + fz * (1.0 if k % 2 == 0 else -1.0) + k * 1.57
			P.append(o + B * Vector3(cos(a), 0.32 * sin(a * 2.0), sin(a)) * r * smoothstep(0.0, 0.2, el))
		return P, func(_k: int, s: float) -> float: return 0.020 * sin(clampf(s, 0.03, 0.97) * PI), KB.tel_m(MAV), Callable(), 1.0, 4)
	_suru(pj, _dort_ag(), ALT, 2, dur, func(i: int, el: float) -> Array:                  # dış kenarı kesen iki altın yansıma
		var x = VFX.canli(kc)
		if x == null:
			return SU._gizli()
		var a := Combat.saat_ms() * 0.009 + i * PI
		var fd: Vector3 = x.face_dir()
		var ys := fd.cross(UP)
		var n := ys * cos(a) + UP * sin(a)
		return [Transform3D(Basis((ys * -sin(a) + UP * cos(a)) * r * 0.9, -n * r * 0.55, fd), _ras_yer(x) + n * r * 1.12), 0.9, smoothstep(0.0, 0.15, el)])


static func _ras_yer(c: Node3D) -> Vector3:   # avucun önü (oyundaki kürenin oturduğu yer)
	var h := I.kemik(c, "RightHand", 0.7)
	var k := I.kemik(c, "RightLowerArm", 0.75)
	return h + (h - k).normalized() * 0.22


static func hiraishin_rasengan(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 30.0)
	pj.busy(c, 1.0)
	N.ras_el(pj, c, true, 0.55, 0.80)
	_lifler(pj, c, 0.30, 0.56)
	var TUT_ := {"RightUpperArm": Vector3(-0.60, -0.70, -0.10), "RightLowerArm": Vector3(-0.30, -0.20, 0.92)}
	var IT := {"RightUpperArm": Vector3(-0.08, 0.02, 1.0), "RightLowerArm": Vector3(0.02, 0.04, 1.0)}
	J.poz(pj, c, 1.25, 0.53, [J.K(0.0, 0.24, -20, 4, TUT_, J.G_L, LG.SHIFT), J.K(0.38, 0.42, -32, 10, TUT_, J.G_L, LG.LOW), J.K(0.46, 0.42, -20, 12, TUT_, J.C_L, LG.STEPIN), J.K(0.53, 0.40, 32, 20, IT, J.C_L, LG.STEPIN), J.K(0.85, 0.38, 28, 14, IT, J.C_L, LG.STEPIN), J.K(1.25, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("rasengan", c.global_position, 1.0)
	if tt == null:
		return
	pj.after(0.45, func():
		if not (pj.live(c) and pj.live(tt)):
			return
		var a: Vector3 = c.global_position
		var d: Vector3 = (tt.global_position - a) * Vector3(1, 0, 1)
		d = d.normalized() if d.length() > 0.05 else c.face_dir()
		N.aci(pj, a + UP, d, true, 0.9)
		_silinen(pj, c)
		N._boslukta(pj, c)                                                          # beden bir an yok, el ve küre önce görünür
		_git(c, pj.gp(tt.global_position + d * 1.3), tt.global_position)
		if c is Player:
			c.combat.face_to(tt)
		N.ses(c.global_position)
		N.aci(pj, c.global_position + UP * 1.35, d, false, 0.8)                         # altın köşe yeri söyler
		pj.after(0.08, func():
			if not (pj.live(c) and pj.live(tt)):
				return
			var at: Vector3 = tt.global_position + UP * I.boy(tt) * 0.56
			_spiral(pj, at + d * 0.42, -d, 1.55, 0.50)
			N.ras_vur(at, 0.9, -d)
			tt.take_hit(pj.inf(c, "hiraishin_rasengan", 3.0, {"knock": 26.0, "launch": 6.0, "kind": "heavy", "hitstop": 0.15}))
			pj.shake(0.8)
			Sfx.play("boom", at, 1.0, 0.7)))


## Yüzeye bastırılan lifler radyal spiral olarak açılır (z: yüzey dışına bakan vuruş yönü)
static func _spiral(pj, p: Vector3, z: Vector3, r: float, dur: float, kol := 7) -> void:
	var ys := z.cross(UP).normalized()
	var ust := ys.cross(z)
	KB.teller(pj, dur, kol, func(k: int, el: float) -> Array:
		var u1 := 1.0 - pow(1.0 - clampf(el / (dur * 0.42), 0.0, 1.0), 3.0)
		var u0 := smoothstep(dur * 0.38, dur, el)
		if u1 - u0 < 0.05:
			return []
		var P := []
		for i in 14:
			var s := lerpf(u0, u1, i / 13.0)
			var a := TAU * k / kol + s * 2.7 + 0.2 * sin(k * 4.0)
			P.append(p + (ys * cos(a) + ust * sin(a)) * s * r * (1.0 + 0.18 * sin(k * 2.3)) - z * 0.34 * s * s)
		return P, func(k: int, s: float) -> float: return 0.085 * (0.7 + 0.3 * sin(k * 1.9)) * sin(clampf(s * 0.92 + 0.06, 0.0, 1.0) * PI), KB.tel_m(MAV), Callable(), 0.45, 6)


# ------------------------------------------------------------------ 105 Hiraishin: Dōrai
const KIVRIM_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
instance uniform float ac = 0.0;
instance uniform float son = 0.0;
instance uniform float ters = 1.0;
varying vec2 q;
""" + I.GUR + """
void vertex() { q = UV * 2.0 - 1.0; }
void fragment() {
	float r = length(q), a = atan(q.y, q.x) * ters;
	if (r > 1.0) { discard; }
	float lr = log(max(r, 0.02));
	float el = TIME * 1.6;
	float kol = fract((a + lr * 2.3 + el) / 6.28318 * 3.0);                 // merkeze inen üç yazı kolu
	float ko = abs(kol - 0.5) * 2.0;
	float bx = (a * 0.6 - lr * 3.4 + el * 0.8) * 2.4;                         // kol boyunca düğüm düğüm harfler
	vec2 h = vec2(fract(bx), ko); float id = floor(bx) + floor((a + lr * 2.3 + el) / 6.28318 * 3.0) * 17.0;
	float r1 = ih(vec3(id, 1.0, 2.0)), r2 = ih(vec3(id, 5.0, 3.0));
	float hf = step(abs(h.x - 0.5), 0.34) * step(ko, 0.42);
	float cz = step(abs(h.x - 0.25 - 0.5 * r1), 0.09) + step(abs(ko - 0.38 * r2), 0.07) * step(abs(h.x - 0.5), 0.32) + step(abs(h.x - 0.72 + 0.4 * r2), 0.07) * step(ko, 0.25);
	float ince = smoothstep(0.55, 0.50, ko) * smoothstep(0.42, 0.10, r);         // ortadaki ince kıvrım
	float dug = smoothstep(ac * 1.15, ac * 1.15 - 0.08, r);                      // parmak önünden dışa yayılır
	float m = max(hf * min(cz, 1.0) * step(0.16, r), ince) * dug;
	m *= step(son * 1.05, 1.0 - r + 0.0001);
	if (m < 0.5) { discard; }
	vec3 c = mix(vec3(0.05, 0.03, 0.08), vec3(0.20, 0.12, 0.30), smoothstep(0.2, 0.9, r));
	c = mix(c, vec3(1.0, 0.80, 0.34), smoothstep(0.10, 0.03, abs(r - ac * 1.08)));    // yayılırken yazının ucu altın
	c = mix(c, vec3(0.75, 0.55, 0.95), smoothstep(0.16, 0.05, r));
	ALBEDO = c;
}
"""


static func _yazi(pj, p: Vector3, z: Vector3, r: float, ters: float) -> MeshInstance3D:
	var n: MeshInstance3D = I.mi(I.cached("hra_kare", func():
		var q: QuadMesh = QuadMesh.new()
		q.size = Vector2(2, 2)
		return q), I.cached("hra_kivrim_m", func():
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = Game.sh(KIVRIM_SH)
		return m))
	I.koy(pj, n, p)
	n.global_basis = Basis.looking_at(-z, UP if absf(z.normalized().y) < 0.95 else Vector3.RIGHT).scaled(Vector3.ONE * r)
	n.set_instance_shader_parameter("ters", ters)
	return n


static func hiraishin_dorai(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 26.0)
	pj.busy(c, 0.7)
	if tt == null:
		return
	var d: Vector3 = pj.fwd(c, t)
	var IS := {"RightUpperArm": Vector3(-0.20, 0.10, 0.97), "RightLowerArm": Vector3(0.05, 0.12, 0.99)}
	var KN := {"LeftUpperArm": Vector3(0.35, -0.60, 0.70), "LeftLowerArm": Vector3(-0.60, 0.55, 0.58)}
	J.poz(pj, c, 1.1, 0.2, [J.K(0.0, 0.18, 10, 0, J.C_R, KN, LG.FIGHT), J.K(0.10, 0.32, -14, 6, IS, KN, LG.STEPIN), J.K(0.62, 0.30, -14, 4, IS, KN, LG.STEPIN), J.K(1.1, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var by := I.boy(tt)
	var kt := [tt]
	var o: Vector3 = tt.global_position + UP * by * 0.55
	var kc := _yazi(pj, pj.hand_pos(c, true) + d * 0.35, -d, 0.45, 1.0)                 # parmak önündeki küçük mühür
	I.git(kc, "ac", 0.0, 1.0, 0.14)
	I.git(kc, "son", 0.0, 1.0, 0.25, 0.42)
	I.sil(kc, 0.70)
	var kh := _yazi(pj, o - d * 0.55, -d, 1.5 * by / 1.8, 1.0)
	I.git(kh, "ac", 0.0, 1.0, 0.18)
	I.git(kh, "son", 0.0, 1.0, 0.16, 0.30)
	I.sil(kh, 0.48)
	Sfx.play("seal", tt.global_position, 1.8, 0.6)
	var g: Node3D = null
	pj.after(0.10, func():                                                       # hedef merkezden geçen ince kıvrıma emilir
		var x = VFX.canli(kt)
		if x == null:
			return
		var gh: Node3D = I.kopya(pj, x, [Color("191022"), Color("4A3270"), Color("C9A4F0")], {"fade": 0.9})
		if gh == null:
			return
		var kg := [gh]
		var g0 := gh.global_position
		var tw := gh.create_tween()
		tw.tween_method(func(u: float):
			var y = VFX.canli(kg)
			if y != null:
				y.global_basis = Basis(d, u * u * 7.0) * Basis.from_scale(Vector3(1.0 - 0.95 * u, 1.0 - 0.80 * u, 1.0 - 0.95 * u))
				y.global_position = o + Basis(d, u * u * 7.0) * ((g0 - o) * (1.0 - u)) - d * 0.55 * u, 0.0, 1.0, 0.20).set_ease(Tween.EASE_IN)
		tw.tween_callback(gh.queue_free))
	pj.after(0.30, func():
		var x = VFX.canli(kt)
		if pj.live(x):
			var up: Vector3 = x.global_position + UP * 14.0
			x.global_position = up
			var kz := _yazi(pj, up + UP * (by * 0.5 + 0.7), Vector3.DOWN, 1.9 * by / 1.8, -1.0)       # gerçek çıkışta mühür ters açılır
			I.git(kz, "ac", 0.0, 1.0, 0.14)
			I.git(kz, "son", 0.0, 1.0, 0.30, 0.45)
			I.sil(kz, 0.78)
			var gh: Node3D = I.kopya(pj, x, [Color("191022"), Color("4A3270"), Color("C9A4F0")], {"fade": 0.85})
			if gh != null:
				gh.scale = Vector3(0.1, 0.4, 0.1)
				var tw := gh.create_tween()
				tw.tween_property(gh, "scale", Vector3.ONE, 0.10)
				tw.tween_callback(gh.queue_free)
			pj.st(x, "stun", 1.4)
			x.take_hit(pj.inf(c, "hiraishin_dorai", 1.6, {"knock": 0.0, "launch": -12.0, "kind": "heavy"})))


# ------------------------------------------------------------------ 106 Rasen Senkō Chō Rinbukō Sanshiki
static func rasen_senko_cho_rinbuko_sanshiki(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 1.8)
	var cen: Vector3 = pj.gp(tt.global_position if tt else c.global_position + c.face_dir() * 8.0)
	var IT := {"RightUpperArm": Vector3(-0.08, 0.02, 1.0), "RightLowerArm": Vector3(0.02, 0.04, 1.0)}
	var TU := {"RightUpperArm": Vector3(-0.60, -0.70, -0.10), "RightLowerArm": Vector3(-0.30, -0.20, 0.92)}
	var YEL := {"LeftUpperArm": Vector3(0.80, 0.30, 0.50), "LeftLowerArm": Vector3(0.50, 0.55, 0.66)}
	var KS := [J.K(0.0, 0.26, -34, -6, TU, J.C_L, LG.SHIFT), J.K(0.10, 0.34, 26, 12, TU, YEL, LG.STEPIN), J.K(0.36, 0.34, -20, 8, TU, J.C_L, LG.STEPIN)]
	for k in 6:
		KS.append(J.K(0.40 + k * 0.17, 0.40, -26, 10, TU, J.C_L, LG.STEPIN))
		KS.append(J.K(0.47 + k * 0.17, 0.42, 30, 18, IT, J.C_L, LG.STEPIN))
	KS.append(J.K(1.75, 0.34, 20, 8, IT, J.C_L, LG.STEPIN))
	KS.append(J.K(2.1, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT))
	J.poz(pj, c, 2.1, 0.47, KS)
	N.ras_el(pj, c, true, 0.5, 1.45)
	var spots := []
	for k in 6:
		var a := TAU * k / 6.0
		spots.append(pj.gp(cen + Vector3(cos(a), 0, sin(a)) * 5.0))
	var KU := []
	for k in 6:                                                             # altı kunai: kimi derine saplı, kimi havada asılı
		var pf: Vector3 = c.global_position + UP * 1.3
		var kn := N.kunai(1.25)
		pj.scene_add(kn, pf)
		var to: Vector3 = spots[k] + UP * [0.16, 1.05, 0.30, 0.75, 0.12, 1.30][k]
		kn.look_at(to, UP if absf((to - pf).normalized().y) < 0.95 else Vector3.RIGHT)
		KU.append([kn])
		var tw := kn.create_tween()
		tw.tween_property(kn, "global_position", to, 0.25 + k * 0.03)
		tw.tween_property(kn, "rotation:x", -1.15 - 0.12 * k, 0.05)
		tw.tween_interval(1.35)
		tw.tween_callback(kn.queue_free)
		_uc_izi(pj, kn, 0.40 + k * 0.03)
	Sfx.play("whoosh", c.global_position, 1.3)
	for k in 6:
		pj.after(0.4 + k * 0.17, func():
			if not pj.live(c):
				return
			var sp: Vector3 = spots[k]
			var ic: Vector3 = (cen - sp) * Vector3(1, 0, 1)
			ic = ic.normalized()
			_git(c, sp, cen)
			N.ses(sp, 0.8)
			var B := Basis(ic.cross(UP).normalized(), UP, -ic)
			_suru(pj, _dort_ag(), ALT, 1, 0.20, func(_i: int, el: float) -> Array:            # yalnız bir altın köşe
				var u := el / 0.20
				var s := 0.75 * smoothstep(0.0, 0.25, u) * (1.0 - smoothstep(0.55, 1.0, u))
				var w := 1.0 if k % 2 == 0 else -1.0
				return [Transform3D(Basis(-B.x * w * s, -B.y * s, B.z), sp + UP * 1.85 + B.x * w * 0.55), 0.9, 1.0])
			pj.after(0.05, func(): _spiral(pj, sp + UP * 1.1 + ic * 1.35, ic, 0.95, 0.26, 5))       # ve bir mavi spiral
			pj.hit(c, sp + UP + ic * 2.0, 3.0, pj.inf(c, "rasen_senko_cho_rinbuko_sanshiki", 0.35, {"knock": 4.0, "kind": "heavy", "hitstop": 0.03})))
	pj.after(0.4 + 6 * 0.17, func():
		if not pj.live(c):
			return
		_suru(pj, _yay_ag(), ALT, 6, 0.55, func(i: int, el: float) -> Array:                       # altı kısa yay dışa döner, orta açık
			var u := el / 0.55
			var e := 1.0 - pow(1.0 - u, 3.0)
			var a := TAU * i / 6.0 + 0.5 + e * 0.55
			var r := lerpf(2.6, 7.2, e)
			var o := cen + Vector3(cos(a), 0, sin(a)) * r + UP * (0.9 + 0.25 * sin(i * 2.0))
			var dx := Vector3(cos(a), 0.10, sin(a)).normalized()
			var s := 1.9 * (1.0 - 0.55 * smoothstep(0.4, 1.0, u))
			return [Transform3D(Basis(dx * s, Vector3(-sin(a), 0, cos(a)) * s * 1.3, UP * s), o), 0.9, 1.0 - smoothstep(0.45, 1.0, u)])
		for i in 6:
			pj.after(0.02 * i, func(): LazyFx.g("KapiV2")._alcak_toz(pj, pj.gp(cen + Vector3(cos(i * TAU / 6.0), 0, sin(i * TAU / 6.0)) * 5.2), 2, 1.0, 0.6))
		for e in pj.enemies_near(c, cen, 7.0):
			var away: Vector3 = (e.global_position - cen) * Vector3(1, 0, 1)
			e.take_hit(pj.inf(c, "rasen_senko_cho_rinbuko_sanshiki", 1.0, {"knock": 18.0, "launch": 5.0, "dir": away.normalized(), "kind": "heavy", "hitstop": 0.08}))
		Sfx.play("boom", cen, 0.9, 0.7)
		pj.shake(0.7))


static func _yay_ag() -> ArrayMesh:   # +X'e bombeli, Y boyunca uzanan, uçları sivri orak
	return _ag("yay", func(st):
		for i in 14:
			var F := []
			for q in 2:
				var a := lerpf(-1.05, 1.05, (i + q) / 14.0)
				var w := 0.16 * cos(a * 1.42)
				F.append([Vector3(cos(a) - 0.85 - w, sin(a) * 0.6, 0), Vector3(cos(a) - 0.85, sin(a) * 0.6, 0.0), Vector3(cos(a) - 0.85 + w * 0.35, sin(a) * 0.6, 0)])
			for k in 2:
				var e0 := 0.0 if k == 0 else 1.0
				_uclu(st, [[F[0][k], e0], [F[0][k + 1], 1.0 - e0], [F[1][k + 1], 1.0 - e0], [F[0][k], e0], [F[1][k + 1], 1.0 - e0], [F[1][k], e0]]))


# ================================================================== ŞİMŞEK
const YARIK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform float kirik = 0.0;              // 1: iz ortadan kırılır
uniform float el = 0.0;                 // 0..1
varying float al;
""" + I.GUR + """
void vertex() { al = COLOR.a; }
void fragment() {
	float y = UV.y * 2.0 - 1.0, s = UV.x;
	float f = floor(TIME * 26.0);
	float zz = (ih(vec3(floor(s * 17.0), f, 1.0)) - 0.5) * 0.42;
	float gen = sin(clamp(s, 0.01, 0.99) * 3.14159);
	float e = abs(y) / max(gen, 0.03);
	if (e > 1.0) { discard; }
	if (kirik > 0.5 && abs(s - 0.52 - zz * 0.12) < 0.05 + 0.34 * smoothstep(0.30, 1.0, el)) { discard; }
	float on = smoothstep(0.55, 0.15, el);                                   // parlak öz önce söner, koyu kuyruk kısa süre kalır
	vec3 c = mix(vec3(0.05, 0.07, 0.20), vec3(0.09, 0.16, 0.42), smoothstep(0.9, 0.5, e));
	c = mix(c, vec3(0.30, 0.62, 1.0) * 1.15, smoothstep(0.62, 0.45, abs(y - zz * 0.5)) * on);
	c = mix(c, vec3(0.97, 1.0, 1.0) * 1.3, smoothstep(0.24, 0.14, abs(y - zz * 0.5)) * on);
	float si = ivn(vec3(s * 18.0, y * 3.0, 4.0));
	if (si < smoothstep(0.55, 1.0, el)) { discard; }
	ALBEDO = c;
	ALPHA = al * (0.80 + 0.2 * on);
}
"""


static func _yarik(pj, P: Array, en: float, dur: float, kirik := 0.0) -> void:   # verilen yay boyunca şimşek yarığı
	var m := ShaderMaterial.new()
	m.shader = I.cached("hra_yarik", func():
		var s: Shader = Shader.new()
		s.code = Game.sh(YARIK_SH)
		return s)
	m.set_shader_parameter("kirik", kirik)
	var x := I.serit(pj, dur, en, SIM, func(u: float) -> Array:
		m.set_shader_parameter("el", u)
		var k := clampf(u / 0.14, 0.0, 1.0)
		var n := maxi(3, int(P.size() * k))
		return P.slice(0, n), {"incel": 0.0})
	x.material_override = m


static func _simdal(pj, p: Vector3, y: Vector3, L: float, dur := 0.22) -> void:   # kısa kırık çatal
	var yn := y.cross(UP)
	yn = yn.normalized() if yn.length() > 0.05 else Vector3.RIGHT
	var P := []
	for i in 7:
		var s := i / 6.0
		P.append(p + y * L * s + (yn * (1.0 if i % 2 == 0 else -1.0) * 0.16 + UP * randf_range(-0.08, 0.08)) * L * 0.5 * sin(s * PI + 0.2))
	_yarik(pj, P, 0.15, dur)


static func chidori_ranbu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.1)
	var tt = pj.tg(c, t, 10.0)
	var KA := {"RightUpperArm": Vector3(-0.75, 0.50, 0.10), "RightLowerArm": Vector3(-0.40, 0.85, 0.30)}
	var KB_ := {"RightUpperArm": Vector3(0.15, -0.20, 0.96), "RightLowerArm": Vector3(0.75, -0.45, 0.48)}
	var KC := {"RightUpperArm": Vector3(0.20, 0.30, 0.90), "RightLowerArm": Vector3(0.85, 0.40, 0.25)}
	var KD := {"RightUpperArm": Vector3(-0.80, -0.35, 0.45), "RightLowerArm": Vector3(-0.90, -0.30, 0.25)}
	var SR := [[KA, KB_, -34, 34], [KC, KD, 34, -34], [KD, KC, -38, 30], [KA, KB_, -20, 36], [KC, KD, 46, -50]]
	var KS := [J.K(0.0, 0.26, -30, -4, KA, J.G_L, LG.SHIFT)]
	for k in 5:
		KS.append(J.K(0.12 + k * 0.16, 0.34, SR[k][2], 4, SR[k][0], J.C_L, LG.STEPIN))
		KS.append(J.K(0.19 + k * 0.16, 0.38 + 0.03 * k, SR[k][3], 14, SR[k][1], J.C_L, LG.STEPIN))
	KS.append(J.K(1.05, 0.38, -46, 8, KD, J.C_L, LG.STEPIN))
	KS.append(J.K(1.4, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT))
	J.poz(pj, c, 1.4, 0.15, KS)
	var kl := _kilic(c, 1.15)
	if kl != null:                                                              # kabzadan uca yürüyen mavi yarık
		var kk := [kl]
		var x := I.serit(pj, 1.1, 0.12, SIM, func(u: float) -> Array:
			var q = VFX.canli(kk)
			if q == null:
				return []
			var on := clampf(u * 1.1 / 0.12, 0.0, 1.0)
			var P := []
			for i in 10:
				P.append(q.global_transform * Vector3(0, 0, lerpf(0.10, 0.10 + 1.02 * on, i / 9.0)))
			return P if on > 0.05 else [], {"incel": 0.3})
		var m := ShaderMaterial.new()
		m.shader = I.cached("hra_yarik", func():
			var s: Shader = Shader.new()
			s.code = Game.sh(YARIK_SH)
			return s)
		x.material_override = m
	pj._jump_at(c, tt, 0.3, 8.0)
	for k in 5:
		pj.after(0.15 + k * 0.16, func():
			if not pj.live(c):
				return
			var at: Vector3 = c.global_position + UP * 1.1
			var d: Vector3 = c.face_dir()
			var ys := d.cross(UP).normalized()
			var eg: float = [0.75, -0.35, 1.35, -1.05, 0.10][k]
			var yn := (ys * cos(eg) + UP * sin(eg)).normalized()
			var w := 1.0 if k % 2 == 0 else -1.0
			var r := 1.75 if k < 4 else 2.5
			var P := []
			for i in 22:
				var a := lerpf(-1.35, 1.35, i / 21.0) * w
				P.append(at + (d * cos(a) + yn * sin(a)) * r + UP * 0.05 * k)
			_yarik(pj, P, 0.42 if k < 4 else 0.62, 0.22 if k < 4 else 0.46, 1.0 if k == 4 else 0.0)
			for e in pj.hit(c, at + d * 1.3, 2.3, pj.inf(c, "chidori_ranbu", 0.6, {"knock": 4.0 + k * 2.0, "kind": "heavy", "element": "raiton", "stun": 0.2})):
				if is_instance_valid(e):
					_simdal(pj, e.global_position + UP * I.boy(e) * 0.6, (yn * w + d * 0.5).normalized(), 0.9 if k < 4 else 1.5))
	Sfx.play("chidori", c.global_position, 1.1)


const ONKAMA_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
instance uniform float fade = 1.0;
""" + I.GUR + """
void fragment() {
	float s = UV.y, a = UV.x;                          // s: 0 uç .. 1 arka
	float f = floor(TIME * 26.0);
	float n = ivn(vec3(a * 9.0, s * 5.0 - TIME * 9.0, 2.0));
	float dl = abs(fract(a * 5.0 + s * 0.8 + (ih(vec3(floor(s * 9.0), f, 1.0)) - 0.5) * 0.35) - 0.5);        // uçtan arkaya taranan kırık damarlar
	float d = smoothstep(0.13, 0.05, dl);
	float ke = smoothstep(0.55, 1.0, s);
	float m = max(d * (1.0 - ke * 0.6), smoothstep(0.24, 0.0, s));
	if (n * 0.9 + m * 0.7 < 0.40 + ke * 0.5 + (1.0 - fade)) { discard; }
	vec3 c = mix(vec3(0.05, 0.09, 0.27), vec3(0.20, 0.48, 1.0), smoothstep(0.35, 0.6, n * 0.6 + m * 0.5));
	c = mix(c, vec3(0.97, 1.0, 1.0) * 1.3, smoothstep(0.55, 0.9, m));
	ALBEDO = c;
	ALPHA = mix(0.55, 0.95, m) * fade;
}
"""


static func _onkama_ag() -> ArrayMesh:   # bedeni saran sivri ön kama: uç -Z, arkası açık
	return _ag("onkama", func(st):
		for i in 10:
			for j in 16:
				var F := func(a: int, b: int) -> void:
					var s := a / 10.0
					var an := TAU * b / 16.0
					var r := pow(s, 0.72)
					st.set_uv(Vector2(b / 16.0, s))
					st.add_vertex(Vector3(cos(an) * r * 0.62, sin(an) * r * 0.92, lerpf(-1.6, 1.0, s)))
				for w in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j], [i + 1, j + 1], [i, j + 1]]:
					F.call(w[0], w[1]))


static func chidori_jinrai(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	pj._rai_hand(c, 0.9)                                                  # avuçtaki Chidori oyundaki hâliyle
	var d: Vector3 = pj.fwd(c, t)
	var CZ := {"RightUpperArm": Vector3(-0.85, -0.05, -0.52), "RightLowerArm": Vector3(-0.80, -0.10, -0.58)}
	var UZ := {"RightUpperArm": Vector3(-0.15, 0.03, 0.99), "RightLowerArm": Vector3(0.0, 0.03, 1.0)}
	var AR := {"LeftUpperArm": Vector3(0.70, -0.30, -0.65), "LeftLowerArm": Vector3(0.60, -0.40, -0.70)}
	J.poz(pj, c, 1.2, 0.35, [J.K(0.0, 0.36, -46, 18, CZ, J.G_L, LG.LOW), J.K(0.28, 0.58, -56, 30, CZ, J.G_L, LG.LOW), J.K(0.36, 0.46, 52, 42, UZ, AR, LG.STEPIN), J.K(0.56, 0.52, 50, 34, UZ, AR, LG.STEPIN), J.K(0.85, 0.46, 34, 18, UZ, AR, LG.LOW), J.K(1.2, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var start: Vector3 = c.global_position
	var kc := [c]
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var end: Vector3 = pj.gp(start + d * 16.0)
		var ys := d.cross(UP).normalized()
		var hd: Array = Combat.hit_zone(c, start, d, 16.0, 12.0, 2.0, pj.inf(c, "chidori_jinrai", 2.4, {"knock": 14.0, "kind": "heavy", "element": "raiton", "stun": 0.8, "hitstop": 0.1}))
		var GEC := {}
		var kama: MeshInstance3D = I.mi(_onkama_ag(), I.cached("hra_onkama_m", func():
			var m := ShaderMaterial.new()
			m.shader = Shader.new()
			m.shader.code = Game.sh(ONKAMA_SH)
			return m))
		I.koy(pj, kama, start)
		kama.global_basis = Basis.looking_at(d, UP) * Basis.from_scale(Vector3(1.0, 1.0, 1.35))
		var kk := [kama]
		var tw := kama.create_tween()
		tw.tween_method(func(el: float):
			var y = VFX.canli(kk)
			var x = VFX.canli(kc)
			var u := clampf(el / 0.13, 0.0, 1.0)
			var p := start.lerp(end, u)
			p.y = lerpf(start.y, end.y, u)
			p = pj.gp(p + UP * 0.8) if u < 1.0 else end
			if x != null and el <= 0.15:
				_git(x, p)
			if y != null:
				y.global_position = p + UP * 1.0 + d * 0.35
				y.set_instance_shader_parameter("fade", 1.0 - smoothstep(0.16, 0.34, el))
			for i in hd.size():                                                    # geçilen her hedefte raydan yana çatal
				var e = hd[i]
				if GEC.has(i) or not is_instance_valid(e):
					continue
				if (e.global_position - start).dot(d) <= (p - start).dot(d) + 0.4:
					GEC[i] = true
					var h: Vector3 = e.global_position + UP * I.boy(e) * 0.55
					var w := 1.0 if (e.global_position - start).dot(ys) >= 0.0 else -1.0
					_simdal(pj, h, (ys * w + UP * 0.3 + d * 0.4).normalized(), 1.8, 0.34)
					_simdal(pj, h, (-ys * w * 0.5 + UP * 0.8 + d * 0.2).normalized(), 1.0, 0.26), 0.0, 0.34, 0.34)
		tw.tween_callback(kama.queue_free)
		for w in [-1.0, 1.0]:                                                     # geride iki kesik ray; duruşta daralır
			for pr in 4:
				var a0: float = [0.02, 0.27, 0.50, 0.76][pr] + (0.05 if w > 0 else 0.0)
				var a1: float = a0 + [0.19, 0.16, 0.20, 0.17][pr]
				pj.after(0.13 * a0 + 0.01, func():
					var m := ShaderMaterial.new()
					m.shader = I.cached("hra_yarik", func():
						var s: Shader = Shader.new()
						s.code = Game.sh(YARIK_SH)
						return s)
					var x := I.serit(pj, 0.55, 0.20, SIM, func(u: float) -> Array:
						m.set_shader_parameter("el", u)
						var ic := lerpf(0.52, 0.10, smoothstep(0.25, 1.0, u))
						var P := []
						for i in 9:
							var s := lerpf(a0, a1, i / 8.0)
							P.append(pj.gp(start + d * 16.0 * s) + ys * w * ic + UP * (0.42 + 0.10 * sin(s * 40.0)))
						return P)
					x.material_override = m)
		J.catlak(pj, end, 2.6, 2.4, 0.0)
		LazyFx.g("KapiV2")._alcak_toz(pj, end, 6, 1.6, 0.7)
		pj.shake(0.7))
	Sfx.play("chidori", c.global_position, 0.9)


# ================================================================== JASHIN
# ------------------------------------------------------------------ 115 Sanjin no Ōgama
static func jashin_sanjin_kama(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 22.0)
	var AR := {"RightUpperArm": Vector3(-0.70, 0.55, -0.45), "RightLowerArm": Vector3(-0.10, 0.75, -0.65)}
	var AT := {"RightUpperArm": Vector3(-0.05, 0.10, 0.99), "RightLowerArm": Vector3(0.45, -0.20, 0.87)}
	var CE := {"RightUpperArm": Vector3(-0.60, -0.30, 0.20), "RightLowerArm": Vector3(-0.30, 0.10, 0.95)}
	J.poz(pj, c, 1.35, 0.03, [J.K(0.0, 0.28, -44, -10, AR, J.G_L, LG.SHIFT), J.K(0.09, 0.42, 36, 26, AT, J.C_L, LG.STEPIN), J.K(0.48, 0.38, 30, 16, AT, J.C_L, LG.STEPIN), J.K(0.66, 0.48, -36, -14, CE, J.G_L, LG.LOW), J.K(1.0, 0.36, -28, -8, CE, J.G_L, LG.LOW), J.K(1.35, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var from: Vector3 = pj.hand_pos(c, true)
	var d: Vector3 = pj.aim_at(c, tt, from)
	var S := {"son": from, "geri": -1.0, "isabet": false, "t": 0.0}
	var kc := [c]
	var sc: Node3D = pj._tri_scythe()
	var pr = pj.shot(c, from, d, 30.0, sc, pj.inf(c, "jashin_sanjin_kama", 1.4, {"knock": 6.0, "kind": "heavy", "bleed": 4.0}), tt, false, 0.8, func(p: Vector3, h):
		S["son"] = p
		if h and is_instance_valid(h):
			h.set_meta("jashin_kan", Time.get_ticks_msec())   # tırpandaki kan: lanet ayini için
			S["isabet"] = true
			_kan(pj, p, d, 7)
			for i in 3:                                                     # üç ağızdan üç basamaklı kesik
				_kama(pj, p + UP * (0.28 - 0.26 * i) - d * 0.35, d, 1.35 + 0.08 * i, 1.7 - 0.25 * i, 0.30, KAN, 0.7)
		if h and pj.live(h) and pj.live(c):
			var tw: Tween = h.create_tween()
			tw.tween_property(h, "global_position", pj.gp(c.global_position + c.face_dir() * 2.5), 0.4))
	pr.spin = Vector3(0, 0, 18.0)
	var kp := [pr]
	var geri: Node3D = pj._tri_scythe()                                          # geri dönen aynı tırpan
	pj.scene_add(geri, from)
	geri.visible = false
	var kg := [geri]
	var ys := d.cross(UP).normalized()
	var tw := geri.create_tween()
	tw.tween_method(func(el: float):
		S["t"] = el
		var x = VFX.canli(kp)
		var g = VFX.canli(kg)
		var y = VFX.canli(kc)
		if x != null:
			S["son"] = x.global_position
		elif S["geri"] < 0.0:
			S["geri"] = el
			S["uc"] = S["son"]
		if S["geri"] >= 0.0 and g != null and y != null:
			var u := clampf((el - float(S["geri"]) - 0.06) / 0.38, 0.0, 1.0)
			var ev: Vector3 = pj.hand_pos(y, true)
			g.visible = u < 1.0
			S["son"] = (S["uc"] as Vector3).lerp(ev, u * u) + ys * 0.8 * sin(u * PI)
			g.global_position = S["son"]
			g.global_basis = Basis.looking_at(d, UP) * Basis(Vector3.BACK, -el * 16.0), 0.0, 1.35, 1.35)
	tw.tween_callback(geri.queue_free)
	KB.teller(pj, 1.30, 1, func(_k: int, el: float) -> Array:                         # sarkan koyu kablo; isabette gerilir
		var y = VFX.canli(kc)
		if y == null or (S["geri"] >= 0.0 and el > float(S["geri"]) + 0.42):
			return []
		var a: Vector3 = pj.hand_pos(y, true)
		var b: Vector3 = S["son"]
		var L := a.distance_to(b)
		if L < 0.4:
			return []
		var ge := 0.0 if S["geri"] < 0.0 else (exp(-(el - float(S["geri"])) * 3.0) if S["isabet"] else 0.0)
		var P := SU._sark(a, b, L * 0.10 * (1.0 - ge), 18)
		for i in P.size():
			P[i] += ys * 0.10 * sin(i * 1.1 - el * 24.0) * (1.0 - ge)
		return P, func(_k: int, _s: float) -> float: return 0.020, KB.tel_m(KARA), Callable(), 1.0, 5)
	_suru(pj, _yay_ag(), KAN, 3, 1.30, func(i: int, el: float) -> Array:               # üç ayrı kızıl hilal; dönüşte ters kapanır
		var p: Vector3 = S["son"]
		var gr: float = S["geri"]
		var y = VFX.canli(kc)
		if y == null or (gr >= 0.0 and el > gr + 0.44):
			return SU._gizli()
		var w := 1.0 if gr < 0.0 else -1.0
		var a := el * 18.0 * w + i * 0.42
		var n := ys * cos(a) + UP * sin(a)
		var tg := (ys * -sin(a) + UP * cos(a)) * w
		var kp2 := 1.0 if gr < 0.0 else 1.0 - smoothstep(gr + 0.12, gr + 0.42, el)
		var s := (1.55 - 0.30 * i) * smoothstep(0.0, 0.10, el) * kp2
		return [Transform3D(Basis(n * s, tg * s * 1.35, d * s), p + n * (0.95 - 0.27 * i) - d * (0.30 + 0.38 * i) * w), 0.9, 0.95])
	Sfx.play("blade", c.global_position, 0.8)


static func _kan(pj, p: Vector3, d: Vector3, n: int) -> void:   # birkaç iri koyu damla
	var T := range(n).map(func(_i): return (d * 0.4 + Vector3(randf_range(-1, 1), randf_range(0.0, 1.0), randf_range(-1, 1))).normalized() * randf_range(2.0, 4.5))
	KB._damlalar(pj, [Color("2E040A"), Color("9C1424"), Color("F28A80")], n, 0.55, func(i: int, el: float) -> Array:
		var v: Vector3 = T[i]
		return [Transform3D(KB._yb(v + Vector3.DOWN * 12.0 * el, Vector3.RIGHT) * Basis.from_scale(Vector3(0.07, 0.12, 0.07) * (1.0 - el * 1.4)), p + v * el + Vector3.DOWN * 6.0 * el * el), 0.5, 1.0])


# ------------------------------------------------------------------ 116 Jashin: Kaeri Yari
const KAZIK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
varying vec3 wn;
void vertex() { wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float is = dot(normalize(wn) * (FRONT_FACING ? 1.0 : -1.0), normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.5;
	vec3 c = mix(vec3(0.035, 0.032, 0.045), vec3(0.10, 0.095, 0.125), hd_sm(0.35, 0.42, is));       // her yüz tek ton
	c = mix(c, vec3(0.30, 0.29, 0.36), hd_sm(0.66, 0.72, is));
	c = mix(c, vec3(0.62, 0.60, 0.68), hd_sm(0.88, 0.92, is));
	ALBEDO = c;
}
"""


static func _kazik_ag() -> ArrayMesh:   # altı yüzlü, üç boğumlu, ucu iğne; +Y'ye 1 m
	return _ag("kazik", func(st):
		var R := [[0.0, 0.030], [0.34, 0.026], [0.35, 0.034], [0.37, 0.022], [0.68, 0.018], [0.69, 0.025], [0.71, 0.014], [1.0, 0.0008]]
		for i in R.size() - 1:
			for j in 6:
				var a := TAU * j / 6.0
				var b := TAU * (j + 1) / 6.0
				var p := func(q: int, w: float) -> Vector3: return Vector3(cos(w) * R[q][1], R[q][0], sin(w) * R[q][1])
				var V := [p.call(i, a), p.call(i, b), p.call(i + 1, b), p.call(i, a), p.call(i + 1, b), p.call(i + 1, a)]
				var no := Vector3(cos((a + b) * 0.5), 0.15, sin((a + b) * 0.5)).normalized()
				for v in V:
					st.set_normal(no)
					st.add_vertex(v))


static func jashin_kazik(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 18.0)
	var GER := {"RightUpperArm": Vector3(-0.65, -0.55, -0.50), "RightLowerArm": Vector3(-0.15, -0.10, 0.98)}
	var UZ := {"RightUpperArm": Vector3(-0.10, 0.02, 0.99), "RightLowerArm": Vector3(0.0, 0.02, 1.0)}
	J.poz(pj, c, 1.3, 0.03, [J.K(0.0, 0.26, -26, 0, GER, J.G_L, LG.SHIFT), J.K(0.07, 0.34, 28, 18, UZ, J.C_L, LG.STEPIN), J.K(0.60, 0.32, 24, 12, UZ, J.C_L, LG.STEPIN), J.K(0.90, 0.22, -16, -4, GER, J.G_L, LG.FIGHT), J.K(1.3, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var from: Vector3 = pj.hand_pos(c, true)
	var S := {"uc": from, "geri": -1.0, "kan": false}
	var kc := [c]
	var bos := Node3D.new()                                                    # mermi görünmez; kazığın ucu onu izler
	var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 40.0, bos, pj.inf(c, "jashin_kazik", 1.0, {"knock": 2.0, "kind": "heavy", "bleed": 3.0}), tt, false, 0.6, func(p: Vector3, h):
		S["uc"] = p
		if h and pj.live(h):
			h.set_meta("jashin_kan", Time.get_ticks_msec())
			pj.st(h, "marked", 10.0)
			S["kan"] = true
			_kan(pj, p, (p - from).normalized(), 4))
	var kp := [pr]
	var x: MeshInstance3D = I.mi(_kazik_ag(), I.cached("hra_kazik_m", func():
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = Game.sh(KAZIK_SH)
		return m))
	pj.scene_add(x, from)
	x.extra_cull_margin = 20.0
	var dm := _suru_dugum(pj)
	var kx := [x]
	var kd := [dm]
	var tw := x.create_tween()
	tw.tween_method(func(el: float):
		var k = VFX.canli(kx)
		var y = VFX.canli(kc)
		var q = VFX.canli(kp)
		if k == null or y == null:
			return
		if q != null:
			S["uc"] = q.global_position
		elif S["geri"] < 0.0:
			S["geri"] = el
		var o := I.kemik(y, "RightHand", 0.7)
		var dr := I.kemik(y, "RightLowerArm", 0.75)
		var a := o.lerp(dr, 0.45) - UP * 0.045                                    # kolun altından
		var u := 0.0 if S["geri"] < 0.0 else smoothstep(0.10, 0.50, el - float(S["geri"]))
		var b: Vector3 = (S["uc"] as Vector3).lerp(o + (o - dr).normalized() * 0.10, u)
		var v := b - a
		var L := maxf(v.length(), 0.10)
		k.global_position = a
		k.global_basis = KB._yb(v, UP) * Basis.from_scale(Vector3(1.35, L, 1.35))
		k.visible = u < 0.99
		var m = VFX.canli(kd)
		if m != null:                                                              # kırmızı damga uçtan bileğe yürür
			m.visible = S["kan"] and el < float(S["geri"]) + 0.85
			var g: float = clampf((el - float(S["geri"]) - 0.10) / 0.50, 0.0, 1.0)
			m.global_position = a.lerp(b, lerpf(0.96, 0.0, g)) if g < 1.0 else o
			m.global_basis = KB._yb(v, UP) * Basis(UP, el * 3.0) * Basis.from_scale(Vector3.ONE * (0.11 if g < 1.0 else 0.11 * (1.0 + 2.0 * (el - float(S["geri"]) - 0.6)))), 0.0, 1.45, 1.45)
	tw.tween_callback(func():
		x.queue_free()
		if is_instance_valid(dm):
			dm.queue_free())
	Sfx.play("throw_kunai", c.global_position, 0.9)


static func _suru_dugum(pj) -> MeshInstance3D:   # kan damgası: kazığı saran kısa, bir ucu akan halka
	var m := _ag("damga", func(st):
		for i in 20:
			var F := []
			for q in 2:
				var a := (i + q) / 20.0 * 5.4
				var h := 0.55 * (0.45 + 0.55 * sin((i + q) / 20.0 * PI)) + 0.5 * maxf(0.0, sin(a * 1.4 - 1.0)) * 0.7
				F.append([Vector3(cos(a), 0.35, sin(a)) * Vector3(0.42, 1, 0.42), Vector3(cos(a), 0.35 - h, sin(a)) * Vector3(0.42, 1, 0.42)])
			_uclu(st, [[F[0][0], 0.9], [F[0][1], 0.2], [F[1][1], 0.2], [F[0][0], 0.9], [F[1][1], 0.2], [F[1][0], 0.9]]))
	var x: MeshInstance3D = I.mi(m, I.cached("hra_damga_m", func(): return Y._mal(DUZ_SH.replace("al = COLOR.a; ton = COLOR.r;", "al = 1.0; ton = 1.0;"), "hra_damga", KAN)))
	pj.get_tree().current_scene.add_child(x)
	x.visible = false
	return x


# ------------------------------------------------------------------ 117 Jashin: Chi no Chikai
const OLUM_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.05);
uniform vec3 c1 : source_color = vec3(0.8);
uniform vec3 c2 : source_color = vec3(1.0);
uniform float bas = 0.0;
uniform float kap = 0.0;
uniform float can = 0.0;             // can dönüşü: yalnız çizgiler içeri parlar
""" + I.GUR + YB.YOL + """
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 w = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float u, par; vec2 q;
	if (!yol(w, u, q, par)) { discard; }
	float dl = ivn(w * 21.0);
	vec3 g = (k[1] * vec4(w, 1.0)).xyz;
	float hal = par == 1.0 || par == 0.0 ? abs(g.y - 0.165) : 9.0;                       // boyunda koyu halka: ilk beliren
	float yay = smoothstep(u * 0.9 - 0.02, u * 0.9 + 0.10, bas * 1.25 - 0.18 + (dl - 0.5) * 0.12);
	float vr = max(yay, step(hal, 0.022) * step(0.02, bas));
	float coz = smoothstep(0.0, 0.35, kap * 1.45 - abs(u - 0.30) * 1.1 - dl * 0.25);          // omuzdan çözülür
	if (vr < 0.5 || coz > 0.5) { discard; }
	float ci = 0.0;
	if (par == 1.0) {                                                                       // kaburga şeritleri ve göğüs kemiği
		float ax = abs(g.x);
		float ry = g.y + ax * 0.55 - 0.10;
		float rb = abs(fract(ry / 0.062) - 0.5) * 0.062;
		ci = step(rb, 0.0105 * smoothstep(0.23, 0.05, ax) + 0.002) * step(0.028, ax) * step(g.y, 0.12) * step(-0.26, g.y);
		ci = max(ci, step(ax, 0.011 + 0.004 * sin(g.y * 60.0)) * step(g.y, 0.13));
	} else if (par == 0.0) {                                                                // yüz: göz altından inen iki diken, çene çizgisi
		vec3 h = (k[0] * vec4(w, 1.0)).xyz;
		float ax = abs(h.x);
		ci = step(abs(ax - 0.040 - (0.06 - h.y) * 0.10), 0.0065 * smoothstep(-0.05, 0.05, h.y)) * step(h.y, 0.055) * step(0.0, h.z);
		ci = max(ci, step(abs(h.y + 0.035 - ax * 0.35), 0.0045) * step(0.0, h.z) * step(ax, 0.075));
	} else {                                                                                // kol: bir uzun kemik, eklemde çift bilezik
		float a = q.y / 0.050;
		ci = step(abs(a) , 0.17 + 0.10 * cos(q.x * 24.0)) * step(0.02, q.x);
		float e = abs(fract(q.x / 0.13) - 0.5) * 0.13;
		ci = max(ci, step(e, 0.0050));
		ci = max(ci, step(abs(e - 0.016), 0.0026));
	}
	float is = dot(n, normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.5;
	vec3 ka = mix(vec3(0.028, 0.026, 0.034), vec3(0.085, 0.08, 0.10), smoothstep(0.5, 0.62, is));       // mat siyah, iki ton
	vec3 fi = mix(c1 * 0.72, c1, smoothstep(0.42, 0.52, is));
	fi = mix(fi, c2, smoothstep(0.72, 0.80, is));
	fi = mix(fi, vec3(1.0, 0.30, 0.26) * 1.25, can * smoothstep(0.0, 0.25, sin(u * 16.0 + can * 7.0) * 0.5 + 0.5));   // içeri akan kızıl
	ALBEDO = mix(ka, fi, ci);
}
"""


static func jashin_ketsueki(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	var IC := {"RightUpperArm": Vector3(-0.35, -0.10, 0.93), "RightLowerArm": Vector3(0.62, 0.72, 0.10)}
	var AC_R := {"RightUpperArm": Vector3(-0.85, -0.45, -0.20), "RightLowerArm": Vector3(-0.60, -0.70, 0.30)}
	var AC_L := {"LeftUpperArm": Vector3(0.85, -0.45, -0.20), "LeftLowerArm": Vector3(0.60, -0.70, 0.30)}
	J.poz(pj, c, 1.3, 0.3, [J.K(0.0, 0.14, 0, -4, IC, J.G_L, LG.FIGHT), J.K(0.16, 0.14, 6, -16, IC, J.G_L, LG.FIGHT), J.K(0.34, 0.40, 0, 26, IC, AC_L, LG.LOW), J.K(0.58, 0.18, 0, -18, AC_R, AC_L, LG.FIGHT), J.K(1.0, 0.18, 0, -14, AC_R, AC_L, LG.FIGHT), J.K(1.3, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	if c is Player:
		Buffs.add("kan_yemini", 10.0, {"melee": 1.2, "lifesteal": 0.2, "_name": "Kan Yemini", "_desc": "vuruşlar kanatır ve can çalar"})
	var ms: ShaderMaterial = YB._golge(OLUM_SH, "hra_olum", FIL)
	var kc := [c]
	var S := {"hp": float(c.hp) if c.get("hp") != null else 0.0, "an": -9.0}
	YB._giy(pj, c, ms, 10.0, 0.75, 0.8, func() -> bool: return pj.live(VFX.canli(kc)), func(el: float, m: ShaderMaterial):
		var x = VFX.canli(kc)
		if x == null or x.get("hp") == null:
			return
		if float(x.hp) > float(S["hp"]) + 0.6 and el - float(S["an"]) > 0.25:
			S["an"] = el
		S["hp"] = float(x.hp)
		m.set_shader_parameter("can", exp(-(el - float(S["an"])) * 3.2) if el - float(S["an"]) < 2.0 else 0.0))
	Sfx.play("genjutsu", c.global_position, 0.6)


# ------------------------------------------------------------------ 119 Jashin: Fujimi
static func _levha_ag() -> ArrayMesh:   # ince, kenarı çentikli koyu levha (XY)
	return _ag("levha", func(st):
		var K := [Vector3(-0.42, -0.50, 0), Vector3(0.10, -0.56, 0.03), Vector3(0.46, -0.30, 0), Vector3(0.34, -0.04, 0), Vector3(0.50, 0.22, 0), Vector3(0.12, 0.56, 0.03), Vector3(-0.30, 0.46, 0), Vector3(-0.24, 0.10, 0), Vector3(-0.50, -0.12, 0)]
		for i in K.size():
			_uclu(st, [[Vector3(0, 0, 0.09), 0.10], [K[i], 0.62], [K[(i + 1) % K.size()], 0.62]]))


const LEVHA_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
varying float al;
varying float vur;
varying vec3 wn;
void vertex() { al = COLOR.a; vur = COLOR.r; wn = (MODEL_MATRIX * vec4(normalize(vec3(VERTEX.xy * 0.9, 1.0)), 0.0)).xyz; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	{ hd_k *= (hd_ken((al) - (0.02))); }
	float is = dot(normalize(wn), normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.5;
	vec3 c = mix(vec3(0.045, 0.035, 0.055), vec3(0.13, 0.10, 0.15), hd_sm(0.40, 0.50, is));
	c = mix(c, vec3(0.34, 0.28, 0.36), hd_sm(0.80, 0.86, is));
	c = mix(c, mix(vec3(0.42, 0.06, 0.09), vec3(1.0, 0.93, 0.86), vur), hd_sm(0.50, 0.57, UV.y));      // ince kenar: koyu kızıl, vuruşta beyaz
	ALBEDO = c;
	if (hd_k < 0.5) { discard; }
}
"""


static func jashin_fumetsu(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	var DUA_R := {"RightUpperArm": Vector3(-0.35, -0.60, 0.70), "RightLowerArm": Vector3(0.66, 0.62, 0.42)}
	var DUA_L := {"LeftUpperArm": Vector3(0.35, -0.60, 0.70), "LeftLowerArm": Vector3(-0.66, 0.62, 0.42)}
	J.poz(pj, c, 1.1, 0.3, [J.K(0.0, 0.14, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.14, 0.24, 0, 18, DUA_R, DUA_L, LG.FIGHT), J.K(0.55, 0.20, 0, -8, DUA_R, DUA_L, LG.FIGHT), J.K(1.1, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	if c is Player:
		Buffs.add("fumetsu", 8.0, {"armor": 0.3, "_name": "Ölümsüz Beden", "_desc": "canın 1'in altına inmez"})
	var kc := [c]
	var S := {"hp": float(c.hp) if c.get("hp") != null else 0.0, "an": -9.0, "t": 0.0}
	pj.every(8.0, 0.05, func(_i, _k):
		var x: Node3D = VFX.canli(kc)
		if not pj.live(x) or x.get("hp") == null:
			return
		if float(x.hp) < float(S["hp"]) - 0.4 and float(S["t"]) - float(S["an"]) > 0.18:       # gelen vuruş: levhalar kenetlenir
			S["an"] = S["t"]
			Sfx.play("clink", x.global_position, 0.7, 0.5)
		if x.hp < 1.0:
			x.hp = 1.0
		S["hp"] = float(x.hp), Callable())
	var by := I.boy(c)
	var lv: MultiMeshInstance3D = I.suru(pj, _levha_ag(), KARA, 18, 8.0, func(i: int, u: float) -> Array:
		var x = VFX.canli(kc)
		if x == null or not pj.live(x):
			return SU._gizli()
		var el := u * 8.0
		if i == 0:
			S["t"] = el
		var z: float = el - float(S["an"])
		var kn := (smoothstep(0.0, 0.05, z) * (1.0 - smoothstep(0.22, 0.50, z))) if z < 0.6 else 0.0
		var r := i / 6                                                            # üç kuşak
		var w := 1.0 if r % 2 == 0 else -1.0
		var a: float = TAU * (i % 6 + 0.5 * (r % 2)) / 6.0 + el * 0.55 * w * (1.0 - kn)
		var ac := smoothstep(0.10 + 0.03 * i, 0.38 + 0.03 * i, el) * (1.0 - smoothstep(7.35 + 0.03 * i, 7.6 + 0.03 * i, el))
		var dv := Vector3(cos(a), 0, sin(a))
		var rr := lerpf(0.70, 0.44, kn) * by / 1.8 + (1.0 - ac) * 0.35
		var B := Basis(UP.cross(dv).normalized(), UP, dv) * Basis(Vector3.BACK, 0.35 * w * (1.0 - kn)) * Basis(Vector3.RIGHT, -0.22 * (1.0 - kn))
		var s := lerpf(0.34, 0.50, kn) * by / 1.8
		return [Transform3D(B * Basis.from_scale(Vector3(s, s * 1.25, s) * maxf(ac, 0.001)), x.global_position + dv * rr + UP * (0.42 + 0.50 * r + 0.03 * sin(el * 2.0 + i)) * by / 1.8), kn, ac])
	lv.material_override = I.cached("hra_levha_m", func(): return Y._mal(LEVHA_SH, "hra_levha", KARA))
	# göğüste daralan beyaz kilit
	_suru(pj, _dort_ag(), FIL, 4, 8.0, func(i: int, el: float) -> Array:
		var x = VFX.canli(kc)
		if x == null or not pj.live(x):
			return SU._gizli()
		var fd: Vector3 = x.face_dir()
		var ys := fd.cross(UP)
		var o := I.kemik(x, "UpperChest", 0.74) + fd * 0.175 * by / 1.8 + UP * 0.02
		var da := lerpf(0.42, 0.060, smoothstep(0.0, 0.32, el))
		var so := 1.0 - smoothstep(7.7, 7.95, el)
		var q := i * PI * 0.5 + PI * 0.25 + (1.0 - smoothstep(0.0, 0.32, el)) * 1.2
		var n := ys * cos(q) + UP * sin(q)
		var t2 := ys * -sin(q) + UP * cos(q)
		var s := (0.085 + 0.10 * (1.0 - smoothstep(0.0, 0.32, el))) * so
		return [Transform3D(Basis((-n + t2).normalized() * s, (-n - t2).normalized() * s, fd), o + n * da), 0.9, so])
	Sfx.play("genjutsu", c.global_position, 0.4)


# ------------------------------------------------------------------ 120 Jashin: Ikenie no Gi
const AYIN_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform float ciz = 0.0;             // fırça yayı tamamlanır
uniform float ic = 0.0;              // iç üçgen ve dikenler
uniform float son = 0.0;
uniform float dal = 9.0;             // son hasardan geçen süre
varying vec2 q;
""" + I.GUR + """
const float R = 0.905;
float cz(vec2 p, vec2 a, vec2 b) { vec2 k = b - a; float h = clamp(dot(p - a, k) / dot(k, k), 0.0, 1.0); return length(p - a - k * h); }
void vertex() { q = UV; }
void fragment() {
	float r = length(q), a = atan(q.y, q.x);
	float s = fract(a / 6.28318 + 0.25);
	float tuy = ivn(vec3(s * 9.0, r * 90.0, 1.0));                                     // fırça kılı izleri
	float kal = 0.020 + 0.016 * ivn(vec3(s * 14.0, 2.0, 3.0));
	float u = s / max(ciz * 1.02, 0.001);
	float hl = smoothstep(kal, kal - 0.006, abs(r - R + 0.006 * sin(s * 50.0))) * step(s, ciz * 1.02) * step(0.30 + 0.5 * smoothstep(0.75, 1.0, s) , tuy + 0.28);
	hl = max(hl, smoothstep(0.052, 0.040, length(q - vec2(cos((ciz - 0.25) * 6.28318), sin((ciz - 0.25) * 6.28318)) * R)) * step(ciz, 0.985));      // yürüyen ıslak uç
	float uc = 1.0;
	for (int i = 0; i < 3; i++) {
		float a1 = float(i) * 2.0944 + 1.5708, a2 = a1 + 2.0944;
		vec2 p1 = vec2(cos(a1), sin(a1)) * R, p2 = vec2(cos(a2), sin(a2)) * R;
		uc = min(uc, cz(q, p1, mix(p1, p2, clamp(ic * 1.6 - float(i) * 0.25, 0.0, 1.0))));
	}
	float uk = smoothstep(0.020, 0.014, uc + (tuy - 0.5) * 0.010) * step(0.01, ic) * step(0.26, tuy);
	float n = 18.0;                                                                   // merkeze eğilen sivri işaretler
	float egik = a + (R - r) * 0.55 * sin(TIME * 0.9);
	float f = abs(fract(egik / 6.28318 * n) - 0.5) * 2.0;
	float boy = 0.22 + 0.10 * ih(vec3(floor(egik / 6.28318 * n), 1.0, 4.0));
	float dk = (R - 0.05 - r) / boy;
	float di = step(0.0, dk) * step(dk, 1.0) * step(f, 0.42 * (1.0 - dk)) * smoothstep(0.35, 0.7, ic - ih(vec3(floor(egik / 6.28318 * n), 7.0, 1.0)) * 0.3);
	float w = dal * 2.2;                                                             // gerçek hasarda tek koyu dalga
	float dg = smoothstep(0.070, 0.045, abs(r - w)) * step(r, R - 0.03) * step(w, R) * step(0.30, ivn(vec3(a * 5.0, r * 12.0, 8.0)));
	float m = max(max(hl, uk), di);
	float bos = ivn(vec3(q * 4.5, 6.0));                                              // bitişte çizgide büyük boşluklar açılır
	if (bos < son * 1.1) { m = 0.0; }
	if (m < 0.5 && dg < 0.5) { discard; }
	vec3 c = mix(vec3(0.33, 0.02, 0.045), vec3(0.66, 0.05, 0.085), smoothstep(0.35, 0.65, tuy));
	c = mix(c, vec3(0.93, 0.30, 0.24), smoothstep(0.86, 0.93, tuy) * step(0.5, hl));
	if (m < 0.5) { c = vec3(0.10, 0.015, 0.03); }
	ALBEDO = c;
	ALPHA = m > 0.5 ? 0.96 : 0.62 * (1.0 - son);
}
"""


static func jashin_kurban(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 1.0)
	var at: Vector3 = pj.gp(c.global_position)
	var CIZ := {"RightUpperArm": Vector3(-0.35, -0.80, 0.48), "RightLowerArm": Vector3(-0.10, -0.95, 0.30)}
	var CI2 := {"RightUpperArm": Vector3(0.10, -0.75, 0.65), "RightLowerArm": Vector3(0.40, -0.90, 0.15)}
	var KL := {"LeftUpperArm": Vector3(0.85, -0.20, -0.30), "LeftLowerArm": Vector3(0.60, 0.30, -0.10)}
	J.poz(pj, c, 1.6, 0.6, [J.K(0.0, 0.40, 40, 30, CIZ, KL, LG.LOW), J.K(0.18, 0.60, 62, 46, CIZ, KL, LG.LOW), J.K(0.62, 0.60, -62, 44, CI2, KL, LG.LOW), J.K(0.95, 0.30, 0, -12, {"RightUpperArm": Vector3(-0.80, 0.10, 0.20), "RightLowerArm": Vector3(-0.40, 0.85, 0.20)}, {"LeftUpperArm": Vector3(0.80, 0.10, 0.20), "LeftLowerArm": Vector3(0.40, 0.85, 0.20)}, LG.FIGHT), J.K(1.25, 0.28, 0, -10, {"RightUpperArm": Vector3(-0.80, 0.10, 0.20), "RightLowerArm": Vector3(-0.40, 0.85, 0.20)}, {"LeftUpperArm": Vector3(0.80, 0.10, 0.20), "LeftLowerArm": Vector3(0.40, 0.85, 0.20)}, LG.FIGHT), J.K(1.6, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var m := ShaderMaterial.new()
	m.shader = I.cached("hra_ayin", func():
		var s: Shader = Shader.new()
		s.code = Game.sh(AYIN_SH)
		return s)
	var x: MeshInstance3D = I.mi(KB._yer_ag(pj, at, 6.6, 25), m)
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	I.koy(pj, x, at + UP * 0.02)
	var S := {"an": -9.0, "t": 0.0}
	var tw := x.create_tween()
	tw.tween_method(func(el: float):
		S["t"] = el
		m.set_shader_parameter("ciz", 1.0 - pow(1.0 - clampf(el / 0.62, 0.0, 1.0), 1.6))
		m.set_shader_parameter("ic", smoothstep(0.50, 1.20, el) * 1.05)
		m.set_shader_parameter("dal", el - float(S["an"]))
		m.set_shader_parameter("son", smoothstep(5.75, 6.6, el)), 0.0, 6.6, 6.6)
	tw.tween_callback(x.queue_free)
	var kc := [c]
	pj.every(6.0, 0.5, func(_i, _k):
		var y = VFX.canli(kc)
		if y == null:
			return
		for e in pj.enemies_near(y, at, 6.0):
			S["an"] = S["t"]
			e.take_hit(pj.inf(y, "jashin_kurban", 0.35, {"knock": 0.0, "kind": "light", "bleed": 2.0})), Callable())
	Sfx.play("seal", at, 0.5)
