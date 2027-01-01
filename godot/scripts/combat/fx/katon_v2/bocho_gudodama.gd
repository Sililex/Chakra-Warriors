extends RefCounted
## Bōchō Gudōdama v2 (Katon rehberi kart 37, palet O): ufku yavaşça örten tek kusursuz koyu küre.
## Oynanış eskisiyle birebir (KatonFXF.bocho_gudodama): meşguliyet 1.4, hedef 30 m, top 0.4 sn'de hedefe süzülür,
## 0.32 sn'de 5.5'e, 0.28 sn'de 7.5'e şişer (vuruş yarıçapı 7.5), sonra isabet: yarıçap 7.5, çarpan 3.0, savurma 20, ağır, donma 0.12;
## sarsıntı 1.4; 0.6 sn bekler, 0.4 sn'de büzülür.
## Görsel: plan/blender/katon/v2/bocho_gudodama.py → data/fx_bocho_gudodama.bin. Küre opak ve dikişsiz; ince açık kenar çap büyüdükçe
## DÜNYADA sabit kalınlıkta kalır (gölgelendirici yarıçapı bilir). Hazırlıkta iki el arasında küçük siyah nokta. Yakındaki toz pulları
## kürenin kenarına çekilip arkasında kaybolur. Etkin sınır geçerken yerde çok kısa soluk bir halka belirip içeri kapanır. Silinmiş zemin izi.

const ID := "bocho_gudodama"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const PAL := [Color("07070A"), Color("242432"), Color("C8C9DB")]

const KURE_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
uniform vec3 c_koyu : source_color;
uniform vec3 c_orta : source_color;
uniform vec3 c_acik : source_color;
instance uniform float yari = 1.0;     // dünyadaki yarıçap (m): kenar kalınlığı bundan bağımsız
instance uniform float kalin = 0.10;   // açık kenarın dünyadaki kalınlığı (m)
instance uniform float dalga = 0.0;    // şişerken sıvı gibi kıpırtı (birim yarıçapa göre)
void vertex() {
	float t = TIME * 6.0;
	VERTEX += NORMAL * dalga * (sin(VERTEX.y * 5.0 + t) * 0.6 + sin(VERTEX.x * 4.0 - t * 1.3) * 0.4);
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	// görünen yarıçap oranı s = sin(bakış açısı): kenara uzaklık = yari * (1 - s); kalınlık dünyada sabit
	float f = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	float s = sqrt(1.0 - f * f);
	float w = kalin / max(yari, 0.01);
	vec3 col = c_koyu;
	col = mix(col, c_orta, hd_ken((s) - (1.0 - w * 3.0)));
	col = mix(col, c_acik, hd_ken((s) - (1.0 - w)));
	ALBEDO = col;
}
"""

const DUZ_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 renk : source_color;
instance uniform float sonum = 0.0;
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	// soluk görünüm saydamlıkla değil seyrek kesmeyle (alfa kesme)
	float d = fract(sin(dot(floor(FRAGCOORD.xy * 0.5), vec2(12.9898, 78.233))) * 43758.5453);
	{ float _d = d - (sonum); float _w = max(fwidth(_d), 1e-4); { hd_k *= (clamp(1.0 - (-_w), 0.0, 1.0)); } ALPHA = clamp(_d / _w * 0.5 + 0.5, 0.0, 1.0);  }
	ALBEDO = renk;

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""

static var _m := {}


static func _kure_mat() -> ShaderMaterial:
	if not _m.has("kure"):
		var sh := Shader.new()
		sh.code = Game.sh(KURE_SH)
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("c_koyu", PAL[0])
		m.set_shader_parameter("c_orta", PAL[1])
		m.set_shader_parameter("c_acik", PAL[2])
		_m["kure"] = m
	return _m["kure"]


static func _duz(col: Color) -> ShaderMaterial:
	var k := "d" + col.to_html()
	if not _m.has(k):
		if not _m.has("_dsh"):
			var sh := Shader.new()
			sh.code = Game.sh(DUZ_SH)
			_m["_dsh"] = sh
		var m := ShaderMaterial.new()
		m.shader = _m["_dsh"]
		m.set_shader_parameter("renk", col)
		_m[k] = m
	return _m[k]


static func _kure(v: Dictionary, r: float) -> MeshInstance3D:
	var k := O.mi(v, "kure", _kure_mat())
	k.scale = Vector3.ONE * r
	k.set_instance_shader_parameter("yari", r)
	return k


static func _boyut(k: MeshInstance3D, r: float) -> void:
	if is_instance_valid(k):
		k.scale = Vector3.ONE * maxf(r, 0.001)
		k.set_instance_shader_parameter("yari", maxf(r, 0.001))
		k.set_instance_shader_parameter("kalin", clampf(r * 0.22, 0.012, 0.10))   # küçük noktada kenar orantılı, büyüyünce sabit


## Hazırlık: eller ayrılırken iki elin arasında küçük siyah nokta belirir (salınıma dek)
static func form(pj, c: Node3D, rt: float) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var bas := maxf(0.0, rt - 0.45)
	pj.after(bas, func():
		var c_l0: Node3D = __cw.get_ref()
		if not pj.live(c_l0):
			return
		var k := _kure(v, 0.01)
		O.sahne().add_child(k)
		Sfx.play("chakra", c_l0.global_position, 0.45, 0.5)
		var sure := maxf(0.05, rt - bas)
		O.surec(k, sure, func(x: float):
			var c_l1: Node3D = __cw.get_ref()
			if not pj.live(c_l1):
				k.visible = false
				return
			var u := clampf(x / sure, 0.0, 1.0)
			k.global_position = (pj.hand_pos(c_l1, true) + pj.hand_pos(c_l1, false)) * 0.5
			_boyut(k, 0.02 + 0.06 * u * u)))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.4)
	var tt = pj.tg(c, t, 30.0)
	var at: Vector3 = (tt.global_position + Vector3.UP if tt else c.global_position + pj.fwd(c, t) * 14.0 + Vector3.UP)
	var uzak := O.kamera_uzak(at)
	var ball := _kure(v, 0.4)   # eski top: birim yarıçaplı Arayış Topu × 0.4 (ölçek = yarıçap; 7.5 = vuruş yarıçapı)
	O.sahne().add_child(ball)
	ball.global_position = pj.hand_pos(c, true)
	# zaman çizelgesi eskisiyle aynı: 0-0.4 süzülme, 0.4-0.72 şişme 5.5, 0.72-1.0 şişme 7.5, vuruş, 0.6 bekle, 0.4 büzül
	var bas: Vector3 = ball.global_position
	var st := {"vur": false}
	Sfx.play("wind", at, 0.35, 0.5)
	O.surec(ball, 2.0, func(x: float):
		var c_l0: Node3D = __cw.get_ref()
		var r := 0.4
		if x < 0.4:
			var u := 0.5 - 0.5 * cos(PI * x / 0.4)
			ball.global_position = bas.lerp(at, u)
		else:
			ball.global_position = at
		if x >= 0.4 and x < 0.72:
			var u := (x - 0.4) / 0.32
			var e := 1.0 - pow(2.0, -10.0 * u)
			r = lerpf(0.4, 5.5, e)
			ball.set_instance_shader_parameter("dalga", 0.025 * sin(u * PI))
		elif x >= 0.72 and x < 1.0:
			var u := (x - 0.72) / 0.28
			r = lerpf(5.5, 7.5, u)
			ball.set_instance_shader_parameter("dalga", 0.012 * sin(u * PI))
		elif x >= 1.0 and x < 1.6:
			r = 7.5
			ball.set_instance_shader_parameter("dalga", 0.0)
		elif x >= 1.6:
			var u := clampf((x - 1.6) / 0.4, 0.0, 1.0)
			var e := u * u * (2.70158 * u - 1.70158)   # geri çekilip içe kapanma (BACK, EASE_IN)
			r = lerpf(7.5, 0.05, e)
		_boyut(ball, r)
		if x >= 1.0 and not st["vur"]:
			st["vur"] = true
			_vurus(pj, c_l0, v, at, uzak))
	# toz pulları: şişme boyunca yerden kalkıp kürenin kenarına çekilir, kenarın arkasında kaybolur
	if uzak < 60.0:
		pj.after(0.4, func():
			_pullar(v, at, 22 if uzak < 25.0 else 10))
	Sfx.play("boom", at, 0.4)


## Vuruş anı (eski isabet satırları birebir) + sınırda soluk halka içeri kapanır + silinmiş zemin izi
static func _vurus(pj, c: Node3D, v: Dictionary, at: Vector3, uzak: float) -> void:
	pj.hit(c, at, 7.5, pj.inf(c, ID, 3.0, {"knock": 20.0, "kind": "heavy", "hitstop": 0.12}))
	pj.shake(1.4)
	Sfx.play("boom", at, 0.3, 0.7)
	var yer := Game.terrain_height(at.x, at.z)
	var yerde := at.y - yer < 7.5
	if yerde:
		var h := O.mi(v, "halka", _duz(PAL[2]))
		O.sahne().add_child(h)
		var hr := sqrt(maxf(0.0, 7.5 * 7.5 - pow(at.y - yer, 2.0)))   # kürenin zemini kestiği daire
		h.global_position = Vector3(at.x, yer + 0.06, at.z)
		h.scale = Vector3.ONE * hr
		O.surec(h, 0.22, func(x: float):
			var u := x / 0.22
			h.scale = Vector3(hr * (1.0 - 0.9 * u * u), 1.0, hr * (1.0 - 0.9 * u * u))
			h.set_instance_shader_parameter("sonum", 0.35 + 0.65 * u))
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("iz")
		dc.size = Vector3(hr * 2.35, 3.0, hr * 2.35)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = Vector3(at.x, yer + 0.5, at.z)
		var tw := dc.create_tween()
		tw.tween_interval(9.0)
		tw.tween_property(dc, "modulate:a", 0.0, 2.5)
		tw.tween_callback(dc.queue_free)


## Silinen toz: köşeli pullar yerden kalkıp küre merkezine doğru çekilir (opak küre kenarı onları örter)
static func _pullar(v: Dictionary, at: Vector3, adet: int) -> void:
	var yer := Game.terrain_height(at.x, at.z)
	for i in adet:
		var p := O.mi(v, "pul", _duz(PAL[1] if i % 3 else PAL[2]))
		O.sahne().add_child(p)
		var a := randf() * TAU
		var r0 := randf_range(6.0, 9.5)
		var p0 := Vector3(at.x + cos(a) * r0, yer + randf_range(0.05, 0.6), at.z + sin(a) * r0)
		var don := Vector3(randf() * TAU, randf() * TAU, 0)
		var hiz := randf_range(3.0, 7.0)
		p.global_position = p0
		p.rotation = don
		p.scale = Vector3.ONE * randf_range(1.5, 3.0)
		var gecik := randf_range(0.0, 0.3)
		O.surec(p, 0.9, func(x: float):
			var u := clampf((x - gecik) / (0.9 - gecik), 0.0, 1.0)
			p.global_position = p0.lerp(at, u * u * 0.85) + Vector3.UP * sin(u * PI) * 0.8
			p.rotation = don + Vector3(x * hiz, x * hiz * 0.7, 0))
