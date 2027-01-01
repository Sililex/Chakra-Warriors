extends RefCounted
## Suiton grup 8: Mizufūsen, Kugutsu Suiton Yōame no Mai, Ame Kakure, Suigun Suima, Ukojizai. Görünen balon, kabarcık, patlama, jet,
## çakra ipi, yağmur, birikinti, su sütunu, halka ve damla Blender'dan (plan/blender/suiton/grup8.py; boya plan/blender/suiton/madde.py
## + shaders/suiton). Kare dizisi oynatıcısı katon_alev.gd; hasar, süre, menzil, güdüm, gizlenme satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _yatay(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.001 else Vector3.ZERO


## Tekniğin kendi damlasıyla yağmur: kutu içinden aşağı, sn sonra durur
static func _yagmur(pj, id: String, ust: Vector3, kutu: Vector3, n: int, omur: float, sn: float, yon := Vector3.DOWN, v0 := 15.0, v1 := 19.0, boy := 1.3) -> void:
	var y := KA.kor(id, n, omur, {"bir": false, "kutu": kutu, "yon": yon, "ac": 2.5, "v0": v0, "v1": v1, "gy": -10.0, "boy": boy, "savur": 0.0})
	KatonLib.put(pj, y, ust)
	pj.after(sn, func():
		if is_instance_valid(y):
			y.emitting = false)
	pj.free_after(sn + omur + 0.6, y)


# ================================================================ Mizufūsen
## Avuçta saydam, gökkuşağı kıyılı kabarcıklar kabarır; titreyen su balonu (ardında küçük kabarcıklar) hedefe güdümlü süzülür.
## Değdiği yerde balon patlar: krem-bej sivri dişli patlama, 3 m içindekiler savrulur.
static func mizufusen_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "mizufusen_no_jutsu"
	pj.busy(c, 0.5)
	var tt = pj.tg(c, t, 22.0)
	var from = pj.hand_pos(c, true)
	KA.koy(pj, KA.kur(ID, "kabarcik", 0.6, {"omur": 0.7, "sonme": 0.3}), from, c.face_dir())
	var holder := Node3D.new()
	var bal := KA.kur(ID, "balon", 1.0, {"dogus": 0.22})
	holder.add_child(bal)
	holder.add_child(KA.kur(ID, "kabarcik"))
	var pr = pj.shot(c, from, (pj.aim_at(c, tt, from) + Vector3.UP * 0.25).normalized(), 18.0, holder, pj.inf(c, "mizufusen_no_jutsu", 0.8, {"knock": 9.0, "kind": "heavy", "element": "suiton"}), tt, false, 1.8, func(p, _h):
		var g = pj.gp(p)
		var yer = g if p.y - g.y < 3.5 else p - Vector3.UP * 1.0
		KA.koy(pj, KA.kur(ID, "patla"), yer, Vector3.FORWARD)
		KA.kor_at(pj, ID, p, 24, 0.8, {"yon": Vector3.UP, "ac": 80.0, "v0": 3.0, "v1": 7.0, "ya": 0.6, "boy": 0.3, "gy": -14.0})
		if p.y - g.y < 3.5:
			KA.iz(pj, ID, g, Vector2.ONE * 5.5, 5.0)
		pj.hit(c, p, 3.0, pj.inf(c, "mizufusen_no_jutsu", 0.4, {"knock": 9.0, "kind": "heavy", "element": "suiton"})))
	pr.homing_turn = 2.0
	Sfx.play("water", c.global_position, 1.3)


# ================================================================ Kugutsu Suiton: Yōame no Mai
## Göğe beyaz, sivri dişli yelpazeli su jeti fışkırır (0,5 sn), tepede yıldız gibi dağılır; iki elden alana mavi çakra ipleri uzanır
## ve 2,5 sn boyunca 5 m'lik alana eğik keskin damlalar yağar (tekniğin kendi damlası), düştükleri yerde sivri beyaz taç.
static func kugutsu_suiton_yoame(pj, c: Node3D, t: Node3D) -> void:
	const ID := "kugutsu_suiton_yoame"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 26.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	var o = c.global_position + Vector3.UP * 2.0
	var up = (Vector3.UP + c.face_dir() * 0.4).normalized()
	var pr = pj.shot(c, o, up, 26.0, KA.kur(ID, "fiskin"), pj.inf(c, "kugutsu_suiton_yoame", 0.1, {"element": "suiton"}), null, false, 0.5, func(p, _h):
		KA.koy(pj, KA.kur(ID, "tepe"), p, up))
	pr.radius = 0.5
	var lean = _yatay(c.face_dir())
	pj.after(0.5, func():
		if is_instance_valid(c):
			for sag in [true, false]:
				_tel(pj, c, ID, sag, at + Vector3.UP * 9.0, 2.5)
		_yagmur(pj, ID, at + Vector3.UP * 16.0 - lean * 3.5, Vector3(5.0, 0.5, 5.0), 70, 0.75, 2.5, (Vector3.DOWN + lean * 0.22).normalized(), 22.0, 27.0, 1.1)
		KA.iz(pj, ID, at, Vector2.ONE * 10.5, 6.0)
		pj.every(2.5, 0.1, func(_i, _k):
			var q = at + Vector3(randf_range(-5.0, 5.0), 0, randf_range(-5.0, 5.0))
			KA.koy(pj, KA.kur(ID, "sicra", randf_range(0.7, 1.2)), pj.gp(q) + Vector3.UP * 0.05, Vector3.FORWARD), Callable())
		pj.every(2.5, 0.12, func(i, _k):
			if i % 4 == 0:
				for e in pj.enemies_near(c, at, 5.0):
					if pj.live(e):
						pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, "kugutsu_suiton_yoame", 0.4, {"knock": 0.5, "kind": "light", "element": "suiton"})), Callable()))
	Sfx.play("water", c.global_position, 1.1)


## Elden hedef noktaya gerilen çakra ipi demeti (model +Z boyunca 1 m, boyu uzatılır)
static func _tel(pj, c: Node3D, id: String, sag: bool, hedef: Vector3, sn: float) -> void:
	var ip := KA.kur(id, "tel", 1.0, {"omur": sn, "sonme": 0.3})
	KA.koy(pj, ip, pj.hand_pos(c, sag), Vector3.FORWARD)
	ip.visible = false
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	ip.tik = func(dz, _dt):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not is_instance_valid(c_can):
			dz.bitir(0.2)
			return
		var a = pj.hand_pos(c_can, sag)
		var ln = a.distance_to(hedef)
		dz.visible = ln > 0.3
		if dz.visible:
			var y = (hedef - a) / ln
			dz.global_transform = Transform3D(Basis.looking_at(y, Vector3.UP if absf(y.y) < 0.98 else Vector3.RIGHT) * Basis.from_scale(Vector3(1, 1, ln)), a)


# ================================================================ Ame Kakure
## Kişinin üstüne dar bir yağmur sütunu iner; beden ince yağmur çizgilerine çözülüp yere akar, yerde soluk ıslak parıltı açılır.
## Gizlenme (yağmurda 10, değilse 5 sn) bitince yağmur yeniden iner, çizgiler yukarı toplanıp bedeni kurar.
static func ame_kakure(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "ame_kakure"
	pj.busy(c, 0.4)
	var raining = Game.world != null and String(Game.world.env.get("weather")).contains("yağmur")
	var dur = 10.0 if raining else 5.0
	_dar_yagmur(pj, ID, c, "cozul", 0.7)
	if c is Player:
		Buffs.add("ame_kakure", dur, {"stealth": 1.0})
	var m = c.get("model")
	if m:
		m.visible = false
		pj.after(dur, func():
			if is_instance_valid(m):
				m.visible = true
				if is_instance_valid(c):
					_dar_yagmur(pj, ID, c, "kurul", 0.5))
	Sfx.play("water", c.global_position, 1.2)


static func _dar_yagmur(pj, id: String, c: Node3D, ad: String, sn: float) -> void:
	var g = pj.gp(c.global_position)
	_yagmur(pj, id, c.global_position + Vector3.UP * 6.0, Vector3(0.9, 0.3, 0.9), 60, 0.45, sn)
	KA.koy(pj, KA.kur(id, ad), g, c.face_dir())
	KA.koy(pj, KA.kur(id, "gol", 1.0, {"omur": sn + 0.9, "sonme": 0.5}), g, Vector3.FORWARD)
	KA.iz(pj, id, g, Vector2.ONE * 3.2, 4.0)


# ================================================================ Suigun Suima
## Atanın dört yanında birikintiden kalın, burgulu su sütunları yükselir (camgöbeği-yeşil, açık sarmal şeritler); 5 sn boyunca
## 18 m içindeki düşmana süzülür, 1,6 m'ye gelince tepesi öne kıvrılıp hedefin üstüne iner (ucu taç gibi dağılır); sonunda çöker.
static func suiton_suigun_suima(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suigun_suima"
	pj.busy(c, 0.9)
	for k in 4:
		pj.after(0.2 + k * 0.12, func():
			if not pj.live(c):
				return
			var a = TAU * k / 4.0
			var p = pj.gp(c.global_position + Vector3(cos(a), 0, sin(a)) * 3.0)
			var head = Node3D.new()
			pj.scene_add(head, p)
			head.add_child(KA.kur(ID, "yuksel"))
			var su := KA.kur(ID, "sutun", 1.0, {"omur": 6.0, "sonme": 0.1})
			su.visible = false
			head.add_child(su)
			pj.after(0.33, func():
				if is_instance_valid(su):
					su.visible = true)
			KA.iz(pj, ID, p, Vector2.ONE * 2.6, 3.0)
			_savasci(pj, c, ID, head, su))
	Sfx.play("water", c.global_position, 0.8)


static func _savasci(pj, c: Node3D, id: String, head: Node3D, su: Node3D) -> void:
	var head_kutu := [head]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(5.0, 1.0 / 20.0, func(i, _kk):
		var head_can = VFX.canli(head_kutu)
		if not is_instance_valid(head_can):
			return
		var e = null
		for f in pj.enemies_near(c, head_can.global_position, 18.0):
			if pj.live(f):
				e = f
				break
		var base = pj.gp(head_can.global_position)
		if e:
			var v = e.global_position - base
			v.y = 0
			base += v.normalized() * minf(v.length(), 0.35)
			if v.length() > 0.1:
				head_can.look_at(head_can.global_position + v, Vector3.UP)
			if v.length() < 1.6 and i % 10 == 0:
				pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(c, "suiton_suigun_suima", 0.4, {"knock": 6.0, "kind": "heavy", "element": "suiton"}))
				_vur(pj, id, head_can, su, e.global_position)
		head_can.global_position = base
		if i % 12 == 0:
			KA.iz(pj, id, base, Vector2.ONE * 1.6, 2.0), func():
		var head_can = VFX.canli(head_kutu)
		if is_instance_valid(head_can):
			var g = pj.gp(head_can.global_position)
			KA.koy(pj, KA.kur(id, "cok"), g, -head_can.global_transform.basis.z)
			KA.kor_at(pj, id, g + Vector3.UP * 1.5, 16, 0.8, {"yon": Vector3.UP, "ac": 70.0, "v0": 2.0, "v1": 4.5, "ya": 0.6, "boy": 0.3, "gy": -12.0})
			KA.iz(pj, id, g, Vector2.ONE * 3.2, 3.0)
			head_can.queue_free())


## Sütunun tepesi öne kıvrılıp hedefe iner: döngü gizlenir, iniş parçası oynar, sonra döngü geri gelir
static func _vur(pj, id: String, head: Node3D, su: Node3D, ep: Vector3) -> void:
	if not is_instance_valid(su):
		return
	su.visible = false
	head.add_child(KA.kur(id, "vur"))
	pj.after(0.38, func():
		if is_instance_valid(su):
			su.visible = true)
	pj.after(0.22, func():
		KA.kor_at(pj, id, ep + Vector3.UP * 0.9, 12, 0.6, {"yon": Vector3.UP, "ac": 80.0, "v0": 2.0, "v1": 4.0, "ya": 0.4, "boy": 0.28, "gy": -12.0}))


# ================================================================ Ukojizai
## Atanın 8 m önündeki 12 m'lik alana 4 sn ince, seyrek gri yağmur iner (tekniğin kendi damlası), düşen damlalar yerde ince halka açar.
## Yağmurdaki çakra hedefi bulur: alandaki her düşmanın 10 m üstünden 0,4 sn'de bir parlak damla iner, değince yıldız gibi dağılır.
static func ukojizai_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "ukojizai_no_jutsu"
	pj.busy(c, 1.0)
	var at = pj.gp(c.global_position + pj.fwd(c, t) * 8.0)
	var r := 12.0
	var dur := 4.0
	_yagmur(pj, ID, at + Vector3.UP * 16.0, Vector3(r, 0.5, r), 260, 0.8, dur, Vector3.DOWN, 21.0, 25.0, 1.4)
	KA.iz(pj, ID, at, Vector2.ONE * r * 2.1, dur + 3.0)
	pj.every(dur, 0.08, func(_i, _k):
		var q = at + Vector3(randf_range(-r, r), 0, randf_range(-r, r))
		KA.koy(pj, KA.kur(ID, "halka", randf_range(0.7, 1.3)), pj.gp(q) + Vector3.UP * 0.03, Vector3.FORWARD), Callable())
	pj.every(dur, 0.12, func(i, _k):
		if i % 4 == 0:
			for e in pj.enemies_near(c, at, r):
				if pj.live(e):
					pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, "ukojizai_no_jutsu", 0.0, {"knock": 0.5, "kind": "light", "element": "suiton"})), Callable())
	pj.every(4.0, 0.4, func(_i, _k):
		for e in pj.enemies_near(c, at, 12.0):
			if pj.live(e):
				_arayici(pj, ID, e)
				pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, "ukojizai_no_jutsu", 0.3, {"knock": 1.0, "kind": "light", "element": "suiton"})), Callable())
	Sfx.play("water", at, 0.6)


## Çakralı damla: hedefin 10 m üstünden 0,18 sn'de iner, değince yıldız gibi dağılır
static func _arayici(pj, id: String, e: Node3D) -> void:
	var dr := KA.kur(id, "arayici")
	KA.koy(pj, dr, e.global_position + Vector3.UP * 10.0, Vector3.DOWN)
	var goal = e.global_position + Vector3.UP * 1.2
	var tw = dr.create_tween()
	tw.tween_property(dr, "global_position", goal, 0.18).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		KA.koy(pj, KA.kur(id, "dagil"), dr.global_position, Vector3.FORWARD)
		dr.queue_free())
