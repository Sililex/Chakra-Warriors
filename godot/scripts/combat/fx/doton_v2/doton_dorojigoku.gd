extends RefCounted
## Doton: Dorojigoku v2 (Doton rehberi kart 037, palet M): merkezi açık koyu toprak hunisi; hedef boğazda beline kadar tutulur.
## Oynanış eskisiyle birebir (DotonFXB.dorojigoku): menzil 18, meşguliyet 0.7, hedef yoksa çıkış; hedefin ayağında yarık bölgesi (1.4,
## destan ölçekli), hapis 3.5 sn + hasar 0.4 (itmesiz), "Toprağa hapsoldu!" yazısı; 3.45 sn'de ikinci yarık bölgesi (1.0), 3.85'te biter.
## Görsel (plan/blender/doton/v2/doton_dorojigoku.py): hazırlıkta dıştan içe kıvrılan iki koyu oluk çizilir (0-0.15 sn), üç halka sırtı
## yükselir; halkalar içe doğru hızlanarak döner, çakıllar çeperde dönüp boğazda kaybolur, yaka hedefin bacaklarını sarar. Bitişte halka
## sırtları alttan (boğazdan) başlayarak düzleşir, yaka toprağa çekilir; geride yalnız sönen yarık izi kalır (yeni tetik gibi durmaz).

const ID := "doton_dorojigoku"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const VX = preload("res://scripts/combat/vfx.gd")   # yalnız destan ölçeği (epic) okunur


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.7)
	if tt == null:
		return
	var at: Vector3 = pj.gp(tt.global_position)
	_burst_zone(at, 1.4)
	var v := O.yukle(ID)
	if not v.is_empty():
		_huni(pj, v, at, tt)
	else:
		var k := Node3D.new()   # model yoksa da ikinci yarık bölgesi eski zamanında
		O.sahne().add_child(k)
		k.create_tween().tween_callback(func():
			_burst_zone(at, 1.0)
			k.queue_free()).set_delay(3.45)
	pj.st(tt, "bind", 3.5)
	tt.take_hit(pj.inf(c, "doton_dorojigoku", 0.4, {"knock": 0.0, "kind": "light", "element": "doton"}))
	Combat.popup_text(at + Vector3.UP * 2.2, "Toprağa hapsoldu!", Color(0.55, 0.42, 0.3).lightened(0.3))
	Sfx.play("earth", at, 0.9)
	Sfx.play("water", at, 0.45, 0.6)   # derinleşen emiş


## Eski yarık bölgesi (DotonFXB._burst_zone / _zone birebir: 2.2 * s * destan ölçeği)
static func _burst_zone(pos: Vector3, s: float) -> void:
	var size := 2.2 * s * VX.epic
	if size >= 1.5:
		GroundFX.add(pos, "cracked", size * 0.6, clampf(6.0, 3.0, 5.0))


## Zemine oturtma: üç noktadan eğim (huni yamaçta yatay kalıp havada asılmaz)
static func _egim(pj, at: Vector3) -> Basis:
	var a: Vector3 = pj.gp(at + Vector3(2.0, 0, 0))
	var b: Vector3 = pj.gp(at + Vector3(-1.0, 0, 1.73))
	var cc: Vector3 = pj.gp(at + Vector3(-1.0, 0, -1.73))
	var n := (b - a).cross(cc - a)
	n = n.normalized() if n.length() > 0.01 else Vector3.UP
	if n.y < 0.0:
		n = -n
	if n.y < 0.75:   # çok dik yamaçta yatay kal
		n = Vector3.UP
	var x := Vector3.FORWARD.cross(n).normalized()
	return Basis(x, n, x.cross(n).normalized())


static func _huni(pj, v: Dictionary, at: Vector3, tt: Node3D) -> void:
	var M := O.camur("M", 1.0)
	var uzak := O.kamera_uzak(at)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.global_basis = _egim(pj, at)
	var halkalar := []
	for i in 3:
		var h := O.mi(v, "camur_halka%d" % i, M, {"akis": 1.2, "dalga": 0.03}, false)
		var dn := Node3D.new()
		kok.add_child(dn)
		dn.add_child(h)
		dn.rotation.y = randf() * TAU
		dn.scale = Vector3(1.0, 0.02, 1.0)
		halkalar.append([dn, h, [2.4, 1.5, 0.8][i]])   # içteki halka daha hızlı döner (rad/sn)
	var bogaz := O.mi(v, "camur_bogaz", M, {"dalga": 0.0}, false)
	kok.add_child(bogaz)
	var oluk_d := Node3D.new()
	kok.add_child(oluk_d)
	var oluk := O.mi(v, "camur_oluk", M, {"dalga": 0.0, "sonum": 1.0}, false)
	oluk_d.add_child(oluk)
	var yaka := O.mi(v, "camur_yaka", M, {"akis": 1.5, "dalga": 0.04, "sark": 0.0}, uzak < 30.0)
	kok.add_child(yaka)   # kökle birlikte silinir (sonradan çalışan süreç silinmiş düğüm tutmaz)
	yaka.global_position = at - Vector3.UP * 1.2
	yaka.rotation.y = randf() * TAU
	yaka.scale = Vector3(1.35, 0.42, 1.35)   # alçak dudak: ortası açık koyu huni okunsun, koni gibi yükselmesin
	var cakil := []
	var st := {"px": 0.0, "son": false, "sp": 0.0}
	O.YI.ekle(at, 2.3, O.YI.YARIK, 4.2)
	var yaka_kutu := [yaka]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(kok, 3.85, func(x: float):
		var yaka_can = VFX.canli(yaka_kutu)
		var dt: float = x - st["px"]
		st["px"] = x
		# hazırlık: oluklar dıştan içe çizilir (0-0.15), halkalar 0.05-0.3 kabarır
		oluk.set_instance_shader_parameter("sonum", 1.0 - clampf(x / 0.15, 0.0, 1.0))
		for i in halkalar.size():
			var e: Array = halkalar[i]
			var dn: Node3D = e[0]
			var h: MeshInstance3D = e[1]
			var u := clampf((x - 0.05 - (2 - i) * 0.04) / 0.22, 0.0, 1.0)
			var ue := 1.0 + 2.0 * pow(u - 1.0, 3.0) + 1.0 * pow(u - 1.0, 2.0)
			# bitiş: alttan başlayarak düzleşme (boğaz 3.45, orta 3.55, dış 3.65; her biri 0.2 sn)
			var b := clampf((x - 3.45 - i * 0.1) / 0.2, 0.0, 1.0)
			dn.scale = Vector3(1.0, maxf(0.02, ue * (1.0 - b)), 1.0)
			dn.rotation.y += float(e[2]) * dt * (1.0 - b)
			h.set_instance_shader_parameter("sonum", b)
		oluk_d.rotation.y += 1.9 * dt
		var bs := clampf((x - 3.45) / 0.2, 0.0, 1.0)
		bogaz.set_instance_shader_parameter("sonum", bs)
		oluk.set_instance_shader_parameter("sonum", maxf(oluk.get_instance_shader_parameter("sonum"), bs))
		# yaka: 0.25 sn'de yükselir (hafif aşar), 3.45'ten 0.4 sn'de toprağa çekilir
		if is_instance_valid(yaka_can):
			var yu := clampf(x / 0.25, 0.0, 1.0)
			var ye := 1.0 + 2.2 * pow(yu - 1.0, 3.0) + 1.2 * pow(yu - 1.0, 2.0)
			var yd := clampf((x - 3.45) / 0.4, 0.0, 1.0)
			yaka_can.global_position = at - Vector3.UP * (1.2 * (1.0 - ye) + 1.3 * yd * yd)
			yaka_can.set_instance_shader_parameter("sark", 0.06 * clampf((x - 0.3) / 1.5, 0.0, 1.0))
			yaka_can.set_instance_shader_parameter("sonum", yd * 0.8)
		# çakıllar: her 0.4 sn'de üç tane çeperden girer, spiral çizerek boğaza iner, kaybolur (eski 3.2 sn / 0.4 aralık)
		st["sp"] += dt
		if st["sp"] >= 0.4 and x < 3.2 and uzak < 45.0:
			st["sp"] = 0.0
			for j in (3 if uzak < 20.0 else 1):
				var ck := O.mi(v, "tas_cakil%d" % j, O.tas("T"), {}, false)
				kok.add_child(ck)
				cakil.append([ck, randf() * TAU, 0.0, randf_range(0.8, 1.3)])
		for e in cakil:
			var ck = e[0]
			if not is_instance_valid(ck):
				continue
			e[2] += dt / 1.1
			var u: float = e[2]
			var r := 2.2 * (1.0 - u) + 0.35 * u
			var a: float = e[1] + u * 5.0
			ck.position = Vector3(cos(a) * r, 0.36 * (1.0 - u) * (1.0 - u) + 0.04, sin(a) * r)
			ck.rotation += Vector3(6.0, 4.0, 0) * dt
			ck.scale = Vector3.ONE * float(e[3]) * (1.0 - clampf((u - 0.8) / 0.2, 0.0, 1.0))
			if u >= 1.0:
				ck.queue_free()
		if x >= 3.45 and not st["son"]:
			st["son"] = true
			_burst_zone(at, 1.0)
			if uzak < 40.0:
				var tz := O.toz(10 if uzak < 18.0 else 4, 1.2, Vector3.UP, 50.0, 1.0, 2.6, ["AE8052", "5A4030"], true, 0.6)
				O.sahne().add_child(tz)
				tz.global_position = at + Vector3.UP * 0.2
				tz.emitting = true
				tz.get_tree().create_timer(0.9).timeout.connect(tz.queue_free)
		pass)
