extends RefCounted
## Doton: Daichi Dōkaku v2 (Doton rehberi kart 049): geniş arazi TEK KÜTLE gibi yükselir.
## Oynanış eskisiyle birebir (DotonFXD.daichi_dokaku): meşguliyet 1.2, hedef menzili 26 (yoksa 12 m önü), yarık zemin alanı 9 / 5 sn,
## 0.3 sn'de 7 m içindekilere hasar 1.4 (savurma 4, fırlatma 9, ağır), sarsıntı 1.2, ses. Görsel tabla çarpışmasız (eskisi gibi).
## Görsel: plan/blender/doton/v2/doton_daichi_dokaku.py → data/fx_doton_daichi_dokaku.bin
## Akış: önce dış kontur çatlağı çağırandan iki yana yürür (0-0.12 sn) → 8 dilimli tabla tek parça yükselir (0.12-0.34, +1.6 m),
## yan tortu katmanları görünür, kenardan taşlar yükseklik farkından dökülür → 1 sn durur → ağır iner → gömülüp çözülür.
## Çağıran tablaya çok yakınsa ona bakan iki dilim yok (eskisindeki açık dilim): kişi kütlenin içinde kalmaz, katmanlı kesit görünür.

const ID := "doton_daichi_dokaku"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const DR := preload("res://scripts/combat/fx/lib/ground_drape.gd")
const YUK := 1.6


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 26.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	_zone(at, 9.0, 5.0)
	var v := O.yukle(ID)
	if not v.is_empty():
		_gorsel(pj, c, v, at)
	var h := {"c": c}   # gecikmeli işlev serbest kalmış düğüm yakalamasın
	pj.after(0.3, func():
		var c2 = h["c"]
		if not is_instance_valid(c2):
			return
		for e in pj.enemies_near(c2, at, 7.0):
			if pj.live(e):
				pj.hit(c2, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(c2, ID, 1.4, {"knock": 4.0, "launch": 9.0, "kind": "heavy", "element": "doton"}))
		if not v.is_empty():
			_patlak(at)
		pj.shake(1.2))
	Sfx.play("earth", at, 0.5)


## Eski yarık zemin alanı (oynanış): büyük yarık üstünden geçeni yavaşlatır; boy destan ölçeğiyle
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s = size * VFX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


static func _yaw(d: Vector3) -> float:
	return atan2(d.x, d.z)


static func _gorsel(pj, c: Node3D, v: Dictionary, at: Vector3) -> void:
	var uzak := O.kamera_uzak(at)
	var dc := c.global_position - at
	dc.y = 0.0
	var near := dc.length() < 8.5
	var dcy := _yaw(dc) if dc.length() > 0.1 else randf() * TAU
	# Blender açısı θ → Godot yönü (cos θ, 0, -sin θ); dilim 0-1 sınırı (θ = 45°) çağırana bakar
	var dilim_yaw := _yaw(Vector3(cos(PI * 0.25), 0, -sin(PI * 0.25)))
	var don := dcy - dilim_yaw if near else randf() * TAU
	var mat := O.tas("T")
	# --- 1) dış kontur çatlağı: çağıran yönünden iki yana yürür (A = sıra), yere serilir
	var catlak := O.mi(v, "sert_catlak", mat, {"sonum": 1.0}, false)
	O.sahne().add_child(catlak)
	catlak.global_position = at
	# çatlak sırası çağırandan başlar: Blender θ = 0 → Godot +X; onu çağırana çevir
	catlak.rotation.y = dcy - _yaw(Vector3(1, 0, 0))
	DR.auto(catlak)
	O.YI.ekle(at, 6.5, O.YI.YARIK, 5.0)
	# --- 2) tabla: 8 dilim tek kök altında (tek kütle), eğimde etek uzar
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at - Vector3.UP * 0.3
	kok.rotation.y = don
	var dmin := 0.0
	for k in 8:
		var a := TAU * (k + 0.5) / 8.0
		var q: Vector3 = DotonLib.floor_at(at + Vector3(cos(a), 0, -sin(a)).rotated(Vector3.UP, don) * 5.8)
		dmin = minf(dmin, q.y - at.y)
	var sy := maxf(1.0, (YUK - (dmin - 0.35)) / 2.65)
	var dilimler: Array = []
	for k in 8:
		if near and k < 2:
			continue
		var m := O.mi(v, "sert_tabla%d" % k, mat, {"titre": 0.0})
		m.scale = Vector3(1, sy, 1)
		kok.add_child(m)
		dilimler.append(m)
	# --- 3) zaman çizelgesi (eskisiyle aynı): 0.12 bekle, 0.22 yüksel (+1.6), 1.0 dur, 0.5 in (-0.1), 0.6 dur, 0.8 gömül
	var kw: WeakRef = weakref(kok)
	var cw: WeakRef = weakref(catlak)
	var dokuldu := [false]
	O.surec(kok, 3.24, func(x: float):
		var k2 = kw.get_ref()
		if k2 == null:
			return
		var y := -0.3
		var titre := 0.0
		if x < 0.12:
			titre = 0.02 * x / 0.12
		elif x < 0.34:
			var u := (x - 0.12) / 0.22
			var b := 1.0 + 2.70158 * pow(u - 1.0, 3) + 1.70158 * pow(u - 1.0, 2)   # geri sekmeli çıkış (eskisi TRANS_BACK)
			y = lerpf(-0.3, YUK, b)
			titre = 0.03 * (1.0 - u)
		elif x < 1.34:
			y = YUK
		elif x < 1.84:
			var u := (x - 1.34) / 0.5
			y = lerpf(YUK, -0.1, u * u * (3.0 - 2.0 * u))
			titre = 0.025 if u > 0.85 else 0.0
		elif x < 2.44:
			y = -0.1
		else:
			var u := (x - 2.44) / 0.8
			y = lerpf(-0.1, -3.0, u * u)
			for m in dilimler:
				m.set_instance_shader_parameter("sonum", clampf(u * 1.3 - 0.2, 0.0, 1.0))
		k2.global_position = at + Vector3.UP * y
		for m in dilimler:
			m.set_instance_shader_parameter("titre", titre)
		var cc = cw.get_ref()
		if cc:
			cc.set_instance_shader_parameter("sonum", 1.0 - clampf(x / 0.12, 0.0, 1.0) if x < 2.4 else clampf((x - 2.4) / 0.6, 0.0, 1.0))
		if x >= 0.2 and not dokuldu[0]:
			dokuldu[0] = true
			_dokul(v, at, don, near, dcy, uzak))
	O.surec(catlak, 3.1, func(_x: float): pass)
	# yükselişte kenar tozu (ayak altında, opak kırıntı)
	if uzak < 70.0:
		pj.after(0.14, func():
			var n := 24 if uzak < 25.0 else 10
			var tz := O.toz(n, 5.4, Vector3.UP, 35.0, 1.5, 4.0, ["C9A57E", "7A5A45"])
			(tz.process_material as ParticleProcessMaterial).emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
			(tz.process_material as ParticleProcessMaterial).emission_ring_axis = Vector3.UP
			(tz.process_material as ParticleProcessMaterial).emission_ring_radius = 5.9
			(tz.process_material as ParticleProcessMaterial).emission_ring_inner_radius = 5.4
			(tz.process_material as ParticleProcessMaterial).emission_ring_height = 0.2
			O.sahne().add_child(tz)
			tz.global_position = at + Vector3.UP * 0.2
			tz.get_tree().create_timer(1.3).timeout.connect(tz.queue_free))


## Kenardan dökülen taşlar: tabla kenarının üstünden dışa ve aşağı düşer, oturur, hızla çözülür
static func _dokul(v: Dictionary, at: Vector3, don: float, near: bool, dcy: float, uzak: float) -> void:
	var adet := 10 if uzak < 30.0 else (5 if uzak < 70.0 else 0)
	var mat := O.tas("T")
	for k in adet:
		var a := TAU * (k + randf_range(-0.3, 0.3)) / adet
		var d := Vector3(cos(a), 0, sin(a))
		if near and absf(angle_difference(_yaw(d), dcy)) < PI * 0.25:
			continue   # açık dilimden taş dökülmez
		var m := O.mi(v, "kaya%d" % (k % 3), mat, {})
		O.sahne().add_child(m)
		var p0 := at + d * 5.6 + Vector3.UP * (YUK + 0.1)
		var yer: Vector3 = DotonLib.floor_at(at + d * randf_range(6.3, 7.4))
		var hz := d * randf_range(2.0, 3.4)
		var vy := randf_range(0.5, 2.0)
		var don_e := Vector3(randf_range(-6, 6), randf_range(-3, 3), randf_range(-6, 6))
		var s := randf_range(0.7, 1.15)
		m.scale = Vector3.ONE * s
		m.global_position = p0
		m.rotation = Vector3(randf() * TAU, randf() * TAU, randf() * TAU)
		var st := {"p": p0, "v": hz + Vector3.UP * vy, "otur": -1.0, "r": don_e, "t": 0.0}
		var gecik := randf_range(0.0, 0.18)
		var mw: WeakRef = weakref(m)
		O.surec(m, 1.6 + gecik, func(x: float):
			var mm = mw.get_ref()
			var dt := clampf(x - float(st["t"]), 0.0, 0.05)
			st["t"] = x
			if mm == null or x < gecik:
				return
			if st["otur"] < 0.0:
				var vel: Vector3 = st["v"] + Vector3.DOWN * 22.0 * dt
				var p: Vector3 = st["p"] + vel * dt
				mm.rotation += st["r"] * dt
				if p.y <= yer.y + 0.2 * s:
					p.y = yer.y + 0.2 * s
					if vel.y < -4.0:   # tek küçük sekme
						vel = Vector3(vel.x * 0.35, -vel.y * 0.22, vel.z * 0.35)
						st["r"] *= 0.3
					else:
						st["otur"] = x
				st["v"] = vel
				st["p"] = p
				mm.global_position = p
			else:
				mm.set_instance_shader_parameter("sonum", clampf((x - st["otur"] - 0.25) / 0.45, 0.0, 1.0)))


## 0.3 sn: vuruş anında tabla altından yukarı kırıntı + dış sınırda ince yere bastırılmış toz
static func _patlak(at: Vector3) -> void:
	var uzak := O.kamera_uzak(at)
	if uzak > 80.0:
		return
	var tz := O.toz(24 if uzak < 25.0 else 10, 4.5, Vector3.UP, 70.0, 3.0, 7.0, ["D0A274", "6E5040"])
	O.sahne().add_child(tz)
	tz.global_position = at + Vector3.UP * (YUK + 0.3)
	tz.get_tree().create_timer(1.2).timeout.connect(tz.queue_free)
