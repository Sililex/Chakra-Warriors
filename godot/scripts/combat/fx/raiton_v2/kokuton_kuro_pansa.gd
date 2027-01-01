extends RefCounted
## Kuroi Kaminari: Kuro Pansā v2 (Raiton rehberi kart 062, palet B): yerdeki kara düğümden kopup tek uzun sıçrayışla atılan kara panter.
## Oynanış eskisiyle birebir (raiton_g9.kuro_pansa): meşguliyet 1.0, hedef 30 m, 0.4 sn sonra 1.5 m önden (0.9 m yükseklik) mermi:
## hız 24, güdüm (dönüş 4), yarıçap 1.2, ömür 2.0, hasar 2.6, savurma 14, sersemletme 1.5, duraklama 0.1; her kare zemin + 0.9 m'de kalır.
## Görsel: plan/blender/raiton/v2/kokuton_kuro_pansa.py → data/fx_kokuton_kuro_pansa.bin. Koyu gövde ışık alan 3 bantlı katı, omurga teli ve
## böğür damarları kara şimşek (B). Bacaklar / kuyruk her kare döner (60+ kare/sn): doğuşta arka bacaklar yeri iter, ön pençe ve çene öne açılır,
## uçuşta gövde gerili tek sıçrayış; isabette kara akımlar hedefin bacaklarından tırmanır.

const ID := "kokuton_kuro_pansa"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const RENK := ["343850", "14151F", "06070B"]   # gövde: ışık alan / ana / gölge (mat koyu dolgu)
## bacak kökleri (Blender'daki yerleşim, Godot ekseni) ve parça boyları
const ON_KOK := Vector3(0.15, 0.85, -0.48)
const ARKA_KOK := Vector3(0.16, 0.86, 0.72)
const ON_BOY := 0.36
const ARKA_BOY := 0.4
const OLC := 1.15   # eski görünüş boyu (2.6 m'lik pars) ile aynı


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 30.0)
	var dugum: Node3D = null
	if not v.is_empty():
		dugum = _dugum(v, pj.gp(c.global_position + c.face_dir() * 1.5), c.face_dir())
	var tut := {"c": weakref(c), "tt": weakref(tt) if tt else null, "dg": weakref(dugum) if dugum else null}   # geç işlev serbest düğüm yakalamaz
	pj.after(0.4, func():
		var cc = tut["c"].get_ref()
		var tc = tut["tt"].get_ref() if tut["tt"] else null
		var dg = tut["dg"].get_ref() if tut["dg"] else null
		if not pj.live(cc):
			if dg != null and is_instance_valid(dg):
				dg.queue_free()
			return
		var from: Vector3 = pj.gp(cc.global_position + cc.face_dir() * 1.5) + Vector3.UP * 0.9
		var fd: Vector3 = _yassi(pj.aim_at(cc, tc, from))
		if dg != null and is_instance_valid(dg):
			dg.global_transform = Transform3D(Basis.looking_at(fd, Vector3.UP), pj.gp(from))
			dg.set_meta("ac", true)
		var hv := Node3D.new()
		var kok := _pars(v) if not v.is_empty() else Node3D.new()
		kok.position.y = -0.9
		hv.add_child(kok)
		var pr = pj.shot(cc, from, fd, 24.0, hv, pj.inf(cc, ID, 2.6, {"knock": 14.0, "kind": "heavy", "element": "raiton", "stun": 1.5, "hitstop": 0.1}), tc, false, 2.0, func(q, h):
			if not v.is_empty():
				_carp(pj, v, q, fd, h, kok))
		pr.homing_turn = 4.0
		pr.radius = 1.2
		var yas := [0.0]
		pr.on_tick = func(q, dt):
			q.global_position.y = Game.jutsu_floor_at(q.global_position).y + 0.9
			yas[0] += dt
			if not v.is_empty():
				_kos(q, kok, yas[0]))
	Sfx.play("thunder", c.global_position, 0.7)


static func _yassi(d: Vector3) -> Vector3:
	var f := Vector3(d.x, 0.0, d.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


## Önde yerde koyu düğüm: hazırlıkta dikenler dışa yürür (0.4 sn), panter çıkınca kısa çatlayıp söner
static func _dugum(v: Dictionary, at: Vector3, d: Vector3) -> Node3D:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_transform = Transform3D(Basis.looking_at(_yassi(d), Vector3.UP), at)
	var m := O.mi(v, "sert_dogus", O.simsek("B", 1.4), {"yuru": 0.0, "titre": 0.04, "sik": 16.0})
	kok.add_child(m)
	var bas := [-1.0]
	O.surec(kok, 1.2, func(x: float):
		if kok.has_meta("ac") and float(bas[0]) < 0.0:
			bas[0] = x
		var a := clampf(x / 0.4, 0.0, 1.0)
		m.scale = Vector3.ONE * (0.35 + 0.35 * a)
		m.set_instance_shader_parameter("yuru", 0.15 + 0.6 * a)
		if float(bas[0]) >= 0.0:
			var u: float = x - float(bas[0])
			m.scale = Vector3.ONE * (0.7 + 0.5 * clampf(u / 0.1, 0.0, 1.0))
			m.set_instance_shader_parameter("yuru", 1.1)
			m.set_instance_shader_parameter("sonum", clampf((u - 0.12) / 0.3, 0.0, 1.0))
		elif x > 0.9:
			m.set_instance_shader_parameter("sonum", clampf((x - 0.9) / 0.3, 0.0, 1.0)))
	return kok


## Panter: gövde (katı) + damar (kara şimşek) + iki parça bacaklar + kuyruk; -Z burun
static func _pars(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	var mat := O.govde(RENK)
	g.add_child(O.mi(v, "sert_govde", mat))
	var dm := O.mi(v, "sert_damar", O.simsek("B", 1.6), {"yuru": 0.0, "titre": 0.02, "sik": 20.0})
	dm.name = "dm"
	g.add_child(dm)
	for s in [1.0, -1.0]:
		for on in [true, false]:
			var ust := Node3D.new()
			ust.name = ("o" if on else "a") + ("R" if s > 0 else "L")
			ust.position = (ON_KOK if on else ARKA_KOK) * Vector3(s, 1, 1)
			ust.add_child(O.mi(v, "sert_govde_ou" if on else "sert_govde_au", mat))
			var alt := Node3D.new()
			alt.name = "alt"
			alt.position = Vector3(0, -(ON_BOY if on else ARKA_BOY), 0)
			alt.add_child(O.mi(v, "sert_govde_oa" if on else "sert_govde_aa", mat))
			ust.add_child(alt)
			g.add_child(ust)
	var ky := Node3D.new()
	ky.name = "ky"
	ky.position = Vector3(0, 1.0, 0.95)
	ky.add_child(O.mi(v, "govde_ky", mat))
	g.add_child(ky)
	for m in g.get_children():
		if m is GeometryInstance3D:
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	g.scale = Vector3.ONE * OLC * 0.3
	var l := O.isik(kok, 1.4, 4.0, Color(0.7, 0.8, 1.0))
	if l:
		l.position = Vector3(0, 1.3, 0)
	return kok


## Her kare: doğuş (0-0.2 sn: yerden çıkış, arka bacak iter, ön pençe açılır) → gergin sıçrayış; kuyruk gecikmeli, tel omurgada yürür
static func _kos(q: Node3D, kok: Node3D, t: float) -> void:
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	var vel: Vector3 = q.get("vel")
	if _yassi(vel).length() > 0.5:
		kok.global_basis = Basis.looking_at(_yassi(vel), Vector3.UP)
	var cik := clampf(t / 0.18, 0.0, 1.0)
	var e := 1.0 - pow(1.0 - cik, 3.0)
	g.scale = Vector3.ONE * OLC * (0.3 + 0.7 * e)
	# tek sıçrayış yayı: yerden kalkar (0.45 sn'de tepe), sonra hedefe doğru alçalır
	var yay := sin(PI * clampf(t / 0.9, 0.0, 1.0)) * 0.45
	g.position = Vector3(0, -0.9 * (1.0 - e) + yay, 0)
	g.rotation.x = deg_to_rad(10.0 * cos(PI * clampf(t / 0.9, 0.0, 1.0)) * (1.0 if t < 0.9 else 0.0))
	var nefes := sin(t * 9.0)
	for s in ["R", "L"]:
		var faz := 0.0 if s == "R" else 0.6
		var on: Node3D = g.get_node_or_null("o" + s)
		var ar: Node3D = g.get_node_or_null("a" + s)
		if on:
			on.rotation.x = deg_to_rad(lerpf(-15.0, 68.0, e) + 5.0 * sin(t * 9.0 + faz))
			(on.get_node("alt") as Node3D).rotation.x = deg_to_rad(lerpf(-40.0, 18.0, e) + 4.0 * nefes)
		if ar:
			ar.rotation.x = deg_to_rad(lerpf(30.0, -55.0, cik) + 5.0 * sin(t * 9.0 + faz + 1.0))
			(ar.get_node("alt") as Node3D).rotation.x = deg_to_rad(lerpf(-50.0, -28.0, cik) - 4.0 * nefes)
	var ky: Node3D = g.get_node_or_null("ky")
	if ky:
		ky.rotation.x = deg_to_rad(-12.0 + 10.0 * sin(t * 6.0 - 1.2))
		ky.rotation.y = deg_to_rad(9.0 * sin(t * 4.5 - 1.8))
	var dm: GeometryInstance3D = g.get_node_or_null("dm")
	if dm:
		dm.set_instance_shader_parameter("yuru", fmod(t, 0.32) / 0.32 * 1.25 if t > 0.12 else t / 0.12 * 0.4)
		dm.visible = O.kamera_uzak(q.global_position) < 60.0


## İsabet: gövde hedefe doğru sıkışıp söner; kara akımlar hedefin bacaklarından yukarı tırmanır (sersemleme 1.5 sn); yerde yanık
static func _carp(pj, v: Dictionary, q: Vector3, fd: Vector3, h, kok: Node3D) -> void:
	var yer: Vector3 = pj.gp(q)
	if is_instance_valid(kok):
		var g: Node3D = kok.get_node_or_null("g")
		if g:
			var hay := Node3D.new()
			O.sahne().add_child(hay)
			hay.global_transform = kok.global_transform
			var gm := O.mi(v, "sert_govde", O.govde(RENK))
			hay.add_child(gm)
			gm.transform = g.transform
			var b0: Vector3 = gm.scale
			var g0: Vector3 = g.transform.origin
			O.surec(hay, 0.16, func(x: float):
				var u := x / 0.16
				gm.scale = b0 * Vector3(1.0 - 0.6 * u, 1.0 - 0.6 * u, 1.0 - 0.85 * u)
				gm.position = g0 + Vector3(0, 0, -0.8 * u)
				gm.set_instance_shader_parameter("sonum", clampf((u - 0.5) * 2.0, 0.0, 1.0)))
	var yakin: bool = q.y - yer.y < 2.5
	if h is Node3D and h.has_method("take_hit") and is_instance_valid(h):
		var hb = h.get("height")
		var boy: float = float(hb) if hb != null else 1.8
		var tr := Node3D.new()
		h.add_child(tr)
		tr.scale = Vector3.ONE * clampf(boy / 1.8, 0.6, 3.0)
		var m := O.mi(v, "sert_tirman", O.simsek("B", 1.6), {"yuru": 0.0, "titre": 0.035, "sik": 18.0})
		tr.add_child(m)
		O.surec(tr, 1.5, func(x: float):
			m.set_instance_shader_parameter("yuru", clampf(x / 0.3, 0.0, 1.0) * 1.05)
			m.set_instance_shader_parameter("guc", 0.75 + 0.25 * sin(x * 31.0))
			tr.rotation.y = floor(x * 6.0) * 0.9
			m.set_instance_shader_parameter("sonum", clampf((x - 1.0) / 0.5, 0.0, 1.0)))
	else:
		var dg := Node3D.new()
		O.sahne().add_child(dg)
		dg.global_transform = Transform3D(Basis.looking_at(fd, Vector3.UP), yer if yakin else q)
		var m := O.mi(v, "sert_dogus", O.simsek("B", 1.4), {"yuru": 1.1, "titre": 0.05, "sik": 16.0})
		dg.add_child(m)
		O.surec(dg, 0.5, func(x: float):
			m.scale = Vector3.ONE * (0.6 + 0.6 * clampf(x / 0.08, 0.0, 1.0))
			m.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.4, 0.0, 1.0)))
	if yakin:
		O.YI.ekle(yer, 2.6, O.YI.YANIK, 9.0)
	var lk := Node3D.new()
	O.sahne().add_child(lk)
	lk.global_position = q
	var l := O.isik(lk, 5.0, 10.0, Color(0.75, 0.82, 1.0))
	O.surec(lk, 0.25, func(x: float):
		if l:
			l.light_energy = 5.0 * (1.0 - x / 0.25))
	if O.kamera_uzak(q) < 30.0:
		var k := O.kivilcim(10, 0.3, Vector3.UP, 70.0, 2.5, 6.0, ["B9E6FF", "202344"])
		O.sahne().add_child(k)
		k.global_position = q
		k.get_tree().create_timer(0.6).timeout.connect(k.queue_free)
	Sfx.play("thunder", q, 0.6, 0.6)
