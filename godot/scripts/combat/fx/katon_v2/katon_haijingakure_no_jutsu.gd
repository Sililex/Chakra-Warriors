extends RefCounted
## Katon: Haijingakure no Jutsu v2 (Katon rehberi kart 20, palet K): içinde sönük közler yüzen GENİŞ KÜL ÖRTÜSÜ.
## Etkin gönderici: PathJutsu (p_katon_haijingakure_no_jutsu → katon_g6.haijingakure). Oynanış birebir: 22 m içindeki düşmanlar
## 4 sn hedef kaybeder, yapanın modeli 4 sn görünmez, oyuncuya 4 sn "henge_ash" (hız 1.2). Hasar satırı yok (eskisinde de yok).
## Görsel: plan/blender/katon/v2/katon_haijingakure_no_jutsu.py. Dünyada atıldığı yerde kalan perde: altta sık yassı kül katmanları,
## üstte aralıklı öbekler (altı koyu üstü açık), içinde kısa görünen sönük közler, yer yer küçük kızarmalar; 4 sn sonra dıştan içe seyrelir.
## Kullanıcıya bağlı kısa katman: görüş hattına serilen kül bandı (0.6 sn); gizlenen kişiyi izleyen parçacık / ışık YOK.

const ID := "katon_haijingakure_no_jutsu"
const BOYA := {
	"kul": [Vector3(0.10, 0.08, 0.085), Vector3(0.25, 0.195, 0.17), Vector3(0.47, 0.37, 0.285), Vector3(0.68, 0.53, 0.38), {"sik": Vector2(2.6, 7.0), "kontrast": 1.0, "yirt": 0.62, "delik": 0.24, "kontur": 0.03}],
	"kizar": [Vector3(0.1, 0.008, 0.012), Vector3(0.55, 0.05, 0.012), Vector3(1.5, 0.35, 0.03), Vector3(2.4, 1.1, 0.1), {"sik": Vector2(4, 4), "kontrast": 1.5, "yirt": 0.6, "delik": 0.1, "kontur": 0.1}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/katon_v2/yardim_16_22.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (zorlanan), 0.5 sn toparlanma; kendi 60 kare/sn klibi (kül iki yana dağıtılır)
const PANIM := {"base": "breath", "bl": "k_katon_haijingakure_no_jutsu", "pre": 0.7, "post": 0.5, "kendi": true}
const GIZ := 4.0      # gizlenme süresi (oynanış)
const SEYREL := 2.0   # perdenin dıştan içe seyrelmesi (yalnız görsel)
const PERDE := [Color("3A3032"), Color("85705F"), Color("D9BE9C")]   # kül: koyu iç, sıcak gri, güneş alan üst
const KUL := ["CCA079", "CCA079", "A68A6E", "796458", "594A4A", "382F34"]
const SONUK := ["FF7214", "C8401A", "7A2614"]   # sönük köz


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var g: Vector3 = pj.gp(c.global_position)
	var fd: Vector3 = c.face_dir() if c.has_method("face_dir") else -c.global_basis.z
	_serpinti(pj, c, fd)
	_perde(pj, v, g, fd)
	# --- oynanış (katon_g6.haijingakure'den birebir)
	for e in pj.enemies_near(c, c.global_position, 22.0):
		if e.has_method("lose_target"):
			e.lose_target(4.0)
	if c.get("model"):
		c.model.visible = false
		var cw = O.zb(c)
		pj.after(4.0, func():
			var c2 = cw.get_ref()
			if is_instance_valid(c2):
				c2.model.visible = true)
	if c is Player:
		Buffs.add("henge_ash", 4.0, {"speed": 1.2})
	Sfx.play("poof", c.global_position, 0.6)
	Sfx.play("wind", c.global_position, 0.4, 0.55)   # boğuk kum akışı


## Omuz-çene dönüşüyle ağızdan görüş hattına serilen kül bandı: soldan sağa süpürülür, önde şişip perdeye karışır
static func _serpinti(pj, c: Node3D, fd: Vector3) -> void:
	var mo: Vector3 = KA.agiz(pj, c)
	LazyFx.g("IburiV2").duman(pj, 22, 0.95, func(i: int, el: float) -> Array:
		var z := el - 0.018 * i
		if z <= 0.0:
			return [mo, Vector3.ZERO, Vector3.UP, 0.0, 1.0, 0.0]
		var u := clampf(z / 0.55, 0.0, 1.0)
		var yon := fd.rotated(Vector3.UP, deg_to_rad(lerpf(38.0, -38.0, i / 21.0)))
		var p := mo + yon * (0.25 + 4.4 * (1.0 - pow(1.0 - u, 2.2))) + Vector3.DOWN * 0.9 * u * u
		var s := 0.10 + 0.75 * u
		return [p, Vector3(s * 0.8, s * 1.15, s * 0.8), yon, 0.35 + 0.4 * float(i % 3 == 0), smoothstep(0.55, 0.95, z / 0.55 * 0.62), 0.0], PERDE)


## Dünyada kalan kül perdesi (atıldığı yer): katmanlar merkezden dışa kabarır, GIZ boyunca durur, sonra dıştan içe seyrelir
static func _perde(pj, v: Dictionary, g: Vector3, fd: Vector3) -> void:
	var uzak := O.kamera_uzak(g)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = g
	# altta sık, yere basık büyük loblar; üstte aralıklı öbekler. Merkezden dışa kabarır, dıştan içe seyrelir.
	var n := 66 if uzak < 50.0 else 34
	var P := []
	for i in n:
		var ust: bool = i % 4 == 3
		var a := i * 2.4 + randf_range(-0.2, 0.2)
		var r := sqrt((i + 0.5) / n) * (6.4 if not ust else 5.0)
		var q := g + fd * 1.5 + Vector3(cos(a) * r, 0.0, sin(a) * r)
		var bb := randf_range(1.05, 1.55) * (0.85 if ust else 1.0)
		q.y = Y.zemin(q) + (randf_range(1.9, 3.1) if ust else randf_range(0.35, 1.0)) * (1.0 - 0.35 * r / 6.4)
		P.append([q, bb, r, randf() * TAU, Vector3(-sin(a), 0.25, cos(a)), ust])
	LazyFx.g("IburiV2").duman(pj, n, GIZ + SEYREL, func(i: int, el: float) -> Array:
		var e: Array = P[i]
		var r: float = e[2]
		var kab := 1.0 - pow(1.0 - clampf((el - r * 0.045) / 0.55, 0.0, 1.0), 3.0)
		var sey := clampf((el - GIZ) / SEYREL, 0.0, 1.0)
		var es := clampf(sey * 1.7 - (1.0 - r / 6.5) * 0.7, 0.0, 1.0)
		var f: float = e[3]
		var q: Vector3 = (e[0] as Vector3) + (e[4] as Vector3) * 0.22 * el + Vector3.UP * 0.10 * sin(el * 1.1 + f)
		q = (g + Vector3.UP * 0.4).lerp(q, 0.35 + 0.65 * kab)
		var km := pj.get_viewport().get_camera_3d() as Camera3D
		var yk := clampf((float(e[1]) + 2.2 - km.global_position.distance_to(q)) / 2.0, 0.0, 0.95) if km else 0.0   # kameranın dibindeki kat açılır
		var s: float = float(e[1]) * maxf(0.03, kab) * (1.0 + 0.05 * sin(el * 1.7 + f))
		var koz := pow(maxf(0.0, sin(el * 2.3 + f * 3.0)), 12.0) * (1.0 - sey) if i % 5 == 0 else 0.0                  # an be an yerel kızarma
		return [q, Vector3(s * 1.15, s * (0.85 if e[5] else 0.72), s * 1.15), Vector3.UP, 0.55 if e[5] else 0.25, maxf(es, yk), koz * 0.6], PERDE)
	# içinde kısa görünen sönük közler (perdede sabit; kişiyi izlemez)
	var kr: GPUParticles3D = null
	if uzak < 45.0:
		kr = Y.zerre(26 if uzak < 20.0 else 10, 1.0, Vector3.UP, 180.0, 0.2, 0.9, SONUK, false, false, 0.15)
		(kr.process_material as ParticleProcessMaterial).emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		(kr.process_material as ParticleProcessMaterial).emission_box_extents = Vector3(6.0, 1.6, 6.0)
		(kr.process_material as ParticleProcessMaterial).scale_min = 0.4
		(kr.process_material as ParticleProcessMaterial).scale_max = 0.8
		kr.lifetime = 0.5
		kr.position = Vector3(0, 1.5, 0) + fd * 1.5
		kok.add_child(kr)
	var isk := O.isik(kok, 1.2, 9.0, Color(1.0, 0.45, 0.2))
	if isk:
		isk.position = Vector3(0, 1.0, 0)
	Y.iz((v["t"] as Dictionary).get("kul"), g + fd * 1.5, 13.0, 13.0, GIZ + 2.0)
	var st := {"kz": 0.0, "cz": 0.0}
	O.surec(kok, GIZ + SEYREL, func(x: float):
		var dt := 1.0 / maxf(1.0, Engine.get_frames_per_second())
		var sey := clampf((x - GIZ) / SEYREL, 0.0, 1.0)
		if kr:
			kr.emitting = sey < 0.4
		if isk:
			isk.light_energy = 1.2 * (1.0 - sey) * (0.8 + 0.2 * sin(x * 9.0))
		# yer yer küçük yerel kızarma (alt katmanda, an be an)
		st["kz"] += dt
		if st["kz"] > 0.35 and sey < 0.6 and uzak < 40.0:
			st["kz"] = 0.0
			var a := randf() * TAU
			var rr := randf_range(0.5, 5.5)
			var kp := g + fd * 1.5 + Vector3(cos(a) * rr, 0, sin(a) * rr)
			_kizar(v, Vector3(kp.x, Y.zemin(kp) + randf_range(0.0, 0.6), kp.z))
		# seyrek cızırtı
		st["cz"] += dt
		if st["cz"] > 0.8 and sey < 0.5:
			st["cz"] = 0.0
			Sfx.play("fire", g + Vector3(randf_range(-4, 4), 1, randf_range(-4, 4)), randf_range(1.4, 1.8), 0.18))


static func _kizar(v: Dictionary, p: Vector3) -> void:
	var k := O.mi(v, "kizar", _boya("kizar"), {"dalga": 0.02, "salinim": 0.03, "akis": 2.0, "isi": 0.4})
	O.sahne().add_child(k)
	k.global_position = p
	k.rotation.y = randf() * TAU
	var sc := randf_range(1.6, 2.6)
	O.surec(k, 0.55, func(x: float):
		var u := x / 0.55
		k.scale = Vector3.ONE * sc * sin(minf(1.0, u * 1.4) * PI * 0.5 + 0.05)
		k.set_instance_shader_parameter("isi", 0.55 - 0.5 * u)
		k.set_instance_shader_parameter("sonum", clampf((u - 0.5) / 0.5, 0.0, 1.0)))
