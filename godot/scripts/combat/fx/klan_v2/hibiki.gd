extends RefCounted
## Hibiki klanı (Otogakure): sesle dövüş. Kolda dokuz ses dilli bronz bileklik; ses havayı büker, zemindeki tozu titreşim desenine dizer.
## Parçalar plan/blender/klan5/hibiki.py → data/fx_hibiki.bin. Malzemeler: ses (havayı kıran saydam sırt), kum (titreşim deseni), bronz.
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const ALAN := preload("res://scripts/combat/fx/klan_v2/alan.gd")
static var _m := {}

const SES := """shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform sampler2D ekran : hint_screen_texture, repeat_disable, filter_linear_mipmap;
instance uniform float sonum = 0.0;
instance uniform float guc = 1.0;
instance uniform float evre = 0.0;
varying vec4 vc;
void vertex() { vc = COLOR; VERTEX += NORMAL * sin(vc.b * 40.0 + TIME * 70.0 + evre) * 0.012 * (1.0 - sonum); }
void fragment() {
	float kn = pow(1.0 - abs(dot(NORMAL, VIEW)), 1.6);
	float tit = 0.5 + 0.5 * sin(UV.x * 46.0 - TIME * 60.0 + evre);
	vec3 s = textureLod(ekran, SCREEN_UV + NORMAL.xy * (0.035 + 0.03 * tit) * guc * (1.0 - sonum), 0.0).rgb;
	vec3 r = mix(vec3(0.95, 0.4, 0.08), vec3(1.0, 0.78, 0.42), vc.g);
	ALBEDO = s * 1.06 + r * (vc.g * vc.g * 0.75 + kn * 0.6 + tit * vc.g * 0.4) * guc * (1.0 - sonum);
	ALPHA = clamp(vc.a * 1.5, 0.0, 1.0) * (1.0 - sonum);
}
"""
const KUM := """shader_type spatial;
render_mode cull_disabled;
instance uniform float sonum = 0.0;
instance uniform float buyu = 1.0;
instance uniform float evre = 0.0;
varying vec4 vc; varying vec3 wp;
float h2(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() { vc = COLOR; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX.y += vc.g * abs(sin(TIME * 38.0 + vc.b * 25.0)) * 0.05 * (1.0 - sonum); }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float g = h2(floor(wp.xz * 42.0));
	{ hd_k *= (hd_ken((vc.g * 1.25 - sonum) - (0.25 + g * 0.55))); hd_k *= (hd_ken((buyu) - (vc.r))); }
	ALBEDO = mix(vec3(0.62, 0.47, 0.29), vec3(1.0, 0.86, 0.6), g * vc.g);
	ROUGHNESS = 0.85;
	EMISSION = vec3(1.0, 0.6, 0.2) * (vc.g * vc.g * 0.5 + 1.8 * smoothstep(0.14, 0.0, buyu - vc.r)) * (1.0 - sonum);
	if (hd_k < 0.5) { discard; }
}
"""


static func mat(ad: String) -> Material:
	if not _m.has(ad):
		if ad == "bronz":
			var b := StandardMaterial3D.new()
			b.albedo_color = Color(0.72, 0.47, 0.22); b.metallic = 0.85; b.roughness = 0.32; b.emission_enabled = true; b.emission = Color(1.0, 0.55, 0.15); b.emission_energy_multiplier = 0.25
			_m[ad] = b
		elif ad == "tas":
			var k := StandardMaterial3D.new()
			k.albedo_color = Color(0.4, 0.36, 0.32); k.roughness = 1.0
			_m[ad] = k
		else:
			var s := Shader.new()
			s.code = Game.sh(SES if ad == "ses" else KUM)
			var m := ShaderMaterial.new()
			m.shader = s
			_m[ad] = m
	return _m[ad]


static func parca(ad: String, m: String, ust: Node = null, prm := {}) -> MeshInstance3D:
	var n := O.mi(O.yukle("hibiki"), ad, mat(m), prm)
	(ust if ust != null else O.sahne()).add_child(n)
	return n


## Bileklikler: teknik boyunca iki kolda; ses dilleri titreşir
static func bilezik(c: Node3D, sure := 4.0) -> void:
	if not c.get("model") or not c.model.skel:
		return
	c.set_meta("hibiki_bz", Game.now() + sure)
	for b in ["LeftLowerArm", "RightLowerArm"]:
		if c.model.skel.find_bone(b) < 0 or c.model.skel.has_node("HibikiBz" + b):
			continue
		var ba := BoneAttachment3D.new()
		ba.name = "HibikiBz" + b
		ba.bone_name = b
		c.model.skel.add_child(ba)
		var p := parca("sert_bilezik", "bronz", ba)
		p.position = Vector3(0, 0.07, 0)
		var bag := O.zb(c)
		O.surec(ba, 60.0, func(_x: float):
			var cc = bag.get_ref()
			if is_instance_valid(p):
				p.rotation.y = sin(Time.get_ticks_msec() * 0.09) * 0.03
			if (cc == null or Game.now() > float(cc.get_meta("hibiki_bz", 0.0))) and is_instance_valid(ba):
				ba.queue_free())


static func isilt(at: Vector3, enerji: float, menzil: float, sure := 0.35) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = at
	var l = O.isik(n, enerji, menzil, Color(1.0, 0.72, 0.38))
	O.surec(n, sure, func(x: float):
		if l != null and is_instance_valid(l):
			l.light_energy = enerji * pow(1.0 - x / sure, 2.0))


## Bir kez açılıp sönen parça: fn(düğüm, 0..1)
static func ac(n: MeshInstance3D, sure: float, fn: Callable) -> void:
	O.surec(n, sure, func(x: float):
		var u := x / sure
		n.set_instance_shader_parameter("sonum", clampf((u - 0.45) / 0.55, 0.0, 1.0))
		fn.call(n, 1.0 - pow(1.0 - u, 3.0)))


## Tozun aldığı titreşim deseni (yerde kalır, titreşim bitince dağılır)
static func desen(at: Vector3, r: float, sure: float, tur := "a") -> void:
	var d := parca("sert_desen_" + tur, "kum", null, {"buyu": 0.0})
	d.global_position = at + Vector3.UP * 0.03
	d.rotation.y = randf() * TAU
	d.scale = Vector3(r, 2.4, r)
	O.surec(d, sure, func(x: float):
		d.set_instance_shader_parameter("buyu", clampf(x / 0.3, 0.0, 1.05))
		d.set_instance_shader_parameter("sonum", clampf((x - sure + 1.3) / 1.3, 0.0, 1.0)))


static func ziplat(pj, at: Vector3, r: float, adet: int, yuk: float) -> void:
	for i in adet:
		var a := randf() * TAU
		var p0: Vector3 = pj.gp(at + Vector3(cos(a), 0, sin(a)) * r * sqrt(randf()))
		var t := parca("sert_cakil%d" % (i % 3), "tas")
		var s := randf_range(0.5, 1.5)
		var h := yuk * randf_range(0.5, 1.0)
		var sr := 0.7 + h * 0.25
		t.scale = Vector3.ONE * s
		O.surec(t, sr + 0.5, func(x: float):
			var u := minf(x / sr, 1.0)
			t.global_position = p0 + Vector3.UP * h * 4.0 * u * (1.0 - u)
			t.rotation = Vector3(u * 7.0 * s, u * 5.0, i)
			t.scale = Vector3.ONE * s * (1.0 - maxf(0.0, x - sr) * 2.0))


static func _on(pj, c: Node3D, t, menzil: float) -> Dictionary:
	bilezik(c)
	var tt = pj.tg(c, t, menzil)
	return {"t": tt, "f": pj.fwd(c, tt)}


## Kısa yaklaşma adımı: rakibin dibine girer
static func _yanas(pj, c: Node3D, tt, fw: Vector3, en_cok := 4.0) -> void:
	var bas: Vector3 = c.global_position
	var git := 1.0
	if tt != null and pj.live(tt):
		git = clampf((tt.global_position - bas).length() - 1.1, 0.0, en_cok)
	pj.every(0.1, 0.016, func(_i, k):
		if pj.live(c): c.global_position = Vector3(bas.x, c.global_position.y, bas.z) + fw * git * k)


static func _denge(pj, h: Array, n: float) -> void:
	for e in h:
		if pj.live(e):
			Combat.denge_ekle(e, n)


# 1 — Dakyō: yumruğun önünde sıkışan hava merceği darbeyle açılır; sersemletir
static func dakyo(pj, c: Node3D, t) -> void:
	var y := _on(pj, c, t, 5.0)
	pj.busy(c, 0.45)
	pj.anim(c, "dash", 1.6)
	var bas: Vector3 = c.global_position
	var fw: Vector3 = y["f"]
	var git := 2.2
	if y["t"] != null and pj.live(y["t"]):
		git = clampf((y["t"].global_position - bas).length() - 1.1, 0.0, 4.0)
	pj.every(0.1, 0.016, func(_i, k):
		if pj.live(c): c.global_position = Vector3(bas.x, c.global_position.y, bas.z) + fw * git * k)
	pj.after(0.12, func():
		if not pj.live(c):
			return
		var el: Vector3 = c.global_position + Vector3.UP * 1.2 + fw * 0.7
		var m := parca("mercek", "ses")
		m.global_position = el
		m.look_at(el + fw, Vector3.UP)
		ac(m, 0.38, func(n, u): n.scale = Vector3(0.5 + 2.2 * u, 0.5 + 2.2 * u, 2.4 - 1.2 * u))
		var h: Array = pj.hit(c, el + fw * 0.6, 1.5, pj.inf(c, "hibiki_dakyo", 0.75, {"knock": 9.0, "kind": "heavy", "melee": true, "dir": fw, "hitstop": 0.07}))
		for e in h:
			pj.st(e, "stun", 0.7)
		isilt(el, 3.0, 5.0)
		Sfx.play("hit_heavy", el, 0.9, 1.0)
		Sfx.play("clash", el, 0.55, 0.5))


# 2 — Shinshō: avuç değer, titreşim bedenden geçip arkada desen olarak çıkar; hasarı az, dengeyi ağır bozar
static func shinsho(pj, c: Node3D, t) -> void:
	var y := _on(pj, c, t, 4.0)
	pj.busy(c, 0.5)
	var fw: Vector3 = y["f"]
	_yanas(pj, c, y["t"], fw)
	pj.after(0.14, func():
		if not pj.live(c):
			return
		var el: Vector3 = c.global_position + Vector3.UP * 1.25 + fw * 1.0
		var h: Array = pj.hit(c, el, 1.6, pj.inf(c, "hibiki_shinsho", 0.4, {"knock": 2.0, "kind": "light", "melee": true, "dir": fw, "hitstop": 0.09}))
		_denge(pj, h, 62.0)
		for e in h:
			pj.st(e, "stun", 0.45)
		for i in 3:
			pj.after(0.05 * i, func():
				var d := parca("sert_desen_" + ("b" if i == 1 else "a"), "ses")
				d.global_position = el + fw * (0.9 + 0.75 * i)
				d.look_at(d.global_position + fw, Vector3.UP)
				d.rotate_object_local(Vector3.RIGHT, PI * 0.5)
				ac(d, 0.5, func(n, u): n.scale = Vector3.ONE * (0.35 + (0.9 + 0.4 * i) * u)))
		isilt(el + fw, 2.4, 5.0)
		Sfx.play("th_palm", el, 0.8, 1.0)
		Sfx.play("clash", el, 0.4, 0.45))


# 3 — Zankyō: art arda üç atılışlı darbe; her darbenin yankısı biraz sonra aynı yere bir daha vurur
static func zankyo(pj, c: Node3D, t) -> void:
	var y := _on(pj, c, t, 12.0)
	pj.busy(c, 0.95)
	var tt = y["t"]
	for i in 3:
		pj.after(0.27 * i, func():
			if not pj.live(c):
				return
			var fw: Vector3 = pj.fwd(c, tt)
			var bas: Vector3 = c.global_position
			var git := 3.4
			if tt != null and pj.live(tt):
				git = clampf((tt.global_position - bas).length() - 1.1, 0.0, 6.0)
			pj.anim(c, "dash", 1.8)
			var iz := parca("yanki", "ses")
			iz.global_position = bas
			iz.look_at(bas + fw, Vector3.UP)
			ac(iz, 0.45, func(n, u):
				if is_instance_valid(c): n.global_position = c.global_position.lerp(bas, 0.15)
				n.scale = Vector3(1, 1, 0.3 + 1.2 * u))
			pj.every(0.12, 0.016, func(_q, k):
				if pj.live(c): c.global_position = Vector3(bas.x, c.global_position.y, bas.z) + fw * git * k)
			pj.after(0.13, func():
				if not pj.live(c):
					return
				var el: Vector3 = c.global_position + Vector3.UP * 1.1 + fw * 0.9
				pj.hit(c, el, 1.5, pj.inf(c, "hibiki_zankyo", 0.24, {"knock": 1.5, "kind": "light", "melee": true, "dir": fw}))
				Sfx.play("hit_heavy", el, 1.2 + 0.12 * i, 0.7)
				pj.after(0.3, func():
					if not pj.live(c):
						return
					var h: Array = pj.hit(c, el, 1.9, pj.inf(c, "hibiki_zankyo", 0.16, {"knock": 1.0 if i < 2 else 8.0, "kind": "light" if i < 2 else "heavy", "dir": fw}))
					if randf() < 0.5:
						for e in h: pj.st(e, "stun", 0.4)
					var m := parca("mercek", "ses", null, {"guc": 0.7})
					m.global_position = el
					m.look_at(el + fw, Vector3.UP)
					ac(m, 0.3, func(n, u): n.scale = Vector3.ONE * (0.6 + 1.0 * u))
					Sfx.play("clash", el, 0.6 + 0.08 * i, 0.3))))


# 4 — Onsa-dori: rakibi iki yandan kıstıran diyapazon; mühür dizemez, elindeki iş yarım kalır
static func onsa_dori(pj, c: Node3D, t) -> void:
	var y := _on(pj, c, t, 4.0)
	pj.busy(c, 0.85)
	var fw: Vector3 = y["f"]
	_yanas(pj, c, y["t"], fw)
	pj.after(0.15, func():
		if not pj.live(c):
			return
		var h: Array = pj.hit(c, c.global_position + Vector3.UP * 1.2 + fw, 1.5, pj.inf(c, "hibiki_onsa_dori", 0.3, {"knock": 0.0, "kind": "light", "melee": true, "dir": fw}))
		if h.is_empty():
			return
		var e: Node3D = h[0]
		pj.st(e, "bind", 1.1)
		pj.st(e, "sealed", 3.0)
		var f := parca("catal", "ses")
		var bag := O.zb(e)
		O.surec(f, 1.0, func(x: float):
			var ee = bag.get_ref()
			if ee != null:
				f.global_position = ee.global_position + Vector3.UP * 1.45 - fw * 0.42
				f.look_at(f.global_position + fw, Vector3.UP)
			var tit := sin(x * 190.0) * 0.12 * (1.0 - x)
			f.scale = Vector3(1.35 + tit, 1.6, 1.25) * clampf(x / 0.08, 0.2, 1.0)
			f.set_instance_shader_parameter("guc", 1.8)
			f.set_instance_shader_parameter("sonum", clampf((x - 0.75) / 0.25, 0.0, 1.0)))
		for i in 4:
			pj.after(0.2 * i, func():
				if pj.live(c) and pj.live(bag.get_ref()):
					var ee: Node3D = bag.get_ref()
					pj.hit(c, ee.global_position + Vector3.UP * 1.2, 0.7, pj.inf(c, "hibiki_onsa_dori", 0.09, {"knock": 0.0, "kind": "light"}))
					desen(pj.gp(ee.global_position), 1.0 + 0.35 * i, 1.6)
					Sfx.play("clash", ee.global_position, 0.9 + 0.1 * i, 0.4)))


# 5 — Kyōha: bileklikten art arda çıkan dört oluklu ses levhası; dengeyi bozar, kulak çınlaması yavaşlatır
static func kyoha(pj, c: Node3D, t) -> void:
	var y := _on(pj, c, t, 20.0)
	pj.busy(c, 0.75)
	for i in 4:
		pj.after(0.13 * i, func():
			if not pj.live(c):
				return
			var fw: Vector3 = pj.fwd(c, y["t"])
			var pr := Projectile.new()
			pr.shooter = c; pr.vel = fw * 24.0; pr.radius = 1.1; pr.life = 0.75; pr.pierce = true; pr.blockable = true
			pr.info = pj.inf(c, "hibiki_kyoha", 0.27, {"knock": 4.0, "kind": "light", "dir": fw})
			var d := parca("dalga", "ses", pr)
			var h := {"t": 0.0}
			pr.on_tick = func(_p, dt):
				h["t"] += dt
				if is_instance_valid(d):
					d.scale = Vector3(1.0 + 3.0 * h["t"], 1.1 + 1.6 * h["t"], 1.2)
					d.set_instance_shader_parameter("sonum", clampf((h["t"] - 0.45) / 0.3, 0.0, 1.0))
			pr.on_hit = func(_p2: Vector3, hd):
				if hd != null:
					_denge(pj, [hd], 14.0)
					pj.st(hd, "slow", 1.8)
			pj.get_tree().current_scene.add_child(pr)
			pr.global_position = c.global_position + Vector3.UP * 1.15 + fw * 0.8
			pr.look_at(pr.global_position + fw, Vector3.UP)
			isilt(pr.global_position, 1.6, 4.0, 0.2)
			Sfx.play("clash", pr.global_position, 0.7 + 0.12 * i, 0.5))


# 6 — Onatsu: ayak ucundan patlayan ses basıncı; yerden on iki tepeli bir halka kalkar, yakındakini uzağa iter
static func onatsu(pj, c: Node3D, t) -> void:
	_on(pj, c, t, 6.0)
	pj.busy(c, 0.7)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		var at: Vector3 = pj.gp(c.global_position)
		var r := 6.0
		var k := parca("kabarma", "ses", null, {"guc": 1.3})
		k.global_position = at + Vector3.UP * 0.05
		ac(k, 0.55, func(n, u): n.scale = Vector3(0.6 + r * u, 1.0 + 4.2 * sin(u * PI * 0.8), 0.6 + r * u))
		desen(at, r * 0.85, 3.0, "b")
		ziplat(pj, at, r * 0.8, 16, 1.6)
		for e in pj.hit(c, at + Vector3.UP, r, pj.inf(c, "hibiki_onatsu", 0.6, {"knock": 20.0, "launch": 4.0, "kind": "heavy", "hitstop": 0.06})):
			pj.st(e, "slow", 2.6)
		isilt(at + Vector3.UP, 4.0, 9.0, 0.45)
		Sfx.play("boom", at, 1.4, 0.8)
		Sfx.play("clash", at, 0.35, 0.6))


# 7 — Kyōkyaku: savrulan bacağın çizdiği dişli ses orağı; geniş süpürür, sendeletir
static func kyokyaku(pj, c: Node3D, t) -> void:
	var y := _on(pj, c, t, 7.0)
	pj.busy(c, 0.55)
	var fw: Vector3 = y["f"]
	pj.after(0.12, func():
		if not pj.live(c):
			return
		var el: Vector3 = c.global_position + Vector3.UP * 1.0
		var o := parca("orak", "ses", null, {"guc": 1.4})
		o.global_position = el
		o.look_at(el + fw, Vector3.UP)
		var b0 := o.basis
		ac(o, 0.42, func(n, u):
			n.basis = b0 * Basis(Vector3.UP, 1.5 - 2.4 * u) * Basis(Vector3.FORWARD, 0.25)
			n.scale = Vector3(1.4 + 1.5 * u, 2.0, 1.4 + 1.5 * u))
		var h: Array = pj.hit(c, el + fw * 1.6, 2.7, pj.inf(c, "hibiki_kyokyaku", 0.72, {"knock": 10.0, "launch": 3.0, "kind": "heavy", "melee": true, "dir": fw, "hitstop": 0.06}))
		_denge(pj, h, 30.0)
		isilt(el + fw, 2.6, 6.0)
		Sfx.play("whoosh", el, 0.9, 0.9)
		Sfx.play("clash", el, 0.5, 0.45))


# 8 — Jikyō: iki el yerde; zemin çalgı derisi gibi titrer, toz desene dizilir, üstündekinin ayağı tutmaz
static func jikyo(pj, c: Node3D, t) -> void:
	_on(pj, c, t, 9.0)
	pj.busy(c, 1.0)
	var at: Vector3 = pj.gp(c.global_position)
	var r := 9.0
	desen(at, r, 4.2, "b")
	desen(at, r * 0.55, 3.4, "a")
	for i in 4:
		pj.after(0.16 + 0.17 * i, func():
			if not pj.live(c):
				return
			ziplat(pj, at, r * 0.85, 9, 0.9)
			var h: Array = pj.hit(c, at + Vector3.UP * 0.6, r, pj.inf(c, "hibiki_jikyo", 0.15, {"knock": 0.0, "kind": "light"}))
			for e in h:
				pj.st(e, "bind", 0.6 if i < 3 else 1.3)
			_denge(pj, h, 9.0)
			isilt(at + Vector3.UP * 0.4, 1.8, r, 0.16)
			Sfx.play("earth", at, 1.5 - 0.1 * i, 0.5)
			Sfx.play("clash", at, 0.3, 0.35))


# 9 — Genpeki: çevrede gerilen yirmi dört tel; hafif mermiyi çınlayıp geri savurur, belli bir darbeyi üstüne alır ve kopar
static func genpeki(pj, c: Node3D, t) -> void:
	_on(pj, c, t, 6.0)
	bilezik(c, 14.0)
	pj.busy(c, 0.5)
	if c is Player:
		Buffs.add("hibiki_genpeki", 14.0, {"armor": 0.75})
	elif c.has_method("add_buff"):
		c.add_buff("hibiki_genpeki", 14.0, {"armor": 0.75})
	var tl := parca("tel", "ses", null, {"guc": 0.9})
	var bag := O.zb(c)
	var h := {"cin": 0.0, "son": -1.0}
	O.surec(tl, 14.0, func(x: float):
		var cc = bag.get_ref()
		if cc == null or not pj.live(cc):
			tl.visible = false
			return
		var sh: Dictionary = (cc.get_meta("shields", {}) as Dictionary).get("hibiki_genpeki", {})
		if h["son"] < 0.0 and x > 0.3 and (float(sh.get("hp", 0.0)) <= 0.0 or x > 13.5):
			h["son"] = x
			Sfx.play("clash", cc.global_position, 1.5, 0.7)
		var g := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 3.0)
		h["cin"] = maxf(0.0, h["cin"] - get_dt())
		tl.global_position = pj.gp(cc.global_position) + Vector3.UP * 0.02
		tl.rotation.y = x * 0.5
		tl.scale = Vector3(1.45, 1.0 * g, 1.45) * (1.0 + 0.05 * sin(x * 120.0) * h["cin"])
		tl.set_instance_shader_parameter("guc", 0.9 + 2.4 * h["cin"])
		if h["son"] >= 0.0:
			tl.set_instance_shader_parameter("sonum", clampf((x - h["son"]) / 0.35, 0.0, 1.0))
			return
		for pr in cc.get_tree().get_nodes_in_group("projectiles"):
			var s = pr.get("shooter")
			if s == cc or not is_instance_valid(s) or not Combat.hostile(cc, s) or not "vel" in pr or pr.has_meta("hibiki_s"):
				continue
			var d: Vector3 = pr.global_position - cc.global_position - Vector3.UP
			if d.length() < 1.9 and float((pr.info as Dictionary).get("dmg", 0.0)) < float(cc.max_hp) * 0.09:
				pr.set_meta("hibiki_s", true)
				pr.vel = (d.normalized() + Vector3.UP * 0.35).normalized() * (pr.vel as Vector3).length() * 0.8
				pr.shooter = cc
				h["cin"] = 1.0
				isilt(pr.global_position, 2.0, 4.0, 0.2)
				Sfx.play("clink", pr.global_position, 1.0, 0.9))
	Sfx.play("clash", c.global_position, 0.8, 0.5)


static func get_dt() -> float:
	return (Engine.get_main_loop() as SceneTree).root.get_process_delta_time()


# 10 — Kyōon Kaihō: bileklikteki bütün diller aynı anda serbest kalır. Çok güçlü; ses yapanın bedenini de sarsar (can bedeli + yavaşlama)
static func kyoon_kaiho(pj, c: Node3D, t) -> void:
	_on(pj, c, t, 12.0)
	pj.busy(c, 1.35)
	var at: Vector3 = pj.gp(c.global_position)
	for i in 5:   # çınlama yükselir: içe çekilen desenler
		pj.after(0.12 * i, func():
			var d := parca("mercek", "ses", null, {"guc": 0.5 + 0.2 * i})
			d.global_position = at + Vector3.UP * 1.2
			d.rotation = Vector3(PI * 0.5, i * 1.3, 0)
			ac(d, 0.3, func(n, u): n.scale = Vector3.ONE * (3.4 - 2.9 * u))
			Sfx.play("clash", at, 0.6 + 0.2 * i, 0.35))
	pj.after(0.72, func():
		if not pj.live(c):
			return
		var r := 12.0
		for i in 3:
			var k := parca("kabarma", "ses", null, {"guc": 1.8 - 0.4 * i})
			k.global_position = at + Vector3.UP * (0.05 + 0.9 * i)
			k.rotation.y = i * 0.26
			ac(k, 0.75 + 0.12 * i, func(n, u): n.scale = Vector3(0.8 + (r - 3.0 * i) * u, 2.0 + 6.0 * sin(u * PI * 0.75), 0.8 + (r - 3.0 * i) * u))
		for i in 8:
			var y := Vector3(sin(TAU * i / 8.0), 0, cos(TAU * i / 8.0))
			var d := parca("dalga", "ses", null, {"guc": 1.3})
			d.global_position = at + Vector3.UP * 1.3
			d.look_at(d.global_position + y, Vector3.UP)
			ac(d, 0.6, func(n, u):
				n.global_position = at + Vector3.UP * (1.3 + 0.8 * u) + y * r * 0.75 * u
				n.scale = Vector3(1.0 + 3.0 * u, 1.5 + 1.8 * u, 1.4))
		desen(at, r, 6.5, "b")
		desen(at, r * 0.6, 5.0, "a")
		ziplat(pj, at, r * 0.9, 34, 3.0)
		var h: Array = pj.hit(c, at + Vector3.UP, r, pj.inf(c, "hibiki_kyoon_kaiho", 1.5, {"knock": 22.0, "launch": 8.0, "kind": "heavy", "hitstop": 0.12}))
		for e in h:
			pj.st(e, "stun", 1.4)
		_denge(pj, h, 45.0)
		c.hp = maxf(1.0, c.hp - c.max_hp * 0.08)
		pj.st(c, "slow", 2.0)
		isilt(at + Vector3.UP * 1.5, 7.0, r * 1.6, 0.7)
		Sfx.play("boom", at, 0.8, 1.2)
		Sfx.play("clash", at, 0.25, 0.9))
