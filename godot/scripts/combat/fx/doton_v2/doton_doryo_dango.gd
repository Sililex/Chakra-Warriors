extends RefCounted
## Doton: Doryō Dango v2 (Doton rehberi kart 010, palet T): önündeki zemin dört iri loblu, altı koyu köklü dev toprak kütlesi
## olarak koparılır (kopma yerinde kırık dudaklı çukur, kökler gerilir), başın üstüne kalkar, öne devrilerek alt köşesi önde
## hedefe çakılır; çarpınca gövde lob yarıklarından ayrılır, iri parçalar ve kesik kenarlı toz saçılır, loblar sonra gömülür.
## Oynanış eskisiyle birebir (doton_fx_b.doryo_dango): meşguliyet 1.4, menzil 24 (hedef yoksa 12 m önü), kalkış 0.6 sn → 0.2 bekleme
## → 0.55 sn kavis (+3 m), çarpmada hasar 2.2 (r 6.5, savurma 16, kaldırma 6, ağır, hitstop 0.1), yarık zemin (kopma 2.2×2.4,
## çarpma 3.5×2.4 ve 10, destan ölçeğiyle), sarsıntı 0.6 / 0.85 / 1.2; 1.5 sn sonra 0.6 sn'de gömülür.
## Görsel: plan/blender/doton/v2/doton_doryo_dango.py → data/fx_doton_doryo_dango.bin (lob0..3, kokler, cukur, parca0..2).

const ID := "doton_doryo_dango"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const TOZ := ["C9A57E", "7A5A45"]
const LOB_YON := [Vector3(1, 0, -1), Vector3(-1, 0, -1), Vector3(-1, 0, 1), Vector3(1, 0, 1)]   # Blender çeyrekleri → Godot (x, -y)


## Mühürden sonra, salınımdan önceki son 0.35 sn: kopacak bölgenin çevresindeki küçük taşlar hafifçe kalkar, zemin titrer
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.after(maxf(0.0, rt - 0.35), func():
		if not pj.live(c):
			return
		var st: Vector3 = pj.gp(c.global_position + c.face_dir() * 1.5)
		if O.kamera_uzak(st) > 45.0:
			return
		for i in 6:
			var a := TAU * i / 6.0 + randf_range(-0.3, 0.3)
			var p: Vector3 = pj.gp(st + Vector3(cos(a), 0, sin(a)) * randf_range(2.0, 2.7))
			var m := O.mi(v, "parca%d" % (i % 3), O.tas("T"), {"titre": 0.015})
			O.sahne().add_child(m)
			m.global_position = p
			m.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
			m.scale = Vector3.ONE * randf_range(0.18, 0.3)
			var gec := randf_range(0.0, 0.1)
			O.surec(m, 0.5, func(x: float):
				var u := clampf((x - gec) / 0.3, 0.0, 1.0)
				m.global_position = p + Vector3.UP * (0.05 + 0.16 * sin(u * PI))
				m.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.15, 0.0, 1.0))))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.4)
	pj.anim(c, "crouch", 1.2)
	var tt = pj.tg(c, t, 24.0)
	var target: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	var start: Vector3 = pj.gp(c.global_position + c.face_dir() * 1.5)
	_zone(start, 2.2 * 2.4)
	pj.shake(0.6)
	Sfx.play("earth", start, 0.6)
	var m := Node3D.new()
	O.sahne().add_child(m)
	m.global_position = start - Vector3.UP * 3.0
	var yon: Vector3 = target - start
	yon.y = 0.0
	m.global_basis = Basis.looking_at(yon.normalized() if yon.length() > 0.2 else c.face_dir(), Vector3.UP)
	var g := Node3D.new()   # devrilme (alt köşe önde) bu ara düğümde
	m.add_child(g)
	var loblar: Array = []
	var kok: MeshInstance3D = null
	var damla: GPUParticles3D = null
	if not v.is_empty():
		for q in 4:
			var lb := O.mi(v, "lob%d" % q, O.tas("T"), {"titre": 0.04})
			g.add_child(lb)
			loblar.append(lb)
		kok = O.mi(v, "kokler", O.camur("T", 0.0), {"dalga": 0.03, "akis": 1.6, "sark": 0.0})
		g.add_child(kok)
		_kopus(pj, v, start)
		if O.kamera_uzak(start) < 40.0:
			damla = O.toz(10, 1.6, Vector3.DOWN, 20.0, 0.2, 1.0, TOZ, false, 0.9)
			g.add_child(damla)
			damla.position = Vector3(0, -1.6, 0)
	var tw := m.create_tween()
	# kalkış 0.6 sn (eski: QUAD OUT); kökler önce gerilir, sonra sarkar
	var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	var m_kutu := [m]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(u: float):
		var m_can = VFX.canli(m_kutu)
		var c_g: Node3D = VFX.canli(c_k)
		if not is_instance_valid(m_can):
			return
		var e := 1.0 - (1.0 - u) * (1.0 - u)
		var a: Vector3 = start - Vector3.UP * 3.0
		var b: Vector3 = c_g.global_position + Vector3.UP * 6.5 if pj.live(c_g) else m_can.global_position
		m_can.global_position = a.lerp(b, e)
		if kok:
			kok.scale = Vector3(1.0, 1.0 + 0.7 * sin(clampf(u / 0.6, 0.0, 1.0) * PI), 1.0)
			kok.set_instance_shader_parameter("sark", 0.35 * u)
		for lb in loblar:
			lb.set_instance_shader_parameter("titre", 0.04 * (1.0 - u)), 0.0, 1.0, 0.6)
	tw.tween_interval(0.2)
	# kavis 0.55 sn (eski birebir: +3 m yay); kütle öne devrilir, alt köşesi önde iner
	c_k = [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	var target_kutu := [target]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var m_kutu2 := [m]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(u: float):
		var m_can = VFX.canli(m_kutu2)
		var target_can: Vector3 = VFX.canli(target_kutu)
		var c_g: Node3D = VFX.canli(c_k)
		if is_instance_valid(m_can):
			var a: Vector3 = c_g.global_position + Vector3.UP * 6.5 if pj.live(c_g) else m_can.global_position
			m_can.global_position = a.lerp(target_can + Vector3.UP * 2.0, u) + Vector3.UP * sin(u * PI) * 3.0
			g.rotation.x = 0.95 * u * u, 0.0, 1.0, 0.55)
	tw.tween_callback(func():
		if is_instance_valid(damla):
			damla.emitting = false
		# çakılma (oyun tarafı: eski isabet çatlağı 3.5 * 2.4 + 10 m çatlak)
		_zone(target, 3.5 * 2.4)
		_zone(target, 10.0)
		pj.hit(c, target + Vector3.UP, 6.5, pj.inf(c, "doton_doryo_dango", 2.2, {"knock": 16.0, "launch": 6.0, "kind": "heavy", "element": "doton", "hitstop": 0.1}))
		pj.shake(0.85)
		pj.shake(1.2)
		if not v.is_empty():
			_carpma(pj, v, target, m, g, loblar, kok))
	tw.tween_interval(1.5)
	# gömülme 0.6 sn (eski: hedefin 2.5 m altına, boy yarıya); loblar A sırasıyla dağılır
	var target_kutu2 := [target]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var m_kutu3 := [m]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(u: float):
		var m_can = VFX.canli(m_kutu3)
		var target_can: Vector3 = VFX.canli(target_kutu2)
		if not is_instance_valid(m_can):
			return
		m_can.global_position = (target_can + Vector3.UP * 2.0).lerp(target_can - Vector3.UP * 2.5, u * u)
		m_can.scale = Vector3(1.0, 1.0 - 0.5 * u, 1.0)
		for lb in loblar:
			lb.set_instance_shader_parameter("sonum", clampf(u * 1.4 - 0.2, 0.0, 1.0)), 0.0, 1.0, 0.6)
	tw.tween_callback(m.queue_free)


## Eski zemin çatlağının oyun tarafı (birebir): boy destan ölçeğiyle büyür
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s := size * VFX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


## Kopma yeri: kırık dudaklı koyu çukur (zemin örtüsü yarıkta kaybolur), dışa savrulan iri parçalar, ayak altında toz
static func _kopus(pj, v: Dictionary, p: Vector3) -> void:
	var uzak := O.kamera_uzak(p)
	_cukur(v, p, 1.0, 5.0)
	O.YI.ekle(p, 2.8, O.YI.YARIK, 6.0)
	if uzak < 60.0:
		for i in (6 if uzak < 25.0 else 3):
			var a := TAU * i / 6.0 + randf_range(-0.3, 0.3)
			var dv := Vector3(cos(a), 0, sin(a))
			_firlat(v, "parca%d" % (i % 3), p + dv * 2.2 + Vector3.UP * 0.3, dv * randf_range(2.0, 4.0) + Vector3.UP * randf_range(4.0, 6.5), p.y, randf_range(0.45, 0.8))
	if uzak < 45.0:
		var tz := O.toz(20 if uzak < 20.0 else 8, 2.4, Vector3.UP, 60.0, 1.5, 4.0, TOZ)
		O.sahne().add_child(tz)
		tz.global_position = p + Vector3.UP * 0.2
		tz.get_tree().create_timer(1.5).timeout.connect(tz.queue_free)


## Çarpma: alt köşe değer, gövde dört loba ayrılır (dışa açılır, yatar, oturur); çukur, iri parçalar, toz
static func _carpma(pj, v: Dictionary, p: Vector3, m: Node3D, g: Node3D, loblar: Array, kok: MeshInstance3D) -> void:
	var uzak := O.kamera_uzak(p)
	_cukur(v, p, 1.35, 6.5)
	O.YI.ekle(p, 4.5, O.YI.YARIK, 7.0)
	O.YI.ekle(p, 8.0, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.0)
	Sfx.play("boom", p, 0.55, 0.7)
	Sfx.play("earth", p, 0.5, 0.9)
	if is_instance_valid(kok):
		var kt := kok.create_tween()
		kt.tween_method(func(u: float): kok.set_instance_shader_parameter("sonum", u), 0.0, 1.0, 0.3)
	if is_instance_valid(m):
		_ayril(_bekci(m), g, loblar)
	_parcalar(v, p, uzak)


static func _ayril(b: Node3D, g: Node3D, loblar: Array) -> void:
	var g0: Vector3 = g.rotation
	var lp: Array = []
	for lb in loblar:
		lp.append([lb.position, lb.rotation])
	var g_kutu := [g]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(b, 0.55, func(x: float):
		var g_can = VFX.canli(g_kutu)
		if not is_instance_valid(g_can):
			return
		# devrik gövde düzelir (yere oturur), loblar yarıklardan açılır ve dışa yatar
		var u := 1.0 - pow(1.0 - clampf(x / 0.35, 0.0, 1.0), 3.0)
		g_can.rotation.x = lerpf(g0.x, 0.12, u)
		g_can.position.y = -0.25 * u
		for q in loblar.size():
			var lb: MeshInstance3D = loblar[q]
			var dy: Vector3 = LOB_YON[q]
			lb.position = (lp[q][0] as Vector3) + dy * 0.5 * u + Vector3.DOWN * 0.35 * u * float(q % 2 + 1)
			lb.rotation = (lp[q][1] as Vector3) + Vector3(dy.z, 0, -dy.x) * 0.16 * u
			lb.set_instance_shader_parameter("titre", 0.06 * (1.0 - clampf(x / 0.25, 0.0, 1.0))))


static func _parcalar(v: Dictionary, p: Vector3, uzak: float) -> void:
	if uzak < 70.0:
		var n := 9 if uzak < 25.0 else (5 if uzak < 45.0 else 2)
		for i in n:
			var a := TAU * i / n + randf_range(-0.25, 0.25)
			var dv := Vector3(cos(a), 0, sin(a))
			_firlat(v, "parca%d" % (i % 3), p + dv * 2.0 + Vector3.UP * 0.6, dv * randf_range(4.0, 8.0) + Vector3.UP * randf_range(4.0, 8.0), p.y, randf_range(0.5, 1.0))
	if uzak < 50.0:
		var tz := O.toz(24 if uzak < 20.0 else 10, 3.0, Vector3.UP, 80.0, 2.5, 7.0, TOZ, true, 1.1)
		O.sahne().add_child(tz)
		tz.global_position = p + Vector3.UP * 0.3
		tz.get_tree().create_timer(1.8).timeout.connect(tz.queue_free)


## surec düğümü: kütle silinince süreç de durur (ayrı bekçi düğüm, kütlenin çocuğu)
static func _bekci(m: Node3D) -> Node3D:
	var b := Node3D.new()
	m.add_child(b)
	return b


## Yere yatık çukur: dudak 0.25 sn'de kalkar, ömrün sonunda A sırasıyla kesik kenarla kaybolur
static func _cukur(v: Dictionary, p: Vector3, s: float, omur: float) -> void:
	var ck := O.mi(v, "cukur", O.tas("T"), {}, false)
	O.sahne().add_child(ck)
	ck.global_position = p + Vector3.UP * 0.02
	ck.rotation.y = randf() * TAU
	O.surec(ck, omur, func(x: float):
		var u := clampf(x / 0.25, 0.0, 1.0)
		ck.scale = Vector3(s * (0.6 + 0.4 * u), s * u, s * (0.6 + 0.4 * u))
		ck.set_instance_shader_parameter("sonum", clampf((x - omur + 1.2) / 1.2, 0.0, 1.0)))


## Savrulan iri parça: her karede balistik, yere değince kısa sekip oturur, sonra kaybolur (fizik gövdesi yok)
static func _firlat(v: Dictionary, ad: String, p0: Vector3, v0: Vector3, yer: float, olcek: float) -> void:
	var c := O.mi(v, ad, O.tas("T"))
	O.sahne().add_child(c)
	c.global_position = p0
	c.scale = Vector3.ONE * olcek
	c.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	var don := Vector3(randf_range(-6, 6), randf_range(-4, 4), randf_range(-6, 6))
	var s := {"p": p0, "v": v0, "dur": false, "t": 0.0}
	var omur := randf_range(2.2, 3.0)
	O.surec(c, omur, func(x: float):
		var dt: float = x - float(s["t"])
		s["t"] = x
		if not s["dur"]:
			var vv: Vector3 = s["v"]
			vv.y -= 18.0 * dt
			var pp: Vector3 = s["p"] + vv * dt
			if pp.y < yer + 0.15 * olcek and vv.y < 0.0:
				pp.y = yer + 0.15 * olcek
				vv = Vector3(vv.x * 0.35, -vv.y * 0.25, vv.z * 0.35)
				if absf(vv.y) < 1.0:
					s["dur"] = true
			s["v"] = vv
			s["p"] = pp
			c.global_position = pp
			c.rotation += don * dt
		if x > omur - 0.5:
			c.set_instance_shader_parameter("sonum", (x - omur + 0.5) / 0.5))
