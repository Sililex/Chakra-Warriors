extends Node
## Uzak kişinin parçaları gizlenir, yaklaşınca aynen geri gelir; iş parçacığı hatası yok. Göz izi olan modelle. Çıktı "FC ..."
var main: Node
var bad := 0


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func ck(nm: String, ok: bool, extra = "") -> void:
	bad += int(not ok)
	print("FC %s %s %s" % ["TAMAM" if ok else "HATA", nm, str(extra)])


func _parts(m: Node) -> Array:
	return m.find_children("*", "MeshInstance3D", true, false).filter(func(x): return x.mesh != null)


func _hid(m: Node) -> int:
	return _parts(m).filter(func(x): return x.visibility_range_end > 0.0 and x.visibility_range_end < 0.2).size()


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "eye": Color(0.2, 0.4, 0.9), "skin": Color(0.96, 0.8, 0.66), "age": "adult"}
	await main._start_new_game()
	await _w(8.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _w(3.0)
	var pl = main.player
	var vs := []
	var p0: Vector3 = pl.global_position
	for i in 6:
		var v = Villager.new()
		v.role = "guard"
		main.add_child(v)
		v.global_position = p0 + Vector3(-3.0 + i * 1.2, 0.5, -5)
		v.set_physics_process(false)
		var et = EyeTrail.new()
		et.anchor = v.model
		v.model.add_child(et)
		vs.append(v)
	await _w(4.0)
	var live: int = vs.filter(func(v): return v.model._thr_live).size()
	ck("modeller is parcaciginda", live > 0, live)
	ck("yakinda gizli yok", vs.all(func(v): return _hid(v.model) == 0))
	for tur in 3:
		var before: Array = vs.map(func(v): return _parts(v.model).filter(func(x): return x.visibility_range_end <= 0.0).size())
		for v in vs:
			v.global_position += Vector3(0, 900, 0)
		await _w(2.5)
		ck("tur %d uzakta gizlendi" % tur, vs.all(func(v): return v.model._culled and _hid(v.model) > 0), vs.map(func(v): return _hid(v.model)))
		ck("tur %d goz izi de gizlendi" % tur, vs.all(func(v): return v.model.find_children("*", "MeshInstance3D", true, false).all(func(x): return not x is EyeTrail or x.glow.visibility_range_end > 0.0)))
		for v in vs:
			v.global_position -= Vector3(0, 900, 0)
		await _w(2.5)
		ck("tur %d yakinda geri geldi" % tur, vs.all(func(v): return not v.model._culled and _hid(v.model) == 0))
		var after: Array = vs.map(func(v): return _parts(v.model).filter(func(x): return x.visibility_range_end <= 0.0).size())
		ck("tur %d sinirsiz parca sayisi" % tur, before == after, [before, after])
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.global_position = p0 + Vector3(0, 2.0, 1.0)
	cam.look_at(p0 + Vector3(0, 1.2, -5))
	cam.current = true
	await _w(0.6)
	await main.shot("fc_geri")
	print("FC BITTI hata=%d" % bad)
	get_tree().quit()
