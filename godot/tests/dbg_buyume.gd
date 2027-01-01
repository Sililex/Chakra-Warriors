extends Node
## Basılı tut = büyük jutsu: her teknik kısa (x1) ve uzun (x4 chakra) atılır, sabit yan kameradan aynı anlarda görüntü alınır.
## Ölçü: atıştan önceki kareye göre değişen piksel sayısı. Argüman: --say=N (element başına), --el=katon,doton
const KV2 := preload("res://scripts/combat/fx/katon_v2/kayit.gd")
var main: Node
const KAM := Vector3(15, 5, -6)


func _arg(ad: String, vars: String) -> String:
	for a in OS.get_cmdline_user_args():
		if String(a).begins_with("--" + ad + "="):
			return String(a).split("=", true, 1)[1]
	return vars


func _bekle(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _img() -> Image:
	var img := get_viewport().get_texture().get_image()
	img.convert(Image.FORMAT_RGB8)
	img.resize(640, 360, Image.INTERPOLATE_BILINEAR)
	return img


func _fark(a: Image, b: Image) -> int:
	var x := a.get_data()
	var y := b.get_data()
	var n := 0
	for i in range(0, x.size(), 3):
		if absi(x[i] - y[i]) + absi(x[i + 1] - y[i + 1]) + absi(x[i + 2] - y[i + 2]) > 60:
			n += 1
	return n


func _at(pl, id: String, yer: Vector3, k: float, cam: Camera3D) -> Array:
	pl.global_position = yer
	pl.velocity = Vector3.ZERO
	pl.facing = 0.0
	pl.max_chakra = 99999.0
	pl.chakra = 99999.0
	pl.hp = pl.max_hp
	var en = Enemy.new()
	var a = Enemy.archetype("genin_rival", 0)
	a["jutsu"] = []
	a["hp"] = 9999999.0
	en.setup(a)
	get_tree().current_scene.add_child(en)
	en.global_position = yer + Vector3(0, 0, -12)
	en.set_physics_process(false)
	en.set_process(false)
	pl.combat.lock_target = en
	pl.combat.face_to(en)
	cam.global_position = yer + KAM
	cam.look_at(yer + Vector3(0, 1.8, -7))
	cam.current = true
	await _bekle(0.5)
	var once := _img()
	pl.set_meta("yogurma", k)
	pl.set_meta("yogurma_t", Game.now())
	Jutsu.execute(pl, id, en)
	var en_cok := 0
	var secilen: Image = null
	for i in 5:
		await _bekle(0.28)
		var g := _img()
		var f := _fark(once, g)
		if secilen == null or f > en_cok:
			en_cok = f
			secilen = g
	var hp: float = 9999999.0 - en.hp
	if is_instance_valid(en):
		en.queue_free()
	pl.remove_meta("yogurma")
	return [en_cok, secilen, hp]


## çölde düz, engelsiz yer: 60x60 m içinde yükseklik farkı en az olan nokta
func _duz_yer() -> Vector3:
	var v = Game.village("suna")
	var o := Game.from_map(Vector2(float(v["x"]), float(v["y"])))
	var en := INF
	var iyi := o
	for hal in [1.5, 1.8, 2.1, 2.5, 3.0]:
		for i in 48:
			var a := TAU * i / 48.0
			var p := o + Vector3(cos(a), 0, sin(a)) * float(v["r"]) * float(hal)
			var lo := INF
			var hi := -INF
			for dx in [-30, -15, 0, 15, 30]:
				for dz in [-45, -30, -15, 0, 15]:
					var h: float = Game.ground_height(p.x + dx, p.z + dz)
					lo = minf(lo, h)
					hi = maxf(hi, h)
			if hi - lo < en:
				en = hi - lo
				iyi = Vector3(p.x, Game.ground_height(p.x, p.z), p.z)
	print("BUYUME yer ", iyi, " kot farkı %.1f m" % en)
	return iyi


## yapılar kurulduktan sonra: kameradan atış hattının her yerine engelsiz bakan, çevresi boş nokta
func _acik(o: Vector3) -> Vector3:
	var w := (main as Node3D).get_world_3d().direct_space_state
	for hal in 14:
		for i in 16:
			var a := TAU * i / 16.0
			var p := o + Vector3(cos(a), 0, sin(a)) * 12.0 * hal
			p.y = Game.ground_height(p.x, p.z)
			var iyi := true
			for k in [0.0, -4.0, -8.0, -12.0, -18.0]:
				var h := p + Vector3(0, 1.4, k)
				for g in [KAM, Vector3(-12, 3, -6), Vector3(0, 9, -6)]:
					if not w.intersect_ray(PhysicsRayQueryParameters3D.create(p + g, h, 1)).is_empty():
						iyi = false
						break
				if not iyi:
					break
			if iyi:
				print("BUYUME açık nokta ", p)
				return p
	print("BUYUME açık nokta yok")
	return o


func _ready() -> void:
	await get_tree().process_frame
	var say := int(_arg("say", "8"))
	var out := ProjectSettings.globalize_path("res://").path_join("../_tmp/buyume")
	DirAccess.make_dir_recursive_absolute(out)
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12),
		"top": Color(0.15, 0.2, 0.33), "top2": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17), "top_style": "ceket", "pants_style": "ninja", "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	await main._start_new_game()
	await _bekle(3.0)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _bekle(1.5)
	Hud.root.visible = false
	main.world.env.time_of_day = 0.45
	WorldDay.auto = false
	var pl = main.player
	Game.profile["level"] = 60
	pl.apply_profile_stats()
	var mk := _duz_yer()
	pl.respawn(mk + Vector3.UP * 0.5)
	await main._settle_world(8000)
	mk = _acik(mk)
	pl.respawn(mk + Vector3.UP * 0.5)
	var cam := Camera3D.new()
	cam.far = 4000.0
	add_child(cam)
	for el in _arg("el", "katon,doton,raiton,suiton,futon").split(","):
		var ids: Array = []
		for f in DirAccess.get_files_at("res://scripts/combat/fx/%s_v2/" % el):
			var id := f.get_basename()
			if f.ends_with(".gd") and Data.jutsu.has(id) and Combat.yogurulur(Data.jutsu[id]):
				ids.append(id)
		ids.sort()
		var adim := maxf(1.0, float(ids.size()) / say)
		var q := 0.0
		while int(q) < ids.size():
			var id: String = ids[int(q)]
			q += adim
			var a: Array = await _at(pl, id, mk, 1.0, cam)
			await _bekle(1.6)
			var b: Array = await _at(pl, id, mk, 4.0, cam)
			await _bekle(2.2)
			print("BUYUME %s %s kisa=%d uzun=%d kat=%.2f hasar=%.0f/%.0f kendi=%s" % [el, id, a[0], b[0], float(b[0]) / maxf(1.0, a[0]), a[2], b[2],
				KV2.kendi_olcer(id)])
			var cift := Image.create(1284, 360, false, Image.FORMAT_RGB8)
			cift.blit_rect(a[1], Rect2i(0, 0, 640, 360), Vector2i.ZERO)
			cift.blit_rect(b[1], Rect2i(0, 0, 640, 360), Vector2i(644, 0))
			cift.save_jpg("%s/%s_%s.jpg" % [out, el, id], 0.85)
	print("BUYUME BITTI")
	get_tree().quit()
