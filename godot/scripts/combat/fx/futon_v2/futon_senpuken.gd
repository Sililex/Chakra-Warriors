extends RefCounted
## Fūton: Senpūken v2 (Fūton rehberi kart 027, palet H). Oynanış eskisiyle birebir (futon_g5.futon_senpuken):
## menzil 6, hedefe atılış (ileri 12; hedef yoksa 3), meşguliyet 0.6, 0.25 sn'de "cross" 1.6 + yumruk önünde (1.2 m yukarı, 1.3 m
## ileri) 2 m vuruş (hasar 1.4, savurma 20, kaldırma 5); isabette sarsıntı 0.72, her zaman 0.62; saç / kumaş savruluşu.
## Görsel: plan/blender/futon/v2/futon_senpuken.py → data/fx_futon_senpuken.bin. Ön kolda dar girdap: her karede gerçek alt kol →
## el kemiği konumundan yönlenir; kol uzandıkça sargı yumruğun önüne sıkışır. Temasta boğum hizasında kısa helezon öne açılıp
## tozu iter ve hemen söner (bağımsız mermi bırakmaz).

const ID := "futon_senpuken"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/yardim_f21.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 6.0)
	_sargi(v, c)
	pj._jump_at(c, tt, 0.0, 12.0 if tt else 3.0)
	pj.busy(c, 0.6)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		pj.anim(c, "cross", 1.6)
		var d: Vector3 = c.face_dir()
		var at: Vector3 = c.global_position + Vector3.UP * 1.2 + d * 1.3
		Dangle.gust(at + d * 3.0, d * 28.0, 3.6, 0.7)
		var hs = pj.hit(c, at, 2.0, pj.inf(c, ID, 1.4, {"knock": 20.0, "launch": 5.0, "kind": "heavy", "element": "fuuton"}))
		_helezon(v, (hs[0].global_position + Vector3.UP * 1.0) if not hs.is_empty() else at, d, not hs.is_empty())
		if not hs.is_empty():
			pj.shake(0.72)
		pj.shake(0.62)
		Sfx.play("wind", at, 1.3))
	Sfx.play("wind", c.global_position, 1.9, 0.35)   # kısa burgu


static func _kemik(m, ad: String) -> Vector3:
	var sk = m.skel
	var i: int = sk.find_bone(ad)
	if i < 0:
		return Vector3.INF
	return sk.global_transform * sk.get_bone_global_pose(i).origin


## Ön kol girdabı (0.85 sn): her kare alt kol → el yönüne oturur; 0.25 sn'ye dek döner, sonra yumruğun önüne sıkışıp söner
static func _sargi(v: Dictionary, c: Node3D) -> void:
	var m = c.get("model")
	if m == null or not is_instance_valid(m) or m.get("skel") == null:
		return
	var n := Node3D.new()
	n.top_level = true
	O.sahne().add_child(n)
	var sg := Y.serit(v, "sargi", "H", {"akis": 11.0, "bosluk": 0.3, "yuru": 0.0})
	n.add_child(sg)
	var tut := {"m": m}   # model gecikmede silinebilir: sözlükten okunur
	O.surec(n, 0.85, func(x: float):
		var mm = tut["m"]
		if mm == null or not is_instance_valid(mm) or mm.skel == null or not is_instance_valid(mm.skel):
			n.visible = false
			return
		var el := _kemik(mm, "RightHand")
		var kol := _kemik(mm, "RightLowerArm")
		if el == Vector3.INF or kol == Vector3.INF or el.distance_to(kol) < 0.01:
			return
		var yon := (el - kol).normalized()
		var sik := clampf((x - 0.15) / 0.15, 0.0, 1.0)   # kol uzanırken öne sıkışır
		n.global_transform = Transform3D(Y.taban(yon), el + yon * (0.05 + 0.12 * sik))
		n.scale = Vector3(1.0 - 0.4 * sik, 1.0 - 0.4 * sik, 1.0 + 0.3 * sik)
		sg.rotation.z += 0.35
		sg.set_instance_shader_parameter("yuru", 2.0 * clampf(x / 0.15, 0.0, 1.0))
		sg.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.35, 0.0, 1.0)))


## Boğum hizasında kısa helezon: öne açılır, tozu iter, 0.3 sn'de söner
static func _helezon(v: Dictionary, p: Vector3, d: Vector3, vurdu: bool) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_transform = Transform3D(Y.taban(d), p - d * 0.6)
	var hm := Y.serit(v, "helezon", "H", {"akis": 12.0, "bosluk": 0.15})
	n.add_child(hm)
	var s := 1.0 if vurdu else 0.75
	Y.oynat(n, [hm], 0.06, 0.06, 0.2, func(x: float):
		n.scale = Vector3.ONE * s * (0.5 + 0.7 * x)
		hm.rotation.z += 0.3)
	var mc := Y.mercek(1.6 * s)
	O.sahne().add_child(mc)
	mc.global_position = p
	O.surec(mc, 0.2, func(x: float):
		mc.set_instance_shader_parameter("guc", 1.8 * (1.0 - x / 0.2)))
	var g := FutonLib.floor_at(p)
	if p.y - g.y < 2.2:
		Y.toz(g + Vector3.UP * 0.15 + d * 0.8, 8, 0.4, (d + Vector3.UP * 0.4).normalized(), 30.0, 3.0, 7.0, 0.8)
		O.YI.ekle(g + d * 1.5, 2.0, O.YI.RUZGAR, 0.7, d, 1.0)
	Sfx.play("whoosh", p, 0.9, 0.55)   # darbe
