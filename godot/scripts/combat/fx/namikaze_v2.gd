class_name NamikazeV2
## Namikaze (klan 224-231). Gidiş: içe kapanan sarı açı; varış: dışa açılan tamamlayıcı açı; iki nokta arasında kesintisiz iz yok.
## Rasengan kürelerinin kendisi oyundaki hâliyle kalır. Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const MT = preload("res://scripts/combat/fx/mitarashi_v2.gd")
const MO = preload("res://scripts/combat/fx/momochi_v2.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const PAL := [Color("7C5829"), Color("EFC44F"), Color("FFF6CB")]
const CIZ := [Color("A8741E"), Color("F0BE3C"), Color("FFE48A")]   # çizgiler: ince kaldığı için daha doygun altın
const CLK := [Color("5E6878"), Color("C6CEDA"), Color("FFFFFF")]
const SAR := [Color("3E78B8"), Color("9AD4F6"), Color("F2FCFF")]

const MUHUR_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float ac = 0.0;
instance uniform float fade = 1.0;
float ci(vec2 p, vec2 a, vec2 b, float w) {   // fırça darbesi: başı kalın, ucu ince
	vec2 v = b - a;
	float u = clamp(dot(p - a, v) / dot(v, v), 0.0, 1.0);
	return length(p - a - v * u) - w * (1.0 - 0.6 * u);
}
void fragment() {
	vec2 p = (UV * 2.0 - 1.0) * vec2(0.55, 1.0);
	p.y = -p.y;
	float d = 9.0;
	d = min(d, ci(p, vec2(-0.02, 0.92), vec2(0.03, -0.60), 0.050));      // omurga
	d = min(d, ci(p, vec2(-0.30, 0.66), vec2(0.30, 0.74), 0.055));
	d = min(d, ci(p, vec2(-0.22, 0.40), vec2(0.24, 0.45), 0.045));
	d = min(d, ci(p, vec2(-0.34, 0.12), vec2(0.36, 0.20), 0.055));
	d = min(d, ci(p, vec2(-0.02, 0.10), vec2(-0.34, -0.26), 0.050));
	d = min(d, ci(p, vec2(0.04, 0.08), vec2(0.36, -0.30), 0.055));
	d = min(d, ci(p, vec2(-0.20, -0.46), vec2(0.22, -0.40), 0.045));
	d = min(d, ci(p, vec2(0.03, -0.58), vec2(-0.20, -0.90), 0.045));     // kuyruk kancası
	d = min(d, length(p - vec2(0.26, -0.70)) - 0.045);
	d = min(d, length(p - vec2(-0.30, 0.90)) - 0.035);
	float yaz = step(1.0 - p.y, ac * 2.2);
	float a = smoothstep(0.012, -0.012, d) * yaz;
	float k = smoothstep(0.075, 0.0, d) * yaz;
	ALBEDO = mix(c1, mix(c0 * 0.35, c2, smoothstep(0.55, 1.0, fade) * 0.0), a);
	ALBEDO = mix(c1, c0 * 0.30, a);
	ALPHA = max(a, k * 0.75) * fade;
}
"""


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func ses(p: Vector3, g := 1.0) -> void:   # ince çınlama + anlık boşluk
	Sfx.play("clink", p, 1.9, 0.35 * g)
	Sfx.play("th_teleport", p, 1.3, 0.6 * g)


## Açı: kapanan = kollar tepeye toplanır (gidiş), açılan = tepeden dışa (varış). Tek köşe, iki kısa kol.
static func aci(pj, p: Vector3, d: Vector3, kapanan: bool, s := 1.0) -> void:
	var dd = d.normalized() if d.length() > 0.01 else Vector3.FORWARD
	var y = UP if absf(dd.y) < 0.9 else dd.cross(Vector3.RIGHT).normalized()
	var yy = (y - dd * y.dot(dd)).normalized()
	var x = dd.cross(yy)
	var tepe = p + dd * 0.30 * s * (1.0 if kapanan else -1.0)
	for q in 2:
		var g = (yy * (1.05 if q == 0 else -0.85) + x * (0.28 if q == 0 else -0.35)) * s
		var uc = p + g * 0.95 - dd * 0.55 * s * (1.0 if kapanan else -1.0)
		var a = uc if kapanan else tepe
		var b = tepe if kapanan else uc
		LazyFx.g("IntonV2").ciz(pj, a, b, 0.24 if kapanan else 0.30, 0.20 * s, CIZ)
	I.nokta(pj, tepe, 0.30 * s, PAL, 0.02, 0.02, 0.07, {"yildiz": 1.0})


static func muhur(pj, p: Vector3, z: Vector3, boy: float, kal: float, yatik := false) -> MeshInstance3D:   # küçük formül
	var n = I.mi(I.cached("nmk_dort", func():
		var q = QuadMesh.new()
		q.size = Vector2(0.55, 1.0)
		return q), Y._mal(MUHUR_SH, "nmk_muhur", PAL))
	I.koy(pj, n, p)
	n.basis = (Basis.looking_at(Vector3.DOWN, _duz(z)) if yatik else Basis.looking_at(-_duz(z), UP)).scaled(Vector3.ONE * boy)
	I.git(n, "ac", 0.0, 1.0, 0.10)
	I.git(n, "fade", 1.0, 0.0, 0.22, kal)
	I.sil(n, kal + 0.25)
	return n


static func isaret(pj, x: Node3D, dogru: Vector3, kal: float) -> void:   # formül hedefin gövdesine yapışık gezer
	var f = _duz(dogru - x.global_position)
	var bs = ClanJutsu.body_scale(x)
	var n = muhur(pj, x.global_position + UP * 1.1 * bs, f, 0.42 * bs, kal)
	var kn := [n]
	var kx := [x]
	var yaw0 = atan2(f.x, f.z) - float(x.get("facing") if x.get("facing") != null else 0.0)
	var gov = J.kon(pj, x, "Chest", kal + 0.3)
	pj.every(kal + 0.24, 1.0 / 60.0, func(_i, _k):
		var m = VFX.canli(kn)
		var e = VFX.canli(kx)
		if m == null or e == null:
			return
		var a = yaw0 + float(e.get("facing") if e.get("facing") != null else 0.0)
		var ff = Vector3(sin(a), 0, cos(a))
		var g: Transform3D = gov.call()
		m.global_transform = Transform3D(Basis.looking_at(-ff, UP).scaled(Vector3.ONE * 0.42 * bs), g.origin + ff * 0.20 * bs))


## Işınlanma: kaynakta beden dar bir çizgiye sıkışır, varışta ayak oturur
static func sicra(pj, who: Node3D, p: Vector3, tgt: Node3D, yer := true, bicim := 1.0) -> void:
	var a: Vector3 = who.global_position
	var to = p
	if yer:
		to.y = Game.ayak_yeri(to)
	var d = to - a
	if d.length() < 0.05:
		d = who.face_dir()
	aci(pj, a + UP * 1.0, d, true, bicim)
	LazyFx.g("IntonV2").ciz(pj, a + UP * 1.75, a + UP * 0.15, 0.16, 0.18 * bicim, CIZ)   # sıkışan beden: tek dikey altın
	who.global_position = to
	if who is CharacterBody3D:
		who.velocity = Vector3.ZERO
	if tgt and is_instance_valid(tgt) and "facing" in who:
		var v = tgt.global_position - to
		v.y = 0
		if v.length() > 0.01:
			who.facing = atan2(-v.x, -v.z)
			if who.get("model"):
				who.model.rotation.y = who.facing
	ses(to)
	aci(pj, to + UP * 1.0, d, false, bicim)
	if yer:
		muhur(pj, Vector3(to.x, Game.jutsu_floor_at(to).y + 0.06, to.z), d, 0.55, 0.22, true)
		for yan in [-1.0, 1.0]:
			Y._toz(pj, to + UP * 0.10, 0.45, 0.35, (d.normalized().cross(UP) * yan + UP * 0.1) * 0.7, Y.YER, 0.45)


static func kunai(s := 1.0) -> Node3D:   # oyunun kendi Hiraishin kunaisi, uç ileri (-Z)
	var k = Node3D.new()
	var m: Node3D = (load("res://assets/weapons_bl/hiraishin_kunai.glb") as PackedScene).instantiate()
	k.add_child(m)
	m.rotation.y = PI
	m.scale = Vector3.ONE * s
	return k


static func kunai_el(pj, c: Node3D, dur: float) -> void:
	var ba = pj.bone_attach(c, "RightHand")
	if ba == null:
		return
	var n: Node3D = (load("res://assets/weapons_bl/hiraishin_kunai.glb") as PackedScene).instantiate()
	ba.add_child(n)
	n.position = Vector3(0, 0.075, 0.02)
	n.scale = Vector3.ONE * 0.8
	pj.free_after(dur, ba)


static func kivil(pj, p: Vector3, d: Vector3, s := 1.0) -> void:
	I.nokta(pj, p, 0.34 * s, PAL, 0.02, 0.02, 0.09, {"yildiz": 1.0})
	I.sac(pj, I.kiymik_mesh(), PAL, p, int(6 * s), 3.6, 0.28, 0.05 * s, {"yon": d, "dus": 7.0})


static func kesik(pj, p: Vector3, a: Vector3, b: Vector3, en: float, kal := 0.15) -> void:
	LazyFx.g("IntonV2").ciz(pj, p + a, p + b, kal, en, CIZ)


static func gomul(pj, at: Vector3, s: float) -> void:   # yere çakılış
	J.catlak(pj, at, 2.6 * s, 3.0, 0.0)
	Y._tas(pj, at, int(11 * s), 6.5 * s, 0.15 * s)
	for q in 7:
		var a = q * TAU / 7.0
		Y._toz(pj, at + UP * 0.2, 1.1 * s, 0.75, Vector3(cos(a), 0.15, sin(a)) * 2.3 * s, Y.YER, 0.6)


static func ras_el(pj, c: Node3D, sag: bool, s: float, dur: float) -> void:   # Rasengan küresi: oyundaki
	LazyFx.g("Clan5FXA")._rasen_hand(pj, c, sag, s, dur)


static func ras_vur(p: Vector3, s: float, d: Vector3) -> void:
	LazyFx.g("Clan5FXA")._rasen_burst(p, s, d)


static func it(pj, c: Node3D, sn := 0.45, cift := false) -> void:   # avucu gövdeyle iten kısa poz
	var iR = {"RightUpperArm": Vector3(-0.10, 0.0, 1.0), "RightLowerArm": Vector3(0.0, 0.06, 1.0)}
	var iL = {"LeftUpperArm": Vector3(0.10, 0.0, 1.0), "LeftLowerArm": Vector3(0.0, 0.06, 1.0)}
	J.poz(pj, c, sn, 0.07, [J.K(0.0, 0.45, -26, -6, J.C_R, J.G_L if not cift else J.C_L, LG.SHIFT), J.K(0.07, 0.42, 30 if not cift else 0, 20, iR, J.G_L if not cift else iL, LG.STEPIN), J.K(sn * 0.7, 0.42, 26 if not cift else 0, 18, iR, J.G_L if not cift else iL, LG.STEPIN), J.K(sn, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])


# ================================================================== 224 Hiraishin: Ren no Dan
static func hiraishin_ren_no_dan(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 8.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Hiraishin: Ren no Dan: işaret konacak hedef yok", Color(1.0, 0.9, 0.35))
		return
	pj.busy(c, 1.6)
	var id = "hiraishin_ren_no_dan"
	var cw = weakref(c)
	var tw = weakref(tt)
	if c.global_position.distance_to(tt.global_position) > 2.0:
		sicra(pj, c, tt.global_position - pj._face(c, tt) * 1.1, tt)
	pj._face(c, tt)
	pj._kick_pose(c, 0.25)
	MT.iz(pj, c, "RightFoot", 0.30, 0.18, PAL, 0.05, 9)
	pj.after(0.12, func():   # işaret + tekme
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		x.apply_status("marked", 12.0)
		x.set_meta("hiraishin_by", cc.get_instance_id())
		isaret(pj, x, cc.global_position, 1.4)
		MT.vurus(pj, x.global_position + UP * 0.9, _duz(cc.face_dir()), 0.8, PAL)
		Sfx.play("punch", x.global_position, 1.0)
		x.take_hit(pj.inf(cc, id, 0.45, {"knock": 0.0, "launch": 11.0, "kind": "heavy", "hitstop": 0.05})))
	ras_el(pj, c, true, 0.55, 0.75)
	pj.after(0.45, func():   # havada arkasına
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		pj._face(cc, x)
		sicra(pj, cc, x.global_position + UP * 1.2 - cc.face_dir() * 1.0, x, false)
		it(pj, cc)
		ras_vur(x.global_position + UP * 1.0, 0.7, Vector3.DOWN)
		x.take_hit(pj.inf(cc, id, 1.0, {"knock": 0.0, "launch": -14.0, "kind": "heavy", "hitstop": 0.08}))
		if x is CharacterBody3D:
			x.velocity = Vector3.DOWN * 16.0)
	pj.after(0.5, func():
		var cc = cw.get_ref()
		if cc != null and pj.live(cc):
			ras_el(pj, cc, true, 0.8, 0.6))
	pj.after(1.0, func():   # yere düşen rakibin yanına
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var at: Vector3 = pj.gp(x.global_position if x != null and pj.live(x) else cc.global_position + cc.face_dir() * 2.0)
		var yan = cc.face_dir().cross(UP) * 0.75   # bu kez yandan: her dönüş başka yönden
		sicra(pj, cc, at - cc.face_dir() * 0.7 + yan, x)
		it(pj, cc, 0.6)
		ras_vur(at + UP * 0.5, 1.3, UP)
		gomul(pj, at, 1.3)
		pj.shake(0.9)
		Sfx.play("boom", at, 0.8)
		pj.hit(cc, at + UP * 0.6, 3.4, pj.inf(cc, id, 2.3, {"knock": 12.0, "launch": 3.0, "kind": "heavy", "stun": 0.8, "hitstop": 0.12})))


# ================================================================== 225 Senkō Enbu: Ten no Dan
static func senko_enbu_ten_no_dan(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 6.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Senkō Enbu: tekmeyle kaldırılacak hedef yok", Color(1.0, 0.9, 0.35))
		return
	pj.busy(c, 1.85)
	var id = "senko_enbu_ten_no_dan"
	var cw = weakref(c)
	var tw = weakref(tt)
	pj._jump_at(c, tt, 0.0, 12.0 if c.global_position.distance_to(tt.global_position) > 2.0 else 1.0)
	pj._kick_pose(c, 0.25)
	MT.iz(pj, c, "RightFoot", 0.32, 0.20, PAL, 0.05, 10)
	pj.after(0.14, func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		Sfx.play("punch", x.global_position, 1.0)
		MT.vurus(pj, x.global_position + UP * 0.8, _duz(cc.face_dir()), 0.9, PAL)
		x.take_hit(pj.inf(cc, id, 0.4, {"knock": 0.0, "launch": 13.0, "kind": "heavy", "hitstop": 0.05})))
	var pts = []
	var KN = []
	pj.after(0.3, func():   # havadaki rakibin çevresine kunailer
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		pj.anim(cc, "throw", 2.0)
		var cen: Vector3 = x.global_position + UP * 1.0
		var from = pj.hand_pos(cc)
		for k in 5:
			var a = TAU * k / 5.0 + 0.3
			var p = cen + Vector3(cos(a) * 2.6, (k % 2) * 1.2 - 0.4, sin(a) * 2.6)
			pts.append(p)
			var dur = 0.12 + k * 0.02
			var kn = kunai(0.9)
			I.koy(pj, kn, from)
			KN.append(weakref(kn))
			if from.distance_to(p) > 0.05:
				kn.look_at(p, UP if absf((p - from).normalized().y) < 0.95 else Vector3.FORWARD)
			var kk := [kn]
			var ktw = kn.create_tween()
			ktw.tween_property(kn, "global_position", p, dur)
			ktw.tween_callback(func():   # havada asılı döner, formülü okunur
				if VFX.canli(kk) != null:
					muhur(pj, p + UP * 0.32, cc.global_position - p if is_instance_valid(cc) else Vector3.FORWARD, 0.30, 0.45 + 0.16 * k))
			ktw.tween_property(kn, "rotation:x", kn.rotation.x + 0.5, 0.45 + 0.16 * k)
			ktw.tween_callback(kn.queue_free)
		Sfx.play("throw_kunai", cc.global_position, 1.3))
	# basamaksız hava adımları: her noktada ayrı poz
	var P = [
		[{"RightUpperArm": Vector3(0.5, 0.2, 0.9), "RightLowerArm": Vector3(0.9, 0.1, 0.4)}, {"LeftUpperArm": Vector3(0.8, 0.0, -0.5), "LeftLowerArm": Vector3(0.7, 0.4, -0.4)}, LG.STEPIN, 34],
		[{"RightUpperArm": Vector3(-0.9, 0.3, 0.3), "RightLowerArm": Vector3(-0.8, 0.4, 0.4)}, {"LeftUpperArm": Vector3(0.2, -0.3, 0.9), "LeftLowerArm": Vector3(-0.2, 0.2, 0.95)}, LG.HOP, -30],
		[{"RightUpperArm": Vector3(-0.1, -0.5, 0.9), "RightLowerArm": Vector3(0.2, 0.2, 0.95)}, {"LeftUpperArm": Vector3(0.7, 0.6, 0.1), "LeftLowerArm": Vector3(0.5, 0.85, 0.0)}, LG.PIVOT, 40],
		[{"RightUpperArm": Vector3(-0.4, 0.9, 0.2), "RightLowerArm": Vector3(0.1, 0.6, 0.8)}, {"LeftUpperArm": Vector3(0.6, -0.6, -0.4), "LeftLowerArm": Vector3(0.5, -0.4, -0.7)}, LG.HOP, 10],
		[{"RightUpperArm": Vector3(0.3, 0.1, 0.95), "RightLowerArm": Vector3(0.6, 0.0, 0.8)}, {"LeftUpperArm": Vector3(0.9, 0.3, 0.0), "LeftLowerArm": Vector3(0.9, 0.3, 0.3)}, LG.STEPIN, 46]]
	for k in 5:
		pj.after(0.55 + k * 0.16, func():
			var cc = cw.get_ref()
			var x = tw.get_ref()
			if cc == null or x == null or not pj.live(cc) or not pj.live(x) or pts.size() < 5:
				return
			sicra(pj, cc, pts[k], x, false, 0.8)
			if k < KN.size():   # kunaiyi varışta eline alır
				var kn = KN[k].get_ref()
				if kn != null:
					kn.queue_free()
			if k == 0:
				kunai_el(pj, cc, 1.15)
			if x is CharacterBody3D:
				x.velocity = UP * 1.5   # havada asılı kalır
			J.poz(pj, cc, 0.17, 0.05, [J.K(0.0, 0.2, -P[k][3], 0, P[k][0], P[k][1], P[k][2]), J.K(0.06, 0.2, P[k][3], 12, P[k][0], P[k][1], P[k][2]), J.K(0.17, 0.2, P[k][3] * 1.1, 14, P[k][0], P[k][1], P[k][2])])
			var q: Vector3 = x.global_position + UP * 1.0
			var v = (q - pts[k]).normalized()
			var s = v.cross(UP).normalized() if absf(v.y) < 0.95 else Vector3.RIGHT
			var g = (s * cos(k * 1.3) + UP * sin(k * 1.3)) * 0.55
			kesik(pj, q - v * 0.25, -g, g, 0.06, 0.13)
			kivil(pj, q - v * 0.25, v, 0.7)
			Sfx.play("slash", q, 1.2 + k * 0.05)
			x.take_hit(pj.inf(cc, id, 0.38, {"knock": 0.0, "launch": 0.0, "kind": "light", "bleed": 2.0, "hitstop": 0.03})))
	pj.after(1.4, func():   # tepede belirir, kunaiyi saplar
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var top = x.global_position + UP * 2.4
		sicra(pj, cc, top, x, false, 1.2)
		var yR = {"RightUpperArm": Vector3(-0.3, 0.9, 0.2), "RightLowerArm": Vector3(-0.1, 0.9, 0.3)}
		var iR = {"RightUpperArm": Vector3(-0.1, -0.7, 0.7), "RightLowerArm": Vector3(0.0, -0.95, 0.3)}
		J.poz(pj, cc, 0.5, 0.08, [J.K(0.0, 0.5, -20, -14, yR, J.G_L, LG.HOP), J.K(0.08, 0.7, 26, 42, iR, J.G_L, LG.HOP), J.K(0.5, 0.5, 10, 20, iR, J.G_L, LG.FIGHT)])
		var xp = x.global_position
		kesik(pj, xp + UP * 1.4, UP * 1.1, UP * -0.9, 0.16, 0.18)
		kivil(pj, xp + UP * 1.5, Vector3.DOWN, 1.5)
		pj.shake(0.6)
		Sfx.play("slash", x.global_position, 0.8)
		x.take_hit(pj.inf(cc, id, 1.3, {"knock": 2.0, "launch": -16.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.1}))
		if x is CharacterBody3D:
			x.velocity = Vector3.DOWN * 20.0
		var xw = weakref(x)
		pj.after(0.22, func():
			var x3 = xw.get_ref()
			gomul(pj, pj.gp(x3.global_position if x3 != null and is_instance_valid(x3) else xp), 1.0)))


# ================================================================== 226 Shunraijin
static func shunraijin(pj, c: Node3D, t: Node3D) -> void:
	const ID := "shunraijin"
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 0.85)
	var d = pj._face(c, tt)
	kunai_el(pj, c, 0.8)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var a: Vector3 = c.global_position
	var b: Vector3 = (tt.global_position + d * 2.2) if tt else a + d * 9.0
	b = pj.gp(b)
	var ds = _duz(b - a)
	var r = ds.cross(UP)
	aci(pj, a + UP * 1.0, ds, true, 1.0)
	c.global_position = b
	if c is CharacterBody3D:
		c.velocity = Vector3.ZERO
	aci(pj, b + UP * 1.0, ds, false, 1.0)
	for yan in [-1.0, 1.0]:
		Y._toz(pj, a + UP * 0.12, 0.6, 0.45, (r * yan * 0.8 - ds * 0.5), Y.YER, 0.5)
		Y._toz(pj, b + UP * 0.12, 0.5, 0.45, (r * yan * 0.5 + ds * 0.9), Y.YER, 0.5)
	ses(b)
	Sfx.play("whoosh", b, 1.5, 0.6)
	# geçişten sonra: çömük duruş, bel doğrulur, geriye döner keser
	var gR = {"RightUpperArm": Vector3(-0.85, -0.1, 0.45), "RightLowerArm": Vector3(-0.95, 0.0, 0.2)}
	var kR = {"RightUpperArm": Vector3(0.45, 0.05, 0.9), "RightLowerArm": Vector3(0.95, 0.05, 0.3)}
	J.poz(pj, c, 0.62, 0.27, [J.K(0.0, 0.95, 24, 34, gR, J.G_L, LG.LOW), J.K(0.08, 0.90, 24, 30, gR, J.G_L, LG.LOW), J.K(0.19, 0.25, -30, 0, gR, J.G_L, LG.FIGHT), J.K(0.27, 0.40, 34, 14, kR, J.G_L, LG.STEPIN), J.K(0.45, 0.35, 38, 12, kR, J.G_L, LG.STEPIN), J.K(0.62, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	if tt and pj.live(tt):
		var hp = tt.global_position + UP * 1.1
		LazyFx.g("IntonV2").ciz(pj, hp - ds * 0.75 + r * 0.22, hp + ds * 0.85 + r * 0.22, 0.10, 0.035, CLK)   # bıçak sırtı: tek ince flaş
		tt.take_hit(pj.inf(c, ID, 0.6, {"knock": 3.0, "kind": "heavy", "hitstop": 0.05, "dir": d}))
	pj.after(0.22, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		if x != null and pj.live(x):
			pj._face(cc, x)
		var fd: Vector3 = _duz(cc.face_dir())
		var q = cc.global_position + UP * 1.1 + fd * 1.3
		var s = fd.cross(UP)
		kesik(pj, q, s * 0.85 + UP * 0.10, s * -0.85 - UP * 0.12, 0.09)
		Sfx.play("slash", q, 1.1)
		var hs = pj.hit(cc, q, 2.0, pj.inf(cc, ID, 1.8, {"knock": 9.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.09, "pierce_guard": true}))
		if hs.size() > 0:
			kivil(pj, hs[0].global_position + UP * 1.1 - fd * 0.2, fd, 1.1))


# ================================================================== 227 Raikō
static func raiko(pj, c: Node3D, t: Node3D) -> void:
	const ID := "raiko"
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 1.7)
	if tt and tt.global_position.distance_to(c.global_position) > 2.2:
		sicra(pj, c, tt.global_position - pj._face(c, tt) * 1.2, tt)
	pj._face(c, tt)
	kunai_el(pj, c, 0.95)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var steps = [["slash_a", 0.1, 0.32, 0], ["slash_b", 0.28, 0.32, 0], ["kick", 0.5, 0.4, 1], ["kick", 0.7, 0.4, 1], ["knee", 0.98, 0.7, 2], ["heel", 1.3, 1.2, 3]]
	for k in steps.size():
		pj.after(float(steps[k][1]), func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			var f: Vector3 = pj._face(cc, x) if x != null and pj.live(x) else cc.face_dir()
			if x != null and pj.live(x) and cc is CharacterBody3D and int(steps[k][3]) < 2:
				cc.velocity = f * clampf((cc.global_position.distance_to(x.global_position) - 1.2) / 0.12, 0.0, 14.0)
			var kind = int(steps[k][3])
			var ff = _duz(f)
			var r = ff.cross(UP)
			var kc := [cc]
			if kind == 0:   # dar kunai çizgisi
				pj.anim(cc, String(steps[k][0]), 2.6)
				var sg = 1.0 if k == 0 else -1.0
				kesik(pj, cc.global_position + UP * 1.2 + ff * 0.95, r * 0.55 * sg + UP * 0.22, r * -0.55 * sg - UP * 0.22, 0.04, 0.12)
				Sfx.play("slash", cc.global_position, 1.2 + k * 0.05)
			elif kind == 1:   # dönen tekme: geniş yay, kalça ekseni
				pj._kick_pose(cc, 0.2)
				MO.donus(cc, 0.18)
				var yk = 0.75 if k == 2 else 1.1
				LazyFx.g("IntonV2").yay(pj, 0.26, 0.24, CIZ, func():
					var q = VFX.canli(kc)
					return q.global_position + UP * yk if q != null else Vector3.ZERO, ff, r, func(u: float): return [1.45, 2.6 - 4.6 * minf(1.0, u * 1.8), 3.6 - 4.6 * minf(1.0, u * 1.8) * 0.8, 1.0 - smoothstep(0.55, 1.0, u)])
				Sfx.play("whoosh", cc.global_position, 1.1)
				Sfx.play("punch", cc.global_position, 1.1)
			elif kind == 2:   # diz çeneye
				if cc is CharacterBody3D:
					cc.velocity = UP * 8.0 + f * 2.0
				var dz = {"RightUpperLeg": Vector3(-0.08, 0.35, 0.95), "RightLowerLeg": Vector3(-0.05, -0.9, -0.2), "LeftUpperLeg": Vector3(0.1, -0.95, -0.2), "LeftLowerLeg": Vector3(0.1, -0.9, -0.4)}
				J.poz(pj, cc, 0.30, 0.06, [J.K(0.0, 0.5, 0, 16, J.G_R, J.G_L, LG.LOW), J.K(0.06, 0.0, 14, -18, J.G_R, J.G_L, dz), J.K(0.30, 0.0, 10, -14, J.G_R, J.G_L, dz)])
				MT.iz(pj, cc, "RightLowerLeg", 0.26, 0.18, PAL, 0.0, 9)
				Sfx.play("punch", cc.global_position, 0.9)
			else:   # dönen topuk tekmesi: yukarıdan aşağı
				if x != null and pj.live(x):
					sicra(pj, cc, x.global_position + UP * 2.0 - f * 0.8, x, false, 1.0)
				pj._kick_pose(cc, 0.3)
				LazyFx.g("IntonV2").yay(pj, 0.28, 0.32, CIZ, func():
					var q = VFX.canli(kc)
					return q.global_position + UP * 0.9 if q != null else Vector3.ZERO, ff, UP, func(u: float): return [1.6, 2.7 - 3.6 * minf(1.0, u * 2.2), 2.9 - 1.6 * minf(1.0, u * 2.2), 1.0 - smoothstep(0.5, 1.0, u)])
				var gx: Vector3 = pj.gp(x.global_position if x != null and pj.live(x) else cc.global_position)
				pj.after(0.10, func(): gomul(pj, gx, 0.9))
				pj.shake(0.6)
				Sfx.play("punch", cc.global_position, 0.7)
			var p = cc.global_position + UP * (1.6 if kind >= 2 else 1.1) + f * 1.2
			var info = pj.inf(cc, ID, float(steps[k][2]), {"knock": 2.0, "kind": "light" if kind < 2 else "heavy", "hitstop": 0.04 if kind < 2 else 0.08, "bleed": 2.0 if kind == 0 else 0.0})
			if kind == 2:
				info["launch"] = 8.0
			if kind == 3:
				info["launch"] = -14.0
				info["stun"] = 0.8
			var hs = pj.hit(cc, p, 2.2 if kind < 3 else 2.8, info)
			if not hs.is_empty() and is_instance_valid(hs[0]):
				if kind == 0:
					kivil(pj, hs[0].global_position + UP * 1.1 - ff * 0.2, ff, 0.6)
				else:
					MT.vurus(pj, hs[0].global_position + UP * (1.0 if kind == 1 else 1.4) - ff * 0.2, ff, 0.7 if kind == 1 else 1.1, PAL))


# ================================================================== 228 Kiiroi Senkō
static func kiiroi_senko(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 1.55)
	var id = "kiiroi_senko"
	pj._jump_at(c, tt, 0.0, 12.0 if tt and tt.global_position.distance_to(c.global_position) > 2.0 else 1.0)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	ras_el(pj, c, true, 0.6, 0.3)
	pj.after(0.25, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		it(pj, cc, 0.4)
		var p = cc.global_position + UP * 1.1 + cc.face_dir() * 1.1
		ras_vur(p, 0.6, UP)
		var hs = pj.hit(cc, p, 2.0, pj.inf(cc, id, 1.2, {"knock": 3.0, "launch": 14.0, "kind": "heavy", "hitstop": 0.08}))
		# sarmal yukarı kırılır: iki şerit hedefle birlikte tırmanır, tepede açılıp kopar
		var kx := [hs[0] if not hs.is_empty() else null]
		for q in 2:
			var son := [p]
			I.serit(pj, 0.55, 0.13 - 0.04 * q, SAR, func(u: float) -> Array:
				var e = VFX.canli(kx)
				if e != null and u < 0.75:
					son[0] = e.global_position + UP * 1.0
				var o = []
				var bas = smoothstep(0.0, 0.5, u)
				var kuy = smoothstep(0.30, 1.0, u)
				for i in 26:
					var s = lerpf(kuy, bas, i / 25.0)
					var a = s * 8.5 + q * PI
					var rr = lerpf(0.30, 0.85, s) * (1.0 + 0.6 * smoothstep(0.8, 1.0, s))
					o.append(p.lerp(son[0], s) + Vector3(cos(a), 0, sin(a)) * rr)
				return o if bas - kuy > 0.03 else []))
	var mark = {"p": Vector3.ZERO}
	pj.after(0.5, func():   # arkasına kunai: ayrı sarı nokta
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		pj.anim(cc, "throw", 2.2)
		mark["p"] = x.global_position + UP * 1.0 + cc.face_dir() * 1.6
		var from: Vector3 = pj.hand_pos(cc)
		var to: Vector3 = mark["p"]
		var kn = kunai()
		I.koy(pj, kn, from)
		if from.distance_to(to) > 0.05:
			kn.look_at(to, UP if absf((to - from).normalized().y) < 0.95 else Vector3.FORWARD)
		I.nokta(pj, Vector3.ZERO, 0.30, PAL, 0.03, 0.26, 0.10, {"ana": kn, "yildiz": 0.6})
		var fd: Vector3 = cc.face_dir()
		var ktw = kn.create_tween()
		ktw.tween_property(kn, "global_position", to, 0.15)
		ktw.tween_callback(func(): muhur(pj, to + UP * 0.3, -fd, 0.34, 0.25))
		ktw.tween_interval(0.16)
		ktw.tween_callback(kn.queue_free)
		Sfx.play("throw_kunai", cc.global_position, 1.3))
	pj.after(0.62, func():
		var cc = cw.get_ref()
		if cc != null and pj.live(cc):
			ras_el(pj, cc, true, 0.9, 0.5))
	pj.after(0.8, func():   # ışınlanır, sırtına dev Rasengan
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or x == null or not pj.live(cc) or not pj.live(x) or mark["p"] == Vector3.ZERO:
			return
		sicra(pj, cc, mark["p"], x, false)
		it(pj, cc, 0.6)
		var p: Vector3 = x.global_position + UP * 1.0
		ras_vur(p, 1.4, Vector3.DOWN)
		pj.shake(0.7)
		x.take_hit(pj.inf(cc, id, 3.0, {"knock": 6.0, "launch": -16.0, "kind": "heavy", "hitstop": 0.12, "dir": -cc.face_dir()}))
		if x is CharacterBody3D:
			x.velocity = Vector3.DOWN * 22.0
		pj.after(0.3, func():
			var x2 = tw.get_ref() if tw else null
			gomul(pj, pj.gp(x2.global_position if x2 != null and is_instance_valid(x2) else p), 1.1)))


# ================================================================== 229 Jikūkan: Rasenrengan
static func jikukan_rasenrengan(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 1.3)
	var id = "jikukan_rasenrengan"
	var d = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	pj._rasen_in(c, true, 0.75, 1.0)
	pj._rasen_in(c, false, 0.75, 1.0)
	var aR = {"RightUpperArm": Vector3(-0.75, -0.55, -0.15), "RightLowerArm": Vector3(-0.55, -0.10, 0.80)}
	var aL = {"LeftUpperArm": Vector3(0.75, -0.55, -0.15), "LeftLowerArm": Vector3(0.55, -0.10, 0.80)}
	J.poz(pj, c, 0.80, 0.2, [J.K(0.0, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.14, 0.55, 0, 16, aR, aL, LG.LOW), J.K(0.76, 0.55, 0, 20, aR, aL, LG.STEPIN), J.K(0.80, 0.4, 0, 10, aR, aL, LG.STEPIN)])
	var start: Vector3 = c.global_position
	var goal: Vector3 = tt.global_position if tt else start + d * 12.0
	var sd = d.cross(UP).normalized()
	for k in 3:   # zikzak: arada beden yok, köşede küreler dönmeyi sürdürür
		pj.after(0.2 + k * 0.17, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			var g: Vector3 = x.global_position if x != null and pj.live(x) else goal
			var u = (k + 1) / 4.0
			var p = start.lerp(g - d * 1.3, u) + sd * (2.6 if k % 2 == 0 else -2.6)
			_boslukta(pj, cc)
			sicra(pj, cc, p, x))
	pj.after(0.78, func():   # iki elle vuruş
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or not pj.live(cc):
			return
		if x != null and pj.live(x):
			sicra(pj, cc, x.global_position - pj._face(cc, x) * 1.2, x)
		it(pj, cc, 0.5, true)
		var f: Vector3 = cc.face_dir()
		var p = cc.global_position + UP * 1.1 + f * 1.2
		for yan in [-1.0, 1.0]:
			ras_vur(p + f.cross(UP) * 0.5 * yan, 1.0, f)
		pj.shake(0.8)
		Sfx.play("boom", p, 0.9)
		pj.hit(cc, p, 2.6, pj.inf(cc, id, 3.6, {"knock": 26.0, "launch": 4.0, "kind": "heavy", "hitstop": 0.12, "dir": f})))


static func _boslukta(pj, c: Node3D) -> void:   # iki köşe arasında beden bir an yok
	var m = c.get("model")
	if m == null or not is_instance_valid(m):
		return
	var P = []
	for x in (m as Node).find_children("*", "MeshInstance3D", true, false):
		if x.visible and x.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY and not _elde(x):
			x.visible = false
			P.append(weakref(x))
	pj.after(0.05, func():
		for w in P:
			var x = w.get_ref()
			if x != null:
				x.visible = true)


static func _elde(x: Node) -> bool:   # eldeki küreler görünür kalır
	var p = x.get_parent()
	while p != null and not (p is Skeleton3D):
		if p is BoneAttachment3D:
			return true
		p = p.get_parent()
	return false


# ================================================================== 230 Jikūkan Ninjutsu: Shinsoku
static func jikukan_ninjutsu_shinsoku(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 26.0)
	pj.busy(c, 0.85)
	var id = "jikukan_ninjutsu_shinsoku"
	pj._face(c, tt)
	var ku = {"RightUpperArm": Vector3(-0.55, 0.40, -0.40), "RightLowerArm": Vector3(0.05, 0.92, 0.15)}
	var at_ = {"RightUpperArm": Vector3(-0.05, 0.05, 1.0), "RightLowerArm": Vector3(0.05, 0.0, 1.0)}
	J.poz(pj, c, 0.5, 0.04, [J.K(0.0, 0.3, -30, -6, ku, J.G_L, LG.SHIFT), J.K(0.04, 0.4, 32, 16, at_, J.G_L, LG.STEPIN), J.K(0.5, 0.35, 30, 14, at_, J.G_L, LG.STEPIN)])
	var cw = weakref(c)
	var from = pj.hand_pos(c)
	var dv = pj.aim_at(c, tt, from)
	var gor = kunai(1.15)
	var kg := [gor]
	var H = []
	I.serit(pj, 0.75, 0.05, PAL, func(u: float) -> Array:   # kısa kuyruk: silah net, iz onu örtmez
		var q = VFX.canli(kg)
		if q != null and q.is_inside_tree():
			H.append(q.global_position + q.global_basis.z * 0.30)
		elif H.size() > 0:
			H.pop_front()
		if H.size() > 4:
			H.pop_front()
		return H.duplicate() if H.size() > 1 and u < 0.97 else [])
	ses(from, 0.7)
	Sfx.play("throw_kunai", from, 1.2)
	var pr = pj.shot(c, from, dv, 44.0, gor, pj.inf(c, id, 0.7, {"knock": 1.0, "kind": "light", "bleed": 2.0}), tt, false, 1.2, func(p, h):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		if h and is_instance_valid(h) and h.has_method("apply_status"):
			h.apply_status("marked", 12.0)
			h.set_meta("hiraishin_by", cc.get_instance_id())
			isaret(pj, h, cc.global_position, 0.6)
			var s = kunai(1.15)   # saplı kalır: halkası sıçranacak yer
			h.add_child(s)
			s.global_transform = Transform3D(Basis.looking_at(dv, UP), h.global_position + UP * 1.1 * ClanJutsu.body_scale(h) - _duz(dv) * 0.42)
			pj.free_after(0.55, s)
		kivil(pj, p, -dv, 0.6)
		var hw = weakref(h) if h else null
		pj.after(0.12, func():   # mühre ışınlanır, arkasından saplar
			var c2 = cw.get_ref()
			var x = hw.get_ref() if hw else null
			if c2 == null or not pj.live(c2):
				return
			if x != null and pj.live(x):
				var back: Vector3 = x.global_position + (x.global_position - c2.global_position).normalized() * 1.1
				sicra(pj, c2, back, x)
				kunai_el(pj, c2, 0.5)
				# el, halka hizasında açık gelir; kapanır ve saplar
				var ac = {"RightUpperArm": Vector3(-0.45, 0.20, 0.85), "RightLowerArm": Vector3(-0.15, 0.30, 0.94)}
				var sp = {"RightUpperArm": Vector3(0.05, -0.05, 1.0), "RightLowerArm": Vector3(0.12, -0.02, 1.0)}
				J.poz(pj, c2, 0.55, 0.05, [J.K(0.0, 0.5, -26, -4, ac, J.G_L, LG.SHIFT), J.K(0.05, 0.45, 34, 20, sp, J.G_L, LG.STEPIN), J.K(0.35, 0.45, 30, 18, sp, J.G_L, LG.STEPIN), J.K(0.55, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
				var q: Vector3 = x.global_position + UP * 1.1
				var f: Vector3 = _duz(c2.face_dir())
				kesik(pj, q, f * -0.55, f * 0.75, 0.07, 0.14)
				kivil(pj, q + f * 0.15, f, 1.2)
				Sfx.play("slash", x.global_position, 1.0)
				x.take_hit(pj.inf(c2, id, 1.6, {"knock": 9.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.1, "pierce_guard": true}))
			else:
				sicra(pj, c2, pj.gp(p), null)))
	pr.radius = 0.4


# ================================================================== 231 Chōkōkyaku
static func chokokyaku(pj, c: Node3D, t: Node3D) -> void:
	const ID := "chokokyaku"
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 0.95)
	var d = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	if tt:
		var from0 = c.global_position
		var to = pj.gp(tt.global_position - d * 1.0)
		if from0.distance_to(to) > 0.3:
			aci(pj, from0 + UP * 1.0, _duz(to - from0), true)
			aci(pj, to + UP * 0.9 - d * 0.4, _duz(to - from0), false, 0.8)
			ses(to)
		c.global_position = to
	pj._kick_pose(c, 0.2)
	MT.iz(pj, c, "RightFoot", 0.22, 0.14, PAL, 0.05, 7)
	pj.after(0.08, func():   # dize alçak tekme
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var p = cc.global_position + UP * 0.5 + cc.face_dir() * 1.0
		Sfx.play("punch", p, 1.2)
		var hs = pj.hit(cc, p, 1.6, pj.inf(cc, ID, 0.6, {"knock": 0.0, "kind": "light", "hitstop": 0.05, "slow": 2.0}))
		if hs.size() > 0:
			MT.vurus(pj, p, _duz(cc.face_dir()), 0.6, PAL))
	pj.after(0.3, func():   # kalça iner, tek ayak üstünde arkaya kayar
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or not pj.live(cc):
			return
		var a: Vector3 = cc.global_position
		var b: Vector3 = pj.gp((x.global_position if x != null and pj.live(x) else a + d * 2.0) + d * 1.0)
		var kay = {"RightUpperLeg": Vector3(-0.12, -0.18, 0.98), "RightLowerLeg": Vector3(-0.05, -0.15, 0.98), "RightFoot": Vector3(0, 0.5, 0.85), "LeftUpperLeg": Vector3(0.25, 0.10, 0.95), "LeftLowerLeg": Vector3(0.05, -0.75, -0.65), "LeftFoot": Vector3(0.0, -0.4, 0.9)}
		var gR = {"RightUpperArm": Vector3(-0.6, -0.4, -0.6), "RightLowerArm": Vector3(-0.4, -0.7, -0.4)}
		J.poz(pj, cc, 0.19, 0.05, [J.K(0.0, 0.9, 0, 0, gR, J.G_L, kay), J.K(0.06, 1.05, 20, -22, gR, J.G_L, kay), J.K(0.19, 1.0, 26, -18, gR, J.G_L, kay)])
		var mt = cc.create_tween()
		mt.tween_property(cc, "global_position", b, 0.14)
		LazyFx.g("InuzukaV2").oluk(pj, pj.gp(a), pj.gp(b), 0.16, 0.13, 3.0, 0.07)   # tek ayak izi
		var r = _duz(b - a).cross(UP)
		for q in 4:
			Y._toz(pj, pj.gp(a.lerp(b, q / 3.0)) + UP * 0.12, 0.55, 0.5, r * (0.8 if q % 2 == 0 else -0.8) - _duz(b - a) * 0.5, Y.YER, 0.55)
		Sfx.play("step_sand", a, 1.0))
	pj.after(0.5, func():   # aynı dize: havaya uçurur
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or not pj.live(cc):
			return
		if x != null and pj.live(x):
			pj._face(cc, x)
		pj._kick_pose(cc, 0.3)
		MT.iz(pj, cc, "RightFoot", 0.30, 0.26, PAL, 0.05, 11)
		var f = _duz(cc.face_dir())
		var p = cc.global_position + UP * 0.6 + f * 1.0
		pj.shake(0.5)
		Sfx.play("punch", p, 0.8)
		var hs = pj.hit(cc, p, 1.9, pj.inf(cc, ID, 1.4, {"knock": 2.0, "launch": 13.0, "kind": "heavy", "hitstop": 0.1}))
		if hs.size() > 0:
			MT.vurus(pj, p, f, 1.2, PAL)
			var kx := [hs[0]]
			for q in 2:   # hedefle yükselen iki kısa altın hat
				var HH = []
				I.serit(pj, 0.42, 0.10 - 0.04 * q, PAL, func(u: float) -> Array:
					var e = VFX.canli(kx)
					if e != null and u < 0.7:
						HH.append(e.global_position + UP * 0.3 + f.cross(UP) * (0.22 if q == 0 else -0.18))
					if HH.size() > 7 or (u >= 0.7 and HH.size() > 1):
						HH.pop_front()
					return HH.duplicate() if HH.size() > 2 else []))
