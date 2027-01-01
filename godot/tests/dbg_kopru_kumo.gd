extends Node
## Kumo köprüleri baştan sona yürünür mü (0,4 m aralıkla zemin / baş boşluğu), lider ofisi çıkışları ve salıncaklar boşta mı; Kumo gece resmi (2026-12-24)
var main: Node
var pl
var sp: PhysicsDirectSpaceState3D
var kap := PhysicsShapeQueryParameters3D.new()
var top := PhysicsShapeQueryParameters3D.new()

func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _isin(a: Vector3, b: Vector3) -> Dictionary:
	return sp.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1, [pl.get_rid()]))

func _bos(p: Vector3) -> bool:
	kap.transform = Transform3D(Basis.IDENTITY, p + Vector3.UP * 1.05)
	return sp.intersect_shape(kap, 1).is_empty()

## x, z'de y civarındaki basılacak yer (yoksa NAN); su yüzü de basılır
func _yer(x: float, y: float, z: float) -> float:
	var o := _isin(Vector3(x, y + 1.35, z), Vector3(x, y - 3.2, z))
	var s := Game.water_level(x, z)
	var g := NAN
	if not o.is_empty():
		g = (o["position"] as Vector3).y
	else:
		var t := Game.terrain_height(x, z)
		if t < y + 1.35 and t > y - 3.2:
			g = t
	if s > -90.0 and s < y + 1.35 and s > y - 3.2 and (is_nan(g) or s > g):
		g = s
	return g

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/denetim")
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	await _w(2.0)
	for k in 12:
		Hud.close_dialog()
		if Interiors.inst == null or Interiors.inst.inside == "":
			break
		await Interiors.inst.exit()
		await _w(1.0)
	pl = Game.player
	pl.set_physics_process(false)
	sp = pl.get_world_3d().direct_space_state
	var c0 := CapsuleShape3D.new()
	c0.radius = 0.3
	c0.height = 1.45
	kap.shape = c0
	kap.collision_mask = 1
	kap.exclude = [pl.get_rid()]
	var SB = load("res://scripts/world/suna_bl.gd")
	for vid in (OS.get_environment("KV") if OS.get_environment("KV") != "" else "kumo,iwa,shimo,tetsu").split(",", false):
		var v: Dictionary = Game.village(vid)
		var c := Vector3(float(v["x"]), 0, -float(v["y"]))
		c.y = Game.terrain_height(c.x, c.z) + 1.0
		pl.global_position = c
		for k in 50:
			await _w(1.0)
			if vid == "kumo" and Game.kumo_bl != null and Game.kumo_bl.built:
				break
			if SB.son != null and is_instance_valid(SB.son) and SB.son.vid == vid:
				break
		await _w(3.0)
		if vid == "kumo":
			await _kumo()
		for it in Interact.items:
			var p = it.get("pos")
			if not p is Vector3 or Vector2(p.x - c.x, p.z - c.z).length() > 600.0 or it.get("interior", false):
				continue
			var kd := String(it.get("kind", ""))
			if kd == "lookout":
				var gl := _isin(p + Vector3.UP * 0.8, p + Vector3.DOWN * 3.0)
				print("SON %s seyir noktası %s yerden %.1f m, altında kat %s" % [vid, p.round(), p.y - Game.terrain_height(p.x, p.z), "%.1f" % (p.y - gl["position"].y) if not gl.is_empty() else "YOK"])
			if kd == "swing":
				print("SON %s salıncak y %.1f zemin %.1f" % [vid, p.y, Game.terrain_height(p.x, p.z)])
			if kd == "enter" and it.get("out") is Vector3:
				var o: Vector3 = it["out"]
				var g := _yer(o.x, o.y, o.z)
				var ok := _bos(Vector3(o.x, maxf(o.y, g if not is_nan(g) else o.y), o.z))
				if not ok or absf(g - o.y) > 1.0 or String(it.get("room", "")).ends_with("kage"):
					print("SON %s çıkış %s boş %s y %.1f zemin %.1f %s" % [vid, it.get("room", ""), ok, o.y, g, o])
	print("SON BITTI")
	get_tree().quit()


func _kumo() -> void:
	var K = Game.kumo_bl
	var n := 0
	for L in K.GE["links"]:
		var a: Array = L["p0"]
		var b: Array = L["p1"]
		var pa: Vector3 = K.O + Vector3(a[0], a[1], a[2])
		var pb: Vector3 = K.O + Vector3(b[0], b[1], b[2])
		var f := Vector3(pb.x - pa.x, 0, pb.z - pa.z).normalized()
		pa -= f * 4.0
		pb += f * 4.0
		var m := int(Vector2(pb.x - pa.x, pb.z - pa.z).length() / 0.4)
		var y := pa.y
		var bosluk := 0
		var kapali := 0
		var enb := 0.0
		var yer := Vector3.ZERO
		for i in m + 1:
			var q := pa.lerp(pb, float(i) / m)
			var g := _yer(q.x, y, q.z)
			if is_nan(g):
				bosluk += 1
				yer = q
				continue
			if i > 0 and absf(g - y) > absf(enb):
				enb = g - y
				if absf(enb) > 0.6:
					yer = q
			if not _bos(Vector3(q.x, g + 0.1, q.z)):
				kapali += 1
				yer = Vector3(q.x, g, q.z)
			y = g
		n += 1
		print("SON köprü %d %s boy %.0f %s boşluk %d kapalı %d basamak %.2f bitiş farkı %.1f @ %s" % [n, L["k"], pa.distance_to(pb), "SORUN" if bosluk > 1 or kapali > 1 or absf(enb) > 0.8 or absf(y - pb.y) > 2.0 else "tamam", bosluk, kapali, enb, y - pb.y, yer.round()])
		await get_tree().physics_frame
