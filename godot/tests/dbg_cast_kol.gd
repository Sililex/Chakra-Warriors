extends Node
## Ölçüm: jutsu atışının sonunda kollar kalkıyor mu? Her tarzdan bir jutsu gerçek akışla atılır (begin_cast);
## 3 sn boyunca 0,05 sn'de bir: el yüksekliği (kalçaya göre), oynayan klip, atış pozu ağırlığı, eylem.
var main: Node
var _son := [0.0, 0.0]


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	Hud.show_game_hud(false)
	await get_tree().create_timer(3.0).timeout
	var pl = main.player
	for i in 16:   # eve giriş oyun başladıktan biraz sonra: önce girmesini bekle
		if Interiors.inst != null and Interiors.inst.inside != "":
			break
		await get_tree().create_timer(0.5).timeout
	for i in 20:   # yeni oyun evin içinde başlar: dışarı çık, açık yere geç (kamera duvarda kalmasın)
		if Interiors.inst == null or Interiors.inst.inside == "":
			break
		main._leave_interior()
		await get_tree().create_timer(0.5).timeout
	var v = Game.village("konoha")
	var q = Missions.open_ground(Game.from_map(Vector2(float(v["x"]), float(v["y"]))) + Vector3(-120, 0, -120), 40.0)
	q.y = Game.ground_height(q.x, q.z) + 0.5
	pl.global_position = q
	pl.velocity = Vector3.ZERO
	await get_tree().create_timer(4.0).timeout
	var bos := -1.0   # karakteri en açık yöne çevir (önündeki kamera duvarda kalmasın)
	var en_iyi := 0.0
	for a in 12:
		var yd := Vector3(-sin(a * TAU / 12.0), 0, -cos(a * TAU / 12.0))
		var hit = pl.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(pl.global_position + Vector3.UP * 1.5, pl.global_position + Vector3.UP * 1.5 + yd * 8.0, 1))
		var d: float = 8.0 if hit.is_empty() else pl.global_position.distance_to(hit["position"])
		if d > bos:
			bos = d
			en_iyi = a * TAU / 12.0
	pl.facing = en_iyi
	pl.yaw = rad_to_deg(en_iyi)
	Game.profile["level"] = 40
	pl.chakra = 9999.0
	pl.max_chakra = 9999.0
	var e = Enemy.new()
	var a = Enemy.archetype("rogue", 0)
	a["hp"] = 999999.0
	e.setup(a)
	get_tree().current_scene.add_child(e)
	e.global_position = pl.global_position - pl.face_dir() * 6.0
	e.home = e.global_position
	e.set_physics_process(false)
	e.set_process(false)
	pl.combat.lock_target = e
	var sk: Skeleton3D = pl.model.skel
	print("KOL_YER oyuncu=", pl.global_position, " gorunur=", pl.model.is_visible_in_tree())
	pl.model.overlay.modification_processed.connect(func(): _son = [sk.get_bone_global_pose(sk.find_bone("LeftHand")).origin.y - sk.get_bone_global_pose(sk.find_bone("Hips")).origin.y,
		sk.get_bone_global_pose(sk.find_bone("RightHand")).origin.y - sk.get_bone_global_pose(sk.find_bone("Hips")).origin.y])
	var cam: Camera3D = pl.cam
	var hl := sk.find_bone("LeftHand")
	var hr := sk.find_bone("RightHand")
	var hp := sk.find_bone("Hips")
	for jid in ["bone_bullets", "suiton_suikoudan"]:
		if not Data.jutsu.has(jid):
			print("KOL yok ", jid)
			continue
		pl.combat.cooldowns.clear()
		pl.chakra = 9999.0
		if not Game.profile.has("jutsu"):
			Game.profile["jutsu"] = []
		if not Game.profile["jutsu"].has(jid):
			Game.profile["jutsu"].append(jid)
		pl.combat.begin_cast(jid)
		var st := ""
		var en := -9.0
		for k in 60:
			await get_tree().create_timer(0.05).timeout
			var ca = pl.get_node_or_null("CastAnim")
			var l: float = _son[0]
			var r: float = _son[1]
			if k % 3 == 2 and true:
				pl.set_process(false)
				var fd: Vector3 = pl.face_dir()
				var c: Vector3 = pl.global_position + Vector3.UP * 1.0
				cam.global_position = c + fd * 2.2 + fd.cross(Vector3.UP).normalized() * 1.2 + Vector3.UP * 1.6
				cam.look_at(c)
				await main.shot("kol_%s_%02d" % [jid, k])
				pl.set_process(true)
			en = maxf(en, maxf(l, r))
			var w: float = float(pl.model.overlay.weights.get("cast", 0.0))
			print("KOL %s t=%.2f L=%.2f R=%.2f anim=%s cast=%.2f eylem=%s ca=%s" % [jid, k * 0.05 + 0.05, l, r, pl.model.current, w, pl.combat.action,
				("%.2f/%.2f" % [ca.t, ca.total_t]) if ca else "-"])
		print("KOL_OZET %s stil=%s en_yuksek_el=%.2f" % [jid, CastAnim.style_for(jid, Data.jutsu[jid]), en])
		await get_tree().create_timer(0.8).timeout
	print("KOL TEST OK")
	get_tree().quit()
