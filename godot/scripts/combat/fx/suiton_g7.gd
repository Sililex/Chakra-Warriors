extends RefCounted
## Suiton grup 7: Mizuame Bakujō, Mizuame Teppō, Nensuikai, Uramiame, Sensatsu Suishō. Görünen şurup, yapışkan su, bulut, yağmur,
## sel, iğne, damla ve ıslaklık Blender'dan (plan/blender/suiton/grup7.py; boya plan/blender/suiton/madde.py + shaders/suiton).
## Kare dizisi oynatıcısı katon_alev.gd; hasar, süre, menzil, bağlama, yavaşlatma, güdüm satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _boy(h) -> float:
	var v = h.get("height")
	return maxf(0.6, float(v) / 1.8) if v != null else 1.0


## Ağızdan / elden mermiye uzanan ip: mermi bitince kısa sürede kopup söner (model +Z boyunca 1 m, boyu uzatılır)
static func _ip(pj, c: Node3D, id: String, pr: Node3D) -> void:
	var ip := KA.kur(id, "ip", 1.0, {"omur": 1.6, "sonme": 0.2})
	KA.koy(pj, ip, pr.global_position, Vector3.FORWARD)
	ip.visible = false
	var w = weakref(pr)
	var son := [pr.global_position, false]
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	ip.tik = func(dz, _dt):
		var c_can: Node3D = VFX.canli(c_kutu)
		var p0 = w.get_ref()
		if p0 != null and is_instance_valid(p0) and not p0.dead:
			son[0] = p0.global_position
		elif not son[1]:
			son[1] = true
			dz.bitir(0.2)
		var a = pj._mouth_pos(c_can) if is_instance_valid(c_can) else dz.global_position
		var b: Vector3 = son[0]
		var ln = a.distance_to(b)
		dz.visible = ln > 0.3
		if dz.visible:
			var y = (b - a) / ln
			dz.global_transform = Transform3D(Basis.looking_at(y, Vector3.UP if absf(y.y) < 0.98 else Vector3.RIGHT) * Basis.from_scale(Vector3(1, 1, ln)), a)


## Hedefe takılan döngülü kaplama (bağlama süresince); aynı hedefe yeni vuruş süreyi uzatır. Bitince yere çöken parça + ıslaklık.
static func _kapla(pj, id: String, h: Node3D, dogus: String, dur_: String, son: String, sn: float, iz: float) -> void:
	var s := _boy(h)
	var key := "sui_" + id
	var eski = h.get_meta(key) if h.has_meta(key) else null
	if eski != null and is_instance_valid(eski):
		eski.omur = eski.t + sn
		return
	var once := KA.kur(id, dogus, s)
	h.add_child(once)
	var g := KA.kur(id, dur_, s, {"omur": sn, "sonme": 0.05})
	g.visible = false
	h.add_child(g)
	h.set_meta(key, g)
	var on := float(KA.veri(id)[dogus]["sure"]) * 0.95
	pj.get_tree().create_timer(on).timeout.connect(func(): if is_instance_valid(g): g.visible = true)
	g.tree_exiting.connect(func():
		if not (is_instance_valid(pj) and pj.is_inside_tree() and g.is_inside_tree()):
			return
		var y = pj.gp(g.global_position)
		KA.koy(pj, KA.kur(id, son, s), y, Vector3.FORWARD)
		KA.iz(pj, id, y, Vector2.ONE * iz * s, 6.0))


# ================================================================ Mizuame Bakujō
## Ağızda krem sarısı şurup kabarır (0,25 sn), üç ağır topak güdümlü uçar, her biri ağızla arasında yapışkan ip çeker.
## Çarptığı hedef yassı topakla yakalanır, ayaktan omuza kalın şurup halkalarıyla sarılır (3 sn bağlı), sonra halkalar yere çöker.
static func mizuame_bakujo(pj, c: Node3D, t: Node3D) -> void:
	const ID := "mizuame_bakujo"
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 18.0)
	KA.koy(pj, KA.kur(ID, "agiz"), pj._mouth_pos(c), c.face_dir())
	pj.after(0.25, func():
		if not pj.live(c):
			return
		var mo = pj._mouth_pos(c)
		for i in 3:
			var pr = pj.shot(c, mo, pj.aim_at(c, tt, mo).rotated(Vector3.UP, (i - 1) * 0.1), 26.0, KA.kur(ID, "top"), pj.inf(c, "mizuame_bakujo", 0.3, {"knock": 0.0, "kind": "light", "element": "suiton"}), tt, false, 1.2, func(p, h):
				KA.kor_at(pj, ID, p, 10, 0.6, {"yon": Vector3.UP, "ac": 70.0, "v0": 1.5, "v1": 3.5, "ya": 0.3, "boy": 0.3, "gy": -12.0})
				if h and pj.live(h):
					_kapla(pj, ID, h, "sar", "sar_d", "erime", 2.65, 2.8)
				else:
					var g = pj.gp(p)
					KA.koy(pj, KA.kur(ID, "erime", 0.8), g, Vector3.FORWARD)
					KA.iz(pj, ID, g, Vector2.ONE * 2.4, 5.0)
				if h and pj.live(h) and h.has_method("apply_status"):
					h.apply_status("bind", 3.0))
			pr.radius = maxf(0.5, 0.25)
			pr.homing_turn = 3.0
			_ip(pj, c, ID, pr))
	Sfx.play("water", c.global_position, 1.3)


# ================================================================ Mizuame Teppō
## Ağız önünde gri-beyaz şurup kabarıp patlar; üç ağır, yuvarlak başlı kütle peş peşe düz uçar (ardında sarkan damlalar).
## Değdiği yerde sivri dişli sıçrama, 2 m'lik loblu şurup göleti (4 sn, içindekiler yavaşlar); vurulan 2 sn delikli kütleyle kaplanıp bağlanır.
static func mizuame_teppo(pj, c: Node3D, t: Node3D) -> void:
	const ID := "mizuame_teppo"
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 0.7)
	var from = pj._mouth_pos(c)
	KA.koy(pj, KA.kur(ID, "agiz"), from, c.face_dir())
	for k in 3:
		pj.after(0.12 + k * 0.14, func():
			if not pj.live(c):
				return
			var d = pj.aim_at(c, tt, from)
			pj.shot(c, from, d, 24.0, KA.kur(ID, "top"), pj.inf(c, "mizuame_teppo", 0.25, {"knock": 2.0, "kind": "light", "element": "suiton"}), null, false, 1.2, func(p, h):
				KA.koy(pj, KA.kur(ID, "sicra"), p, d)
				KA.kor_at(pj, ID, p, 14, 0.7, {"yon": Vector3.UP - d * 0.5, "ac": 70.0, "v0": 2.0, "v1": 4.5, "ya": 0.4, "boy": 0.32, "gy": -12.0})
				var at = pj.gp(p)
				KA.koy(pj, KA.kur(ID, "gol"), at, d)
				pj.after(0.38, func(): KA.koy(pj, KA.kur(ID, "gol_d", 1.0, {"omur": 3.3, "sonme": 0.3}), at, d))
				KA.iz(pj, ID, at, Vector2.ONE * 4.4, 4.5, d)
				pj.every(4.0, 0.15, func(i, _k):
					if i % 3 == 0:
						for e in pj.enemies_near(c, at, 2.0):
							pj.st(e, "slow", 1.0), Callable())
				if h and pj.live(h):
					pj.st(h, "bind", 2.0)
					_kapla(pj, ID, h, "sicra", "kapla", "gol", 1.55, 2.6)))
	Sfx.play("water", from, 0.9)


# ================================================================ Nensuikai
## Kalkık kolların üstünde yarı saydam yapışkan su merceğe açılır (0,25 sn), dönerek güdümlü uçar, kenarından sünen ipler sarkar.
## Çarptığı hedefin boynundan aşağı çan gibi sarkıp onu kaplar (2 sn bağlı, 5 sn yavaş), sonra yere akar.
static func nensuikai(pj, c: Node3D, t: Node3D) -> void:
	const ID := "nensuikai"
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 22.0)
	KA.koy(pj, KA.kur(ID, "topla"), pj.hand_pos(c, true) + Vector3.UP * 0.3, c.face_dir())
	pj.after(0.25, func():
		if not pj.live(c):
			return
		var from = pj.hand_pos(c, true)
		var holder = Node3D.new()
		var disc := KA.kur(ID, "disk")
		disc.rotation = Vector3(0.25, 0, 0.3)
		holder.add_child(disc)
		var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 20.0, holder, pj.inf(c, "nensuikai", 0.6, {"knock": 1.0, "kind": "heavy", "element": "suiton"}), tt, false, 1.4, func(p, h):
			KA.kor_at(pj, ID, p, 12, 0.7, {"yon": Vector3.UP, "ac": 80.0, "v0": 1.5, "v1": 3.5, "ya": 0.5, "boy": 0.3, "gy": -10.0})
			if h and pj.live(h):
				_kapla(pj, ID, h, "yapis", "yapis_d", "ak", 1.65, 3.0)
			else:
				var g = pj.gp(p)
				KA.koy(pj, KA.kur(ID, "ak", 0.8), g, Vector3.FORWARD)
				KA.iz(pj, ID, g, Vector2.ONE * 2.6, 5.0)
			if h and pj.live(h) and h.has_method("apply_status"):
				h.apply_status("bind", 2.0)
				h.apply_status("slow", 5.0))
		pr.spin = Vector3(0, 14.0, 0)
		pr.homing_turn = 2.0)
	Sfx.play("water", c.global_position, 1.2)


# ================================================================ Uramiame
## Hedefin 16 m üstünde koyu kurşuni bulut toplanır, altında sarmal çizgiler döner; 5 sn yoğun yağmur (tekniğin kendi damlası),
## yerde 8,5 m'lik açık camgöbeği su birikir (dallanan beyaz köpük çizgileri), düşen damlalar taç açar. 8 m içindekiler ıslanıp hırpalanır.
static func uramiame(pj, c: Node3D, t: Node3D) -> void:
	const ID := "uramiame"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 30.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	var r := 8.0
	var dur := 5.0
	var bul := Node3D.new()
	KA.koy(pj, bul, at + Vector3.UP * 16.0, Vector3.FORWARD)
	bul.add_child(KA.kur(ID, "bulut_ac"))
	var B := [bul]
	pj.after(0.78, func():
		if is_instance_valid(B[0]):
			B[0].add_child(KA.kur(ID, "bulut", 1.0, {"omur": dur - 0.4, "sonme": 0.9})))
	pj.free_after(dur + 1.5, bul)
	pj.after(0.35, func():
		var yag := KA.kor(ID, 480, 0.78, {"bir": false, "kutu": Vector3(r, 0.3, r), "yon": Vector3.DOWN, "ac": 2.0, "v0": 21.0, "v1": 25.0, "gy": -10.0, "boy": 1.5, "savur": 0.0})
		KatonLib.put(pj, yag, at + Vector3.UP * 15.2)
		pj.after(dur - 0.35, func():
			if is_instance_valid(yag):
				yag.emitting = false)
		pj.free_after(dur + 0.6, yag))
	pj.after(0.6, func():
		KA.koy(pj, KA.kur(ID, "sel_dogus"), at, Vector3.FORWARD)
		pj.after(1.18, func(): KA.koy(pj, KA.kur(ID, "sel", 1.0, {"omur": dur - 1.3, "sonme": 0.7}), at, Vector3.FORWARD))
		KA.iz(pj, ID, at, Vector2.ONE * r * 2.15, dur + 4.0))
	pj.every(dur, 0.12, func(i, _k):
		if i > 3:
			for _n in 2:
				var q = at + Vector3(randf_range(-r, r), 0, randf_range(-r, r))
				KA.koy(pj, KA.kur(ID, "sicra", randf_range(0.7, 1.2)), pj.gp(q) + Vector3.UP * 0.05, Vector3.FORWARD)
		if i % 4 == 0:
			for e in pj.enemies_near(c, at, r):
				if pj.live(e):
					pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, "uramiame", 0.3, {"knock": 0.5, "kind": "light", "element": "suiton"})), Callable())
	Sfx.play("water", at, 0.7)


# ================================================================ Sensatsu Suishō
## Hedefin çevresinde 60 damla yoğuşur (3,5-5 m), her biri hedefe dönük ince su iğnesine uzar (0,6 sn); hepsi 0,15 sn'de merkeze
## saplanır, sivri kenarlı açık mavi su patlaması: 2,4 m içindekiler ağır yara alır, kanar.
static func sensatsu_suisho(pj, c: Node3D, t: Node3D) -> void:
	const ID := "sensatsu_suisho"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 22.0)
	var at = (tt.global_position + Vector3.UP) if tt else c.global_position + pj.fwd(c, t) * 8.0 + Vector3.UP
	var needles = []
	for i in 60:
		var dir = Vector3(randf_range(-1, 1), randf_range(-0.2, 1), randf_range(-1, 1)).normalized()
		var p = at + dir * randf_range(3.5, 5.0)
		var n := KA.kur(ID, "igne")
		n.t = -randf() * 0.1
		KA.koy(pj, n, p, at - p)
		needles.append(n)
	pj.after(0.6, func():
		for h in needles:
			if is_instance_valid(h):
				var tw = h.create_tween()
				tw.tween_property(h, "global_position", at, 0.15).set_ease(Tween.EASE_IN)
				tw.tween_callback(h.queue_free)
		pj.after(0.15, func():
			KA.koy(pj, KA.kur(ID, "patla"), at, pj.fwd(c, t) if is_instance_valid(c) else Vector3.FORWARD)
			KA.kor_at(pj, ID, at, 30, 0.8, {"yon": Vector3.UP, "ac": 180.0, "v0": 4.0, "v1": 8.0, "ya": 0.8, "boy": 0.3, "gy": -12.0})
			KA.iz(pj, ID, pj.gp(at), Vector2.ONE * 5.0, 5.0)
			pj.hit(c, at, 2.4, pj.inf(c, "sensatsu_suisho", 2.2, {"knock": 2.0, "kind": "heavy", "element": "suiton", "bleed": 6.0}))))
	Sfx.play("water", c.global_position, 1.5)
