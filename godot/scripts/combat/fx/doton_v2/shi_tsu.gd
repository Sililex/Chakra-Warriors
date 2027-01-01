extends RefCounted
## Shī Tsū (C2 Doragon; kil ejder kendi tasarımımız, mekanik kanondan: güdümlü füze, kara mayın, intihar dalışı). Avuç ağzı kili çiğner; avuçtan fırlayan
## kil figür havada büyüyüp ejdere açılır (iskeletli Blender modeli plan/blender/deidara/c2_ejder.py → kil/c2_ejder.gd, 60 kare/sn
## klipler: dogus, fly, spit, kus, dive). Ejder kullananın yan-arka üstünde kanat çırparak onu izler, hedefe döner ve içindeki kil
## bitene dek saldırır (sayaç yok, kil miktarı belirler): ağzından beş güdümlü küçük kil ejder tükürür (aynı tasarımın küçüğü, hedefe
## kıvrılarak uçar; hasar 0.7 + 3.5 m 0.4), sonra hedefin çevresine altı kara mayın kusar (beyaz kil top, göz ağız delikleri; yere
## gömülür, 2.6 m'ye giren düşmanın altında patlar, 0.8; kullanan düşer ya da 70 m uzaklaşırsa ufalanır). Kili bitince "Katsu": içi
## kızarır, kanatlarını katlayıp hedefe dalar, baştan kuyruğa üç kubbeyle patlar (6.5 m, 1.6). Kullanan düşerse ejder ufalanır.
## Yapay zekâ da aynı (c hangi savaşçıysa). Patlama kubbesi / parçalar / duman / halka bu tekniğin kendi modelinden (data/fx_shi_tsu.bin).

const ID := "shi_tsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const KO := preload("res://scripts/combat/fx/doton_v2/kil_ortak.gd")
const C2 := preload("res://scripts/combat/fx/kil/c2_ejder.gd")
const OLCEK := 0.62                  # 12.4 m ejder
const FUZE := 5
const MAYIN := 6


static func _crack_zone(g: Vector3, size: float, dur := 6.0) -> void:
	if size >= 1.5:
		GroundFX.add(g, "cracked", size * 0.6, clampf(dur, 3.0, 5.0))


static func _blast_side(pj, pos: Vector3, s: float) -> void:
	var g: Vector3 = pj.gp(pos)
	if pos.y - g.y < 3.5 * s:
		_crack_zone(g, 4.5 * s, 8.0)
	pj.shake(0.6 * s)
	Sfx.play("boom", pos)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.2)
	var fd: Vector3 = c.face_dir()
	var side := fd.cross(Vector3.UP).normalized()
	var ofs := fd * 4.0 + side * 7.0 + Vector3.UP * 4.8                                       # kullananın ön-yan üstü: arkadan bakan kamerada görünür
	var dr: Node3D = C2.yap(0.03, "dogus")
	O.sahne().add_child(dr)
	var p0: Vector3 = c.global_position + Vector3.UP * 1.5 + fd * 0.6                         # avuçtan fırlayan kil figür
	dr.global_position = p0
	dr.look_at(p0 + fd, Vector3.UP)
	var tw := dr.create_tween()
	tw.tween_property(dr, "global_position", c.global_position + ofs, 0.55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(dr, "scale", Vector3.ONE * OLCEK, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	Sfx.play("roar", c.global_position + ofs, 1.3)
	var kc := [c]
	var kd := [dr]
	var ht := [pj.tg(c, t, 30.0)]
	var S := {"son": 0.0, "fuze": 0, "mayin": 0, "faz": "dogus", "f0": 0.0, "dal": Vector3.ZERO, "v": Vector3.ZERO, "bit": false}
	var tm := dr.create_tween()
	tm.tween_method(func(el: float):
		var x: Node3D = VFX.canli(kd)
		if x == null or S["bit"]:
			return
		var dt: float = el - float(S["son"])
		S["son"] = el
		var y: Node3D = VFX.canli(kc)
		if not pj.live(y):                                                                  # kullanan düştü: kil ufalanır
			S["bit"] = true
			_ufalan(v, x)
			return
		var hd = ht[0]
		if not pj.live(hd) or hd.global_position.distance_to(y.global_position) > 34.0:
			hd = pj.tg(y, null, 30.0)
			ht[0] = hd
		var hp: Vector3 = hd.global_position if pj.live(hd) else y.global_position + y.face_dir() * 18.0
		if S["faz"] == "dal":                                                               # Katsu: hedefe dalış
			var dv: Vector3 = (S["dal"] as Vector3) - x.global_position
			var hv: Vector3 = (S["v"] as Vector3).lerp(dv.normalized() * 34.0, 1.0 - exp(-dt * 4.0))
			S["v"] = hv
			x.global_position += hv * dt
			if hv.length() > 0.5:
				x.look_at(x.global_position + hv, Vector3.UP)
			if dv.length() < 2.2 or el - float(S["f0"]) > 2.2 or x.global_position.y < pj.gp(x.global_position).y + 0.6:
				S["bit"] = true
				var at: Vector3 = x.global_position
				_kendini_patlat(pj, v, x, at)
				pj.hit(y, at, 6.5, pj.inf(y, ID, 1.6, {"knock": 16.0, "launch": 6.0, "kind": "heavy", "element": "bakuton"}))
				x.queue_free()
			return
		var goal: Vector3 = y.global_position + ofs + Vector3.UP * 0.4 * sin(el * 1.7)              # izler, hafif salınır
		if el > 0.6:
			x.global_position = x.global_position.lerp(goal, 1.0 - exp(-dt * 1.6))
		var bak: Vector3 = hp - x.global_position
		bak.y = 0.0
		if bak.length() > 0.5 and el > 0.6:
			var b0: Basis = x.global_basis.orthonormalized()
			var b1: Basis = Basis.looking_at(bak.normalized(), Vector3.UP)
			x.global_basis = b0.slerp(b1, 1.0 - exp(-dt * 2.5)).scaled(Vector3.ONE * x.scale.x)
		if el > 1.0 and S["faz"] == "dogus":
			S["faz"] = "fuze"
			S["f0"] = el
			x.call("oynat", "fly", 0.3)
		if S["faz"] == "fuze" and el - float(S["f0"]) > 0.2 + 1.0 * int(S["fuze"]):
			S["fuze"] += 1
			x.call("bir_kez", "spit", "fly", 0.15)
			pj.after(0.4, func(): _fuze(pj, v, kc, kd, ht))
			if int(S["fuze"]) >= FUZE:
				S["faz"] = "mayin_bekle"
				S["f0"] = el
		if S["faz"] == "mayin_bekle" and el - float(S["f0"]) > 1.3:
			S["faz"] = "mayin"
			S["f0"] = el
			x.call("bir_kez", "kus", "fly", 0.2)
		if S["faz"] == "mayin" and int(S["mayin"]) < MAYIN and el - float(S["f0"]) > 0.5 + 0.3 * int(S["mayin"]):
			S["mayin"] += 1
			var to: Vector3 = hp + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized() * randf_range(1.5, 6.0)
			_mayin(pj, v, y, x.call("agiz"), to)
		if S["faz"] == "mayin" and el - float(S["f0"]) > 2.6:
			S["faz"] = "dal"
			S["f0"] = el
			S["dal"] = hp + Vector3.UP * 0.6
			S["v"] = (x.call("ileri") as Vector3) * 8.0
			x.call("oynat", "dive", 0.25)
			x.create_tween().tween_method(func(k: float): if is_instance_valid(x): x.call("kizar", k), 0.0, 1.0, 1.0)
			Sfx.play("whoosh", x.global_position, 0.7), 0.0, 40.0, 40.0)
	tm.tween_callback(func():
		var x = VFX.canli(kd)
		if x != null and not S["bit"]:
			_ufalan(v, x))


## Ağızdan güdümlü küçük kil ejder (aynı tasarım, 2.4 m): hedefe kıvrılarak uçar, çarpınca orta patlama
static func _fuze(pj, v: Dictionary, kc: Array, kd: Array, ht: Array) -> void:
	var x = VFX.canli(kd)
	var c = VFX.canli(kc)
	if x == null or not pj.live(c):
		return
	var from: Vector3 = x.call("agiz")
	var tt = ht[0] if pj.live(ht[0]) else null
	var fig: Node3D = C2.yap(0.02, "fly", true)
	fig.call("oynat", "fly", 0.0, 2.4)
	var yon: Vector3 = pj.aim_at(c, tt, from) if tt else ((x.call("ileri") as Vector3) - Vector3.UP * 0.5).normalized()
	var pr = pj.shot(c, from, yon, 20.0, fig, pj.inf(c, ID, 0.7, {"knock": 12.0, "launch": 4.0, "kind": "heavy", "element": "bakuton"}), tt, false, 3.0, func(p, _h):
		_isabet(pj, v, p)
		var c2 = VFX.canli(kc)
		if c2 != null:
			pj.hit(c2, p, 3.5, pj.inf(c2, ID, 0.4, {"knock": 8.0, "kind": "heavy", "element": "bakuton"})))
	pr.homing_turn = 3.5
	fig.create_tween().tween_property(fig, "scale", Vector3.ONE * 0.12, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var yas := [randf() * 3.0]
	var fk := [fig]
	pr.on_tick = func(_p, dt: float) -> void:
		var f = VFX.canli(fk)
		yas[0] += dt
		if f != null:
			f.rotation.z = sin(yas[0] * 7.0) * 0.30
	Sfx.play("pop", from, 0.8, 0.5)


## C2 kara mayını (kil/c2_ejder.gd mayin): yaklaşan düşmanın altında bu tekniğin kendi kubbesiyle patlar
static func _mayin(pj, v: Dictionary, c: Node3D, from: Vector3, to: Vector3) -> void:
	var kc := [c]
	C2.mayin(pj, c, from, to, func(g: Vector3):
		_isabet(pj, v, g + Vector3.UP * 0.5)
		var y = VFX.canli(kc)
		if y != null:
			pj.hit(y, g + Vector3.UP, 3.8, pj.inf(y, ID, 0.8, {"knock": 12.0, "launch": 4.0, "kind": "heavy", "element": "bakuton"})))


## Ejder ufalanır (kullanan düştü): kil dağılır, iri kil parçaları dökülür
static func _ufalan(v: Dictionary, x: Node3D) -> void:
	if not is_instance_valid(x):
		return
	var tw := x.create_tween()
	tw.tween_method(func(k: float): if is_instance_valid(x): x.call("sonum", k), 0.0, 1.0, 1.2)
	tw.tween_callback(x.queue_free)
	_parcalar(v, x.global_position, 6, 4.0, 0.9, 1.6)


static func _kubbe(v: Dictionary, p: Vector3, R: float, sure: float, isik: float) -> void:
	var pt := O.mi(v, "pat", KO.patlama(), {"dalga": 0.12, "isi": 1.0}, false)
	O.sahne().add_child(pt)
	pt.global_position = p
	pt.rotation = Vector3(randf_range(-0.3, 0.3), randf() * TAU, randf_range(-0.3, 0.3))
	var l = O.isik(pt, isik, R * 6.0, Color(1.0, 0.88, 0.62)) if isik > 0.0 else null
	O.surec(pt, sure, func(x: float):
		var u := x / sure
		var buyu := 1.0 - pow(1.0 - clampf(u / 0.18, 0.0, 1.0), 3.0)
		pt.scale = Vector3.ONE * R * (0.15 + 0.85 * buyu + 0.1 * u)
		pt.global_position = p + Vector3.UP * 0.4 * R * u
		pt.set_instance_shader_parameter("isi", 1.0 - clampf((u - 0.15) / 0.5, 0.0, 1.0))
		pt.set_instance_shader_parameter("sonum", clampf((u - 0.5) / 0.5, 0.0, 1.0))
		if l:
			l.light_energy = isik * (1.0 - clampf(u / 0.6, 0.0, 1.0)))


static func _parcalar(v: Dictionary, p: Vector3, n: int, hiz0: float, olcek: float, omur: float) -> void:
	for i in n:
		var m := O.mi(v, "parca%d" % (i % 3), KO.kil(), {"kizar": 1.0})
		O.sahne().add_child(m)
		var dv := Vector3(randf_range(-1, 1), randf_range(-0.2, 1.0), randf_range(-1, 1)).normalized()
		m.global_position = p + dv * 0.4
		m.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		m.scale = Vector3.ONE * olcek * randf_range(0.7, 1.3)
		var hiz := [dv * hiz0 * randf_range(0.6, 1.1)]
		var don := Vector3(randf_range(-6, 6), randf_range(-6, 6), randf_range(-6, 6))
		var on := [0.0]
		O.surec(m, omur, func(x: float):
			var dt: float = x - float(on[0])
			on[0] = x
			hiz[0].y -= 16.0 * dt
			var q: Vector3 = m.global_position + hiz[0] * dt
			m.global_position = q
			m.rotation += don * dt
			m.set_instance_shader_parameter("kizar", 1.0 - clampf(x / 0.5, 0.0, 1.0))
			m.set_instance_shader_parameter("sonum", clampf((x - omur + 0.4) / 0.4, 0.0, 1.0)))


static func _duman(v: Dictionary, p: Vector3, n: int, boy: float, yay: float, gec: float) -> void:
	for k in n:
		var dm := O.mi(v, "duman", KO.duman())
		O.sahne().add_child(dm)
		dm.visible = false
		var a := k * TAU / n + randf() * 0.6
		var off := Vector3(cos(a), randf_range(0.0, 0.4), sin(a))
		var dp := p + off * yay
		O.surec(dm, 2.0 + gec, func(x: float):
			var u := clampf((x - gec) / 2.0, 0.0, 1.0)
			dm.visible = x > gec
			dm.scale = Vector3.ONE * boy * (0.7 + 0.6 * u)
			dm.global_position = dp + (off * 1.5 + Vector3.UP * 1.2) * u
			dm.set_instance_shader_parameter("sonum", u * u))


## Füze çarpması: kubbe, yerdeyse halka + yanık, kabuk parçaları, gri topak (oyun tarafı eski s 2.8)
static func _isabet(pj, v: Dictionary, p: Vector3) -> void:
	var uzak := O.kamera_uzak(p)
	_kubbe(v, p, clampf(uzak - 6.0, 0.6, 2.2), 0.8, 6.0)
	if uzak < 45.0:
		_parcalar(v, p, 5, 10.0, 0.5, 1.2)
		_duman(v, p, 2, 0.9, 1.2, 0.2)
	var yer: float = pj.gp(p).y
	if p.y - yer < 2.5:
		var h := O.mi(v, "halka", KO.patlama(), {"dalga": 0.03, "isi": 0.8}, false)
		O.sahne().add_child(h)
		h.global_position = Vector3(p.x, yer + 0.12, p.z)
		O.surec(h, 0.6, func(x: float):
			var u := 1.0 - pow(1.0 - clampf(x / 0.55, 0.0, 1.0), 2.0)
			h.scale = Vector3(0.8 + 3.7 * u, 1.0, 0.8 + 3.7 * u)
			h.set_instance_shader_parameter("isi", 0.8 * (1.0 - u))
			h.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.3, 0.0, 1.0)))
		O.YI.ekle(Vector3(p.x, yer, p.z), 3.2, O.YI.YANIK, 8.0)
		_kurum(v, Vector3(p.x, yer, p.z), 6.0)
	_blast_side(pj, p, 2.8)


## Kendini patlatma: baş → gövde → kuyruk üç kubbe, kalın kabuk parçaları, geniş gri topaklar (oyun tarafı eski konumda s 4.5)
static func _kendini_patlat(pj, v: Dictionary, dr: Node3D, side_at: Vector3) -> void:
	if not is_instance_valid(dr):
		return
	var pos: Vector3 = dr.call("kemik", "govde").origin
	var pts := [dr.call("kemik", "bas").origin, pos, dr.call("kemik", "t6").origin]           # baş → gövde → kuyruk
	var uzak := O.kamera_uzak(pos)
	for i in 3:
		var p: Vector3 = pts[i]
		var R := clampf(O.kamera_uzak(p) - 6.0, 0.8, 3.8 - i * 0.6)
		var bir := func():
			_kubbe(v, p, R, 1.4, 12.0 if i == 1 else 0.0)
			if uzak < 60.0:
				_parcalar(v, p, 5, 13.0, 1.2, 1.8)
		if i == 0:
			bir.call()
		else:
			O.sahne().get_tree().create_timer(i * 0.07).timeout.connect(bir)
	if uzak < 80.0:
		_duman(v, pos, 4, 2.2, 3.0, 0.25)
	_blast_side(pj, side_at, 4.5)


static func _kurum(v: Dictionary, g: Vector3, boy: float) -> void:
	var tex: Variant = (v.get("t", {}) as Dictionary).get("kurum")
	if tex == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tex
	dc.size = Vector3(boy, 2.5, boy)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = g + Vector3.UP * 0.5
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(7.0)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
