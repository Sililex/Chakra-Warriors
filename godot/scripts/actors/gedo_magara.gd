extends GedoMazo
## Akatsuki ini'ndeki Gedō Mazō: yere gömülü, ağaç damarlı dev gövde; prangalı iki el, parmaklar yukarı (refs/gedo_mazo: Gedo_Mazo_Akatsuki_Rings).
## Model Blender'dan (plan/blender/akatsuki/magara.py -> ak_gedo.glb): gövde, çene ve dokuz göz ayrı parça. Dışarıdan GedoMazo gibi kullanılır
## (parmak uçları, ağız, göz sayısı, sarsıntı); yürüyen heykel GedoMazo'nun kendisidir. Konumlar oda ölçüsünde (giriş 0, heykel -96).

const MGLB := "res://assets/world_bl/akatsuki2/ak_gedo.glb"
## parmak uçları: 0..4 heykelin sol eli serçe -> başparmak (空 南 北 三 玉), 5..9 sağ eli başparmak -> serçe (零 青 白 朱 玄)
const UC := [Vector3(7.6, 25.4, -77.7), Vector3(10.6, 28.4, -77.7), Vector3(14.3, 30.0, -77.6), Vector3(17.8, 28.0, -77.7), Vector3(20.8, 23.2, -77.8),
	Vector3(-20.8, 23.2, -77.8), Vector3(-17.8, 28.0, -77.7), Vector3(-14.3, 30.0, -77.6), Vector3(-10.6, 28.4, -77.7), Vector3(-7.6, 25.4, -77.7)]
const GOZ_SIRA := [2, 6, 7, 1, 3, 5, 8, 0, 4]   # gözler ortadan dışa açılır

var cene: Node3D
var gozler: Array = []


static func kur(parent: Node, at: Vector3, open_eyes := 0) -> GedoMazo:
	var g = new()
	g.eyes_open = open_eyes
	parent.add_child(g)
	g.global_position = at
	return g


func _build() -> void:
	root = (load(MGLB) as PackedScene).instantiate()
	add_child(root)
	cene = root.find_child("cene", true, false)
	for i in 9:
		gozler.append(root.find_child("goz_%d" % i, true, false))
	_set_eyes()


func _set_eyes() -> void:
	var n := clampi(eyes_open, 0, 9)
	if n == _eyes_shown:
		return
	_eyes_shown = n
	for i in 9:
		if gozler[i] != null:
			gozler[i].visible = GOZ_SIRA.find(i) < n


func _apply(_p: Dictionary) -> void:
	pass


func _process(dt: float) -> void:
	t += dt
	_set_eyes()
	jaw_open = lerpf(jaw_open, jaw_want, minf(1.0, dt * 3.0))
	if cene != null:   # ağız hep aralık (kanon); törende çene ağır ağır iner
		cene.position = Vector3(0, -1.7 * jaw_open + 0.06 * sin(t * 0.8), 0.35 * jaw_open)
	if shake > 0.0:
		shake = maxf(0.0, shake - dt)
		root.position = Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * shake * 0.18
	else:
		root.position = Vector3.ZERO


func finger_tips() -> Array:
	return UC.map(func(u): return global_transform * (u as Vector3))


func mouth_pos() -> Vector3:
	return global_transform * Vector3(0, 25.5, -79.0)


func chest_pos() -> Vector3:
	return global_transform * Vector3(0, 13.0, -82.0)


func head_top() -> Vector3:
	return global_transform * Vector3(0, 45.0, -84.5)
