extends RefCounted
## Raiton: Denki Ito Wana v2 (Raiton rehberi kart 067, palet J): yere saplı iki kunai arasına gerilen elektrik teli; değeni çarpar.
## Oynanış eskisiyle birebir (raiton_g4.kaminarimon_denki_ito): meşguliyet 0.6; nişan yönünde 6 m önde, 4 m sağ / sola iki kunai (oyundaki
## kunai modeli, 8 sn), tel zeminden 1 m yukarıda; 8 sn boyunca her 0.15 sn'de tel orta noktasına 4.5 m içindeki düşmanlardan tele 1 m'den
## yakın olan: sersemletme 1.0, hasar 0.3 (hafif, savurma 2).
## Görsel: plan/blender/raiton/v2/kaminarimon_denki_ito.py → data/fx_kaminarimon_denki_ito.bin. Önce iki sabitleme düğümü yanar, tel 0.15 sn'de
## bir uçtan öbürüne gerilir; beklerken kısa darbeler uçtan uca koşar (arası boş); temasta hedefe kanal atlar ve iki yana eşzamanlı dalga
## uçlara kaçar; 8 sn'de tel ve düğümler söner, yeniden parlamaz.

const ID := "kaminarimon_denki_ito"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const SURE := 8.0


static func _kunai() -> Node3D:   # oyundaki kunai modeli (kabza 0, namlu +Z) → kök -Z'ye bakan düğüm
	var n := Node3D.new()
	var mi := MeshInstance3D.new()
	mi.mesh = CharacterModel.bl_weapon_mesh("kunai")
	mi.rotation_degrees = Vector3(0, 180, 0)
	n.add_child(mi)
	return n


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.6)
	var d: Vector3 = pj.fwd(c, t)
	var side := d.cross(Vector3.UP).normalized()
	var ga: Vector3 = pj.gp(c.global_position + d * 6.0 + side * 4.0)
	var gb: Vector3 = pj.gp(c.global_position + d * 6.0 - side * 4.0)
	var a := ga + Vector3.UP
	var b := gb + Vector3.UP
	for q in [ga, gb]:   # iki kunai yere saplanır; tel sap hizasından gerilir
		var k = _kunai()
		pj.get_tree().current_scene.add_child(k)
		k.global_position = q + Vector3.UP * 0.25
		k.look_at(q - Vector3.UP, d)
		pj.free_after(SURE, k)
	var tel: Node3D = null
	if not v.is_empty():
		tel = _tel(v, a, b)
	var tw: WeakRef = weakref(tel) if tel else null
	var cw: WeakRef = weakref(c)
	pj.every(SURE, 0.15, func(_i, _k):
		var cx = cw.get_ref()
		if cx == null:
			return
		for e in pj.enemies_near(cx, (a + b) * 0.5, 4.5):
			var p: Vector3 = e.global_position + Vector3.UP
			var ab := b - a
			var tpar := clampf((p - a).dot(ab) / ab.length_squared(), 0.0, 1.0)
			if (a + ab * tpar).distance_to(p) < 1.0:
				pj.st(e, "stun", 1.0)
				e.take_hit(pj.inf(cx, ID, 0.3, {"knock": 2.0, "kind": "light", "element": "raiton"}))
				var tx = tw.get_ref() if tw else null
				if tx != null and is_instance_valid(tx):
					_tetik(v, tx, a, b, tpar, p), Callable())
	Sfx.play("chidori", c.global_position, 1.6)


## Kurulum → bekleme (darbeler) → tükenme; kök a'da, -Z b'ye bakar, boy L
static func _tel(v: Dictionary, a: Vector3, b: Vector3) -> Node3D:
	var L := a.distance_to(b)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_transform = Transform3D(Basis.looking_at((b - a).normalized(), Vector3.UP), a)
	var J := O.simsek("J", 1.6)
	var tl := Node3D.new()
	tl.scale = Vector3(1, 1, L)
	kok.add_child(tl)
	var tm := O.mi(v, "sert_tel", J, {"yuru": 0.0, "titre": 0.006, "sik": 12.0})
	tl.add_child(tm)
	var dg: Array = []
	for z in [0.0, -L]:
		var m := O.mi(v, "sert_dugum", J, {"titre": 0.015, "sik": 14.0})
		m.position = Vector3(0, 0, z)
		kok.add_child(m)
		dg.append(m)
	var drb: Array = []
	for i in 2:
		var m := O.mi(v, "sert_darbe", O.simsek("J", 1.9), {"titre": 0.01, "sik": 24.0})
		m.visible = false
		kok.add_child(m)
		drb.append(m)
	var ses := AudioStreamPlayer3D.new()
	ses.stream = Sfx._pick("chidori")
	ses.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.25))
	ses.pitch_scale = 1.8
	ses.unit_size = 4.0
	kok.add_child(ses)
	ses.position = Vector3(0, 0, -L * 0.5)
	ses.play()
	O.surec(kok, SURE + 0.3, func(x: float):
		kok.set_meta("_t", x)
		var son := clampf((x - SURE) / 0.3, 0.0, 1.0)
		for i in 2:
			var m: MeshInstance3D = dg[i]
			m.set_instance_shader_parameter("sonum", maxf(son, 1.0 - clampf(x / 0.06, 0.0, 1.0)))
			m.rotation.z = floor(x * 10.0) * 1.1 + i
		tm.set_instance_shader_parameter("yuru", clampf((x - 0.05) / 0.15, 0.0, 1.0) * 1.02)
		tm.set_instance_shader_parameter("sonum", son)
		tm.set_instance_shader_parameter("guc", 0.85 + 0.15 * sin(x * 37.0))
		# bekleme: iki darbe sırayla uçtan uca koşar (her biri 0.32 sn, aralarında boşluk)
		for i in 2:
			var m: MeshInstance3D = drb[i]
			var u := fmod(x + i * 0.47, 0.94) / 0.32
			m.visible = x > 0.2 and x < SURE and u < 1.0 and not kok.has_meta("tetik")
			if m.visible:
				m.position = Vector3(0, 0, -L * u)
				m.rotation.z = x * 30.0
		if kok.has_meta("tetik") and x - float(kok.get_meta("tetik")) > 0.25:
			kok.remove_meta("tetik")
		if son >= 1.0:
			ses.stop())
	return kok


## Temas: hedefe kanal atlar; temasın iki yanından eşzamanlı dalga uçlara kaçar
static func _tetik(v: Dictionary, tel: Node3D, a: Vector3, b: Vector3, tpar: float, p: Vector3) -> void:
	var L := a.distance_to(b)
	tel.set_meta("tetik", float(tel.get_meta("_t", 0.0)))   # bekleme darbeleri temas süresince durur
	var cp := a + (b - a) * tpar
	var kn := Node3D.new()
	O.sahne().add_child(kn)
	var dd := (p - cp)
	if dd.length() > 0.05:
		kn.global_transform = Transform3D(Basis.looking_at(dd.normalized(), Vector3.UP if absf(dd.normalized().y) < 0.95 else Vector3.RIGHT), cp)
		kn.scale = Vector3(1, 1, dd.length())
	else:
		kn.global_position = cp
	var km := O.mi(v, "sert_atla", O.simsek("J", 1.9), {"titre": 0.03, "sik": 26.0, "yuru": 0.0})
	kn.add_child(km)
	var dl := Node3D.new()
	O.sahne().add_child(dl)
	dl.global_transform = tel.global_transform
	var ws: Array = []
	for s in [1.0, -1.0]:
		var m := O.mi(v, "sert_darbe", O.simsek("J", 2.0), {"titre": 0.01, "sik": 24.0})
		dl.add_child(m)
		ws.append([m, s])
	var l := O.isik(kn, 3.0, 5.0)
	O.surec(kn, 0.3, func(x: float):
		km.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 1.0) * 1.05)
		km.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.2, 0.0, 1.0))
		if l:
			l.light_energy = 3.0 * (1.0 - x / 0.3))
	O.surec(dl, 0.25, func(x: float):
		var u := x / 0.25
		for w in ws:
			var m: MeshInstance3D = w[0]
			var z := tpar + float(w[1]) * u * (1.0 - tpar if float(w[1]) > 0.0 else tpar)
			m.position = Vector3(0, 0, -L * z)
			m.rotation.z = x * 40.0
			m.set_instance_shader_parameter("sonum", clampf((u - 0.6) / 0.4, 0.0, 1.0)))
	Sfx.play("zap", cp, 1.7, 0.5)
