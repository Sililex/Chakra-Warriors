extends Node
## CW04 pilot gri maket (Ateş • Sedirlerin ikinci yolu): _tmp/world_cw/pilot_fire.json (tools/cw_world/gen_layers.py).
## Eski dünyada açık deniz üstüne 400 m gri arazi + merdiven kolları + 18 m devrik gövde kurar; gerçek oyuncuyla
## alt yol (gövdenin altından) ve üst yol (gövdenin üstünden + merdivenle iniş) yürür; kat kaydı sorguları, iki kotta
## kayıt konumu -> yeniden doğuş; görüntüler _tmp/cw_pilot/*.png. Çıktı satırları "CWP".
var main: Node
var P: Dictionary
var O := Vector3.ZERO
var root: Node3D
var cam: Camera3D
var mate: Node3D = null
var mate_min := 1e9


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func W(x: float, n: float, y: float) -> Vector3:
	return O + Vector3(x, y, -n)


func _loc(p: Vector3) -> Vector3:
	return Vector3(p.x - O.x, p.y - O.y, -(p.z - O.z))


func _mat(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = 0.95
	return m


func _box(sz: Vector3, at: Vector3, yaw: float, col: Color, pitch := 0.0, collide := true) -> Node3D:
	var b := StaticBody3D.new()
	root.add_child(b)
	b.global_position = at
	b.rotation = Vector3(pitch, yaw, 0)
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = sz
	mi.mesh = bm
	mi.material_override = _mat(col)
	b.add_child(mi)
	if collide:
		var cs := CollisionShape3D.new()
		var sh := BoxShape3D.new()
		sh.size = sz
		cs.shape = sh
		b.add_child(cs)
	return b


func _terrain() -> void:
	var n: int = P["n"]
	var g: float = P["grid"]
	var half: float = P["half"]
	var hs: Array = P["h"]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in n - 1:
		for j in n - 1:
			var q := [[i, j], [i, j + 1], [i + 1, j + 1], [i + 1, j]]
			var v: Array = []
			for c in q:
				var y: float = hs[c[0] * n + c[1]]
				v.append(Vector3(-half + c[1] * g + g * 0.5, y, -(half - c[0] * g - g * 0.5)))
			for k in [0, 1, 2, 0, 2, 3]:
				var y2: float = v[k].y
				var band := fposmod(y2, 4.0) < 0.25
				st.set_color(Color(0.42, 0.44, 0.4) if not band else Color(0.3, 0.31, 0.29))
				st.add_vertex(v[k])
	st.generate_normals()
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = 1.0
	mi.material_override = m
	var body := StaticBody3D.new()
	root.add_child(body)
	body.global_position = O
	body.add_child(mi)
	var cs := CollisionShape3D.new()
	var sh := HeightMapShape3D.new()
	sh.map_width = n
	sh.map_depth = n
	var arr := PackedFloat32Array()
	arr.resize(n * n)
	for i in n:
		for j in n:
			arr[i * n + j] = hs[i * n + j]   # satır 0 = kuzey (-z), sütun 0 = batı
	sh.map_data = arr
	cs.shape = sh
	cs.scale = Vector3(g, 1.0, g)
	cs.position = Vector3(0, 0, 0)
	body.add_child(cs)


func _stairs() -> void:
	for s in P["stairs"]:
		var a := W(s["x0"], s["n0"], s["y0"])
		var b := W(s["x1"], s["n1"], s["y1"])
		var flat := Vector3(b.x - a.x, 0, b.z - a.z)
		var L := flat.length()
		var yaw := atan2(flat.x, flat.z)
		var w: float = s["w"]
		if s["kind"] == "landing":
			_box(Vector3(w, 0.3, L), (a + b) * 0.5 - Vector3(0, 0.15, 0), yaw, Color(0.55, 0.52, 0.47))
		else:
			var dy := b.y - a.y
			var k := maxi(1, roundi(absf(dy) / 0.16))
			var tr := L / k
			for i in k:
				var t := (i + 0.5) / k
				var top := a.y + dy * (float(i + 1) / k if dy > 0 else float(i) / k)
				var c := a.lerp(b, t)
				var hgt := 0.6
				_box(Vector3(w, hgt, tr), Vector3(c.x, top - hgt * 0.5, c.z), yaw, Color(0.62, 0.6, 0.55), 0.0, false)
			# kesintisiz eğik çarpışma (basamak burunlarından geçen düzlem)
			var ramp := _box(Vector3(w, 0.2, sqrt(L * L + dy * dy)), (a + b) * 0.5, 0.0, Color(1, 1, 1), 0.0, true)
			var zb := (b - a).normalized()
			var xb := Vector3.UP.cross(zb).normalized()
			var yb := zb.cross(xb)
			ramp.global_basis = Basis(xb, yb, zb)
			ramp.global_position = (a + b) * 0.5 - yb * 0.1
			ramp.get_child(0).visible = false
			# kol uçlarında düz sahanlık dudağı (1,2 m): rampa ucu ile arazi arasında basamak kalmasın
			var hd := flat.normalized()
			_box(Vector3(w, 0.3, 1.2), Vector3(a.x, a.y - 0.15, a.z) - hd * 0.6, yaw, Color(0.55, 0.52, 0.47))
			_box(Vector3(w, 0.3, 1.2), Vector3(b.x, b.y - 0.15, b.z) + hd * 0.6, yaw, Color(0.55, 0.52, 0.47))
		# korkuluk 1,05 m iki yanda
		var side := Vector3(cos(yaw), 0, -sin(yaw)) * (w * 0.5 + 0.05)
		for sg in [-1.0, 1.0]:
			var pa: Vector3 = a + side * sg + Vector3(0, 1.05, 0)
			var pb: Vector3 = b + side * sg + Vector3(0, 1.05, 0)
			var mid := (pa + pb) * 0.5
			var rl := pa.distance_to(pb)
			_box(Vector3(0.08, 0.08, rl), mid, yaw, Color(0.35, 0.25, 0.18), -atan2(pb.y - pa.y, Vector2(pb.x - pa.x, pb.z - pa.z).length()), false)
			_box(Vector3(0.08, 1.1, 0.08), pa - Vector3(0, 0.55, 0), yaw, Color(0.35, 0.25, 0.18), 0.0, false)


func _span() -> Node3D:
	var sp: Dictionary = P["span"]
	var yawc: float = deg_to_rad(float(sp["yaw_deg"]))
	var dir := Vector3(sin(yawc), 0, -cos(yawc))   # pusula -> Godot (z = -kuzey)
	var yaw := atan2(dir.x, dir.z)
	var top: float = sp["top"]
	var th: float = sp["thick"]
	var c := W(sp["x"], sp["n"], top - th * 0.5)
	var log := _box(Vector3(sp["w"], th, sp["len"]), c, yaw, Color(0.45, 0.3, 0.2))
	# üç payanda kökü: iki uçta yamaca inen kök uzantısı (yürünebilir eğik)
	for sg in [-1.0, 1.0]:
		var e: Vector3 = c + dir * sg * (float(sp["len"]) * 0.5 + 3.0)
		_box(Vector3(float(sp["w"]) + 0.6, th, 6.4), e + Vector3(0, -0.6, 0), yaw, Color(0.4, 0.27, 0.18), sg * deg_to_rad(8.0))
	Game.add_floor(log, "fire:U", Vector2(c.x, c.z), Vector2(sp["w"], sp["len"]), log.rotation.y, O.y + top)
	return log


func _markers() -> void:
	for k in P["nodes"]:
		var v: Dictionary = P["nodes"][k]
		var p := W(v["x"], v["n"], v["y"])
		var l := Label3D.new()
		l.text = "%s  %s  %+.0f m" % [k, v["name"], v["y"]]
		l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		l.font_size = 64
		l.pixel_size = 0.02
		l.modulate = Color(1, 0.9, 0.3)
		l.no_depth_test = true
		root.add_child(l)
		l.global_position = p + Vector3(0, 4.0, 0)
		_box(Vector3(0.3, 3.0, 0.3), p + Vector3(0, 1.5, 0), 0.0, Color(1, 0.8, 0.1), 0.0, false)


func _route(tag: String, keys: Array, reach := 2.5) -> bool:
	var pl = main.player
	for key in keys:
		var v: Dictionary = P["nodes"][key]
		var q := Vector3(v["x"], v["y"], v["n"])
		var t0 := Time.get_ticks_msec()
		var last: Vector3 = pl.global_position
		var lt := t0
		var stucks := 0
		var miny := 1e9
		var maxy := -1e9
		while true:
			var lp := _loc(pl.global_position)
			miny = minf(miny, lp.y)
			if mate != null and is_instance_valid(mate) and tag == "UST" and key == "U":
				mate_min = minf(mate_min, _loc(mate.global_position).y)
			maxy = maxf(maxy, lp.y)
			var d := Vector2(q.x - lp.x, q.z - lp.z)
			if d.length() < reach:
				break
			var D := Vector3(d.x, 0, -d.y).normalized()
			pl.yaw = rad_to_deg(atan2(-D.x, -D.z))
			if Hud.dialog_open():
				Hud.close_dialog()
			Input.action_press("forward")
			await get_tree().physics_frame
			if Time.get_ticks_msec() - lt > 1500:
				if pl.global_position.distance_to(last) < 0.6:
					stucks += 1
				last = pl.global_position
				lt = Time.get_ticks_msec()
			if stucks >= 3 or Time.get_ticks_msec() - t0 > 90000 or lp.y < -30.0:
				Input.action_release("forward")
				print("CWP %s TAKILDI -> %s hedef %.0f,%.0f y%.1f  konum %.1f,%.1f y%.1f" % [tag, key, q.x, q.z, q.y, lp.x, lp.z, lp.y])
				print("CWP   hiz %s yerde %s kilit %.2f eylem '%s'" % [str(pl.velocity), str(pl.is_on_floor()), float(pl.input_locked), str(pl.combat.action if pl.combat else "")])
				var fw := Vector3(-sin(deg_to_rad(pl.yaw)), 0, -cos(deg_to_rad(pl.yaw)))
				for hh in [-0.5, 0.05, 0.3, 1.0, 1.8]:
					var o: Vector3 = pl.global_position + Vector3(0, hh, 0)
					var rq := PhysicsRayQueryParameters3D.create(o, o + fw * 3.0)
					rq.exclude = [pl.get_rid()]
					var hit: Dictionary = get_tree().current_scene.get_world_3d().direct_space_state.intersect_ray(rq)
					if not hit.is_empty():
						print("CWP   engel h%.1f: %s y%.2f normal %s" % [hh, str(hit["collider"].get_class()), _loc(hit["position"]).y, str(hit["normal"])])
				var rq2 := PhysicsRayQueryParameters3D.create(pl.global_position + fw * 1.0 + Vector3(0, 2, 0), pl.global_position + fw * 1.0 + Vector3(0, -5, 0))
				rq2.exclude = [pl.get_rid()]
				var h2: Dictionary = get_tree().current_scene.get_world_3d().direct_space_state.intersect_ray(rq2)
				if not h2.is_empty():
					print("CWP   1 m önde zemin y%.2f %s normal %s" % [_loc(h2["position"]).y, str(h2["collider"].get_class()), str(h2["normal"])])
				return false
		var e := _loc(pl.global_position)
		print("CWP %s -> %s vardi: y %.2f (hedef %.1f, yolda %.1f..%.1f) %.1f sn" % [tag, key, e.y, q.y, miny, maxy, (Time.get_ticks_msec() - t0) / 1000.0])
		if mate != null and is_instance_valid(mate):
			var mp := _loc(mate.global_position)
			print("CWP     arkadas: uzaklik %.1f m, y %.2f, kat '%s'" % [mate.global_position.distance_to(pl.global_position), mp.y, Game.floor_id_at(mate.global_position)])
	Input.action_release("forward")
	return true


func _shot(eye: Vector3, at: Vector3, name: String) -> void:
	cam.global_position = eye
	cam.look_at(at, Vector3.UP)
	await _w(0.8)
	get_viewport().get_texture().get_image().save_png("res://../_tmp/cw_pilot/" + name + ".png")


func _shot_pl(name: String) -> void:
	await _w(1.0)
	get_viewport().get_texture().get_image().save_png("res://../_tmp/cw_pilot/" + name + ".png")


func _ready() -> void:
	await get_tree().process_frame
	var f := FileAccess.open(ProjectSettings.globalize_path("res://../_tmp/world_cw/pilot_fire.json"), FileAccess.READ)
	P = JSON.parse_string(f.get_as_text())
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/cw_pilot"))
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _w(3.0)
	# açık deniz: 440 m karede arazi hep < -3 olan ilk yer (köyden dışa doğru tarama)
	var start: Vector3 = main.player.global_position
	var found := false
	for r in range(3000, 40000, 1500):
		for a in 16:
			var c := start + Vector3(cos(a * TAU / 16.0), 0, sin(a * TAU / 16.0)) * r
			var ok := true
			for i in 9:
				for j in 9:
					if Game.terrain_height(c.x - 220 + i * 55, c.z - 220 + j * 55) > -3.0:
						ok = false
			if ok:
				O = Vector3(c.x, 4.0, c.z)
				found = true
				break
		if found:
			break
	print("CWP yer %s bulundu %s" % [str(O), str(found)])
	root = Node3D.new()
	get_tree().current_scene.add_child(root)
	# maket arazisini oyunun yükseklik yamasına da yaz: NPC / yerleştirme kodu araziyi buradan okur (yeni dünyada da böyle olacak)
	var pn: int = P["n"]
	var dat := PackedFloat32Array()
	dat.resize(pn * pn)
	for i in pn * pn:
		dat[i] = float(P["h"][i]) + O.y
	var hf: float = P["half"]
	Game.patches.append({"id": "cw_pilot", "x0": O.x - hf, "z0": O.z - hf, "size": hf * 2.0, "n": pn, "res": float(P["grid"]), "fade": 1.0, "data": dat})
	print("CWP yama: U'da arazi %.2f" % (Game.terrain_height(O.x, O.z) - O.y))
	_terrain()
	_stairs()
	var log := _span()
	_markers()
	await _w(0.5)
	var pl = main.player
	var A: Dictionary = P["nodes"]["A"]
	pl.respawn(W(A["x"], A["n"], A["y"] + 0.5))
	await _w(1.5)
	# --- 1) alt yol: A -> L (gövdenin altından) -> C
	var ok1 := await _route("ALT", ["L", "C"])
	# kat sorgusu gövdenin altında / üstünde
	var U: Dictionary = P["nodes"]["U"]
	var up := W(U["x"], U["n"], 0)
	print("CWP kat: arazi %.2f | ref alt %.2f | ref üst %.2f | gövde kimliği alt '%s' üst '%s'" % [
		Game.ground_height(up.x, up.z) - O.y, Game.surface_at(up.x, up.z, O.y + 1.0) - O.y, Game.surface_at(up.x, up.z, O.y + 18.0) - O.y,
		Game.floor_id_at(W(U["x"], U["n"], 0.1)), Game.floor_id_at(W(U["x"], U["n"], 18.1))])
	# --- 2) üst yol: C -> D -> U (gövde) -> B -> F (merdivenle iniş) -> A
	# takım arkadaşı (gerçek dost sistemi): tanış + takıma al
	var v = ClanResident.new()
	v.clan = "nara"
	v.vid = "konoha"
	v.given = ClanWorld.person_name(v.clan, false)
	v.display_override = v.given
	v.role = "nurse"
	v.look_extra = ClanWorld.clan_look(v.clan, "chunin", "konoha", false, "adult")
	main.actors.add_child(v)
	v.global_position = pl.global_position + Vector3(2, 0, 0)
	await _w(0.5)
	Friends._meet(v)
	var fid := String(v.get_meta("friend_id"))
	v.vanish()
	Menus.clear()
	Friends.set_party(fid, true)
	await _w(5.0)
	mate = null
	for n in get_tree().get_nodes_in_group("fighters") if get_tree().has_group("fighters") else []:
		if n.has_meta("teammate"):
			mate = n
	if mate == null:
		for n in get_tree().current_scene.find_children("*", "Enemy", true, false):
			if n.has_meta("teammate"):
				mate = n
	print("CWP takim arkadasi %s" % ("VAR y %.2f" % _loc(mate.global_position).y if mate else "YOK"))
	var ok2 := await _route("UST", ["D", "U"])
	var pu := _loc(pl.global_position)
	print("CWP gövde üstünde y %.2f kimlik '%s'" % [pu.y, Game.floor_id_at(pl.global_position)])
	await _w(3.0)
	if mate != null and is_instance_valid(mate):
		var m2 := _loc(mate.global_position)
		print("CWP arkadas gövde yolunda en düşük y %.2f; 3 sn sonra y %.2f kat '%s' uzaklik %.1f" % [mate_min, m2.y, Game.floor_id_at(mate.global_position), mate.global_position.distance_to(pl.global_position)])
	# düşme: gövdeden yana yürü
	var sp0: Dictionary = P["span"]
	var yc: float = deg_to_rad(float(sp0["yaw_deg"]))
	var side := Vector3(cos(yc), 0, sin(yc))
	pl.yaw = rad_to_deg(atan2(-side.x, -side.z))
	Input.action_press("forward")
	await _w(2.5)
	Input.action_release("forward")
	await _w(2.0)
	var pf := _loc(pl.global_position)
	print("CWP dusme: gövdeden yana inildi -> y %.2f can %.0f/%.0f" % [pf.y, float(pl.hp), float(pl.max_hp)])
	pl.respawn(W(U["x"], U["n"], 18.5))
	await _w(1.0)
	# kayıt konumu üstte -> doğuş -> aynı kotta mı
	var sp: Array = Game._save_pos()
	pl.respawn(Vector3(sp[0], sp[1], sp[2]))
	await _w(1.0)
	print("CWP kayit-ust: kaydedilen y %.2f -> doğuş sonrası y %.2f" % [float(sp[1]) - O.y, _loc(pl.global_position).y])
	var ok3 := await _route("UST2", ["B", "F", "A"])
	# kayıt konumu altta (gövdenin tam altı) -> doğuş -> alt kotta mı
	pl.respawn(W(U["x"], U["n"], 0.5))
	await _w(1.0)
	var sp2: Array = Game._save_pos()
	pl.respawn(Vector3(sp2[0], sp2[1], sp2[2]))
	await _w(1.0)
	print("CWP kayit-alt: kaydedilen y %.2f -> doğuş sonrası y %.2f" % [float(sp2[1]) - O.y, _loc(pl.global_position).y])
	# opsiyon kolları: B -> E (88 rıht) -> C (157 rıht)
	pl.respawn(W(P["nodes"]["B"]["x"], P["nodes"]["B"]["n"], 18.5))
	await _w(1.0)
	var ok4 := await _route("SIRT", ["E", "C"])
	# --- dev çağırma: gövdenin üstünde ve altında
	for at in [["ust", W(U["x"], U["n"], 18.5)], ["alt", W(P["nodes"]["L"]["x"], P["nodes"]["L"]["n"], 0.5)]]:
		pl.respawn(at[1])
		await _w(1.0)
		var tiers: Dictionary = Contracts.DEFS["kurbağa"]["tiers"]
		var ti: int = tiers.keys().max()
		var sm = Summon.new()
		sm.contract = "kurbağa"
		sm.tier = ti
		sm.def = tiers[ti]
		sm.owner_f = pl
		sm.team = pl.team
		get_tree().current_scene.add_child(sm)
		sm.global_position = pl.global_position
		sm.life = 999.0
		await _w(3.0)
		var sl := _loc(sm.global_position)
		var pl2 := _loc(pl.global_position)
		print("CWP dev cagri (%s): boy %.1f, cagri y %.2f, oyuncu y %.2f, icinde %s" % [at[0], float(sm.height), sl.y, pl2.y, str(sm._inside(pl))])
		await _shot_pl("f_dev_" + at[0])
		sm.dismiss()
		await _w(1.5)
	# oyuncu kamerası gövdenin altında
	pl.respawn(W(P["nodes"]["L"]["x"], P["nodes"]["L"]["n"], 0.5))
	await _w(1.5)
	await _shot_pl("g_oyuncu_kamerasi_alt")
	# gece
	main.world.env.time_of_day = 0.0
	await _w(2.0)
	await _shot_pl("h_gece_alt")
	pl.respawn(W(U["x"], U["n"], 18.5))
	await _w(1.5)
	await _shot_pl("i_gece_ust")
	main.world.env.time_of_day = 0.4
	await _w(1.0)
	# --- görüntüler
	cam = Camera3D.new()
	cam.fov = 60.0
	get_tree().current_scene.add_child(cam)
	cam.make_current()
	Hud.visible = false
	var c0 := W(U["x"], U["n"], 10)
	await _shot(c0 + Vector3(120, 80, 120), c0, "a_genel")
	await _shot(c0 + Vector3(-110, 60, -90), c0, "b_genel_ters")
	var Lp := W(P["nodes"]["L"]["x"], P["nodes"]["L"]["n"], 1.7)
	await _shot(Lp + Vector3(25, 0.5, 30), Lp + Vector3(0, 8, 0), "c_alttan_govde")
	await _shot(W(U["x"], U["n"], 19.7) + Vector3(-12, 0, 8), W(U["x"], U["n"], 18.5), "d_govde_ustu")
	var Bp := W(P["nodes"]["B"]["x"], P["nodes"]["B"]["n"], 18)
	var Fp := W(P["nodes"]["F"]["x"], P["nodes"]["F"]["n"], 7)
	await _shot((Bp + Fp) * 0.5 + Vector3(30, 25, 25), (Bp + Fp) * 0.5, "e_merdiven_BF")
	print("CWP SONUC alt %s ust %s ust2 %s sirt %s" % [str(ok1), str(ok2), str(ok3), str(ok4)])
	get_tree().quit()
