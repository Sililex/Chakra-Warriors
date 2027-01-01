extends Node
## Çağrının İLK gelişi: her tür için model kurma süresi ve gelişten sonraki 2 sn'nin en uzun karesi (1. ve 2. çağrı)
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.9, 0.45, 0.12), "pants": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "village": "konoha", "age": "adult"}
	main._start_new_game()
	var pl = main.player
	for q0 in 60:
		if main.loading == null and Interiors.inst.inside != "" and not Interiors.inst.busy:
			break
		await _w(0.25)
	await _w(1.0)
	if Interiors.inst.inside != "":
		Interiors.inst.abort()
	await _w(3.0)
	Hud.close_dialog()
	if OS.get_environment("WARM") != "":   # sözleşmeler imzalı: oyunun kendi ön hazırlığı çalışsın
		for cn in Contracts.DEFS:
			Contracts.sign(cn)
		Hud.close_dialog()
		await _w(float(OS.get_environment("WARM")))
	if OS.get_environment("REAL") != "":   # gerçek çağırma tekniği, her sözleşme ilk kez: kare kare
		pl.max_chakra = 1e6
		var prev := []
		Contracts.ensure()
		for cn0 in OS.get_environment("REAL").split(","):   # sözleşmeleri olan kayıt: girişteki hazırlık çalışmış olur
			Game.profile["contracts"][cn0] = {"mastery": 0.0}
		Contracts.prewarm()
		await _w(6.0)
		for k in 3:   # önce teknik yokken taban
			await get_tree().process_frame
		if OS.get_environment("SPLIT") != "":   # ilk çağrının parçaları ayrı ayrı
			var par := {"betikler": func():
					for n in ["KinginFX", "ClanMech", "JutsuEngine", "ClanJutsu", "PathJutsu", "MsArts", "Contracts", "HealChannel", "SummonModels", "GiantSteps", "Stats", "Mastery"]:
						var q0 := Time.get_ticks_usec()
						LazyFx.g(n)
						var q1 := (Time.get_ticks_usec() - q0) / 1000.0
						if q1 > 2.0: print("SF    betik %s %.0f ms" % [n, q1]),
				"cagir_dogrudan": func(): Contracts.summon(pl, Data.jutsu.get("kuchiyose", {"id": "kuchiyose"})),
				"yayin": func(): Jutsu.jutsu_cast.emit(pl, "kuchiyose"),
				"not": func(): Combat.note_caster(pl); LazyFx.g("KinginFX").on_cast(pl, "kuchiyose"),
				"grand": func(): LazyFx.g("JutsuEngine").grand(pl, {"id": "kuchiyose"}),
				"sahip": func(): LazyFx.g("MsArts").handles("kuchiyose"); LazyFx.g("PathJutsu").handles_path("kuchiyose"); LazyFx.g("ClanJutsu").handles("kuchiyose"),
				"nisan": func(): Jutsu._aim_ground(pl, null, 3.0, 6.0),
				"ses": func(): Sfx.play("jutsu_cast", null, 1.0, 0.8),
				"ses_tema": func(): Sfx.play_jutsu_theme("kuchiyose", pl.global_position),
				"birakis": func(): VFX.release(pl, pl.global_position + Vector3.UP, Color(1, 0.8, 0.4), 1.0, 2, true),
				"avuc_catlak": func(): Contracts._slam(pl, pl.global_position + pl.face_dir(), Color(1, 0.6, 0.3), 3.0),
				"cember": func(): Contracts._circle(pl, pl.global_position + pl.face_dir(), 3.0, Color(1, 0.6, 0.3)),
				"duman": func(): FX.smoke_puff(pl.global_position + pl.face_dir() * 4.0, 1.5, 40),
				"poof": func(): Sfx.play("poof", pl.global_position)}
			for nm0 in par:
				var r2 := []
				for rep0 in 2:
					var q2 := Time.get_ticks_usec()
					par[nm0].call()
					var ca := (Time.get_ticks_usec() - q2) / 1000.0
					var mx2 := 0.0
					var l2 := Time.get_ticks_usec()
					for z in 12:
						await get_tree().process_frame
						mx2 = maxf(mx2, (Time.get_ticks_usec() - l2) / 1000.0)
						l2 = Time.get_ticks_usec()
					r2.append("cagri=%.0f enuzun_kare=%.0f" % [ca, mx2])
					await _w(0.4)
				print("SF PARCA %s | ilk: %s | ikinci: %s" % [nm0, r2[0], r2[1]])
		for cn in OS.get_environment("REAL").split(","):
			for rep in 2:
				pl.chakra = 1e6
				Game.profile["level"] = 120
				Contracts.ensure()
				Game.profile["contracts"][cn] = {"mastery": 0.0}
				Game.profile["summon"] = cn
				var big := []
				var t1 := Time.get_ticks_usec()
				var last := t1
				Jutsu.execute(pl, "kuchiyose", null)
				var ex := (Time.get_ticks_usec() - t1) / 1000.0
				while last - t1 < 4000000:
					await get_tree().process_frame
					var n := Time.get_ticks_usec()
					if n - last > 45000:
						big.append("%.1fsn:%d" % [(last - t1) / 1e6, (n - last) / 1000])
					last = n
				var nm := ""
				for s in get_tree().get_nodes_in_group("summons"):
					nm = String(s.def.get("model", ""))
					s.queue_free()
				print("SF GERCEK %s %s %d. execute=%.0fms uzun kareler(ms): %s" % [cn, nm, rep + 1, ex, " ".join(big)])
				await _w(0.5)
		print("SF BITTI")
		Game.delete_slot(96); Game.profile = {}
		get_tree().quit()
		return
	for cn in Contracts.DEFS:
		for ti in Contracts.DEFS[cn]["tiers"]:
			var d: Dictionary = Contracts.DEFS[cn]["tiers"][ti]
			var row := []
			for k in 2:
				var t0 := Time.get_ticks_usec()
				var ss := []
				for c in int(d.get("count", 1)):
					var s := Summon.new()
					s.contract = cn; s.tier = ti; s.def = d; s.owner_f = pl; s.team = pl.team
					main.actors.add_child(s)
					s.global_position = pl.global_position + pl.face_dir() * (6.0 + float(d["h"]))
					ss.append(s)
				var b := (Time.get_ticks_usec() - t0) / 1000.0
				var mx := 0.0
				var last := Time.get_ticks_usec()
				var t1 := last
				while last - t1 < 1500000:
					await get_tree().process_frame
					var n := Time.get_ticks_usec()
					mx = maxf(mx, (n - last) / 1000.0)
					last = n
				row.append("kurma=%.0f enuzun=%.0f" % [b, mx])
				for s in ss: if is_instance_valid(s): s.queue_free()
				await _w(0.3)
			print("SF %s x%d | ilk: %s | ikinci: %s" % [d["model"], int(d.get("count", 1)), row[0], row[1]])
	print("SF BITTI")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
