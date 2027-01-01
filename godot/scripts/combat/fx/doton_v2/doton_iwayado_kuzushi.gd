extends RefCounted
## Doton: Iwayado Kuzushi v2 (Doton rehberi kart 020, palet T): farklı açılardan sıkıştıran kaya kümesi.
## Oynanış eskisiyle birebir (DotonFXB.iwayado_kuzushi): hedef 22 m; varsa bağ 3.0 sn, 0.75 sn'de sarsıntı 0.5, 2.9 sn'de (atan
## yaşıyorsa) hedef yaşıyorsa 1.6 m içine hasar 2.2 (itme 4, ağır, vuruş duraklaması 0.12) + toprak sesi. Meşguliyet yok (eskisi gibi).
## Görsel: plan/blender/doton/v2/doton_iwayado_kuzushi.py → data/fx_doton_iwayado_kuzushi.bin.
##   0.00-0.30 hedefin çevresinde dağınık kama başları yerden belirir (yedi kama, dört ayrı biçim, farklı boy / açı)
##   0.30-0.75 kamalar yükselip hedefe eğilir; aralarında düzensiz üçgen gölge boşlukları; tabanda halka çatlak; 0.75'te oturur
##   2.90      sıkışma: kamalar içe çöker, çakışan başlar kırılır (parçalar düşer), tepeden DAR toz çıkışı
##   sonra     kamalar toprağa geri iner. Hedef ölür ya da bağdan erken kurtulursa küme o an açılıp gömülür (vuruş zamanı değişmez).

const ID := "doton_iwayado_kuzushi"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const D := preload("res://scripts/combat/fx/doton_v2/d1724_ortak.gd")
## [açı (rad), varyant, yarıçap, eğim (derece), boy]
const KUME := [[0.0, 0, 1.7, 21.0, 3.0], [0.9, 1, 1.95, 18.0, 3.4], [1.85, 2, 1.6, 24.0, 2.6], [2.75, 3, 1.85, 20.0, 3.1],
	[3.6, 0, 1.75, 23.0, 3.0], [4.4, 2, 2.0, 17.0, 2.6], [5.35, 1, 1.65, 22.0, 3.4]]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt24 = pj.tg(c, t, 24.0)
	var tt = pj.tg(c, t, 22.0)
	if tt != null:
		var p = pj.gp(tt.global_position)
		pj.st(tt, "bind", 3.0)
		_kume(pj, v, p, tt)
		pj.after(0.75, func():
			pj.shake(0.5))
		pj.after(2.9, func():
			if pj.live(tt):
				pj.hit(c, tt.global_position + Vector3.UP, 1.6, pj.inf(c, ID, 2.2, {"knock": 4.0, "kind": "heavy", "hitstop": 0.12}))
			Sfx.play("earth", p, 0.6))
	if tt24:
		# eski: 0.4 sn'de hedefin üstünden ince kırıntı serpintisi (yalnız görsel)
		pj.after(0.4, func():
			if pj.live(tt24):
				var q: Vector3 = tt24.global_position
				D.toz(q + Vector3.UP * 3.0, 14, 1.2, Vector3.DOWN, 50.0, 1.0, 3.0, "T", 0.9, O.kamera_uzak(q), -9.0))


static func _kume(pj, v: Dictionary, p: Vector3, tt: Node3D) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var uzak := O.kamera_uzak(p)
	var tas := O.tas("T")
	var don := randf() * TAU
	var kamalar := []
	for i in KUME.size():
		var K: Array = KUME[i]
		var a: float = K[0] + don + randf_range(-0.12, 0.12)
		var r: float = K[2] * randf_range(0.95, 1.05)
		var yer := p + Vector3(cos(a), 0, -sin(a)) * r
		var h := Node3D.new()
		kok.add_child(h)
		h.position = Vector3(cos(a) * r, Game.jutsu_floor_at(yer + Vector3.UP).y - p.y, -sin(a) * r)
		var m := O.mi(v, "tas_kama_%d" % int(K[1]), tas)
		h.add_child(m)
		h.visible = false
		# yaw: yerel +X dışa (Blender iç yüz -X merkeze), eğim yerel Z çevresinde (-Z Godot = Blender +Y)
		kamalar.append({"h": h, "m": m, "yaw": a, "eg": deg_to_rad(K[3]) * randf_range(0.92, 1.08), "boy": K[4], "bas": i * 0.035, "pos": h.position})
	var ck := D.yer_mi(v, "catlak", D.yer_mat("T", p, 3.0), 3.5)
	ck.rotation.y = don
	ck.set_instance_shader_parameter("sonum", 1.0)
	kok.add_child(ck)
	var dur := {"ezildi": false, "erken": -1.0, "bagli": false, "toz": false}
	var tt_k := [tt]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	O.surec(kok, 3.9, func(x: float):
		var tt_g: Node3D = VFX.canli(tt_k)
		# erken kurtulma / ölüm: o an açılıp gömülür (yalnız görsel; vuruş zamanı eskisi gibi)
		if dur["erken"] < 0.0 and x < 2.9 and x > 0.12:
			var bag: bool = tt_g != null and is_instance_valid(tt_g) and tt_g.has_method("has_status") and tt_g.has_status("bind")
			if bag:
				dur["bagli"] = true
			if not pj.live(tt_g) or (dur["bagli"] and not bag):
				dur["erken"] = x
		var bit: float = dur["erken"] if dur["erken"] >= 0.0 else 2.9
		var ezil := D.ss(2.9, 3.04, x) if dur["erken"] < 0.0 else 0.0
		var in_ := D.ss(bit + (0.15 if dur["erken"] < 0.0 else 0.0), bit + 0.75, x)
		for e in kamalar:
			var h = e["h"]
			var b: float = e["bas"]
			var boy: float = e["boy"]
			h.visible = x > b
			# baş belirir (0.5 m) → tam yükselir
			var cik := 0.5 * D.ss(b, b + 0.2, x) + (boy - 0.5) * D.geri(b + 0.3, b + 0.6, x, 1.0)
			var y := -boy + cik - 0.35 * ezil - (boy + 0.4) * in_
			h.position = (e["pos"] as Vector3) + Vector3.UP * y
			var eg: float = e["eg"] * D.ss(b + 0.32, b + 0.7, x) + deg_to_rad(8.0) * ezil
			h.basis = Basis(Vector3.UP, e["yaw"]) * Basis(Vector3(0, 0, 1), eg)
			var m = e["m"]
			var titre := 0.03 * (1.0 - D.ss(0.7, 0.85, x)) * D.ss(0.3, 0.4, x) + 0.04 * ezil * (1.0 - D.ss(3.0, 3.2, x))
			titre += 0.008 * maxf(0.0, sin(x * 9.0 + b * 30.0)) * float(x > 1.0 and x < bit)   # gergin çatırtı
			m.set_instance_shader_parameter("titre", titre)
			m.set_instance_shader_parameter("sonum", D.ss(bit + 0.45, bit + 0.85, x))
		ck.set_instance_shader_parameter("sonum", 1.0 - D.ss(0.35, 0.55, x) + D.ss(bit + 0.5, bit + 0.95, x))
		if x >= 2.9 and dur["erken"] < 0.0 and not dur["ezildi"]:
			dur["ezildi"] = true
			_ez(v, tas, p, uzak, kamalar)
		if x > 0.4 and not dur["toz"]:
			dur["toz"] = true
			D.toz(p + Vector3.UP * 0.15, 16, 1.8, Vector3.UP, 60.0, 1.5, 3.0, "T", 0.7, uzak)
			Sfx.play("land", p, 0.6, 0.7))
	Sfx.play("earth", p, 0.75, 0.5)


## sıkışma: çakışan başlar kırılır, parçalar düşer; tepeden dar toz çıkışı
static func _ez(v: Dictionary, tas: Material, p: Vector3, uzak: float, kamalar: Array) -> void:
	Sfx.play("hit_heavy", p, 0.6, 0.8)
	if uzak < 50.0:
		for i in 6:
			var e: Dictionary = kamalar[(i * 2) % kamalar.size()]
			var a: float = e["yaw"]
			var bas := p + Vector3(cos(a) * 0.5, 2.3, -sin(a) * 0.5)
			D.parca(v, "tas_kirik_%d" % (i % 3), tas, bas, Vector3(cos(a), 0.0, -sin(a)) * randf_range(2.0, 4.0) + Vector3.UP * randf_range(2.0, 4.0), randf_range(0.6, 1.0), 1.1)
	D.toz(p + Vector3.UP * 2.6, 22, 0.25, Vector3.UP, 12.0, 4.0, 8.0, "T", 0.9, uzak)
