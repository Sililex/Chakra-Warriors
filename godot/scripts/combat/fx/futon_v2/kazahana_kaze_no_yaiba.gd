extends RefCounted
## Fūton: Kaze no Yaiba v2 (Fūton rehberi kart 042, palet B): elde görünmez rüzgâr kılıcı, tek savuruşta 7 m'lik 200° biçme.
## Oynanış eskisiyle birebir (futon_g9.kazahana_kaze_no_yaiba): meşguliyet 0.8, kılıç sağ el kemiğinde 0.8 sn, 0.3 sn'de biçme:
## hit_zone(ileri, 7 m, ±100°, 2.5 m yükseklik), hasar 1.6 (savurma 14, ağır, kanama 2.0).
## Görsel: plan/blender/futon/v2/kazahana_kaze_no_yaiba.py → data/fx_kazahana_kaze_no_yaiba.bin.
## Kılıç görünmez: yalnız arkasını kırar (bu dosyadaki kırılma gölgelendiricisi, renk eklemez) + kenarlarında incecik akan çizgi.
## Biçme: soldan sağa 0.1 sn'de (6 kare) açılan dev kavis; yalnız ön pencere kırılır, dış dudakta tek ince keskin çizgi ve taşınan toz.
## Yalnız GERÇEK isabet alan hedefte uzun yarık bir an açılıp kapanır.

const ID := "kazahana_kaze_no_yaiba"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")

const KIRIK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
uniform sampler2D ekran : hint_screen_texture, filter_linear_mipmap;
instance uniform float yuru = 2.0;     // açılan ön (R ile)
instance uniform float pencere = 9.0;  // önün gerisinde görünen R aralığı (kesik hızlı söner)
instance uniform float sonum = 0.0;
instance uniform float guc = 1.0;
varying vec4 vc;
void vertex() { vc = COLOR; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float m = 1.0 - abs(UV.y * 2.0 - 1.0);
	float on = yuru - vc.r;
	float ic = min(on, pencere - on);
	{ hd_k *= (hd_ken((ic) - (0.0))); hd_k *= (hd_ken((m) - (0.04 + sonum))); }
	// görünmez bıçak: arka plan kesit boyunca kayar; kenara ve pencere sınırına doğru sıfıra iner (iz yok, renk yok)
	float k = clamp(ic * 6.0, 0.0, 1.0) * smoothstep(0.0, 0.55, m) * (1.0 - sonum) * guc;
	vec2 o = (NORMAL.xy * 0.04 + vec2(sin(UV.x * 38.0 - TIME * 22.0), cos(UV.x * 31.0 + TIME * 17.0)) * 0.006) * k;
	ALBEDO = textureLod(ekran, SCREEN_UV + o, 0.0).rgb;
	ALPHA = 1.0;
	if (hd_k < 0.01) { discard; }
	ALPHA *= hd_k;
}
"""
static var _km: ShaderMaterial


static func _kirik() -> ShaderMaterial:
	if _km == null:
		var sh := Shader.new()
		sh.code = Game.sh(KIRIK_SH)
		_km = ShaderMaterial.new()
		_km.shader = sh
	return _km


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		if not v.is_empty():
			_kilic(v, ba)
		pj.free_after(0.8, ba)
	var h := {"c": c}   # gecikmeli çağrı düğümü doğrudan tutmaz (silinirse hata yağmuru)
	pj.after(0.3, func(): _savur(pj, v, h))
	Sfx.play("wind", c.global_position, 1.0)


static func _savur(pj, v: Dictionary, h: Dictionary) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null or not pj.live(c):
		return
	var d = c.face_dir()
	pj.anim(c, "slash_b", 1.6)
	var hits: Array = Combat.hit_zone(c, c.global_position, d, 7.0, 100.0, 2.5, pj.inf(c, ID, 1.6, {"knock": 14.0, "kind": "heavy", "bleed": 2.0, "element": "fuuton"}))
	if not v.is_empty():
		_bicme(pj, v, c, _yatay(d))
		for e in hits:
			if is_instance_valid(e):
				_kesit(v, c, e)
	Sfx.play("whoosh", c.global_position, 0.75, 0.8)


## Elde kılıç: kemiğe bağlı (bıçak kemik +Y boyunca); 0.12 sn'de kabzadan uca uzar, yalnız kırılma + kenar çizgileri
static func _kilic(v: Dictionary, ba: Node3D) -> void:
	var k := Node3D.new()
	k.rotation_degrees = Vector3(90, 0, 0)
	ba.add_child(k)
	var b := O.mi(v, "kilic", _kirik(), {"guc": 1.0})
	var kn := O.mi(v, "kilic_kenar", O.akim("B"), {"bosluk": 0.55, "akis": 5.0})
	k.add_child(b)
	k.add_child(kn)
	k.scale = Vector3(1, 1, 0.1)
	var z := Node.new()
	k.add_child(z)
	var kh := {"k": k}
	O.surec(z, 0.12, func(x: float):
		if is_instance_valid(kh["k"]):
			var u := x / 0.12
			kh["k"].scale = Vector3(1, 1, 0.1 + 0.9 * u * (2.0 - u)))


## Dev kavis: dünyada, karakterin 1.1 m üstünde; ön 0.1 sn'de soldan sağa geçer, kırılma penceresi önü izler, dudak 0.35 sn'de söner
static func _bicme(pj, v: Dictionary, c: Node3D, d: Vector3) -> void:
	var o: Vector3 = c.global_position + Vector3.UP * 1.1
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = o
	kok.global_basis = Basis.looking_at(d, Vector3.UP)
	var uzak := O.kamera_uzak(o)
	var bant := O.mi(v, "yay_bant", _kirik(), {"yuru": 0.0, "pencere": 0.32})
	var dudak := O.mi(v, "yay_dudak", O.akim("B"), {"yuru": 0.0, "bosluk": 0.0, "akis": 3.0})
	kok.add_child(bant)
	kok.add_child(dudak)
	O.surec(kok, 0.42, func(x: float):
		var on := 1.05 * clampf(x / 0.1, 0.0, 1.0) + 0.5 * clampf((x - 0.1) / 0.2, 0.0, 1.0)
		bant.set_instance_shader_parameter("yuru", on)
		dudak.set_instance_shader_parameter("yuru", minf(on, 1.05))
		dudak.set_instance_shader_parameter("sonum", clampf((x - 0.14) / 0.24, 0.0, 1.0))
		bant.set_instance_shader_parameter("sonum", clampf((x - 0.18) / 0.22, 0.0, 0.96)))
	# dış dudağın taşıdığı toz: ön geçerken beş noktada teğet yönde savrulur (zemin rengi), yerde rüzgâr izi
	var B := kok.global_basis
	for i in 5:
		var u := (i + 0.5) / 5.0
		var a := deg_to_rad(-100.0 + 200.0 * u)
		var yerel := Vector3(sin(a) * 7.0, 0.0, -cos(a) * 7.0)
		var tg := B * Vector3(cos(a), 0.0, sin(a))
		var p: Vector3 = o + B * yerel
		var g: Vector3 = pj.gp(p)
		pj.after(0.1 * u, func():
			O.YI.ekle(g, 1.6, O.YI.RUZGAR, 0.6, tg, 0.8)
			if uzak > 45.0:
				return
			var gc: Color = FutonLib.ground_col(g)
			var z := O.zerre(10 if uzak < 20.0 else 4, 0.5, tg + Vector3.UP * 0.25, 22.0, 4.0, 9.0, [gc.to_html(false), gc.darkened(0.35).to_html(false)])
			O.sahne().add_child(z)
			z.global_position = Vector3(p.x, maxf(g.y + 0.2, p.y - 0.6), p.z)
			z.get_tree().create_timer(1.3).timeout.connect(z.queue_free))


## Gerçek isabet: hedefin göğüs hattında uzun yarık 0.05 sn'de açılır, 0.08 sn kalır, 0.1 sn'de kapanır
static func _kesit(v: Dictionary, c: Node3D, e: Node3D) -> void:
	var boy := float(e.get("height")) if e.get("height") != null else 1.8
	var p: Vector3 = e.global_position + Vector3.UP * boy * 0.55
	var yon := _yatay(p - c.global_position)
	var k := O.mi(v, "kesit", O.akim("B"), {"bosluk": 0.0, "akis": 0.0})
	O.sahne().add_child(k)
	k.global_position = p
	var B := Basis.looking_at(yon, Vector3.UP) * Basis(Vector3.BACK, randf_range(-0.12, 0.12))
	k.global_basis = B * Basis.from_scale(Vector3(1, 0.05, 1))
	O.surec(k, 0.24, func(x: float):
		var ac := clampf(x / 0.05, 0.0, 1.0) * (1.0 - clampf((x - 0.13) / 0.1, 0.0, 1.0))
		k.global_basis = B * Basis.from_scale(Vector3(1.0 + 0.15 * x, maxf(0.02, ac), 1)))
