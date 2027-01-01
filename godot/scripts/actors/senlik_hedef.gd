extends TrainingDummy
## Şenlik nişan tezgâhının levhası: yalnız kunai / shuriken sayılır, vurulunca arkaya devrilir. Raf üstünde kayabilir.
var ad := "halka"
var koy := "konoha"
var kay := Vector3.ZERO     # raf boyunca hız (m/sn)
var sinir := 1.8            # yer değiştirme payı
var _yol := 0.0


func _ready() -> void:
	add_to_group("fighters")
	set_meta("exam_target", true)
	set_meta("throw_only", true)
	radius = 0.27
	height = 0.55
	hp = 1.0
	max_hp = 1.0
	vis = Node3D.new()
	add_child(vis)
	var md: Node3D = (load("res://assets/world_bl/senlik/%s/sn_hedef_%s.glb" % [koy, ad]) as PackedScene).instantiate()
	for mi in md.find_children("*", "MeshInstance3D", true, false):
		if String(mi.name).begins_with("yakin"):
			var m2 := MeshInstance3D.new()
			m2.mesh = mi.mesh
			vis.add_child(m2)
	md.free()


func _hold_anchor() -> void:
	pass


func _process(dt: float) -> void:
	if dead or kay == Vector3.ZERO:
		return
	_yol += kay.length() * dt
	if _yol > sinir:
		_yol = 0.0
		kay = -kay
	global_position += kay * dt


func take_hit(info: Dictionary) -> void:
	if dead:
		return
	if not info.has("tool"):
		Combat.popup_text(global_position + Vector3.UP * 0.8, "Yalnız atış! [R]", Color(1, 0.8, 0.4))
		return
	dead = true
	set_meta("downed", true)
	remove_from_group("fighters")
	Sfx.play("block", global_position, 1.35, 0.9)
	var tw := vis.create_tween()
	tw.tween_property(vis, "rotation:x", -PI * 0.48, 0.28).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
