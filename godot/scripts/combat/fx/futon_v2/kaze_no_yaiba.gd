extends RefCounted
## Kaze no Yaiba v2 (Fūton rehberi kart 006, palet B): parmak ucundan geçen görünmez keski.
## Oynanış eskisiyle birebir (futon_fx_c.kaze_no_yaiba): meşguliyet 0.6, hedef 16 m, hedefe dön; 0.2 sn sonra sağ elden hedefe (yoksa 14 m)
## bıçak; hedef varsa hedefin 1 m üstünde 1.6 m vuruş (çarpan 1.6, savurma 4, ağır, kanama 5) + isabet olursa sarsıntı (eski _melee_hit).
## Görsel: plan/blender/futon/v2/kaze_no_yaiba.py → data/fx_kaze_no_yaiba.bin. Parmak ucunda içe kıvrılan üç kıl çizgi; bıçak yalnız
## arkasındaki görüntüyü büken iki dik ince şerit (kendi kırılma gölgelendiricisi, renk eklemez) + 0.15 sn kenar kılları; yerde yol boyu
## kesilen toz şeridi (zeminin rengi). Temasta, yalnız gerçek isabette, ince çapraz iz açılıp hızla kapanır.

const ID := "kaze_no_yaiba"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f0110_yardim.gd")
const FL := preload("res://scripts/combat/fx/lib/futon_lib.gd")

const KIRIK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
uniform sampler2D ekran : hint_screen_texture, filter_linear_mipmap;
instance uniform float guc = 1.0;
instance uniform float yuru = 2.0;
varying float vr;
void vertex() { vr = UV.x; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	// yalnız kırılma: şeridin ortası güçlü, kenarı sıfır; boyunca akan ince dalga (renk eklemez)
	float m = 1.0 - abs(UV.y * 2.0 - 1.0);
	{ hd_k *= (hd_ken((m) - (0.04))); hd_k *= (hd_ken((yuru) - (vr))); }
	vec2 o = vec2(sin(UV.x * 60.0 - TIME * 40.0), cos(UV.x * 47.0 + TIME * 33.0)) * 0.006 * m * guc;
	ALBEDO = textureLod(ekran, SCREEN_UV + o, 0.0).rgb;
	if (hd_k < 0.5) { discard; }
}
"""
static var _km: ShaderMaterial


static func _kirik_mat() -> ShaderMaterial:
	if _km == null:
		var sh := Shader.new()
		sh.code = Game.sh(KIRIK_SH)
		_km = ShaderMaterial.new()
		_km.shader = sh
	return _km


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 16.0)
	var d = pj._face(c, tt)
	var v := O.yukle(ID)
	if not v.is_empty():
		_parmak(pj, c, v)
	var hc := Y.zayif(c)
	var htt := Y.zayif(tt)
	var var_hedef: bool = tt != null
	pj.after(0.2, func():
		var cc = Y.al(hc)
		if not pj.live(cc):
			return
		var t2 = Y.al(htt)
		var from = pj.hand_pos(cc, true)
		var end = (t2.global_position + Vector3.UP if t2 else from + d * 14.0)
		if not v.is_empty():
			_bicak(v, from, end)
		if var_hedef and t2:
			var hs: Array = pj.hit(cc, t2.global_position + Vector3.UP, 1.6, pj.inf(cc, "kaze_no_yaiba", 1.6, {"knock": 4.0, "kind": "heavy", "element": "fuuton", "bleed": 5.0}))
			if not hs.is_empty():
				var s = clampf(0.8 + 4.0 * 0.04, 0.8, 1.8)
				pj.shake(0.2 + 0.3 * s)
				if not v.is_empty():
					_kesik(v, t2.global_position + Vector3.UP, d)
		Sfx.play("wind", from, 2.0, 0.5))


## Parmak ucu: küçük basınç noktası, içe kıvrılan üç kıl çizgi (kemiğe bağlı, 0.45 sn)
static func _parmak(pj, c: Node3D, v: Dictionary) -> void:
	var ba = pj.bone_attach(c, "RightHand")
	if ba == null:
		return
	var k := Node3D.new()
	ba.add_child(k)
	k.position = Vector3(0.0, 0.12, 0.0)
	var m := O.mi(v, "parmak", O.akim("B"), {"bosluk": 0.2, "akis": -8.0, "yuru": 0.0})
	m.scale = Vector3.ONE * 0.6
	k.add_child(m)
	O.surec(k, 0.45, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.15, 0.0, 1.0) * 2.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.2, 0.0, 1.0))
		m.rotation.y = x * 9.0)
	pj.free_after(0.45, ba)


## Bıçak: parmaktan hedefe kırılma şeridi (0.04 sn'de uzar, 0.3 sn'de söner) + kenar kılları; yerde kesilen toz şeridi
static func _bicak(v: Dictionary, from: Vector3, end: Vector3) -> void:
	var dl := end - from
	var L := maxf(dl.length(), 0.5)
	var dir := dl / L
	var k := Node3D.new()
	Y.koy(k, from, dir)
	var kr := MeshInstance3D.new()
	kr.mesh = (v["m"] as Dictionary).get("kirik")
	kr.material_override = _kirik_mat()
	kr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	kr.scale = Vector3(1.0, 1.0, L)
	k.add_child(kr)
	var ke := O.mi(v, "kenar", O.akim("B"), {"bosluk": 0.35, "akis": 14.0, "yuru": 0.0})
	ke.scale = Vector3(1.0, 1.0, L)
	k.add_child(ke)
	O.surec(k, 0.32, func(x: float):
		var u := clampf(x / 0.04, 0.0, 1.0)
		kr.set_instance_shader_parameter("yuru", u * 1.01)
		kr.set_instance_shader_parameter("guc", 1.6 * (1.0 - clampf((x - 0.06) / 0.26, 0.0, 1.0)))
		ke.set_instance_shader_parameter("yuru", u * 2.0)
		ke.set_instance_shader_parameter("sonum", clampf((x - 0.06) / 0.1, 0.0, 1.0)))
	# yol yere yakınsa toz şeridi kesilir (birkaç noktada, zeminin rengi)
	for i in 4:
		var p := from + dl * (0.25 + 0.22 * i)
		if Y.yerde(p, 1.6):
			Y.zemin(p, 0.9, dir, 4, 0.7, false)


## Gerçek temasta ince çapraz iz: 0.03 sn'de açılır, 0.2 sn'de kapanır
static func _kesik(v: Dictionary, p: Vector3, d: Vector3) -> void:
	var k := Node3D.new()
	Y.koy(k, p - d * 0.3, -d)
	var m := O.mi(v, "kesik", O.akim("B"), {"bosluk": 0.0, "akis": 10.0, "yuru": 0.0})
	k.add_child(m)
	O.surec(k, 0.22, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.03, 0.0, 1.0) * 2.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.06) / 0.14, 0.0, 1.0))
		m.scale = Vector3(1.0, 1.0 - 0.6 * clampf((x - 0.06) / 0.14, 0.0, 1.0), 1.0))
	Sfx.play("wind", p, 2.4, 0.4)
