extends Node3D
## Beceri atılırken köylünün yerine geçen görünmez hedef (2026-12-23 kullanıcı: "basic npclere skill işlemiyor").
## Tekniklerin bir kısmı hedefini "fighters" grubundan kendisi toplar; iskeletsiz kalabalık ve konuşulan köylü o grupta olmadığı için
## yalnız küre / yelpaze vuruşlarından etkileniyordu. Talim kuklası gibi az alanlı bir hedef: oyuncu teknik atınca yakındaki kişilere
## bağlanır (Combat.kalabalik.hedef_ac), hasarı / bağı / çekmeyi gerçek kişiye geçirir, teknik bitince kaybolur.
## Yalnız oyuncuya hedeftir (Combat._hostile): yapay zekâ köylü avlamaz, alan vuruşları köylüye zaten işler.

const ACIK := 22.0                    # son teknikten sonra hedefte kalma süresi (sn): kalıcı alanlar da yakalasın
const YANIK := {"burn": 7.0, "amaterasu": 16.0, "poison": 4.0, "bleed": 4.0, "acid": 7.0}      # saniyede can

var team := "koylu"
var radius := 0.34
var height := 1.62
var hp := 1.0
var max_hp := 1.0
var chakra := 0.0
var max_chakra := 0.0
var dead := false
var facing := 0.0
var velocity := Vector3.ZERO
var statuses := {}
var model = null
var display := "Köylü"

var kal: Node                         # şehir kalabalığı
var kisi := -1                        # kalabalıktaki sırası (-1: konuşulan köylü)
var v: Node3D                         # konuşulan köylü (yalnız kaçak oyuncuya hedef)
var bitis := 0.0
var _son := Vector3.ZERO
var _can := 1.0
var _yan := 0.0
var _dus := 0.0
var _cekili := -9.0


static var _hd := {}                  # kişi -> hedef


## Oyuncu teknik attı: çevresindeki ve hedef noktasındaki köylüler bir süre gerçek hedef olur
static func ac(kim: Node3D, hedef = null) -> void:
	if kim == null or kim != Game.player or not kim.is_inside_tree() or Game.world == null:
		return
	for k in _hd.keys():
		if not is_instance_valid(_hd[k]) or _hd[k].is_queued_for_deletion():
			_hd.erase(k)
	var c := kim.global_position
	var c2: Vector3 = hedef.global_position if hedef != null and is_instance_valid(hedef) else kim.aim_point()
	var K = Combat.kalabalik
	if K != null and is_instance_valid(K) and K.canli > 0 and K.visible:
		var y := []
		for i in K.EN:
			if K._ayakta(K.har[i]):
				var q: Vector3 = K.konum(i)
				var d := minf(q.distance_squared_to(c), q.distance_squared_to(c2) * 1.4)
				if d < 2300.0:
					y.append([d, i])
		y.sort_custom(func(a, b): return a[0] < b[0])
		for e in y.slice(0, 28):
			_ver(K, e[1], null)
	if Orgs.is_rogue():
		for w in kim.get_tree().get_nodes_in_group("talkers"):
			if is_instance_valid(w) and w is Villager and w.visible and not w.is_queued_for_deletion() and not w.has_meta("friend_id") and not w.has_meta("struck") \
					and minf(w.global_position.distance_squared_to(c), w.global_position.distance_squared_to(c2)) < 2300.0:
				_ver(null, -1, w)


static func _ver(K, i: int, w) -> Node3D:
	var k = i if i >= 0 else str(w.get_instance_id())
	var h = _hd.get(k)
	if h == null or not is_instance_valid(h) or h.is_queued_for_deletion() or h.dead:
		h = load("res://scripts/world/koylu_hedef.gd").new()
		h.kal = K
		h.kisi = i
		h.v = w
		_hd[k] = h
		Game.world.add_child(h)
	h.bitis = Game.now() + ACIK
	return h


## Nişangâhın tam üstündeki köylü: hedef isteyen teknikler (göz teması, bağ) için. Çevresindeki düşman yoksa sorulur (Jutsu.soft_target).
static func nisan(kim: Node3D, from: Vector3, dir: Vector3) -> Node3D:
	var en := 60.0
	var kk := -1
	var kw = null
	var K = Combat.kalabalik
	if K != null and is_instance_valid(K) and K.canli > 0 and K.visible:
		for i in K.EN:
			if K._ayakta(K.har[i]):
				var q: Vector3 = K.konum(i) + Vector3.UP * 0.95 * K.boy[i] - from
				var l := q.dot(dir)
				if l > 1.0 and l < en and (q - dir * l).length() < 0.55 + l * 0.012:
					en = l
					kk = i
	if Orgs.is_rogue():
		for w in kim.get_tree().get_nodes_in_group("talkers"):
			if is_instance_valid(w) and w is Villager and w.visible and not w.has_meta("friend_id") and not w.has_meta("struck"):
				var q: Vector3 = w.global_position + Vector3.UP * 0.95 - from
				var l := q.dot(dir)
				if l > 1.0 and l < en and (q - dir * l).length() < 0.55 + l * 0.012:
					en = l
					kw = w
	if kk < 0 and kw == null:
		return null
	# arada duvar varsa hedef değil
	var q := PhysicsRayQueryParameters3D.create(from, from + dir * maxf(en - 0.8, 0.1), 1)
	q.exclude = [kim.get_rid()]
	var r := kim.get_world_3d().direct_space_state.intersect_ray(q)
	if not r.is_empty() and not r["collider"] is CharacterBody3D:
		return null
	return _ver(null, -1, kw) if kw != null else _ver(K, kk, null)


func _ready() -> void:
	add_to_group("fighters")
	process_physics_priority = 1000   # konumu yazan tekniklerden sonra
	if kisi >= 0:
		hp = maxf(kal.can[kisi], 1.0)
		height = 1.62 * kal.boy[kisi]
	else:
		hp = 40.0
		display = str(v.get("display")) if v.get("display") != null else "Köylü"
	max_hp = hp
	_can = hp
	global_position = _yer()
	_son = global_position


func _yer() -> Vector3:
	return kal.konum(kisi) if kisi >= 0 else v.global_position


func _gecerli() -> bool:
	if kisi >= 0:
		return is_instance_valid(kal) and kal._ayakta(kal.har[kisi])
	return is_instance_valid(v) and not v.is_queued_for_deletion() and v.visible


func is_dead() -> bool:
	return dead or not _gecerli()


func face_dir() -> Vector3:
	return Vector3(-sin(facing), 0, -cos(facing))


func lose_target() -> void:
	pass


func add_buff(_n: String, _d: float, _m: Dictionary) -> void:
	pass


func has_status(n: String) -> bool:
	return float(statuses.get(n, 0.0)) > 0.0


func apply_status(n: String, d: float) -> void:
	if d > 0.0 and not is_dead():
		statuses[n] = maxf(float(statuses.get(n, 0.0)), d)


func stagger(t: float) -> void:
	apply_status("stun", t)


func take_hit(info: Dictionary) -> void:
	if is_dead() or info.get("heal", false):
		return
	var kim = info.get("attacker")
	if kim == null or not is_instance_valid(kim):
		kim = Combat.cc_src if is_instance_valid(Combat.cc_src) else null
	var dmg := float(info.get("dmg", 0.0))
	if dmg <= 0.0:
		return
	if kim == Game.player:
		Combat.note_jutsu_dmg(kim, info, dmg)
	if kisi >= 0:
		dead = kal.hedef_vur(kisi, dmg, kim)
		hp = 0.0 if dead else maxf(kal.can[kisi], 0.1)
		_can = hp
		return
	# konuşulan köylü: vuruş onu dövüşe çevirir, aynı vuruşu yer (küre vuruşuyla aynı kural)
	dead = true
	Combat.koyluye_vur(v, kim if kim != null else Game.player, info)


func die(info := {}) -> void:
	var inf: Dictionary = info.duplicate()
	inf["dmg"] = 9999.0
	take_hit(inf)


func _physics_process(dt: float) -> void:
	if is_dead():
		dead = true
		if get_child_count() == 0 or Game.now() > bitis:
			queue_free()
		return
	if Game.now() > bitis:
		queue_free()
		return
	# teknik canı doğrudan düşürdüyse kişiye de işler
	if hp < _can - 0.01:
		var fark := _can - hp
		take_hit({"dmg": fark})
		if dead:
			return
	_can = hp
	var bagli := false
	for n in statuses.keys():
		statuses[n] = float(statuses[n]) - dt
		if statuses[n] <= 0.0:
			statuses.erase(n)
		elif YANIK.has(n):
			_yan += float(YANIK[n]) * dt
		else:
			bagli = true
	if _yan >= 4.0:
		var y := _yan
		_yan = 0.0
		take_hit({"dmg": y})
		if dead:
			return
	# teknik hedefi çekti / savurdu: kişi de oraya gider; bırakınca yere iner
	if global_position.distance_squared_to(_son) > 0.01:
		_cekili = Game.now()
		_dus = 0.0
		_tasi(global_position)
	elif Game.now() - _cekili < 6.0 and Game.now() - _cekili > 0.08 and global_position.y > _zemin() + 0.12:
		_dus += 22.0 * dt
		var q := global_position
		q.y = maxf(q.y - _dus * dt, _zemin())
		_tasi(q)
		if q.y <= _zemin() + 0.12 and _dus > 9.0:      # yüksekten yere çakıldı
			take_hit({"dmg": _dus * 4.0})
	elif bagli and kisi >= 0:
		kal.hedef_tut(kisi, 0.25)
	if not is_dead():
		global_position = _yer()
	_son = global_position


func _tasi(q: Vector3) -> void:
	if kisi >= 0:
		kal.hedef_tasi(kisi, q)
	else:
		v.global_position = q


func _zemin() -> float:
	return Game.jutsu_floor_at(global_position + Vector3.UP * 0.4).y
