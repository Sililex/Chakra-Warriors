extends RefCounted
## Kujaku Senpū v2 (Fūton rehberi 062, palet D + turkuaz / mor göz): tavus tüyleri gibi ayrı dilimli yelpaze.
## Oynanış eskisiyle birebir (FutonFXC.kujaku_senpu): meşguliyet 0.8; anında 14 m / 140° koni alan vuruşu
## (çarpan 1.1, savurma 10, kaldırma 3, ağır, kanama 3, yön = bakış).
## Görsel: plan/blender/futon/v2/kujaku_senpu.py → data/fx_kujaku_senpu.bin. Dokuz tüy ortadan yanlara sırayla açılır; her tüy
## uzun ince damar + seyrek lifler + uçta turkuaz / mor göz; her dilim kendi kesme açısında. Bir düşmanın düştüğü dilimdeki tüy
## boyuna ikiye ayrılır ve kökten uca doğru silinir. Doygun gökkuşağı yüzeyi yok: tüyler soluk deniz yeşili, renk yalnız gözde.

const ID := "kujaku_senpu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")

const GOZ_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;   // ortak mi() her örneğe evre verir
varying vec3 vc;
void vertex() { vc = COLOR.rgb; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	// keskin renk bantları köşe renginden; sönerken halkalar dıştan içe birer birer kesilir (saydamlık yok)
	{ hd_k *= (hd_ken((1.0 - sonum * 1.25 - UV.x * 0.22) - (0.0))); }
	ALBEDO = vc;
	if (hd_k < 0.5) { discard; }
}
"""
static var _goz_mat: ShaderMaterial


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var d: Vector3 = pj.fwd(c, t)
	var o: Vector3 = c.global_position + Vector3.UP * 1.3
	if not v.is_empty():
		_yelpaze(pj, c, v, o, d)
	Combat.hit_zone(c, c.global_position, d, 14.0, 140.0, 3.0, pj.inf(c, ID, 1.1, {"knock": 10.0, "launch": 3.0, "kind": "heavy", "element": "fuuton", "bleed": 3.0, "dir": d}))
	Sfx.play("wind", c.global_position, 1.2)
	Sfx.play("clink", o, 1.6, 0.35)   # hafif çınlama
	for k in 3:
		pj.after(0.12 + k * 0.06, func():
			Sfx.play("slash", o + d * 6.0, 1.3 + 0.1 * k, 0.4))


static func _goz() -> ShaderMaterial:
	if _goz_mat == null:
		var sh := Shader.new()
		sh.code = Game.sh(GOZ_SH)
		_goz_mat = ShaderMaterial.new()
		_goz_mat.shader = sh
	return _goz_mat


static func _yelpaze(pj, c: Node3D, v: Dictionary, o: Vector3, d: Vector3) -> void:
	var uzak := O.kamera_uzak(o)
	# temas: alan içindeki her düşman, düştüğü dilimin tüyünü ikiye ayırır (görsel; vuruş yukarıdaki alan vuruşu)
	var ayril := {}
	for e in pj.enemies_near(c, c.global_position, 14.0):
		var to: Vector3 = e.global_position - c.global_position
		to.y = 0.0
		if to.length() < 0.2:
			continue
		var a := rad_to_deg(Vector3(d.x, 0, d.z).normalized().signed_angle_to(to.normalized(), Vector3.UP))
		if absf(a) <= 70.0:
			ayril[clampi(int(round((a + 70.0) / 17.5)), 0, 8)] = true
	var D := O.akim("D")
	for i in 9:
		var ang := deg_to_rad(lerpf(-70.0, 70.0, i / 8.0))
		var dd := d.rotated(Vector3.UP, ang)
		_tuy(v, D, o, dd, i % 3, absf(i - 4) * 0.03, ayril.has(i), uzak)
	# çevre: yaprak / toz hafifçe yelpaze yönüne savrulur (tehlike alanından az belirgin)
	O.YI.ekle(pj.gp(c.global_position + d * 6.0), 7.0, O.YI.RUZGAR, 1.0, d, 0.9)
	if uzak < 40.0:
		var g: Vector3 = pj.gp(c.global_position + d * 1.5)
		var yc := FutonLib.ground_col(g)
		var renk := ["5E8A3A", "3E5F2A"] if FutonLib.has_leaves(g) else [yc.to_html(false), yc.darkened(0.3).to_html(false)]
		var z := O.zerre(12 if uzak < 15.0 else 5, 1.2, d + Vector3.UP * 0.3, 60.0, 3.0, 7.0, renk)
		O.sahne().add_child(z)
		z.global_position = g + Vector3.UP * 0.3
		z.get_tree().create_timer(1.3).timeout.connect(z.queue_free)


## Tek tüy: kök göğüs hizasında, -Z dilim yönü. 0-0.25 sn kökten uca açılır, göz uç açılınca belirir; 0.8-1.2 sn söner.
## ayrilan: tüy boyuna ikiye ayrılır (yarılar yana kayar) ve kökten uca silinir.
static func _tuy(v: Dictionary, D: ShaderMaterial, o: Vector3, dd: Vector3, k: int, gec: float, ayrilan: bool, uzak: float) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = o
	kok.look_at(o + dd, Vector3.UP)
	var p := "tuy%d_" % k
	var sap := O.mi(v, p + "sap", D, {"yuru": 0.0, "akis": 3.0, "bosluk": 0.0})
	kok.add_child(sap)
	var sol := Node3D.new()
	var sag := Node3D.new()
	kok.add_child(sol)
	kok.add_child(sag)
	var lif := []
	if uzak < 30.0:   # uzakta yalnız sap ve göz
		lif.append(O.mi(v, p + "sol", D, {"yuru": 0.0, "akis": 2.0, "bosluk": 0.1}))
		lif.append(O.mi(v, p + "sag", D, {"yuru": 0.0, "akis": 2.0, "bosluk": 0.1}))
		sol.add_child(lif[0])
		sag.add_child(lif[1])
	var gl := O.mi(v, p + "goz_sol", _goz())
	var gr := O.mi(v, p + "goz_sag", _goz())
	sol.add_child(gl)
	sag.add_child(gr)
	gl.visible = false
	gr.visible = false
	kok.visible = gec <= 0.0
	O.surec(kok, 1.3 + gec, func(x0: float):
		var x := x0 - gec
		if x < 0.0:
			return
		kok.visible = true
		var ac := clampf(x / 0.25, 0.0, 1.0)
		var yr := ac * 2.0
		sap.set_instance_shader_parameter("yuru", yr)
		for m in lif:
			(m as MeshInstance3D).set_instance_shader_parameter("yuru", yr)
		var gz := clampf((x - 0.2) / 0.1, 0.0, 1.0)
		gl.visible = gz > 0.0
		gr.visible = gz > 0.0
		var gs := Vector3.ONE * (0.4 + 0.6 * gz)
		gl.scale = gs
		gr.scale = gs
		var son := 0.0
		if ayrilan and x > 0.12:
			# boyuna ayrılma: yarılar 0.2 sn'de 0.4 m açılır, kökten uca silinir (köşe alfası kökte düşük)
			var u := clampf((x - 0.12) / 0.2, 0.0, 1.0)
			sol.position = Vector3(-0.4 * u, 0.0, 0.0)
			sag.position = Vector3(0.4 * u, 0.0, 0.0)
			son = clampf((x - 0.2) / 0.4, 0.0, 1.0)
		else:
			son = clampf((x - 0.8) / 0.4, 0.0, 1.0)
		sap.set_instance_shader_parameter("sonum", son if not ayrilan else minf(1.0, son * 1.6))
		for m in lif:
			(m as MeshInstance3D).set_instance_shader_parameter("sonum", son)
		gl.set_instance_shader_parameter("sonum", son)
		gr.set_instance_shader_parameter("sonum", son))
