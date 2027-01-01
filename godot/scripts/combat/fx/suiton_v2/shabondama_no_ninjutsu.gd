extends RefCounted
## Shabondama no Ninjutsu v2 (Suiton rehberi kart 024, palet B + asit vurgusu): duruma göre içerik değiştiren ince film kabarcıkları.
## Oynanış eskisiyle birebir (suiton_g18.shabondama): meşguliyet 0.8, menzil 22, 12 kabarcık 0.06 sn arayla ağızdan; boy 0.35-0.7,
## hız 8-14, ömür 2.4, hasar 0.2, itme 3, zehir 2 sn; uçarken yalpalar (yan 0.18 / dikey 0.14 m).
## Görsel: plan/blender/suiton/v2/shabondama_no_ninjutsu.py → data/fx_shabondama_no_ninjutsu.bin. Ağızda zar boyunla uzayıp kopar;
## kabarcık ince film (kameraya bakan ortası kesik, yalnız dar açıdaki kenarda gökkuşağı), oynanıştaki tür asit (zehir): alt bölüm
## sarı-yeşil ağırlaşır. Değince zar halkası dışa yırtılır; yere yakınsa yüzeye küçük asit köpüğü yayılır.

const ID := "shabondama_no_ninjutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")

const ZAR_SH := """
shader_type spatial;
render_mode cull_back, specular_disabled;
uniform vec3 c0 : source_color = vec3(0.357, 0.682, 0.8);
uniform vec3 c1 : source_color = vec3(0.725, 0.957, 1.0);
uniform vec3 c2 : source_color = vec3(0.949, 0.78, 0.878);
uniform vec3 asit : source_color = vec3(0.773, 0.843, 0.478);
uniform vec3 asit_k : source_color = vec3(0.36, 0.42, 0.18);
instance uniform float sonum = 0.0;
instance uniform float agir = 1.0;     // 1 = asit: alt bölüm sarı-yeşil, dolu
instance uniform float evre = 0.0;
varying float vr;
varying vec3 vn;
void vertex() {
	vr = COLOR.r;
	float t = TIME * 3.0 + evre;
	VERTEX += NORMAL * (sin(t + VERTEX.y * 9.0) * 0.012 + sin(t * 1.7 + VERTEX.x * 7.0) * 0.008);
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float yuz = dot(NORMAL, VIEW);
	float alt = hd_sm(0.36, 0.26, vr) * agir;
	{ hd_k *= ((yuz > 0.5) ? hd_ken((alt) - (0.5)) : 1.0); }
	{ hd_k *= (hd_ken((1.0 - sonum) - (vr))); }
	float kenar = 1.0 - yuz;
	float w = max(fwidth(kenar), 1e-3);
	float dar = smoothstep(0.88 - w, 0.88 + w, kenar);
	// üstte uzun soğuk yay, altta kısa sıcak yansıma (görünüş uzayında)
	float ust = ke_ad(0.55, NORMAL.y) * ke_ad(0.25, NORMAL.x + 0.6);
	float sic = ke_ad(NORMAL.y, -0.6) * ke_ad(abs(NORMAL.x), 0.25);
	vec3 col = mix(c1, vec3(1.0), ust * 0.6);
	col = mix(col, c2, max(dar, sic));
	col = mix(col, mix(asit, asit_k, ke_ad(yuz, 0.35)), alt);
	ALBEDO = col;
	ROUGHNESS = 0.4;
	if (hd_k < 0.5) { discard; }
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	float b = mix(0.55, 1.0, smoothstep(-0.1 - w, -0.1 + w, nl));
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b * 0.9;
}
"""
static var _zar: ShaderMaterial = null


static func _zar_mat() -> ShaderMaterial:
	if _zar == null:
		var sh := Shader.new()
		sh.code = Game.sh(ZAR_SH)
		_zar = ShaderMaterial.new()
		_zar.shader = sh
	return _zar


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	for k in 12:
		pj.after(k * 0.06, func():
			if not pj.live(c):
				return
			var sz = randf_range(0.35, 0.7)
			var holder = Node3D.new()
			var bub := O.mi(v, "kabarcik", _zar_mat(), {"agir": 1.0})
			holder.add_child(bub)
			var from = pj._mouth_pos(c) + Vector3(randf_range(-0.3, 0.3), randf_range(-0.2, 0.3), 0)
			var pr = pj.shot(c, from, (pj.aim_at(c, tt, from) + Vector3(randf_range(-0.25, 0.25), randf_range(-0.05, 0.2), randf_range(-0.25, 0.25))).normalized(), randf_range(8.0, 14.0), holder,
				pj.inf(c, ID, 0.2, {"knock": 3.0, "kind": "light", "element": "suiton", "poison": 2.0}), null, false, 2.4, func(p, _h):
				_pat(pj, v, p, sz * 0.5)
				Sfx.play("water", p, 1.8, 0.4))
			var s0: float = sz * 0.8
			bub.scale = Vector3.ONE * 0.15 * s0
			var ph = randf() * TAU
			var age = {"t": 0.0}
			if pr:
				var bub_kutu := [bub]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
				pr.on_tick = func(_p: Projectile, dt: float) -> void:
					var bub_can = VFX.canli(bub_kutu)
					age["t"] += dt
					if is_instance_valid(bub_can):
						bub_can.position = Vector3(sin(age["t"] * 3.1 + ph) * 0.18, sin(age["t"] * 4.3 + ph * 2.0) * 0.14, 0.0)
						# şişme (0.22 sn, hafif taşma) + ince film yalpası
						var a: float = clampf(age["t"] / 0.22, 0.0, 1.0)
						var b := 1.0 + 2.2 * pow(a - 1.0, 3.0) + 1.2 * pow(a - 1.0, 2.0)
						var y := 1.0 + 0.06 * sin(age["t"] * 7.0 + ph)
						bub_can.scale = Vector3(1.0 / sqrt(y), y, 1.0 / sqrt(y)) * s0 * lerpf(0.15, 1.0, b))
	_dogus(pj, v, c)
	Sfx.play("water", c.global_position, 1.6)


## Ağızda zar: boyun uzar, kese şişer, 0.24 sn'de boyun kopup söner (kabarcıklar akarken üç kez yenilenir)
static func _dogus(pj, v: Dictionary, c: Node3D) -> void:
	var cw = weakref(c)
	for k in 3:
		pj.after(k * 0.24, func():
			var x = cw.get_ref()
			if x == null or not pj.live(x):
				return
			var d := O.mi(v, "dogus", _zar_mat(), {"agir": 0.0})
			O.sahne().add_child(d)
			O.surec(d, 0.24, func(tt: float):
				var y = cw.get_ref()
				if y == null or not is_instance_valid(y):
					d.visible = false
					return
				var u := tt / 0.24
				d.global_position = pj._mouth_pos(y) + (y as Node3D).face_dir() * (0.05 + 0.25 * u)
				d.global_basis = Basis.looking_at((y as Node3D).face_dir(), Vector3.UP)
				d.scale = Vector3(0.3 + 0.35 * u, 0.3 + 0.35 * u, 0.4 + 0.5 * u) * 0.8
				d.set_instance_shader_parameter("sonum", clampf((u - 0.75) / 0.25, 0.0, 1.0))))


## Patlama: zar halkası dışa yırtılır (0.2 sn); yere yakınsa asit köpüğü yüzeye yayılır, fıslayarak söner
static func _pat(pj, v: Dictionary, p: Vector3, s: float) -> void:
	var uzak := O.kamera_uzak(p)
	var r := O.mi(v, "pat", _zar_mat(), {"agir": 0.0})
	O.sahne().add_child(r)
	r.global_position = p
	r.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	O.surec(r, 0.22, func(x: float):
		var u := x / 0.22
		r.scale = Vector3.ONE * s * 2.0 * (0.6 + 1.1 * (1.0 - pow(1.0 - u, 2.0)))
		r.set_instance_shader_parameter("sonum", clampf((u - 0.35) / 0.65, 0.0, 1.0)))
	if uzak < 30.0:
		var d := O.damla(6, 0.1 * s, Vector3.UP, 120.0, 0.6, 2.0, ["C5D77A", "B9F4FF"], true)
		O.sahne().add_child(d)
		d.global_position = p
		d.get_tree().create_timer(0.9).timeout.connect(d.queue_free)
	var g = pj.gp(p)
	if p.y - g.y < 1.4 and uzak < 50.0:
		var a := O.mi(v, "asit", O.su(["24586A", "A7B84F", "C5D77A"], 0.6), {"akis": 0.3, "dalga": 0.015, "kopuk": 1.0})
		O.sahne().add_child(a)
		a.global_position = g + Vector3.UP * 0.02
		a.rotation.y = randf() * TAU
		var bs := s * 2.2
		O.surec(a, 2.6, func(x: float):
			var e := 1.0 - pow(1.0 - clampf(x / 0.35, 0.0, 1.0), 2.0)
			a.scale = Vector3(bs * (0.3 + 0.7 * e), bs * (1.0 + 0.15 * sin(x * 9.0)), bs * (0.3 + 0.7 * e))
			a.set_instance_shader_parameter("sonum", clampf((x - 1.6) / 1.0, 0.0, 1.0)))
		var tx = (v.get("t", {}) as Dictionary).get("islak")
		if tx:
			var dc := Decal.new()
			dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
			dc.texture_albedo = tx
			dc.size = Vector3(bs * 1.6, 1.5, bs * 1.6)
			dc.cull_mask = 0xFFFFF
			O.sahne().add_child(dc)
			dc.global_position = g + Vector3.UP * 0.3
			dc.rotation.y = randf() * TAU
			var tw := dc.create_tween()
			tw.tween_interval(3.0)
			tw.tween_property(dc, "modulate:a", 0.0, 1.5)
			tw.tween_callback(dc.queue_free)
