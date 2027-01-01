class_name CatNPC
extends CharacterBody3D
## Kayıp kedi Mikan: yaklaşınca kaçar, duvarlara tırmanır. [F] ile yakala.

var vis: Node3D
var t = 0.0
var flee = Vector3.ZERO
var ambient = false   # köydeki gezgin kedi/köpek (yakalanmaz)
var is_dog = false


func _ready() -> void:
	add_to_group("catchables")   # köydeki gezgin hayvan da [F] alır: yakalanmaz, sevilir
	if ambient:
		catch_label = "Sev"
	collision_layer = 0
	collision_mask = 1
	var cs = CollisionShape3D.new()
	var sh = SphereShape3D.new()
	sh.radius = 0.25
	cs.shape = sh
	cs.position.y = 0.25
	add_child(cs)
	var rng = RandomNumberGenerator.new()
	rng.seed = get_instance_id() * 7919 + Time.get_ticks_usec()   # her hayvan farklı tüy rengi
	hay = TownAnimals.dog(rng) if is_dog else TownAnimals.cat(rng, not ambient)
	vis = hay["root"]
	vis.set_meta("hay", hay)
	add_child(vis)


var hay := {}         # TownAnimals: model + hareketler
var dur := ""         # dururken ne yapıyor: otur / yala / uyu / idle
var gez_t := 0.0
var catch_label = "Yakala!"
var pet := 0          # 0 yok, 1 oyuncu yaklaşıyor (durup bekler), 2 seviliyor, 3 sevildi (köpek peşinden gelir / kedi sürtünür)
var pet_t := 0.0
var pet_who: Node3D = null


func pet_begin(who: Node3D) -> void:
	pet = 1
	pet_t = 0.0
	pet_who = who
	flee = Vector3.ZERO


## Sevilirken oyuncuya yan döner (sırtı elin altında)
func pet_face(who: Node3D) -> void:
	pet = 2
	pet_t = 0.0
	var to: Vector3 = who.global_position - global_position
	vis.rotation.y = atan2(-to.x, -to.z) + PI * 0.5


func pet_end(who: Node3D) -> void:
	pet = 3
	pet_t = 0.0
	pet_who = who
	vis.rotation.x = 0.0
	vis.position.y = 0.0


var _far_n := 0
var _far_acc := 0.0


## uzak hayvan (60 m+, sevilmiyor): hareketi durur, yürüyüş fiziği 4 karede bir (birikmiş süreyle)
func _is_far() -> bool:
	return pet == 0 and Game.player != null and global_position.distance_squared_to(Game.player.global_position) > 3600.0


func _process(_dt: float) -> void:
	var uzak := _is_far()
	if is_instance_valid(hay.get("anim")) and hay["anim"].active == uzak:
		hay["anim"].active = not uzak
	if uzak:
		return
	var spd = Vector2(velocity.x, velocity.z).length()
	if spd > 0.1:
		LazyFx.g("GroundMarks").yol(self, global_position, 0.17 if spd < 1.2 else 0.42, 0.05, 0.27 if is_dog else 0.17, 4)   # pati izi
	if pet == 2:
		pet_t += _dt
		TownAnimals.cal(hay, "sev")   # kedi sırtını kabartır, başını ele sürter; köpek sevinçten zıplar, kuyruğu çılgınca sallanır
	elif spd < 0.08 and dur != "":
		TownAnimals.cal(hay, dur)
	else:
		TownAnimals.yuru(hay, spd)


## Köydeki hayvanın günü: dolaşır, oturur, yalanır, kıvrılıp uyur, sonra yoluna gider
func _gez() -> void:
	var gece: float = Game.world.get_time_of_day() if Game.world else 0.5
	var karanlik := gece < 0.22 or gece > 0.8
	if randf() < (0.62 if is_dog or karanlik else 0.42):
		var a := randf() * TAU
		var hiz := randf_range(1.0, 1.9) if is_dog else randf_range(0.45, 0.8)
		if randf() < 0.12:
			hiz *= 3.0   # birden bir şeyin peşine takılır
		flee = Vector3(sin(a), 0, cos(a)) * hiz
		dur = ""
		gez_t = randf_range(2.5, 7.0)
	else:
		flee = Vector3.ZERO
		dur = String((["otur", "kokla", "kokla", "uyu", "idle"] if is_dog else ["otur", "otur", "yala", "uyu", "idle"]).pick_random())
		gez_t = randf_range(20.0, 45.0) if dur == "uyu" else randf_range(5.0, 14.0)


func _physics_process(dt: float) -> void:
	if _is_far():
		_far_acc += dt
		_far_n += 1
		if _far_n % 4 != 0:
			return
		dt = _far_acc
	_far_acc = 0.0
	t += dt
	velocity.y -= 30.0 * dt
	var pl = Game.player
	if ambient:
		pl = null
	if pet in [1, 2]:
		# seviliyor: yerinde durur (60 sn'de bırakılmazsa kendiliğinden yoluna döner)
		pet_t += dt if pet == 1 else 0.0
		if pet == 1 and pet_t > 60.0:
			pet = 0
		velocity.x = 0.0; velocity.z = 0.0
		move_and_slide()
		var g0 = Game.ground_height(global_position.x, global_position.z)
		if global_position.y < g0:
			global_position.y = g0; velocity.y = 0
		return
	if pet == 3:
		pet_t += dt
		if not is_instance_valid(pet_who) or pet_t > (14.0 if is_dog else 3.5):
			pet = 0
		else:
			var to: Vector3 = pet_who.global_position - global_position
			to.y = 0
			if is_dog:
				# köpek sevenin peşinden koşar, yanında durur
				flee = to.normalized() * minf(7.0, to.length() * 1.6) if to.length() > 1.6 else Vector3.ZERO
			else:
				# kedi bacağa sürtünür: yanından dolanır
				flee = (to.normalized() * 0.5 + to.normalized().cross(Vector3.UP) * 0.9) * (1.0 if to.length() > 0.45 else 0.6)
			velocity.x = flee.x; velocity.z = flee.z
			move_and_slide()
			var g1 = Game.ground_height(global_position.x, global_position.z)
			if global_position.y < g1:
				global_position.y = g1; velocity.y = 0
			if flee.length() > 0.1:
				vis.rotation.y = atan2(-flee.x, -flee.z)
			return
	if pl and pl.global_position.distance_to(global_position) < 9.0:
		flee = (global_position - pl.global_position)
		flee.y = 0
		flee = flee.normalized() * 9.0
	elif ambient:
		gez_t -= dt
		if gez_t <= 0.0:
			_gez()
	elif fmod(t, 3.0) < dt:
		flee = Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized() * 2.0
	velocity.x = flee.x; velocity.z = flee.z
	move_and_slide()
	if is_on_wall():
		if ambient:
			gez_t = 0.0   # duvara geldi: başka yöne
		else:
			velocity.y = 6.0
	var g = Game.ground_height(global_position.x, global_position.z)
	if global_position.y < g:
		global_position.y = g; velocity.y = 0
	if flee.length() > 0.1:
		vis.rotation.y = atan2(-flee.x, -flee.z)   # yeni model önü -z: kafa gidilen yöne


func catch() -> void:
	if ambient:
		if pet == 0 or pet == 3:
			MissionWork.I().pet_animal(self)   # yanına git, diz çök, sev
		return
	if not Missions.active().is_empty() and Missions._cur().get("kind", "") == "cat":
		MissionWork.I().catch_cat(self)   # çömel, kavra, omza al
		return
	Hud.dialog("Mikan", "Miyaaav! (Kediyi yakaladın, çizik içindesin ama görev tamam.)", [])
	Missions.on_cat_caught()
	queue_free()
