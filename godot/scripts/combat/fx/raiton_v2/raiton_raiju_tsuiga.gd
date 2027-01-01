extends RefCounted
## 031 Raiton: Raijū Tsuiga v2 (Raiton rehberi kart 031, palet D): iz süren tek yıldırım tazısı.
## Oynanış eskisiyle birebir (raiton_g1.raiju_tsuiga): menzil 26, meşguliyet 0.6, 0.2 sn sonra yerden 0.7 m yukarıdan çıkış, hız 24,
## güdüm (dönüş 4.0), ömür 2.0, yarıçap 0.8, hasar 1.1 (geri itme 10, ağır, sersemletme 0.8), çarpınca ıslak zemin şoku 1.2.
## Görsel: plan/blender/raiton/v2/raiton_raiju_tsuiga.py → data/fx_raiton_raiju_tsuiga.bin. Kapalı koyu gövde + kısmi damarlar;
## öndeki kümeden önce burun / kulaklar belirir, dörtnala koşar (ön-arka bacaklar farklı fazda), baş hedefe döner ve gövde onu izler,
## kuyruk kalçayı gecikmeli izler; çene kapanınca sırt hattı öne boşalır. Tazı mermiden ayrı kök: yönü gerçek hızdan, ikinci hareket kodu yok.

const ID := "raiton_raiju_tsuiga"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const A := preload("res://scripts/combat/fx/raiton_v2/r3140_arac.gd")
const RENK := ["2C6CC0", "143E80", "081A3C"]   # koyu canlı form: ışık alan / ana / gölge
## Blender eklem noktaları (Godot ekseni: x, z, -y)
const OMUZ := Vector3(0, 0.78, -0.22)
const KALCA := Vector3(0, 0.80, 0.66)
const BOYUN := Vector3(0, 0.92, -0.36)
const CENE := Vector3(0, 0.08, -0.34)      # boyuna göre
const KUYRUK := Vector3(0, 0.86, 0.90)
const DIRSEK := Vector3(0, -0.36, 0.04)    # omuza göre
const DIZ := Vector3(0, -0.30, -0.12)      # kalçaya göre
const ADIM := 4.4                          # sıçrama boyu (m): hızdan koşu frekansı


## Mühürsüz: elde yük yok; teknik salınımda başlar (eski ile aynı)
static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 26.0)
	pj.busy(c, 0.6)
	# hazırlık: öndeki elektrik kümesi (burnun çıkacağı yerde) 0.2 sn toplanır
	var g_on: Vector3 = pj.gp(c.global_position + c.face_dir() * 1.0)
	var kume := A.kanal(v, "olusum", "D", {"yuru": 0.0, "guc": 0.3, "titre": 0.05, "sik": 24.0})
	O.sahne().add_child(kume)
	kume.global_position = g_on + Vector3.UP * 1.0 - c.face_dir() * 0.15
	kume.look_at(kume.global_position + c.face_dir(), Vector3.UP)
	O.surec(kume, 0.32, func(x: float):
		var u := clampf(x / 0.2, 0.0, 1.0)
		kume.scale = Vector3.ONE * lerpf(1.4, 0.55, u)
		kume.set_instance_shader_parameter("yuru", u * 1.3)
		kume.set_instance_shader_parameter("guc", 0.3 + 0.7 * u)
		kume.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.12, 0.0, 1.0)))
	Sfx.play("rai_kaminari_topla", g_on, 1.4, 0.5)
	var tut := {"c": c, "t": tt}   # gecikmeli işte düğüm yakalanmaz (silinmiş yakalama hatası): tutucu + geçerlilik denetimi
	pj.after(0.2, func():
		_cik(pj, v, tut))
	Sfx.play("chidori", c.global_position, 1.2)


## 0.2 sn: tazı yerden çıkar (eski çıkış satırları birebir)
static func _cik(pj, v: Dictionary, tut: Dictionary) -> void:
	var c: Node3D = tut["c"] if is_instance_valid(tut["c"]) else null
	var tt: Node3D = tut["t"] if is_instance_valid(tut["t"]) else null
	if c == null or not pj.live(c):
		return
	var g0: Vector3 = pj.gp(c.global_position + c.face_dir() * 1.0)
	var from: Vector3 = g0 + Vector3.UP * 0.7
	var dir: Vector3 = _yassi(pj.aim_at(c, tt, from))
	var taz := _tazi(v)
	O.sahne().add_child(taz["kok"])
	(taz["kok"] as Node3D).global_transform = Transform3D(Basis.looking_at(dir, Vector3.UP), g0)
	var durum := {"pr": null, "bitti": false, "faz": 0.0, "yaw": atan2(-dir.x, -dir.z), "y": g0.y, "acil": 0.0, "pati": 0.0, "pi": 0,
		"olc": clampf(sqrt(maxf(1.0, float(VFX.yog))), 1.0, 1.6)}   # basılı tutulan teknik: tazı da büyür (vuruş yarıçapı √yoğurma)
	var pr = pj.shot(c, from, dir, 24.0, null, pj.inf(c, ID, 1.1, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.8}), tt, false, 2.0, func(p, h):
		_carp(pj, v, taz, durum, p, h))
	pr.homing_turn = 4.0
	pr.radius = 0.8
	durum["pr"] = weakref(pr)
	durum["hedef"] = weakref(tt) if tt else null
	O.surec(taz["kok"], 6.0, func(x: float):
		_kos(pj, v, taz, durum, x))
	Sfx.play("growl", from, 1.6, 0.55)


static func _yassi(d: Vector3) -> Vector3:
	var f := Vector3(d.x, 0.0, d.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


## Tazının parçaları: kök (yerde) → gövde düğümü (sıçrama / eğilme) → baş, çene, kuyruk, dört bacak (iki eklemli)
static func _tazi(v: Dictionary) -> Dictionary:
	var kok := Node3D.new()
	var gv := Node3D.new()
	kok.add_child(gv)
	var parca: Array = []   # [MeshInstance3D, gövde mi (sonum tas) / kanal]
	var ekle := func(ust: Node3D, ad: String, kanal_ad: String) -> void:
		var g := A.govde(v, ad, RENK, 1.0)
		ust.add_child(g)
		parca.append([g, true])
		if kanal_ad != "":
			var k := A.kanal(v, kanal_ad, "D", {"yuru": 0.0, "titre": 0.012, "sik": 20.0})
			ust.add_child(k)
			parca.append([k, false])
	ekle.call(gv, "govde", "damar_govde")
	var yele := A.kanal(v, "yele", "D", {"yuru": 0.0, "titre": 0.03, "sik": 26.0, "guc": 0.8})
	gv.add_child(yele)
	parca.append([yele, false])
	var bas := Node3D.new()
	bas.position = BOYUN
	gv.add_child(bas)
	ekle.call(bas, "bas", "damar_bas")
	var cene := Node3D.new()
	cene.position = CENE
	bas.add_child(cene)
	ekle.call(cene, "cene", "damar_cene")
	var kuy := Node3D.new()
	kuy.position = KUYRUK
	gv.add_child(kuy)
	ekle.call(kuy, "kuyruk", "kuyruk_damar")
	var bacak: Array = []   # [üst düğüm, alt düğüm, ön mü, faz kayması]
	for on in [true, false]:
		for sx in [-1.0, 1.0]:
			var ust := Node3D.new()
			ust.position = (OMUZ if on else KALCA) + Vector3(sx * (0.13 if on else 0.14), 0, 0)
			gv.add_child(ust)
			ekle.call(ust, "on_ust" if on else "arka_ust", "damar_on_ust" if on else "damar_arka_ust")
			var alt := Node3D.new()
			alt.position = DIRSEK if on else DIZ
			ust.add_child(alt)
			ekle.call(alt, "on_alt" if on else "arka_alt", "damar_on_alt" if on else "damar_arka_alt")
			# dönel dörtnala: ön çift ile arka çift yarım tur ayrık, çift içinde 0.1 tur
			bacak.append([ust, alt, on, (0.0 if on else 0.5) + (0.1 if sx > 0.0 else 0.0)])
	# gece mavi ışığı (gövdenin bir yanına, en çok 4)
	var l := O.isik(gv, 1.4, 4.5, Color(0.45, 0.8, 1.0))
	if l:
		l.position = Vector3(0.6, 1.3, -0.3)
	return {"kok": kok, "gv": gv, "bas": bas, "cene": cene, "kuy": kuy, "bacak": bacak, "parca": parca, "isik": l}


## Her kare: köke mermi konumu (yerde ise zemin), yön gerçek hızdan; dörtnala bacaklar, sıçrama, baş hedefe, kuyruk gecikmeli
static func _kos(pj, v: Dictionary, taz: Dictionary, d: Dictionary, x: float) -> void:
	if d["bitti"]:
		return
	var kok = taz["kok"]
	var dt: float = clampf(x - float(d.get("x0", 0.0)), 0.0, 0.1)
	d["x0"] = x
	var prw = d["pr"]
	var pr = prw.get_ref() if prw else null
	if pr == null or pr.is_queued_for_deletion():
		if not d["bitti"]:   # isabetsiz söndü (ömür bitti): olduğu yerde çözülür
			_coz(taz, d, 0.25)
		return
	# belirme: gövde önden arkaya (A), damarlar kökten uca, 0.14 sn
	var ac: float = minf(1.0, float(d["acil"]) + dt / 0.14)
	d["acil"] = ac
	for e in taz["parca"]:
		if e[1]:
			(e[0] as MeshInstance3D).set_instance_shader_parameter("sonum", 1.0 - ac)
		else:
			(e[0] as MeshInstance3D).set_instance_shader_parameter("yuru", ac * 1.2)
	var p: Vector3 = pr.global_position
	var hz: Vector3 = pr.vel
	var yz: float = pj.gp(p).y
	var ty: float = yz if p.y - yz < 1.6 else p.y - 0.7
	d["y"] = lerpf(float(d["y"]), ty, minf(1.0, dt * 18.0))
	var vy := _yassi(hz)
	var yaw_hedef := atan2(-vy.x, -vy.z)
	var yaw_once: float = d["yaw"]
	var fark := wrapf(yaw_hedef - yaw_once, -PI, PI)
	var yaw: float = yaw_once + fark * minf(1.0, dt * 14.0)   # ince bel başı izler (biraz gecikmeli)
	d["yaw"] = yaw
	kok.global_transform = Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * float(d["olc"])), Vector3(p.x, float(d["y"]), p.z))
	# dörtnala: hızdan frekans; sıçrama ve gövde eğimi
	var hiz := Vector2(hz.x, hz.z).length()
	d["faz"] = float(d["faz"]) + dt * hiz / ADIM
	var f: float = d["faz"]
	var gv = taz["gv"]
	gv.position = Vector3(0, 0.07 * absf(sin(f * TAU)), 0)
	gv.rotation = Vector3(0.07 * sin(f * TAU + 1.2), 0, -fark * 0.25)   # virajda içe yatar
	for b in taz["bacak"]:
		var u: float = (f + float(b[3])) * TAU
		var s := sin(u)
		var cc := cos(u)
		var ust: Node3D = b[0]
		var alt: Node3D = b[1]
		if b[2]:   # ön: ileri uzanır, geri dönüşte bilek geri katlanır
			ust.rotation.x = 0.7 * s
			alt.rotation.x = -1.1 * maxf(0.0, cc) * (0.5 + 0.5 * maxf(0.0, -s))
		else:      # arka: itişte uzar, dönüşte diz öne katlanır
			ust.rotation.x = 0.6 * s - 0.1
			alt.rotation.x = 0.9 * maxf(0.0, cc)
	# baş hedefe döner (gövdeden kopmaz: en çok 0.45 rad), çene açık koşar
	var bas = taz["bas"]
	var hedef = d["hedef"].get_ref() if d.get("hedef") else null
	var by := 0.0
	if hedef and is_instance_valid(hedef):
		var th := _yassi(hedef.global_position - p)
		by = clampf(wrapf(atan2(-th.x, -th.z) - yaw, -PI, PI), -0.45, 0.45)
	bas.rotation = Vector3(-0.05 * sin(f * TAU + 2.0), lerpf(bas.rotation.y, by, minf(1.0, dt * 20.0)), 0)
	(taz["cene"] as Node3D).rotation.x = -0.28 - 0.08 * sin(f * TAU * 2.0)
	# kuyruk kalçanın dönüşünü gecikmeli izler
	var kuy = taz["kuy"]
	kuy.rotation = Vector3(0.18 * sin(f * TAU - 1.3) + 0.1, lerpf(kuy.rotation.y, -fark * 1.2, minf(1.0, dt * 6.0)), 0)
	# basan patiler: yerde kısa yanık izi (eski 0.14 sn aralık), taşta kıvılcım
	d["pati"] = float(d["pati"]) + dt
	if float(d["pati"]) > 0.14 and p.y - yz < 1.6 and O.kamera_uzak(p) < 50.0:
		d["pati"] = 0.0
		d["pi"] = int(d["pi"]) + 1
		var yan := vy.cross(Vector3.UP) * (0.2 if int(d["pi"]) % 2 == 0 else -0.2)
		var at := Vector3(p.x, yz, p.z) + yan
		A.yanik(v, "pati", at, 0.42, 2.5, yaw)
		if int(d["pi"]) % 3 == 0:
			A.kivilcim(at + Vector3.UP * 0.05, 4, Vector3.UP - vy * 0.6, 50.0, 1.5, 4.0, ["D6FFFF", "40C9EF"])
			Sfx.play("step", at, 1.6, 0.35)
	var l = taz["isik"]
	if l and is_instance_valid(l):
		l.light_energy = 1.2 + 0.5 * absf(sin(x * 31.0))


## Isabet: çene kapanır, sırt hattı öne boşalır, gövde arkadan öne çözülür; yerde kollar + Lichtenberg yanığı (eski: 6.6 m iz, ışık 5 / 10 m)
static func _carp(pj, v: Dictionary, taz: Dictionary, d: Dictionary, p: Vector3, h) -> void:
	if d["bitti"]:
		return
	var kok = taz["kok"]
	if not is_instance_valid(kok):
		return
	var g: Vector3 = pj.gp(p)
	var ileri = -kok.global_basis.z
	(taz["cene"] as Node3D).create_tween().tween_property(taz["cene"], "rotation:x", 0.06, 0.05)
	var bo := A.kanal(v, "bosalma", "D", {"yuru": 0.0, "titre": 0.05, "sik": 22.0})
	O.sahne().add_child(bo)
	bo.global_transform = Transform3D(Basis.looking_at(ileri, Vector3.UP), Vector3(p.x, kok.global_position.y - 0.05, p.z) - ileri * 0.2)
	O.surec(bo, 0.45, func(x: float):
		bo.set_instance_shader_parameter("yuru", clampf(x / 0.07, 0.0, 1.0) * 1.2)
		bo.set_instance_shader_parameter("guc", 1.0 - 0.5 * clampf((x - 0.1) / 0.3, 0.0, 1.0))
		bo.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.37, 0.0, 1.0)))
	_coz(taz, d, 0.3)
	var yerde: bool = p.y - g.y < 2.5
	if p.y - g.y < 2.0:
		var yk := A.kanal(v, "yer_kol", "D", {"yuru": 0.0, "titre": 0.03})
		O.sahne().add_child(yk)
		yk.global_position = g
		yk.rotation.y = randf() * TAU
		yk.scale = Vector3.ONE * clampf(float(VFX.yog), 1.0, 2.0)
		O.surec(yk, 0.6, func(x: float):
			yk.set_instance_shader_parameter("yuru", clampf(x / 0.08, 0.0, 1.0) * 1.2)
			yk.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.48, 0.0, 1.0)))
	if yerde:
		A.yanik(v, "yanik", g, 6.6 * VFX.yog, 7.0)
		O.YI.ekle(g, 2.6 * VFX.yog, O.YI.YANIK, 7.0)
	A.isik(p, 5.0, 10.0, 0.35)
	A.kivilcim(p, 14, Vector3.UP + ileri, 75.0, 3.0, 9.0, ["D6FFFF", "40C9EF"])
	RaitonLib.wet_shock(p, 1.2)
	if h is Node3D and h.has_method("take_hit") and is_instance_valid(h):   # hedef üstünde kısa çıtırtı (0.8 sn, gövdeyle gider)
		var hk := A.kanal(v, "olusum", "D", {"titre": 0.06, "sik": 30.0})
		h.add_child(hk)
		var boy: float = float(h.get("height")) if h.get("height") != null else 1.8
		hk.position = Vector3(0, boy * 0.55, 0)
		hk.scale = Vector3.ONE * boy / 1.8 * 1.3
		O.surec(hk, 0.8, func(x: float):
			hk.rotation.y = x * 9.0
			hk.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.5, 0.0, 1.0)))
	Sfx.play("bite", p, 1.3, 0.8)
	Sfx.play("rai_eda_vurus", p, 1.1, 0.9)


## Gövde arkadan öne (A sırası), damarlar ince lif önce çözülür; sonra kök silinir
static func _coz(taz: Dictionary, d: Dictionary, sure: float) -> void:
	if d["bitti"]:
		return
	d["bitti"] = true
	var kok = taz["kok"]
	if not is_instance_valid(kok):
		return
	var parca: Array = taz["parca"]
	var tw = kok.create_tween()
	tw.tween_method(func(x: float):
		for e in parca:
			if is_instance_valid(e[0]):
				(e[0] as MeshInstance3D).set_instance_shader_parameter("sonum", x), 0.0, 1.0, sure)
	tw.tween_callback(kok.queue_free)
