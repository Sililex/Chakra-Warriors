extends SkeletonModifier3D
## Ninken / birleşik kurt iskeletine animasyonun üstüne binen elle poz. poz(t) -> {kemik: Vector3 (radyan; x burun yukarı +, y sola +, z yatış)
## ya da [Vector3 dönüş, Vector3 öteleme (iskelet uzayı)]}; sırası üstten alta. sure < 0: kaldırılana dek.

var poz: Callable
var sure := -1.0
var t := 0.0


static func tak(kok: Node, f: Callable, sn := -1.0):
	var sk = kok.find_children("*", "Skeleton3D", true, false)
	if sk.is_empty():
		return null
	var m = load("res://scripts/actors/kopek_poz.gd").new()
	m.poz = f
	m.sure = sn
	sk[0].add_child(m)
	return m


func _process(dt: float) -> void:
	t += dt
	if sure > 0.0 and t > sure:
		queue_free()


func _process_modification() -> void:
	var sk := get_skeleton()
	if sk == null or not poz.is_valid():
		return
	var P: Dictionary = poz.call(t)
	for ad in P:
		var i := sk.find_bone(ad)
		if i < 0:
			continue
		var v = P[ad]
		var r: Vector3 = v[0] if v is Array else v
		var g := sk.get_bone_global_pose(i)
		g.basis = Basis.from_euler(r) * g.basis
		if v is Array:
			g.origin += v[1]
		sk.set_bone_global_pose(i, g)
