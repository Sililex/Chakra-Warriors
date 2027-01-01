extends RefCounted
## Fūton rehberi kart 076 · Senpō: Sumisan Rasenshuriken v2: Gyūki'nin mürekkebiyle örülen kara Rasenshuriken.
## Oynanış eskisiyle birebir (flow_fx.senpo_sumisan_rasenshuriken + _ink_burst): menzil 34, meşguliyet 1.0, "cast" 0.9; disk sağ elin 0.8 m
## üstünde 0.45 sn'de büyür; 0.55 sn'de atılır: hız 28, ömür 2.0, güdümlü, 0.2 hasar (knock 2, light); isabette sarsıntı 1.0, 0.15 sn sonra
## 9 kez 0.12 sn arayla 6 m kesme (8 * güç * 0.8, fuuton, knock 0.5), 6.5 m içindekiler 4 sn yavaş + 1.5 sn korku ("Mürekkep!").
## Görsel: plan/blender/futon/v2/senpo_sumisan_rasenshuriken.py → data/fx_senpo_sumisan_rasenshuriken.bin. Kalın kara mürekkep kanatları
## (iç kenarda mürekkep cepleri) + aralarında ince açık rüzgâr lifleri; uçuşta kanat uçlarından ince damlalar kopar, yere düşen damla küçük
## leke bırakır. İsabette yapışkan diller dışa kıvrılarak saçılır, yerde loblu lekeler yavaşlatma süresi boyunca kalır, sonra kurur.
## Koyu Bijūdama sürümünden (065) ayrımı: damla ve yüzey izi.

const ID := "senpo_sumisan_rasenshuriken"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const MUR := ["9AA6D8", "4A5384", "262A4E", "181B31", "10121F", "0A0B14"]
const DR := 1.3


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 34.0)
	pj.busy(c, 1.0)
	pj.anim(c, "cast", 0.9)
	var body := _disk(v)
	O.sahne().add_child(body)
	body.global_position = pj.hand_pos(c, true) + Vector3.UP * 0.8
	body.scale = Vector3.ONE * DR * 0.2
	# gecikmeli işlerde düğümler doğrudan yakalanmaz (silinmiş yakalama hatası): tutucu sözlük + is_instance_valid
	var h := {"c": c, "t": tt, "b": body}
	O.surec(body, 3.0, func(x: float):   # eski free_after(3.0): bırakılmazsa kendiliğinden söner
		var k := clampf(x / 0.45, 0.0, 1.0)
		var s := 1.0 + 2.70158 * pow(k - 1.0, 3.0) + 1.70158 * pow(k - 1.0, 2.0)   # geri taşan büyüme (TRANS_BACK)
		body.scale = Vector3.ONE * DR * lerpf(0.2, 1.0, s)
		_don(body, x))
	Sfx.play("th_ink", c.global_position, 0.8)
	pj.after(0.55, func():
		var cc = h["c"]
		var b = h["b"]
		if not is_instance_valid(cc) or not pj.live(cc):
			if is_instance_valid(b):
				b.queue_free()
			return
		if not is_instance_valid(b):
			return
		var from: Vector3 = b.global_position
		b.queue_free()
		var hedef = h["t"] if is_instance_valid(h["t"]) else null
		var b2 := _disk(v)
		b2.scale = Vector3.ONE * DR
		var bh := {"b": b2}
		var pr = pj.shot(cc, from, pj.aim_at(cc, hedef, from), 28.0, b2, pj.inf(cc, ID, 0.2, {"knock": 2.0, "kind": "light"}), hedef, false, 2.0, func(p, _h):
			var c2 = h["c"]
			if not is_instance_valid(c2):
				return
			_patla(pj, v, h, p, pj._mult_of(c2) * 0.8)
			for e in pj.enemies_near(c2, p, 6.5):
				pj.st(e, "slow", 4.0)
				pj.st(e, "fear", 1.5)   # mürekkep gözü kapatır: kısa panik
				Combat.popup_text(e.global_position + Vector3.UP * 2.3, "Mürekkep!", Color(0.6, 0.6, 0.7)))
		var yas := [0.55, 0.0]
		pr.on_tick = func(p, dt: float) -> void:
			var bd = bh["b"]
			if not is_instance_valid(bd):
				return
			yas[0] += dt
			yas[1] += dt
			_don(bd, yas[0])
			if yas[1] > 0.09 and O.kamera_uzak(p.global_position) < 45.0:
				yas[1] = 0.0
				var kn: Node3D = bd.get_node("e/kn")
				var a := kn.rotation.y + float(randi() % 4) * TAU / 4.0
				var uc: Vector3 = kn.global_transform * Vector3(cos(-a) * 0.95, 0.0, sin(-a) * 0.95)
				_damla(v, uc, p.vel * 0.35 + Vector3(randf_range(-1, 1), 1.0, randf_range(-1, 1)))
		Sfx.play("whoosh", from, 0.8))


static func _disk(v: Dictionary) -> Node3D:
	var d := Node3D.new()
	var e := Node3D.new()
	e.name = "e"
	e.rotation.x = 0.3
	d.add_child(e)
	var ck := O.mi(v, "cekirdek", O.kutle(MUR, 1.0), {"akis": 3.0, "dalga": 0.015})
	ck.name = "ck"
	e.add_child(ck)
	var kn := Node3D.new()
	kn.name = "kn"
	e.add_child(kn)
	kn.add_child(O.mi(v, "kanat", O.kutle(MUR, 1.0), {"akis": 2.5, "dalga": 0.012, "salinim": 0.01}))
	kn.add_child(O.mi(v, "lif", O.akim("R"), {"akis": 8.0, "bosluk": 0.3}))
	return d


## Dönüş mutlak zamanla; 10 rad/sn (kare başı 0.17 rad, dört katlı simetride ters dönme yok)
static func _don(d: Node3D, t: float) -> void:
	var kn: Node3D = d.get_node_or_null("e/kn")
	if kn:
		kn.rotation.y = -10.0 * t
	var ck: Node3D = d.get_node_or_null("e/ck")
	if ck:
		ck.rotation.y = -6.0 * t


## Uçan damla: yerçekimiyle düşer, yere değince küçük leke olur (her kare)
static func _damla(v: Dictionary, p: Vector3, hiz: Vector3) -> void:
	var m := O.mi(v, "damla", O.kutle(MUR, 1.0), {"akis": 2.0, "dalga": 0.0})
	O.sahne().add_child(m)
	m.global_position = p
	m.scale = Vector3.ONE * randf_range(0.14, 0.22)
	var st := {"v": hiz, "p": p, "yer": false, "t": 0.0}
	O.surec(m, 1.2, func(x: float):
		if st["yer"]:
			return
		var dt: float = x - float(st["t"])
		st["t"] = x
		st["v"] += Vector3(0, -14.0, 0) * dt
		st["p"] += st["v"] * dt
		m.global_position = st["p"]
		var vv: Vector3 = st["v"]
		if vv.length() > 0.5:
			m.look_at(m.global_position + vv, Vector3.UP if absf(vv.normalized().y) < 0.95 else Vector3.RIGHT)
		var g: Vector3 = FutonLib.floor_at(st["p"])
		if (st["p"] as Vector3).y <= g.y + 0.05:
			st["yer"] = true
			m.visible = false
			_lob(v, g, randf_range(0.18, 0.32), 2.5))


## Yere yapışan loblu leke: yayılır, süre boyunca kalır, kuruyup kesik kenarla erir
static func _lob(v: Dictionary, g: Vector3, r: float, omur: float) -> void:
	var m := O.mi(v, "lob", O.kutle(MUR, 1.0), {"akis": 0.6, "dalga": 0.0, "salinim": 0.0})
	O.sahne().add_child(m)
	m.global_position = g + Vector3.UP * 0.03
	m.rotation.y = randf() * TAU
	O.surec(m, omur + 0.6, func(x: float):
		var a := 1.0 - pow(1.0 - clampf(x / 0.18, 0.0, 1.0), 3.0)
		m.scale = Vector3(r, r * (1.0 - 0.5 * a), r) * (0.3 + 0.7 * a)
		m.set_instance_shader_parameter("sonum", clampf((x - omur) / 0.6, 0.0, 1.0)))


## İsabet: yapışkan diller saçılır + ortada kara kütle + yerde loblu lekeler; oyun etkisi eski _ink_burst ile aynı (9 kesme vuruşu)
static func _patla(pj, v: Dictionary, h: Dictionary, p: Vector3, m: float) -> void:
	var rad := 6.0
	var uzak := O.kamera_uzak(p)
	var g: Vector3 = FutonLib.floor_at(p)
	var yerde := p.y - g.y < 3.0
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var sc := O.mi(v, "sicrama", O.kutle(MUR, 1.0), {"akis": 2.0, "dalga": 0.03, "salinim": 0.05, "kivir": 0.0})
	kok.add_child(sc)
	var ck := O.mi(v, "cekirdek", O.kutle(MUR, 1.05), {"akis": 4.0, "dalga": 0.04})
	kok.add_child(ck)
	var sc2: MeshInstance3D = null
	if uzak < 50.0:
		sc2 = O.mi(v, "sicrama", O.kutle(MUR, 1.0), {"akis": 2.0, "dalga": 0.03, "salinim": 0.05})
		sc2.rotation = Vector3(PI, 0.4, 0.0)
		kok.add_child(sc2)
	O.surec(kok, 1.4, func(x: float):
		var a := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 3.0)
		var son := clampf((x - 0.9) / 0.5, 0.0, 1.0)
		sc.scale = Vector3.ONE * rad * lerpf(0.08, 0.75, a)
		sc.set_instance_shader_parameter("kivir", -0.4 * son)
		sc.set_instance_shader_parameter("sonum", son)
		ck.scale = Vector3.ONE * lerpf(1.2, 3.2, a) * (1.0 - son)
		ck.rotation.y = -8.0 * x
		if sc2:
			sc2.scale = Vector3.ONE * rad * lerpf(0.06, 0.55, a)
			sc2.set_instance_shader_parameter("sonum", son))
	if yerde:
		var n := 7 if uzak < 40.0 else 4
		for q in n:
			var an := randf() * TAU
			var at := g + Vector3(cos(an), 0.0, sin(an)) * randf_range(0.0, rad * 0.9)
			_lob(v, FutonLib.floor_at(at), randf_range(0.8, 2.0), 4.0 + randf() * 1.0)
		O.YI.ekle(g, rad, O.YI.RUZGAR, 1.2, Vector3.ZERO, 1.0)
	Sfx.play("wind", p, 0.6)
	Sfx.play("rasengan", p, 0.7)
	Sfx.play("th_ink", p, 0.6, 1.0)   # kalın şaplak
	pj.shake(1.0)
	var tk := Node3D.new()
	O.sahne().add_child(tk)
	var ht := tk.create_tween()
	ht.tween_interval(0.15)
	for i in 9:
		ht.tween_callback(func():
			var c2 = h["c"]
			if is_instance_valid(c2):
				Combat.hit_sphere(c2, p, rad, {"dmg": 8.0 * m, "element": "fuuton", "knock": 0.5, "kind": "light", "hitstop": 0.02}))
		ht.tween_interval(0.12)
	ht.tween_callback(tk.queue_free)
