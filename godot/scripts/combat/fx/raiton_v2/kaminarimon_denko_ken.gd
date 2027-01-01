extends RefCounted
## Raiton: Denkō Ken v2 (Raiton rehberi kart 065, palet A): boğumda dönen şok halkası.
## Oynanış eskisiyle birebir (raiton_g2.denko_ken): hedef 8 m, meşguliyet 0.6, hedefe atılış (yukarı 0.3, ileri 8), 0.25 sn sonra
## gövdenin 1.1 m yukarısı + 1.2 m önünde 2.2 m'lik vuruş: hasar 1.4, savurma 12, sersemletme 0.8; ıslak zemin çarpması (1.4).
## Görsel: plan/blender/raiton/v2/kaminarimon_denko_ken.py → data/fx_kaminarimon_denko_ken.bin. Yumruk kapanırken boğumları dar halka sarar ve
## döner; vuruşta halka öne kayıp boğumların önünde yassılaşır, kısa dişler açar; halka elde kalır (mermiye dönüşmez).
## Sersemleyen hedefin omuzlarında iki kısa kıvılcım 0.8 sn tutulur.

const ID := "kaminarimon_denko_ken"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 8.0)
	pj.busy(c, 0.6)
	if not v.is_empty():
		_halka(pj, v, c)
	pj._jump_at(c, tt, 0.3, 8.0)
	var cw: WeakRef = weakref(c)   # geç işlev serbest düğüm yakalamaz
	pj.after(0.25, func():
		var cx = cw.get_ref()
		if not pj.live(cx):
			return
		var d: Vector3 = cx.face_dir()
		var at: Vector3 = cx.global_position + Vector3.UP * 1.1 + d * 1.2
		RaitonLib.wet_shock(at, 1.4)
		for e in pj.hit(cx, at, 2.2, pj.inf(cx, ID, 1.4, {"knock": 12.0, "kind": "heavy", "element": "raiton", "stun": 0.8})):
			if not v.is_empty() and e is Node3D:
				_omuz(v, e)
		Sfx.play("rai_eda_vurus", at))
	Sfx.play("chidori", c.global_position, 1.3)


## Halka sağ elin boğumlarında: 0-0.25 sn sıkışarak döner, vuruşta 0.06 sn'de öne kayıp yassılaşır ve dişlerini açar, 0.5 sn'de söner
static func _halka(pj, v: Dictionary, c: Node3D) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var h := O.mi(v, "sert_halka", O.simsek("A", 1.7), {"yuru": 0.0, "titre": 0.01, "sik": 26.0})
	kok.add_child(h)
	var on := O.mi(v, "sert_on", O.simsek("A", 1.8), {"yuru": 0.0, "titre": 0.02, "sik": 22.0})
	on.visible = false
	kok.add_child(on)
	var l := O.isik(kok, 0.0, 4.0)
	var cw: WeakRef = weakref(c)
	O.surec(kok, 0.55, func(x: float):
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx):
			kok.visible = false
			return
		var f: Vector3 = cx.face_dir()
		var kay := clampf((x - 0.25) / 0.06, 0.0, 1.0)
		kok.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP), pj.live_hand(cx, true) + f * (0.06 + 0.12 * kay))
		h.rotation.z += 0.35
		var sik := clampf(x / 0.2, 0.0, 1.0)
		h.set_instance_shader_parameter("yuru", sik * 1.05)
		h.scale = Vector3.ONE * lerpf(1.5, 1.0, sik) * Vector3(1.0 + 0.9 * kay, 1.0 + 0.9 * kay, 1.0 - 0.7 * kay)
		h.set_instance_shader_parameter("sonum", clampf((x - 0.36) / 0.19, 0.0, 1.0))
		on.visible = x >= 0.25
		if x >= 0.25:
			on.set_instance_shader_parameter("yuru", kay * 1.05)
			on.scale = Vector3(1, 1, 1) * (0.7 + 0.5 * kay)
			on.set_instance_shader_parameter("sonum", clampf((x - 0.31) / 0.2, 0.0, 1.0))
		if l:
			l.light_energy = 1.0 * sik + 4.0 * kay * (1.0 - clampf((x - 0.3) / 0.2, 0.0, 1.0)))


## Sersemleyen hedefin omuzlarında iki kısa kıvılcım (sersemleme süresi 0.8 sn)
static func _omuz(v: Dictionary, e: Node3D) -> void:
	var hb = e.get("height")
	var boy: float = float(hb) if hb != null else 1.8
	var kok := Node3D.new()
	e.add_child(kok)
	var ms: Array = []
	for s in [1.0, -1.0]:
		var m := O.mi(v, "sert_kivilcim", O.simsek("A", 1.6), {"titre": 0.02, "sik": 16.0})
		kok.add_child(m)
		m.position = Vector3(0.2 * s * boy / 1.8, boy * 0.8, 0.0)
		m.rotation.z = -0.4 * s
		ms.append(m)
	O.surec(kok, 0.8, func(x: float):
		for m in ms:
			m.rotation.y = floor(x * 9.0) * 1.7
			m.set_instance_shader_parameter("sonum", clampf((x - 0.55) / 0.25, 0.0, 1.0)))
