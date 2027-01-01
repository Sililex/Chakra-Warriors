extends RefCounted
## Fūton: Renkūdan v2 (Fūton rehberi kart 047, palet H): derin nefesle sıkıştırılan dev hava güllesi ağızdan fırlar.
## Oynanış eskisiyle birebir (futon_g2.futon_renkudan): meşguliyet 0.9, hedef 30 m, 0.4 sn'de ağızdan atış: hız 30, güdümlü (dönüş 2.0),
## delmez, ömür 1.6, yarıçap 1.4, hasar 1.0 (savurma 18, kaldırma 4, ağır); temasta 5 m içine hasar 0.5 (savurma 14, kaldırma 3, ağır), sarsıntı 0.6.
## Görsel: plan/blender/futon/v2/futon_renkudan.py → data/fx_futon_renkudan.bin. Önce ağza çekilen ince akımlar; gülle = yalnız arkasını kıran
## dolgun basınç merceği (bu dosyadaki kırılma gölgelendiricisi) + onu saran, birbirine ters dönen iki kalın halka; iz ayrı kök (mermiden beslenir,
## erken durursa son geçerli noktada söner); alçakta uçarken alt kenar tozu süpürür; temasta her yana açılan yassı süpürme halkası.

const ID := "futon_renkudan"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const OLC := 1.25   # görsel yarıçap (model 1 m)

const MERCEK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
uniform sampler2D ekran : hint_screen_texture, filter_linear_mipmap;
instance uniform float guc = 1.0;
void fragment() {
	// basınç merceği: kenara doğru arka plan içe doğru kırılır; renk eklemez (yalnız çok ince açık kenar)
	float kenar = 1.0 - abs(dot(NORMAL, VIEW));
	vec2 o = NORMAL.xy * (0.03 + 0.05 * kenar) * guc;
	vec3 arka = textureLod(ekran, SCREEN_UV - o, 0.0).rgb;
	float w = fwidth(kenar);
	ALBEDO = mix(arka, vec3(0.91, 0.98, 0.98), smoothstep(0.86 - w, 0.86 + w, kenar) * guc);
	ALPHA = 1.0;
}
"""
static var _mm: ShaderMaterial


static func _mercek() -> ShaderMaterial:
	if _mm == null:
		var sh := Shader.new()
		sh.code = Game.sh(MERCEK_SH)
		_mm = ShaderMaterial.new()
		_mm.shader = sh
	return _mm


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 30.0)
	var mo: Vector3 = pj._mouth_pos(c)
	if not v.is_empty():
		_cek(v, mo, c.face_dir())
	var h := {"c": c, "tt": tt}   # gecikmeli çağrılar düğümü doğrudan tutmaz (silinirse hata yağmuru)
	pj.after(0.4, func(): _at(pj, v, h))
	Sfx.play("wind", c.global_position, 0.8)


static func _at(pj, v: Dictionary, h: Dictionary) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null or not pj.live(c):
		return
	var tt: Node3D = h["tt"] if is_instance_valid(h["tt"]) else null
	var from: Vector3 = pj._mouth_pos(c)
	var ad: Vector3 = pj.aim_at(c, tt, from)
	var ball := _gulle(v)
	var pr = pj.shot(c, from, ad, 30.0, ball, pj.inf(c, ID, 1.0, {"knock": 18.0, "launch": 4.0, "kind": "heavy", "element": "fuuton"}), tt, false, 1.6)
	pr.radius = 1.4
	pr.homing_turn = 2.0
	var ph := {"pr": pr, "t": 0.0}
	pr.on_tick = func(p, dt: float) -> void:
		ph["t"] = float(ph["t"]) + dt
		_ucus(pj, p, dt, ph)
	pr.on_hit = func(p: Vector3, _h) -> void:
		var cc: Node3D = h["c"] if is_instance_valid(h["c"]) else null
		var g: Vector3 = pj.gp(p)
		var yer: bool = p.y - g.y < 2.5
		if not v.is_empty():
			_supur(v, g if yer else p - Vector3.UP * 0.3, yer, ad)
		if cc != null:
			pj.hit(cc, p, 5.0, pj.inf(cc, ID, 0.5, {"knock": 14.0, "launch": 3.0, "kind": "heavy", "element": "fuuton"}))
		pj.shake(0.6)
	if not v.is_empty():
		_iz(v, pr)
	Sfx.play("wind", from, 0.55, 1.0)
	Sfx.play("boom", from, 1.6, 0.45)


## Nefes: önde dağınık altı ince akım ağza akar (0.4 sn), son anda sıkışır
static func _cek(v: Dictionary, mo: Vector3, d: Vector3) -> void:
	var m := O.mi(v, "cek", O.akim("H"), {"bosluk": 0.45, "akis": -6.0, "yuru": 2.0})
	O.sahne().add_child(m)
	m.global_position = mo
	var B := Basis.looking_at(d, Vector3.UP)
	O.surec(m, 0.42, func(x: float):
		var s := 1.3 - 0.6 * clampf(x / 0.4, 0.0, 1.0)
		m.global_basis = B * Basis(Vector3.FORWARD, x * 3.0) * Basis.from_scale(Vector3(s, s, s))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.34) / 0.08, 0.0, 1.0)))
	Sfx.play("wind", mo, 1.4, 0.4)


## Gülle (mermiye bağlı, -Z ileri): mercek + ters dönen iki kalın halka; ilk 0.06 sn'de ağızdan şişer
static func _gulle(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	kok.name = "kok"
	if v.is_empty():
		return kok
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	g.add_child(O.mi(v, "on", _mercek(), {"guc": 1.0}))
	var a := O.mi(v, "halka_a", O.akim("H"), {"bosluk": 0.0, "akis": 2.5})
	var b := O.mi(v, "halka_b", O.akim("H"), {"bosluk": 0.15, "akis": -3.0})
	a.name = "a"
	b.name = "b"
	g.add_child(a)
	g.add_child(b)
	g.scale = Vector3.ONE * 0.3
	return kok


## Uçuş (her kare): şişme, halkalar ters yönlere döner (60 kare/sn'de geri dönüyor görünmeyecek hızda), alçakta toz süpürme
static func _ucus(pj, p, dt: float, ph: Dictionary) -> void:
	var t: float = ph["t"]
	var g: Node3D = p.get_node_or_null("kok/g")
	if g:
		var u := clampf(t / 0.06, 0.0, 1.0)
		g.scale = Vector3.ONE * OLC * (0.3 + 0.7 * u * (2.0 - u)) * Vector3(1.0, 1.0, 1.0 - 0.08 * sin(t * 30.0))
		var a: Node3D = g.get_node_or_null("a")
		var b: Node3D = g.get_node_or_null("b")
		if a:
			a.rotation.z = t * 7.0
		if b:
			b.rotation.z = -t * 5.5
	ph["toz"] = float(ph.get("toz", 0.0)) + dt
	if ph["toz"] < 0.07:
		return
	ph["toz"] = 0.0
	var pos: Vector3 = p.global_position
	var yer := Game.terrain_height(pos.x, pos.z)
	if pos.y - yer > 2.6:
		return
	var ileri: Vector3 = p.vel.normalized() if p.vel.length() > 0.1 else -p.global_basis.z
	O.YI.ekle(Vector3(pos.x, yer, pos.z), 1.6, O.YI.RUZGAR, 0.7, _yatay(ileri), 0.9)
	if O.kamera_uzak(pos) > 35.0:
		return
	var gc: Color = FutonLib.ground_col(pos)
	var z := O.zerre(6, 0.6, Vector3.UP * 0.6 + _yatay(ileri) * 0.5, 45.0, 2.0, 5.0, [gc.to_html(false), gc.darkened(0.3).to_html(false)])
	O.sahne().add_child(z)
	z.global_position = Vector3(pos.x, yer + 0.1, pos.z)
	z.get_tree().create_timer(1.0).timeout.connect(z.queue_free)


## İz: ayrı dünya kökü, mermi konumundan beslenir; en çok 4 m; mermi bitince son geçerli noktada 0.15 sn'de söner
static func _iz(v: Dictionary, pr: Node3D) -> void:
	if O.kamera_uzak(pr.global_position) > 45.0:
		return
	var iz := O.mi(v, "iz", O.akim("H"), {"bosluk": 0.3, "akis": 7.0})
	O.sahne().add_child(iz)
	iz.visible = false
	var w: WeakRef = weakref(pr)
	var bas := pr.global_position
	var dur := {"son": pr.global_position, "yon": -pr.global_basis.z, "bitti": -1.0}
	O.surec(iz, 3.2, func(x: float):
		var p = w.get_ref()
		if dur["bitti"] < 0.0:
			if p != null and is_instance_valid(p) and not p.dead:
				dur["son"] = p.global_position
				if p.vel.length() > 0.1:
					dur["yon"] = p.vel.normalized()
			else:
				dur["bitti"] = x
		var son: Vector3 = dur["son"]
		var yon: Vector3 = dur["yon"]
		var boy := minf(4.0, son.distance_to(bas))
		if boy < 0.1:
			return
		iz.visible = true
		iz.global_position = son
		iz.global_basis = Basis.looking_at(yon, Vector3.UP if absf(yon.y) < 0.98 else Vector3.RIGHT) * Basis.from_scale(Vector3(OLC, OLC, boy))
		if dur["bitti"] >= 0.0:
			var s := clampf((x - float(dur["bitti"])) / 0.15, 0.0, 1.0)
			iz.set_instance_shader_parameter("sonum", s)
			if s >= 1.0:
				iz.visible = false)


## Temas: yassı süpürme halkası 0.3 sn'de 5 m'ye açılır (yerde yatay, havada temas yönüne dik), yerde geniş rüzgâr izi ve dışa toz
static func _supur(v: Dictionary, at: Vector3, yerde: bool, ad: Vector3) -> void:
	var m := O.mi(v, "supurme", O.akim("H"), {"bosluk": 0.2, "akis": 6.0})
	O.sahne().add_child(m)
	m.global_position = at + Vector3.UP * (0.25 if yerde else 0.0)
	var B := Basis.IDENTITY
	if not yerde:
		B = Basis.looking_at(ad if ad.length() > 0.1 else Vector3.FORWARD, Vector3.UP) * Basis(Vector3.RIGHT, PI * 0.5)
	O.surec(m, 0.42, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 2.5)
		var s := 0.6 + 4.6 * u
		m.global_basis = B * Basis.from_scale(Vector3(s, 1.0, s))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.18) / 0.24, 0.0, 1.0)))
	var mc := MeshInstance3D.new()   # temas anındaki kısa basınç merceği (kırılma)
	mc.mesh = (v["m"] as Dictionary).get("on")
	mc.material_override = _mercek()
	mc.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	O.sahne().add_child(mc)
	mc.global_position = at + Vector3.UP * (0.6 if yerde else 0.0)
	O.surec(mc, 0.18, func(x: float):
		mc.scale = Vector3.ONE * (1.2 + 6.0 * x)
		mc.set_instance_shader_parameter("guc", 1.0 - x / 0.18))
	if yerde:
		O.YI.ekle(at, 5.5, O.YI.RUZGAR, 1.0, Vector3.ZERO, 1.2)
		var uzak := O.kamera_uzak(at)
		if uzak < 40.0:
			var gc: Color = FutonLib.ground_col(at)
			var z := O.zerre(22 if uzak < 18.0 else 8, 1.2, Vector3.UP * 0.3, 85.0, 6.0, 11.0, [gc.to_html(false), gc.darkened(0.3).to_html(false)])
			O.sahne().add_child(z)
			z.global_position = at + Vector3.UP * 0.2
			z.get_tree().create_timer(1.2).timeout.connect(z.queue_free)
	Sfx.play("boom", at, 1.1, 0.6)
	Sfx.play("wind", at, 0.7, 0.8)
