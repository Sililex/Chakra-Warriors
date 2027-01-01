extends RefCounted
## Kamaitachi no Jutsu v2 (Fūton rehberi kart 009, palet B): yelpaze genişliğinden doğan tek kesici yay.
## Oynanış eskisiyle birebir (futon_g3.kamaitachi_no_jutsu): meşguliyet 0.9, savuruş hareketi, elde yelpaze yoksa Temari yelpazesi
## (üç ay, 1.1 sn); 0.12 sn sonra 24 m / 30° / 4 m alan vuruşu (çarpan 1.3, savurma 18, kaldırma 4, ağır, kanama 4), sarsıntı 0.6;
## 0.1 + k × 0.11 sn'de (k çift) 3 + 2.2k m önde yarık zemin (0.9 m, 5 sn).
## Görsel: plan/blender/futon/v2/kamaitachi_no_jutsu.py → data/fx_kamaitachi_no_jutsu.bin. Tek yay: önce orta açılır, uçlar savuruş
## yönüne göre geriden gelir (sol uç daha geride), 0.5 sn'de 24 m'ye giderken alanın genişliğine açılır; sonunda keskin ön kenar iki yana
## yırtılıp söner. Yerde arkasında kısa tarak izleri, çimen yatar, toz (zeminin rengi) yayı geriden izler. Art arda yay yok.

const ID := "kamaitachi_no_jutsu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f0110_yardim.gd")
const FL := preload("res://scripts/combat/fx/lib/futon_lib.gd")
const T := 0.5


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	pj.anim(c, "slash_c", 1.2)
	var d = pj.fwd(c, t)
	var yd := _yatay(d)
	if not ["temari_ogi", "yelpaze", "bashosen", "gunbai"].has(pj._held_or(c, "")) and c.get("model") != null:   # elde yelpaze yoksa Temari yelpazesi (üç ay açık)
		c.model.hold_temp("temari_ogi_3", 1.1, "Right")
	var hc := Y.zayif(c)
	pj.after(0.12, func():
		var cc = Y.al(hc)
		if cc == null:
			return
		_gorsel(cc.global_position, yd)
		for k in 9:
			pj.after(0.1 + k * 0.11, func():
				var c2 = Y.al(hc)
				if c2 == null:
					return
				if k % 2 == 0:
					GroundFX.add(pj.gp(c2.global_position + d * (3.0 + k * 2.2)), "cracked", 0.9, 5.0))   # yarık zemin üstünden geçeni yavaşlatır
		Combat.hit_zone(cc, cc.global_position, d, 24.0, 30.0, 4.0, pj.inf(cc, ID, 1.3, {"knock": 18.0, "launch": 4.0, "kind": "heavy", "element": "fuuton", "bleed": 4.0, "dir": d}))
		pj.shake(0.6))
	Sfx.play("wind", c.global_position, 0.5)


static func _gorsel(cp: Vector3, yd: Vector3) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var B := O.akim("B")
	var g0 := FL.floor_at(cp)
	var kok := Node3D.new()
	Y.koy(kok, Vector3(cp.x, g0.y, cp.z), yd)
	var yR := O.mi(v, "yay_R", B, {"bosluk": 0.08, "akis": 6.0, "yuru": 0.0})
	var yL := O.mi(v, "yay_L", B, {"bosluk": 0.08, "akis": 6.0, "yuru": 0.0})
	var pR := Node3D.new()
	var pL := Node3D.new()
	pR.add_child(yR)
	pL.add_child(yL)
	kok.add_child(pR)
	kok.add_child(pL)
	var iz: MeshInstance3D = null
	if O.kamera_uzak(cp) < 60.0:
		iz = O.mi(v, "iz", B, {"bosluk": 0.3, "akis": 3.0, "yuru": 0.0})
		kok.add_child(iz)
	Sfx.play("wind", cp + yd * 2.0, 2.3, 0.45)   # tek kesiş
	var st := {"z": 0.0}
	O.surec(kok, 0.85, func(x: float):
		var u := clampf(x / T, 0.0, 1.0)
		var e := 1.0 - (1.0 - u) * (1.0 - u)
		var dist := 2.0 + 22.0 * e
		var w := dist * 0.577 * 0.9   # 30° yarım açının genişliği
		var yir := clampf((x - 0.42) / 0.18, 0.0, 1.0)
		for q in [[pR, yR, 1.0], [pL, yL, -1.0]]:
			var p: Node3D = q[0]
			var m: MeshInstance3D = q[1]
			var s: float = q[2]
			p.position = Vector3(s * yir * 0.6, 1.2, -dist)
			p.rotation.y = s * yir * 0.35
			p.scale = Vector3(w, 6.0, 1.2 + dist * 0.12)
			m.set_instance_shader_parameter("yuru", minf(2.0, x / 0.12 * 1.02))
			m.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.2, 0.0, 1.0))
		if iz:
			iz.position = Vector3(0, 0.03, -maxf(1.5, dist - 3.0))
			iz.scale = Vector3(w * 0.8, 1.0, 3.0)
			iz.set_instance_shader_parameter("yuru", minf(2.0, x / 0.15 * 2.0))
			iz.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.4, 0.0, 1.0))
		if x < T and x - st["z"] >= 0.08:
			st["z"] = x
			var fp: Vector3 = kok.global_transform * Vector3(0, 0, -dist + 1.0)
			Y.zemin(fp, maxf(1.5, w * 0.5), yd, 5, 0.9, true))
