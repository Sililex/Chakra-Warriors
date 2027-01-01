extends RefCounted
## Raigeki v2 (Raiton rehberi kart 056, palet E): tek darbede boşalan kısa elektrik kaması.
## Oynanış eskisiyle birebir (raiton_g1.raigeki): menzil 6, meşguliyet 0.6; 0.15 sn'de hedefe atılma (ileri 14, hedef yoksa 3);
## 0.3 sn'de göğüs + 1.2 m önde 1.8 m küre hasar 1.3 (knock 8, heavy) + 0.9 sn sersemletme; ıslak zeminde iletim (wet_shock 1.0).
## Görsel: plan/blender/raiton/v2/raigeki.py → data/fx_raigeki.bin. Hazırlık: ön kol boyunca yumruğun önünde sivri küçük odak
## (dirsek → yumruk ekseni, darbeye dek). Hücum: yumruktan öne kısa kalın kama 0.03 sn'de vurur, 0.15 sn'de söner. Temas: yalnız vurulan
## hedefte çatallar dıştan içe hızla kapanır. Kalıcı ışın / yer izi / alan bırakmaz (rehber kabul ölçütü).

const ID := "raigeki"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const H := preload("res://scripts/combat/fx/raiton_v2/_r51_yardim.gd")


## Ön kolun dirsekten yumruğa ekseni (kemik yoksa bakış yönü)
static func _kol(pj, c: Node3D) -> Transform3D:
	var r: Vector3 = pj.live_hand(c, true)
	var m = c.get("model")
	if m and m.skel:
		var sk: Skeleton3D = m.skel
		var b := sk.find_bone("RightLowerArm")
		if b >= 0:
			var e: Vector3 = sk.global_transform * sk.get_bone_global_pose(b).origin
			var d := r - e
			if d.length() > 0.05:
				return Transform3D(Basis.looking_at(d.normalized(), Vector3.UP if absf(d.normalized().y) < 0.98 else Vector3.RIGHT), r - d.normalized() * 0.12)
	return Transform3D(Basis.looking_at(c.face_dir(), Vector3.UP), r)


## Mühürden sonra: sivri odak ön kolda, darbe anına (salınım + 0.3 sn) dek
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty() or O.kamera_uzak(c.global_position) > 40.0:
		return
	var m := O.mi(v, "sert_odak", O.simsek("E", 1.8), {"titre": 0.012, "sik": 28.0, "yuru": 0.0, "guc": 0.5})
	O.sahne().add_child(m)
	var cw: WeakRef = weakref(c)
	var sure := rt + 0.3
	O.surec(m, sure + 0.05, func(x: float):
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx) or not cx.is_inside_tree():
			m.visible = false
			return
		m.global_transform = _kol(pj, cx)
		m.set_instance_shader_parameter("yuru", clampf(x / maxf(0.1, rt * 0.7), 0.0, 2.0))
		m.set_instance_shader_parameter("guc", 0.5 + 0.5 * clampf(x / maxf(0.1, sure), 0.0, 1.0))
		m.set_instance_shader_parameter("sonum", clampf((x - sure) / 0.05, 0.0, 1.0)))
	H.dongu(m, "rai_eda_topla", 0.7)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 0.6)
	var tut := {"tt": tt}   # sonra çalışan işlev hedefi doğrudan tutmaz
	pj.after(0.15, func():
		Sfx.play("rai_eda_salim", pj.hand_pos(c, true), 1.0, 0.8)
		var x = tut["tt"]
		var gecerli: bool = x != null and is_instance_valid(x)
		pj._jump_at(c, x if gecerli else null, 0.0, 14.0 if tut["tt"] != null else 3.0))
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var d: Vector3 = c.face_dir()
		var at: Vector3 = c.global_position + Vector3.UP * 1.1 + d * 1.2
		var km := O.mi(v, "sert_kama", O.simsek("E", 2.0), {"titre": 0.025, "sik": 30.0})
		O.sahne().add_child(km)
		km.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), pj.live_hand(c, true) + d * 0.04)
		H.cak(km, 0.03, 0.05, 0.12)
		var il := Node3D.new()
		O.sahne().add_child(il)
		il.global_position = at + d
		var l := O.isik(il, 1.8, 3.5)
		O.surec(il, 0.12, func(x: float):
			if l:
				l.light_energy = 1.8 * (1.0 - x / 0.12))
		RaitonLib.wet_shock(at, 1.0)
		for e in pj.hit(c, at, 1.8, pj.inf(c, ID, 1.3, {"knock": 8.0, "kind": "heavy", "element": "raiton"})):
			pj.st(e, "stun", 0.9)
			if e is Node3D:
				_kapan(v, e, at, d)
		Sfx.play("rai_eda_vurus", at))


## Temas: çatallar dıştan merkeze yürür ve 0.12 sn'de içe çekilir (yalnız gerçek isabette)
static func _kapan(v: Dictionary, e: Node3D, at: Vector3, d: Vector3) -> void:
	if not is_instance_valid(e) or O.kamera_uzak(at) > 45.0:
		return
	var b = e.get("height")
	var p: Vector3 = e.global_position + Vector3.UP * (float(b) if b != null else 1.75) * 0.6 - d * 0.25
	var m := O.mi(v, "sert_kapanma", O.simsek("E", 2.0), {"titre": 0.02, "sik": 36.0, "yuru": 0.0})
	O.sahne().add_child(m)
	m.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), p)
	O.surec(m, 0.2, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 2.0))
		m.scale = Vector3.ONE * lerpf(1.1, 0.15, clampf((x - 0.04) / 0.12, 0.0, 1.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.08, 0.0, 1.0)))
	var kv := O.kivilcim(8, 0.05, -d, 60.0, 2.0, 5.0)
	O.sahne().add_child(kv)
	kv.global_position = p
	kv.get_tree().create_timer(0.5).timeout.connect(kv.queue_free)
