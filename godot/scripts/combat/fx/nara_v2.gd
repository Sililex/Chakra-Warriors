class_name NaraV2
## Nara (klan 232-234). Yere yapışık mürekkep kenarlı gölge: geniş kök, iğne uç; arkasında soluk mor kuru fırça katmanı, kilit
## anında içeri çekilir. Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const UP := Vector3.UP
const PAL := [Color("141422"), Color("1B1A2B"), Color("262538")]
const FRC := [Color("262538"), Color("514C61"), Color("6E6880")]


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func tik(p: Vector3) -> void:   # kilitte kuru tık
	Sfx.play("th_bone", p, 1.7, 0.5)


## Gölge dili + kuru fırça katmanı. b_fn hedef; bağ: kilit anı (dalga durur, hat gerilir, fırça içeri çekilir)
static func dil(pj, a_fn: Callable, b_fn: Callable, dur: float, en: float, uza: float, bag: float, kopus := 0.35) -> void:
	var faz = randf() * TAU
	var kav = (0.10 if randf() < 0.5 else -0.10)
	var yol = func(el: float, geri: float) -> Array:
		var a: Vector3 = a_fn.call()
		var b: Vector3 = b_fn.call()
		var d = b - a
		d.y = 0.0
		var L = d.length()
		var k = clampf((el - geri) / uza, 0.0, 1.0)
		k = 1.0 - pow(1.0 - k, 2.2)
		var kp = clampf((el - dur + kopus) / kopus, 0.0, 1.0)
		k *= 1.0 - kp * kp
		if L < 0.05 or k < 0.02:
			return []
		var yn = d / L
		var sd = yn.cross(UP)
		var ger = smoothstep(bag - 0.05, bag + 0.12, el)
		var N = clampi(int(L * 3.0), 12, 48)
		var o = []
		for i in N + 1:
			var s = float(i) / N * k
			var w = sin(s * PI) * kav * L * (1.0 - 0.75 * ger) + sin(s * L * 1.9 + faz + el * 6.0) * 0.16 * sin(s * PI) * (1.0 - ger)
			if kp > 0.0:   # bağ koparken uç zikzakla çekilir
				w += (1.0 if i % 4 < 2 else -1.0) * 0.20 * smoothstep(0.35, 1.0, float(i) / N) * smoothstep(0.0, 0.25, kp)
			var p = a + yn * L * s + sd * w
			p.y = Game.jutsu_floor_at(p).y + (0.075 if geri == 0.0 else 0.062)
			o.append(p)
		return o
	I.serit(pj, dur, en * 1.55, FRC, func(u: float) -> Array:
		return yol.call(u * dur, 0.07), {"yer": true, "sa": func(u: float, s: float):
			var el = u * dur
			var cek = 1.0 - smoothstep(bag - 0.02, bag + 0.10, el)
			return cek * (0.35 + 0.45 * sin(s * 46.0 + faz) * sin(s * 17.0)) * smoothstep(0.0, 0.2, s)})
	I.serit(pj, dur, en, PAL, func(u: float) -> Array: return yol.call(u * dur, 0.0), {"mod": 1.0, "yer": true})


# ================================================================== 233 Kage Kubi Shibari
static func kage_kubi(j, c: Node3D, t: Node3D) -> void:
	var pj = PathJutsu.get_pinst()
	var m = j._mult(c)
	if t == null or c.global_position.distance_to(t.global_position) > j.shadow_reach():
		Hud.msg("Kage Kubi Shibari: gölgen şu ışıkta oraya uzanmıyor", Color(0.8, 0.8, 0.9))
		return
	var hold = 4.0 * j.shadow_k()
	if t.has_method("apply_status"):
		t.apply_status("bind", hold)
	Sfx.play("genjutsu", c.global_position, 0.5)
	Sfx.play("th_shadow", c.global_position, 0.7)
	var kc := [c]
	var kt := [t]
	var sa := [c.global_position]
	var sb := [t.global_position]
	dil(pj, func():
		var q = VFX.canli(kc)
		if q != null:
			sa[0] = q.global_position
		return sa[0], func():
		var q = VFX.canli(kt)
		if q != null:
			sb[0] = q.global_position
		return sb[0], hold, 0.62, 0.38, 0.42)
	var bs = ClanJutsu.body_scale(t)
	pj.after(0.40, func():
		var x = VFX.canli(kt)
		if x == null:
			return
		tik(x.global_position)
		I.leke(pj, pj.gp(x.global_position), 0.62 * bs, PAL, 0.10, hold - 0.55, 0.3)
		_tirman(pj, x, hold - 0.45, bs))
	j._ticks(8, 0.5, func(_i):
		if is_instance_valid(t) and not t.is_dead():
			Combat.hit_sphere(c, t.global_position + UP, 1.0, {"dmg": 6.0 * m, "knock": 0.0, "kind": "light"}))


static func _tirman(pj, x: Node3D, dur: float, bs: float) -> void:
	var kx := [x]
	var kem = {}
	for b in ["LeftFoot", "RightFoot", "LeftLowerLeg", "RightLowerLeg", "LeftUpperLeg", "RightUpperLeg", "Hips", "Chest", "Neck"]:
		kem[b] = J.kon(pj, x, b, dur + 0.1)
	var yer = func(b: String) -> Vector3: return (kem[b].call() as Transform3D).origin
	# cilt üstündeki ince parmak gölgeleri: bilek → bacağın dış yüzü → bel → kürek
	for q in 5:
		var sol = q % 2 == 0
		var Yn = "Left" if sol else "Right"
		var kay = (q - 2) * 0.035
		var gec = 0.05 * q
		I.serit(pj, dur, 0.045 * bs, PAL, func(u: float) -> Array:
			var e = VFX.canli(kx)
			if e == null:
				return []
			var f = _duz(e.face_dir())
			var r = f.cross(UP) * (-1.0 if sol else 1.0)
			var el = u * dur
			var k = smoothstep(gec, 0.55 + gec, el)
			var son = 1.0 - smoothstep(dur - 0.25, dur, el)
			var P = [yer.call(Yn + "Foot") + r * 0.06 * bs, yer.call(Yn + "LowerLeg") + r * (0.085 + kay * 0.5) * bs + f * kay * bs, yer.call(Yn + "UpperLeg") + r * 0.12 * bs + f * kay * 1.4 * bs, yer.call("Hips") + r * 0.15 * bs - f * (0.06 + kay * 0.4) * bs + UP * 0.05 * bs, yer.call("Chest") + r * (0.07 + absf(kay)) * bs - f * 0.17 * bs, yer.call("Neck") + r * (0.05 + kay * 0.3) * bs - f * 0.12 * bs]
			var o = []
			var ust = k * son * 5.0
			for i in 26:
				var s = i / 25.0 * ust
				var a = mini(int(s), 4)
				o.append((P[a] as Vector3).cubic_interpolate(P[a + 1], P[maxi(a - 1, 0)], P[mini(a + 2, 5)], s - a))
			return o if ust > 0.05 else [], {"mod": 1.0, "incel": 0.6})
	# omuzun arkasında deriden kalkan beş parmak: önce yelpaze gibi açılır, sonra boynun iki yanında kapanır
	for q in 5:
		var yan = -1.0 if q < 2 else 1.0   # iki sol, üç sağ
		var sira = [0.0, 1.0, 0.0, 1.0, 2.0][q]
		I.serit(pj, dur, 0.075 * bs, [PAL[0], Color("262538"), Color("514C61")], func(u: float) -> Array:
			var e = VFX.canli(kx)
			if e == null:
				return []
			var el = u * dur
			var ac = smoothstep(0.50 + sira * 0.03, 0.78 + sira * 0.03, el)
			var kp = smoothstep(0.90 + sira * 0.045, 1.04 + sira * 0.045, el)
			var son = 1.0 - smoothstep(dur - 0.22, dur - 0.02, el)
			if ac * son < 0.03:
				return []
			var f = _duz(e.face_dir())
			var r = f.cross(UP)
			var n: Vector3 = yer.call("Neck")
			var kok = n - f * 0.15 * bs - UP * 0.10 * bs + r * yan * 0.03 * bs
			var yk = 0.02 + sira * 0.045
			var titre = sin(el * 11.0 + q) * 0.012 * (1.0 - kp) + kp * sin(el * 23.0 + q) * 0.004
			# açık: arkada yükselen kanca; kapalı: boynu saran yay
			var A = [kok, n + (r * yan * (0.22 + sira * 0.10) - f * 0.26 + UP * (0.16 + sira * 0.07)) * bs, n + (r * yan * (0.36 + sira * 0.07) - f * 0.12 + UP * (0.40 + sira * 0.05)) * bs, n + (r * yan * (0.26 + sira * 0.05) + f * 0.10 + UP * (0.50 + sira * 0.04)) * bs]
			var B = [kok, n + (r * yan * 0.11 - f * 0.10 + UP * yk) * bs, n + (r * yan * 0.115 + f * 0.04 + UP * yk) * bs, n + (r * yan * 0.02 + f * 0.125 + UP * (yk - 0.01)) * bs]
			var o = []
			for i in 15:
				var s = i / 14.0 * 3.0 * ac * son
				var a = mini(int(s), 2)
				var z = s - a
				var pa = (A[a] as Vector3).cubic_interpolate(A[a + 1], A[maxi(a - 1, 0)], A[mini(a + 2, 3)], z)
				var pb = (B[a] as Vector3).cubic_interpolate(B[a + 1], B[maxi(a - 1, 0)], B[mini(a + 2, 3)], z)
				o.append(pa.lerp(pb, kp) + UP * titre)
			return o, {"mod": 1.0, "incel": 0.75})
	pj.after(1.02, func():
		var e = VFX.canli(kx)
		if e != null:
			tik(e.global_position + UP * 1.4))


# ================================================================== 234 Kage Nageami Shibari
static func kage_nageami_shibari_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var d = Jutsu._aim(c, t)
	d.y = 0.0
	d = d.normalized() if d.length() > 0.01 else c.face_dir()
	var L = minf(20.0, Jutsu.shadow_reach())
	var kc := [c]
	var o0 := [c.global_position]
	var merkez = func() -> Vector3:
		var q = VFX.canli(kc)
		if q != null:
			o0[0] = q.global_position
		return o0[0]
	var sab: Vector3 = c.global_position
	var U = []
	const DUR := 4.0
	for k in 7:   # atılan ağın ipleri
		var dd = d.rotated(UP, (k - 3) * 0.16)
		var e_p = sab + dd * L * randf_range(0.85, 1.0)
		U.append(e_p)
		dil(pj, merkez, func(): return e_p, DUR, 0.24, 0.42 + 0.02 * absf(k - 3), 0.50, 0.45)
	var kat = clampi(int(L / 2.2), 4, 9)
	for h in kat:   # ara bağlar: gözler ip uçları geçtikten sonra düğümlenir
		var s0 = (h + 1.0) / (kat + 0.6)
		pj.after(0.10 + 0.34 * s0, func():
			I.serit(pj, DUR - 0.5 - 0.34 * s0, 0.13, PAL, func(u: float) -> Array:
				var ac = smoothstep(0.0, 0.06, u) * (1.0 - smoothstep(0.90, 1.0, u))
				if ac < 0.02:
					return []
				var o = []
				for i in 31:
					var w = i / 30.0 * 6.0
					var a = mini(int(w), 5)
					var z = w - a
					var s = s0 - 0.35 / kat * sin(z * PI) * (1.0 if h % 2 == 0 else -1.0) * ac   # sarkık göz kenarı
					var p = sab.lerp(U[a], s).lerp(sab.lerp(U[a + 1], s), z)
					p.y = Game.jutsu_floor_at(p).y + 0.07
					o.append(p)
				return o, {"mod": 1.0, "yer": true, "sa": func(u: float, _s): return smoothstep(0.0, 0.05, u)}))
	Sfx.play("genjutsu", c.global_position, 0.5)
	Sfx.play("th_shadow", c.global_position, 0.8)
	pj.after(0.45, func():
		var cc = VFX.canli(kc)
		if cc == null:
			return
		var sira = 0
		for e in pj.enemies_near(cc, cc.global_position, L + 1.0):
			var v = e.global_position - cc.global_position
			v.y = 0
			if v.length() > 0.1 and v.normalized().dot(d) > cos(0.6):
				pj.st(e, "bind", 3.5)
				Combat.popup_text(e.global_position + UP * 2.5, "Gölge ağı!", Color(0.6, 0.55, 0.8))
				if sira < 8:
					_goz(pj, e, 3.4, sira * 0.04)
				sira += 1)


static func _goz(pj, x: Node3D, dur: float, bekle: float) -> void:   # ağın gözü her bileği ayrı ayrı daraltır
	var kx := [x]
	var bs = ClanJutsu.body_scale(x)
	for q in 2:
		var ay = J.kon(pj, x, "LeftFoot" if q == 0 else "RightFoot", dur + 0.1)
		var g0 = bekle + 0.10 + q * 0.14
		for h in 2:
			I.serit(pj, dur, (0.10 - 0.03 * h) * bs, PAL, func(u: float) -> Array:
				if VFX.canli(kx) == null:
					return []
				var el = u * dur
				var k = smoothstep(g0, g0 + 0.16, el)
				var son = 1.0 - smoothstep(dur - 0.3, dur, el)
				var p: Vector3 = ay.call().origin
				var y = Game.jutsu_floor_at(p).y
				var r = lerpf(0.75, 0.115, k) * bs
				var o = []
				for i in 21:
					var a = i / 20.0 * TAU * son + q
					var kose = 1.0 + 0.16 * (1.0 - k) * cos(a * 4.0)   # köşeli göz, sıkışınca yuvarlanır
					o.append(Vector3(p.x + cos(a) * r * kose, lerpf(y + 0.08, maxf(p.y + 0.02, y + 0.10) + 0.06 * h * bs, k), p.z + sin(a) * r * kose))
				return o if son > 0.05 else [], {"mod": 1.0, "yer": h == 0, "incel": 0.0})
		pj.after(g0 + 0.15, func():
			var e = VFX.canli(kx)
			if e != null:
				tik(e.global_position))
