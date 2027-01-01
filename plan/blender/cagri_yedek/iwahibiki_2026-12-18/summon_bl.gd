extends Node
## Blender'da üretilen çağrı hayvanı (iskelet + hareketler glb içinde): modeli kurar, hareketleri sürer, kendi tekniklerini uygular.
## Iwahibiki (Kusagakure, Taş Kurbağa Sözleşmesi): üç tekniği sırayla ve uzaklığa göre kullanır. Etki anları glb'deki karelerdir (30 kare/sn).

const DIR := "res://assets/chars/kuchiyose/"
const GLB := {"iwahibiki": {"path": DIR + "iwahibiki/iwahibiki.glb", "h": 14.0, "shadow": Color(0.34, 0.3, 0.36)}}
const LOOPS := ["idle", "idle_aggro", "walk", "run"]
const FPS := 30.0
const ARTS := {"davul": "Ninpō: Iwadaiko", "tas": "Doton: Iwa Shigure", "gomul": "Doton: Chichū Gama"}
## Taş yağmuru: levhaların yere saplandığı [kare, x, z] (efekt modelinden ölçüldü; hayvan -Z'ye bakar, 14 m boyda)
const STONES := [[24, -14.6, -43.2], [26, -5.6, -26.0], [26, -4.2, -44.0], [26, 8.2, -21.9], [28, -13.3, -22.6], [30, -6.9, -27.5], [30, -3.3, -21.9],
	[30, 0.7, -29.1], [30, 3.8, -40.1], [32, -10.7, -27.7], [32, -0.2, -42.4], [32, 4.2, -39.4], [32, 6.4, -31.0], [34, -9.8, -21.0], [36, -11.5, -41.1],
	[36, 11.1, -18.5], [38, 2.0, -42.6], [38, 10.5, -27.5]]

var s: Summon
var ap: AnimationPlayer
var saddle: Node3D
var busy := ""          # süren tek seferlik hareket
var under := false      # toprağın altında: vurulamaz, gövdesi katı değil
var _art := ""
var _ev: Array = []     # [kare, iş]
var _n := 0
var _k := 1.0           # boy / modelin kendi boyu


static func has(model: String) -> bool:
	return GLB.has(model)


static func build(out: Dictionary, model: String, h: float) -> void:
	var d: Dictionary = GLB[model]
	var inst: Node3D = (load(d["path"]) as PackedScene).instantiate()
	inst.scale = Vector3.ONE * (h / float(d["h"]))
	out["root"].add_child(inst)
	for mi in inst.find_children("*", "MeshInstance3D", true, false):
		for si in (mi as MeshInstance3D).mesh.get_surface_count():
			var sm = mi.mesh.surface_get_material(si)
			if sm is BaseMaterial3D:
				var bm := ShaderMaterial.new()
				bm.shader = load("res://shaders/beast.gdshader")
				bm.set_shader_parameter("surface", 1)
				bm.set_shader_parameter("shadow_tint", d["shadow"])
				bm.set_shader_parameter("stroke", 0.2)
				bm.set_shader_parameter("use_tint", true)
				bm.set_shader_parameter("tint", sm.albedo_color)
				if sm.albedo_texture != null:
					bm.set_shader_parameter("use_tex", true)
					bm.set_shader_parameter("tex", sm.albedo_texture)
				mi.set_surface_override_material(si, bm)
	var ap0: AnimationPlayer = inst.find_children("*", "AnimationPlayer", true, false)[0]
	var sk: Skeleton3D = inst.find_children("*", "Skeleton3D", true, false)[0]
	for a in LOOPS:
		if ap0.has_animation(a):
			ap0.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	var att := BoneAttachment3D.new()
	att.bone_name = "saddle"
	sk.add_child(att)
	out["anim"] = "bl"
	out["bl_ap"] = ap0
	out["saddle"] = att
	out["mouth"] = Vector3(0, h * 0.45, -h * 0.8)


func setup(summon: Summon) -> void:
	s = summon
	ap = s.parts["bl_ap"]
	saddle = s.parts["saddle"]
	_k = s.height / float(GLB[String(s.def["model"])]["h"])
	for f in ["davul", "tas_yagmuru", "gomul"]:   # efektler çağrı gelirken yüklenir (ilk teknikte donma olmasın)
		ResourceLoader.load_threaded_request(_fx_path(f))
	_play("summon", [])
	ap.seek(13.0 / FPS, true)   # duman açılırken yere iner


func _fx_path(f: String) -> String:
	return DIR + String(s.def["model"]) + "/fx_" + f + ".glb"


func _play(clip: String, ev: Array) -> void:
	busy = clip
	_ev = ev
	ap.play(clip, 0.12)
	ap.seek(0.0, true)


func tick(_dt: float, moving: bool) -> void:
	if busy != "":
		var fr: float = ap.current_animation_position * FPS if ap.current_animation == busy else 1e6
		while not _ev.is_empty() and fr >= float(_ev[0][0]):
			var e: Array = _ev.pop_front()
			(e[1] as Callable).call()
		if fr >= 1e6 or not ap.is_playing():
			busy = ""
			_set_under(false)
		else:
			return
	var want := "idle"
	if moving:
		want = "run" if Vector2(s.velocity.x, s.velocity.z).length() > 7.0 * _k else "walk"
	elif s.tgt != null and is_instance_valid(s.tgt):
		want = "idle_aggro"
	if ap.current_animation != want:
		ap.play(want, 0.25)
	var sp := Vector2(s.velocity.x, s.velocity.z).length()
	ap.speed_scale = 1.0 if not moving else clampf(sp / ((15.33 if want == "run" else 3.98) * _k), 0.6, 1.4)


## Hareket sürerken yürümez (kayma olmasın); tokat ve tekniklerde yerinde basar
func locked() -> bool:
	return busy != "" and busy != "hit"


func hurt() -> void:
	if busy == "" and s.velocity.length() < 2.0:
		_play("hit", [])


func _info(dmg: float, more: Dictionary) -> Dictionary:
	var i := {"dmg": dmg, "kind": "heavy", "dir": s.face_dir()}
	i.merge(more, true)
	return i


func attack(dmg: float) -> void:
	if busy != "" and busy != "hit":
		return
	ap.speed_scale = 1.0
	_n += 1
	if _n % 2 == 1:   # sağ ön ayak tokadı
		_play("attack_a", [[19, func():
			Combat.hit_zone(s, s.global_position, s.face_dir(), s.radius + s.height * 0.9, 55.0, s.height, _info(dmg, {"knock": 18.0, "launch": 4.0, "hitstop": 0.06}))
			Sfx.play("punch", s.global_position, 0.6)]])
	else:   # gövde baskısı
		_play("attack_b", [[25, func():
			Combat.hit_zone(s, s.global_position, s.face_dir(), s.radius + s.height * 0.8, 80.0, s.height, _info(dmg * 1.1, {"knock": 12.0, "launch": 7.0, "hitstop": 0.08}))
			Sfx.play("boom", s.global_position, 0.8)
			_shake(0.7)]])


## Teknik seçimi: uzaktaysa taş yağmuru, yakındaysa davul; ikisinin arasında dalış. Binici varken dalmaz (çağıranı gömmez)
func pick() -> String:
	var order := ["davul", "tas", "gomul"]
	var can := func(a: String) -> bool:
		if a == "gomul" and (s.mounted or s.tgt == null or not is_instance_valid(s.tgt)):
			return false
		if a == _art:
			return false
		if s.tgt != null and is_instance_valid(s.tgt):
			var d: float = Vector2(s.tgt.global_position.x - s.global_position.x, s.tgt.global_position.z - s.global_position.z).length()
			if a == "tas":
				return d > 16.0 * _k and d < 48.0 * _k
			if a == "davul":
				return d < 40.0 * _k
		return true
	var i0 := order.find(_art) + 1
	for i in 3:
		var a: String = order[(i0 + i) % 3]
		if can.call(a):
			return a
	return "davul"


func special(dmg: float, force := "") -> bool:
	if busy != "" and busy != "hit":
		return false
	ap.speed_scale = 1.0
	_art = force if force != "" else pick()
	var col: Color = Contracts.DEFS[s.contract]["color"] if Contracts.DEFS.has(s.contract) else Color(0.8, 0.7, 0.4)
	Combat.popup_text(s.global_position + Vector3.UP * (s.height + 1.2), String(ARTS[_art]) + "!", col.lightened(0.35))
	match _art:
		"davul":
			# boğaz davulu: üç vuruşluk ses dalgası, önündeki 40 m'yi sarsar; kulağı çınlayan sersemler, son vuruş savurur
			_play("sk_davul", [[27, func():
				_fx("davul")
				_drum(dmg * 0.3, 0.5, 2.0)], [38, func(): _drum(dmg * 0.3, 0.5, 2.0)], [51, func(): _drum(dmg * 0.6, 0.8, 20.0)]])
		"tas":
			# sırtını silkeler: levhalar havada yay çizip öne saplanır; hasar yalnız taşın düştüğü yerde (arasından kaçılabilir)
			_play("sk_tas_yagmuru", [[35, func(): _rain(dmg)]])
		"gomul":
			_play("sk_gomul", [[14, func():
				_fx("gomul")
				Sfx.play("earth", s.global_position, 0.6)
				_shake(0.8)], [26, func(): _set_under(true)], [38, _under_target], [49, func():
				_fx("gomul")
				_set_under(false)
				Combat.hit_zone(s, s.global_position, Vector3.ZERO, s.radius + 6.0 * _k, 180.0, s.height, _info(dmg * 1.2, {"knock": 9.0, "launch": 14.0, "element": "doton", "stun": 0.6}))
				Sfx.play("boom", s.global_position, 0.6)
				_shake(1.2)]])
	return true


func _drum(dmg: float, stun: float, knock: float) -> void:
	Combat.hit_zone(s, s.global_position, s.face_dir(), 40.0 * _k, 55.0, s.height, _info(dmg, {"knock": knock, "launch": 5.0 if knock > 10.0 else 0.0, "stun": stun}))
	Sfx.play("boom", s.global_position, 0.45)
	_shake(0.6 if knock < 10.0 else 1.1)


func _rain(dmg: float) -> void:
	var fx := _fx("tas_yagmuru")
	if fx == null:
		return
	Sfx.play("earth", s.global_position, 0.7)
	var xf := fx.global_transform
	var last := {}   # aynı hedefe üst üste düşen taşlar tek seferde eritmesin: kişi başına en çok 3 taş
	for st in STONES:
		var at: Vector3 = xf * Vector3(st[1], 0.0, st[2])
		get_tree().create_timer(float(st[0]) / FPS).timeout.connect(func():
			if s.dead:
				return
			at.y = Game.jutsu_floor_at(at).y
			var full: Array = last.keys().filter(func(x): return int(last[x]) >= 3)
			for h in Combat.hit_sphere(s, at + Vector3.UP, 3.0 * _k, _info(dmg * 0.45, {"knock": 5.0, "launch": 3.0, "element": "doton", "stun": 0.3}), full):
				last[h] = int(last.get(h, 0)) + 1
			Sfx.play("earth", at, randf_range(0.8, 1.2), 0.6))


## Toprağın altındayken hedefin altına gelir; son 0.4 sn yeri sabittir (yer çatlarken kaçılabilir)
func _under_target() -> void:
	if s.tgt == null or not is_instance_valid(s.tgt) or s.tgt.is_dead():
		return
	var to: Vector3 = s.tgt.global_position
	var v := to - s.global_position
	v.y = 0.0
	to = s.global_position + v.limit_length(60.0 * _k)
	to.y = Game.jutsu_floor_at(to).y
	s.global_position = to
	s.velocity = Vector3.ZERO
	Sfx.play("earth", to, 0.8)
	_shake(0.4)


func _set_under(on: bool) -> void:
	if under == on:
		return
	under = on
	s.collision_layer = 0 if on else 4
	for e in s._solids:
		if is_instance_valid(e[1]):
			(e[1] as CollisionObject3D).collision_layer = 0 if on else 1


## Tekniğin kendi modeli (glb): hayvanın ayak ucunda, baktığı yöne oynar, bitince silinir
func _fx(f: String) -> Node3D:
	var ps := load(_fx_path(f)) as PackedScene
	if ps == null:
		return null
	var n: Node3D = ps.instantiate()
	get_tree().current_scene.add_child(n)
	n.global_transform = Transform3D(Basis(Vector3.UP, s.facing).scaled(Vector3.ONE * _k), s.global_position + Vector3.UP * 0.05)
	var fa: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]
	fa.play(f)
	fa.animation_finished.connect(func(_a): n.queue_free())
	return n


func _shake(a: float) -> void:
	if Game.world != null and Game.player != null and s.global_position.distance_to(Game.player.global_position) < 70.0:
		Game.world.env.add_shake(a)
