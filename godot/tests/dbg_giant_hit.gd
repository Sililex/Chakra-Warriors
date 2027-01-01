extends Node
## Dev beden isabet ölçümü: kuyruklu canavar (dönüşüm + binme boyu) kombosu ve binilen dev çağrılar, uzaklığa / yöne göre gerçek hasar
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _foe(pos: Vector3) -> Enemy:
	var e := Enemy.new()
	var a = Enemy.archetype("rogue", 1)
	a["respawn"] = false
	if OS.get_environment("ONLY") == "small":
		a["guard"] = 0.0   # fizik kapalı hedef bloktan çıkamıyor: yalnız isabet ölçülsün
	e.setup(a)
	main.actors.add_child(e)
	pos.y = Game.ground_height(pos.x, pos.z)
	e.global_position = pos
	e.home = pos
	e.max_hp = 1e7
	e.hp = 1e7
	e.set_physics_process(false)
	return e
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "uzumaki", "element": "katon", "hair_style": "diken", "hair": Color(0.9, 0.7, 0.2), "top": Color(0.9, 0.45, 0.1), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.4, 0.9)}
	main._start_new_game()
	var pl: Player = main.player
	await _w(1.5)
	Hud.close_dialog()
	for q0 in 60:   # oyun yeni karakteri birkaç saniye sonra evine sokar: önce o bitsin, sonra evden çık
		if main.loading == null and Interiors.inst.inside != "" and not Interiors.inst.busy:
			break
		await _w(0.25)
	await _w(1.0)
	if Interiors.inst.inside != "":
		Interiors.inst.abort()
	await _w(1.0)
	Hud.close_dialog()
	print("GH icerde mi: '%s'" % Interiors.inst.inside)
	pl.max_hp = 1e9; pl.hp = 1e9; pl.max_chakra = 1e6; pl.chakra = 1e6
	var vs = Game.village("suna")
	pl.respawn(Game.from_map(Vector2(vs["x"] + float(vs["r"]) + 400, vs["y"])))
	await _w(1.0)
	var org: Vector3 = pl.global_position
	var cl = pl.combat.modes.cloak
	if OS.get_environment("ONLY") in ["", "beast"]:
		for bid in (OS.get_environment("BEASTS").split(",", false) if OS.get_environment("BEASTS") != "" else ["isobu", "kurama", "gyuki", "shukaku"]):
			for ride in [false, true]:
				Game.profile["jinchuriki"] = bid
				cl.ride_id = bid if ride else ""
				if ride: cl.ride_life = 9999.0
				pl.global_position = org
				cl.set_level(6)
				await _w(0.8)
				if not is_instance_valid(cl.rig):
					print("GH %s ride=%s rig yok" % [bid, ride]); continue
				var h: float = cl.rig.height_m
				print("GH %s ride=%s h=%.1f oyuncu_yer=%.1f agiz=%s" % [bid, ride, h, pl.global_position.y - Game.ground_height(pl.global_position.x, pl.global_position.z), str(cl.rig.mouth_pos() - pl.global_position)])
				for dist in [3.0, h * 0.4, h * 0.8]:
					for ang in [0.0, 80.0]:
						var row := []
						for st in 4:
							pl.global_position = org
							pl.velocity = Vector3.ZERO
							pl.yaw = 0.0
							pl.facing = 0.0
							var f = _foe(org + Vector3(0, 0, -dist).rotated(Vector3.UP, deg_to_rad(ang)))
							await _w(0.12)
							cl.combo_i = st
							cl.combo_t = Time.get_ticks_msec() * 0.001
							cl.combo_busy = 0.0
							cl._giant_swipe()
							await _w(0.8)
							row.append("%d%s" % [1e7 - f.hp, "" if f.hp < 1e7 else "(%s%s d=%.0f y=%.0f)" % [f.state, " blok" if f.guarding or f.guard_hits > 0 else "", f.global_position.distance_to(pl.global_position), f.global_position.y - pl.global_position.y]])
							f.queue_free()
						print("GH   uzak=%.0f aci=%.0f  %s" % [dist, ang, " ".join(row)])
				cl.ride_id = ""
				cl.deactivate()
				await _w(0.6)
	if OS.get_environment("ONLY") in ["", "summon"]:
		for cn in Contracts.DEFS:
			var tiers: Dictionary = Contracts.DEFS[cn].get("tiers", {})
			for ti in tiers:
				if not tiers[ti].get("mount", false): continue
				pl.global_position = org
				var s := Summon.new()
				s.contract = cn
				s.tier = ti
				s.def = tiers[ti]
				s.owner_f = pl
				s.team = pl.team
				s.scale_m = float(tiers[ti].get("scale", 1.0))
				main.actors.add_child(s)
				s.global_position = org
				s.mounted = true
				pl.set_meta("riding", s)
				await _w(0.6)
				var row := []
				for dist in [2.0, s.height * 0.6, s.height * 1.1]:
					for ang in [0.0, 80.0]:
						s.global_position = org
						s.facing = 0.0
						pl.yaw = ang
						var f = _foe(org + Vector3(0, 0, -(s.radius + dist)).rotated(Vector3.UP, deg_to_rad(ang)))
						await _w(0.1)
						s.cd = 0.0
						s.special_cd = 99.0
						var ev = InputEventAction.new()
						ev.action = "attack"
						ev.pressed = true
						s._unhandled_input(ev)
						await _w(2.4)
						row.append("%.0fm/%.0f=%d(dy%.0f)" % [dist, ang, 1e7 - f.hp, f.global_position.y - s.global_position.y])
						f.queue_free()
				print("GH cagri %s/%d %s h=%.1f r=%.1f  %s" % [cn, ti, s.def.get("model", ""), s.height, s.radius, " ".join(row)])
				pl.remove_meta("riding")
				s.queue_free()
				await _w(0.2)
	if OS.get_environment("ONLY") in ["", "summon", "small"]:
		for cn in (OS.get_environment("CN").split(",") if OS.get_environment("CN") != "" else Contracts.DEFS.keys()):
			var tiers2: Dictionary = Contracts.DEFS[cn].get("tiers", {})
			for ti in tiers2:
				for cmd in ["saldir", "takip"]:
					if cmd == "takip" and ti != 0: continue
					pl.global_position = org
					pl.set_meta("summon_cmd", cmd)
					var s2 := Summon.new()
					s2.contract = cn; s2.tier = ti; s2.def = tiers2[ti]; s2.owner_f = pl; s2.team = pl.team
					main.actors.add_child(s2)
					pl.global_position = org + Vector3(0, 0, s2.radius + 8.0)
					s2.global_position = org
					s2.life = 99.0
					var f2 = _foe(org + Vector3(0, 0, -(s2.radius + 18.0)))
					var melee := 0; var sk := 0; var sk_hit := 0; var lc = s2.cd; var ls = s2.special_cd; var hp_s = f2.hp; var pend := -1.0
					if cmd == "takip":
						await _w(1.0)
						Summon.order_special(pl)
					for q in 100:
						await _w(0.1)
						if not is_instance_valid(s2) or s2.dead: break
						pl.chakra = 1e6
						if OS.get_environment("DBGM") != "" and q % 12 == 5:
							var cl2 := []
							for ci in s2.get_slide_collision_count():
								var co = s2.get_slide_collision(ci)
								cl2.append("%s n=%s" % [co.get_collider(), co.get_normal().snappedf(0.1)])
							print("GK   hiz=%s gercek=%s tgt=%s d=%.1f y=%.1f carpisma=%s" % [s2.velocity.snappedf(0.1), s2.get_real_velocity().snappedf(0.1), s2.tgt == f2, s2.global_position.distance_to(f2.global_position), s2.global_position.y - Game.ground_height(s2.global_position.x, s2.global_position.z), cl2])
						if s2.cd > lc + 0.5: melee += 1
						if s2.special_cd > ls + 0.5:
							sk += 1; hp_s = f2.hp; pend = 2.2
						lc = s2.cd; ls = s2.special_cd
						if pend > 0.0:
							pend -= 0.1
							if f2.hp < hp_s or f2.statuses.size() > 0:
								sk_hit += 1; pend = -1.0
					var dd: float = s2.global_position.distance_to(f2.global_position) if is_instance_valid(s2) else -1.0
					print("GK %s/%d %s rol=%s komut=%s vurus=%d teknik=%d tuttu=%d hasar=%d son_uzaklik=%.1f" % [cn, ti, tiers2[ti].get("model", ""), tiers2[ti].get("role", ""), cmd, melee, sk, sk_hit, 1e7 - f2.hp, dd])
					f2.queue_free()
					if is_instance_valid(s2): s2.queue_free()
					for x in get_tree().get_nodes_in_group("summons"): x.queue_free()
					await _w(0.3)
		pl.set_meta("summon_cmd", "saldir")
	print("GH oyuncu yerinde mi: %.0f m" % pl.global_position.distance_to(org))
	print("GH BITTI")
	get_tree().quit()
