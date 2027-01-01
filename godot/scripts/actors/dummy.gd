class_name TrainingDummy
extends Node3D
## Antrenman kuklası: hasar alır, sallanır, devrilir ve geri kalkar.

var team = "dummy"
var radius = 0.45
var height = 1.9
var hp = 120.0
var max_hp = 120.0
var dead = false
var vis: Node3D


func _ready() -> void:
	add_to_group("fighters")
	process_priority = 1000            # konumu yazan tekniklerden sonra çalışsın (yere çakılı kalma)
	process_physics_priority = 1000
	# arazi yüksekliği; yükseltilmiş zeminde (teras, avlu döşemesi) verilen yükseklik korunur
	var g = Game.ground_height(global_position.x, global_position.z)
	if not has_meta("exam_target") or global_position.y < g:
		global_position.y = g
	vis = Node3D.new()
	add_child(vis)
	# model: plan/blender/konoha2/esya.py m_kukla (kütük + saman gövde + ip bağları, vuruş izleri)
	var md: Node3D = (load("res://assets/world_bl/konoha2/k2_esya_m_kukla.glb") as PackedScene).instantiate()
	for mi in md.find_children("*", "MeshInstance3D", true, false):
		if not String(mi.name).begins_with("kaba"):
			var m2 := MeshInstance3D.new()
			m2.mesh = mi.mesh
			vis.add_child(m2)
	md.free()
	var sb = StaticBody3D.new()
	var cs = CollisionShape3D.new()
	var sh = CylinderShape3D.new()
	sh.radius = 0.33
	sh.height = 1.9
	cs.shape = sh
	cs.position.y = 0.95
	sb.add_child(cs)
	add_child(sb)


func is_dead() -> bool:
	return dead


## Yere çakılı direk: tutma / çekme / fırlatma teknikleri (hedefin konumunu doğrudan yazar) kuklayı yerinden oynatmaz (2026-12-08 Discord).
## Çakılı yer ilk fizik karesinde alınır (kuran kod konumu sahneye ekledikten sonra verir).
var _anchor = null


func _hold_anchor() -> void:
	if _anchor == null:
		_anchor = global_position
		set_notify_transform(true)
	elif global_position != _anchor:
		global_position = _anchor


func _physics_process(_dt: float) -> void:
	_hold_anchor()


func _process(_dt: float) -> void:
	_hold_anchor()


## Konum değişir değişmez (teknik konumu tween / kare işinde yazınca) çakılı yere döner: çekilirken bir kare bile kaymaz
var _snapping := false


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSFORM_CHANGED and _anchor != null and not _snapping and is_inside_tree() and global_position != _anchor:
		_snapping = true
		global_position = _anchor
		_snapping = false


func face_dir() -> Vector3:
	return -global_transform.basis.z


func take_hit(info: Dictionary) -> void:
	if info.get("attacker") == Game.player:
		Game.set_meta("train_t", Time.get_ticks_msec())   # antrenman sahasında çalışıyor (tanışma olayı bunu bilir)
	Combat.landed(info, self)   # antrenman kuklasına isabet: savaş duruşu
	Combat.note_jutsu_dmg(info.get("attacker"), info, float(info.get("dmg", 5.0)))   # kuklaya değen teknik boşa gitmiş sayılmaz
	if dead:
		return
	if has_meta("drill_throw") and not info.has("tool") and not info.get("proj", false):
		Combat.popup_text(global_position + Vector3.UP * 1.2, "Yalnız atış! [R]", Color(1, 0.8, 0.4))
		return
	if has_meta("throw_only"):
		# atış hedefi: yalnız kunai/shuriken; tek isabet yeter
		if not info.has("tool"):
			Combat.popup_text(global_position + Vector3.UP * 2.2, "Yalnız atış! [R]", Color(1, 0.8, 0.4))
			return
		info = info.duplicate()
		info["dmg"] = hp + 1.0
	var dmg: float = info.get("dmg", 5.0)
	hp -= dmg
	Combat.damage_number(global_position + Vector3.UP * 2.3, dmg, Color(1, 0.9, 0.3) if info.get("kind", "") != "heavy" else Color(1, 0.55, 0.2))
	var d: Vector3 = info.get("dir", Vector3.FORWARD)
	var axis = Vector3.UP.cross(d).normalized()
	if axis.length() < 0.1:
		axis = Vector3.RIGHT
	vis.transform.basis = Basis(axis, 0.35 if info.get("kind", "") != "heavy" else 0.6)
	var tw = vis.create_tween()
	tw.tween_property(vis, "transform:basis", Basis.IDENTITY, 0.45).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	Progress.on_dummy_hit(self, dmg)
	if hp <= 0.0:
		dead = true
		set_meta("downed", true)   # bir kez devrildi (yetim dersi sayar; kukla 4,5 sn sonra kalkınca da sayılır)
		var tw2 = vis.create_tween()
		tw2.tween_property(vis, "transform:basis", Basis(axis, PI * 0.47), 0.5).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
		tw2.tween_interval(4.0)
		tw2.tween_callback(func():
			hp = max_hp
			dead = false
			vis.transform.basis = Basis.IDENTITY
			FX.smoke_puff(global_position + Vector3.UP, 0.7, 8))
		Progress.on_dummy_broken(self)


## kukla durum almaz (teknikler "bağlı mı / sersem mi" diye sorar)
func has_status(_n: String) -> bool:
	return false


func apply_status(_n: String, _d: float) -> void:
	pass
