extends RefCounted
## Raiton: Denji Kunai (Denji Hōkō) v2 (Raiton rehberi kart 070, palet J): iki elektromanyetik ray arasında hızlanan kunai; hattı deler.
## Oynanış eskisiyle birebir (raiton_g10.denji_hoko): meşguliyet 1.0, hedef 40 m; kunai (oyundaki kunai modeli) gövdenin 1.3 m yukarısı +
## 0.6 m önünden 0.45 sn'de 2.2 m ileri hızlanır (u²); 0.45 sn'de kunai ucundan nişan yönünde 40 m'lik alan vuruşu (genişlik 5, yükseklik 1.5,
## köken 1.3 m aşağı): hasar 2.8, savurma 16, savunma deler, duraklama 0.12; sarsıntı 0.6.
## Görsel: plan/blender/raiton/v2/kaminarimon_denji_hoko.py → data/fx_kaminarimon_denji_hoko.bin. Kunai ekseninin iki yanında paralel raylar;
## enine halkalar metalin ucuna doğru sıklaşarak kayar (kunai iki ray arasında görünür); atışta merkez ok 40 m ileri yürür, gerçek temaslarda
## ince kesik açılır, raylar arkadan söner.

const ID := "kaminarimon_denji_hoko"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")


static func _kunai() -> Node3D:   # oyundaki kunai modeli (kabza 0, namlu +Z) → kök -Z'ye bakan düğüm
	var n := Node3D.new()
	var mi := MeshInstance3D.new()
	mi.mesh = CharacterModel.bl_weapon_mesh("kunai")
	mi.rotation_degrees = Vector3(0, 180, 0)
	n.add_child(mi)
	return n


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 40.0)
	var d: Vector3 = pj.fwd(c, t)
	var base: Vector3 = c.global_position + Vector3.UP * 1.3 + d * 0.6
	var bas := Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT)
	var ku = _kunai()
	pj.get_tree().current_scene.add_child(ku)
	ku.global_position = base
	ku.look_at(base + d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT)
	O.surec(ku, 0.45, func(x: float):   # kunai raylar arasında hızlanır (her kare)
		var u := x / 0.45
		ku.global_position = base + d * (2.2 * u * u))
	var ray: Node3D = null
	if not v.is_empty():
		ray = _ray(v, base, bas)
	var rw: WeakRef = weakref(ray) if ray else null
	var tut := {"c": weakref(c), "tt": weakref(tt) if tt else null}   # geç işlev serbest düğüm yakalamaz
	pj.after(0.45, func():
		var cx = tut["c"].get_ref()
		var tx = tut["tt"].get_ref() if tut["tt"] else null
		if not pj.live(cx):
			return
		var from: Vector3 = base + d * 2.2
		var dd: Vector3 = pj.aim_at(cx, tx, from)
		var vurulan: Array = []
		for e in Combat.hit_zone(cx, from - Vector3.UP * 1.3, dd, 40.0, 5.0, 1.5, pj.inf(cx, ID, 2.8, {"knock": 16.0, "kind": "heavy", "element": "raiton", "pierce_guard": true, "hitstop": 0.12})):
			if e is Node3D:
				vurulan.append(e)
		if not v.is_empty():
			var rx = rw.get_ref() if rw else null
			if rx != null and is_instance_valid(rx):
				rx.set_meta("atis", true)
			_isin(v, from, dd, vurulan)
		pj.shake(0.6)
		Sfx.play("zap", from, 0.7, 1.0))
	Sfx.play("thunder", c.global_position, 1.6)


## Raylar (0.8 sn, eski ömür) + öne kayıp uca doğru sıklaşan enine halkalar; atışta raylar arkadan söner
static func _ray(v: Dictionary, base: Vector3, bas: Basis) -> Node3D:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_transform = Transform3D(bas, base)
	var J := O.simsek("J", 1.7)
	var rm := O.mi(v, "sert_ray", J, {"yuru": 0.0, "titre": 0.01, "sik": 18.0})
	kok.add_child(rm)
	var hs: Array = []
	for i in 6:
		var h := O.mi(v, "sert_halka", O.simsek("J", 1.9), {"titre": 0.008, "sik": 22.0})
		h.visible = false
		kok.add_child(h)
		hs.append(h)
	var l := O.isik(kok, 0.0, 5.0, Color(0.6, 0.85, 1.0))
	if l:
		l.position = Vector3(0, 0, -1.2)
	var son0 := [-1.0]
	O.surec(kok, 0.8, func(x: float):
		if kok.has_meta("atis") and float(son0[0]) < 0.0:
			son0[0] = x
		rm.set_instance_shader_parameter("yuru", clampf(x / 0.12, 0.0, 1.0) * 1.05)
		var a := clampf(x / 0.45, 0.0, 1.0)
		rm.set_instance_shader_parameter("guc", 0.6 + 0.4 * a)
		var s0: float = float(son0[0])
		var son := clampf((x - s0) / 0.3, 0.0, 1.0) if s0 >= 0.0 else clampf((x - 0.6) / 0.2, 0.0, 1.0)
		rm.set_instance_shader_parameter("sonum", son)
		# halka i, 0.06 sn arayla doğar ve 0.2 sn'de uca kayar; uç tarafta sıklaşır (u^0.5)
		for i in 6:
			var h: MeshInstance3D = hs[i]
			var u := (x - 0.06 * i) / 0.22
			h.visible = u >= 0.0 and u <= 1.0 and s0 < 0.0
			if h.visible:
				h.position = Vector3(0, 0, -(0.1 + 2.4 * sqrt(u)))
				h.scale = Vector3.ONE * (1.0 - 0.35 * u)
				h.rotation.z = x * 20.0 + i
		if l:
			l.light_energy = 2.5 * a * (1.0 - son))
	return kok


## Işın: 40 m, merkez ok 0.05 sn'de ileri yürür; temaslarda ince çapraz kesik
static func _isin(v: Dictionary, from: Vector3, dd: Vector3, vurulan: Array) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var bas := Basis.looking_at(dd, Vector3.UP if absf(dd.y) < 0.95 else Vector3.RIGHT)
	kok.global_transform = Transform3D(bas, from)
	var m := O.mi(v, "sert_isin", O.simsek("J", 1.9), {"yuru": 0.0, "titre": 0.012, "sik": 22.0})
	kok.add_child(m)
	var cm := O.mi(v, "sert_cikis", O.simsek("J", 1.9), {"yuru": 0.0, "titre": 0.03, "sik": 24.0})
	kok.add_child(cm)
	var l := O.isik(kok, 9.0, 16.0, Color(0.75, 0.92, 1.0))
	O.surec(kok, 0.55, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 1.02)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.18) / 0.37, 0.0, 1.0))
		cm.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 1.0) * 1.05)
		cm.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.2, 0.0, 1.0))
		if l:
			l.light_energy = 9.0 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))
	for e in vurulan:
		if not is_instance_valid(e):
			continue
		var hp: Vector3 = e.global_position + Vector3.UP * 1.0
		var s: float = clampf((hp - from).dot(dd), 0.5, 40.0)
		var ck := Node3D.new()
		O.sahne().add_child(ck)
		ck.global_transform = Transform3D(bas.rotated(dd, randf() * PI), from + dd * s)
		var km := O.mi(v, "sert_kesik", O.simsek("J", 2.0), {"yuru": 0.0, "titre": 0.01, "sik": 20.0})
		ck.add_child(km)
		var gec := 0.05 * s / 40.0
		O.surec(ck, 0.45 + gec, func(x: float):
			var u := x - gec
			km.visible = u >= 0.0
			km.set_instance_shader_parameter("yuru", clampf(u / 0.04, 0.0, 1.0) * 1.05)
			km.set_instance_shader_parameter("sonum", clampf((u - 0.1) / 0.35, 0.0, 1.0)))
