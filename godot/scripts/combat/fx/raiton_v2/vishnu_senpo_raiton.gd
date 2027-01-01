extends RefCounted
## Senpō: Bishunu v2 (Raiton rehberi kart 078, palet L): mühürden sonra başın üstünde açık sarı odak, çevresinden mat altın damarlar içe
## toplanır (ön uyarı) → 0.6 sn'de altın sütun iner, tabanından birbirine bağlanan çokgen şimşek ağı dışa koşar (ağın sınırı gerçek 12 m alan)
## → iç ağ önce, en dış bağlantılar sonra kararır. Görsel: plan/blender/raiton/v2/vishnu_senpo_raiton.py → data/fx_vishnu_senpo_raiton.bin
## Oynanış eskisiyle birebir (raiton_g19.vishnu_senpo_raiton): meşguliyet 1.2, menzil 34, yer hedefi (yoksa 14 m ileri), 0.6 sn sonra
## yerden 1 m yukarıda 12 m küre (hasar 3.0, geri itme 16, kaldırma 8, ağır, felç 1.5), sarsıntı 1.8.

const ID := "vishnu_senpo_raiton"
const R := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const ALTIN := Color(1.0, 0.85, 0.45)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := R.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 34.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0)
	var yr := 12.0 * sqrt(maxf(1.0, VFX.yog))   # gerçek vuruş yarıçapı (pj.hit yoğurmayla genişletir)
	_topla(c, v)
	var cw: WeakRef = weakref(c)
	pj.after(0.6, func():
		_sutun(v, at, yr)
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx):
			return
		pj.hit(cx, at + Vector3.UP, 12.0, pj.inf(cx, ID, 3.0, {"knock": 16.0, "launch": 8.0, "kind": "heavy", "element": "raiton", "stun": 1.5}))
		pj.shake(1.8))
	Sfx.play("thunder", at, 0.6)


## Ön uyarı 0-0.65 sn: başın 2 m üstünde damarlar dıştan içe akar, odak sıkışıp parlar
static func _topla(c: Node3D, v: Dictionary) -> void:
	var m := R.mi(v, "topla", R.simsek("L", 1.5), {"yuru": 0.0, "titre": 0.03, "sik": 18.0})
	c.add_child(m)
	m.position = Vector3.UP * 2.0
	var l := R.isik(m, 3.0, 7.0, ALTIN)
	Sfx.play("charge", c.global_position + Vector3.UP * 2.0, 0.7, 0.5)
	R.surec(m, 0.7, func(x: float):
		var u := clampf(x / 0.6, 0.0, 1.0)
		m.set_instance_shader_parameter("yuru", u * 1.05)
		m.scale = Vector3.ONE * lerpf(1.3, 0.8, u * u)
		m.rotate_y(0.05)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.1, 0.0, 1.0))
		if l:
			l.light_energy = 1.0 + 3.0 * u)


## Aktif evre: sütun 0.05 sn'de iner, 0.3 sn tam; taban kolları yassılaşır; ağ 0.05-0.4 sn dışa koşar, 1.0-2.6 sn içten dışa kararır
static func _sutun(v: Dictionary, at: Vector3, yr: float) -> void:
	var L := R.simsek("L", 1.6)
	var kok := Node3D.new()
	R.sahne().add_child(kok)
	kok.global_position = at
	kok.rotation.y = randf() * TAU
	var s := R.mi(v, "sutun", L, {"yuru": 0.0, "titre": 0.22, "sik": 12.0})
	kok.add_child(s)
	var tb := R.mi(v, "taban", L, {"titre": 0.05, "sik": 18.0, "sonum": 1.0})
	kok.add_child(tb)
	var ag := R.mi(v, "ag", R.simsek("L", 1.3), {"yuru": 0.0, "titre": 0.04, "sik": 9.0})
	kok.add_child(ag)
	ag.scale = Vector3(yr / 12.0, 1.0, yr / 12.0)
	var l := R.isik(kok, 10.0, 26.0, ALTIN)
	if l:
		l.position = Vector3.UP * 4.0
	Sfx.play("boom", at, 0.45, 0.8)
	Sfx.play("zap", at, 0.7, 0.5)
	R.surec(kok, 2.7, func(x: float):
		s.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 1.05)
		s.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.45, 0.0, 1.0))
		var yas := clampf((x - 0.05) / 0.1, 0.0, 1.0)
		tb.scale = Vector3(0.6 + 0.6 * yas, 1.0, 0.6 + 0.6 * yas)
		tb.set_instance_shader_parameter("sonum", 1.0 - yas if x < 0.3 else clampf((x - 0.3) / 0.5, 0.0, 1.0))
		ag.set_instance_shader_parameter("yuru", clampf((x - 0.05) / 0.35, 0.0, 1.0) * 1.05)
		ag.set_instance_shader_parameter("sonum", clampf((x - 1.0) / 1.6, 0.0, 1.0))
		if l:
			l.light_energy = 10.0 * (1.0 - clampf((x - 0.1) / 0.7, 0.0, 1.0)))
	var wl := WaterWaves.surface_at(at, 2.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(at.x, wl, at.z), 4.0, "impact")
	elif R.kamera_uzak(at) < 50.0:
		var k := R.kivilcim(18, 1.0, Vector3.UP, 75.0, 4.0, 12.0, ["FFF6D0", "FFD647"])
		R.sahne().add_child(k)
		k.global_position = at + Vector3.UP * 0.3
		k.get_tree().create_timer(0.6).timeout.connect(k.queue_free)
		var toz := R.KO.kor(16, 1.5, Vector3.UP, 60.0, 2.0, 6.0, true, false)
		var pm := toz.process_material as ParticleProcessMaterial
		var gr := Gradient.new()
		gr.colors = PackedColorArray([Color(0.62, 0.55, 0.45), Color(0.44, 0.39, 0.33)])
		var gt := GradientTexture1D.new()
		gt.gradient = gr
		pm.color_ramp = gt
		pm.gravity = Vector3(0, -5.0, 0)
		R.sahne().add_child(toz)
		toz.global_position = at + Vector3.UP * 0.2
		toz.get_tree().create_timer(1.0).timeout.connect(toz.queue_free)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v.get("t", {}) as Dictionary).get("yanik")
	dc.size = Vector3(yr * 1.2, 3.0, yr * 1.2)
	dc.cull_mask = 0xFFFFF
	R.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.6
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(10.0)
	tw.tween_property(dc, "modulate:a", 0.0, 3.0)
	tw.tween_callback(dc.queue_free)
	R.YI.ekle(at, yr, R.YI.RUZGAR, 0.9, Vector3.ZERO, 1.5)
	R.YI.ekle(at, yr * 0.4, R.YI.YANIK, 12.0)
