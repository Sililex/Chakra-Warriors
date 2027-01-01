extends Node
## Eskort rotası dağın / kayanın içinden geçmesin (Discord 2026-12-30, Kos: Iwa'da eskort hep dağın içine girip orada kalıyor).
## VIDS: köyler, N: köy başına görev, WALK: baştan sona yürütülen görev sayısı. Çıktı "ER ..." satırları.
var main: Node


## Nokta kaya kabuğunun içinde mi: üstü kapalı ve yanların çoğu yakında duvar (kemer / köprü altı sayılmaz)
func _in_rock(p: Vector3) -> bool:
	var sp = main.world.get_world_3d().direct_space_state
	var o := Vector3(p.x, Game.ground_height(p.x, p.z) + 0.8, p.z)
	if sp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + Vector3.UP * 900.0, 1)).is_empty():
		return false
	var n := 0
	for i in 8:
		var d := Vector3(cos(TAU * i / 8.0), 0, sin(TAU * i / 8.0))
		if not sp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + d * 260.0, 1)).is_empty():
			n += 1
	return n >= 7


## [duvardan geçen parça, kayanın içindeki nokta, aşılamaz dik parça, uzunluk]
func _measure(path: Array) -> Array:
	var sp = main.world.get_world_3d().direct_space_state
	var walls := 0
	var inside := 0
	var steep := 0
	var ln := 0.0
	for i in path.size():
		if _in_rock(path[i]):
			inside += 1
		if i == 0:
			continue
		var a: Vector3 = path[i - 1]
		var b: Vector3 = path[i]
		ln += a.distance_to(b)
		var n := maxi(1, ceili(Vector2(b.x - a.x, b.z - a.z).length() / 2.0))
		var pv := Vector3(a.x, Game.ground_height(a.x, a.z), a.z)
		var w := false
		var st := false
		for k in range(1, n + 1):
			var q := a.lerp(b, float(k) / n)
			q.y = Game.ground_height(q.x, q.z)
			var hh: Dictionary = sp.intersect_ray(PhysicsRayQueryParameters3D.create(pv + Vector3.UP, q + Vector3.UP, 1))
			if not hh.is_empty():
				if not w:
					var top := 0.0
					for hy in 60:   # engelin yüksekliği
						if sp.intersect_ray(PhysicsRayQueryParameters3D.create(pv + Vector3.UP * (1.0 + hy), q + Vector3.UP * (1.0 + hy), 1)).is_empty():
							break
						top = 1.0 + hy
					print("ER .. engel parca=%d yol=%s sekil=%d yukseklik=%.0f kapali=%s" % [i, str(hh["collider"].get_path()).right(70), hh["shape"], top, Missions.WalkRoute.blocked(a, b)])
				w = true
			if q.y - pv.y > maxf(0.45, Vector2(q.x - pv.x, q.z - pv.z).length() * 1.4):
				st = true
			pv = q
		walls += int(w)
		steep += int(st)
	return [walls, inside, steep, ln]


func _begin(vid: String, k: int) -> QuestNPC:
	seed(1000 + k)
	var q: Dictionary = Missions._q_escort(vid, "C")
	q["rank"] = "C"; q["village"] = vid; q["type"] = "quest"; q["giver"] = "Görev Masası"
	q["steps"][1]["ambush"] = []
	main.player.respawn(Missions._w(q["steps"][0]["at"]) + Vector3(2, 1, 0))
	await get_tree().create_timer(1.5).timeout
	Missions.accept(q)
	await get_tree().create_timer(0.3).timeout
	for i in 4:
		if Missions._cur().get("kind") == "escort":
			break
		Missions._next_step()
		await get_tree().create_timer(0.2).timeout
	return Missions.npcs.get("eskort")


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "iwa", "element": "doton", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await get_tree().create_timer(3.0).timeout
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
		await get_tree().create_timer(2.0).timeout
	# seçenekler: ../_tmp/er_opts.txt ("VIDS=iwa N=6 K0=0 WALK=0"), yoksa ortam değişkeni; test sunucusu açıkken değiştirilebilsin
	var opts := {}
	for w in FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../_tmp/er_opts.txt")).split(" ", false):
		opts[w.get_slice("=", 0).strip_edges()] = w.get_slice("=", 1).strip_edges()
	var ev := func(k: String, d: String) -> String: return opts.get(k, OS.get_environment(k) if OS.get_environment(k) != "" else d)
	for vid in String(ev.call("VIDS", "iwa")).split(","):
		var v: Dictionary = Game.village(vid)
		var g := Game.from_map(Vector2(float(v["x"]), float(v["y"]) + float(v["r"]) * 0.5))
		main.player.respawn(Vector3(g.x, Game.ground_height(g.x, g.z) + 1.0, g.z))
		await get_tree().create_timer(12.0).timeout
		var tot := [0, 0, 0, 0]
		for k in range(int(ev.call("K0", "0")), int(ev.call("K0", "0")) + int(ev.call("N", "10"))):
			var t0 := Time.get_ticks_usec()
			var npc = await _begin(vid, k)
			if npc == null or not is_instance_valid(npc):
				print("ER %s %d npc yok" % [vid, k])
				continue
			var wf := 0
			for w in 3000:   # rota kare kare aranıyorsa bitmesini bekle
				if not Missions.st.has("rt"):
					break
				wf += 1
				await get_tree().process_frame
			var r := _measure(npc.path)
			var si := _in_rock(npc.global_position)
			var c := Vector2(float(v["x"]), float(v["y"]))
			tot[0] += int(r[0] > 0); tot[1] += int(r[1] > 0); tot[2] += int(r[2] > 0); tot[3] += int(si)
			print("ER %s %d basta_iceride=%s duvar=%d icinde=%d dik=%d nokta=%d uzunluk=%.0f basla=%.0f bitis=%.0f arama_kare=%d hedefe=%.0f" % [vid, k, si, r[0], r[1], r[2], npc.path.size(), r[3], Game.to_map(npc.global_position).distance_to(c), Game.to_map(npc.path[-1]).distance_to(c), wf, npc.path[-1].distance_to(Missions._w(Missions._cur()["to"]))])
			if int(ev.call("WALK", "0")) > 0:
				await _walk(vid, k, npc)
			Missions.abandon()
		print("ER TOPLAM %s duvardan=%d icinde=%d dik=%d basta_iceride=%d" % ([vid] + tot))
	print("ER BITTI")
	get_tree().quit()


var fast := false
var walker: Node3D
var far := 0.0
func _process(_d: float) -> void:
	if fast:
		Engine.time_scale = 6.0   # oyun her an 1'e çekiyor
		Engine.physics_ticks_per_second = 360   # adım oyundakiyle aynı (1/60 sn) kalsın: büyük adımda dik arazi sınırı kişiyi durduruyordu
		if is_instance_valid(walker):   # oyuncu yanında yürür (zeminin üstünde: altına konunca düşüp uzaklaşıyor, kişi bekliyordu)
			far = maxf(far, main.player.global_position.distance_to(walker.global_position))
			var pp := walker.global_position + Vector3(0.5, 0, 1.5)
			main.player.global_position = Vector3(pp.x, Game.ground_height(pp.x, pp.z) + 0.1, pp.z)
			main.player.velocity = Vector3.ZERO


func _walk(vid: String, k: int, npc: QuestNPC) -> void:
	walker = npc
	far = 0.0
	fast = true
	Engine.max_physics_steps_per_frame = 32
	npc.speed = 6.0
	var step0 = Missions.active().get("step", -1)
	var inside := 0
	var last: Vector3 = npc.global_position
	var still := 0.0
	var worst := 0.0
	var t := 0.0
	var jump := 0
	while t < 260.0:
		await get_tree().create_timer(0.5).timeout
		t += 0.5
		if not is_instance_valid(npc) or npc.dead:
			print("ER YURU %s %d kisi oldu" % [vid, k])
			break
		main.player.hp = main.player.max_hp
		npc.hp = npc.max_hp
		var m := npc.global_position.distance_to(last)
		if m > 7.0:
			jump += 1
			print("ER .. sicrama t=%.1f %.0f m i=%d %s -> %s" % [t, m, npc.path_i, last, npc.global_position])
		if m < 0.5 and fmod(t, 3.0) < 0.1:
			print("ER .. duruyor dt=%.4f t=%.1f i=%d arama=%s takili=%d poz=%s hedef=%s hiz=%s" % [get_physics_process_delta_time(), t, npc.path_i, Missions.st.has("rt"), npc.stuck_n, npc.global_position, npc.path[mini(npc.path_i, npc.path.size() - 1)], npc.velocity])
		still = still + 0.5 if m < 0.5 else 0.0
		worst = maxf(worst, still)
		last = npc.global_position
		if _in_rock(npc.global_position):
			inside += 1
			print("ER .. iceride t=%.1f i=%d poz=%s dag=%s" % [t, npc.path_i, npc.global_position, Missions._in_mountain(npc.global_position, Game.ground_height(npc.global_position.x, npc.global_position.z), main.world.get_world_3d().direct_space_state)])
		if fmod(t, 10.0) < 0.1:
			print("ER .. t=%.0f sn=%.1f i=%d/%d kaldi=%.0f bekle=%.2f mod=%s arama=%s dpl=%.1f durum=%s duvarda=%s" % [t, Time.get_ticks_msec() / 1000.0, npc.path_i, npc.path.size(), npc.global_position.distance_to(npc.path[mini(npc.path_i, npc.path.size() - 1)]), npc.wait, npc.mode, Missions.st.has("rt"), npc.global_position.distance_to(main.player.global_position), npc.state, _in_rock(npc.global_position)])
		if Missions.active().is_empty() or int(Missions.active().get("step", -1)) != step0:
			break
	print("ER YURU %s %d bitti=%s sure=%.0f iceride=%d en_uzun_durma=%.1f sicrama=%d oyuncu_uzak=%.0f i=%d/%d" % [vid, k, Missions.active().is_empty() or int(Missions.active().get("step", -1)) != step0, t, inside, worst, jump, far, npc.path_i if is_instance_valid(npc) else -1, npc.path.size() if is_instance_valid(npc) else -1])
	fast = false
	Engine.time_scale = 1.0
	Engine.physics_ticks_per_second = 60
