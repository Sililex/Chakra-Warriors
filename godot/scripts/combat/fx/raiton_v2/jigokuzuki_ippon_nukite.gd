extends RefCounted
## 038 Jigokuzuki: Ippon Nukite v2 (Raiton rehberi kart 038, palet A): tek işaret parmağına sıkışmış mızrak ucu.
## Oynanış eskisiyle birebir (raiton_g18.jigokuzuki_ippon_nukite): menzil 12, meşguliyet 1.2, hedefe dönüş; 0.6 sn sonra tek hamlede
## hedefe atılış (boşluk - 1.2 m, en çok 12 m, engelde durur, 0.2 sn), çapraz hareket; 0.35 sn boyunca her kare önde 1.3 m vuruş,
## ilk isabette hasar 4.2 (geri itme 14, ağır, yakın, zırh kırma 0.5, savunulamaz, vuruş donması 0.16), yapan durur, sarsıntı 0.8.
## Görsel: plan/blender/raiton/v2/jigokuzuki_ippon_nukite.py → data/fx_jigokuzuki_ippon_nukite.bin. Önkol ekseninde tek ince beyaz
## odak, çevresine kılcal teller sarılır (hazırlıkta incelip sıkışır); atılış izi dünyada kalır ve duvarda / isabette son geçerli
## pozda kesilir; çarpışmada ucu izleyen delme çizgisi öne taşar. Çok parmaklı poz yok (parmak pozu çağrılmaz).

const ID := "jigokuzuki_ippon_nukite"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const A := preload("res://scripts/combat/fx/raiton_v2/r3140_arac.gd")
const NUKITE := Color(1.0, 0.9, 0.55)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 1.2)
	pj._face(c, tt)
	Sfx.play("chidori", c.global_position, 1.2)
	var tut := {"c": c, "t": tt}
	if not v.is_empty():
		_igne(pj, v, tut, 0.95)
	pj.after(0.6, func():
		_atil(pj, v, tut))


## İğne: önkol ekseninde (dirsek → el), ucu el önünde; 0-0.6 hazırlık (kılcal teller sarılır, odak incelir), sonra tam güç
static func _igne(pj, v: Dictionary, tut: Dictionary, sn: float) -> void:
	var m := A.kanal(v, "igne", "A", {"yuru": 0.0, "titre": 0.004, "sik": 30.0, "guc": 0.3})
	O.sahne().add_child(m)
	O.surec(m, sn, func(x: float):
		var cx := A.gecerli(tut, "c")
		if cx == null:
			m.visible = false
			return
		var el: Vector3 = pj.live_hand(cx, true)
		var bi = A.kemik(cx, "RightLowerArm")
		var ek: Vector3 = (el - bi).normalized() if bi != null and (el - bi).length() > 0.05 else cx.face_dir()
		var u := clampf(x / 0.6, 0.0, 1.0)
		m.global_transform = Transform3D(Basis.looking_at(ek, Vector3.UP if absf(ek.y) < 0.97 else Vector3.RIGHT).scaled(Vector3(lerpf(1.8, 1.0, u), lerpf(1.8, 1.0, u), 1.0)), el + ek * 0.08)
		m.set_instance_shader_parameter("yuru", u * 1.2)
		m.set_instance_shader_parameter("guc", 0.3 + 0.7 * u)
		m.set_instance_shader_parameter("sonum", clampf((x - sn + 0.1) / 0.1, 0.0, 1.0)))


static func _atil(pj, v: Dictionary, tut: Dictionary) -> void:
	var c := A.gecerli(tut, "c")
	if c == null or not pj.live(c):
		return
	var tt := A.gecerli(tut, "t")
	var dd: Vector3 = pj._face(c, tt)   # tek hamlede hedefe atılır (en çok 12 m)
	var gap: float = c.global_position.distance_to(tt.global_position) if tt else 6.0
	var dist: float = minf(maxf(0.0, gap - 1.2), MsArts._free_dist(c.global_position + Vector3.UP, dd, 12.0))
	pj.anim(c, "cross", 2.2)
	var bas_el: Vector3 = pj.live_hand(c, true)
	MsArts._dash_to(c, Jutsu._ground(c.global_position + dd * dist) + Vector3.UP * 0.05, 0.2)
	var state := {"hit": false}
	if not v.is_empty():
		_iz(pj, v, tut, bas_el, state)
	pj.every(0.35, 1.0 / 60.0, func(_i, _k):
		var cx := A.gecerli(tut, "c")
		if state["hit"] or cx == null or not pj.live(cx):
			return
		var hs = pj.hit(cx, cx.global_position + Vector3.UP * 1.2 + dd * 1.0, 1.3, pj.inf(cx, ID, 4.2, {"knock": 14.0, "kind": "heavy", "element": "raiton", "melee": true, "armor_break": 0.5, "unblockable": true, "hitstop": 0.16, "attacker": cx}))
		if hs.size() > 0:
			state["hit"] = true
			var o: Vector3 = hs[0].global_position + Vector3.UP * 1.1
			if not v.is_empty():
				_delis(v, o, dd)
			A.isik(o, 8.0, 10.0, 0.25, NUKITE)
			if "velocity" in cx:
				cx.velocity = Vector3.ZERO
			pj.shake(0.8)
			Sfx.play("thunder", o, 1.3), Callable())


## Atılış izi: başlangıçtan elin son geçerli konumuna; isabet ya da durunca o pozda kalır, sonra söner
static func _iz(pj, v: Dictionary, tut: Dictionary, a: Vector3, state: Dictionary) -> MeshInstance3D:
	var m := A.kanal(v, "cizgi", "A", {"titre": 0.0, "sik": 10.0})
	O.sahne().add_child(m)
	var son := {"p": a}
	O.surec(m, 0.75, func(x: float):
		var cx := A.gecerli(tut, "c")
		if x < 0.35 and not state["hit"] and cx != null:
			son["p"] = pj.live_hand(cx, true)
		A.ara_koy(m, a, son["p"], 1.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.4, 0.0, 1.0)))
	return m


## Çarpışma: ucu izleyen delme çizgisi öne taşar (hedefin içinden arkasına), kökte dar çentik
static func _delis(v: Dictionary, o: Vector3, dd: Vector3) -> void:
	var m := A.kanal(v, "delis", "A", {"yuru": 0.0, "titre": 0.01, "sik": 24.0})
	O.sahne().add_child(m)
	m.global_transform = Transform3D(Basis.looking_at(dd, Vector3.UP if absf(dd.y) < 0.97 else Vector3.RIGHT), o - dd * 0.4)
	O.surec(m, 0.4, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.2)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.3, 0.0, 1.0)))
	A.kivilcim(o, 12, dd, 40.0, 4.0, 10.0, ["CBF9FF", "4FAFFF"])
