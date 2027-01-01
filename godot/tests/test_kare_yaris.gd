extends Node
## Ülke karesi listesi: ana akış + arka plan açma işleri + yükseklik soran işler aynı anda (2026-12-22 çökmesi). ESKI=1: eski kod.
var main: Node
var P
var dur := false
var sorgu := 0
var hata := 0


func _sor(tohum: int) -> void:
	var r := RandomNumberGenerator.new()
	r.seed = tohum
	var ks: Array = P.izg.keys()
	while not dur:
		var k: Vector2i = ks[r.randi() % ks.size()]
		var h: float = P.yuk(P._x0 + (k.x + r.randf()) * P._bo, P._z0 + (k.y + r.randf()) * P._bo)
		if is_nan(h) or absf(h) > 3000.0:
			hata += 1
		sorgu += 1


func _ready() -> void:
	await get_tree().process_frame
	P = load("res://tests/eski_parsel_gecici.gd" if OS.get_environment("ESKI") != "" else "res://scripts/world/parsel.gd")
	P.kur(Game)
	var t: RefCounted = ClassDB.instantiate("CwTerrain")
	P.yerli(t)
	var pl := Node3D.new()
	add_child(pl)
	var once = Game.player
	Game.set("player", pl)
	print("YARIS basla kare=%d oyuncu=%s eski=%s" % [P.izg.size(), Game.player == pl, OS.get_environment("ESKI")])
	var isler := []
	for i in 4:
		isler.append(WorkerThreadPool.add_task(_sor.bind(i + 1)))
	var ks: Array = P.izg.keys()
	var t0 := Time.get_ticks_msec()
	var kare := 0
	while Time.get_ticks_msec() - t0 < 35000:
		var k: Vector2i = ks[randi() % ks.size()]
		pl.global_position = Vector3(P._x0 + (k.x + 0.5) * P._bo, 0, P._z0 + (k.y + 0.5) * P._bo)
		for q in 40:
			P.havuz_adim()
		kare += 1
		if kare % 100 == 0:
			print("YARIS %d kare, %d sorgu, acik %d" % [kare, sorgu, P._acik.size()])
		await get_tree().process_frame
	dur = true
	for i in isler:
		WorkerThreadPool.wait_for_task_completion(i)
	Game.set("player", once)
	print("YARIS BITTI %d kare, %d sorgu, bozuk %d" % [kare, sorgu, hata])
	get_tree().quit()
