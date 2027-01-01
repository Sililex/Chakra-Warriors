extends RefCounted
## Doton: Doryū Jōheki v2 (Doton rehberi kart 011, palet S): uzun ve yüksek tabakalı sur. Önce zemin boyunca tek kalın temel çizilir,
## sonra dokuz modüllük duvar (eşit olmayan yatay tortu şeritleri, aralarında ön yüze taşan dikey payandalar, hafif kırık üst çizgi)
## yerden yükselir; durdurduğu mermide yüzeyden küçük pullar dökülür; sonunda tabakalar dağılarak gömülür.
## Oynanış eskisiyle birebir (doton_fx_b.doryu_joheki): meşguliyet 0.8, 4 m önde, 18 x 7 x 1.6 m çarpışma kutusu (aynı katman,
## aynı yerleşim: kökün 3.5 m üstü), kalkış 0.5 sn (TRANS_BACK) → 9 sn → 0.6 sn'de gömülme, 5 noktada yarık zemin (2.2 × 1.4 × destan),
## 9.5 sn boyunca 0.1 sn'de bir başkasının mermisini duvar hacminde siler, sarsıntı 0.9.
## Görsel: plan/blender/doton/v2/doton_doryu_joheki.py → data/fx_doton_doryu_joheki.bin (modul0..2, payanda0..1, temel, pul0..2).
## Görsel çarpışma kutusuyla örtüşür: modül yüzleri ±0.72, payandalar ön yüzde 0.86'ya kadar, üst 7.0 ± 0.25.

const ID := "doton_doryu_joheki"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const TOZ := ["BA9268", "6E5241"]


## Mühürden sonra, salınımdan önceki son 0.35 sn: kollar açılırken duvar hattı boyunca kalın temel zeminden kabarır
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.after(maxf(0.0, rt - 0.35), func():
		if not pj.live(c):
			return
		var d: Vector3 = c.face_dir()
		d.y = 0.0
		d = d.normalized() if d.length() > 0.1 else Vector3.FORWARD
		var at: Vector3 = pj.gp(c.global_position + d * 4.0)
		var side := d.cross(Vector3.UP).normalized()
		var bs := Basis(Vector3.UP, atan2(d.x, d.z))
		for k in 9:
			var x := -8.0 + k * 2.0
			var p: Vector3 = pj.gp(at + side * -x)
			var m := O.mi(v, "temel", O.tas("S"), {"titre": 0.02}, false)
			O.sahne().add_child(m)
			m.global_basis = bs
			m.global_position = p - Vector3.UP * 0.9
			var gec := absf(x) * 0.012
			O.surec(m, 0.75, func(x2: float):
				var u := clampf((x2 - gec) / 0.3, 0.0, 1.0)
				m.global_position = p - Vector3.UP * (0.9 - 0.5 * u * u)
				m.set_instance_shader_parameter("sonum", clampf((x2 - 0.5) / 0.25, 0.0, 1.0))))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var d: Vector3 = pj.fwd(c, t)
	var at: Vector3 = pj.gp(c.global_position + d * 4.0)
	var side := d.cross(Vector3.UP)
	var wall := Node3D.new()
	O.sahne().add_child(wall)
	wall.global_position = at - Vector3.UP * 7.5
	wall.rotation.y = atan2(d.x, d.z)
	var moduller: Array = []
	if not v.is_empty():
		var mt := O.tas("S")
		for k in 9:
			var mm := O.mi(v, "modul%d" % ((k * 2 + randi() % 2) % 3), mt, {"titre": 0.05})
			mm.position = Vector3(-8.0 + k * 2.0, 0, randf_range(-0.03, 0.03))
			mm.rotation.y = PI if randf() < 0.3 else 0.0   # arka yüz de tabakalı: bazı modüller ters (ön / arka çeşitlenir)
			wall.add_child(mm)
			moduller.append(mm)
		for k in 10:
			var py := O.mi(v, "payanda%d" % (k % 2), mt, {"titre": 0.05})
			py.position = Vector3(-9.0 + k * 2.0, 0, 0)
			wall.add_child(py)
			moduller.append(py)
		_temel(pj, v, at, d, side.normalized())
	for k in 5:
		var bp: Vector3 = at + side * ((k - 2) * 4.0)
		_zone(bp, 2.2 * 1.4)
		O.YI.ekle(bp, 2.6, O.YI.YARIK, 10.5)
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(18.0, 7.0, 1.6)
	cs.shape = bx
	body.add_child(cs)
	wall.add_child(body)
	body.position = Vector3.UP * 3.5
	var tw := wall.create_tween()
	tw.tween_property(wall, "global_position", at, 0.5).set_trans(Tween.TRANS_BACK)
	tw.tween_interval(9.0)
	tw.tween_property(wall, "global_position", at - Vector3.UP * 7.5, 0.6)
	tw.tween_callback(wall.queue_free)
	# her kare: kalkışta titreşim, gömülmede tabakalar A sırasıyla dağılır (yalnız görsel; çarpışma kutusu eski tween'le iner)
	var gz := Node3D.new()
	wall.add_child(gz)
	O.surec(gz, 10.1, func(x: float):
		var tit := 0.05 * (1.0 - clampf(x / 0.55, 0.0, 1.0))
		var son := clampf((x - 9.5) / 0.55, 0.0, 1.0)
		if x > 9.5:
			tit = 0.04 * (1.0 - son)
		for mm in moduller:
			if is_instance_valid(mm):
				mm.set_instance_shader_parameter("titre", tit)
				mm.set_instance_shader_parameter("sonum", son * son))
	# kalkışta tabandan kopan toz ve kırık kabuk (ayak altında, iki yana)
	if not v.is_empty():
		var uzak := O.kamera_uzak(at)
		if uzak < 60.0:
			for k in 3:
				var tz := O.toz(16 if uzak < 25.0 else 6, 2.5, (Vector3.UP + d * 0.5 * (1.0 if k != 1 else -1.0)).normalized(), 40.0, 2.0, 5.0, TOZ)
				O.sahne().add_child(tz)
				tz.global_position = at + side * ((k - 1) * 6.0) + Vector3.UP * 0.3
				tz.get_tree().create_timer(1.4).timeout.connect(tz.queue_free)
		# yüzden dökülen pullar (eski toprak şeritlerinin yerine; 0.45 sn sonra)
		pj.after(0.45, func():
			if not is_instance_valid(wall) or O.kamera_uzak(at) > 45.0:
				return
			for k in 6:
				var q: Vector3 = at + side * randf_range(-8.0, 8.0) + d * 0.9 + Vector3.UP * randf_range(5.0, 6.8)
				pj.after(randf_range(0.0, 0.8), func():
					_pul(v, q, d * randf_range(0.2, 0.8), at.y)))
	var wall_kutu := [wall]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(9.5, 0.1, func(_i, _k):
		var wall_can = VFX.canli(wall_kutu)
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if p.get("shooter") != c and is_instance_valid(wall_can) and absf((p.global_position - at).dot(d)) < 1.2 and absf((p.global_position - at).dot(side)) < 9.0:
				if not v.is_empty():
					_darbe(v, p.global_position, d * signf((p.global_position - at).dot(d) + 0.001), at.y)
				p.queue_free(), Callable())
	pj.shake(0.9)
	Sfx.play("earth", at, 0.5)


## Eski zemin çatlağının oyun tarafı (birebir): boy destan ölçeğiyle büyür
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s := size * VFX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


## Zemin boyunca kalın temel: dokuz dilim her biri kendi zemin yüksekliğinde (eğimde ayrı ayrı oturur); duvarla birlikte gömülür
static func _temel(pj, v: Dictionary, at: Vector3, d: Vector3, side: Vector3) -> void:
	var bs := Basis(Vector3.UP, atan2(d.x, d.z))
	var mt := O.tas("S")
	for k in 9:
		var x := -8.0 + k * 2.0
		var p: Vector3 = pj.gp(at + side * -x)
		var m := O.mi(v, "temel", mt, {"titre": 0.02})
		O.sahne().add_child(m)
		m.global_basis = bs
		m.global_position = p - Vector3.UP * 0.4
		O.surec(m, 10.1, func(x2: float):
			var u := clampf(x2 / 0.15, 0.0, 1.0)
			var son := clampf((x2 - 9.5) / 0.6, 0.0, 1.0)
			m.global_position = p - Vector3.UP * (0.4 * (1.0 - u) + 0.8 * son * son)
			m.set_instance_shader_parameter("titre", 0.02 * (1.0 - u))
			m.set_instance_shader_parameter("sonum", son))


## Durdurulan mermi: çarptığı yüzden 3-4 pul dökülür (mermi tarafına), ince toz
static func _darbe(v: Dictionary, p: Vector3, dis: Vector3, yer: float) -> void:
	var uzak := O.kamera_uzak(p)
	if uzak > 50.0:
		return
	for i in (4 if uzak < 25.0 else 2):
		_pul(v, p + dis * 0.1 + Vector3(randf_range(-0.3, 0.3), randf_range(-0.2, 0.2), 0), dis * randf_range(1.0, 2.5) + Vector3.UP * randf_range(0.5, 2.0), yer)
	if uzak < 30.0:
		var tz := O.toz(6, 0.2, dis, 50.0, 1.0, 2.5, TOZ, true, 0.6)
		O.sahne().add_child(tz)
		tz.global_position = p
		tz.get_tree().create_timer(0.9).timeout.connect(tz.queue_free)
	Sfx.play("earth", p, 1.6, 0.35)


## Yüzey pulu: kopar, döne döne düşer, tabana oturur, kaybolur (her kare, fizik gövdesi yok)
static func _pul(v: Dictionary, p0: Vector3, v0: Vector3, yer: float) -> void:
	var c := O.mi(v, "pul%d" % randi_range(0, 2), O.tas("S"))
	O.sahne().add_child(c)
	c.global_position = p0
	c.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	var don := Vector3(randf_range(-8, 8), randf_range(-5, 5), randf_range(-8, 8))
	var s := {"p": p0, "v": v0, "t": 0.0, "dur": false}
	var omur := 2.4
	O.surec(c, omur, func(x: float):
		var dt: float = x - float(s["t"])
		s["t"] = x
		if not s["dur"]:
			var vv: Vector3 = s["v"]
			vv.y -= 14.0 * dt
			var pp: Vector3 = s["p"] + vv * dt
			if pp.y < yer + 0.05:
				pp.y = yer + 0.05
				s["dur"] = true
			s["v"] = vv
			s["p"] = pp
			c.global_position = pp
			c.rotation += don * dt
		if x > omur - 0.4:
			c.set_instance_shader_parameter("sonum", (x - omur + 0.4) / 0.4))
