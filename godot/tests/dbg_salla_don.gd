extends Node
## Ani dönüşte sallanan parçalar: koş, 180° dön, koş, 90° dön, dur. Her zincirin ucunun asılı duruşundan sapması (derece) ölçülür; eski / yeni ayar yan yana.
## KIM=set_x_m,..  ->  _tmp/kiyafet_bl/kiyas/don_<an>.jpg (üst sıra eski ayar, alt sıra yeni)
var main: Node
const OUT := "D:/Naruto 3D Game/_tmp/kiyafet_bl/kiyas/"
const YENI := {"serit": {"follow": 0.92, "inertia": 0.22, "grav": 1.15, "stiff": 0.3, "stiff_tip": 0.14, "air": 0.18}, "kati": {"follow": 0.92, "inertia": 0.18, "grav": 1.3, "stiff": 0.2, "stiff_tip": 0.2, "air": 0.12},
	"etek": {"follow": 0.92, "inertia": 0.35}}


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "eye": Color(0.2, 0.4, 0.9), "skin": Color(0.96, 0.8, 0.66)}
	main._start_new_game()
	Hud.show_game_hud(false)
	main.player.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	await _w(2.0)
	Hud.close_dialog()
	main.player.input_locked = 99.0
	Hud.visible = false
	Cheats.weather = "clear"
	main.world.env.time_of_day = 0.5
	var cc := Camera3D.new()
	main.add_child(cc)
	cc.current = true
	cc.projection = Camera3D.PROJECTION_ORTHOGONAL
	var yer := Game.TEST_BAHCE + Vector3(30, 1500, 0)
	var ids := Array(OS.get_environment("KIM").split(",", false))
	var n := ids.size()
	var L := []
	for sira in 2:
		for i in n:
			var g := String(ids[i]).right(1)
			var lk := {"gender": g, "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "eye": Color(0.2, 0.2, 0.2), "skin": Color(0.96, 0.8, 0.66)}
			lk.merge(CharacterModel.default_look(), false)
			Gear.preview_set_look(lk, String(ids[i]).left(-2))
			var m = CharacterModel.new()
			main.add_child(m)
			m.global_position = yer + Vector3((i - (n - 1) * 0.5) * 1.3, 2.1 * (1 - sira), 0)
			m.setup(lk)
			L.append([m, sira, String(ids[i])])
	await _w(1.0)
	for e in L:
		for d in e[0]._dangles:
			if not is_instance_valid(d) or d.ext_root < 0:
				continue
			for ch in d.chains:
				var tur := "etek" if ch.has("dis") else ("kati" if (ch["rest"] as PackedVector3Array).size() == 2 else "serit")
				ch["_tur"] = tur
				if e[1] == 1:
					ch.merge(YENI[tur], true)
					ch.erase("_stv")
	var yon := 0.0       # gerçek bakış; hedefe oyundaki gibi yumuşak döner (saniyede 12)
	var t := 0.0
	var en := {}
	var cek := [0.9, 1.06, 1.14, 1.24, 1.4, 2.08, 2.2, 3.1]
	var hz := Vector3.ZERO
	while t < 3.6:
		await get_tree().process_frame
		var dt := minf(get_process_delta_time(), 0.05)
		t += dt
		var hedef := 0.0 if t < 1.0 else (PI if t < 2.0 else (PI * 0.5 if t < 3.0 else 0.0))
		yon = lerp_angle(yon, hedef, minf(1.0, dt * 12.0))
		var kos := t < 3.0
		hz = hz.move_toward(Vector3(-sin(hedef), 0, -cos(hedef)) * 6.5 if kos else Vector3.ZERO, dt * 60.0)
		var or_ := Vector3.ZERO
		for e in L:
			var m = e[0]
			m.rotation.y = yon
			m.global_position += hz * dt
			m.play("run" if kos else "idle", 0.12, 1.0, true)
			or_ += m.global_position / L.size()
			if t < 0.8:
				continue
			for d in m._dangles:
				if not is_instance_valid(d) or d.ext_root < 0 or d._p.size() != d.chains.size():
					continue
				for ci in d.chains.size():
					var p: PackedVector3Array = d._p[ci]
					var a := rad_to_deg((p[p.size() - 1] - p[0]).angle_to(Vector3.DOWN))
					var k := "%s %s %s" % [e[2], d.chains[ci].get("_tur", "?"), "yeni" if e[1] == 1 else "eski"]
					en[k] = maxf(en.get(k, 0.0), a)
		cc.size = 4.4
		cc.global_position = or_ + Vector3(0.0, 0.95, 5.5)
		cc.look_at(or_ + Vector3.UP * 0.95, Vector3.UP)
		if not cek.is_empty() and t >= cek[0]:
			await RenderingServer.frame_post_draw
			var im: Image = get_viewport().get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			im.resize(1280, 720)
			im.save_jpg(OUT + "don_%d.jpg" % roundi(float(cek.pop_front()) * 100), 0.9)
	for k in en:
		print("DONUS ", k, " en çok ", roundi(en[k]), " derece")
	get_tree().quit()
