extends RefCounted
## KUCHIYOSE — kurbağa teknikleri: Gama Mise (dükkân kurbağası) ve Gamaguchi Shibari (yerde açılan ağız).
## Modeller assets/fx/kuchiyose/gamamise ve gamaguchi; girişler KuchiFX üstünden. Oyuncu ve yapay zekâ aynı kod.
const K = preload("res://scripts/combat/fx/kuchi_fx.gd")
const FPS := 30.0


## Gama Mise no Jutsu: yoldan geçene tanıdık gelen küçük bir dükkân hedefin arkasında belirir, perdesi içeri emer; sis içinde
## dükkân kurbağaya döner, içindekiler midesinde kalır, sonunda yana tükürülür. Dev hedef sığmaz: yalnız kapı çarpar.
static func gama_mise(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 14.0)
	var d: Vector3 = pj.fwd(c, tt if tt else t)
	var buyuk: bool = tt != null and ClanJutsu.body_scale(tt) > 1.5
	var n := Dukkan.new()
	n.pj = pj
	n.c = c
	n.d = d
	if buyuk:                                       # dev gövdenin içine değil önüne
		n.kapi = pj.gp(tt.global_position - d * K.kenar(tt) + Vector3.UP * 0.5)
		n.at = pj.gp(n.kapi - d * 3.0)
	else:
		n.kapi = pj.gp(tt.global_position if tt else c.global_position + d * 6.0)
		n.at = pj.gp(n.kapi + d * 3.8)
	pj.get_tree().current_scene.add_child(n)
	var a: Vector3 = K.avuc(pj, c)
	K.muhur(pj, a, atan2(-d.x, -d.z), 2.2)
	Sfx.play("poof", c.global_position, 0.8)


## Oyunun dükkân kurbağası (GamaMise) el mühürleri sürerken arka çekirdekte kurulur: ağ örmesi tek karede 0.3 sn donduruyordu
class HazirMise extends GamaMise:
	func _ready() -> void:
		toad.visible = false

	func kur() -> void:
		house = Node3D.new()
		add_child(house)
		toad = Node3D.new()
		add_child(toad)
		_build_house()
		_build_toad()


static var _hazir: HazirMise
static var _is := -1


static func hazirla() -> void:
	if _hazir != null:
		return
	Props.toon()                                     # ortak malzeme ana çekirdekte doğsun
	_hazir = HazirMise.new()
	_is = WorkerThreadPool.add_task(_hazir.kur, true, "gama mise")


static func hazir_al() -> GamaMise:
	if _hazir == null:
		hazirla()
	if _is >= 0:
		WorkerThreadPool.wait_for_task_completion(_is)
	_is = -1
	var n := _hazir
	_hazir = null
	return n


class Dukkan extends Node:
	var pj
	var c: Node3D
	var d: Vector3
	var at: Vector3
	var kapi: Vector3
	var t := 0.0
	var adim := 0
	var tik := 0
	var tutulan: Array = []      # [dövüşçü kimliği, tutulduğu yer, emilme 0..1, son konduğu yer]
	var kurbaga: GamaMise        # oyunun kendi dükkân kurbağası: önce dükkân, sonra kurbağa hâli
	var yon := 0.0
	var cik := Vector3.ZERO

	func _ready() -> void:
		yon = atan2(d.x, d.z)                       # kapı (-Z) çağırana bakar
		at.y = (at.y + kapi.y) * 0.5
		kurbaga = K.al(K.KURBAGA).hazir_al()
		pj.get_tree().current_scene.add_child(kurbaga)
		kurbaga.global_position = at
		kurbaga.rotation.y = yon
		Sfx.play("poof", at, 0.6)

	func _physics_process(dt: float) -> void:
		if Game.paused:
			return
		t += dt
		if not pj.live(c):
			birak(false)
			return
		if adim == 0 and t >= 26.0 / FPS:
			adim = 1
			yut()
		elif adim == 1 and t >= 36.0 / FPS:
			adim = 2
			K.bulut(pj, "gamamise/duman", at, yon, 1.0, Color(0.98, 0.98, 0.93), Color(0.66, 0.71, 0.63))
			Sfx.play("poof", at, 0.5)
		elif adim == 2 and t >= 46.0 / FPS:
			adim = 3
			cik = d.rotated(Vector3.UP, -1.2)       # yan döner: ağzı da tükürüşü de çağıranın gözünün önünde
			kurbaga.rotation.y = atan2(-cik.x, -cik.z)
			kurbaga.morph(0.4)
			if not tutulan.is_empty():
				Combat.popup_text(at + Vector3.UP * 5.2, "Kurbağanın midesinde!", Color(1, 0.7, 0.3))
		elif adim == 3:
			if tik < 5 and t >= 2.0 + tik * 0.65:
				tik += 1
				for e in canli():
					e.take_hit(pj.inf(c, "kuchiyose_gama_mise_no_jutsu", 0.22, {"knock": 0.0, "kind": "light", "attacker": c}))
			if t >= (4.7 if not tutulan.is_empty() else 2.4):
				adim = 4
				t = 10.0
		elif adim == 4 and t >= 10.0 + 21.0 / FPS:
			adim = 5
			birak(true)
			return
		for v in tutulan:
			var e = instance_from_id(v[0]) if v[0] != 0 else null
			if e == null or not e.is_inside_tree():
				continue
			if e.is_dead():
				goster(e)
				v[0] = 0
				continue
			if v[2] < 1.0:                          # perdeye doğru emilir
				v[2] = minf(1.0, v[2] + dt / 0.3)
				var q: float = v[2] * v[2]
				e.global_position = (v[1] as Vector3).lerp(at, q) + Vector3.UP * sin(q * PI) * 0.5
				v[3] = e.global_position
			elif e.global_position.distance_to(v[3]) > 5.0:   # ışınlanıp kurtuldu
				goster(e)
				v[0] = 0
				continue
			else:
				gizle(e)
				e.global_position = at
				v[3] = at
			if "velocity" in e:
				e.velocity = Vector3.ZERO

	func yut() -> void:
		Sfx.play("wind", kapi, 0.7)
		for e in pj.enemies_near(c, kapi + Vector3.UP, 4.6):
			if ClanJutsu.body_scale(e) > 1.5:       # sığmaz: kapı pervazı çarpar
				e.take_hit(pj.inf(c, "kuchiyose_gama_mise_no_jutsu", 0.9, {"knock": 4.0, "kind": "heavy", "dir": d, "attacker": c, "hitstop": 0.06}))
				continue
			var p: Vector3 = e.global_position
			tutulan.append([e.get_instance_id(), p, 0.0, p])
			pj.st(e, "bind", 4.8)

	func canli() -> Array:
		var r := []
		for v in tutulan:
			var e = instance_from_id(v[0]) if v[0] != 0 else null
			if pj.live(e):
				r.append(e)
		return r

	func gizle(e) -> void:
		var m = e.get("model")
		if m != null and is_instance_valid(m):
			m.visible = false

	func goster(e) -> void:
		var m = e.get("model") if e != null and is_instance_valid(e) else null
		if m != null and is_instance_valid(m):
			m.visible = true

	func birak(tukur: bool) -> void:
		set_physics_process(false)
		var agiz: Vector3 = pj.gp(at + cik * 3.2) if tukur else at
		var i := 0
		for v in tutulan:
			var e = instance_from_id(v[0]) if v[0] != 0 else null
			if e == null or not e.is_inside_tree():
				continue
			goster(e)
			if tukur:
				var yan: Vector3 = cik.cross(Vector3.UP) * (0.0 if i == 0 else 0.7 * ceilf(i / 2.0) * (1.0 if i % 2 else -1.0))
				e.global_position = pj.gp(agiz + yan) + Vector3.UP * 0.4
				i += 1
				if pj.live(e):
					e.take_hit(pj.inf(c, "kuchiyose_gama_mise_no_jutsu", 0.6, {"knock": 9.0, "launch": 4.0, "kind": "heavy", "dir": cik, "attacker": c}))
		if i > 0:
			K.oynat_t(pj, "gamamise/tukur", Transform3D(K.egim(pj, agiz, atan2(-cik.x, -cik.z), 1.5), pj.gp(at + cik * 2.0)))
			Sfx.play("water", agiz, 0.7)
		tutulan.clear()
		if kurbaga == null:
			queue_free()
			return
		if tukur:
			kurbaga.shrink(0.5)
		var tw := create_tween()
		tw.tween_interval(0.5 if tukur else 0.05)
		tw.tween_callback(func():
			K.bulut(pj, "gamamise/duman", at, yon + 2.0, 0.9, Color(0.98, 0.98, 0.93), Color(0.66, 0.71, 0.63))
			Sfx.play("poof", at, 0.6))
		tw.tween_interval(10.0 / FPS)
		tw.tween_callback(queue_free)

	func _exit_tree() -> void:                       # sahne kapanırsa / teknik kesilirse kimse görünmez kalmasın
		for v in tutulan:
			goster(instance_from_id(v[0]) if v[0] != 0 else null)
		if kurbaga != null and is_instance_valid(kurbaga):
			kurbaga.queue_free()


## Kuchiyose: Gamaguchi Shibari: iki avuç yere; hedefin altında dev bir kurbağa ağzı açılır. Taban et, çevre dudaklar; tabandan
## çıkan diller içindekileri (en çok 4) bedenine göre sarıp tutar, mide asidi yavaş yavaş eritir.
static func gamaguchi(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 16.0)
	var n := Agiz.new()
	n.pj = pj
	n.c = c
	n.at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 7.0)
	n.k = maxf(1.0, (K.kenar(tt) + 2.0) / 5.0) if tt else 1.0   # dev gövde de ağzın içinde kalır
	pj.get_tree().current_scene.add_child(n)
	var a: Vector3 = K.avuc(pj, c)
	K.muhur(pj, a, c.facing, 2.2)
	Sfx.play("poof", c.global_position, 0.8)


class Agiz extends Node:
	const TUT := 6.0
	var pj
	var c: Node3D
	var at: Vector3
	var k := 1.0
	var t := 0.0
	var tik := 0
	var model: Node3D
	var ap: AnimationPlayer
	var diller: Array = []      # [kimlik, düğüm, oynatıcı, çekildi]
	var kapandi := false

	func _ready() -> void:
		var b: Basis = K.egim(pj, at, 0.0, 4.0 * k)
		model = K.oynat_t(pj, "gamaguchi/agiz", Transform3D(b.scaled(Vector3.ONE * k), at))
		K.kati(model)
		ap = K.ap_of(model)
		Sfx.play("earth", at, 0.6)
		pj.shake(0.5)

	func _physics_process(dt: float) -> void:
		if Game.paused or kapandi:
			return
		t += dt
		if t >= TUT + 0.4 or not pj.live(c):
			kapandi = true
			if is_instance_valid(ap):
				ap.seek(62.0 / FPS, true)
			for v in diller:
				if is_instance_valid(v[2]) and not v[3]:
					v[2].seek(58.0 / FPS, true)
			Sfx.play("earth", at, 0.5, 0.6)
			get_tree().create_timer(1.4).timeout.connect(queue_free)
			return
		if is_instance_valid(ap) and ap.current_animation_position >= 62.0 / FPS:   # 14-62: nefes döngüsü
			ap.seek(ap.current_animation_position - 48.0 / FPS, true)
		for v in diller:
			if v[3] or not is_instance_valid(v[1]):
				continue
			var e = instance_from_id(v[0])
			if not pj.live(e) or e.global_position.distance_to(at) > 5.6 * k + K.kenar(e) + 1.0:   # öldü / kurtuldu: dil çekilir
				v[3] = true
				v[2].seek(58.0 / FPS, true)
				continue
			v[1].global_position = e.global_position
			if v[2].current_animation_position >= 58.0 / FPS:
				v[2].seek(v[2].current_animation_position - 48.0 / FPS, true)
		if t >= 0.35 + tik * 0.5:
			tik += 1
			for e in pj.enemies_near(c, at, 5.2 * k):
				sar(e)
				pj.st(e, "bind", 0.6)
				e.take_hit(pj.inf(c, "kuchiyose_gamaguchi_shibari", 0.12, {"knock": 0.0, "kind": "light", "attacker": c}))
				if tik % 2 == 0 and tik < 12 and is_instance_valid(e):
					K.oynat(pj, "gamaguchi/asit", pj.gp(e.global_position), tik * 1.3, clampf(ClanJutsu.body_scale(e), 1.0, 4.0) * 0.7)

	func sar(e: Node3D) -> void:
		for v in diller:
			if v[0] == e.get_instance_id() and not v[3]:
				return
		if diller.size() >= 4:
			return
		var g := clampf(K.kenar(e) / 0.4, 0.9, 9.0)
		var h := clampf(K.boy(e) / 1.8, 0.7, 9.0)
		var y: Vector3 = at - e.global_position
		var n: Node3D = K.oynat_t(pj, "gamaguchi/dil", Transform3D(Basis(Vector3.UP, atan2(-y.x, -y.z)) * Basis.from_scale(Vector3(g, h, g)), e.global_position))
		K.kati(n)
		diller.append([e.get_instance_id(), n, K.ap_of(n), false])
		Sfx.play("water", e.global_position, 1.2, 0.5)

	func _exit_tree() -> void:
		if kapandi:
			return                                   # kapanış klibi bitince kendileri silinir
		for x in [model] + diller.map(func(v): return v[1]):
			if is_instance_valid(x):
				x.queue_free()
