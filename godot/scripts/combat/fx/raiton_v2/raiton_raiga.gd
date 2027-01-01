extends RefCounted
## Raiton: Raiga v2 (Raiton rehberi kart 050): tek koyu bulut altından kalın şimşek. Palet G (gök ve alan).
## Oynanış eskisiyle birebir (raiton_g7.raiton_raiga): meşguliyet 0.8, menzil 30, düşüş noktası hedefin yeri (yoksa 14 m ileride yer),
## 0.5 sn sonra: küre yer + 1 m, r 3.5, hasar 1.8 (vuruş 8, kaldırma 4, ağır, sersemletme 1.0), ıslak zemin şoku 1.8, sarsıntı 0.7;
## atışta gök gürültüsü. Görsel: plan/blender/raiton/v2/raiton_raiga.py → data/fx_raiton_raiga.bin.
## Hazırlık: hedefin üstünde 7 mat bulut lobu içe toplanır, elden göğe kısa çağrı çizgisi. Düşüş: önce ince çatlak (dallı) yolu açar,
## kalın merkez aynı kırıkları izler. Zeminde kısa beyaz yıldız ve alçak toz halkası. Ejder başı / yağış yok.

const ID := "raiton_raiga"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const BULUT := ["46557E", "262E4A", "14182A"]
const TOPRAK := ["A08670", "6B5646", "3A2E28"]
const YUK := 12.0   # modelde bulut yüksekliği (m)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 30.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0)
	var vs := sqrt(maxf(1.0, VFX.yog))
	_el(pj, v, c, vs)
	var bl := _bulut(v, at, vs)
	var hb := {"c": c, "bl": bl}
	pj.after(0.5, func():
		_dus(pj, v, at, vs, hb["bl"])
		RaitonLib.wet_shock(at + Vector3.UP * 0.5, 1.8)
		var cc = hb["c"]
		if pj.live(cc):
			pj.hit(cc, at + Vector3.UP, 3.5, pj.inf(cc, ID, 1.8, {"knock": 8.0, "launch": 4.0, "kind": "heavy", "element": "raiton", "stun": 1.0}))
		pj.shake(0.7))
	Sfx.play("thunder", at, 0.7)


## Elden göğe çağrı çizgisi (0.55 sn), el nereye giderse oraya
static func _el(pj, v: Dictionary, c: Node3D, vs: float) -> void:
	var e := O.mi(v, "el", O.simsek("G", 1.7), {"titre": 0.03, "sik": 24.0, "yuru": 0.0})
	O.sahne().add_child(e)
	var cw: WeakRef = weakref(c)
	O.surec(e, 0.55, func(x: float):
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx):
			e.visible = false
			return
		e.global_position = pj.live_hand(cx, true)
		e.scale = Vector3.ONE * vs
		e.set_instance_shader_parameter("yuru", clampf(x / 0.15, 0.0, 1.0) * 1.05)
		e.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.1, 0.0, 1.0)))
	Sfx.play("chidori", c.global_position, 0.8, 0.5)


## Bulut: 7 lob hedefin 12 m üstünde dışarıdan içe toplanır (0.5 sn), düşüşten sonra 0.7 sn'de dağılıp söner
static func _bulut(v: Dictionary, at: Vector3, vs: float) -> Node3D:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at + Vector3.UP * YUK * vs
	var M := O.govde(BULUT)
	var loblar: Array = []
	for k in 7:
		var l := O.mi(v, "lob", M)
		var a := k * TAU / 7.0 + randf_range(-0.2, 0.2)
		var r := 0.0 if k == 0 else randf_range(1.1, 1.6)
		var s := 1.2 if k == 0 else randf_range(0.7, 0.95)
		l.rotation.y = randf() * TAU
		kok.add_child(l)
		loblar.append([l, Vector3(cos(a), randf_range(-0.15, 0.2), sin(a)) * r * vs, s * vs])
	O.surec(kok, 1.3, func(x: float):
		var top := 1.0 - pow(1.0 - clampf(x / 0.5, 0.0, 1.0), 2.0)
		var dag := clampf((x - 0.6) / 0.7, 0.0, 1.0)
		for e in loblar:
			var l: MeshInstance3D = e[0]
			var hedef: Vector3 = e[1]
			l.position = hedef * lerpf(2.6, 1.0, top) * (1.0 + 0.6 * dag)
			l.scale = Vector3.ONE * float(e[2]) * lerpf(0.4, 1.0, top) * (1.0 - 0.3 * dag)
			l.set_instance_shader_parameter("sonum", dag))
	return kok


## Düşüş: ince çatlak (0.06 sn yürür) → kalın merkez aynı kırıklarda (0.05 sn sonra) → söner; yerde yıldız + toz halkası + yanık
static func _dus(pj, v: Dictionary, at: Vector3, vs: float, bl) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.rotation.y = randf() * TAU
	kok.scale = Vector3.ONE * vs
	var ct := O.mi(v, "catlak", O.simsek("G", 1.8), {"titre": 0.06, "sik": 20.0, "yuru": 0.0})
	var an := O.mi(v, "ana", O.simsek("G", 2.2), {"titre": 0.04, "sik": 12.0, "yuru": 0.0})
	an.visible = false
	kok.add_child(ct)
	kok.add_child(an)
	var l := O.isik(kok, 6.0, 14.0, Color(0.55, 0.8, 1.0))
	if l:
		l.position = Vector3.UP * 2.0
	O.surec(kok, 0.5, func(x: float):
		# yuru R ile: model R = kökten (bulut) uca (yer)
		ct.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.05)
		an.visible = x > 0.05
		an.set_instance_shader_parameter("yuru", clampf((x - 0.05) / 0.04, 0.0, 1.0) * 1.05)
		an.set_instance_shader_parameter("guc", 1.0 - 0.5 * clampf((x - 0.12) / 0.2, 0.0, 1.0))
		ct.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.15, 0.0, 1.0))
		an.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.3, 0.0, 1.0))
		if l:
			l.light_energy = 6.0 * (1.0 - clampf(x / 0.35, 0.0, 1.0)))
	pj.after(0.06, func():
		Sfx.play("lightning", at, 0.9, 0.9)
		var y := O.mi(v, "yildiz", O.simsek("G", 2.0), {"titre": 0.01, "sik": 16.0})
		O.sahne().add_child(y)
		y.global_position = at + Vector3.UP * 0.03
		y.rotation.y = randf() * TAU
		O.surec(y, 0.35, func(x: float):
			y.scale = Vector3.ONE * vs * (0.5 + 0.7 * clampf(x / 0.05, 0.0, 1.0))
			y.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.27, 0.0, 1.0)))
		if O.kamera_uzak(at) < 60.0:
			var tz := O.mi(v, "toz", O.govde(TOPRAK))
			O.sahne().add_child(tz)
			tz.global_position = at
			tz.rotation.y = randf() * TAU
			O.surec(tz, 0.9, func(x: float):
				var u := 1.0 - pow(1.0 - clampf(x / 0.5, 0.0, 1.0), 3.0)
				tz.scale = Vector3(1.0 + 2.2 * u, 0.4 + 0.8 * u * (1.0 - u * 0.5), 1.0 + 2.2 * u) * vs
				tz.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.5, 0.0, 1.0)))
		if O.kamera_uzak(at) < 40.0:
			var kv := O.kivilcim(12, 0.3, Vector3.UP, 70.0, 3.0, 8.0, ["D9F5FF", "559CED"])
			O.sahne().add_child(kv)
			kv.global_position = at + Vector3.UP * 0.2
			kv.get_tree().create_timer(0.6).timeout.connect(kv.queue_free)
		O.YI.ekle(at, 3.0 * vs, O.YI.YANIK, 10.0)
		O.YI.ekle(at, 4.5 * vs, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.0))
