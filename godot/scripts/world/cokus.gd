extends Node3D
## Darbeyle yıkılan köy binasının çöküşü: binanın kendi görüntüsü yerinde sarsılır, yana yatarak zemine göçer; yıkığı tozun içinde,
## bina inerken tam boy ortaya çıkar. Eskiden bina bir anda siliniyor, yıkığı yerden uzayarak kalkıyordu (2026-12-26).

const MC = preload("res://scripts/world/mesh_cut.gd")
const INIS := 1.25
var g := {}
var host: Node
var boy := 10.0
var parca: Array = []      # hazır modeli olmayan yapı: köy karolarından kendi üçgenleri
var _is := {}
var _bek := false          # parçalar alınana dek karo kesilmez (bina bir an yok olmasın)
var _t := 0.0
var _in := -1.0
var _eks := Vector3.RIGHT
var _p0 := Vector3.ZERO


func basla(darbe: Vector3) -> void:
	_p0 = global_position
	var d := (_p0 - darbe) * Vector3(1, 0, 1)
	d = d.normalized() if d.length() > 0.1 else Vector3.FORWARD
	_eks = Vector3.UP.cross(d).normalized()
	if not parca.is_empty():
		_bek = true
		MC.bekle += 1


func _birak() -> void:
	if _bek:
		_bek = false
		MC.bekle -= 1


func _exit_tree() -> void:
	_birak()
	if not _is.is_empty():
		WorkerThreadPool.wait_for_task_completion(_is["task"])
		_is = {}


func _parcalar() -> void:
	if not _is.is_empty():
		var m = MC.ayikla_al(_is)
		if m == null:
			return
		if m is ArrayMesh:
			var mi := MeshInstance3D.new()
			mi.mesh = m
			add_child(mi)
			mi.global_transform = _is["xf"]
		_is = {}
	while _is.is_empty() and not parca.is_empty():
		var n = parca.pop_back().get_ref()
		if n != null and is_instance_valid(n):
			_is = MC.ayikla_basla(n, int(g["undo"]["id"]))
	if _is.is_empty():
		_birak()


func _process(dt: float) -> void:
	_t += dt
	if _bek:
		global_position = _p0
		_parcalar()
		if _t > 2.5 and _is.is_empty():
			parca.clear()
			_birak()
		return
	if _in < 0.0:   # sarsıntı: asıl görüntü köyden çıkana kadar
		global_position = _p0 + Vector3(sin(_t * 71.0), 0.0, sin(_t * 57.0 + 1.0)) * 0.07 * minf(1.0, _t * 4.0)
		if _t > 0.28 and (MC.idle() or _t > 1.6):
			_in = 0.0
			if host.fx_ok():
				LazyFx.g("VillageRuin")._collapse_fx(g, host)
		return
	_in += dt
	var u := clampf(_in / INIS, 0.0, 1.0)
	var e := u * u
	global_transform = Transform3D(Basis(_eks, deg_to_rad(9.0) * e), _p0 + Vector3.DOWN * boy * 1.08 * e + Vector3(sin(_t * 63.0), 0.0, cos(_t * 49.0)) * 0.08 * (1.0 - u))
	if u > 0.55:
		goster()
	if u >= 1.0:
		queue_free()


func goster() -> void:
	var r = g.get("rubble")
	if r != null and is_instance_valid(r):
		r.visible = true
