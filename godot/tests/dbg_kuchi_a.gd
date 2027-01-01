extends Node
## Kuchiyose jutsuları (2. parti): gerçek atış (begin_cast) ile ölçüm + görüntü. Önce bağlama satırları girilmiş olmalı.
## KUCHI="jid:genişlik:uzaklık:t,t,t[:sözleşme]" (; ile çoklu; t = salınımdan sonra saniye)
## NPC=1 düşman atar | HEDEFSIZ=1 hedef yok | DEV=1 hedef 17 m'lik çağrı | YOKUS=1 eğimli yerde
## Her jutsu iki kez atılır: 1) gerçek hızda ölçüm (en uzun kare, hasar, artık düğüm, gizli kalan), 2) ağır çekimde görüntü (_tmp/kuchi/test)
const OUT := "D:/cw_hotfix/_tmp/kuchi/test/"
var main: Node
var saat := 0.0
var en_uzun := 0.0
var _son := 0


func _process(dt: float) -> void:
	saat += dt
	_say()
	var n := Time.get_ticks_usec()
	if _son > 0:
		en_uzun = maxf(en_uzun, (n - _son) / 1000.0)
	_son = n


func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout


func _var(ad: String) -> bool:
	return OS.get_environment(ad) != ""


func _foe(at: Vector3) -> Enemy:
	var e := Enemy.new()
	e.setup(Enemy.archetype("rogue", 1))
	main.actors.add_child(e)
	at.y = Game.ground_height(at.x, at.z)
	e.global_position = at
	e.home = at
	e.max_hp = 1e6
	e.hp = 1e6
	e.state = "idle"
	e.set_physics_process(false)
	e.set_process(false)
	var ei := e.get_instance_id()
	get_tree().process_frame.connect(func():
		var g = instance_from_id(ei)
		if g != null:
			g.sub_inv = 0.0
			g.guarding = false
			if g.state == "guard":
				g.state = "idle")
	return e


func _dev(at: Vector3, sahip: Node3D) -> Summon:
	var s := Summon.new()
	s.contract = "kurbağa"
	s.tier = 2
	s.def = Contracts.DEFS["kurbağa"]["tiers"][2].duplicate(true)
	s.owner_f = sahip
	s.team = sahip.team
	get_tree().current_scene.add_child(s)
	at.y = Game.ground_height(at.x, at.z)
	s.global_position = at
	s.max_hp = 1e6
	s.hp = 1e6
	s.set_physics_process(false)
	return s


func _yokus(b: Vector3) -> Vector3:
	var iyi := b
	var fark := 99.0
	for i in 900:
		var p := b + Vector3(randf_range(-260, 260), 0, randf_range(-260, 260))
		var h := Game.ground_height(p.x, p.z)
		var e := (Game.ground_height(p.x, p.z - 10.0) - h) / 10.0   # atış yönü (-Z) boyunca ~20 derece
		var y := absf(Game.ground_height(p.x + 5.0, p.z) - h) / 5.0
		if h > 1.0 and absf(e - 0.36) + y * 0.5 < fark:
			fark = absf(e - 0.36) + y * 0.5
			iyi = Vector3(p.x, h + 0.3, p.z)
	print("KUCHI yokus egim farki=", fark)
	return iyi


func _at(pl: Player, e: Node3D, jid: String) -> Array:   # [atan, salınım süresi]
	if _var("NPC"):
		e.process_mode = Node.PROCESS_MODE_INHERIT
		e.facing = pl.facing + PI
		e.rotation.y = e.facing
		LazyFx.g("KuchiFX").warm(jid, e)
		var ca = CastAnim.play(e, jid, 1.2)
		get_tree().create_timer(ca.release_t).timeout.connect(func(): Jutsu.execute(e, jid, null if _var("HEDEFSIZ") else pl))
		return [e, ca.release_t]
	pl.combat.begin_cast(jid)
	if pl.combat.action != "cast":
		print("KUCHI RED ", jid, " ustalik=", LazyFx.g("Mastery").cast_check(Game.profile, Data.jutsu[jid]), " kanon=", LazyFx.g("CanonRules").block(pl, jid), " klan=", LazyFx.g("ClanMech").cast_block(jid, Data.jutsu[jid]))
	await get_tree().process_frame
	var c2 = pl.get_node_or_null("CastAnim")
	return [pl, c2.release_t if c2 else 0.0]


## Tekniğin oyuncuda aradığı şartlar: klan, yelpaze, yanındaki ninken (klan şartı yalnız bu test kaydında karşılanır)
func _sart(pl: Player, jid: String) -> void:
	var pr: Dictionary = Game.profile
	var kl := String(Data.jutsu.get(jid, {}).get("clan", ""))
	pr["clan"] = kl if kl != "" else "none"
	if jid == "kuchiyose_kirikiri_mai" and not CanonRules.weapon_ids(pl).has("temari_ogi"):
		if not (pr.get("gear", []) as Array).any(func(g): return String(g.get("id", "")) == "temari_ogi"):
			Gear.grant(pr, "temari_ogi")
		for i in pr["gear"].size():
			if String(pr["gear"][i].get("id", "")) == "temari_ogi":
				pr["equip"]["sag"] = pr["gear"][i]["uid"]
		print("KUCHI yelpaze elde=", CanonRules.weapon_ids(pl).has("temari_ogi"))
	if jid == "inuzuka_sototoro" and not _var("NPC"):
		Jutsu.execute(pl, "ninken", null)


## Hasar ölçümü: can her karede okunur, yalnız düşüşler toplanır (oyun azami canı yeniden kısınca düşüş sayılmaz)
var _kur := 0
var _can := 0.0
var _azami := 0.0
var _hasar := 0.0


func _say() -> void:
	var k = instance_from_id(_kur) if _kur != 0 else null
	if k == null:
		return
	if is_equal_approx(_azami, k.max_hp) and k.hp < _can:
		_hasar += _can - k.hp
	_can = k.hp
	_azami = k.max_hp


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.25, 0.18, 0.12), "top": Color(0.15, 0.2, 0.33), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await _w(6.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if Interiors.inst.inside != "" and not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	main.world.env.time_of_day = 0.45
	var pl: Player = main.player
	var pr: Dictionary = Game.profile
	pr["level"] = 90
	pr["rank"] = 4
	if not pr.has("mastery"):
		pr["mastery"] = {}
	for jj in Data.jutsu.values():
		if jj is Dictionary:
			pr["mastery"][LazyFx.g("Mastery").branch_of(jj)] = 100.0
	pr["mastery"]["ninjutsu"] = 100.0
	Contracts.ensure()
	for id in ["kurbağa", "yılan", "köpek", "gelincik", "maymun", "semender", "sümüklüböcek"]:
		if Contracts.DEFS.has(id):
			pr["contracts"][id] = {"mastery": 100.0, "tier_pref": -1}
	var v: Dictionary = Game.village("suna")
	var base: Vector3 = Missions.open_ground(Game.from_map(Vector2(float(v["x"]) + float(v["r"]) * 1.6, float(v["y"]))), 60.0) + Vector3.UP * 0.3
	if _var("YOKUS"):
		base = _yokus(base)
	pl.respawn(base)
	await _w(4.0)
	Hud.visible = false
	var cam := Camera3D.new()
	cam.fov = 50.0
	cam.far = 3000.0
	get_tree().current_scene.add_child(cam)
	var ek := ("n" if _var("NPC") else "") + ("h" if _var("HEDEFSIZ") else "") + ("d" if _var("DEV") else "") + ("y" if _var("YOKUS") else "")
	for it in OS.get_environment("KUCHI").split(";"):
		var p := it.split(":")
		var jid := p[0]
		var u := float(p[1])
		var dist := float(p[2])
		if not jid in pr["learned"]:
			pr["learned"].append(jid)
		if p.size() > 4:
			pr["summon"] = p[4]
		for tur in 2:
			pl.respawn(base)
			pl.velocity = Vector3.ZERO
			pl.max_hp = 1e9
			pl.hp = 1e9
			pl.max_chakra = 1e9
			pl.chakra = 1e9
			pl.facing = 0.0
			var f: Vector3 = pl.face_dir()
			var e: Node3D = _foe(base + f * (dist if not _var("DEV") or _var("NPC") else 45.0))
			var hedef: Node3D = e
			if _var("DEV") and not _var("NPC"):
				hedef = _dev(base + f * dist, e)
			if _var("HEDEFSIZ") and not _var("NPC"):
				e.global_position = base - f * 70.0
			pl.set("lock_target", null if _var("HEDEFSIZ") else hedef)
			pl.combat.lock_target = null if _var("HEDEFSIZ") else hedef
			pl.combat.cooldowns.clear()
			_sart(pl, jid)
			await _w(1.2)
			var kurban: Node3D = pl if _var("NPC") else hedef
			_kur = kurban.get_instance_id()
			_can = kurban.hp
			_azami = kurban.max_hp
			_hasar = 0.0
			var dug0 := get_tree().current_scene.get_child_count()
			en_uzun = 0.0
			var r: Array = await _at(pl, e, jid)
			var who: Node3D = r[0]
			if tur == 0:
				for q in 18:                                # 9 sn
					await _w(0.5)
					if q == 5 and is_instance_valid(kurban):
						print("KUCHI ", jid, " 3.sn kurban=", kurban.global_position.snapped(Vector3.ONE * 0.1), " uzaklik=", snappedf(kurban.global_position.distance_to(who.global_position), 0.1), " gorunur=", kurban.model.visible if kurban.get("model") != null else "-")
					if jid == "zofuku_kuchiyose_no_jutsu" and q in [6, 8, 10]:   # çağrı vurulunca büyüyüp bölünmeli
						var ss := get_tree().get_nodes_in_group("summons").filter(func(x): return x.owner_f == who)
						if not ss.is_empty():
							ss[0].take_hit({"dmg": ss[0].max_hp * 0.24, "kind": "light"})
							print("KUCHI zofuku sayi=", ss.size(), " boy=", snappedf(ss[0].height, 0.01))
				var gor = kurban.model.visible if is_instance_valid(kurban) and kurban.get("model") != null else "-"
				print("KUCHI ", jid, ek, " hasar=", snappedf(_hasar, 0.1), " en uzun kare=", snappedf(en_uzun, 0.1), " ms artik dugum=", get_tree().current_scene.get_child_count() - dug0 - get_tree().get_nodes_in_group("summons").size(), " kurban gorunur=", gor)
			else:
				Engine.time_scale = 0.12
				var T0 := saat
				var k := 0
				for ts in p[3].split(","):
					while saat - T0 < float(r[1]) + float(ts):
						await get_tree().process_frame
					if not is_instance_valid(who):
						break
					var wf: Vector3 = who.face_dir()
					var s: Vector3 = wf.cross(Vector3.UP)
					for g in 2:
						var h: Vector3 = who.global_position + wf * 0.3 + Vector3.UP * 0.75
						var orta: Vector3 = who.global_position + wf * dist * 0.7 + Vector3.UP * u * 0.15
						cam.global_position = (h + (s * 0.9 + wf * 0.9).normalized() * 3.2 + Vector3.UP * 0.5) if g == 0 else orta + (s * 1.0 - wf * 0.5).normalized() * u * 1.2 + Vector3.UP * u * 0.35
						cam.global_position.y = maxf(cam.global_position.y, Game.ground_height(cam.global_position.x, cam.global_position.z) + 0.6)
						cam.look_at(h if g == 0 else orta)
						cam.current = true
						await RenderingServer.frame_post_draw
						get_viewport().get_texture().get_image().save_jpg(OUT + "%s%s_%s%d.jpg" % [jid, ek, "ab"[g], k], 0.88)
					k += 1
				Engine.time_scale = 1.0
				await _w(7.0)
			for x in get_tree().get_nodes_in_group("summons"):
				x.dismiss()
			if is_instance_valid(e):
				e.queue_free()
			await _w(0.8)
	print("KUCHI BITTI")
	Game.delete_slot(95)
	get_tree().quit()
