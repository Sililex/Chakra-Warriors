extends RefCounted
## Fūton v2 kart 021-030 küçük yardımcıları: yalnız yerleştirme / zamanlama / zemin sorgusu (şekil yok; her tekniğin şekli kendi
## Blender modelinde: data/fx_<id>.bin). Malzemeler futon_v2/ortak.gd'den (akım şeridi, kırılma, opak zerre).

const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")


## Tekniğin kendi şerit meshi, akım malzemesiyle. prm: yuru, sonum, akis, bosluk, salinim
static func serit(v: Dictionary, ad: String, aile = "H", prm := {}) -> MeshInstance3D:
	var p := {"akis": 4.0, "bosluk": 0.3}
	p.merge(prm, true)
	return O.mi(v, ad, O.akim(aile), p)


## -Z = d olan taban (Blender +Y = önü); yukarı ekseni d'ye dikse UP
static func taban(d: Vector3, yukari := Vector3.UP) -> Basis:
	var z := -d.normalized()
	var u := yukari if absf(z.dot(yukari)) < 0.97 else Vector3.RIGHT
	var x := u.cross(z).normalized()
	return Basis(x, z.cross(x).normalized(), z)


## Blender Z (Godot +Y) ekseni n'ye dönen taban (yere yatan halka / çanak); ileri yön f'ye yakın
static func normal_taban(n: Vector3, f := Vector3.FORWARD) -> Basis:
	var y := n.normalized()
	var z := -f if absf(f.normalized().dot(y)) < 0.95 else Vector3.RIGHT
	var x := y.cross(z).normalized()
	return Basis(x, y, x.cross(y).normalized())


## Aç → tut → sön: yuru 0 → 2 (ac sn, kökten uca), sonra sonum 0 → 1 (son sn); bitince düğüm silinir
static func oynat(n: Node3D, mis: Array, ac: float, tut: float, son: float, olcek_fn := Callable()) -> void:
	var top := ac + tut + son
	for m in mis:
		(m as MeshInstance3D).set_instance_shader_parameter("yuru", 0.0)
	O.surec(n, top, func(x: float):
		var y := clampf(x / maxf(ac, 0.001), 0.0, 1.0)
		var s := clampf((x - ac - tut) / maxf(son, 0.001), 0.0, 1.0)
		for m in mis:
			if is_instance_valid(m):
				m.set_instance_shader_parameter("yuru", 2.0 * (1.0 - pow(1.0 - y, 2.0)))
				m.set_instance_shader_parameter("sonum", s)
		if olcek_fn.is_valid():
			olcek_fn.call(x / top))


## Zemin rengi iki tonlu toz / kırıntı (ortamın kendi rengi; ormanda yaprak tonu)
static func toz(p: Vector3, adet: int, yaricap: float, yon: Vector3, ac: float, v0: float, v1: float, omur := 1.0) -> void:
	if O.kamera_uzak(p) > 45.0:
		return
	var renk: Array
	if FutonLib.has_leaves(p) and randf() < 0.5:
		renk = ["7C8F45", "4E5E2E"]
	else:
		var gc := FutonLib.ground_col(p)
		renk = [gc.to_html(false), gc.darkened(0.35).to_html(false)]
	var z := O.zerre(adet, yaricap, yon, ac, v0, v1, renk)
	O.sahne().add_child(z)
	z.global_position = p
	z.emitting = true
	z.get_tree().create_timer(omur + 0.6).timeout.connect(z.queue_free)


## Basınç merceği: arkadaki görüntüyü büker (renk eklemez), kameraya döner
static func mercek(boy: float) -> MeshInstance3D:
	var q := QuadMesh.new()
	q.size = Vector2(boy, boy)
	var m := MeshInstance3D.new()
	m.mesh = q
	m.material_override = O.kirilma_mat()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


## Düğümü dünyaya bırak (mermi silinirken iz yerinde kalsın), sonum ile sön
static func birak(n: Node3D, son: float) -> void:
	if n == null or not is_instance_valid(n):
		return
	var g := n.global_transform
	n.get_parent().remove_child(n)
	O.sahne().add_child(n)
	n.global_transform = g
	var mis := n.find_children("*", "MeshInstance3D", true, false)
	O.surec(n, son, func(x: float):
		for m in mis:
			if is_instance_valid(m) and (m as MeshInstance3D).material_override is ShaderMaterial:
				m.set_instance_shader_parameter("sonum", x / son))


## Zemine yakınsa çim / toz tepkisi (dünya izi): p yerden yuk m'den alçaksa
static func yer_tepki(p: Vector3, r: float, yon: Vector3, yuk := 1.8, guc := 0.8) -> bool:
	var g := FutonLib.floor_at(p)
	if p.y - g.y > yuk:
		return false
	var wl := WaterWaves.surface_at(p, 1.8)
	if not is_nan(wl):
		WaterWaves.react(Vector3(p.x, wl, p.z), 0.5, "quiet")
		return true
	O.YI.ekle(g, r, O.YI.RUZGAR, 0.6, yon, guc)
	return true
