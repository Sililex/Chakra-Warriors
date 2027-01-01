extends RefCounted
## Raiton: Hiraishin v2 (Raiton rehberi kart 051, palet J): saplanan elektrik çubuğu.
## Oynanış eskisiyle birebir (raiton_g3.hiraishin): meşguliyet 0.6, menzil 24, sağ elden hız 44 ömür 1.0 mermi, hasar 1.0
## (knock 4, heavy, stun 0.6), isabette 1.5 sn sersemletme, 0.12 sn sonra çakma + sarsıntı 0.3, ıslak zeminde iletim (wet_shock 1.0).
## Görsel: plan/blender/raiton/v2/raiton_hiraishin.py → data/fx_raiton_hiraishin.bin. Uçuşta katı dar metal çubuk ve çevresinde
## zikzak çizen iki ince yay (iletken ile şimşek ayrı okunur); geride dünya konumunda kalan kısa lifler (mermi kökünden ayrı).
## Saplanınca akım çubuk boyunca tabandan uca yürür, uçta noktadan kısa çatallarla boşalır. Yön gerçek hızdan (mermi kendisi döner).

const ID := "raiton_hiraishin"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const H := preload("res://scripts/combat/fx/raiton_v2/_r51_yardim.gd")
const METAL := ["C9DCEA", "577690", "1F2C3A"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 24.0)
	var from: Vector3 = pj.hand_pos(c, true)
	var ad: Vector3 = pj.aim_at(c, tt, from)
	var uzak := O.kamera_uzak(from)
	var kok := _cubuk(v, uzak, true)
	var pr = pj.shot(c, from, ad, 44.0, kok, pj.inf(c, ID, 1.0, {"knock": 4.0, "kind": "heavy", "element": "raiton", "stun": 0.6}), null, false, 1.0, func(p, h):
		_saplan(pj, v, p, h, ad))
	var yas := [0.0]
	pr.on_tick = func(p, dt: float) -> void:
		yas[0] += dt
		if yas[0] < 0.028 or O.kamera_uzak(p.global_position) > 45.0:
			return
		yas[0] = 0.0
		# dünya izi: mermiden ayrı, bulunduğu yerde kalıp söner
		var iz := O.mi(v, "sert_iz", O.simsek("J"), {"titre": 0.03, "sik": 30.0, "guc": 0.8})
		O.sahne().add_child(iz)
		iz.global_transform = p.global_transform
		H.cak(iz, 0.0, 0.02, 0.12)
	Sfx.play("thunder", from, 1.5, 0.5)
	Sfx.play("rai_eda_salim", from, 1.2, 0.6)


## Çubuk: katı metal gövde + çevresinde zikzak yaylar (+ isteğe bağlı ışık)
static func _cubuk(v: Dictionary, uzak: float, ucus: bool) -> Node3D:
	var kok := Node3D.new()
	var g := O.mi(v, "govde", O.govde(METAL))
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	g.name = "g"
	kok.add_child(g)
	if uzak < 40.0:
		var s := O.mi(v, "sert_sarim", O.simsek("J", 1.5), {"titre": 0.012, "sik": 16.0, "guc": 0.9})
		s.name = "s"
		kok.add_child(s)
	if ucus and uzak < 30.0:
		var l := O.isik(kok, 1.2, 3.0, Color(0.55, 0.8, 1.0))
		if l:
			l.position = Vector3(0, 0, -0.3)
	return kok


static func _saplan(pj, v: Dictionary, p: Vector3, h, ad: Vector3) -> void:
	var hedef: bool = h is Node3D and pj.live(h)
	var uzak := O.kamera_uzak(p)
	var kok := _cubuk(v, uzak, false)
	if hedef:
		h.add_child(kok)
		kok.position = Vector3(0, 1.1, 0)
	else:
		O.sahne().add_child(kok)
		kok.global_position = p
	var ileri := ad.normalized()
	kok.look_at(kok.global_position + ileri, Vector3.UP if absf(ileri.y) < 0.95 else Vector3.RIGHT)
	kok.global_position -= ileri * 0.35   # iğne ucu hedefe gömülü, gövde dışarıda
	Sfx.play("clink", p, 1.3, 0.8)
	# akım: tabandan uca 0.12 sn'de yürür (çakma anı eski zamanlamayla aynı)
	var ak := O.mi(v, "sert_akim", O.simsek("J", 1.9), {"titre": 0.006, "sik": 22.0, "yuru": 0.0})
	kok.add_child(ak)
	var g: MeshInstance3D = kok.get_node("g")
	var s: MeshInstance3D = kok.get_node_or_null("s")
	O.surec(kok, 1.6, func(x: float):
		ak.set_instance_shader_parameter("yuru", clampf(x / 0.12, 0.0, 2.0))
		ak.set_instance_shader_parameter("guc", 1.0 - 0.5 * clampf((x - 0.2) / 0.6, 0.0, 1.0))
		ak.set_instance_shader_parameter("sonum", clampf((x - 0.9) / 0.5, 0.0, 1.0))
		if s:
			s.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.6, 0.0, 1.0))
		g.set_instance_shader_parameter("sonum", clampf((x - 1.4) / 0.2, 0.0, 1.0) * 1.05))   # eski ömür 1.6, sönme 0.2
	var tut := {"h": h if hedef else null}   # sonra çalışan işlev hedefi doğrudan tutmaz (silinmiş yakalama hatası)
	pj.after(0.12, func():   # uçta noktadan boşalma
		var hh = tut["h"]
		var q: Vector3 = hh.global_position + Vector3.UP * 1.1 if hh != null and is_instance_valid(hh) and pj.live(hh) else p
		var bo := O.mi(v, "sert_bosalma", O.simsek("J", 2.0), {"titre": 0.03, "sik": 26.0})
		O.sahne().add_child(bo)
		bo.global_position = q
		bo.look_at(q + ileri, Vector3.UP if absf(ileri.y) < 0.95 else Vector3.RIGHT)
		bo.scale = Vector3.ONE * clampf(VFX.yog, 1.0, 1.6)
		H.cak(bo, 0.05, 0.06, 0.16)
		if uzak < 50.0:
			var kv := O.kivilcim(10 if uzak < 18.0 else 4, 0.05, -ileri, 70.0, 3.0, 7.0, ["EDFAFF", "6AD4FF"])
			O.sahne().add_child(kv)
			kv.global_position = q
			kv.get_tree().create_timer(0.6).timeout.connect(kv.queue_free)
		var il := Node3D.new()
		O.sahne().add_child(il)
		il.global_position = q + Vector3.UP * 2.0
		var l := O.isik(il, 6.0, 12.0)
		O.surec(il, 0.25, func(x: float):
			if l:
				l.light_energy = 6.0 * (1.0 - x / 0.25))
		var gq: Vector3 = pj.gp(q)
		if q.y - gq.y < 2.5:
			H.iz(v, "yanik", gq, Vector2(4.0, 4.0) * VFX.yog, 8.0)
			O.YI.ekle(gq, 1.6 * VFX.yog, O.YI.YANIK, 8.0)
		pj.shake(0.3)
		Sfx.play("thunder", q, 1.2))
	if hedef:
		pj.st(h, "stun", 1.5)
		_isabet(v, h, 1.5)
	RaitonLib.wet_shock(p, 1.0)


## Felç süresince hedef gövdesinde kısa kıvrık yaylar (hedefe bağlı; hedef silinince kalkar)
static func _isabet(v: Dictionary, e: Node3D, sn: float) -> void:
	if not is_instance_valid(e) or O.kamera_uzak(e.global_position) > 45.0:
		return
	var boy = e.get("height")
	var b := float(boy) if boy != null else 1.75
	var m := O.mi(v, "sert_isabet", O.simsek("J", 1.6), {"titre": 0.03, "sik": 20.0, "guc": 0.8})
	e.add_child(m)
	m.position = Vector3(0, b * 0.55, 0)
	m.scale = Vector3.ONE * b / 1.75
	O.surec(m, sn, func(x: float):
		m.rotation.y = x * 2.3
		m.set_instance_shader_parameter("sonum", clampf((x - sn + 0.3) / 0.3, 0.0, 1.0)))
