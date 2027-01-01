extends Node
## Sennin Modu kapanışı (liste 57): kurbağa / sümüklüböcek bitkinlik vermez, yılan 90 sn. TEST_ALANI=1
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, false).timeout
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.1)}
	main._start_new_game()
	await _w(1.0)
	while main.loading != null: await _w(0.3)
	await _w(1.0)
	Hud.close_dialog()
	var pl = Game.player
	pl.max_chakra = 900.0
	pl.chakra = 900.0
	var m = pl.combat.modes
	LazyFx.g("Contracts").ensure()
	var kot := 0
	for tur in ["kurbağa", "sümüklü", "yılan"]:
		var con: Dictionary = Game.profile["contracts"]
		for k in con: con[k]["sage"] = false
		if not con.has(tur): con[tur] = {}
		con[tur]["sage"] = true
		Buffs.remove("mode_tired")
		LazyFx.g("Modes")._reopen.clear()
		pl.combat.action = ""
		m.toggle_sage()
		for i in 60:
			if m.sage: break
			if Hud.dialog_open(): Hud.close_dialog()
			await _w(0.25)
		var acik: bool = m.sage
		await _w(1.5)
		m.toggle_sage()
		await _w(1.0)
		var yor: float = float(Buffs.active["mode_tired"]["t"]) if Buffs.has("mode_tired") else 0.0
		var iyi: bool = acik and not m.sage and ((yor > 60.0) if tur == "yılan" else yor <= 0.0)
		if not iyi: kot += 1
		print("SN %s %s: açıldı=%s kapandı=%s tür=%s bitkinlik=%.0f sn" % ["OK " if iyi else "KÖTÜ", tur, acik, not m.sage, m.sage_kind, yor])
	# Baryon (liste 60): 8. Kapı'dan üstün mü, yumruk da hızlandı mı
	Buffs.remove("mode_tired")
	pl.combat.action = ""
	pl.combat.dbg_wid = "style_juken"
	var duz: float = float(pl.combat._combo(1)["dur"])
	m._open_death_gate()
	var k8 := [Buffs.mod("melee"), Buffs.mod("speed"), Buffs.mod("jutsu"), duz / float(pl.combat._combo(1)["dur"])]
	m.gates = 0
	Buffs.remove("gates")
	m._gate_look(0)
	await _w(1.0)
	LazyFx.g("PathJutsu").get_pinst()
	var BM = LazyFx.g("BijuModes")
	Buffs.add("barion", 5.0, BM.BARYON)
	var by := [Buffs.mod("melee"), Buffs.mod("speed"), Buffs.mod("jutsu"), duz / float(pl.combat._combo(1)["dur"])]
	print("SN 8. Kapı vuruş %.2f koşu %.2f jutsu %.2f yumruk hızı %.2f" % k8)
	print("SN Baryon  vuruş %.2f koşu %.2f jutsu %.2f yumruk hızı %.2f | " % by, Buffs.describe(BM.BARYON))
	Buffs.remove("barion")
	var us: bool = by[0] > k8[0] and by[1] > k8[1] and by[2] > k8[2] and by[3] > k8[3]
	if not us: kot += 1
	print("SN %s Baryon hepsinde üstün" % ("OK " if us else "KÖTÜ"))
	# gerçek teknik yolundan
	LazyFx.g("NinjutsuFXA").barion_modo(LazyFx.g("PathJutsu").get_pinst(), pl, null)
	await _w(1.0)
	print("SN teknikle açılan: vuruş %.2f, " % Buffs.mod("melee"), Buffs.describe(Buffs.active["barion"]["mods"]) if Buffs.has("barion") else "YOK")
	if not Buffs.has("barion") or Buffs.mod("melee") < 4.9: kot += 1
	print("SN BITTI kötü=%d" % kot)
	get_tree().quit()
