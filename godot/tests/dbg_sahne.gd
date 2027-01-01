extends Node
## Önemli sahneler denetimi (2026-12-23 kullanıcı: "karakterler ters vs"). SAHNE=genin,chunin,jonin,kage,rogue,pardon,olum
## Her sahne oynatılır; saniyede bir kare (_tmp/sahne/<sahne>_NN.jpg) ve kişi başına ölçüm: gövdenin kemiklerden bakış yönü,
## istenen yönle farkı, oyuncuya göre açı, ayağın zemine uzaklığı. Farkı 60 dereceyi aşan "TERS", zeminden 25 cm ayrılan "HAVADA / GÖMÜLÜ".
var main: Node
var ozet := {}


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _bas(n: Node3D, b: String):
	var sk: Skeleton3D = null
	for s in n.model.find_children("*", "Skeleton3D", true, false):
		if (s as Skeleton3D).find_bone(b) >= 0:
			sk = s
			break
	if sk == null:
		return null
	return sk.global_transform * sk.get_bone_global_pose(sk.find_bone(b)).origin


func _yon(n: Node3D):
	var l = _bas(n, "LeftUpperArm")
	var r = _bas(n, "RightUpperArm")
	if l == null or r == null:
		return null
	var f: Vector3 = Vector3.UP.cross((r as Vector3) - (l as Vector3))
	f.y = 0.0
	return f.normalized() if f.length() > 0.01 else null


func _olc(ad: String, no: int, kisi: Array) -> void:
	var pl = main.player
	for n in kisi:
		if not is_instance_valid(n) or n.get("model") == null or not is_instance_valid(n.model) or not n.is_visible_in_tree():
			continue
		var y = _yon(n)
		if y == null:
			continue
		var f := float(n.get("facing")) if n.get("facing") != null else 0.0
		var is_ := Vector3(-sin(f), 0, -cos(f))
		var fark := rad_to_deg((y as Vector3).angle_to(is_))
		var to: Vector3 = pl.global_position - n.global_position
		to.y = 0.0
		var oy := rad_to_deg((y as Vector3).angle_to(to.normalized())) if n != pl and to.length() > 0.3 else 0.0
		var la = _bas(n, "LeftFoot")
		var ra = _bas(n, "RightFoot")
		var ayak: float = minf(la.y, ra.y) if la != null and ra != null else n.global_position.y
		var sp: PhysicsDirectSpaceState3D = pl.get_world_3d().direct_space_state
		var q := PhysicsRayQueryParameters3D.create(n.global_position + Vector3.UP * 1.0, n.global_position - Vector3.UP * 3.0, 1)
		var c := sp.intersect_ray(q)
		var ze: float = c["position"].y if not c.is_empty() else Game.ground_height(n.global_position.x, n.global_position.z)
		var isim: String = "OYUNCU" if n == pl else String(n.get("display_name") if n.get("display_name") != null else n.name)
		if isim == "":
			isim = String(n.name)
		var dert := ""
		if fark > 60.0:
			dert += " TERS"
		if ayak - ze > 0.4 or ayak - ze < -0.15:
			dert += " HAVADA" if ayak > ze else " GÖMÜLÜ"
		if dert != "" or no in [3, 7]:
			print("SH %s %02d %-22s istenen yönle fark %.0f, oyuncuya %.0f derece, ayak-zemin %.2f%s" % [ad, no, isim.left(22), fark, oy, ayak - ze, dert])
		if dert != "":
			var k := ad + " " + isim.left(22) + dert
			ozet[k] = int(ozet.get(k, 0)) + 1


func _cek(ad: String, bitti: Callable, kisi: Callable, sinir := 60.0) -> void:
	var t0 := Time.get_ticks_msec()
	var no := 0
	while not bitti.call() and Time.get_ticks_msec() - t0 < int(sinir * 1000.0):
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.resize(960, 540, Image.INTERPOLATE_BILINEAR)
		im.save_jpg("D:/Naruto 3D Game/_tmp/sahne/%s_%02d.jpg" % [ad, no], 0.85)
		_olc(ad, no, kisi.call())
		no += 1
		await _w(1.0)
	print("SH %s bitti: %d kare, %.0f sn%s" % [ad, no, (Time.get_ticks_msec() - t0) / 1000.0, "" if bitti.call() else "  TAKILDI"])


## Oyuncunun yakınındaki herkes (kalabalık dahil)
func _yakin(m := 14.0) -> Array:
	var o: Array = [main.player]
	for n in get_tree().root.find_children("*", "CharacterBody3D", true, false):
		if n != main.player and (n is Villager or n is Enemy) and n.global_position.distance_to(main.player.global_position) < m:
			o.append(n)
	return o


## Törenler dışındaki sahneler: kurulum + bitiş şartı döner (boş = kurulamadı)
func _kur(ad: String) -> Callable:
	var pl: Player = main.player
	var pr: Dictionary = Game.profile
	match ad:
		"dugun":
			var id = Friends._make_friend("Hana", "", ClanWorld.clan_look("", "genin", Progress.home(), true, "adult"), 90, "Sevgilin")
			var f: Dictionary = Friends.all()[id]
			f["romance"] = "sevgili"
			f["love"] = 95
			f["family"] = [{"rel": "Babası", "name": "Daichi", "alive": true}, {"rel": "Annesi", "name": "Yuki", "alive": true}]
			Wedding.plan(id)
			Hud.close_dialog()
			var s = Wedding.site()
			pl.respawn(s + (pl.global_position - s).normalized() * 40.0 + Vector3.UP)
			await _w(3.0)
			var w = Wedding.cur
			if w == null:
				return Callable()
			pl.global_position = w.P(0, 14.0, 0.3)
			return func(): return not is_instance_valid(w) or w.done
		"ders", "bento", "sarilma":
			Kin.ensure()
			var rel := "baba" if ad == "ders" else "anne"
			var kid: String = String(Kin.id_of(rel))
			# evin kapı eşiğinde başlıyordu: karşıdaki kişi duvarın içinde doğuyor, kamera kapıya bakıyordu
			var acik: Vector3 = Missions.open_ground(pl.global_position - pl.face_dir() * 16.0, 14.0)
			pl.global_position = acik + Vector3.UP * 0.4
			await _w(1.0)
			var v = Friends.inst()._spawn_npc(kid, pl.global_position + pl.face_dir() * 3.0, false)
			await _w(1.0)
			KinScene.start({"ders": "lesson", "bento": "bento", "sarilma": "hug"}[ad], kid, v)
			var ks = KinScene.cur
			return func(): return not is_instance_valid(ks)
		"miras":
			pr["rank"] = 3
			Kin.ensure()
			pr["children"] = [{"name": "Test Ren", "gender": "m", "clans": [], "born": Time.get_unix_time_from_system() - 12.0 * Aging.YEAR - 600.0}]
			for k in pr["children"]:
				KidLife.ensure(k)
			Friends.inst().graduation()
			Hud.close_dialog()
			var cid := ""
			for i in Friends.all():
				if Friends.all()[i].get("child", false):
					cid = i
			if cid == "":
				return Callable()
			# önü açık yön: kapıya dönük doğan oyuncunun önüne konan çocuk evin içinde kalıyordu (testin kendi hatası)
			var yon: Vector3 = pl.face_dir()
			var acik := -1.0
			for i in 16:
				var y2 := Vector3(sin(TAU * i / 16.0), 0, cos(TAU * i / 16.0))
				var rq := PhysicsRayQueryParameters3D.create(pl.global_position + Vector3.UP, pl.global_position + Vector3.UP + y2 * 12.0, 1)
				rq.exclude = [pl.get_rid()]
				var ro: Dictionary = pl.get_world_3d().direct_space_state.intersect_ray(rq)
				var u: float = 12.0 if ro.is_empty() else pl.global_position.distance_to(ro["position"])
				if u > acik:
					acik = u
					yon = y2
			var c = Friends.inst()._spawn_npc(cid, pl.global_position + yon * 2.6, false)
			await _w(1.0)
			Legacy.start(cid, c)
			var lg = Legacy.cur
			return func(): return not is_instance_valid(lg)
		"cenaze":
			var fid: String = Friends.add_person("Test Ren", {"gender": "m"}, 1, "ninja", Progress.home(), Vector3.ZERO)
			Friends.all()[fid]["status"] = "öldü"
			Friends.all()[fid]["bond"] = 60
			pl.respawn(Graveyard.pos_of(Progress.home()) + Vector3(0, 1.0, 9.0))
			await _w(5.0)
			Friends.inst()._start_funeral(fid)
			var t0 := Time.get_ticks_msec()
			return func(): return Time.get_ticks_msec() - t0 > 24000
	return Callable()


func _ready() -> void:
	await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/sahne")
	var vid := OS.get_environment("KOY") if OS.get_environment("KOY") != "" else "konoha"
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "none", "village": vid, "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.33), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await _w(4.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	Cheats.weather = "clear"
	await _w(3.0)
	if Interiors.inst.inside != "":
		Interiors.inst.abort()
		await _w(0.5)
	var pl: Player = main.player
	var yer: Vector3 = pl.global_position
	var rutbe := {"genin": 1, "chunin": 2, "jonin": 3, "kage": 6}
	for ad in OS.get_environment("SAHNE").split(",", false):
		pl.respawn(yer + Vector3.UP * 0.3)
		pl.hp = pl.max_hp
		await _w(1.5)
		Hud.close_dialog()
		if ad == "olum":
			DeathScene.start(func(): pl.hp = pl.max_hp, Callable())
			await _w(0.1)
			await _cek(ad, func(): return not is_instance_valid(DeathScene.cur), func(): return [pl], 30.0)
			continue
		if ad in ["dugun", "ders", "bento", "sarilma", "miras", "cenaze"]:
			var son: Callable = await _kur(ad)
			if son.is_valid():
				await _cek(ad, son, _yakin, 110.0)
			else:
				print("SH %s KURULAMADI" % ad)
			continue
		var g := func():
			if rutbe.has(ad):
				Game.profile["rank"] = rutbe[ad]
		Ceremony.start(ad, {"vid": vid, "grant": g})
		await _w(0.1)
		if not is_instance_valid(Ceremony.cur):
			print("SH %s BAŞLAMADI" % ad)
			continue
		await _cek(ad, func(): return not is_instance_valid(Ceremony.cur), func():
			var o: Array = [pl]
			if is_instance_valid(Ceremony.cur):
				o.append_array(Ceremony.cur.people)
				for b in Ceremony.cur.borrowed:
					o.append(b[0])
			return o)
		await _w(1.0)
	print("SH ÖZET ", ozet if not ozet.is_empty() else "ters / havada kimse yok")
	print("SAHNE bitti")
	get_tree().quit()
