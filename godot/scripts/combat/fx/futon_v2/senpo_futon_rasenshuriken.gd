extends RefCounted
## Senpō: Fūton Rasenshuriken v2 (Fūton rehberi kart 052): uçuşta büyüyen sennin diski.
## Oynanış eskisiyle birebir (futon_fx_e.senpo_futon_rasenshuriken): meşguliyet 1.3, hedef 40 m, başın 2.4 m üstü + 0.6 m önü,
## 0.7 sn sonra mermi (hız 22, güdümlü, dönüş 2.5, ömür 2.6, yarıçap 1.6, çarpan 1.4, savurma 6, ağır); çarpınca 1.6 sn boyunca
## 0.2 sn'de bir 8 m kesme (çarpan 0.45, kanama 2), sarsıntı 1.4; rüzgâr yanan zemini büyütür, yarık zemin (eski _ground formülü).
## Görsel: plan/blender/futon/v2/senpo_futon_rasenshuriken.py → data/fx_senpo_futon_rasenshuriken.bin.
## Hazırlık 0-0.7 sn: turuncu doğa sarmalları içe sarar, küçük disk döner (elde tam boy yok). Uçuşta disk 0.55 → 1.8 kesintisiz büyür;
## iz (turuncu sarmallar) ayrı kökte, mermiyi gecikmeli izler, erken çarpmada son noktada söner. Temasta dik katmanlar açılır,
## üç eğik düzlemdeki ince kesikler dönen küreye dönüşür, çekirdek ortada durur.

const ID := "senpo_futon_rasenshuriken"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const CEK := ["E0FCFF", "B6F0FB", "65CCED", "3E9BD0", "236AA3", "173F6A"]
const DON := 11.0   # disk dönüşü rad/sn: 60 kare/sn'de kare başı ~10° (4 kanatlı diskte geriye dönüyor görünmez)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.3)
	var tt = pj.tg(c, t, 40.0)
	var over = c.global_position + Vector3.UP * 2.4 + c.face_dir() * 0.6
	var tut := {"hz": null}   # gecikmeli işlev düğümü doğrudan yakalamaz (silinmiş yakalama hatası)
	if not v.is_empty():
		tut["hz"] = _hazirlik(v, over)
	pj.after(0.7, func():
		if is_instance_valid(tut["hz"]):
			tut["hz"].queue_free()
		if not pj.live(c):
			return
		var core_n := Node3D.new()
		var box := {}
		var pr = pj.shot(c, over, pj.aim_at(c, tt, over), 22.0, core_n, pj.inf(c, ID, 1.4, {"knock": 6.0, "kind": "heavy", "element": "fuuton"}), tt, false, 2.6, func(p, _h):
			var ep := _ep(box)
			_patla(v, p, ep, c)
			pj.every(1.6, 0.2, func(_i, _k):
				pj.hit(c, p, 8.0, pj.inf(c, ID, 0.45, {"knock": 0.0, "kind": "light", "element": "fuuton", "bleed": 2.0})), Callable())
			pj.shake(1.4))
		box["pr"] = pr
		pr.homing_turn = 2.5
		pr.radius = 1.6
		if not v.is_empty():
			_disk(v, core_n)
			_iz(v, pr))
	Sfx.play("rasengan", c.global_position, 1.2)


static func _ep(box: Dictionary) -> float:
	var pr = box.get("pr", null)
	if pr != null and is_instance_valid(pr):
		return float(pr.epic)
	return 1.0


## Hazırlık: üç turuncu sarmal içe sarar (açılır → daralır), ortada küçük disk dönmeye başlar
static func _hazirlik(v: Dictionary, over: Vector3) -> Node3D:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = over
	var sn := O.mi(v, "sennin", O.akim("SENNIN"), {"yuru": 0.0, "akis": -8.0, "bosluk": 0.3})
	kok.add_child(sn)
	var d := Node3D.new()
	d.rotation.x = 0.5
	kok.add_child(d)
	var ck := O.mi(v, "cekirdek", O.kutle(CEK, 1.25), {"dalga": 0.01, "salinim": 0.0, "akis": 3.0})
	var kn := O.mi(v, "kanat", O.akim("R"), {"yuru": 0.0, "akis": 6.0, "bosluk": 0.1})
	d.add_child(ck)
	d.add_child(kn)
	Sfx.play("charge", over, 1.1, 0.5)
	O.surec(kok, 0.75, func(x: float):
		var u := clampf(x / 0.7, 0.0, 1.0)
		sn.set_instance_shader_parameter("yuru", minf(1.05, u * 2.2))
		sn.scale = Vector3.ONE * lerpf(1.35, 0.7, u)
		sn.rotation.y = x * 9.0
		d.scale = Vector3.ONE * (0.08 + 0.42 * u * u)
		kn.set_instance_shader_parameter("yuru", clampf(u * 1.6 - 0.3, 0.0, 1.05))
		d.rotation.y = x * DON * (0.4 + u))
	return kok


## Uçan disk: çekirdek + kanat + kesik çevre (yakında) ; 0.55 → 1.8 kesintisiz büyür, sabit hızda döner
static func _disk(v: Dictionary, core_n: Node3D) -> void:
	var d := Node3D.new()
	d.rotation.x = 0.5
	core_n.add_child(d)
	var ck := O.mi(v, "cekirdek", O.kutle(CEK, 1.25), {"dalga": 0.015, "salinim": 0.0, "akis": 3.5})
	var kn := O.mi(v, "kanat", O.akim("R"), {"akis": 7.0, "bosluk": 0.12})
	var cv := O.mi(v, "cevre", O.akim("R"), {"akis": 10.0, "bosluk": 0.5})
	d.add_child(ck)
	d.add_child(kn)
	d.add_child(cv)
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("wind")
	a.unit_size = 6.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.6))
	a.pitch_scale = 1.4
	a.autoplay = true
	core_n.add_child(a)
	var yas := [0.0]
	O.surec(d, 6.0, func(x: float):
		var u := clampf(x / 1.6, 0.0, 1.0)
		d.scale = Vector3.ONE * lerpf(0.55, 1.8, u * u * (3.0 - 2.0 * u))
		d.rotation.y = x * DON
		cv.rotation.y = -x * DON * 0.35   # çevre çizgileri ayrı hızda
		cv.visible = O.kamera_uzak(d.global_position) < 45.0
		a.pitch_scale = 1.4 + 0.4 * u)


## İz: ayrı kök, mermiyi gecikmeli izler; mermi bitince son geçerli noktada söner
static func _iz(v: Dictionary, pr: Node3D) -> void:
	var iz := Node3D.new()
	O.sahne().add_child(iz)
	iz.global_position = pr.global_position
	var sn := O.mi(v, "sennin", O.akim("SENNIN"), {"akis": -10.0, "bosluk": 0.45})
	iz.add_child(sn)
	var pw: WeakRef = weakref(pr)
	var son := [-1.0]
	O.surec(iz, 7.0, func(x: float):
		var p = pw.get_ref()
		if p != null and is_instance_valid(p) and not p.get("dead"):
			var hedef: Vector3 = p.global_position
			iz.global_position = iz.global_position.lerp(hedef, 0.35)
			var vel: Vector3 = p.get("vel")
			if vel.length() > 0.5:
				iz.global_basis = Basis.looking_at(vel.normalized(), Vector3.UP if absf(vel.normalized().y) < 0.95 else Vector3.RIGHT)
			var u := clampf(x / 1.6, 0.0, 1.0)
			sn.scale = Vector3.ONE * lerpf(0.6, 1.9, u)
			sn.rotation.z = x * 6.0
		else:
			if son[0] < 0.0:
				son[0] = x
			var k := clampf((x - son[0]) / 0.3, 0.0, 1.0)
			sn.set_instance_shader_parameter("sonum", k)
			if k >= 1.0:
				iz.queue_free())


## Temas: dik katmanlar açılır (0-0.25), kesik küre döner (1.6 sn), çekirdek ortada; sonra söner. Yer: yatan çim + yarık iz + toz
static func _patla(v: Dictionary, p: Vector3, ep: float, _c: Node3D) -> void:
	var rad := 8.0 * ep
	# eski oyun etkileri (_ground): rüzgâr yanan zemini büyütür, yarık zemin geçeni yavaşlatır
	var gpos: Vector3 = FutonLib.floor_at(p) + Vector3.UP * 0.5
	GroundFX.wind(gpos, rad * 1.8 * ep)
	if rad * 1.3 * ep >= 1.5:
		GroundFX.add(FutonLib.floor_at(gpos), "cracked", rad * 1.3 * ep * 0.6, 5.0)
	Sfx.play("wind", p, 0.6)
	Sfx.play("rasengan", p, 0.7)
	if v.is_empty():
		return
	var uzak := O.kamera_uzak(p)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var R := O.akim("R")
	var kt := O.mi(v, "katman", R, {"yuru": 0.0, "akis": 8.0, "bosluk": 0.2})
	kok.add_child(kt)
	var k1 := O.mi(v, "kure", R, {"yuru": 0.0, "akis": 9.0, "bosluk": 0.3})
	kok.add_child(k1)
	var k2: MeshInstance3D = null
	if uzak < 50.0:
		k2 = O.mi(v, "kure", O.akim("SENNIN"), {"yuru": 0.0, "akis": -9.0, "bosluk": 0.45})
		k2.rotation = Vector3(0.7, 0.3, 0.4)
		kok.add_child(k2)
	var ck := O.mi(v, "cekirdek", O.kutle(CEK, 1.3), {"dalga": 0.03, "salinim": 0.0, "akis": 4.0, "ton_kay": 0.15})
	kok.add_child(ck)
	var cr := clampf(rad * 0.18, 0.5, 3.0) / 0.33
	O.surec(kok, 2.0, func(x: float):
		var ac := 1.0 - pow(1.0 - clampf(x / 0.25, 0.0, 1.0), 3.0)
		var son := clampf((x - 1.6) / 0.4, 0.0, 1.0)
		kt.scale = Vector3.ONE * rad * 0.75 * (0.3 + 0.7 * ac)
		kt.set_instance_shader_parameter("yuru", ac * 1.05)
		kt.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.35, 0.0, 1.0))
		var ka := clampf((x - 0.08) / 0.3, 0.0, 1.0)
		k1.scale = Vector3.ONE * rad * 0.62 * (0.4 + 0.6 * ka)
		k1.rotation = Vector3(x * 1.3, x * 9.0, 0.0)
		k1.set_instance_shader_parameter("yuru", ka * 1.05)
		k1.set_instance_shader_parameter("sonum", son)
		if k2:
			k2.scale = Vector3.ONE * rad * 0.5 * (0.4 + 0.6 * ka)
			k2.rotation.y = -x * 7.0
			k2.set_instance_shader_parameter("yuru", ka * 1.05)
			k2.set_instance_shader_parameter("sonum", son)
		ck.scale = Vector3.ONE * cr * (1.0 + 0.06 * sin(x * 31.0)) * (1.0 - son)
		ck.rotation.y = x * DON)
	var g: Vector3 = FutonLib.floor_at(p)
	if p.y - g.y < rad * 1.1:
		O.YI.ekle(g, rad * 1.3, O.YI.RUZGAR, 2.0, Vector3.ZERO, 1.5)
		O.YI.ekle(g, rad * 0.6, O.YI.YARIK, 6.0)
		if uzak < 60.0:
			var gc: Color = FutonLib.ground_col(g)
			var z := O.zerre(30 if uzak < 25.0 else 12, rad * 0.5, Vector3.UP, 60.0, 4.0, 9.0, [gc, gc.darkened(0.35)])
			O.sahne().add_child(z)
			z.global_position = g + Vector3.UP * 0.3
			z.get_tree().create_timer(2.0).timeout.connect(z.queue_free)
