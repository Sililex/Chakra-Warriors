extends Node3D
## Bijū Kariudo kapanı: mühür kazıklarından ve avcıların ellerinden canavara gerilen zincirler (bakla modeli Blender'dan, og_halka).
## Zincir her karede iki ucun arasında sarkar; canavar çırpındıkça gerilir. Tutan üye düşünce onun zinciri yere iner.
const HALKA := "res://assets/world_bl/siginak/og_halka.glb"
const BOY := 0.27
static var _inst: Node3D = null

var canavar: Node3D
var tutanlar: Array = []
var mm: MultiMesh
var t := 0.0
var son := 0.0


static func zincir(b: Node3D, ekip: Array) -> void:
	if not is_instance_valid(_inst):
		_inst = load("res://scripts/core/org_fx.gd").new()
		b.get_tree().current_scene.add_child(_inst)
	_inst.canavar = b
	_inst.tutanlar = ekip
	_inst.son = 1.2   # tik gelmezse zincirler çözülür


func _ready() -> void:
	mm = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	var kok: Node = (load(HALKA) as PackedScene).instantiate()
	var mi: MeshInstance3D = kok.find_children("*", "MeshInstance3D", true, false)[0]
	mm.mesh = mi.mesh
	kok.queue_free()
	mm.instance_count = 1400
	mm.visible_instance_count = 0
	var m := MultiMeshInstance3D.new()
	m.multimesh = mm
	m.custom_aabb = AABB(Vector3(-150, -30, -150), Vector3(300, 120, 300))
	add_child(m)


func _process(dt: float) -> void:
	son -= dt
	t += dt
	if son <= 0.0 or not is_instance_valid(canavar):
		queue_free()
		return
	global_position = canavar.global_position
	var n := 0
	var govde: Vector3 = canavar.global_position + Vector3.UP * float(canavar.get("height")) * 0.45
	for i in tutanlar.size():
		var e = tutanlar[i]
		if not is_instance_valid(e) or e.is_dead():
			continue
		var a: Vector3 = e.global_position + Vector3.UP * 1.25
		var yon := (a - govde)
		yon.y = 0.0
		var b: Vector3 = govde + yon.normalized() * float(canavar.get("radius") if canavar.get("radius") != null else 3.0) * 0.8
		var uz := a.distance_to(b)
		if uz > 90.0:
			continue
		var sark := clampf(uz * 0.09, 0.3, 4.0) * (0.55 + 0.45 * absf(sin(t * 2.3 + i)))
		var k := int(uz / BOY)
		var onceki := a
		for j in range(1, k + 1):
			if n >= mm.instance_count:
				break
			var u := float(j) / k
			var p := a.lerp(b, u) + Vector3.DOWN * sark * 4.0 * u * (1.0 - u)
			var y := (p - onceki).normalized()
			var x := y.cross(Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT).normalized()
			if j % 2 == 1:   # baklalar birbirine dik geçer
				x = x.rotated(y, PI * 0.5)
			mm.set_instance_transform(n, Transform3D(Basis(x, y, x.cross(y)), (p + onceki) * 0.5 - global_position))
			onceki = p
			n += 1
	mm.visible_instance_count = n
