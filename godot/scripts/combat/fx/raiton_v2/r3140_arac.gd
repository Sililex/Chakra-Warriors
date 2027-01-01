extends RefCounted
## Raiton v2 kart 031-040 partisinin küçük yerleştirme araçları (görsel üretmez: şekiller her tekniğin kendi Blender meshinden).
## Blender +Y (ileri) = Godot -Z. Kanal parçaları kökten (0,0,0) ileri (-Z) modellenir.

const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


## Yalnız bir kanal örneği: titreşim / lif sıklığı / yüklenme ve açılış ayarlı
static func kanal(v: Dictionary, ad: String, aile, prm := {}) -> MeshInstance3D:
	var m := O.mi(v, ad, O.simsek(aile), {"titre": 0.03, "sik": 18.0, "guc": 1.0, "yuru": 2.0, "sonum": 0.0})
	for k in prm:
		m.set_instance_shader_parameter(k, prm[k])
	return m


## Katı koyu gövde (ışık alır, 3 bant); A sırasıyla kesik kenarla çözülür
static func govde(v: Dictionary, ad: String, renk: Array, sonum := 0.0) -> MeshInstance3D:
	var m := O.mi(v, ad, O.govde(renk), {"sonum": sonum})
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	return m


## a → b arasına -Z boyunca modellenmiş parçayı yerleştir (boy ölçeği z; en / yükseklik ölçeği 'kal')
static func ara_koy(n: Node3D, a: Vector3, b: Vector3, kal := 1.0, boy := 1.0) -> void:
	var d := b - a
	var L := d.length()
	if L < 0.001:
		n.scale = Vector3.ONE * 0.001
		return
	var up := Vector3.UP if absf(d.normalized().y) < 0.97 else Vector3.RIGHT
	n.global_transform = Transform3D(Basis.looking_at(d / L, up).scaled(Vector3(kal, kal, L / boy)), a)


## Tekniğin kendi yanık dokusundan yer izi (düz zeminde, gölge almaz); sure sonra solar
static func yanik(v: Dictionary, doku: String, at: Vector3, boy: float, sure: float, aci := -1.0) -> void:
	var tx = (v.get("t", {}) as Dictionary).get(doku)
	if tx == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = Vector3(boy, 1.6, boy)
	dc.cull_mask = 0xFFFFF
	dc.upper_fade = 0.3
	dc.lower_fade = 0.3
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.3
	dc.rotation.y = randf() * TAU if aci < 0.0 else aci
	var tw := dc.create_tween()
	tw.tween_interval(sure * 0.7)
	tw.tween_property(dc, "modulate:a", 0.0, sure * 0.3)
	tw.tween_callback(dc.queue_free)


## Kısa süreli mavi ışık (en çok 4: ortak sınır); sure içinde söner
static func isik(at: Vector3, enerji: float, menzil: float, sure: float, renk := Color(0.45, 0.75, 1.0)) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = at
	var l := O.isik(n, enerji, menzil, renk)
	O.surec(n, sure, func(x: float):
		if l:
			l.light_energy = enerji * (1.0 - x / sure) * (1.0 - x / sure))


## Kıvılcım (taşta keskin, kısa); sahnede tek atım, kendini siler
static func kivilcim(at: Vector3, adet: int, yon: Vector3, ac := 70.0, v0 := 3.0, v1 := 8.0, renk := ["E8FCFF", "64CFFF"]) -> void:
	if O.kamera_uzak(at) > 45.0:
		return
	var k := O.kivilcim(adet if O.kamera_uzak(at) < 15.0 else maxi(2, adet / 3), 0.15, yon, ac, v0, v1, renk)
	O.sahne().add_child(k)
	k.global_position = at
	k.get_tree().create_timer(0.8).timeout.connect(k.queue_free)


static func zemin(p: Vector3) -> Vector3:
	return Game.jutsu_floor_at(p)


## p yere yakın mı (havada yanık izi yok)
static func yerde(p: Vector3, esik := 2.2) -> bool:
	return p.y - Game.jutsu_floor_at(p).y < esik


## Yerdeki su yüzeyi (yoksa NAN)
static func su(p: Vector3) -> float:
	return WaterWaves.surface_at(p, 1.5)


## Kemiğin dünya konumu (model / kemik yoksa null): ekranda görünen poz katmanı öncesi iskelet pozu
static func kemik(f: Node3D, ad: String):
	if f == null or not is_instance_valid(f):
		return null
	var m = f.get("model")
	if m == null or not is_instance_valid(m) or m.get("skel") == null:
		return null
	var sk: Skeleton3D = m.skel
	var b := sk.find_bone(ad)
	if b < 0:
		return null
	return (sk.global_transform * sk.get_bone_global_pose(b)).origin


## Geçerli düğüm ya da null (tutucu sözlükten)
static func gecerli(tut: Dictionary, k: String) -> Node3D:
	var n = tut.get(k)
	return n if n != null and is_instance_valid(n) else null
