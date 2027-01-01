extends RefCounted
## Bashōsen: Hi no Maki v2 (Katon rehberi kart 09): yelpaze kanatlarından ayrılan taraklı alev cephesi.
## Oynanış eskisiyle birebir (katon_fx_c._fan + katon_g9.bashosen): oyuncunun chakrasının %15'i emilir, meşguliyet 1.1, "slash_a";
## 0.35 sn'de cephe 4 m önde doğar, 2.4 sn'de 36 m ilerler; her 1/30 sn'de cephe dilimindeki (yarıçap 11.5, derinlik ±2.5) her düşman
## bir kez: hasar 1.6, yanma 6, savurma 12, kaldırma 5. Sarsıntı 0.7.
## Görsel: plan/blender/katon/v2/bashosen_hi_no_maki.py → data/fx_bashosen_hi_no_maki.bin. Kaynak yelpazenin hareketli kenarı: üç şerit
## kanat uçlarından çıkıp aynı yayda birleşir; cephe alçak hızlı ön kenar + geriye katlanan tarak dişleri + ağır arka kıvrımlar;
## zeminde sıcak tarak izi; sönerken son diş ince kül şeridine döner.

const ID := "bashosen_hi_no_maki"
const BOYA := {
	"tarak": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.4, 9.0), "kontrast": 1.7, "yirt": 0.62, "delik": 0.16, "kontur": 0.12}],
	"arka": [Vector3(0.13, 0.008, 0.03), Vector3(0.95, 0.09, 0.015), Vector3(2.1, 0.55, 0.03), Vector3(3.6, 2.1, 0.35), {"sik": Vector2(2.2, 7.0), "kontrast": 1.7, "yirt": 0.75, "delik": 0.34, "kontur": 0.14}],
	"kul": [Vector3(0.06, 0.045, 0.05), Vector3(0.22, 0.165, 0.14), Vector3(0.55, 0.42, 0.31), Vector3(0.8, 0.62, 0.45), {"sik": Vector2(3, 6), "kontrast": 1.1, "yirt": 0.65, "delik": 0.14, "kontur": 0.08}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var d: Vector3 = pj.fwd(c, t)
	var side: Vector3 = d.cross(Vector3.UP).normalized()
	var fan := _yelpaze(pj, c, v)
	# yelpaze savruluşu: kanat uçlarından üç şerit (0.1 sn), el ile birlikte gider
	pj.after(0.1, func():
		var c_l0: Node3D = __cw.get_ref()
		if pj.live(c_l0):
			_seritler(pj, c_l0, v, fan, d))
	pj.after(0.35, func():
		var c_l1: Node3D = __cw.get_ref()
		var start: Vector3 = pj.gp(c_l1.global_position + d * 4.0)
		var wall := _cephe(v, start, d)
		Sfx.play("fire", start, 0.6)
		Sfx.play("wind", start, 0.5, 0.7)
		pj.shake(0.7)
		# --- oynanış (eski kayıttan birebir)
		var hits = {}
		var wall_kutu := [wall]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(2.4, 1.0 / 30.0, func(i, k):
			var wall_can = VFX.canli(wall_kutu)
			var c_l2: Node3D = __cw.get_ref()
			if not is_instance_valid(wall_can):
				return
			var p = pj.gp(start + d * (k * 36.0))
			if i % 3 == 0:
				_kor(wall_can, p + side * randf_range(-10, 10) + Vector3.UP * 1.5, d)
				if i % 9 == 0:
					_tarak_izi(v, p - d * 1.5, d)
			for e in pj.enemies_near(c_l2, p + Vector3.UP, 11.5):
				var rel = e.global_position - p
				if absf(rel.dot(d)) < 2.5 and not hits.has(e):
					hits[e] = true
					pj.hit(c_l2, e.global_position + Vector3.UP, e.radius + 0.6, pj.inf(c_l2, ID, 1.6, {"element": "katon", "burn": 6.0, "knock": 12.0, "launch": 5.0, "kind": "heavy"}))
		, func():
			if is_instance_valid(wall):
				_son(v, wall, d)))


## Yelpaze elde (eski _fan oynanışı birebir: silah görünür, chakra emilir, meşguliyet, kol hareketi) + kenarında kıvılcım
static func _yelpaze(pj, c: Node3D, v: Dictionary) -> Node3D:
	var root := Node3D.new()
	var __rootw = O.zb(root)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var mi := MeshInstance3D.new()
	mi.mesh = CharacterModel.weapon_mesh("bashosen")
	mi.rotation_degrees = Vector3(-90, 0, 0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(mi)
	pj.after(0.2, func():
		var root_l0 = __rootw.get_ref()
		if is_instance_valid(root_l0):
			var k := O.kor(14, 0.5, Vector3(0, 0.5, 0), 90.0, 2.0, 5.0, true)
			O.sahne().add_child(k)
			k.global_position = root_l0.global_position + Vector3.UP * 0.8
			k.get_tree().create_timer(0.8).timeout.connect(k.queue_free))
	var md = c.get("model")
	var hidden = []
	if md and "weapons" in md:
		for w in md.weapons:
			if String(w.get("id", "")) == "bashosen" and is_instance_valid(w["node"]) and w["node"].visible:
				w["node"].visible = false
				hidden.append(w["node"])
	pj.after(1.9, func():
		for n in hidden:
			if is_instance_valid(n):
				n.visible = true)
	var ba = pj.bone_attach(c, "RightHand")
	var __baw = O.zb(ba)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if ba:
		ba.add_child(root)
		root.rotation_degrees = Vector3(-90, 0, 0)
	else:
		pj.scene_add(root, pj.hand_pos(c, true))
	root.scale = Vector3.ONE * 0.05
	var tw := root.create_tween()
	tw.tween_property(root, "scale", Vector3.ONE * 1.25, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(1.4)
	tw.tween_property(root, "scale", Vector3.ONE * 0.05, 0.25)
	tw.tween_callback(func():
		var ba_l2 = __baw.get_ref()
		var root_l2 = __rootw.get_ref()
		if is_instance_valid(ba_l2):
			ba_l2.queue_free()
		elif is_instance_valid(root_l2):
			root_l2.queue_free())
	if c is Player:
		c.chakra = maxf(0.0, c.chakra - c.max_chakra * 0.15)
		Combat.popup_text(c.global_position + Vector3.UP * 2.4, "Bashōsen chakranı emiyor!", Color(0.95, 0.85, 0.5))
	pj.busy(c, 1.1)
	pj.anim(c, "slash_a", 1.0)
	return root


## Üç şerit: kaynağı yelpazenin kendisi (her karede yelpazenin yerinden), 0.15 sn'de uzar, 0.45 sn'de cephede erir
static func _seritler(pj, c: Node3D, v: Dictionary, fan: Node3D, d: Vector3) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var s := Node3D.new()
	O.sahne().add_child(s)
	var m := O.mi(v, "serit", _boya("tarak"), {"akis": 5.0, "salinim": 0.18, "dalga": 0.06})
	s.add_child(m)
	var l := O.isik(s, 4.0, 9.0)
	if l:
		l.position = Vector3(0, 0.5, -1.5)
	var kaynak := func() -> Vector3:
		var c_l0: Node3D = __cw.get_ref()
		if is_instance_valid(fan):
			return fan.global_position
		return c_l0.global_position + Vector3.UP * 1.3 if is_instance_valid(c_l0) else s.global_position
	s.global_position = kaynak.call()
	s.look_at(s.global_position + d, Vector3.UP)
	O.surec(s, 0.5, func(x: float):
		s.global_position = s.global_position.lerp(kaynak.call(), 0.5)
		var u := clampf(x / 0.15, 0.0, 1.0)
		m.scale = Vector3(0.6 + 0.4 * u, 1.0, maxf(0.02, u * (2.0 - u)))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.2, 0.0, 1.0))
		if l:
			l.light_energy = 4.0 * (1.0 - x / 0.5))


## Cephe: alçak ön kenar + tarak dişleri (+ yakında arka kıvrımlar); her karede eski formülle ilerler
static func _cephe(v: Dictionary, start: Vector3, d: Vector3) -> Node3D:
	var w := Node3D.new()
	var __ww = O.zb(w)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	O.sahne().add_child(w)
	w.global_position = start
	w.look_at(start + d, Vector3.UP)
	var uzak := O.kamera_uzak(start)
	var F := _boya("tarak")
	var on := O.mi(v, "cephe", F, {"akis": 4.0, "salinim": 0.35, "dalga": 0.12})
	w.add_child(on)
	var arka: MeshInstance3D = null
	if uzak < 45.0:
		arka = O.mi(v, "kivrim", _boya("arka"), {"akis": 1.6, "salinim": 0.2, "dalga": 0.14, "isi": 0.7})
		w.add_child(arka)
	var l := O.isik(w, 6.0, 26.0)
	if l:
		l.position = Vector3(0, 3.5, 0)
	var isi: MeshInstance3D = null
	if uzak < 30.0:
		isi = MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(14, 6)
		isi.mesh = q
		isi.material_override = O.isi_mat()
		isi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		isi.position = Vector3(0, 3.0, 1.5)
		w.add_child(isi)
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("fire")
	a.unit_size = 12.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.8))
	a.pitch_scale = 0.6
	a.autoplay = true
	w.add_child(a)
	w.set_meta("t", 0.0)
	w.scale = Vector3(1.0, 0.1, 1.0)
	var tw := w.create_tween()
	tw.tween_method(func(x: float):
		var w_l0 = __ww.get_ref()
		if not is_instance_valid(w_l0):
			return
		# eski yürüyüş: start + d * min(t / 2.4, 1) * 36, zemine oturur
		w_l0.global_position = Game.jutsu_floor_at(start + d * (minf(x / 2.4, 1.0) * 36.0))
		var u := clampf(x / 0.25, 0.0, 1.0)
		var b := 1.0 + 0.12 * sin(u * PI) * (1.0 - u)   # doğuşta hafif taşma
		w_l0.scale = Vector3(1.0, maxf(0.1, u * b), 1.0)
		# alçak ön kenar hızlı, arka kıvrımlar ağır: kıvrımlar biraz geride kalır, nefes alır
		if arka:
			arka.position.z = 0.6 * sin(x * 3.1)
			arka.scale = Vector3(1.0, 0.9 + 0.1 * sin(x * 2.3), 1.0)
		on.set_instance_shader_parameter("isi", 1.0 - 0.25 * clampf((x - 1.6) / 0.8, 0.0, 1.0))
		if l:
			l.light_energy = 6.0 + 1.5 * sin(x * 17.0) * sin(x * 7.0), 0.0, 3.0, 3.0)
	return w


## Bitiş (eski bitir 0.4): dişler kesik kenarla erir, son diş ince kül şeridine döner
static func _son(v: Dictionary, w: Node3D, d: Vector3) -> void:
	var __ww = O.zb(w)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var tw := w.create_tween()
	var on: Array = []
	for ch in w.get_children():
		if ch is MeshInstance3D and ch.mesh is ArrayMesh:
			on.append(ch)
	tw.tween_method(func(x: float):
		var w_l0: Node3D = __ww.get_ref()
		for m in on:
			if is_instance_valid(m):
				m.set_instance_shader_parameter("sonum", x)
				m.set_instance_shader_parameter("isi", 0.75 - 0.5 * x)
		for ch in w_l0.get_children():
			if ch is OmniLight3D:
				ch.light_energy *= 0.85, 0.0, 1.0, 0.4)
	tw.tween_callback(w.queue_free)
	var kul := O.mi(v, "kul", _boya("kul"), {"akis": 0.6, "salinim": 0.05, "dalga": 0.05})
	O.sahne().add_child(kul)
	kul.global_position = w.global_position
	kul.look_at(w.global_position + d, Vector3.UP)
	kul.set_instance_shader_parameter("sonum", 0.6)
	O.surec(kul, 1.6, func(x: float):
		kul.global_position += Vector3.UP * 0.25 / 60.0
		kul.set_instance_shader_parameter("sonum", 1.0 - clampf(x / 0.3, 0.0, 1.0) * 0.6 if x < 0.3 else 0.4 + 0.6 * clampf((x - 0.5) / 1.1, 0.0, 1.0)))


static func _kor(wall: Node3D, p: Vector3, d: Vector3) -> void:
	var uzak := O.kamera_uzak(p)
	if uzak > 60.0:
		return
	var k := O.kor(10 if uzak < 25.0 else 5, 1.5, Vector3.UP + d * 0.6, 45.0, 2.0, 7.0, true)
	(k.process_material as ParticleProcessMaterial).gravity = Vector3(0, -5.0, 0)
	O.sahne().add_child(k)
	k.global_position = p
	k.get_tree().create_timer(1.0).timeout.connect(k.queue_free)


## Zeminde sıcak tarak izi (dişler ilerleme yönünde); suda buhar, kuru toprakta yanık
static func _tarak_izi(v: Dictionary, p: Vector3, d: Vector3) -> void:
	var wl := WaterWaves.surface_at(p, 6.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(p.x, wl, p.z), 4.0, "fire")
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("tarak")
	dc.size = Vector3(22.0, 3.0, 7.0)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = p + Vector3.UP * 0.5
	dc.look_at(dc.global_position - d, Vector3.UP)
	O.YI.ekle(p, 6.0, O.YI.YANIK, 10.0)
	var tw := dc.create_tween()
	tw.tween_interval(randf_range(7.0, 10.0))
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
