class_name TenroKlanV2
## Tenrō klanı (klan 299, 303, 306): baskı noktası dövüşü, mühür sökme ve Gokuraku no Hako. Kutu ve kanatlı kukla
## plan/blender/kukla/hako.py modelleri (kendi tasarımımız). Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const DAMGA = preload("res://scripts/combat/fx/katon_v2/katon_tenro.gd")
const UP := Vector3.UP
const PAL := [Color("501B26"), Color("C53C22"), Color("FFB94B")]
const TUY := [Color("1C1219"), Color("4A3541"), Color("A4604A")]
const BOX_DUR := 14.0
const BOX_R := 15.0
const BOX_CHAKRA := 2500.0
const TEKME_R := {   # sağ tekme düz ileri
	"LeftUpperLeg": Vector3(0.12, -0.96, 0.05), "LeftLowerLeg": Vector3(0.03, -0.96, -0.28), "LeftFoot": Vector3(0.35, -0.4, 0.80),
	"RightUpperLeg": Vector3(-0.10, 0.05, 0.99), "RightLowerLeg": Vector3(-0.02, 0.02, 1.0), "RightFoot": Vector3(-0.02, 0.92, 0.38)}
const DIK_R := {"RightUpperArm": Vector3(0.02, 0.10, 0.99), "RightLowerArm": Vector3(0.10, 0.16, 0.98)}

const KUTU_SH := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled, cull_disabled;
instance uniform float kor = 0.0;
instance uniform float golge = 0.0;
instance uniform float solma = 0.0;
varying vec3 vp;
float h2(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n2(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y); }
void vertex() { vp = VERTEX; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
uint hd_u(vec3 hd_vp) { uvec3 hd_vq = floatBitsToUint(hd_vp + vec3(0.5)); uint hd_vh = (hd_vq.x * 1597334677u) ^ ((hd_vq.y ^ (hd_vq.y >> 15u)) * 3812015801u) ^ ((hd_vq.z ^ (hd_vq.z >> 13u)) * 2798796415u); hd_vh = (hd_vh ^ (hd_vh >> 15u)) * 2246822519u; hd_vh = (hd_vh ^ (hd_vh >> 13u)) * 3266489917u; return hd_vh ^ (hd_vh >> 16u); }
float hd_c(vec3 hd_vi) { return float(hd_u(hd_vi) >> 8u) / 16777216.0; }
float hd_g(vec3 hd_vp) { vec3 hd_vi = floor(hd_vp), hd_vf = hd_vp - hd_vi; hd_vf = hd_vf * hd_vf * (3.0 - 2.0 * hd_vf); return clamp((mix(mix(mix(hd_c(hd_vi), hd_c(hd_vi + vec3(1.0, 0.0, 0.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 0.0)), hd_c(hd_vi + vec3(1.0, 1.0, 0.0)), hd_vf.x), hd_vf.y), mix(mix(hd_c(hd_vi + vec3(0.0, 0.0, 1.0)), hd_c(hd_vi + vec3(1.0, 0.0, 1.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 1.0)), hd_c(hd_vi + vec3(1.0, 1.0, 1.0)), hd_vf.x), hd_vf.y), hd_vf.z) - 0.5) * 1.5 + 0.5, 0.0, 1.0); }
float hd_e3(vec3 hd_vp) { return hd_g(hd_vp) * 0.68 + hd_g(hd_vp * 2.3 + vec3(7.0)) * 0.32; }
float hd_e2(vec2 hd_vp) { return hd_e3(vec3(hd_vp, 0.37)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	vec3 c = pow(COLOR.rgb, vec3(2.2));
	float a = COLOR.a;
	float g = n2(vp.xy * 1.9 + vp.z * 1.3) * 0.6 + n2(vp.zy * 6.0 + vp.x * 5.0) * 0.4;
	vec3 em = vec3(0.0);
	if (a > 0.9) {
		c = pow(c, vec3(0.92)) * mix(0.95, 1.75, smoothstep(0.25, 0.75, g));
		float yar = hd_sm(0.022, 0.0, abs(n2(vp.xy * 1.1 + vp.z * 0.9 + g * 0.5) - 0.5)) * smoothstep(0.45, 0.7, n2(vp.xy * 0.7 + 9.0));
		em += vec3(0.85, 0.16, 0.04) * yar * kor * 0.9;
	} else if (a > 0.7) {
		c *= mix(0.45, 0.80, g);
	} else if (a > 0.5) {
		c *= mix(0.80, 1.20, n2(vec2(vp.x * 30.0 + vp.y * 22.0, vp.y * 3.0)));
	} else if (a > 0.3) {
		c *= 0.35 + 0.65 * kor;
		em += mix(vec3(0.55, 0.05, 0.02), vec3(1.0, 0.45, 0.10), g) * kor * 1.5;
	}
	c *= 1.0 - golge * 0.72;
	ALBEDO = min(c, vec3(0.62));
	EMISSION = em;
	ROUGHNESS = 1.0;
	{ hd_k *= ((solma > 0.001) ? hd_ken((n2(vp.xy * 9.0 + vp.z * 7.0) * 0.8 + 0.2 * hd_e2((vp.xy * 30.0)*0.55)) - (solma * 1.02)) : 1.0); }
	if (hd_k < 0.5) { discard; }
}
"""

const GIRDAP_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
instance uniform float guc = 0.0;
instance uniform float hiz = 1.0;
float h1(float x) { uint krm_h = floatBitsToUint(x) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n1(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); float w = i.y * 57.0;
	return mix(mix(h1(mod(i.x, 9.0) + w), h1(mod(i.x + 1.0, 9.0) + w), f.x), mix(h1(mod(i.x, 9.0) + w + 57.0), h1(mod(i.x + 1.0, 9.0) + w + 57.0), f.x), f.y); }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	{ hd_k *= (hd_ken((1.0) - (r))); }
	float a = atan(p.y, p.x) / 6.28318 + 0.5;
	float l = log(r + 0.05);
	float s = n1(vec2(fract(a + l * 0.35 + mod(TIME * 0.12, 1.0)) * 9.0, mod(l * 3.2 + TIME * 1.9, 97.0)));
	float t = smoothstep(0.35, 0.85, s) * smoothstep(0.10, 0.75, r);
	vec3 c = mix(vec3(0.012, 0.004, 0.006), vec3(0.20, 0.022, 0.02), t);
	c = mix(c, vec3(0.80, 0.16, 0.04), smoothstep(0.72, 0.95, s) * smoothstep(0.35, 0.95, r));
	ALBEDO = c * guc;
	if (hd_k < 0.5) { discard; }
}
"""

static var _sahne := {}


static func _yuzde(f: Vector3) -> Basis:
	return Basis.looking_at(f, UP if absf(f.normalized().y) < 0.98 else Vector3.RIGHT)


## Avuç temasında dışa açılan kısa patlama çiçeği: taç yapraklar dönerek açılır, uçları korlaşıp dökülür
static func cicek(pj, p: Vector3, f: Vector3, r: float, n: int, dur := 0.42) -> void:
	var b := _yuzde(f)
	var f0 := randf() * TAU
	for kat in 2:
		var m := n if kat == 0 else maxi(4, n - 3)
		var x = I.suru(pj, I.yaprak_mesh(), PAL, m, dur, func(i: int, u: float) -> Array:
			var ac := 1.0 - pow(1.0 - clampf(u * 2.6, 0.0, 1.0), 3.0)
			var a := f0 + i * TAU / m + kat * 0.4 + 0.5 * ac * (1.0 if kat == 0 else -1.0)
			var dis := b.x * cos(a) + b.y * sin(a)
			var geri := smoothstep(0.45, 1.0, u)
			var y := (dis * (0.55 + 0.45 * ac) - f * (0.75 - 0.55 * ac + 0.7 * geri) * (1.0 if kat == 0 else 1.5)).normalized()
			var z := f.cross(y).cross(y).normalized()
			var s := r * (0.62 if kat == 0 else 0.42) * ac * (1.0 - geri * 0.75)
			var q := p + dis * r * (0.42 if kat == 0 else 0.24) * ac - f * r * 0.12 + Vector3.DOWN * geri * geri * 0.22 + dis * geri * r * 0.35
			return [Transform3D(Basis(y.cross(z), y, z).scaled(Vector3(0.95, 1.25, 1.0) * maxf(0.001, s)), q), lerpf(0.95 if kat == 1 else 0.70, 0.10, geri), 1.0 - smoothstep(0.75, 1.0, u)])
		x.extra_cull_margin = 4.0
	I.nokta(pj, p, r * 0.55, [PAL[1], PAL[2], Color("FFF3D6")], 0.015, 0.03, 0.12, {"yildiz": 1.0})
	for q in 3:   # yanık kırıntısı
		var a := randf() * TAU
		var v: Vector3 = (b.x * cos(a) + b.y * sin(a)) * randf_range(1.2, 2.2) - f * 0.6
		I.serit(pj, 0.40, 0.030, PAL, func(u: float) -> Array:
			var o := []
			for i in 6:
				var s := maxf(0.0, u - 0.05 * i) * 0.40
				o.append(p + v * s + Vector3.DOWN * 3.0 * s * s)
			return o, {"sa": func(u: float, _s): return 1.0 - u})


# ------------------------------------------------------------------ 299 Happa Shō
static func kusakage_happasho(pj, c: Node3D, t: Node3D) -> void:
	const ID := "kusakage_happasho"
	var tt = pj.tg(c, t, 10.0)
	if tt == null or not pj.live(tt):
		if c is Player:
			Hud.msg(LazyFx.g("Lang").t("Happa Shō: vuracak kimse yok (yakın menzil)."), Color(1.0, 0.8, 0.5))
		return
	pj.busy(c, 1.4)
	var m: float = Jutsu._mult(c)
	var others: Array = []
	for e in pj.enemies_near(c, c.global_position, 7.0):
		if e != tt and others.size() < 3:
			others.append(e)
	var seq: Array = others + [tt, tt, tt]
	var moves := ["jab", "kick", "cross", "hook", "kick", "cross"]
	var n := seq.size()
	# her vuruştan önce omuz rakipten saklanır (beden yan döner), sonra o omuzdan açılır
	var KY := [J.K(0.0, 0.35, 48.7, 2.9, J.C_R, J.G_L, LG.SHIFT)]
	for k in n:
		var tk := 0.05 + k * 0.17
		var son := k == n - 1
		var tekme: bool = moves[k % 6] == "kick" and not son
		var sag := k % 2 == 0 or tekme or son
		if k > 0:
			KY.append(J.K(tk - 0.075, 0.50, rad_to_deg(1.05 if sag else -1.05), 8.0, J.C_R, J.C_L, LG.SHIFT if sag else LG.PIVOT_L))
		if son:
			KY.append(J.K(tk + 0.01, 0.40, -25.8, 5.7, DIK_R, J.C_L, LG.STEPIN))
			KY.append(J.K(tk + 0.22, 0.44, -28.6, 6.9, DIK_R, J.C_L, LG.STEPIN))
		elif tekme:
			KY.append(J.K(tk + 0.015, 0.06, -20.1, -12.6, J.G_R, J.G_L, TEKME_R))
		elif sag:
			KY.append(J.K(tk + 0.015, 0.36, -40.1, 5.7, J.V_R, J.C_L, LG.PIVOT))
		else:
			KY.append(J.K(tk + 0.015, 0.36, 40.1, 5.7, J.C_R, J.V_L, LG.PIVOT_L))
	var top := 0.05 + (n - 1) * 0.17 + 0.48
	KY.append(J.K(top, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT))
	J.poz(pj, c, top, 0.06, KY)
	var kc := [c]
	for k in n:
		var e: Node3D = seq[k]
		var ke := [e]
		var last := k == n - 1
		pj.after(0.05 + k * 0.17, func():
			var x = VFX.canli(kc)
			var h = VFX.canli(ke)
			if x == null or h == null or not pj.live(x) or not pj.live(h):
				return
			var to: Vector3 = h.global_position - x.global_position
			to.y = 0.0
			var side: Vector3 = to.normalized().cross(UP) * (0.7 if k % 2 == 0 else -0.7)
			var stop: Vector3 = h.global_position - to.normalized() * 1.05 + side
			var from: Vector3 = x.global_position
			var tw: Tween = x.create_tween()
			tw.tween_property(x, "global_position", Vector3(stop.x, x.global_position.y, stop.z), 0.07)
			# kayış izi: ayak hizasında kavisli tek kuşak
			var yan: Vector3 = side.normalized() * 0.45
			I.serit(pj, 0.26, 0.20, PAL, func(u: float) -> Array:
				var o := []
				var bas := smoothstep(0.35, 1.0, u)
				for i in 12:
					var s := lerpf(bas, minf(1.0, u * 4.0), i / 11.0)
					o.append(from.lerp(Vector3(stop.x, from.y, stop.z), s) + yan * sin(s * PI) + UP * (0.18 + 0.10 * s))
				return o, {"sa": func(u: float, s: float): return s * (1.0 - u)})
			Y._toz(pj, pj.gp(from) + UP * 0.12, 0.40, 0.4, -to.normalized() * 0.4, Y.YER, 0.5)
			if x.has_method("face_to"):
				x.face_to(h.global_position)
			var fw: Vector3 = to.normalized() if to.length() > 0.01 else Vector3.FORWARD
			var tekme: bool = moves[k % 6] == "kick" and not last
			var at: Vector3 = h.global_position + UP * (0.8 if tekme else 1.3)
			if last:
				var neck: Vector3 = h.global_position + UP * 1.45
				cicek(pj, h.global_position + UP * 1.22 - fw * 0.26, fw, 0.85, 9, 0.55)
				pj.hit(x, neck, 1.2, pj.inf(x, ID, 0.6 * m, {"knock": 14.0, "launch": 3.5, "kind": "heavy", "hitstop": 0.1, "melee": true, "dir": fw}))
				var big: bool = float(h.get("size") if h.get("size") != null else 1.0) >= 2.0
				if pj.live(h):
					pj.st(h, "stun", 1.2 if big else 2.6)
					Combat.popup_text(h.global_position + UP * 2.4, LazyFx.g("Lang").t("Baskı noktası!"), Color(0.8, 0.9, 1.0))
					I.nokta(pj, UP * 1.42 - fw * 0.12, 0.10, PAL, 0.05, 0.6, 0.4, {"ana": h})   # boyundaki baskı noktası
				Sfx.play("hit_heavy", neck, 1.0, 0.8)
				Sfx.play("fire", neck, 1.8, 0.5)
				pj.shake(0.25)
			else:
				if tekme:   # tekme çiçek açmaz: ayak yayının ucu
					var R := fw.cross(UP)
					I.serit(pj, 0.22, 0.17, PAL, func(u: float) -> Array:
						var o := []
						for i in 12:
							var a := lerpf(maxf(-1.9, -2.2 + u * 2.2), minf(0.25, -2.2 + u * 9.0), i / 11.0)
							o.append(at - fw * 0.35 + R * sin(a) * 0.9 * 0.5 + fw * (cos(a) - 1.0) * 0.8 + UP * (a * 0.32))
						return o, {"sa": func(u: float, s: float): return s * (1.0 - u)})
					I.nokta(pj, at - fw * 0.25, 0.28, PAL, 0.01, 0.03, 0.09, {"yildiz": 1.0})
				else:
					cicek(pj, at - fw * 0.28, fw, 0.46, 7, 0.34)
				pj.hit(x, at, 1.2, pj.inf(x, ID, 0.18 * m, {"knock": 9.0, "launch": 2.0, "kind": "heavy", "hitstop": 0.03, "melee": true, "dir": fw}))
				Sfx.play("punch", at, randf_range(1.0, 1.3), 0.6))


# ------------------------------------------------------------------ 303 Tenrō Kai
static func tenro_kai(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	J.poz(pj, c, 0.62, 0.22, [J.K(0.0, 0.25, 0.0, 5.7, J.G_R, J.G_L, LG.FIGHT), J.K(0.14, 0.40, 22.9, 6.9, J.C_R, J.V_L, LG.SHIFT),
		J.K(0.24, 0.30, -25.8, 2.3, J.V_R, J.C_L, LG.PIVOT), J.K(0.42, 0.34, 31.5, 0.0, J.C_R, J.G_L, LG.SHIFT), J.K(0.62, 0.12, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var who: Array = []
	for f in c.get_tree().get_nodes_in_group("fighters"):
		if not pj.live(f) or f.global_position.distance_to(c.global_position) > 8.0:
			continue
		if f != c and Combat.hostile(c, f):
			continue
		if f.has_meta("tenro") or (f.has_method("has_status") and (f.has_status("sealed") or f.has_status("bind"))):
			who.append(f)
	if who.is_empty():
		if c is Player:
			Hud.msg(LazyFx.g("Lang").t("Tenrō Kai: çözülecek bir mühür yok."), Color(1.0, 0.8, 0.5))
		return
	for f in who:
		var rc = (f.get_meta("tenro") if f.has_meta("tenro") else null)
		if rc is Dictionary and is_instance_valid(rc.get("node")):
			DAMGA._sil(rc["node"])
		_sok(pj, c, f)
		f.remove_meta("tenro")
		var st = f.get("statuses")
		if st is Dictionary:
			(st as Dictionary).erase("sealed")
			(st as Dictionary).erase("bind")
		Combat.popup_text(f.global_position + UP * 2.3, LazyFx.g("Lang").t("Mühür çözüldü"), Color(1.0, 0.75, 0.45))
	Sfx.play("fire", c.global_position, 1.5, 0.4)
	Sfx.play("seal", c.global_position, 0.8, 0.6)


## Zindan çizgileri en dış uçlarından geri sökülür: her uzuvdan göğse çekilen köşeli hat, sonda göğüste tek kıvılcım söner
static func _sok(pj, c: Node3D, f: Node3D) -> void:
	var kf := [f]
	var bs: float = pj.body_scale(f)
	var goz: Vector3 = f.face_dir() if f.has_method("face_dir") else Vector3.FORWARD
	var gg := func() -> Vector3:
		var x = VFX.canli(kf)
		return x.global_position + UP * 1.18 * bs + goz * 0.20 * bs if x != null else Vector3.INF
	var uc := [["RightHand", 0.75], ["LeftHand", 0.75], ["RightFoot", 0.1], ["LeftFoot", 0.1], ["Head", 1.6]]
	for q in uc.size():
		var ad: String = uc[q][0]
		var oran: float = uc[q][1]
		pj.after(q * 0.035, func():
			I.serit(pj, 0.62, 0.060 * bs, PAL, func(u: float) -> Array:
				var x = VFX.canli(kf)
				if x == null:
					return []
				var A: Vector3 = I.kemik(x, ad, oran) + goz * 0.10 * bs
				var B: Vector3 = gg.call()
				var o := []
				var yn := (B - A).cross(goz).normalized()
				var uzk := 1.0 - smoothstep(0.12, 0.88, u)   # dış uç göğse çekilir
				for i in 13:
					var s := (1.0 - uzk) + uzk * i / 12.0
					var kose := absf(fposmod(s * 3.0, 1.0) - 0.5) * 2.0   # köşeli zindan hattı
					kose = clampf(kose * 2.2 - 0.6, 0.0, 1.0) - 0.5
					o.append(A.lerp(B, s) + yn * kose * 0.13 * bs * (1.0 - s * s))
				return o, {"incel": 0.3, "sa": func(u: float, _s): return smoothstep(0.0, 0.08, u)}))
	pj.after(0.50, func():   # göğüste son kıvılcım: parlar, küçülür, söner
		var x = VFX.canli(kf)
		if x == null:
			return
		var p: Vector3 = goz * 0.24 * bs + UP * 1.18 * bs
		I.nokta(pj, p, 0.30 * bs, PAL, 0.05, 0.04, 0.12, {"yildiz": 1.0, "ana": x})
		I.nokta(pj, p, 0.09 * bs, PAL, 0.08, 0.30, 0.30, {"ana": x})
		Sfx.play("click", x.global_position + p, 0.7, 0.6)
		pj.after(0.42, func():
			var y = VFX.canli(kf)
			if y != null:
				I.nokta(pj, y.global_position + p + UP * 0.10, 0.17 * bs, Y.YER, 0.1, 0.1, 0.5, {"sis": 1.0, "a": 0.5})))


# ------------------------------------------------------------------ 306 Gokuraku no Hako
static func _model(ad: String) -> Dictionary:
	if not _sahne.has(ad):
		_sahne[ad] = load("res://assets/fx_bl/kukla/%s.glb" % ad)
	var n: Node3D = (_sahne[ad] as PackedScene).instantiate()
	var o := {"kok": n}
	for g in n.find_children("*", "MeshInstance3D", true, false):
		g.material_override = I.cached("kutu_mat", func():
			var s := Shader.new()
			s.code = Game.sh(KUTU_SH)
			var m := ShaderMaterial.new()
			m.shader = s
			return m)
		o[String(g.name)] = g
	return o


static func _kap(P: Dictionary, k: float) -> void:   # üst kapak: iki yarı dış menteşeden kalkar
	if is_instance_valid(P["kapakR"]):
		P["kapakR"].rotation.z = -k
		P["kapakL"].rotation.z = k


## Kanat eklemleri: ac 0 katlı .. 1 açık; tm çırpma
static func _kanat(S: Dictionary, ad: String, ac: float, tm: float, guc := 1.0) -> void:
	var sx := 1.0 if ad == "R" else -1.0
	var a := [lerpf(74.0, 14.0 + 24.0 * guc * sin(tm), ac), lerpf(-152.0, -16.0 + 17.0 * guc * sin(tm - 0.7), ac), lerpf(-14.0, -10.0 + 15.0 * guc * sin(tm - 1.3), ac)]
	for q in 3:
		var n = S["kanat%s%d" % [ad, q]]
		if is_instance_valid(n):
			n.rotation = Vector3(0, 0, sx * deg_to_rad(a[q]))


static func _telek_yagmuru(pj, p: Vector3, r: float, n: int, dur: float) -> void:   # üstten sallanarak süzülen telekler
	var T := []
	for i in n:
		var a := randf() * TAU
		var q := p + Vector3(cos(a), 0, sin(a)) * r * sqrt(randf())
		T.append([q, randf_range(0.0, 0.45), randf() * TAU, randf_range(0.55, 1.05), pj.gp(q).y + 0.05])
	I.suru(pj, I.tuy_mesh(), TUY, n, dur, func(i: int, u: float) -> Array:
		var q: Array = T[i]
		var e := clampf((u - q[1] * 0.6) / 0.62, 0.0, 1.0)
		var w: float = q[2] + e * 9.0
		var b: Vector3 = q[0]
		var o := Vector3(sin(w), 0, cos(w * 0.7)) * 0.7 * e
		var y := maxf(q[4], lerpf(b.y + randf() * 0.0, q[4], e))
		var yat := smoothstep(0.90, 1.0, e)
		var bb := Basis.from_euler(Vector3(1.2 + 0.5 * sin(w) * (1.0 - yat), q[2], 0.8 * cos(w) * (1.0 - yat)))
		return [Transform3D(bb.scaled(Vector3.ONE * q[3] * smoothstep(0.0, 0.06, e + 0.001)), Vector3(b.x, y, b.z) + o), 0.45 + 0.35 * sin(w), 1.0 - smoothstep(0.90, 1.0, u)])


static func gokuraku_no_hako(pj, c: Node3D, t: Node3D) -> void:
	var mc: float = float(c.get("max_chakra")) if c.get("max_chakra") != null else 0.0
	var jin: bool = (c is Player and String(Game.profile.get("jinchuriki", "")) != "") or (c.get("arch") is Dictionary and (c.arch as Dictionary).has("beast"))
	if not jin and mc < BOX_CHAKRA:
		if c is Player:
			Hud.msg(LazyFx.g("Lang").t("Kutuyu açmaya chakran yetmiyor: bir jinchūriki'nin chakrası ya da 2500 azami chakra gerekir."), Color(1.0, 0.6, 0.5))
		return
	pj.busy(c, 1.2)
	const YERE_R := {"RightUpperArm": Vector3(-0.38, -0.72, 0.58), "RightLowerArm": Vector3(0.05, -0.95, 0.30)}
	const YERE_L := {"LeftUpperArm": Vector3(0.38, -0.72, 0.58), "LeftLowerArm": Vector3(-0.05, -0.95, 0.30)}
	J.poz(pj, c, 1.2, 0.2, [J.K(0.0, 0.3, 0.0, -5.7, J.C_R, J.C_L, LG.SHIFT), J.K(0.16, 1.0, 0.0, 27.5, YERE_R, YERE_L, LG.LOW), J.K(0.70, 0.95, 0.0, 24.1, YERE_R, YERE_L, LG.LOW),
		J.K(0.92, 0.35, 0.0, -8.6, {"RightUpperArm": Vector3(-0.75, 0.35, 0.55), "RightLowerArm": Vector3(-0.35, 0.80, 0.45)}, {"LeftUpperArm": Vector3(0.75, 0.35, 0.55), "LeftLowerArm": Vector3(0.35, 0.80, 0.45)}, LG.FIGHT),
		J.K(1.2, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var fw: Vector3 = pj.fwd(c, t)
	fw.y = 0.0
	fw = fw.normalized() if fw.length() > 0.05 else Vector3.FORWARD
	var at: Vector3 = pj.gp(c.global_position + fw * 11.0)
	var box := Node3D.new()
	pj.get_tree().current_scene.add_child(box)
	box.global_position = at - UP * 7.0
	box.look_at(box.global_position - fw, UP)
	var P := _model("hako")
	box.add_child(P["kok"])
	var gir := []
	const AGIZ := [[-0.40, 1.35, 1.35], [-0.22, 1.85, 1.15], [-0.42, 1.55, 1.05], [-0.46, 0.85, 1.25]]
	for k in 4:   # her yüzün ağız kuyusunda içe akan boşluk
		var qm := QuadMesh.new()
		qm.size = Vector2(AGIZ[k][1], AGIZ[k][2]) * 2.0
		var q = I.mi(qm, I.cached("kutu_girdap", func():
			var s := Shader.new()
			s.code = Game.sh(GIRDAP_SH)
			var m := ShaderMaterial.new()
			m.shader = s
			return m))
		box.add_child(q)
		var bs := Basis(UP, deg_to_rad(-90.0 * k))
		q.transform = Transform3D(bs * Basis(UP, PI), bs * Vector3(0, 3.0 + AGIZ[k][0] * 2.73, -2.32))
		gir.append(q)
		P["yuz%d" % k].set_instance_shader_parameter("golge", 1.0)
	var col := StaticBody3D.new()   # kutu katı (üstüne çıkılır, içinden geçilmez)
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(6, 6, 6)
	cs.shape = bx
	cs.position = Vector3(0, 3, 0)
	col.add_child(cs)
	box.add_child(col)
	var S := _model("satori")
	var sat := Node3D.new()
	box.add_child(sat)
	sat.add_child(S["kok"])
	S["kok"].scale = Vector3.ONE * 1.6
	sat.position = Vector3(0, 2.6, 0)
	sat.visible = false
	var ac := {"R": 0.0, "L": 0.0}
	for ad in ["R", "L"]:
		_kanat(S, ad, 0.0, 0.0)
	# 1) köşeler toprağı yarar
	var sag := fw.cross(UP)
	for q in 4:
		var o: Vector3 = (fw * (1.0 if q < 2 else -1.0) + sag * (1.0 if q % 2 == 0 else -1.0)) * 3.1
		pj.after(0.04 + q * 0.06, func():
			var p: Vector3 = pj.gp(at + o)
			J.catlak(pj, p, 2.4, BOX_DUR + 1.0, 1.0)
			Y._tas(pj, p + UP * 0.3, 11, 8.0, 0.30, UP + o.normalized() * 0.5)
			Y._toz(pj, p + UP * 0.4, 1.9, 1.2, o.normalized() * 1.2 + UP * 0.9, Y.YER, 0.7)
			Sfx.play("earth", p, 0.55 + q * 0.06, 0.8))
	# 2) kutu yükselir; kenarlarından toprak dökülür
	var tw := box.create_tween()
	tw.tween_property(box, "global_position", at, 0.9).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	pj.every(0.8, 0.09, func(_i, _k):
		var y := (randi() % 4) * PI * 0.5
		var d := fw.rotated(UP, y)
		var p: Vector3 = pj.gp(at + d * 3.3 + d.cross(UP) * randf_range(-3.0, 3.0))
		Y._toz(pj, p + UP * 0.25, 1.1, 0.9, d * 0.8 + UP * 0.3, Y.YER, 0.6))
	pj.shake(1.0)
	Sfx.play("earth", at, 0.5, 1.0)
	# 3) yüzler derin gölgeden sırayla belirir
	for k in 4:
		var y: MeshInstance3D = P["yuz%d" % k]
		I.git(y, "golge", 1.0, 0.0, 0.30, 0.55 + k * 0.15)
		I.git(y, "kor", 0.0, 1.0, 0.22, 0.60 + k * 0.15)
		I.git(gir[k], "guc", 0.0, 1.0, 0.4, 0.62 + k * 0.15)
		pj.after(0.60 + k * 0.15, func(): Sfx.play("growl", at, 0.45 + k * 0.05, 0.35))
	# 4) kapak dar aralanır, kanatlar sırayla, en son gövde
	var kS := [sat]
	var kB := [box]
	var kap: Tween = box.create_tween()
	kap.tween_interval(0.95)
	kap.tween_method(func(v: float): _kap(P, v), 0.0, 0.62, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var cik: Tween = sat.create_tween()
	cik.tween_interval(1.05)
	cik.tween_callback(func(): sat.visible = true)
	cik.tween_property(sat, "position:y", 5.0, 0.18)
	cik.tween_method(func(v: float): ac["R"] = v, 0.0, 1.0, 0.24).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	cik.tween_method(func(v: float): ac["L"] = v, 0.0, 1.0, 0.24).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	cik.tween_property(sat, "position:y", 10.5, 0.42).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	cik.tween_callback(func(): sat.set_meta("busy", false))
	sat.set_meta("busy", true)
	pj.after(1.65, func(): _telek_yagmuru(pj, at + UP * 13.0, 7.5, 30, 3.4))
	if c is Player:
		Hud.banner(LazyFx.g("Lang").t("GOKURAKU NO HAKO"), LazyFx.g("Lang").t("Kutu açıldı. Satori düşmanları içine çekiyor; chakran tükenirse kutu çılgına döner!"), Color(0.75, 0.55, 0.95))
	var captured := {}
	var grab_t := [0.6]
	var tk := [0.0]
	var feather_t := [0.0]
	var delilik := [false]
	var tm := [0.0]
	pj.every(BOX_DUR + 2.4, 1.0 / 60.0, func(_i, _k):   # kanat çırpışı, kuyruk, çene, uzuv sarkması
		if VFX.canli(kS) == null:
			return
		var g: float = 2.0 if delilik[0] else 1.0
		tm[0] += (5.2 if bool(sat.get_meta("busy", false)) else 3.4) * g / 60.0
		for ad in ["R", "L"]:
			_kanat(S, ad, ac[ad], tm[0])
			var sx := 1.0 if ad == "R" else -1.0
			var kav: float = sat.get_meta("kavra", 0.0)
			S["kol%s0" % ad].rotation = Vector3(0.25 + 0.12 * sin(tm[0] * 0.7) + 0.5 * kav, 0, sx * (0.22 - 0.30 * kav))
			S["kol%s1" % ad].rotation = Vector3(0.45 + 0.10 * sin(tm[0] * 0.7 - 0.8) - 0.2 * kav, 0, -sx * 0.30 * kav)
			S["bacak" + ad].rotation = Vector3(-0.35 + 0.12 * sin(tm[0] * 0.6 + sx), 0, sx * 0.08)
		S["kuyruk"].rotation = Vector3(0.18 * sin(tm[0] * 0.8), 0.35 * sin(tm[0] * 0.5), 0)
		S["cene"].rotation.x = 0.16 + 0.20 * maxf(0.0, sin(tm[0] * 0.9)) * g
		S["kok"].position.y = 0.22 * sin(tm[0] + 2.2))
	var kapandi := [false]
	var close := func():
		var bc = VFX.canli(kB)
		if bc == null or kapandi[0]:
			return
		kapandi[0] = true
		if VFX.canli(kS) != null:
			sat.set_meta("busy", true)
			var ts: Tween = sat.create_tween()
			ts.tween_method(func(v: float):
				ac["R"] = minf(ac["R"], v)
				ac["L"] = minf(ac["L"], v), 1.0, 0.0, 0.30)
			ts.parallel().tween_property(sat, "position", Vector3(0, 2.2, 0), 0.42).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			ts.tween_callback(func(): sat.visible = false)
		for k in 4:
			I.git(P["yuz%d" % k], "kor", 1.0, 0.0, 0.3, 0.30 + k * 0.05)
			I.git(gir[k], "guc", 1.0, 0.0, 0.3, 0.30 + k * 0.05)
		var tc: Tween = bc.create_tween()
		tc.tween_interval(0.42)
		tc.tween_method(func(v: float): _kap(P, v), 0.62, 0.0, 0.14).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tc.tween_callback(func(): Sfx.play("th_clay", at, 0.4, 1.0))
		tc.tween_property(bc, "global_position", at - UP * 7.0, 0.8).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tc.tween_callback(bc.queue_free)
	pj.after(1.0, func():
		var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(BOX_DUR, 0.1, func(i, _k):
			var box_can = VFX.canli(kB)
			var c_can: Node3D = VFX.canli(c_kutu)
			tk[0] += 0.1
			if box_can == null or kapandi[0]:
				return
			if c_can == null or not pj.live(c_can):   # aracı öldü: kutu kapanır
				close.call()
				tk[0] = BOX_DUR + 1.0
				return
			if not bool(sat.get_meta("busy", false)):
				sat.position = sat.position.lerp(Vector3(0, 10.5 + sin(tk[0] * 3.0) * 0.6, 0), 0.2)
				sat.rotation.y += 0.05
			# bedel: kutu açık kaldıkça chakra emer; biterse çılgın (kimse kontrol etmiyor)
			if c_can.get("chakra") != null:
				c_can.chakra = maxf(0.0, float(c_can.chakra) - mc * 0.012)
			var berserk: bool = c_can.get("chakra") != null and float(c_can.chakra) <= 1.0
			if berserk != delilik[0]:
				delilik[0] = berserk
				for q in gir:
					I.git(q, "guc", 1.0, 1.9 if berserk else 1.0, 0.3)
			if i % 2 == 0:
				_emis(pj, at, fw, berserk)
			var center: Vector3 = at + UP * 2.0
			for f in c_can.get_tree().get_nodes_in_group("fighters"):
				if not pj.live(f) or f == box_can:
					continue
				var dv: Vector3 = center - f.global_position
				var d := dv.length()
				if d > BOX_R:
					continue
				var foe: bool = Combat.hostile(c_can, f)
				if not foe and not berserk:
					continue
				if f == c_can and not berserk:
					continue
				if f.get("size") != null and float(f.get("size")) >= 2.5:
					continue   # dev canavar çekilmez (kutu kendinden büyüğü yutamaz)
				var pull: Vector3 = dv.normalized() * lerpf(9.0, 3.0, d / BOX_R) * 0.1
				pull.y = 0.0
				f.global_position += pull
				var dh: float = Vector2(dv.x, dv.z).length()   # kutu katı: çekilen duvarın dibinde kalır (yarı genişlik 3 m + gövde)
				if dh < 4.4 and not captured.has(f):
					captured[f] = true
					_yut(pj, c_can, f, at, foe and not berserk)
			# Satori: düşmanı yakalayıp kutuya atar
			grab_t[0] -= 0.1
			if grab_t[0] <= 0.0 and not bool(sat.get_meta("busy", false)):
				var prey: Node3D = null
				var pd := 24.0
				for e in pj.enemies_near(c_can, center, 24.0):
					if captured.has(e) or (e.get("size") != null and float(e.get("size")) >= 2.5):
						continue
					var dd2: float = e.global_position.distance_to(center)
					if dd2 < pd:
						pd = dd2
						prey = e
				if prey != null:
					grab_t[0] = 2.6
					captured[prey] = true
					_kap_av(pj, c_can, box_can, sat, prey, at, berserk)
			feather_t[0] -= 0.1
			if feather_t[0] <= 0.0:
				feather_t[0] = 1.2
				var near: Node3D = null
				var bd := 30.0
				for e in pj.enemies_near(c_can, center, 30.0):
					var dd: float = e.global_position.distance_to(center)
					if dd < bd:
						bd = dd
						near = e
				if near != null:
					_telekler(pj, c_can, sat.global_position, near)
			, close))


static func _emis(pj, at: Vector3, fw: Vector3, deli: bool) -> void:   # yerden kalkıp en yakın ağza kıvrılan toz ve kor çizgisi
	var y := fw.rotated(UP, (randi() % 4) * PI * 0.5)
	var a := y.rotated(UP, randf_range(-0.75, 0.75))
	var p0: Vector3 = pj.gp(at + a * randf_range(8.0, 14.0)) + UP * randf_range(0.2, 1.6)
	var agz: Vector3 = at + y * 2.9 + UP * 1.95
	var don := y.cross(UP) * randf_range(-2.0, 2.0)
	var pal: Array = PAL if deli or randf() < 0.35 else Y.YER
	I.serit(pj, 0.75, randf_range(0.05, 0.13), pal, func(u: float) -> Array:
		var o := []
		for i in 14:
			var s := clampf(u * 1.45 - 0.45 + i / 13.0 * 0.45, 0.0, 1.0)
			s = s * s
			o.append(p0.lerp(agz, s) + don * sin(s * PI) * 0.6 + UP * sin(s * PI) * 0.5)
		return o, {"sa": func(u: float, _s): return 0.75 * smoothstep(0.0, 0.2, u) * smoothstep(1.0, 0.8, u)})


## Satori dalışı: avına süzülür (0.45 sn), pençeler kapar, kaldırıp kutunun ağzına taşır (0.6 sn), bırakır, yerine döner
static func _kap_av(pj, c: Node3D, box: Node3D, sat: Node3D, prey: Node3D, at: Vector3, berserk: bool) -> void:
	sat.set_meta("busy", true)
	var home: Vector3 = Vector3(0, 10.5, 0)
	var bas: Vector3 = sat.global_position
	var kp := [prey]
	var ks := [sat]
	var kc := [c]
	var tw := sat.create_tween()
	tw.tween_method(func(v: float):
		var p = VFX.canli(kp)
		var s = VFX.canli(ks)
		if p != null and s != null:
			var h: Vector3 = p.global_position + UP * 3.1
			s.global_position = bas.lerp(h, v)
			s.set_meta("kavra", 1.0 - v)
			var yn := Vector3(h.x - bas.x, 0, h.z - bas.z)
			if yn.length() > 0.5:
				s.global_basis = s.global_basis.orthonormalized().slerp(Basis.looking_at(yn.normalized() + Vector3.DOWN * 0.45 * sin(v * PI), UP), 0.25), 0.0, 1.0, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	var from := [Vector3.ZERO]
	tw.tween_callback(func():
		var p = VFX.canli(kp)
		if p != null and pj.live(p):
			from[0] = p.global_position
			pj.st(p, "bind", 1.2)
			Y._toz(pj, pj.gp(p.global_position) + UP * 0.2, 1.1, 0.7, UP * 0.4, Y.YER, 0.6)
			Sfx.play("bite", p.global_position, 0.6)
			Combat.popup_text(p.global_position + UP * 2.4, LazyFx.g("Lang").t("Satori yakaladı!"), Color(0.75, 0.55, 0.95)))
	var mouth: Vector3 = at + UP * 2.0 + (box.global_transform.basis.z * -3.4)
	tw.tween_method(func(v: float):
		var p = VFX.canli(kp)
		var s = VFX.canli(ks)
		if p == null or s == null:
			return
		var q: Vector3 = (from[0] as Vector3).lerp(mouth, v) + UP * sin(v * PI) * 4.0
		p.global_position = q
		s.set_meta("kavra", 1.0)
		s.global_position = q + UP * 3.1, 0.0, 1.0, 0.6).set_trans(Tween.TRANS_SINE)
	tw.tween_callback(func():
		var p = VFX.canli(kp)
		var x = VFX.canli(kc)
		if p != null and x != null and pj.live(p) and pj.live(x):
			_yut(pj, x, p, at, not berserk and Combat.hostile(x, p)))
	tw.tween_property(sat, "position", home, 0.5).set_trans(Tween.TRANS_SINE)
	tw.tween_callback(func():
		var s = VFX.canli(ks)
		if s != null:
			s.set_meta("kavra", 0.0)
			s.rotation = Vector3(0, s.rotation.y, 0)
			s.set_meta("busy", false))


## Kutunun ağzına düşen: kısa süre yok olur, sonra çağıranın safında geri çıkar. Çılgın kutuda ya da dostsa yalnız ağır hasar alır.
static func _yut(pj, c: Node3D, f: Node3D, at: Vector3, convert: bool) -> void:
	var boss: bool = f is Boss or (f.get("arch") is Dictionary and (f.arch as Dictionary).has("boss"))
	f.take_hit(pj.inf(c, "gokuraku_no_hako", 1.2, {"knock": 0.0, "kind": "heavy"}))
	if not pj.live(f):
		return
	var keep: Vector3 = f.global_position
	var d := Vector3(keep.x - at.x, 0, keep.z - at.z)
	var agz: Vector3 = at + (d.normalized() if d.length() > 0.1 else Vector3.FORWARD) * 2.7 + UP * 1.95
	for q in 4:   # bedenden geriye kalan akış ağza çekilir
		var f0 := q * TAU / 4.0
		var b := keep + UP * (0.4 + q * 0.35)
		I.serit(pj, 0.45, 0.16, PAL if q % 2 == 0 else Y.MUR, func(u: float) -> Array:
			var o := []
			for i in 12:
				var s := clampf(u * 1.5 - 0.5 + i / 11.0 * 0.5, 0.0, 1.0)
				o.append(b.lerp(agz, s * s) + Vector3(cos(f0 + s * 6.0), sin(f0 + s * 6.0), 0) * 0.55 * sin(s * PI))
			return o, {"sa": func(u: float, _s): return 1.0 - smoothstep(0.7, 1.0, u)})
	Sfx.play("absorb", keep, 0.6, 0.8)
	f.visible = false
	pj.st(f, "stun", 2.2)
	Combat.popup_text(keep + UP * 2.4, LazyFx.g("Lang").t("Kutuya çekildi!"), Color(0.75, 0.55, 0.95))
	var kf := [f]
	var kc := [c]
	pj.after(2.0, func():
		var x = VFX.canli(kf)
		var y = VFX.canli(kc)
		if x == null:
			return
		x.visible = true
		if not pj.live(x):
			return
		Y._toz(pj, pj.gp(x.global_position) + UP * 0.4, 1.0, 0.7, UP * 0.4, Y.MUR, 0.6)
		if convert and not boss and y != null and x is Enemy and not x is Player:
			Combat.sway(x, String(y.team), 30.0, func():
				var z = VFX.canli(kf)
				if z != null:
					pj.st(z, "stun", 2.0))
			I.nokta(pj, UP * 1.25, 0.35, PAL, 0.1, 0.5, 0.5, {"ana": x})
			Combat.popup_text(x.global_position + UP * 2.6, LazyFx.g("Lang").t("Kutudan müttefik olarak çıktı"), Color(0.8, 0.6, 1.0)))


## Satori'nin telekleri: kanattan sırayla kopar, sapı önde dalar, delip geçer
static func _telekler(pj, c: Node3D, from: Vector3, tt: Node3D) -> void:
	var kt := [tt]
	var kc := [c]
	var A := []
	for k in 6:
		A.append([from + Vector3(randf_range(-3, 3), randf_range(0, 1.6), randf_range(-3, 3)), tt.global_position + UP + Vector3(randf_range(-1, 1), randf_range(-0.5, 0.5), randf_range(-1, 1))])
	I.suru(pj, I.tuy_mesh(), TUY, 6, 0.72, func(k: int, u: float) -> Array:
		var el := u * 0.72
		var a: Vector3 = A[k][0]
		var b: Vector3 = A[k][1]
		var s := clampf((el - k * 0.06) / 0.28, 0.0, 1.0)
		var d := (b - a).normalized()
		var y := -d   # sap önde, telek arkada
		var x := y.cross(UP if absf(y.y) < 0.95 else Vector3.RIGHT).normalized().rotated(y, s * 5.0)
		return [Transform3D(Basis(x, y, x.cross(y)).scaled(Vector3.ONE * 1.15 * smoothstep(-0.10, 0.02, el - k * 0.06)), a.lerp(b, s * s)), 0.55, 1.0 if s < 0.999 else 0.0])
	for k in 6:
		var a: Vector3 = A[k][0]
		var b: Vector3 = A[k][1]
		pj.after(k * 0.06 + 0.10, func():
			I.serit(pj, 0.22, 0.05, TUY, func(u: float) -> Array: return [a.lerp(b, u * u * 0.6), a.lerp(b, u * 0.8), a.lerp(b, minf(1.0, 0.35 + u))], {"sa": func(u: float, _s): return 0.6 * (1.0 - u)}))
		pj.after(k * 0.06 + 0.28, func():
			var x = VFX.canli(kt)
			var y = VFX.canli(kc)
			if x != null and y != null and pj.live(x) and pj.live(y):
				x.take_hit(pj.inf(y, "gokuraku_no_hako", 0.12, {"knock": 1.0, "kind": "light", "pierce_guard": true})))
