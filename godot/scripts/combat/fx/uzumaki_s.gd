class_name UzumakiS
## Uzumaki S rütbe iki mühür (2026-12-31, kullanıcı isteği). Klanın kanon zincirleri ve girdap mühürleri üstüne ÖZGÜN teknikler.
## Kongō Fūsa: Haritsuke — sırttan ve yerden kalkan dev zincirler hedefi havada çarmıha gerer (dev yaratığı yere çeker), chakrasını zincirden
##   emer, sonunda yere çakar. Kullanan zincirleri tutarken yerinden oynayamaz; vurulursa zincirler çözülür.
## Uzushio Fūin: Ōuzu — yere açılan mühür yazısı girdaba döner: herkesi, mermileri ve ateşi içine çeker, sonunda tek noktaya mühürler.
##   Yerde kalan mühür izinin üstünde düşman chakra yoğuramaz.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const Z = preload("res://scripts/combat/fx/lib/zincir_lib.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const U2 = preload("res://scripts/combat/fx/uzumaki_v2.gd")
const UP := Vector3.UP
const ALTIN := [Color("9A3B14"), Color("FFB43C"), Color("FFF6DC")]
const GER_R := {"RightUpperArm": Vector3(-0.99, 0.18, 0.02), "RightLowerArm": Vector3(-0.97, 0.26, 0.05)}   # kollar iki yana gerili
const GER_L := {"LeftUpperArm": Vector3(0.99, 0.18, 0.02), "LeftLowerArm": Vector3(0.97, 0.26, 0.05)}
const CEK_R := {"RightUpperArm": Vector3(-0.55, -0.55, 0.60), "RightLowerArm": Vector3(0.05, 0.45, 0.88)}   # yumruklar göğüste, geriye asılır
const CEK_L := {"LeftUpperArm": Vector3(0.55, -0.55, 0.60), "LeftLowerArm": Vector3(-0.05, 0.45, 0.88)}
const KAL_R := {"RightUpperArm": Vector3(-0.35, 0.85, 0.40), "RightLowerArm": Vector3(-0.15, 0.95, 0.25)}
const KAL_L := {"LeftUpperArm": Vector3(0.35, 0.85, 0.40), "LeftLowerArm": Vector3(0.15, 0.95, 0.25)}

const UZU_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
instance uniform float ac = 0.0;
instance uniform float hiz = 0.0;     // birikmiş dönüş (tur)
instance uniform float top = 0.0;     // merkeze toplanma
instance uniform float fade = 1.0;
instance uniform float iz = 0.0;      // kalan mühür izi
float h2(vec2 p) { uvec2 q = uvec2(ivec2(floor(p)) + 32768); uint n = q.x * 1597334677u ^ q.y * 3812015801u; n = (n ^ (n >> 15u)) * 2246822519u; n ^= n >> 13u; return float(n >> 8u) / 16777215.0; }
float n2(vec2 p, float per) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); float x1 = mod(i.x + 1.0, per); float x0 = mod(i.x, per);
	return mix(mix(h2(vec2(x0, i.y)), h2(vec2(x1, i.y)), f.x), mix(h2(vec2(x0, i.y + 1.0)), h2(vec2(x1, i.y + 1.0)), f.x), f.y); }
void fragment() {
	float r = UV.y; float lr = log(max(r, 0.02));
	float don = hiz * (1.0 + 0.0 * r);
	float a = UV.x + don - lr * 0.42;                       // logaritmik sarmal
	float kol = fract(a * 5.0);
	float ana = smoothstep(0.0, 0.10, kol) * smoothstep(0.62, 0.30, kol);
	float kop = n2(vec2(a * 40.0, lr * 9.0 + hiz * 14.0), 40.0);
	float ince = pow(n2(vec2(a * 60.0, lr * 3.0 + hiz * 6.0), 60.0), 3.0);
	float kenar = exp(-abs(kol - 0.05) * 34.0) + 0.6 * exp(-abs(kol - 0.55) * 46.0);
	float der = smoothstep(0.75, 0.0, r);
	vec3 murek = mix(vec3(0.055, 0.018, 0.022), vec3(0.200, 0.050, 0.030), kop * ana);
	vec3 c = murek + vec3(1.0, 0.42, 0.10) * ince * 0.55 + vec3(1.0, 0.55, 0.16) * kenar * (0.55 + 0.6 * kop) + vec3(1.0, 0.90, 0.66) * pow(kenar, 3.0) * 0.9;
	c += vec3(1.0, 0.80, 0.45) * exp(-r * 13.0) * (0.6 + 2.2 * top);
	float dis = smoothstep(0.035, 0.0, abs(r - ac * 0.96)) * step(0.05, ac);
	c += vec3(1.0, 0.72, 0.30) * dis;
	float al = (0.55 + 0.45 * max(ana, kenar)) * (1.0 - smoothstep(ac * 0.90, ac, r + 0.05 * kop)) + dis * 0.7;
	al *= mix(1.0, 0.0, smoothstep(0.0, 0.25, r - (1.0 - top) ) * step(0.001, top));
	// kalan iz: yalnız ince yanık kollar
	float izl = clamp(kenar, 0.0, 1.0) * smoothstep(0.98, 0.7, r);
	c = mix(c, vec3(0.62, 0.20, 0.06) + vec3(1.0, 0.6, 0.2) * 0.25 * (0.5 + 0.5 * sin(TIME * 1.6 - r * 9.0)), iz); al = mix(al, izl * 0.95, iz);
	ALBEDO = c; ALPHA = clamp(al * fade, 0.0, 0.97);
}
"""


static func _mal() -> ShaderMaterial:
	return I.cached("uzs_uzu", func():
		var s := Shader.new()
		s.code = Game.sh(UZU_SH)
		var m := ShaderMaterial.new()
		m.shader = s
		return m)


static func _isik(pj, p: Vector3, e: float, r: float, sure: float) -> void:
	var l := OmniLight3D.new()
	l.light_color = ALTIN[1]
	l.light_energy = e
	l.omni_range = r
	pj.scene_add(l, p)
	var tw := l.create_tween()
	tw.tween_property(l, "light_energy", 0.0, sure).set_ease(Tween.EASE_IN)
	tw.tween_callback(l.queue_free)


# ------------------------------------------------------------------ Kongō Fūsa: Haritsuke
static func kongo_fusa_haritsuke(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 26.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Kongō Fūsa: zincirlerin gereceği hedef yok", Color(1, 0.85, 0.4))
		return
	var SON := 5.2
	pj.busy(c, SON)
	var d: Vector3 = pj._face(c, tt)
	var sd := d.cross(UP).normalized()
	var bs: float = clampf(pj.body_scale(tt), 1.0, 9.0)
	var dev := bs > 2.2                     # kuyruklu canavar / dev çağrı: kaldırılmaz, yere çekilir
	J.poz(pj, c, SON, 0.4, [J.K(0.0, 0.25, 0, 8, J.C_R, J.C_L, LG.LOW), J.K(0.30, 0.55, 0, 26, CEK_R, CEK_L, LG.LOW), J.K(0.46, 0.30, 0, -14, GER_R, GER_L, LG.LOW), J.K(1.2, 0.40, 0, -8, GER_R, GER_L, LG.LOW),
		J.K(1.45, 0.50, 0, 6, CEK_R, CEK_L, LG.LOW), J.K(3.9, 0.55, 0, 10, CEK_R, CEK_L, LG.LOW), J.K(4.25, 0.30, 0, -16, KAL_R, KAL_L, LG.LOW), J.K(4.45, 0.75, 0, 34, YERE(true), YERE(false), LG.LOW), J.K(SON, 0.3, 0, 8, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var kt := [tt]
	var cen: Vector3 = pj.gp(tt.global_position)
	var S := {"bit": -1.0, "t0": Time.get_ticks_msec(), "hp": float(c.get("hp"))}
	var KUC := 1.0 if not dev else 0.0
	var kalk := 2.6
	var sirt: Callable = J.kon(pj, c, "UpperChest", SON + 0.2)
	var KEM := ["RightHand", "LeftHand", "RightFoot", "LeftFoot", "UpperChest", "Hips"]
	var uc := []
	for k in KEM:
		uc.append(J.kon(pj, tt, k, SON + 0.2) if tt.get("model") else (func() -> Transform3D:
			var x = VFX.canli(kt)
			return Transform3D(Basis.IDENTITY, (x.global_position if x != null else cen) + UP * 0.9 * bs)))
	var coz := func(e: float) -> float:   # kopma / bitiş
		return smoothstep(SON - 0.55, SON - 0.05, e) if S["bit"] < 0.0 else smoothstep(0.0, 0.35, e - float(S["bit"]))
	var emme := func(e: float, z: float) -> float:   # chakra parlaması uçtan köke akar
		var v := smoothstep(0.10, 0.0, absf(fposmod(z + e * 1.1, 0.5) - 0.25)) * smoothstep(1.4, 1.7, e) * (1.0 - smoothstep(4.0, 4.2, e))
		return v + 1.2 * smoothstep(0.16, 0.0, absf(e - 1.15)) * smoothstep(0.7, 1.0, z)
	# 1) sırttan altı dev zincir: önce göğe yay çizer, sonra uzuvlara iner
	for k in 6:
		var s := -1.0 if k % 2 == 0 else 1.0
		var kat := k / 2
		var kk := k
		Z.zincir(pj, SON, func(e: float) -> Array:
			var A: Vector3 = (sirt.call() as Transform3D).origin - d * 0.14 + sd * s * (0.10 + 0.05 * kat) - UP * 0.10 * kat
			var B: Vector3 = (uc[kk].call() as Transform3D).origin
			var g := smoothstep(1.0, 1.35, e)
			var yk := (6.5 - kat * 1.5) * lerpf(1.0, 0.45, g) * sqrt(bs)
			return Z.bez3(A, A - d * lerpf(2.4, 0.8, g) + sd * s * (3.2 - kat * 0.7) * lerpf(1.0, 0.5, g) + UP * yk, B + (A - B) * 0.35 + sd * s * (2.6 - kat * 0.5) * lerpf(1.0, 0.35, g) + UP * yk * 0.9, B, 30), {"olc": 0.34 * (1.0 + 0.25 * (bs - 1.0)), "maks": 150, "bag": kc, "coz": coz,
			"uz": func(e): return clampf((e - 0.34 - kk * 0.045) / 0.42, 0.0, 1.0) ** 1.6, "ger": func(e): return smoothstep(1.05, 1.35, e), "isi": emme})
	# 2) yerden çapraz çakılan sekiz kazık zincir: hedefin çevresinden çıkıp gövdesinde kesişir
	for k in 8:
		var a := k * TAU / 8.0 + 0.2
		var o := Vector3(cos(a), 0, sin(a))
		var kk := k
		var R := (3.6 + (k % 2) * 1.2) * bs
		Z.zincir(pj, SON - 0.55, func(e: float) -> Array:
			var A: Vector3 = pj.gp(cen + o * R) - UP * 0.4 if kk < 0 else cen + o * R - UP * 0.4
			var B: Vector3 = (uc[4 + kk % 2].call() as Transform3D).origin
			var g := smoothstep(0.35, 0.7, e)
			return Z.bez3(A, A + UP * lerpf(4.5, 1.0, g) * sqrt(bs), B + o * lerpf(1.5, 0.6, g) * bs + UP * lerpf(2.6, 0.2, g) * sqrt(bs), B - o * 0.15 * bs, 20), {"olc": 0.30 * (1.0 + 0.25 * (bs - 1.0)), "maks": 80, "bag": kc,
			"uz": func(e): return clampf((e - 0.02 * kk) / 0.24, 0.0, 1.0), "ger": func(e): return smoothstep(0.4, 0.7, e),
			"isi": func(e, z): return emme.call(e + 0.55, z), "coz": func(e): return coz.call(e + 0.55)})
		pj.after(0.55 + 0.02 * k, func():
			var g: Vector3 = pj.gp(cen + o * R)
			J.catlak(pj, g, 0.9 * sqrt(bs), 3.0, 1.0)
			Y._tas(pj, g + UP * 0.1, 4, 5.0, 0.13))
	U2._ses(c.global_position, 1.2)
	pj.after(0.5, func():
		U2._ses(cen, 1.4)
		Sfx.play("earth", cen, 0.9, 0.9)
		pj.shake(0.45))
	var muh = Z.yer(pj, cen, 4.6 * sqrt(bs), 1.0, [Color("2A0D08"), Color("B8481A"), Color("FFD27A")])
	I.git(muh, "ac", 0.0, 1.0, 0.8, 0.6)
	I.git(muh, "fade", 1.0, 0.0, 0.7, SON - 0.6)
	I.sil(muh, SON + 0.2)
	pj.after(0.95, func():
		var x = VFX.canli(kt)
		if x != null and pj.live(x):
			pj.st(x, "bind", 3.6)
			pj.st(x, "sealed", 6.0)
			_isik(pj, x.global_position + UP * 1.2 * bs, 5.0, 9.0 * sqrt(bs), 0.5)
			Combat.popup_text(x.global_position + UP * 3.0 * bs, "Zincirlere gerildi!", Color(1, 0.85, 0.3))
			if x == Game.player:
				LazyFx.g("BijuModes").stop()   # zincir canavar chakrasını bastırır (Kushina - Kurama)
			J.poz(pj, x, 3.5, 0.3, [J.K(0.0, 0.0, 0, 0, GER_R, GER_L, LG.FIGHT), J.K(0.3, 0.0, 0, -12, GER_R, GER_L, LG.FIGHT), J.K(1.2, 0.0, 6, 14, GER_R, GER_L, LG.FIGHT), J.K(2.2, 0.0, -6, 18, GER_R, GER_L, LG.FIGHT), J.K(3.5, 0.0, 0, 24, GER_R, GER_L, LG.FIGHT)]))
	pj.after(0.95, func():
		pj.every(3.5, 0.0334, func(i, _k):
			var y = VFX.canli(kc)
			var x = VFX.canli(kt)
			if S["bit"] >= 0.0:
				return
			var e := (Time.get_ticks_msec() - int(S["t0"])) / 1000.0
			if y == null or not pj.live(y) or x == null or not pj.live(x) or float(y.get("hp")) < float(S["hp"]) - maxf(1.0, float(y.get("max_hp")) * 0.06):
				S["bit"] = e
				if y != null and x != null:
					_coz_bag(x)
					Combat.popup_text(y.global_position + UP * 2.4, "Zincirler çözüldü", Color(1, 0.8, 0.6))
				return
			var u: float = i * 0.0334
			if KUC > 0.0:   # çarmıh: havada asılı kalır
				var h := kalk * smoothstep(0.0, 0.45, u)
				x.global_position = Vector3(cen.x, cen.y + h + 0.05 * sin(u * 5.0), cen.z)
				if x is CharacterBody3D:   # talim kuklasının hızı yok
					x.velocity = Vector3.ZERO
			if i % 12 == 11:   # chakra emilir
				x.take_hit(pj.inf(y, "kongo_fusa_haritsuke", 0.16, {"knock": 0.0, "kind": "light"}))
				if x.get("chakra") != null:
					var al := minf(float(x.get("chakra")), float(x.get("max_chakra")) * 0.045 if x.get("max_chakra") != null else 4.0)
					x.set("chakra", float(x.get("chakra")) - al)
					y.set("chakra", minf(float(y.get("max_chakra")), float(y.get("chakra")) + al * 0.5))))
	pj.after(4.42, func():   # yere çakma
		var y = VFX.canli(kc)
		var x = VFX.canli(kt)
		if S["bit"] >= 0.0 or y == null or x == null or not pj.live(y) or not pj.live(x):
			return
		x.global_position = pj.gp(cen) + UP * 0.05
		_coz_bag(x)
		pj.hit(y, x.global_position + UP * 0.8, 3.4 * bs, pj.inf(y, "kongo_fusa_haritsuke", 2.7, {"knock": 0.0, "launch": -10.0, "kind": "heavy", "hitstop": 0.14}))
		pj.st(x, "stun", 1.0)
		var g: Vector3 = pj.gp(cen)
		J.catlak(pj, g, 4.5 * sqrt(bs), 6.0, 1.0)
		Y._tas(pj, g + UP * 0.2, 22, 9.0, 0.22)
		I.sac(pj, I.kiymik_mesh(), ALTIN, g + UP * 0.4, 30, 11.0, 0.6, 0.20, {"uzun": 3.0, "yon": UP * 0.6})
		for q in 10:
			var o := Vector3(cos(q * TAU / 10.0), 0, sin(q * TAU / 10.0))
			Y._toz(pj, g + o * 0.9 + UP * 0.2, 1.3, 0.8, o * 3.0 + UP * 0.5, Y.YER, 0.6)
		_isik(pj, g + UP * 1.2, 8.0, 12.0 * sqrt(bs), 0.6)
		pj.shake(1.0)
		Sfx.play("boom", g, 0.8, 1.0)
		U2._ses(g, 1.5))


static func _coz_bag(x: Node3D) -> void:
	var st = x.get("statuses")
	if st is Dictionary:
		st.erase("bind")


static func YERE(sag: bool) -> Dictionary:
	return U2.YERE_R if sag else U2.YERE_L


# ------------------------------------------------------------------ Uzushio Fūin: Ōuzu
static func uzushio_fuin_ouzu(pj, c: Node3D, t: Node3D) -> void:
	var SON := 5.4
	pj.busy(c, 1.25)
	var tt = pj.tg(c, t, 22.0)
	var d: Vector3 = pj.fwd(c, tt)
	var cen: Vector3 = pj.gp(tt.global_position if tt != null else c.global_position + d * 11.0)
	var R := 13.0 * sqrt(clampf(VFX.yog, 1.0, 1.6))
	J.poz(pj, c, 1.3, 0.55, [J.K(0.0, 0.2, 0, 0, J.C_R, J.C_L, LG.LOW), J.K(0.28, 0.15, -20, -10, KAL_R, KAL_L, LG.LOW), J.K(0.52, 0.95, 10, 38, YERE(true), YERE(false), LG.LOW), J.K(1.0, 0.95, 10, 38, YERE(true), YERE(false), LG.LOW), J.K(1.3, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var uz = I.mi(LazyFx.g("HyugaV2").yer_mesh(pj, cen, R, 0.0, 0.08), _mal())
	I.koy(pj, uz, cen)
	var ku := [uz]
	# elden merkeze koşan yazı şeridi
	var a0: Vector3 = pj.gp(c.global_position + d * 0.6)
	Z.harfler(pj, 26, 1.5, func(i: int, el: float) -> Array:
		var s := i / 25.0
		var p: Vector3 = a0.lerp(cen, s)
		p = pj.gp(p) + UP * 0.10
		var v := smoothstep(0.50 + s * 0.35, 0.56 + s * 0.35, el)
		return [Z.yatik(p + d.cross(UP) * 0.25 * sin(s * 12.0), d, 0.75 * v + 0.001), i * 3 + 1, 1.0, 1.0 - 0.6 * smoothstep(0.7, 1.1, el), v * (1.0 - smoothstep(1.1, 1.5, el))], [Color("1A1114"), Color("C2541C"), Color("FFD48A")])
	# girdapta dönen yazı: dıştan içe sürüklenir, içeri girdikçe hızlanır; sonunda sütun olup merkeze burgu gibi iner
	var N := 150
	Z.harfler(pj, N, SON, func(i: int, el: float) -> Array:
		var e := el - 0.75
		var f := fposmod(i * 0.61803, 1.0)
		var yas := fposmod(f + e * 0.16, 1.0)
		var r := R * 0.93 * (1.0 - yas) + 0.5
		var a := fposmod(i * 0.7548777, 1.0) * TAU - log(R / maxf(r, 0.6)) * 2.64 - e * 0.9
		var tp := smoothstep(3.35, 4.0, el)      # toplanma
		var o := Vector3(cos(a), 0, sin(a))
		var p := cen + o * r
		var yk := 0.16 + 0.9 * pow(yas, 2.0)
		var B: Transform3D = Z.yatik(p + UP * yk, o, lerpf(0.95, 0.42, yas))
		var al := smoothstep(0.0, 0.35, e - (1.0 - f) * 0.25) * smoothstep(0.0, 0.08, yas) * (1.0 - smoothstep(0.90, 1.0, yas))
		if tp > 0.0:
			var h := f * 7.0
			var in_ := smoothstep(4.15, 4.55, el)
			var ra := lerpf(1.5 + 0.5 * sin(h), 0.4, in_)
			var ac := i * 0.55 + el * 6.0
			var oo := Vector3(cos(ac), 0, sin(ac))
			var q := cen + oo * ra + UP * lerpf(h + 0.3, 0.2, in_ * in_)
			var dik := Transform3D(Basis(UP.cross(oo), UP, oo).scaled(Vector3.ONE * 0.62), q)
			B = Transform3D(Basis(B.basis.get_rotation_quaternion().slerp(dik.basis.get_rotation_quaternion(), tp)).scaled(Vector3.ONE * lerpf(B.basis.get_scale().x, 0.62, tp)), B.origin.lerp(dik.origin, tp))
			al = lerpf(al, 1.0, tp) * (1.0 - smoothstep(4.45, 4.62, el))
		return [B, i * 7 + 2, 1.0, 0.45 + 0.55 * maxf(yas, tp), al], [Color("1A0B0A"), Color("C2541C"), Color("FFDFA0")])
	var S := {"hiz": 0.0, "son": 0.0, "yut": 0, "bitti": false}
	# girdabın kabaran kolları: yerden yükselen altın dalga sırtları, merkeze doğru alçalıp yutulur
	for k in 5:
		var kk := k
		I.serit(pj, SON - 0.7, 1.1, [Color("5A1C0C"), Color("E07A22"), Color("FFD48A")], func(w: float) -> Array:
			var el := w * (SON - 0.7) + 0.6
			var ac := smoothstep(0.6, 1.6, el)
			var tp := smoothstep(3.5, 4.4, el)
			var o := []
			for j in 30:
				var s := j / 29.0
				var r := lerpf(R * 0.94 * ac * (1.0 - tp * 0.85), 0.7, s)
				var a := kk * TAU / 5.0 - log(R / maxf(r, 0.6)) * 2.64 - float(S["hiz"]) * TAU + 0.06   # yer boyasındaki kolun tam üstü
				o.append(cen + Vector3(cos(a), 0, sin(a)) * r + UP * (0.15 + 0.75 * sin(s * PI) * (0.6 + 0.4 * sin(s * 11.0 - el * 5.0 + kk)) * ac + tp * 2.4 * s))
			return o, {"sa": func(w, s): return 0.55 * sin(s * PI) * (1.0 - smoothstep(0.86, 0.92, w))})
	var tw = uz.create_tween()
	tw.tween_method(func(el: float):
		var u = VFX.canli(ku)
		if u == null:
			return
		var dt := el - float(S["son"])
		S["son"] = el
		S["hiz"] += dt * (0.10 + 0.34 * smoothstep(0.6, 1.8, el) + 0.9 * smoothstep(3.3, 4.2, el)) * (1.0 - smoothstep(4.5, 4.7, el))
		u.set_instance_shader_parameter("hiz", fposmod(float(S["hiz"]), 1000.0))
		u.set_instance_shader_parameter("ac", smoothstep(0.55, 1.35, el))
		u.set_instance_shader_parameter("top", 0.75 * smoothstep(3.5, 4.5, el) * (1.0 - smoothstep(4.55, 4.75, el)))
		u.set_instance_shader_parameter("iz", smoothstep(4.5, 4.8, el)), 0.0, SON, SON)
	pj.after(0.52, func():
		var y = VFX.canli(kc)
		if y != null:
			J.catlak(pj, pj.gp(y.global_position + d * 0.6), 1.3, 2.5, 1.0)
		Sfx.play("earth", a0, 0.8, 0.9)
		pj.shake(0.4))
	pj.after(0.9, func():
		Sfx.play("water", cen, 0.45, 1.2)
		Sfx.play("wind", cen, 0.6, 1.0)
		Combat.popup_text(cen + UP * 3.0, "Büyük girdap!", Color(1, 0.8, 0.35))
		pj.every(3.6, 0.0334, func(i, _k):
			var y: Node3D = VFX.canli(kc)
			if y == null:
				return
			var el: float = 0.9 + i * 0.0334
			var g := smoothstep(0.9, 2.2, el)
			for e in pj.enemies_near(y, cen, R):
				var v: Vector3 = cen - e.global_position
				v.y = 0.0
				var r := v.length()
				var ag := 1.0 / clampf(pj.body_scale(e), 1.0, 6.0)
				if r > 0.6:
					var n := v / r
					var hz := (3.0 + 6.0 * (1.0 - r / R)) * g * ag           # içe + girdap yönünde sürüklenme; koşan kenardan kaçabilir
					e.global_position += (n * hz + n.cross(UP) * hz * 0.55 * minf(1.0, r / 3.0)) * 0.0334
				if i % 15 == 14:
					pj.st(e, "slow", 0.7)
					e.take_hit(pj.inf(y, "uzushio_fuin_ouzu", 0.10, {"knock": 0.0, "kind": "light"}))
			for p in pj.get_tree().get_nodes_in_group("projectiles"):   # atılan her şey girdaba yutulur
				if is_instance_valid(p) and p.get("shooter") != y and p.global_position.distance_to(cen) < R:
					var q: Vector3 = p.global_position
					S["yut"] += 1
					I.sac(pj, I.kiymik_mesh(), ALTIN, q, 6, 3.0, 0.35, 0.10, {"uzun": 2.0})
					p.queue_free()
			if i % 15 == 0:
				load("res://scripts/world/tree_break.gd").sondur(cen, R)))   # ateş mühre çekilir
	pj.after(4.58, func():
		var y = VFX.canli(kc)
		if y == null:
			return
		S["bitti"] = true
		var k := 2.6 + minf(1.2, 0.2 * int(S["yut"]))      # yutulan her teknik mührü besler
		for e in pj.hit(y, cen + UP, 5.0, pj.inf(y, "uzushio_fuin_ouzu", k, {"knock": 0.0, "launch": 5.0, "kind": "heavy", "hitstop": 0.14})):
			if e is Node3D:
				pj.st(e, "sealed", 8.0)
		_isik(pj, cen + UP * 1.5, 11.0, 18.0, 0.7)
		I.sac(pj, I.kiymik_mesh(), ALTIN, cen + UP * 0.4, 46, 15.0, 0.7, 0.22, {"uzun": 3.4, "yon": UP * 0.3})
		J.catlak(pj, cen, 5.5, 5.0, 1.0)
		Y._tas(pj, cen + UP * 0.2, 16, 9.0, 0.2)
		pj.shake(1.0)
		Sfx.play("boom", cen, 0.7, 1.1)
		# kalan iz: üstünde duran düşman chakra yoğuramaz; kullanan ölünce ya da yazı solunca biter
		var L := 30.0
		pj.every(L, 0.4, func(_i, _k):
			var z: Node3D = VFX.canli(kc)
			if z != null and pj.live(z):
				for e in pj.enemies_near(z, cen, R * 0.9):
					pj.st(e, "sealed", 0.6), func():
			var u = VFX.canli(ku)
			if u != null:
				I.git(u, "fade", 1.0, 0.0, 1.5)
				I.sil(u, 1.6)))
