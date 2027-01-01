extends RefCounted
## Raiton: Jibashi v2 (Raiton rehberi kart 055, palet E): sık örgülü kesintisiz elektrik demeti.
## Oynanış eskisiyle birebir (raiton_g11.jibashi): meşguliyet 1.3, menzil 22; 1.0 sn boyunca 0.06 sn adım, 4. adımdan (0.24 sn) sonra;
## her 3. adımda sağ elden nişan yönünde 20 m / ±6° / 3 m yükseklik bölge vuruşu hasar 0.3 (knock 4, light, stun 0.3);
## 14. adımda yere yakın üç noktaya yanık. Yön her adımda el + nişandan.
## Görsel: plan/blender/raiton/v2/raiton_jibashi.py → data/fx_raiton_jibashi.bin. Hazırlık: avuca sıkışan beş kısa kol (0.3 sn).
## Demet: 5 m'lik dilimler (en çok 4 = 20 m); orta hatta sabit omurga, iki dış lif eksen çevresinde dönerek ileri akar. Demet duvar / yerde
## kısalırsa dilim sayısı azalır (damar sıkışmaz). Uçta ve vurulan hedefte genişlemeyen dar kıvılcım demeti. Kesintisiz yüksek cızırtı.
## Kök eli, uç dünyayı her karede izler (60+ FPS).

const ID := "raiton_jibashi"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const H := preload("res://scripts/combat/fx/raiton_v2/_r51_yardim.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.3)
	var tt = pj.tg(c, t, 22.0)
	_topla(pj, v, c, 0.3)
	var cw: WeakRef = weakref(c)
	var tw = weakref(tt) if tt else null
	var stt := {"k": null}
	pj.every(1.0, 0.06, func(i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc) or i < 4:
			return
		var from: Vector3 = pj.hand_pos(cc, true)
		var x = tw.get_ref() if tw else null
		var d: Vector3 = pj.aim_at(cc, x if x != null and is_instance_valid(x) else null, from)
		if stt["k"] == null:   # elden 20 m açılan demet (eski kütle ömrü 0.74 + 0.12 sönme)
			stt["k"] = weakref(_demet(pj, v, cc, tw))
		if i == 14:
			for q in 3:
				var p: Vector3 = from + d * (5.0 + q * 6.0)
				if p.y - Game.jutsu_floor_at(p).y < 3.0:
					var g: Vector3 = pj.gp(p)
					H.iz(v, "yanik", g, Vector2(2.0, 2.0 / 0.45) * (1.0 + q * 0.4) * VFX.yog, 7.0, d)
					O.YI.ekle(g, 1.2 * (1.0 + q * 0.4), O.YI.YANIK, 7.0)
		if i % 3 == 0:
			for e in Combat.hit_zone(cc, cc.global_position, d, 20.0, 6.0, 3.0, pj.inf(cc, ID, 0.3, {"knock": 4.0, "kind": "light", "element": "raiton", "stun": 0.3})):
				if e is Node3D and i % 6 == 0:
					_isabet(v, e, d), Callable())
	Sfx.play("thunder", c.global_position, 0.9)


## Hazırlık: avuca sıkışan kollar (dıştan içe yürür), sağ eli izler
static func _topla(pj, v: Dictionary, c: Node3D, sn: float) -> void:
	if O.kamera_uzak(c.global_position) > 40.0:
		return
	var m := O.mi(v, "sert_topla", O.simsek("E", 1.8), {"titre": 0.02, "sik": 26.0, "yuru": 0.0})
	O.sahne().add_child(m)
	var cw: WeakRef = weakref(c)
	O.surec(m, sn + 0.1, func(x: float):
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx):
			m.visible = false
			return
		var fd: Vector3 = cx.face_dir()
		m.global_transform = Transform3D(Basis.looking_at(fd, Vector3.UP), pj.live_hand(cx, true))
		m.set_instance_shader_parameter("yuru", clampf(x / sn * 1.1, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - sn) / 0.1, 0.0, 1.0)))
	Sfx.play("rai_eda_topla", c.global_position, 1.3, 0.5)


## Demet: 0.74 sn tam, 0.12 sn sönme; her karede el + nişan + duvar / yer kesmesi
static func _demet(pj, v: Dictionary, c: Node3D, tw) -> Node3D:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.top_level = true
	var E := O.simsek("E", 1.9)
	var dil: Array = []
	for k in 4:
		var dn := Node3D.new()
		dn.position = Vector3(0, 0, -5.0 * k)
		kok.add_child(dn)
		var om := O.mi(v, "sert_omurga%d" % (k % 2), E, {"titre": 0.05, "sik": 14.0, "yuru": 0.0})
		var lf := O.mi(v, "sert_lif", E, {"titre": 0.03, "sik": 22.0, "guc": 0.8, "yuru": 0.0})
		var ic := O.mi(v, "sert_ince", E, {"titre": 0.04, "sik": 30.0, "guc": 0.7})
		lf.name = "lif"
		dn.add_child(om)
		dn.add_child(lf)
		dn.add_child(ic)
		dil.append(dn)
	var uc := O.mi(v, "sert_demet", O.simsek("E", 2.1), {"titre": 0.02, "sik": 34.0})
	kok.add_child(uc)
	var l := O.isik(kok, 3.0, 8.0)
	H.dongu(kok, "chidori", 0.55, 1.35)
	var cw: WeakRef = weakref(c)
	var bas := {"L": 20.0}
	O.surec(kok, 0.86, func(x: float):
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc) or not pj.live(cc):
			kok.visible = false
			return
		var from: Vector3 = pj.live_hand(cc, true)
		var hx = tw.get_ref() if tw else null
		var d: Vector3 = pj.aim_at(cc, hx if hx != null and is_instance_valid(hx) else null, from)
		# görsel kesme: araziye / katı yapıya çarparsa demet orada biter (vuruş bölgesi değişmez)
		var L := 20.0
		var ds = cc.get_world_3d().direct_space_state if cc.is_inside_tree() else null
		if ds:
			var q := PhysicsRayQueryParameters3D.create(from, from + d * 20.0, 1)
			if cc is CollisionObject3D:
				q.exclude = [(cc as CollisionObject3D).get_rid()]
			var h: Dictionary = ds.intersect_ray(q)
			if not h.is_empty() and not ((h["collider"] as Object) is CharacterBody3D):
				L = maxf(1.0, from.distance_to(h["position"]))
		bas["L"] = lerpf(float(bas["L"]), L, 0.5)
		L = float(bas["L"])
		kok.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT), from)
		var ac := clampf(x / 0.08, 0.0, 1.0)   # açılış: ilk karelerde ileri uzar
		var son := clampf((x - 0.74) / 0.12, 0.0, 1.0)
		var Lg := L * (0.25 + 0.75 * ac)
		for k in 4:
			var dn: Node3D = dil[k]
			var kalan := Lg - 5.0 * k
			dn.visible = kalan > 0.05
			if dn.visible:
				dn.scale = Vector3(1, 1, clampf(kalan / 5.0, 0.05, 1.0))
				var lf: Node3D = dn.get_node("lif")
				lf.rotation.z = -x * 14.0 + k * 1.3   # sarmal döndükçe lifler ileri akar
				for mm in dn.get_children():
					(mm as MeshInstance3D).set_instance_shader_parameter("sonum", son)
					(mm as MeshInstance3D).set_instance_shader_parameter("yuru", 2.0)
		uc.position = Vector3(0, 0, -Lg)
		uc.set_instance_shader_parameter("sonum", son)
		uc.scale = Vector3.ONE * (0.85 + 0.15 * sin(x * 50.0))
		if l:
			l.light_energy = 3.0 * (1.0 - son))
	return kok


## Vurulan hedefte dar kıvılcım demeti (genişlemez), 0.4 sn
static func _isabet(v: Dictionary, e: Node3D, d: Vector3) -> void:
	if not is_instance_valid(e) or O.kamera_uzak(e.global_position) > 45.0:
		return
	var b = e.get("height")
	var m := O.mi(v, "sert_demet", O.simsek("E", 2.0), {"titre": 0.02, "sik": 34.0})
	e.add_child(m)
	m.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT), e.global_position + Vector3.UP * (float(b) if b != null else 1.75) * 0.6)
	H.cak(m, 0.0, 0.25, 0.15)
