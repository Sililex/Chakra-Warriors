extends RefCounted
## 086 Mekura Awa v2 (Suiton rehberi): yüz hizasında parlayıp hedef takibini bozan küçük mercek zarlar.
## Oynanış eskisiyle birebir (suiton_g11.mekura_awa): meşguliyet 0.5, menzil 20; 0.2 sn sonra elden 6 mercek, hedefin 1.6 m yüksekliğine
## (±0.4 / ±0.3 sapma) 0.4 + k*0.05 sn'de süzülür ve orada patlar; 0.55 sn'de hedef 4 sn yapanı kaybeder.
## Görsel: plan/blender/suiton/v2/mekura_awa.py → data/fx_mekura_awa.bin. Mercekler hedefe dönük yükselir, yüzde açılıp hemen sönen
## dört kollu ışık yıldızı (mürekkep yok, ekran flaşı yok); kayıp süresince göz hizasında küçük pırıltı (yalnız o kişide, ölünce silinir).

const ID := "mekura_awa"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const AW := preload("res://scripts/combat/fx/suiton_v2/s081_awa.gd")
const ISIK := ["FFFFFF", "E4FBFF", "8FDCF2"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.5)
	var H := {"tt": pj.tg(c, t, 20.0)}   # hedef sonradan silinebilir: tutucu sözlük
	pj.after(0.2, func():
		var tt = H.tt
		if not pj.live(c) or not is_instance_valid(tt):
			return
		var el: Vector3 = pj.hand_pos(c, true)
		for k in 6:
			var b := Node3D.new()
			pj.scene_add(b, el)
			var mm := O.mi(v, "mercek", AW.zar(), {"titre": 0.006, "kalin": 1.3})
			b.add_child(mm)
			b.scale = Vector3.ONE * 0.3
			var hp: Vector3 = tt.global_position + Vector3.UP * 1.6 + Vector3(randf_range(-0.4, 0.4), randf_range(-0.3, 0.3), randf_range(-0.4, 0.4))
			var sure := 0.4 + k * 0.05
			var tw = b.create_tween()
			tw.tween_method(func(x: float):
				var u := x / sure
				var e := u * u * (3.0 - 2.0 * u)
				b.global_position = el.lerp(hp, e) + Vector3.UP * sin(u * PI) * 0.35
				b.scale = Vector3.ONE * (0.3 + 0.7 * minf(1.0, u * 3.0))
				var d := hp - b.global_position
				if d.length() > 0.05:
					b.look_at(b.global_position + d, Vector3.UP), 0.0, sure, sure)
			tw.tween_callback(func():
				_parla(v, b.global_position)
				b.queue_free())
		pj.after(0.55, func():
			var t2 = H.tt
			if is_instance_valid(t2) and pj.live(t2) and t2.has_method("lose_target"):
				t2.lose_target(4.0)
				_pirilti(v, t2)))
	Sfx.play("water", c.global_position, 1.7)


## Yüzde açılıp hemen sönen ışık yıldızı (kameraya döner): 0.05 sn açılır, 0.18 sn'de söner
static func _parla(v: Dictionary, p: Vector3) -> void:
	var y := Node3D.new()
	O.sahne().add_child(y)
	y.global_position = p
	var cam := (Engine.get_main_loop() as SceneTree).root.get_viewport().get_camera_3d()
	if cam:
		var d := cam.global_position - p
		if d.length() > 0.1:
			y.look_at(p + d, Vector3.UP if absf(d.normalized().y) < 0.95 else Vector3.RIGHT)
	y.rotate_object_local(Vector3.FORWARD, randf_range(-0.4, 0.4))
	var m := O.mi(v, "yildiz", AW.oz(ISIK, 1.7), {})
	y.add_child(m)
	O.surec(y, 0.22, func(x: float):
		var b := clampf(x / 0.05, 0.0, 1.0)
		y.scale = Vector3.ONE * (0.2 + 0.8 * b) * (1.0 - 0.5 * clampf((x - 0.05) / 0.17, 0.0, 1.0))
		m.set_instance_shader_parameter("parla", 1.0 - b * 0.3)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.06) / 0.16, 0.0, 1.0)))
	Sfx.play("pop", p, 2.2, 0.35)


## Kayıp süresi (4 sn) boyunca göz hizasında dönen iki küçük pırıltı; hedefin çocuğu (ölünce / silinince birlikte gider)
static func _pirilti(v: Dictionary, e: Node3D) -> void:
	if O.kamera_uzak(e.global_position) > 30.0:
		return
	var boy := float(e.get("height")) if e.get("height") != null else 1.8
	var kok := Node3D.new()
	e.add_child(kok)
	kok.position = Vector3(0, boy * 0.9, 0)
	var ps: Array = []
	for i in 2:
		var m := O.mi(v, "kivilcim", AW.oz(ISIK, 1.4), {})
		kok.add_child(m)
		ps.append(m)
	O.surec(kok, 4.0, func(x: float):
		var cam := (Engine.get_main_loop() as SceneTree).root.get_viewport().get_camera_3d()
		for i in 2:
			var m: MeshInstance3D = ps[i]
			var a := x * 3.2 + i * PI
			m.position = Vector3(cos(a) * 0.28, 0.05 * sin(x * 7.0 + i), sin(a) * 0.28)
			if cam:
				m.look_at(cam.global_position, Vector3.UP)
			var tit := 0.6 + 0.4 * absf(sin(x * 9.0 + i * 1.7))
			m.scale = Vector3.ONE * tit * (1.0 - clampf((x - 3.6) / 0.4, 0.0, 1.0)))
