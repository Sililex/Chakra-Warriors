extends RefCounted
## Raiton v2 kart 051-060 yardımcıları (yalnız yerleştirme / sönme / arazi uydurma; görünen her şey tekniğin kendi .bin modelinden).

const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


## Tekniğin kendi yanık dokusuyla yer izi (yalnız yerde; havada iz yok). Bir süre sonra solar.
static func iz(v: Dictionary, ad: String, g: Vector3, boy: Vector2, omur: float, yon := Vector3.ZERO) -> void:
	var tx = (v.get("t", {}) as Dictionary).get(ad)
	if tx == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = Vector3(boy.x, 2.0, boy.y)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = g + Vector3.UP * 0.4
	if yon.length() > 0.01:
		dc.rotation.y = atan2(-yon.x, -yon.z)
	else:
		dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(maxf(0.1, omur - 1.5))
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)


## -Z boyunca 1 m kurulmuş parçayı a'dan b'ye uzat (boy Z ölçeği)
static func kopru(n: Node3D, a: Vector3, b: Vector3, kalin := 1.0) -> void:
	var d := b - a
	var L := d.length()
	if L < 0.01:
		return
	n.global_transform = Transform3D(Basis.looking_at(d / L, Vector3.UP if absf(d.y / L) < 0.98 else Vector3.RIGHT).scaled(Vector3(kalin, kalin, L)), a)


## Mesh kopyasının köşelerini araziye oturt: merkez çevresinde (n x n) yer sorgusu, aradaki köşeler çift doğrusal (yerleştirildiği dönüşe göre)
static func uydur(m: ArrayMesh, xf: Transform3D, R: float, n := 6, kalk := 0.04) -> ArrayMesh:
	var hs := PackedFloat32Array()
	hs.resize(n * n)
	var o := xf.origin
	for j in n:
		for i in n:
			var p := o + Vector3(-R + 2.0 * R * i / (n - 1), 0.0, -R + 2.0 * R * j / (n - 1))
			var g: Vector3 = Game.jutsu_floor_at(p + Vector3.UP * 3.0)
			hs[j * n + i] = g.y - o.y if absf(g.y - o.y) < 6.0 else 0.0
	var arr := m.surface_get_arrays(0)
	var P: PackedVector3Array = (arr[Mesh.ARRAY_VERTEX] as PackedVector3Array).duplicate()
	var inv := xf.affine_inverse()
	for k in P.size():
		var w := xf * P[k]
		var fx := clampf((w.x - o.x + R) / (2.0 * R) * (n - 1), 0.0, n - 1.001)
		var fz := clampf((w.z - o.z + R) / (2.0 * R) * (n - 1), 0.0, n - 1.001)
		var i0 := int(fx)
		var j0 := int(fz)
		var u := fx - i0
		var t := fz - j0
		var h := lerpf(lerpf(hs[j0 * n + i0], hs[j0 * n + i0 + 1], u), lerpf(hs[(j0 + 1) * n + i0], hs[(j0 + 1) * n + i0 + 1], u), t)
		w.y += h + kalk
		P[k] = inv * w
	arr[Mesh.ARRAY_VERTEX] = P
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return am


## Şimşek parçası: yuru 0 → 1 (açılış), bekle, sonum 0 → 1 (önce ince lifler); bitince silinir
static func cak(mi: MeshInstance3D, ac: float, bekle: float, son: float) -> void:
	mi.set_instance_shader_parameter("yuru", 0.0 if ac > 0.0 else 2.0)
	O.surec(mi, ac + bekle + son, func(x: float):
		if ac > 0.0:
			mi.set_instance_shader_parameter("yuru", minf(2.0, x / ac * 1.05))
		mi.set_instance_shader_parameter("sonum", clampf((x - ac - bekle) / maxf(son, 0.01), 0.0, 1.0)))


## Ses kaynağı düğüme bağlı döngü (düğüm silinince susar)
static func dongu(n: Node3D, ad: String, vol: float, pitch := 1.0) -> void:
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick(ad)
	if a.stream == null:
		return
	a.unit_size = 8.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * vol))
	a.pitch_scale = pitch
	a.autoplay = true
	n.add_child(a)
