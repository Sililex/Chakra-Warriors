extends RefCounted
## Fūton v2 kart 011-020 ortak çevre tepkisi (yalnız bu partinin teknikleri): yere / suya göre gecikmeli tepki.
## Görünen şekil yok: suda yönlü dalga (WaterWaves), yerde çimen yatışı (YerIzi RÜZGAR) + zeminin kendi renginde toz,
## ormanda yaprak; kapalı mekânda / havada hiçbir şey. Uzakta önce toz azalır.

const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")


## p: tepki noktası (havada olabilir), yon: rüzgâr yönü, r: yarıçap, guc: 0..1 toz yoğunluğu. Yere yakın değilse false.
static func tepki(p: Vector3, yon: Vector3, r: float, guc := 1.0, yuk := 2.2) -> bool:
	var wl := WaterWaves.surface_at(p, 1.5)
	if not is_nan(wl):
		if p.y - wl < yuk:
			WaterWaves.react(Vector3(p.x, wl, p.z), r, "quiet")
			return true
		return false
	var g := FutonLib.floor_at(p)
	if p.y - g.y > yuk:
		return false
	var yy := Vector3(yon.x, 0.0, yon.z)
	yy = yy.normalized() if yy.length() > 0.05 else Vector3.ZERO
	O.YI.ekle(g, r, O.YI.RUZGAR, 0.9, yy, guc)
	var uzak := O.kamera_uzak(g)
	if uzak > 70.0 or guc < 0.05:
		return true
	var adet := int((14.0 if uzak < 18.0 else (7.0 if uzak < 40.0 else 3.0)) * guc)
	var gc := FutonLib.ground_col(g)
	var cols := [gc.to_html(false), gc.darkened(0.35).to_html(false)]
	var z := O.zerre(maxi(2, adet), r * 0.45, yy * 0.9 + Vector3(0, 0.45, 0), 55.0, 2.0 + 3.0 * guc, 4.5 + 6.0 * guc, cols)
	O.sahne().add_child(z)
	z.global_position = g + Vector3.UP * 0.12
	z.get_tree().create_timer(1.6).timeout.connect(z.queue_free)
	if FutonLib.has_leaves(g) and uzak < 30.0:   # ormanda yapraklar daha geniş yayda
		var y2 := O.zerre(maxi(1, adet / 3), r * 0.6, yy + Vector3(0, 0.9, 0), 70.0, 3.0, 7.0, ["5E7A35", "3F5524"])
		(y2.process_material as ParticleProcessMaterial).gravity = Vector3(0, -1.2, 0)
		O.sahne().add_child(y2)
		y2.global_position = g + Vector3.UP * 0.2
		y2.get_tree().create_timer(2.0).timeout.connect(y2.queue_free)
	return true


## Kamera ile yön: düğüm -Z ileri (Blender +Y) olacak biçimde dir'e çevir
static func yonle(n: Node3D, dir: Vector3, up := Vector3.UP) -> void:
	var d := dir.normalized() if dir.length() > 0.01 else Vector3.FORWARD
	var u := up if absf(d.dot(up.normalized())) < 0.98 else Vector3.RIGHT
	n.global_basis = Basis.looking_at(d, u)


## Kırılma merceği (renk eklemez, kameraya döner): basınç / görünmez kenar için kısa süreli
static func mercek(p: Vector3, boy: float, sure: float, guc := 1.2) -> void:
	if O.kamera_uzak(p) > 45.0:
		return
	var m := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2.ONE * boy
	m.mesh = q
	m.material_override = O.kirilma_mat()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	O.sahne().add_child(m)
	m.global_position = p
	O.surec(m, sure, func(x: float):
		var u := x / sure
		m.scale = Vector3.ONE * (0.6 + 0.6 * u)
		m.set_instance_shader_parameter("guc", guc * (1.0 - u)))


## Gecikmeli işlerde (after / every / surec / on_tick) düğüm doğrudan yakalanmaz ("Lambda capture was freed"):
## sözlükte tutulur, burada geçerliyse döner, değilse null.
static func al(h: Dictionary, k: String) -> Variant:
	var n = h.get(k)
	return n if is_instance_valid(n) else null
