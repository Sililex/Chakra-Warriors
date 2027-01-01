extends Node
## Savaşta köy yıkımı: her köyde bir binaya oyuncunun, bir binaya düşmanın ağır vuruşu; yıkılan sayısı + görüntü
const VB := preload("res://scripts/world/village_blast.gd")
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

var _vuruldu := {}

## yıkık modelin kendi çarpışması hedef olmaz
func _yikik(b: Node) -> bool:
	for g in VB._down:
		var r = g.get("rubble")
		var c = g.get("rubble_cs")
		if r != null and is_instance_valid(r) and (r == b or r.is_ancestor_of(b)) or c != null and is_instance_valid(c) and (c == b or c is Node and (c.is_ancestor_of(b) or b.is_ancestor_of(c))):
			return true
	return false

## merkeze en yakın bina çarpışması (en az 5 m yüksek)
func _bina(c: Vector3, r0: float, r1: float) -> CollisionShape3D:
	var sp: PhysicsDirectSpaceState3D = main.player.get_world_3d().direct_space_state
	for h in range(int(r0), int(r1), 6):
		for i in 24:
			var a := TAU * i / 24.0
			var q := c + Vector3(sin(a), 0, cos(a)) * h
			q.y = Game.ground_height(q.x, q.z) + 3.0
			var e := PhysicsRayQueryParameters3D.create(q, q + Vector3(sin(a), 0, cos(a)) * 8.0, 1)
			e.exclude = [main.player.get_rid()]
			var o := sp.intersect_ray(e)
			if o.is_empty() or not (o["collider"] is StaticBody3D):
				continue
			var b: StaticBody3D = o["collider"]
			var cs = b.shape_owner_get_owner(b.shape_find_owner(int(o["shape"])))
			if cs is CollisionShape3D and not cs.disabled and not _vuruldu.has(cs.get_instance_id()) and not _yikik(b):
				var f: Array = VB._foot(cs)
				if not f.is_empty() and float(f[8]) > 4.5 and float(f[8]) < 60.0 and float(f[7]) > 3.0 and float(f[7]) < 40.0:
					cs.set_meta("vur", o["position"])
					return cs
	return null

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	pl.set_physics_process(false)
	var cam := Camera3D.new()
	cam.far = 4000.0
	cam.fov = 60.0
	get_tree().current_scene.add_child(cam)
	cam.make_current()
	for vid in OS.get_environment("KV").split(","):
		var v: Dictionary = Game.village(vid)
		var c := Vector3(float(v["x"]), 0, -float(v["y"]))
		c.y = Game.terrain_height(c.x, c.z) + 0.5
		pl.global_position = c
		var SB = load("res://scripts/world/suna_bl.gd")
		for k in 60:
			await _w(1.0)
			if vid == "konoha" and k > 6 or vid == "kumo" and Game.kumo_bl != null and Game.kumo_bl.built:
				break
			if SB.son != null and is_instance_valid(SB.son) and SB.son.vid == vid:
				break
		await _w(5.0)
		var rm = Game.world.get("road_map")
		if rm != null and rm.local_map != null:
			rm.local_map.get_image().save_jpg("res://../_tmp/agac/harita_%s.jpg" % vid)
			print("HARITA %s arazi %.1f kaba %.1f dikdortgen %s" % [vid, Game.terrain_height(c.x, c.z), Game.ground_height(c.x, c.z), rm.local_rect])
		var son := []
		var say := int(OS.get_environment("SAY")) if OS.get_environment("SAY") != "" else 2
		for no in say:
			var kim := "oyuncu" if no % 2 == 0 else "dusman"
			var cs := _bina(c, [24.0, 60.0, 110.0, 160.0, 210.0, 260.0][no % 6], 420.0)
			if cs == null:
				son.append(kim + " bina bulunamadı")
				continue
			_vuruldu[cs.get_instance_id()] = true
			var p: Vector3 = cs.get_meta("vur")
			var yp: Array = cs.get_meta("yapi", [])
			var ft: Array = VB._foot(cs)
			var d := (p - c) * Vector3(1, 0, 1)
			cam.global_position = p - d.normalized() * 26.0 + Vector3.UP * 9.0
			cam.look_at(p + Vector3.UP * 3.0)
			var saldiran = pl
			if kim == "dusman":
				for f in get_tree().get_nodes_in_group("fighters"):
					if f != pl:
						saldiran = f
						break
			await _w(1.0)
			get_viewport().get_texture().get_image().save_jpg("res://../_tmp/agac/vur_%s_%d_0.jpg" % [vid, no])
			var n0: int = VB._down.size()
			var t0 := Time.get_ticks_usec()
			WorldDamage.impact(p, 6.0, {"dmg": 160.0, "kind": "heavy", "attacker": saldiran})
			print("    SURE vuruş işlendi %.1f ms, sırada %d bina" % [(Time.get_ticks_usec() - t0) / 1000.0, VB._q.size()])
			await _w(3.5)
			get_viewport().get_texture().get_image().save_jpg("res://../_tmp/agac/vur_%s_%d_1.jpg" % [vid, no])
			var kap: bool = not is_instance_valid(cs) or cs.disabled
			son.append("%s%s" % [kim, "+" if kap else "-"])
			print("  VUR %s %d %s %s boy %.0f genis %.0f yikilan %d hedef kapandi %s" % [vid, no, kim, yp[0] if not yp.is_empty() else "ADSIZ " + str(cs.get_parent().name) + "/" + cs.shape.get_class(), ft[8], ft[7], VB._down.size() - n0, kap])
			if not kap:   # neden ayakta: elenme koşulları + gerçekten yıkılanlar
				var yer: Vector3 = yp[3] if yp.size() > 3 and yp[3] is Vector3 else cs.global_position
				print("    TANI hedef yer %s vuruş %s yatay %.1f iz [%.1f %.1f yarı %.1f %.1f taban %.1f] kullanılmış %s wd_h %s wd_reg %s gövde %s/%s köy %s oyuncuya %.0f m" % [yer.round(), p.round(), Vector2(yer.x - p.x, yer.z - p.z).length(), ft[0], ft[1], ft[4], ft[5], ft[9], VB._cs_used.has(cs.get_instance_id()), cs.has_meta("wd_h"), cs.has_meta("wd_reg"), cs.get_parent().get_parent().name, cs.get_parent().name, LazyFx.g("VillageFall").vid_at(p, 1.1), p.distance_to(pl.global_position)])
				for g in VB._down.slice(n0):
					var gy: Array = g.get("yapi", [])
					print("    TANI yıkılan %s yer %s vuruşa %.1f m" % [gy[0] if not gy.is_empty() else "adsız", (g["pos"] as Vector3).round(), Vector2(g["pos"].x - p.x, g["pos"].z - p.z).length()])
		print("VURUS %s: %s | FPS %d" % [vid, " / ".join(son), Engine.get_frames_per_second()])
	print("VURUS bitti")
	get_tree().quit()
