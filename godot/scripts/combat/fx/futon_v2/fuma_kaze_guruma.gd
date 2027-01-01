extends RefCounted
## Fūma Shuriken: Kage Fūsha v2 (Fūton rehberi kart 036, palet D): dört kıvrık metal kanatlı dev Fūma shuriken.
## Oynanış eskisiyle birebir (FutonFXD.fuma_kaze_guruma): 3 sn boyunca 1/30 sn adımla atanın çevresinde 8 m yarıçap, 1.4 m yükseklikte
## yörünge (adım başına 0.16 rad), 2.2 m içindeki düşmana kişi başı 0.6 sn arayla isabet (hasar 0.6, savurma 9, ağır); bitince söner.
## Görsel: plan/blender/futon/v2/fuma_kaze_guruma.py → data/fx_fuma_kaze_guruma.bin. Tek silah (ikinci silah yok).
## Gövde: açık göbek deliği, geriye süpürülmüş dört kanat, bilenmiş açık çelik kenar; sahne ışığı alır; her karede döner (21 rad/sn,
## 60 kare/sn'de kare başı 20°: ters dönüyormuş gibi görünmez). İz: dönüş kavsini izleyen yatay hava şeridi (gövdeden ayrı kök).
## Her isabette ayrı metal kıvılcım; alçakta yerden toz; sonda iz göbeğe toplanır ve silah küçülerek kaybolur.

const ID := "fuma_kaze_guruma"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const R := 8.0
const H := 1.4
const W := 0.16 * 30.0   # rad/sn (adım başına 0.16, 30 adım/sn)

static var _metal: StandardMaterial3D


static func _mat() -> StandardMaterial3D:
	if _metal == null:
		_metal = StandardMaterial3D.new()
		_metal.vertex_color_use_as_albedo = true
		_metal.metallic = 0.75
		_metal.roughness = 0.32
		_metal.metallic_specular = 0.6
	return _metal


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	var sh := Node3D.new()   # oynanış noktası (eskisi gibi 1/30 sn adımla)
	pj.get_tree().current_scene.add_child(sh)
	sh.global_position = c.global_position + Vector3(8.0, 1.4, 0.0)
	var tut := {"c": c, "sh": sh, "kiv": []}   # gecikmeli lambdalar düğümü doğrudan yakalamaz (silinmiş yakalama hatası)
	var hit_t = {}
	pj.every(3.0, 1.0 / 30.0, func(i, _k):
		if not is_instance_valid(tut["c"]) or not is_instance_valid(tut["sh"]):
			return
		var cc = tut["c"]
		var s = tut["sh"]
		var a = i * 0.16
		s.global_position = cc.global_position + Vector3(cos(a) * 8.0, 1.4, sin(a) * 8.0)
		s.rotation.y += 0.7
		for e in pj.enemies_near(cc, s.global_position, 2.2):
			var key = e.get_instance_id()
			if Time.get_ticks_msec() - int(hit_t.get(key, 0)) > 600:
				hit_t[key] = Time.get_ticks_msec()
				pj.hit(cc, e.global_position + Vector3.UP, 1.0, pj.inf(cc, "fuma_kaze_guruma", 0.6, {"knock": 9.0, "kind": "heavy", "element": "fuuton"}))
				(tut["kiv"] as Array).append(e.global_position + Vector3.UP), func():
		if is_instance_valid(tut["sh"]):
			(tut["sh"] as Node3D).queue_free())
	Sfx.play("wind", c.global_position, 0.8)
	if not v.is_empty():
		_gorsel(v, tut)


static func _gorsel(v: Dictionary, tut: Dictionary) -> void:
	var c = tut["c"]
	var kok := Node3D.new()   # atanın konumunu izler (dünya uzayı, dönmez)
	O.sahne().add_child(kok)
	kok.global_position = c.global_position
	var g := MeshInstance3D.new()
	g.mesh = (v["m"] as Dictionary).get("govde")
	g.material_override = _mat()
	kok.add_child(g)
	var iz := O.mi(v, "iz", O.akim("D"), {"yuru": 0.0, "akis": 6.0, "bosluk": 0.3, "salinim": 0.02})
	kok.add_child(iz)
	var ses := AudioStreamPlayer3D.new()
	ses.stream = Sfx._pick("whoosh")
	ses.unit_size = 6.0
	ses.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.55))
	ses.autoplay = true
	g.add_child(ses)
	var st := {"t": 0.0, "don": 0.0, "toz": 0.0, "son": Vector3.ZERO}
	O.surec(kok, 3.3, func(t: float):
		var dt := clampf(t - float(st["t"]), 0.0, 0.1)
		st["t"] = t
		var merkez: Vector3 = st["son"]
		if is_instance_valid(tut["c"]):
			merkez = (tut["c"] as Node3D).global_position
			st["son"] = merkez
		kok.global_position = merkez
		var a := minf(t, 3.0) * W
		var p := Vector3(cos(a) * R, H, sin(a) * R)
		g.position = p
		st["don"] = float(st["don"]) + 21.0 * dt
		g.rotation = Vector3(0.12 * sin(t * 3.0), float(st["don"]), 0.08 * cos(t * 2.3))
		var bit := clampf((t - 3.0) / 0.3, 0.0, 1.0)
		g.scale = Vector3.ONE * 2.3 * (1.0 - bit * bit) + Vector3.ONE * 0.001
		ses.pitch_scale = 0.9 + 0.25 * sin(t * 7.0)
		# iz: baş shuriken'de; ilk 0.25 sn'de uzar, sonda göbeğe toplanır
		iz.rotation.y = -a
		iz.scale = Vector3(R, 2.2, R)
		var uz := clampf(t / 0.25, 0.0, 1.0) * 1.1
		if t > 2.75:
			uz *= 1.0 - clampf((t - 2.75) / 0.3, 0.0, 1.0)
		iz.set_instance_shader_parameter("yuru", uz + 0.001)
		iz.set_instance_shader_parameter("sonum", bit)
		# isabet kıvılcımları (oynanış adımının kaydettiği noktalar)
		var kv: Array = tut["kiv"]
		while not kv.is_empty():
			_kivilcim(kv.pop_back())
		# alçaktan geçerken yerden toz
		st["toz"] = float(st["toz"]) + dt
		var wp := kok.global_position + p
		if float(st["toz"]) > 0.13 and t < 3.0:
			st["toz"] = 0.0
			var yer := FutonLib.floor_at(wp)
			if wp.y - yer.y < 3.0 and O.kamera_uzak(wp) < 35.0:
				var gc := FutonLib.ground_col(yer)
				var z := O.zerre(4, 0.8, Vector3(-sin(a), 0.5, cos(a)), 40.0, 2.0, 4.0, [gc.to_html(false), gc.darkened(0.3).to_html(false)])
				O.sahne().add_child(z)
				z.global_position = yer + Vector3.UP * 0.1
				z.get_tree().create_timer(1.1).timeout.connect(z.queue_free)
				O.YI.ekle(yer, 2.0, O.YI.RUZGAR, 0.8, Vector3(-sin(a), 0.0, cos(a)), 0.8))


## Metal kıvılcım: kısa, sarı-beyaz, yerçekimli
static func _kivilcim(p: Vector3) -> void:
	var z := O.zerre(12, 0.25, Vector3.UP, 80.0, 4.0, 9.0, ["FFF4C2", "FFB347"])
	var pm := z.process_material as ParticleProcessMaterial
	pm.gravity = Vector3(0, -12.0, 0)
	pm.scale_min = 0.25
	pm.scale_max = 0.5
	z.lifetime = 0.45
	O.sahne().add_child(z)
	z.global_position = p
	z.get_tree().create_timer(0.8).timeout.connect(z.queue_free)
	Sfx.play("clink", p, randf_range(0.9, 1.2), 0.7)
