extends MultiMeshInstance3D
## Çağırma bulutu: klon dumanının boyalı lobu, kütle listesine göre (kuchi_fx_bulut_veri) her karede
## yerleştirilir. Her kütle kendi altındaki zemine göre durur. Çizim tek seferde; ilk atışta ağ ya da hareket verisi yüklenmez.
const K = preload("res://scripts/combat/fx/kuchi_fx.gd")
const VERI = preload("res://scripts/combat/fx/kuchi_fx_bulut_veri.gd")
const FPS := 30.0

var kutle: Array = []      # [p0, p1, r, t0, açılma, bitiş, yükselme, basıklık, kayma, oran, dönüş, tohum, zemin]
var tampon := PackedFloat32Array()
var t := 0.0
var son := 0.0


static func kur(pj, ad: String, pos: Vector3, yon: float, olcek: float, ust: Color, alt: Color, zemin: bool) -> MultiMeshInstance3D:
	var n: MultiMeshInstance3D = load("res://scripts/combat/fx/kuchi_fx_bulut.gd").new()
	var b := Basis(Vector3.UP, yon)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(ad)
	for v in VERI.LISTE[ad]:
		var p0: Vector3 = b * (v[0] * olcek)
		var p1: Vector3 = b * (v[1] * olcek)
		var dy := 0.0
		if zemin:
			dy = clampf(pj.gp(pos + Vector3(p1.x, 1.0 + p1.y, p1.z)).y - pos.y, -3.0 * olcek, 3.0 * olcek)
		n.son = maxf(n.son, float(v[5]))
		for i in int(v[8]) + 1:                # ana kütle + üstündeki kabarcıklar
			var of := Vector3.ZERO
			var oran := 1.0
			if i > 0:
				var a := i * 2.4 + rng.randf_range(-0.5, 0.5)
				var e := rng.randf_range(-0.1, 1.2)
				of = Vector3(cos(a) * cos(e), sin(e), sin(a) * cos(e)) * rng.randf_range(0.55, 0.78)
				oran = rng.randf_range(0.42, 0.62)
			n.kutle.append([p0, p1, float(v[2]) * olcek, float(v[3]) + rng.randf() * (1.5 if i > 0 else 0.0), float(v[4]), float(v[5]), float(v[6]) * olcek, v[7], of, oran, rng.randf() * TAU, rng.randf(), dy])
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = true
	m.mesh = LazyFx.g("IburiV2")._mesh()
	m.instance_count = n.kutle.size()
	n.multimesh = m
	n.tampon.resize(n.kutle.size() * 16)
	# boyalı yumuşak kenarlı lob (klon dumanıyla aynı boya): renk çağrının kendi iki tonu
	n.material_override = LazyFx.g("IburiV2")._mat([alt.darkened(0.18), alt.lerp(ust, 0.55), ust.lerp(Color.WHITE, 0.4)])
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.custom_aabb = AABB(Vector3(-12, -5, -12) * olcek, Vector3(24, 24, 24) * olcek)
	pj.get_tree().current_scene.add_child(n)
	n.global_position = pos
	n._ciz()
	return n


func _process(dt: float) -> void:
	if Game.paused:
		return
	t += dt * FPS
	if t >= son:
		queue_free()
		return
	_ciz()


func _ciz() -> void:
	var o := 0
	for v in kutle:
		var q := 1.0 - pow(1.0 - clampf((t - v[3]) / v[4], 0.0, 1.0), 2.6)
		var g := clampf((t - v[3] - v[4]) / maxf(1.0, v[5] - v[3] - v[4]), 0.0, 1.0)
		var yol := 1.0 - pow(1.0 - clampf((t - v[3]) / maxf(1.0, v[5] - v[3]), 0.0, 1.0), 2.2)
		var r: float = maxf(0.0001, v[2] * q * (1.0 + 0.22 * g))
		var sk: Vector3 = v[7]
		var p: Vector3 = (v[0] as Vector3).lerp(v[1], yol) + (v[8] as Vector3) * sk * r * (1.0 + 0.15 * g) + Vector3.UP * (v[6] * g + v[12] * yol)
		var s: Vector3 = sk * (r * v[9] * 1.42)             # kenarı yumuşak: komşu loblar iç içe geçsin
		if g >= 1.0:
			s = Vector3.ONE * 0.0001
		var co := cos(v[10])
		var si := sin(v[10])
		tampon[o] = co * s.x
		tampon[o + 1] = 0.0
		tampon[o + 2] = si * s.z
		tampon[o + 3] = p.x
		tampon[o + 4] = 0.0
		tampon[o + 5] = s.y
		tampon[o + 6] = 0.0
		tampon[o + 7] = p.y
		tampon[o + 8] = -si * s.x
		tampon[o + 9] = 0.0
		tampon[o + 10] = co * s.z
		tampon[o + 11] = p.z
		tampon[o + 12] = v[11]
		tampon[o + 13] = 0.45 + 0.4 * fmod(float(v[11]) * 7.3, 1.0)
		tampon[o + 14] = g * g
		tampon[o + 15] = 0.0
		o += 16
	multimesh.buffer = tampon
