extends RefCounted
## Doton: Iwa no Michi v2 (Doton rehberi kart 045, palet T): hedefe doğru sıra sıra açılan kaya dişleri.
## Oynanış eskisiyle birebir (path_jutsu.p_doton_iwa_no_michi): meşguliyet 0.7, yön = hedefe / nişana; 9 diş çağıranın
## 2 + k * 1.6 m önünde, k * 0.06 sn arayla; her dişte 1.4 m yarıçaplı isabet (hasar 0.35, geri itme 4, kaldırma 6, ağır, doton);
## diş 0.15 sn'de kalkar, 1 sn durur, 0.35 sn'de iner (çarpışma yoktu, yok). Toprak sesi.
## Görsel (plan/blender/doton/v2/doton_iwa_no_michi.py → data/fx_doton_iwa_no_michi.bin): ön ayaktan kırık zemin hattı ileri yürür,
## her yeni diş bir öncekinin önünden çıkar (hedefe yatık, kök bloğu + kaymış sivri kama); toz alçakta ve arkada kalır, yeni ucu
## gizlemez; son çıkış iri kama; inen dişler dipten ufalanıp yerinde kısa sırt bırakır, sırtlar da hızla söner. Yaklaşan ritmik vuruş.

const ID := "doton_iwa_no_michi"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/doton_v2/yardim_d41.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var d = pj.fwd(c, t)
	var v := O.yukle(ID)
	var bas: Vector3 = c.global_position + d * 0.4
	for k in 9:
		var q = c.global_position + d * (2.0 + k * 1.6)
		if not v.is_empty():
			_dis(pj, v, q, d, k, bas if k == 0 else c.global_position + d * (2.0 + (k - 1) * 1.6))
		pj.after(k * 0.06, func():
			pj.hit(c, pj.gp(q) + Vector3.UP, 1.4, pj.inf(c, ID, 0.35, {"knock": 4.0, "launch": 6.0, "kind": "heavy", "element": "doton"})))
	Sfx.play("earth", c.global_position, 1.0)


static func _dis(pj, v: Dictionary, q: Vector3, d: Vector3, k: int, onceki: Vector3) -> void:
	var gecik := k * 0.06
	var T := O.tas("T")
	var son := k == 8
	var g: Vector3 = pj.gp(q)
	var ty := Y.taban(q, 0.5)
	var uzak := O.kamera_uzak(g)
	var boy := 2.0 + k * 0.1
	var m := O.mi(v, "tas_kama" if son else "tas_dis%d" % (k % 3), T)
	O.sahne().add_child(m)
	var b := Basis.looking_at(d, Vector3.UP) * Basis.from_euler(Vector3(randf_range(-0.15, 0.15), randf_range(-0.3, 0.3), randf_range(-0.15, 0.15)))
	m.global_basis = b * Basis.from_scale(Vector3(1, 1.0 if son else boy / 2.0, 1))
	var dip := boy + 0.7 if not son else 3.3
	m.global_position = Vector3(g.x, ty - dip, g.z)
	m.visible = false
	var sr: MeshInstance3D = null
	if not son:
		sr = O.mi(v, "tas_sirt", T)
		sr.visible = false
		O.sahne().add_child(sr)
		sr.global_basis = Basis.looking_at(d, Vector3.UP) * Basis(Vector3.UP, randf_range(-0.3, 0.3))
	var h := {"ilk": false}
	# kırık hat önceki dişten bu dişe yürür (bir öncekinin önünden çıkar)
	var orta := (onceki + q) * 0.5
	var hl := (q - onceki).length()
	pj.after(maxf(0.0, gecik - 0.03), func():
		Y.iz(v, "hat", pj.gp(orta), Vector2(1.1, hl + 0.4), atan2(d.x, d.z), 1.6, 0.5))
	O.surec(m, gecik + 1.55 + (0.0 if son else 0.9), func(tm: float):
		var w := tm - gecik
		if w < 0.0:
			return
		if not h["ilk"]:
			h["ilk"] = true
			m.visible = true
			Sfx.play("land", g, 0.65 + k * 0.035, 0.35 + k * 0.02)
			if son:
				Sfx.play("earth", g, 0.8, 0.5)
			Y.iz(v, "catlak", g, Vector2(2.2, 2.2) * (1.4 if son else 1.0), randf() * TAU, 1.3, 0.4)
			O.YI.ekle(g, 1.2, O.YI.YARIK, 3.0)
			# toz alçakta ve arkada (yeni ucu gizlemez)
			Y.toz(g + Vector3.UP * 0.1 - d * 0.4, 6, 0.4, (Vector3.UP * 0.4 - d).normalized(), 40.0, 1.0, 2.6, ["C9A57E", "7A5A45"], 0.6)
			if uzak < 30.0:
				for i in 2:
					var yan: Vector3 = d.cross(Vector3.UP) * (1.0 if i == 0 else -1.0)
					Y.savur(v, "tas_parca%d" % i, T, g + Vector3.UP * 0.3, yan * randf_range(1.5, 3.0) + Vector3.UP * randf_range(3.0, 5.0) - d * 0.5, randf_range(0.8, 1.2), 0.8, g.y)
		if w < 1.15:   # 0.15 sn geri taşan çıkış, 1 sn bekleme
			m.global_position.y = ty - dip * (1.0 - Y.geri(w / 0.15))
			m.set_instance_shader_parameter("titre", 0.03 if w < 0.15 else 0.0)
		else:   # 0.35 sn: dipten ufalanarak iner, yerinde kısa sırt kalır
			var u := clampf((w - 1.15) / 0.35, 0.0, 1.0)
			m.global_position.y = ty - dip * 0.55 * u * u
			m.set_instance_shader_parameter("titre", 0.02)
			m.set_instance_shader_parameter("sonum", u)
			if sr:
				if not sr.visible:
					sr.visible = true
					Y.toz(g + Vector3.UP * 0.1, 5, 0.4, Vector3.UP, 60.0, 0.8, 2.0, ["B39470", "5E4838"], 0.6)
				var su := clampf((w - 1.15) / 0.08, 0.0, 1.0)
				var sson := clampf((w - 1.9) / 0.5, 0.0, 1.0)
				sr.global_position = Vector3(g.x, ty - 0.5 * (1.0 - su) - 0.3 * sson, g.z)
				sr.set_instance_shader_parameter("sonum", sson))
	if sr:
		m.tree_exiting.connect(sr.queue_free)
