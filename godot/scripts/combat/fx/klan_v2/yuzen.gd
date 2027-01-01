extends RefCounted
## Yūzen klanı (Yugakure): kaplıca suyu, buhar, mineral. İyileştiren ve alan tutan klan; sıcak su yakar, buhar kaldırır ve gizler.
## Parçalar plan/blender/klan5/yuzen.py → data/fx_yuzen.bin. Malzemeler: su (süt mavisi, köpüklü), buhar (yumuşak tül), mineral (katmanlı taş).
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const ALAN := preload("res://scripts/combat/fx/klan_v2/alan.gd")
static var _m := {}

const GUR := """
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) { vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
"""
const SU := """shader_type spatial;
render_mode cull_disabled;
instance uniform float sonum = 0.0;
instance uniform float buyu = 1.0;
instance uniform float akis = 2.0;
instance uniform float evre = 0.0;
instance uniform float parla = 0.35;
varying vec4 vc; varying vec3 lp;
""" + GUR + """
void vertex() { vc = COLOR; lp = VERTEX; VERTEX += NORMAL * (n3(VERTEX * 5.0 + vec3(0, 0, TIME * akis + evre)) - 0.5) * 0.07; }
void fragment() {
	float n = n3(lp * vec3(6.0, 6.0, 6.0) + vec3(0, -TIME * akis * 0.6, TIME * akis + evre)) * 0.6 + n3(lp * 15.0 + vec3(0, -TIME * akis, TIME * akis * 1.6)) * 0.4;
	if (vc.r > buyu || n < sonum * 1.05) discard;
	float f = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.0);
	float kop = smoothstep(0.78, 0.98, vc.g * 0.62 + n * 0.75);
	ALBEDO = mix(mix(vec3(0.12, 0.47, 0.5), vec3(0.45, 0.8, 0.78), n * 0.8 + f * 0.4), vec3(0.96, 0.98, 0.95), kop);
	ROUGHNESS = mix(0.06, 0.6, kop); SPECULAR = 0.75;
	EMISSION = mix(vec3(0.15, 0.6, 0.6), vec3(1.0, 0.86, 0.66), kop) * (0.3 + f) * parla;
	ALPHA = mix(0.86, 1.0, kop) * clamp(vc.a * 1.6, 0.0, 1.0);
}
"""
const BUHAR := """shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform sampler2D derin : hint_depth_texture, repeat_disable, filter_nearest;
instance uniform float yogun = 0.8;
instance uniform float evre = 0.0;
instance uniform float sicak = 0.3;
varying vec4 vc; varying vec3 wp;
""" + GUR + """
void vertex() { vc = COLOR; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	VERTEX.xz += (vec2(n3(wp * 0.9 + vec3(0, -TIME * 0.8, evre)), n3(wp * 0.9 + vec3(7.0, -TIME * 0.8, evre))) - 0.5) * 0.45 * vc.r; }
void fragment() {
	float n = n3(wp * vec3(1.7, 1.0, 1.7) + vec3(0, -TIME * 1.1, evre)) * 0.6 + n3(wp * vec3(4.6, 2.6, 4.6) + vec3(0, -TIME * 1.9, evre)) * 0.4;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(derin, SCREEN_UV).r, 1.0);
	float yum = clamp((VERTEX.z - v.z / v.w) * 1.8, 0.0, 1.0);
	ALBEDO = mix(mix(vec3(0.72, 0.79, 0.82), vec3(1.0, 0.99, 0.96), n), vec3(1.0, 0.82, 0.6), sicak * (1.0 - vc.r) * 0.7);
	ALPHA = min(0.92, clamp(vc.a, 0.0, 1.0) * smoothstep(0.26, 0.68, n) * yogun) * yum * clamp(-VERTEX.z * 0.6 - 0.4, 0.0, 1.0);
}
"""
const TAS := """shader_type spatial;
instance uniform float sonum = 0.0;
varying vec4 vc; varying vec3 wp;
""" + GUR + """
void vertex() { vc = COLOR; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float n = n3(wp * 4.0);
	if (n3(wp * 7.0) < sonum * 1.05) discard;
	float kat = sin(wp.y * 85.0 + n * 6.0) * 0.5 + 0.5;
	ALBEDO = mix(mix(vec3(0.5, 0.36, 0.25), vec3(0.72, 0.6, 0.46), kat * 0.6 + n * 0.4), vec3(0.95, 0.93, 0.86), smoothstep(0.55, 0.95, vc.g + n * 0.3));
	ROUGHNESS = mix(0.75, 0.3, smoothstep(0.4, 0.8, n));
}
"""


static func mat(ad: String) -> ShaderMaterial:
	if not _m.has(ad):
		var s := Shader.new()
		s.code = Game.sh({"su": SU, "buhar": BUHAR, "tas": TAS}[ad])
		var m := ShaderMaterial.new()
		m.shader = s
		_m[ad] = m
	return _m[ad]


static func parca(ad: String, m: String, ust: Node = null, prm := {}) -> MeshInstance3D:
	var n := O.mi(O.yukle("yuzen"), ad, mat(m), prm)
	(ust if ust != null else O.sahne()).add_child(n)
	return n


static func _k() -> float:
	return sqrt(maxf(1.0, VFX.yog))


static func _yer(pj, c: Node3D, t, uzak: float) -> Vector3:
	var tt = pj.tg(c, t, uzak + 6.0)
	return pj.gp(tt.global_position if tt != null and pj.live(tt) else c.global_position + pj.fwd(c, tt) * uzak * 0.6)


static func isilt(at: Vector3, enerji: float, menzil: float, sure := 0.5) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = at
	var l = O.isik(n, enerji, menzil, Color(1.0, 0.84, 0.62))
	O.surec(n, sure, func(x: float):
		if l != null and is_instance_valid(l):
			l.light_energy = enerji * (1.0 - x / sure))


## Tek buhar tülü: burularak yükselir ve dağılır
static func tul(at: Vector3, boy: float, sure: float, git := Vector3.ZERO, yogun := 0.8) -> void:
	var d := parca("tul", "buhar", null, {"yogun": 0.0})
	var y0 := randf() * TAU
	O.surec(d, sure, func(x: float):
		var u := x / sure
		d.global_position = at + git * (1.0 - pow(1.0 - u, 2.0)) + Vector3.UP * boy * 0.5 * u
		d.rotation.y = y0 + u * 1.6
		d.scale = Vector3(0.7 + 1.1 * u, 0.5 + 0.8 * u, 0.7 + 1.1 * u) * boy
		d.set_instance_shader_parameter("yogun", yogun * clampf(u * 6.0, 0.0, 1.0) * (1.0 - u)))


static func sicra(at: Vector3, boy: float, sure := 0.55) -> void:
	var s := parca("sert_sicra", "su", null, {"akis": 5.0})
	s.rotation.y = randf() * TAU
	O.surec(s, sure, func(x: float):
		var u := x / sure
		s.global_position = at + Vector3.UP * boy * (0.5 * u - 0.9 * u * u)
		s.scale = Vector3.ONE * boy * (0.25 + 1.0 * (1.0 - pow(1.0 - u, 2.5)))
		s.set_instance_shader_parameter("sonum", clampf((u - 0.4) / 0.6, 0.0, 1.0)))


static func _buff(c: Node3D, ad: String, sure: float, m: Dictionary) -> void:
	if c is Player:
		Buffs.add(ad, sure, m)
	elif c.has_method("add_buff"):
		c.add_buff(ad, sure, m)


## Alanın içindeki dostlar (yapan dahil): düşman olmayan canlı savaşçılar
static func dostlar(c: Node3D, al) -> Array:
	var o := []
	for f in c.get_tree().get_nodes_in_group("fighters"):
		if al.icinde(f.global_position) and (f == c or not Combat.hostile(c, f)) and not f.is_dead() and "max_hp" in f:
			o.append(f)
	return o


## Hafif olumsuz etkileri siler (n saniyelik kısaltma; büyük n = tamamen)
static func arindir(e: Node, sn: float) -> void:
	var st = e.get("statuses")
	if not st is Dictionary:
		return
	for k in ["slow", "chill", "chilled", "bleed", "blind", "poison", "burn", "mud"]:
		if st.has(k):
			st[k] = float(st[k]) - sn
			if float(st[k]) <= 0.0:
				st.erase(k)


# 1 — Yugiri: nefesten yayılan sıcak kaplıca sisi; içindeki rakip göremez, ağırlaşır
static func yugiri(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.8)
	var r := 7.5 * _k()
	var tt = pj.tg(c, t, 14.0)
	var fw: Vector3 = pj.fwd(c, tt)
	var at: Vector3 = pj.gp(c.global_position + fw * (r * 0.75))
	var a = ALAN.kur(c, at, r, {"dogal": 0.05, "ruzgar_k": 1.2})
	var ps := []
	for i in 40:
		var ac := i * 2.4
		var u := r * 0.92 * sqrt(i / 40.0)
		var d := parca("tul", "buhar", a, {"yogun": 0.0})
		d.position = Vector3(cos(ac) * u, -0.1, sin(ac) * u)
		d.rotation.y = ac
		ps.append([d, (d.global_position.distance_to(c.global_position)) / 16.0, i])
	a.ciz = func(al, dt):
		for s in ps:
			var g := clampf((al.yas - s[1]) / 0.6, 0.0, 1.0)
			var nf := fmod(al.yas * 0.28 + s[2] * 0.37, 1.0)
			s[0].rotation.y += dt * 0.5
			s[0].scale = Vector3(4.2 + 2.6 * nf, 1.0 + 0.7 * nf, 4.2 + 2.6 * nf) * (0.3 + 0.7 * g)
			s[0].set_instance_shader_parameter("yogun", 1.7 * g * sin(nf * PI) * clampf(al.guc * 2.5, 0.0, 1.0))
	a.tik = func(_al, ic):
		for e in ic:
			pj.st(e, "slow", 0.8)
			pj.st(e, "blind", 0.8)
	Sfx.play("th_smoke", c.global_position, 1.0, 0.9)


# 2 — Nettō: önünde kabaran kaynar su dalgası; haşlar ve sürükler, geçtiği yer bir süre tüter
static func netto(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.85)
	var tt = pj.tg(c, t, 16.0)
	var fw: Vector3 = pj.fwd(c, tt)
	var p0: Vector3 = c.global_position + fw * 1.2
	var k := _k()
	var ds := []
	for i in 3:
		var d := parca("dalga", "su", null, {"akis": 4.0, "evre": i * 3.0, "parla": 0.5})
		ds.append([d, (i - 1) * 1.75 * k, absf(i - 1) * 0.035])
	var h := {"vur": [], "son": -1}
	O.surec(ds[0][0], 1.15, func(x: float):
		for s in ds:
			var u := clampf((x - s[2]) / 1.0, 0.0, 1.0)
			var p: Vector3 = pj.gp(p0 + fw * 13.0 * k * (1.0 - pow(1.0 - u, 1.7)) + fw.cross(Vector3.UP) * s[1])
			if not is_instance_valid(s[0]):
				continue
			s[0].global_position = p
			s[0].look_at(p + fw, Vector3.UP)
			s[0].scale = Vector3(1.75, 0.5 + 1.25 * sin(u * PI * 0.9), 2.1) * k
			s[0].set_instance_shader_parameter("sonum", clampf((u - 0.72) / 0.28, 0.0, 1.0))
		var q := int(x / 0.09)
		if q != h["son"] and x < 0.95:
			h["son"] = q
			var m: Vector3 = ds[1][0].global_position
			tul(m - fw * 0.8 + fw.cross(Vector3.UP) * randf_range(-2.5, 2.5) * k, 1.4 * k, 1.5, Vector3.ZERO, 0.7)
			if q % 2 == 0: sicra(m + fw * 0.6 + Vector3.UP * 0.8 + fw.cross(Vector3.UP) * randf_range(-2.0, 2.0) * k, 1.1 * k)
			if pj.live(c):
				h["vur"].append_array(pj.hit(c, m + Vector3.UP * 0.9, 2.7, pj.inf(c, "yuzen_netto", 0.95, {"knock": 11.0, "launch": 2.0, "kind": "heavy", "dir": fw, "burn": 3.0}), h["vur"])))
	pj.after(1.2, func():
		for s in ds:
			if is_instance_valid(s[0]): s[0].queue_free())
	Sfx.play("water", p0, 0.7, 1.2)


# 3 — Yumuchi: iki sarmal su halatından kamçı; bir sağdan bir soldan süpürür, ikincisi rakibi kendine çeker
static func yumuchi(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.95)
	var tt = pj.tg(c, t, 11.0)
	var L := 8.0 * _k()
	for i in 2:
		pj.after(0.34 * i, func():
			if not pj.live(c):
				return
			var fw: Vector3 = pj.fwd(c, tt)
			var y := 1.0 if i == 0 else -1.0
			var bag := O.zb(c)
			var b := []
			for q in 6:   # art arda gecikmeli altı boğum: kamçı bükülerek savrulur
				var m := parca("kamci", "su", null, {"akis": 6.0, "parla": 0.6})
				b.append(m)
			O.surec(b[0], 0.42, func(x: float):
				var cc = bag.get_ref()
				if cc == null:
					return
				var u := x / 0.42
				var p: Vector3 = cc.global_position + Vector3.UP * 1.25 + fw * 0.4
				for q in 6:
					var uq := clampf(u * 1.45 - q * 0.075, 0.0, 1.0)
					var a := (1.5 - 3.0 * (1.0 - pow(1.0 - uq, 2.0))) * y
					var d := fw.rotated(Vector3.UP, a)
					var boy := L / 6.0 * sin(clampf(u * 1.3, 0.0, 1.0) * PI * 0.5)
					if not is_instance_valid(b[q]):
						continue
					b[q].global_position = p
					b[q].look_at(p + d + Vector3.UP * (0.1 * sin(q * 1.4 + u * 9.0)), Vector3.UP)
					var kal := 2.3 - 0.3 * q
					b[q].scale = Vector3(kal, kal, maxf(0.05, boy) * 1.08)
					b[q].set_instance_shader_parameter("sonum", clampf((u - 0.72) / 0.28, 0.0, 1.0))
					p += d * boy
				if randf() < 0.5: tul(p, 0.5, 0.7, Vector3.ZERO, 0.6))
			pj.after(0.45, func():
				for m in b:
					if is_instance_valid(m): m.queue_free())
			pj.after(0.17, func():
				if not pj.live(c):
					return
				var vur := []
				for q in 3:
					vur.append_array(pj.hit(c, c.global_position + Vector3.UP + fw * L * (0.3 + 0.28 * q), 1.5, pj.inf(c, "yuzen_yumuchi", 0.42, {"knock": 3.0 if i == 0 else 0.0, "kind": "light", "dir": fw, "burn": 1.2}), vur))
				for e in vur:
					sicra(e.global_position + Vector3.UP * 1.1, 0.9)
					if i == 1 and e.global_position.distance_to(c.global_position) > 2.6:
						var bas: Vector3 = e.global_position
						var son: Vector3 = c.global_position + (bas - c.global_position).normalized() * 2.2
						var be := O.zb(e)
						pj.every(0.22, 0.016, func(_z, k):
							var ee = be.get_ref()
							if pj.live(ee): ee.global_position = bas.lerp(Vector3(son.x, bas.y, son.z), k))
				Sfx.play("slash" if vur.is_empty() else "hit_heavy", c.global_position, 1.3, 0.7))
			Sfx.play("water", c.global_position, 1.3 + 0.2 * i, 0.9))


## Ortak olan yalnız geometri kurulumu: taş kenarlı küçük havuz (klanın kendi parçası)
static func havuz(a: Node3D, yer: Vector3, r: float) -> Array:
	var k := parca("tas_havuz", "tas", a)
	var s := parca("su_yuz", "su", a, {"akis": 0.5, "parla": 0.55})
	k.position = yer
	s.position = yer
	return [k, s, r]


static func havuz_ciz(h: Array, yas: float, guc: float, gec := 0.0) -> void:
	var g := 1.0 - pow(1.0 - clampf((yas - gec) / 0.6, 0.0, 1.0), 3.0)
	var son := clampf(1.0 - guc * 6.0, 0.0, 1.0)
	h[0].scale = Vector3(h[2] * maxf(g, 0.02), h[2] * 0.75 * maxf(g, 0.02), h[2] * maxf(g, 0.02))
	h[1].scale = Vector3(h[2] * maxf(g, 0.02), h[2] * 0.75 * maxf(g, 0.02) * (0.25 + 0.75 * clampf(guc * 1.5, 0.0, 1.0)), h[2] * maxf(g, 0.02))
	for q in 2:
		h[q].set_instance_shader_parameter("sonum", son)


# 4 — Iyashi no Yu: yerden taş kenarlı küçük kaplıca çıkar; içindeki dostları iyileştirdikçe suyu azalır
static func iyashi_no_yu(pj, c: Node3D, _t) -> void:
	pj.busy(c, 0.9)
	var r := 3.4 * _k()
	var at: Vector3 = pj.gp(c.global_position)
	var a = ALAN.kur(c, at, r, {"dogal": 0.012})
	var hv := havuz(a, Vector3.UP * 0.02, r)
	var h := {"t": 0.0}
	a.ciz = func(al, dt):
		havuz_ciz(hv, al.yas, al.guc)
		h["t"] += dt
		if h["t"] > 0.35 and al.guc > 0.12:
			h["t"] = 0.0
			tul(at + Vector3(randf_range(-0.6, 0.6), 0.1, randf_range(-0.6, 0.6)) * r, 1.0, 1.8, Vector3.ZERO, 0.6)
	a.tik = func(al, _ic):
		var cc = al.sahip()
		if cc == null or al.yas < 0.6:
			return
		for e in dostlar(cc, al):
			if float(e.hp) < float(e.max_hp) and fmod(al.yas, 1.2) < 0.4:   # şifalı su harcanır: toplam ~%16 can
				pj.heal(e, float(e.max_hp) * 0.016)
				al.guc -= 0.1
	isilt(at + Vector3.UP, 2.4, r * 2.5, 1.2)
	sicra(at, 1.4)
	Sfx.play("water", at, 0.9, 0.9)
	Sfx.play("heal", at, 0.9, 0.6)


# 5 — Yugaki: çevrende nilüfer gibi yükselen buhar yaprakları; hızla yükselen sıcak hava gelen mermiyi kaldırıp üstünden aşırır
static func yugaki(pj, c: Node3D, _t) -> void:
	pj.busy(c, 0.5)
	var bag := O.zb(c)
	var a = ALAN.kur(c, pj.gp(c.global_position), 2.6, {"dogal": 0.075, "ruzgar_k": 0.6})
	var ys := []
	for i in 3:
		var y := parca("yaprak", "buhar", a, {"yogun": 0.0, "evre": i * 5.0, "sicak": 0.7})
		y.rotation.y = i * 0.35
		ys.append(y)
	a.ciz = func(al, dt):
		var cc = bag.get_ref()
		if cc == null or not pj.live(cc):
			al.guc = 0.0
			return
		al.global_position = pj.gp(cc.global_position)
		var g := 1.0 - pow(1.0 - clampf(al.yas / 0.45, 0.0, 1.0), 3.0)
		for i in ys.size():
			ys[i].rotation.y += dt * (0.7 - 0.5 * i)
			ys[i].scale = Vector3(1.35 + 0.28 * i, (1.15 - 0.14 * i) * g, 1.35 + 0.28 * i)
			ys[i].set_instance_shader_parameter("yogun", 0.95 * g * clampf(al.guc * 3.0, 0.0, 1.0))
		_buff(cc, "yuzen_yugaki", 0.5, {"stealth": 0.35})
		for pr in cc.get_tree().get_nodes_in_group("projectiles"):
			var s = pr.get("shooter")
			if s == cc or not is_instance_valid(s) or not Combat.hostile(cc, s) or not "vel" in pr or pr.has_meta("yuzen_k"):
				continue
			var d: Vector3 = pr.global_position - cc.global_position - Vector3.UP
			if d.length() < 2.9:
				pr.set_meta("yuzen_k", true)
				var v: Vector3 = pr.vel
				pr.vel = (v * Vector3(0.35, 0, 0.35) + Vector3.UP * maxf(9.0, v.length() * 0.75))
				al.guc -= 0.08
				tul(pr.global_position - Vector3.UP, 1.0, 0.8, Vector3.UP * 2.0, 0.9)
				Sfx.play("th_smoke", pr.global_position, 1.6, 0.5)
	Sfx.play("th_smoke", c.global_position, 1.2, 0.9)


# 6 — Tōji: sıcak suyun buharını bedenine çeker; küçük, hızlı iyileşme
static func toji(pj, c: Node3D, _t) -> void:
	pj.busy(c, 0.9)
	var bag := O.zb(c)
	var hv = ALAN.kur(c, pj.gp(c.global_position), 1.2, {"dogal": 0.55})
	var h := havuz(hv, Vector3.UP * 0.02, 1.25)
	hv.ciz = func(al, _dt): havuz_ciz(h, al.yas * 1.5, al.guc)
	for i in 5:
		pj.after(0.13 * i, func():
			var cc = bag.get_ref()
			if not pj.live(cc):
				return
			var ac := i * 2.4
			tul(cc.global_position + Vector3(cos(ac), 0, sin(ac)) * 0.8, 1.15, 1.1, Vector3(-cos(ac), 0.6, -sin(ac)) * 0.7, 0.95)
			pj.heal(cc, float(cc.max_hp) * 0.016))
	isilt(c.global_position + Vector3.UP, 2.0, 4.0, 0.9)
	Sfx.play("heal", c.global_position, 1.1, 0.7)
	Sfx.play("water", c.global_position, 1.4, 0.4)


# 7 — Funki: rakibin altında yer çatlar, gayzer fışkırır; havaya kaldırır, dizilen mührü bozar. Mineral kabuk bir süre kalır
static func funki(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.7)
	var at := _yer(pj, c, t, 15.0)
	var k := _k()
	var mn := parca("sert_mineral", "tas")
	mn.global_position = at - Vector3.UP * 0.05
	mn.rotation.y = randf() * TAU
	O.surec(mn, 9.0, func(x: float):
		mn.scale = Vector3(2.4, 2.4 * clampf(x / 0.25, 0.05, 1.0), 2.4) * k
		mn.set_instance_shader_parameter("sonum", clampf((x - 7.8) / 1.2, 0.0, 1.0)))
	for i in 3: tul(at, 0.6 + 0.2 * i, 0.5, Vector3.ZERO, 0.8)
	Sfx.play("earth", at, 1.3, 0.6)
	pj.after(0.28, func():
		if not pj.live(c):
			return
		var g := parca("gayzer", "su", null, {"akis": 9.0, "parla": 0.7})
		g.global_position = at
		O.surec(g, 1.0, func(x: float):
			var u := x / 1.0
			var y := 1.0 - pow(1.0 - clampf(x / 0.22, 0.0, 1.0), 3.0)
			g.scale = Vector3(1.7 + 0.3 * sin(x * 30.0) * 0.3, 2.1 * y * (1.0 - 0.35 * maxf(0.0, u - 0.6)), 1.7) * k
			g.rotation.y = x * 2.0
			g.set_instance_shader_parameter("sonum", clampf((u - 0.55) / 0.45, 0.0, 1.0)))
		for i in 7:
			var ac := i * 0.9
			tul(at + Vector3(cos(ac), 0.2, sin(ac)) * 0.8 * k, (1.5 + 0.2 * (i % 3)) * k, 1.6 + 0.1 * i, Vector3(cos(ac), 2.5, sin(ac)) * 1.2, 0.9)
		sicra(at + Vector3.UP * 4.6 * k, 2.2 * k, 0.8)
		sicra(at, 1.8 * k)
		for e in pj.hit(c, at + Vector3.UP * 1.0, 2.7, pj.inf(c, "yuzen_funki", 0.9, {"knock": 3.0, "launch": 9.0, "kind": "heavy", "burn": 2.0, "hitstop": 0.06})):
			pj.st(e, "stun", 0.5)
		isilt(at + Vector3.UP * 1.5, 3.4, 8.0, 0.8)
		Sfx.play("boom", at, 1.6, 0.6)
		Sfx.play("water", at, 0.6, 1.2))


# 8 — Yukemuri: ılık buhar seni örter; yavaşlık, üşüme, yanık, kanama ve görme bozukluğu silinir
static func yukemuri(pj, c: Node3D, _t) -> void:
	pj.busy(c, 0.35)
	arindir(c, 99.0)
	var bag := O.zb(c)
	var a = ALAN.kur(c, pj.gp(c.global_position), 3.2, {"dogal": 0.16, "ruzgar_k": 1.2})
	var h := {"t": 0.0}
	a.ciz = func(al, dt):
		var cc = bag.get_ref()
		if cc == null or not pj.live(cc):
			al.guc = 0.0
			return
		al.global_position = pj.gp(cc.global_position)
		_buff(cc, "yuzen_yukemuri", 0.5, {"stealth": 0.95})
		h["t"] += dt
		if h["t"] > 0.028:
			h["t"] = 0.0
			var ac := randf() * TAU
			tul(al.global_position + Vector3(cos(ac), 0, sin(ac)) * randf_range(0.2, 1.7), randf_range(1.2, 1.9), 1.3, Vector3.ZERO, 1.6 * clampf(al.guc * 4.0, 0.0, 1.0))
	Sfx.play("th_smoke", c.global_position, 1.1, 0.8)


# 9 — Yudeppō: avuçta sıkışan sıcak suyun ince, dönen jeti; vurduğunu geriye sürer
static func yudeppo(pj, c: Node3D, t) -> void:
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 20.0)
	var bag := O.zb(c)
	var js := []
	for i in 2:
		js.append(parca("jet", "su", null, {"akis": 14.0, "evre": i * 4.0, "parla": 0.7}))
	var h := {"son": -1, "boy": 0.0}
	O.surec(js[0], 0.95, func(x: float):
		var cc = bag.get_ref()
		if not pj.live(cc):
			for j in js:
				if is_instance_valid(j): j.visible = false
			return
		var el: Vector3 = cc.global_position + Vector3.UP * 1.3
		var yon: Vector3 = pj.fwd(cc, tt)
		if tt != null and pj.live(tt):
			yon = (tt.global_position + Vector3.UP * 1.05 - el).normalized()
		var sinir := 17.0 * _k()
		var ry := PhysicsRayQueryParameters3D.create(el, el + yon * sinir, 1)
		var cp: Dictionary = cc.get_world_3d().direct_space_state.intersect_ray(ry)
		if not cp.is_empty():
			sinir = maxf(1.0, el.distance_to(cp["position"]))
		h["boy"] = minf(sinir, x * 48.0)
		for i in 2:
			if not is_instance_valid(js[i]):
				continue
			js[i].global_position = el + yon * 0.55
			js[i].look_at(js[i].global_position + yon, Vector3.UP)
			js[i].rotate_object_local(Vector3.FORWARD, x * (22.0 if i == 0 else -15.0))
			var kal := (1.6 if i == 0 else 1.0) * (1.0 + 0.12 * sin(x * 70.0))
			js[i].scale = Vector3(kal, kal, h["boy"])
			js[i].set_instance_shader_parameter("sonum", clampf((x - 0.75) / 0.2, 0.0, 1.0))
		var q := int(x / 0.12)
		if q != h["son"] and x < 0.8:
			h["son"] = q
			var uc: Vector3 = el + yon * h["boy"]
			sicra(uc, 1.2, 0.4)
			tul(uc, 0.9, 1.0, -yon, 0.8)
			var vur := []
			var m := 1.0
			while m < h["boy"] + 0.8:
				vur.append_array(pj.hit(cc, el + yon * m, 0.85, pj.inf(cc, "yuzen_yudeppo", 0.17, {"knock": 8.0, "kind": "light", "dir": yon}), vur))
				m += 1.3)
	pj.after(1.0, func(): if is_instance_valid(js[1]): js[1].queue_free())
	isilt(c.global_position + Vector3.UP * 1.3, 1.8, 5.0, 0.9)
	Sfx.play("water", c.global_position, 1.8, 1.2)


# 10 — Yu no Hana: kaplıcanın mineral çiçekleri: iç içe altı havuz taç yaprağı gibi açılır; dostları iyileştirir, etkilerini kısaltır; rakibi haşlar
static func yu_no_hana(pj, c: Node3D, _t) -> void:
	pj.busy(c, 1.2)
	var r := 8.5 * _k()
	var at: Vector3 = pj.gp(c.global_position)
	var a = ALAN.kur(c, at, r, {"dogal": 0.035})
	var hs := [[havuz(a, Vector3.UP * 0.02, r * 0.36), 0.0]]
	for i in 6:
		var ac := TAU * i / 6.0
		var p: Vector3 = pj.gp(at + Vector3(cos(ac), 0, sin(ac)) * r * 0.66) - at
		var hv := havuz(a, p + Vector3.UP * 0.02, r * 0.27)
		hv[0].rotation.y = ac
		hv[1].rotation.y = ac
		hs.append([hv, 0.25 + 0.09 * i])
	var ys := parca("yaprak", "buhar", a, {"yogun": 0.0, "sicak": 1.0})
	var h := {"t": 0.0, "n": 0}
	a.ciz = func(al, dt):
		for q in hs:
			havuz_ciz(q[0], al.yas, al.guc, q[1])
		var g := 1.0 - pow(1.0 - clampf((al.yas - 0.3) / 1.0, 0.0, 1.0), 3.0)
		ys.rotation.y += dt * 0.25
		ys.scale = Vector3(r * 0.4, 2.2 * g, r * 0.4)
		ys.set_instance_shader_parameter("yogun", 0.6 * g * clampf(al.guc * 2.5, 0.0, 1.0))
		h["t"] += dt
		if h["t"] > 0.13 and al.guc > 0.12:
			h["t"] = 0.0
			h["n"] += 1
			var q2: Array = hs[h["n"] % hs.size()][0]
			tul(q2[1].global_position + Vector3(randf_range(-0.5, 0.5), 0.05, randf_range(-0.5, 0.5)) * q2[2], 1.5, 2.0, Vector3.ZERO, 0.75)
	a.tik = func(al, ic):
		var cc = al.sahip()
		if cc == null or al.yas < 0.8:
			return
		if not ic.is_empty():
			pj.hit(cc, al.global_position + Vector3.UP, al.r, pj.inf(cc, "yuzen_yu_no_hana", 0.05, {"knock": 0.0, "kind": "light"}))
		for e in dostlar(cc, al):
			arindir(e, 0.8)
			if float(e.hp) < float(e.max_hp) and fmod(al.yas, 1.2) < 0.4:
				pj.heal(e, float(e.max_hp) * 0.018)
				al.guc -= 0.03
	for i in 6:
		pj.after(0.25 + 0.09 * i, func():
			var p2: Vector3 = hs[1 + i][0][1].global_position if is_instance_valid(hs[1 + i][0][1]) else at
			sicra(p2, 1.8, 0.7)
			Sfx.play("water", p2, 1.0 + 0.08 * i, 0.6))
	isilt(at + Vector3.UP * 1.5, 4.0, r * 1.7, 1.8)
	sicra(at, 2.6, 0.8)
	Sfx.play("water", at, 0.6, 1.2)
	Sfx.play("heal", at, 0.7, 0.8)
