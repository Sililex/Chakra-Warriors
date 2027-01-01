extends Node
## Sabah antrenmanı kurdele sınavı: dibinde bekle (alınmamalı) → uzaklaş → yürüyerek sokul, bakınca dur → kurdele alınmalı
## AD=appdata_kul bash _tmp/sinav/kos3.sh dbg_kurdele kurdele 100 TEST_ALANI=1
var main: Node
var puan := -9.0


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "top": Color(0.32, 0.36, 0.42), "pants": Color(0.2, 0.2, 0.25)}
	main._start_new_game()
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	await _w(3.0)
	Hud.close_dialog()
	var A = load("res://scripts/core/takim_antrenman.gd").I()
	var lk := {"gender": "m", "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "eye": Color(0.2, 0.2, 0.2), "skin": Color(0.96, 0.8, 0.66), "age": "adult"}
	lk.merge(CharacterModel.default_look(), false)
	A.hoca = A._kisi("Hoca", lk, pl.global_position + Vector3(0, 0, -3))
	await _w(1.0)
	(func(): puan = await A._gizli()).call()
	await _w(4.0)
	print("DIBINDE BEKLEDI puan=", puan, " mesafe=", pl.global_position.distance_to(A.hoca.global_position))
	var dis := 1
	var t := 0.0
	var yaz := 0.0
	while puan < -5.0 and t < 60.0:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		t += dt
		yaz -= dt
		var d: Vector3 = pl.global_position - A.hoca.global_position
		d.y = 0
		if d.length() > 15.5:
			dis = 0
		var on := Vector3(-sin(A.hoca.stand_face), 0, -cos(A.hoca.stand_face))
		var bakiyor := on.dot(d.normalized()) > -0.6
		var v := Vector3.ZERO
		if dis == 1:
			v = d.normalized() * 8.0
		elif not bakiyor:
			v = -d.normalized() * 2.4
		pl.global_position += v * dt
		if yaz <= 0.0:
			yaz = 3.0
			print("t=%.0f uz=%.1f bakiyor=%s" % [t, d.length(), bakiyor])
	print("SONUC puan=", puan, " sure=", t)
	get_tree().quit()
