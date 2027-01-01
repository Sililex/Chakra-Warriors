extends RefCounted
## 097 Senpō: Ranton Kōga v2 (Raiton rehberi, palet V): ellerden çıkan mor ışık hüzmeleri bükülerek hedefe saplanır.
## Oynanış eskisiyle birebir (lightning_fx.senpo_ranton_koga): hedef 30 m, meşguliyet 1.0; k = 0..3 için 0.25 + k*0.1 sn'de sırayla
## sağ / sol elden hedefin göğsüne (hedefsiz 26 m) yan sapmalı (±3 m, yukarı 0-2 m) yay; o anda hedef noktada küre 1.6 m: hasar 0.45,
## knock 4; ses lightning.
## Görsel: plan/blender/raiton/v2/senpo_ranton_koga.py → data/fx_senpo_ranton_koga.bin. Hüzme pürüzsüz lazer eğrisi: bükülmeyi bu
## dosyadaki gölgelendirici yapar (eski hesaptaki aynı yan sapma, sin(πq)); iki uç ayrı izlenir (kök ele bağlı, uç hedefte), ışık lifleri
## viraj boyunca akar; uçta küçük yıldızlar yanıp söner, kıvrım uçlardan kısalır. Avuçlarda hazırlıkta beyaz-mor yıldız odak.

const ID := "senpo_ranton_koga"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")

const LAZER_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.282, 0.129, 0.518);
uniform vec3 c1 : source_color = vec3(0.675, 0.38, 1.0);
uniform vec3 c2 : source_color = vec3(0.961, 0.875, 1.0);
instance uniform float yuru = 2.0;     // kökten uca açılış (R)
instance uniform float kuyruk = 0.0;   // kökten uca kısalma (R < kuyruk kesilir)
instance uniform float uc_kisal = 0.0; // uçtan geri kısalma (R > 1 - uc_kisal kesilir)
instance uniform vec3 bukum = vec3(0.0);   // en büyük yan sapma (model uzayında), sin(pi R) ile
instance uniform float evre = 0.0;
varying vec4 vc;
void vertex() {
	vc = COLOR;
	VERTEX += bukum * sin(3.14159265 * vc.r);
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float d = min(min(yuru - vc.r, vc.r - kuyruk), (1.0 - uc_kisal) - vc.r);
	// ince lifler viraj boyunca akar: kesik parçalar kökten uca kayar
	float ak = fract(vc.r * 7.0 - TIME * 4.5 + vc.b);
	d = min(d, vc.g > 0.5 ? 1.0 : (0.55 - ak) * 0.1);
	float aw = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((d) - (-aw))); }
	ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
	
	float m = 1.0 - abs(UV.y * 2.0 - 1.0);
	float w = clamp(fwidth(m) * 0.75, 1e-4, 0.1);
	float cek = smoothstep(0.5 - w, 0.5 + w, m);
	float ana = smoothstep(0.2 - w, 0.2 + w, m);
	ALBEDO = mix(mix(c0, c1, ana), c2 * 1.7, cek);

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""
static var _lm: ShaderMaterial = null


static func _lazer() -> ShaderMaterial:
	if _lm == null:
		var sh := Shader.new()
		sh.code = Game.sh(LAZER_SH)
		_lm = ShaderMaterial.new()
		_lm.shader = sh
	return _lm


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 30.0)
	pj.busy(c, 1.0)
	if not v.is_empty():
		_odak(pj, c, v, true)
		_odak(pj, c, v, false)
	var cw: WeakRef = weakref(c)
	var tw: WeakRef = weakref(tt) if tt else weakref(null)
	var fw: Vector3 = pj.fwd(c, t)
	for k in 4:
		pj.after(0.25 + k * 0.1, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var a: Vector3 = pj.hand_pos(cc, k % 2 == 0)
			var hd = tw.get_ref()
			var b: Vector3 = (hd.global_position + Vector3.UP) if hd != null and is_instance_valid(hd) else cc.global_position + fw * 26.0 + Vector3.UP
			var side: Vector3 = (b - a).cross(Vector3.UP).normalized() * randf_range(-3.0, 3.0) + Vector3.UP * randf_range(0.0, 2.0)
			if not v.is_empty():
				_huzme(pj, cc, v, a, b, side, k % 2 == 0)
			pj.hit(cc, b, 1.6, pj.inf(cc, ID, 0.45, {"knock": 4.0, "kind": "heavy", "element": "raiton"})))
	Sfx.play("lightning", c.global_position, 1.3)


## Avuç odağı: mühürden sonra 0.65 sn elde, ışınlar dönerek büyür (iki avuç farklı açıda), çıkışta söner
static func _odak(pj, c: Node3D, v: Dictionary, sag: bool) -> void:
	var ba = pj.bone_attach(c, "RightHand" if sag else "LeftHand")
	if ba == null:
		return
	var o := O.mi(v, "odak", O.simsek("V", 1.8), {"titre": 0.0, "sik": 6.0})
	ba.add_child(o)
	o.rotation = Vector3(0.4 if sag else -0.5, 0.0, 0.7 if sag else -0.3)
	var l: OmniLight3D = O.isik(o, 1.2, 3.0, Color(0.7, 0.45, 1.0)) if sag else null
	O.surec(o, 0.65, func(x: float):
		var u := clampf(x / 0.25, 0.0, 1.0)
		o.scale = Vector3.ONE * (0.2 + 0.55 * u) * (1.0 + 0.12 * sin(x * 40.0))
		o.rotate_object_local(Vector3.FORWARD, 0.05)
		o.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.15, 0.0, 1.0))
		if l:
			l.light_energy = 1.2 * u)
	pj.free_after(0.7, ba)


## Bir hüzme: kök a (çıkan el), uç b (hedef). 0.07 sn'de kökten uca uzar, kök her karede eli izler; 0.12 sn'de uçta yıldızlar;
## 0.18 sn'den sonra kıvrım iki uçtan kısalarak 0.3 sn'de biter.
static func _huzme(pj, c: Node3D, v: Dictionary, a: Vector3, b: Vector3, side: Vector3, sag: bool) -> void:
	var h := O.mi(v, "huzme", _lazer(), {"yuru": 0.0})
	O.sahne().add_child(h)
	var cw: WeakRef = weakref(c)
	var kok := [a]
	var kur := func():
		var L := maxf(0.5, kok[0].distance_to(b))
		var ek: Vector3 = (b - kok[0]) / L
		var bs := Basis.looking_at(ek, Vector3.UP if absf(ek.y) < 0.95 else Vector3.RIGHT)
		var yerel: Vector3 = bs.inverse() * side
		yerel.z /= L
		h.global_transform = Transform3D(bs * Basis.from_scale(Vector3(1, 1, L)), kok[0])
		h.set_instance_shader_parameter("bukum", yerel)
	kur.call()
	var l := O.isik(h, 2.5, 6.0, Color(0.7, 0.45, 1.0))
	O.surec(h, 0.5, func(x: float):
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc) and x < 0.2:
			kok[0] = pj.hand_pos(cc, sag)
		kur.call()
		h.set_instance_shader_parameter("yuru", clampf(x / 0.07, 0.0, 1.0) * 1.02)
		var k := clampf((x - 0.18) / 0.3, 0.0, 1.0)
		h.set_instance_shader_parameter("kuyruk", k * 0.55)
		h.set_instance_shader_parameter("uc_kisal", k * 0.47)
		if l:
			l.position = Vector3(0, 0, -0.1)
			l.light_energy = 2.5 * (1.0 - k))
	pj.after(0.12, func(): _yildiz(v, b))


static func _yildiz(v: Dictionary, b: Vector3) -> void:
	var s := O.mi(v, "yildiz", O.simsek("V", 1.9), {"titre": 0.0, "sik": 8.0})
	O.sahne().add_child(s)
	s.global_position = b
	var cam := (Engine.get_main_loop() as SceneTree).root.get_viewport().get_camera_3d()
	if cam:
		var yon := cam.global_position - b
		if yon.length() > 0.1:
			s.global_basis = Basis.looking_at(-yon.normalized(), Vector3.UP if absf(yon.normalized().y) < 0.95 else Vector3.RIGHT)
	O.surec(s, 0.35, func(x: float):
		var p := absf(sin(x * 28.0))
		s.scale = Vector3.ONE * (1.2 + 0.8 * p) * (1.0 - x)
		s.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.23, 0.0, 1.0)))
	Sfx.play("zap", b, 1.6, 0.4)
