extends RefCounted
## Kieru Rasengan v2 (Raiton rehberi kart 042): uçuş ortasında kaybolan sarmal küre. Palet F (soluk çift kontur).
## Oynanış eskisiyle birebir (raiton_g13.kieru_rasengan): meşguliyet 0.9, menzil 22, el noktası atış anında, 0.4 sn sonra mermi
## hız 24, ömür 1.6, hasar 1.8 (vuruş 18, kaldırma 4, ağır), güdüm 6.0; atıştan 0.15 sn sonra görünmez, 0.4 sn'de yeniden görünür.
## Görsel: plan/blender/raiton/v2/kieru_rasengan.py → data/fx_kieru_rasengan.bin.
## Hazırlık: avuç üstünde kesişen üç ince dönel lif daralıp hızlanır, ortada çekirdek ve sarmal kütle toplanır.
## Uçuş: sarmal bantlı kütle + kısa kavisli art iz (dünyada). Kaybolurken kütle ile iz aynı anda silinir, uğultu yarıda kesilir;
## görünmez evrede ışık, gölge, iz, ses yok. Yeniden belirişte gerçek konumda merkezden açılır. Temasta döner hava halkası sıkışıp genişler.

const ID := "kieru_rasengan"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")

## Sarmal kütle: kendi ışığıyla; içte dönen sarmal bantlar (2 ton), kenarda soluk çift kontur
const SARMAL_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.188, 0.22, 0.337);
uniform vec3 c1 : source_color = vec3(0.518, 0.592, 0.749);
uniform vec3 c2 : source_color = vec3(0.867, 0.922, 1.0);
instance uniform float hiz = 2.5;     // sarmal dönüş hızı (tur/sn)
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
varying vec3 lp;
float h1(float n) { uint krm_h = floatBitsToUint(n) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() { lp = VERTEX; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float r = h1(floor(UV.x * 8.0) * 11.0 + floor(UV.y * 9.0) * 5.0 + evre);
	float d = r - sonum * 1.05;
	float aw0 = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((d) - (-aw0))); }
	ALPHA = clamp(d / aw0 * 0.5 + 0.5, 0.0, 1.0);
	
	// sarmal: eksen etrafındaki açı + enlem burgusu, zamanla döner
	float a = atan(lp.y, lp.x) / 6.2831853;
	float lat = lp.z / 0.3;
	float b = fract(a * 3.0 + lat * 0.9 + sign(lat) * lat * lat * 0.6 - TIME * hiz + evre);
	float bw = max(fwidth(b), 1e-3);
	float bant = smoothstep(0.42 - bw, 0.42 + bw, b) * (1.0 - smoothstep(0.92 - bw, 0.92 + bw, b));
	vec3 col = mix(c1, c2 * 1.25, bant);
	// çift kontur: dışta koyu, arada açık, içte ikinci koyu çizgi
	float f = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float w = clamp(fwidth(f) * 0.75, 1e-4, 0.1);
	float ic = smoothstep(0.6 - w, 0.6 + w, f) * (1.0 - smoothstep(0.68 - w, 0.68 + w, f));
	float dis = smoothstep(0.84 - w, 0.84 + w, f);
	col = mix(col, c1, smoothstep(0.68 - w, 0.68 + w, f));
	col = mix(col, c0, clamp(ic + dis, 0.0, 1.0));
	ALBEDO = col;

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""
static var _sarmal: ShaderMaterial


static func sarmal() -> ShaderMaterial:
	if _sarmal == null:
		var sh := Shader.new()
		sh.code = Game.sh(SARMAL_SH)
		_sarmal = ShaderMaterial.new()
		_sarmal.shader = sh
		var r: Array = O.AILE["F"]
		for k in 3:
			_sarmal.set_shader_parameter("c%d" % k, Color(r[k]))
	return _sarmal


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 22.0)
	var from: Vector3 = pj.hand_pos(c, true)
	var vs := sqrt(maxf(1.0, VFX.yog))
	_hazirlik(pj, c, v, vs)
	var hb := {"c": c, "tt": tt}
	pj.after(0.4, func():
		var cc = hb["c"]
		var tt2 = hb["tt"] if is_instance_valid(hb["tt"]) else null
		if not pj.live(cc):
			return
		var hv := _kutle(v, vs)
		var pr = pj.shot(cc, from, pj.aim_at(cc, tt2, from), 24.0, hv, pj.inf(cc, ID, 1.8, {"knock": 18.0, "launch": 4.0, "kind": "heavy"}), tt2, false, 1.6)
		pr.homing_turn = 6.0
		var izler: Array = []
		var st := {"t": 0.0, "iz": 0.0, "gor": true}
		pr.on_tick = func(p, dt: float) -> void:
			st["t"] += dt
			if not st["gor"]:
				return
			st["iz"] += dt
			if st["iz"] > 0.035 and O.kamera_uzak(p.global_position) < 50.0:
				st["iz"] = 0.0
				_iz(v, p, vs, izler)
		pr.on_hit = func(p: Vector3, _h) -> void:
			var ileri: Vector3 = pr.vel.normalized() if pr.vel.length() > 0.1 else -pr.global_basis.z
			_carp(pj, v, p, ileri, vs)
		var hw: WeakRef = weakref(hv)
		pj.after(0.15, func():   # fırlatılınca kaybolur: kütle ve iz aynı anda; uğultu yarıda kesilir
			var x = hw.get_ref()
			if x == null:
				return
			st["gor"] = false
			x.visible = false
			var a: AudioStreamPlayer3D = x.get_node_or_null("ses")
			if a:
				a.stop()
			for n in izler:
				if is_instance_valid(n):
					n.queue_free()
			izler.clear())
		pj.after(0.4, func():   # hedefin yanında yeniden belirir: merkezden açılır
			var x = hw.get_ref()
			if x == null:
				return
			x.visible = true
			st["gor"] = true
			_belir(v, x, vs)))
	Sfx.play("wind", c.global_position, 1.4)


## Avuç üstü 0.4 sn: üç eğik lif halkası daralıp hızlanır, çekirdek ve kütle ortada toplanır; el nereye giderse oraya
static func _hazirlik(pj, c: Node3D, v: Dictionary, vs: float) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	var lifler: Array = []
	for k in 3:
		var e := Node3D.new()
		e.rotation = Vector3([0.5, -0.7, 1.2][k], [0.0, 0.9, -0.5][k], [0.0, 0.0, 0.35][k])
		var l := O.mi(v, "lif", O.simsek("F", 1.5), {"titre": 0.004, "sik": 12.0, "yuru": 0.0})
		e.add_child(l)
		n.add_child(e)
		lifler.append(l)
	var ck := O.mi(v, "cekirdek", O.simsek("F", 1.8), {"titre": 0.0})
	ck.scale = Vector3.ONE * 0.001
	n.add_child(ck)
	var ku := O.mi(v, "kure", sarmal(), {"hiz": 3.5})
	ku.scale = Vector3.ONE * 0.001
	n.add_child(ku)
	var cw: WeakRef = weakref(c)
	var son := [0.0]
	O.surec(n, 0.42, func(x: float):
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx):
			n.visible = false
			return
		var dt: float = x - son[0]
		son[0] = x
		n.global_position = pj.live_hand(cx, true) + Vector3.UP * 0.16 * vs
		var u := clampf(x / 0.4, 0.0, 1.0)
		for k in 3:
			var l: MeshInstance3D = lifler[k]
			l.get_parent().rotate_object_local(Vector3.FORWARD, dt * (8.0 + 22.0 * u) * (1.0 if k % 2 == 0 else -1.0))
			l.scale = Vector3.ONE * vs * lerpf(1.7, 0.85, u * u)
			l.set_instance_shader_parameter("yuru", clampf(x / 0.1, 0.0, 1.0) * 1.05)
			l.set_instance_shader_parameter("sonum", clampf((x - 0.36) / 0.06, 0.0, 1.0))
		ck.scale = Vector3.ONE * vs * clampf((x - 0.12) / 0.12, 0.001, 1.0)
		ku.scale = Vector3.ONE * vs * 0.8 * clampf((x - 0.22) / 0.16, 0.001, 1.0))
	Sfx.play("rasengan", c.global_position, 1.2, 0.6)


## Mermi kökündeki kütle: sarmal küre + çekirdek + iki dönen lif + ışık + uğultu (hepsi kökün çocuğu: görünmezken hepsi susar)
static func _kutle(v: Dictionary, vs: float) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	g.scale = Vector3.ONE * vs
	kok.add_child(g)
	g.add_child(O.mi(v, "kure", sarmal(), {"hiz": 3.0}))
	g.add_child(O.mi(v, "cekirdek", O.simsek("F", 1.8), {"titre": 0.0}))
	for k in 2:
		var l := O.mi(v, "lif", O.simsek("F", 1.4), {"titre": 0.005, "sik": 14.0})
		l.rotation = Vector3(0.6 + k * 1.1, k * 0.8, 0.3)
		l.scale = Vector3.ONE * 1.12
		g.add_child(l)
	var tw := Game.safe_loops(g.create_tween())
	tw.tween_method(func(x: float): g.rotation.z = x, 0.0, TAU, 0.35)
	O.isik(kok, 1.3, 4.0, Color(0.7, 0.78, 1.0))
	var a := AudioStreamPlayer3D.new()
	a.name = "ses"
	a.stream = Sfx._pick("rasengan")
	a.unit_size = 5.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.55))
	a.autoplay = true
	kok.add_child(a)
	return kok


## Art iz: kısa kavisli parça dünyada kalır, 0.15 sn'de söner (kaybolma anında hepsi birden silinir)
static func _iz(v: Dictionary, p: Node3D, vs: float, izler: Array) -> void:
	var iz := O.mi(v, "iz", O.simsek("F", 1.2), {"titre": 0.0})
	O.sahne().add_child(iz)
	iz.global_transform = Transform3D(p.global_basis.scaled(Vector3.ONE * vs), p.global_position)
	iz.rotate_object_local(Vector3.FORWARD, randf() * TAU)
	izler.append(iz)
	O.surec(iz, 0.15, func(x: float):
		iz.set_instance_shader_parameter("sonum", x / 0.15))


## Yeniden beliriş: kütle merkezden açılır (0.07 sn), ince bir dönüş halkası çevresinde kısa döner
static func _belir(v: Dictionary, x: Node3D, vs: float) -> void:
	var g: Node3D = x.get_node_or_null("g")
	if g:
		g.scale = Vector3.ONE * 0.01
		var tw := g.create_tween()
		tw.tween_property(g, "scale", Vector3.ONE * vs * 1.15, 0.05).set_ease(Tween.EASE_OUT)
		tw.tween_property(g, "scale", Vector3.ONE * vs, 0.05)
	var a: AudioStreamPlayer3D = x.get_node_or_null("ses")
	if a:
		a.play()
	Sfx.play("whoosh", x.global_position, 1.5, 0.7)
	var h := O.mi(v, "halka", O.simsek("F", 1.4), {"titre": 0.01, "sik": 18.0})
	x.add_child(h)
	h.rotation.x = PI * 0.5
	O.surec(h, 0.16, func(t: float):
		h.scale = Vector3.ONE * vs * lerpf(0.25, 0.7, t / 0.16)
		h.rotate_object_local(Vector3.UP, -0.35)
		h.set_instance_shader_parameter("sonum", clampf((t - 0.06) / 0.1, 0.0, 1.0)))


## Temas: döner hava halkası önce sıkışır (0.05 sn), sonra genişleyip döner ve söner; yere yakınsa yerde de yassı halka, çimen yatar
static func _carp(pj, v: Dictionary, p: Vector3, ileri: Vector3, vs: float) -> void:
	Sfx.play("rasengan", p, 0.8, 0.9)
	Sfx.play("wind", p, 1.1, 0.7)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var yan := ileri.cross(Vector3.UP if absf(ileri.y) < 0.95 else Vector3.RIGHT).normalized()
	kok.global_basis = Basis(yan, ileri, yan.cross(ileri)).orthonormalized()   # halka düzlemi gidişe dik
	var hs: Array = []
	for k in 2:
		var h := O.mi(v, "halka", O.simsek("F", 1.5), {"titre": 0.015, "sik": 16.0})
		h.rotation.y = k * PI
		kok.add_child(h)
		hs.append(h)
	var l := O.isik(kok, 3.0, 7.0, Color(0.75, 0.82, 1.0))
	O.surec(kok, 0.5, func(x: float):
		var s := 0.0
		if x < 0.05:
			s = lerpf(0.6, 0.32, x / 0.05)
		else:
			var u := clampf((x - 0.05) / 0.3, 0.0, 1.0)
			s = lerpf(0.32, 2.4, 1.0 - pow(1.0 - u, 3.0))
		for h in hs:
			(h as MeshInstance3D).scale = Vector3.ONE * s * vs
			(h as MeshInstance3D).rotate_object_local(Vector3.UP, -0.3)
			(h as MeshInstance3D).set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.3, 0.0, 1.0))
		if l:
			l.light_energy = 3.0 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))
	var g: Vector3 = pj.gp(p)
	if p.y - g.y < 2.0:
		var yh := O.mi(v, "halka", O.simsek("F", 1.2), {"titre": 0.01, "sik": 12.0})
		O.sahne().add_child(yh)
		yh.global_position = g + Vector3.UP * 0.05
		O.surec(yh, 0.55, func(x: float):
			var u := clampf((x - 0.04) / 0.35, 0.0, 1.0)
			yh.scale = Vector3(1, 0.3, 1) * vs * lerpf(0.4, 3.0, 1.0 - pow(1.0 - u, 3.0))
			yh.rotate_object_local(Vector3.UP, -0.22)
			yh.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.35, 0.0, 1.0)))
		O.YI.ekle(g, 3.6 * vs, O.YI.RUZGAR, 1.2, ileri, 1.0)
	if O.kamera_uzak(p) < 35.0:
		var kv := O.kivilcim(8, 0.2, -ileri, 80.0, 3.0, 7.0, ["DDEBFF", "8497BF"])
		O.sahne().add_child(kv)
		kv.global_position = p
		kv.get_tree().create_timer(0.6).timeout.connect(kv.queue_free)
