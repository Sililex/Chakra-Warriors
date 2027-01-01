extends RefCounted
## Chikushōdō Çok Başlı Dev Köpek bölünmesi (kanon: Pain'in Kuchiyose'si darbe alınca bölünür, kopan etten yeni köpek büyür).
## Yalnız bu tekniğin görünüşü: vurulan yandaki yaradan post + et parçaları kopar (Blender: plan/blender/kuchiyose/pain_et.py),
## en iri parça yeni köpeğin durduğu yere düşer ve köpek o parçadan büyüyerek doğrulur. Duman / ortak efekt yok.

const ET := "res://assets/chars/kuchiyose/pain_kopek/fx_et.glb"
static var _mesh: Array = []


static func _parcalar() -> Array:
	if _mesh.is_empty():
		var n: Node = (load(ET) as PackedScene).instantiate()
		var ms := n.find_children("*", "MeshInstance3D", true, false)
		ms.sort_custom(func(a, b): return String(a.name) < String(b.name))
		for m in ms:
			_mesh.append((m as MeshInstance3D).mesh)
		n.free()
	return _mesh


## src: vurulan köpek, cl: yeni doğan köpek (konumu verilmiş), dir: darbenin yönü (yatay)
static func bolun(src: Node3D, cl: Node3D, dir: Vector3) -> void:
	var h: float = float(src.get("height"))
	var r: float = float(src.get("radius"))
	var ms := _parcalar()
	var yan: Vector3 = (cl.global_position - src.global_position)
	yan.y = 0.0
	yan = yan.normalized() if yan.length() > 0.1 else Vector3.RIGHT
	var yara: Vector3 = src.global_position + Vector3.UP * h * 0.55 + yan * r * 0.7 - dir * r * 0.2
	var sahne := src.get_tree().current_scene
	# 1) ana parça: yaradan kopar, yay çizerek yeni köpeğin yerine düşer; köpek ondan büyür
	var ana := Parca.new()
	ana.mesh = ms[0]
	ana.scale = Vector3.ONE * h * 0.3
	sahne.add_child(ana)
	ana.global_position = yara
	ana.hedef = cl.global_position + Vector3.UP * h * 0.12
	ana.sure = 0.42
	ana.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	ana.don = Vector3(randf_range(-9, 9), randf_range(-9, 9), 0)
	ana.bitince = func(): _buyu(cl, ana)
	# 2) küçük post ve et kırpıntıları: yaradan saçılıp yere düşer, biraz durup erir
	for i in 7:
		var p := Parca.new()
		p.mesh = ms[1 + i % (ms.size() - 1)]
		p.scale = Vector3.ONE * h * randf_range(0.08, 0.15)
		sahne.add_child(p)
		p.global_position = yara + Vector3(randf_range(-0.3, 0.3), randf_range(-0.2, 0.3), randf_range(-0.3, 0.3)) * r
		p.vel = (yan * randf_range(3.0, 7.0) + dir * randf_range(-2.0, 3.0) + Vector3.UP * randf_range(3.0, 7.5)) * clampf(h / 5.5, 0.6, 1.6)
		p.don = Vector3(randf_range(-12, 12), randf_range(-12, 12), randf_range(-12, 12))
		p.omur = randf_range(1.6, 2.4)
	# 3) yaranın kendisi: vurulan köpek yana sarsılır (gövde ezilip toparlanır)
	var g := _kok(src)
	if g != null:
		var s0 := Vector3.ONE   # kök hep birim ölçüde (üst üste darbede ezilme birikmesin)
		var tw := g.create_tween()
		tw.tween_property(g, "scale", Vector3(s0.x * 0.9, s0.y * 1.05, s0.z * 0.94), 0.07)
		tw.tween_property(g, "scale", s0, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	Sfx.play("bite", yara, 0.7)
	# yeni köpek parça inene dek görünmez
	_gizle(cl, true)


static func _kok(k: Node3D) -> Node3D:
	var ps = k.get("parts")
	if ps is Dictionary and (ps as Dictionary).get("root") is Node3D:
		return ps["root"]
	return null


static func _gizle(cl: Node3D, g: bool) -> void:
	var n := _kok(cl)
	if n == null:
		n = cl
	n.visible = not g


static func _buyu(cl: Node3D, ana: Node3D) -> void:
	if not is_instance_valid(cl):
		return
	var n := _kok(cl)
	if n == null:
		n = cl
	var s0 := Vector3.ONE
	n.scale = s0 * 0.12
	_gizle(cl, false)
	var tw := n.create_tween()
	tw.tween_property(n, "scale", s0 * 1.06, 0.55).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(n, "scale", s0, 0.18)
	if is_instance_valid(ana):   # parça köpeğin içine çekilir
		var t2 := ana.create_tween()
		t2.tween_property(ana, "scale", ana.scale * 0.2, 0.35)
		t2.tween_callback(ana.queue_free)
	Sfx.play("bite", cl.global_position, 0.9)


## Uçan et parçası: ya hedefe yay çizer (sure > 0), ya serbest düşer; yere değince durur, ömrü bitince küçülüp gider
class Parca extends MeshInstance3D:
	var vel := Vector3.ZERO
	var don := Vector3.ZERO
	var hedef := Vector3.INF
	var sure := 0.0
	var omur := 9.0
	var bitince := Callable()
	var _t := 0.0
	var _p0 := Vector3.ZERO
	var _yerde := false

	static var _m: StandardMaterial3D

	func _ready() -> void:
		cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if _m == null:   # post / et tonları Blender köşe renginde: iki tonlu mat boya
			_m = StandardMaterial3D.new()
			_m.vertex_color_use_as_albedo = true
			_m.roughness = 1.0
			_m.metallic_specular = 0.0
			_m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
		material_override = _m

	func _process(dt: float) -> void:
		_t += dt
		if hedef != Vector3.INF:
			if _t <= dt * 1.01:
				_p0 = global_position
			var u := clampf(_t / sure, 0.0, 1.0)
			var p := _p0.lerp(hedef, u)
			p.y += sin(u * PI) * maxf(1.5, _p0.distance_to(hedef) * 0.35)
			global_position = p
			rotation += don * dt
			if u >= 1.0:
				hedef = Vector3.INF
				_yerde = true
				if bitince.is_valid():
					bitince.call()
			return
		if not _yerde:
			vel.y -= 22.0 * dt
			global_position += vel * dt
			rotation += don * dt
			var g := Game.ground_height(global_position.x, global_position.z)
			if global_position.y <= g + 0.05:
				global_position.y = g + 0.05
				_yerde = true
		if _t > omur:
			scale *= maxf(0.0, 1.0 - dt * 4.0)
			if scale.x < 0.01:
				queue_free()
