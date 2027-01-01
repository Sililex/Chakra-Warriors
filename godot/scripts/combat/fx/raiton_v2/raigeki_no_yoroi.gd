extends RefCounted
## Raigeki no Yoroi v2 (Raiton rehberi kart 076, palet A): giriş — göğüs ve sırtı kapatan yatık şeritler örülür; sürdürme — bedene yakın kısa
## yaylar, omuz ve önkol dış kenarlarında daha kalın hatlar (önkol kemiği boyunca); karşı darbe — yakına gelen rakibin olduğu yandaki gövde
## yüzeyinden akım saldırgana geri yürür (yalnız yakın; uzak saldırıda sahte karşı darbe yok); çıkış — 12 sn sonunda yukarıdan çözülür.
## Yenilemede ikinci örtü üretilmez. Görsel: plan/blender/raiton/v2/raigeki_no_yoroi.py → data/fx_raigeki_no_yoroi.bin
## Oynanış eskisiyle birebir (raiton_g5.raigeki_no_yoroi): meşguliyet 0.5, 12 sn zırh 0.75 (oyuncu Buffs, yapay zekâ add_buff),
## 12 sn boyunca her 0.3 sn'de 1.8 m içindeki rakibe hasar 0.2 (geri itme 10 dışa, ağır, felç 0.5).

const ID := "raigeki_no_yoroi"
const R := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const RENK := Color(0.55, 0.8, 1.0)
const META := "rgy_v2"


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := R.yukle(ID)
	if c is Player:
		Buffs.add("raigeki_no_yoroi", 12.0, {"armor": 0.75})
	elif c.has_method("add_buff"):   # yapay zekâ da aynı zırhı alır
		c.add_buff("raigeki_no_yoroi", 12.0, {"armor": 0.75})
	LazyFx.g("ModlarV3").izle(pj, c, ID, "rgk", "rai", 12.0)   # görünüş 2026-12-31: Blender modu
	var cw: WeakRef = weakref(c)
	pj.every(12.0, 0.3, func(_i, _k):
		var cx = cw.get_ref()
		if cx == null or not pj.live(cx):
			return
		for e in pj.enemies_near(cx, cx.global_position, 1.8):
			if pj.live(e):
				var vv: Vector3 = e.global_position - cx.global_position
				vv.y = 0
				_geri(v, cx, e)
				pj.hit(cx, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(cx, ID, 0.2, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.5, "dir": vv.normalized()})), Callable())
	Sfx.play("chidori", c.global_position, 1.0)


## Ayakta kısa kıvılcım halkası ve çimen basıncı (giriş anı)
static func _yer(c: Node3D) -> void:
	var g: Vector3 = Game.jutsu_floor_at(c.global_position)
	R.YI.ekle(g, 2.2, R.YI.RUZGAR, 0.5, Vector3.ZERO, 0.8)
	if R.kamera_uzak(g) < 35.0:
		var k := R.kivilcim(10, 0.5, Vector3.UP, 80.0, 1.5, 4.0, ["CBF9FF", "4FAFFF"])
		R.sahne().add_child(k)
		k.global_position = g + Vector3.UP * 0.1
		k.get_tree().create_timer(0.6).timeout.connect(k.queue_free)


static func _zirh(pj, c: Node3D, v: Dictionary) -> void:
	var eski = c.get_meta(META) if c.has_meta(META) else null
	if eski != null and is_instance_valid(eski):
		eski.set_meta("say", int(eski.get_meta("say", 1)) + 1)
		return
	var boy := (float(c.get("height")) if c.get("height") != null else 1.75) / 1.75
	var A := R.simsek("A", 1.5)
	var kat := Node3D.new()
	kat.name = "RaigekiNoYoroi"
	kat.set_meta("say", 1)
	c.add_child(kat)
	c.set_meta(META, kat)
	var ekler: Array = []
	var parca: Array = []
	var gogus = pj.bone_attach(c, "UpperChest")
	var tut := Node3D.new()
	if gogus:
		gogus.add_child(tut)
		ekler.append(gogus)
	else:
		kat.add_child(tut)
		tut.position = Vector3.UP * 1.3 * boy
	var sr := R.mi(v, "serit", A, {"yuru": 0.0, "titre": 0.01, "sik": 16.0})
	var yy := R.mi(v, "yay", A, {"titre": 0.012, "sik": 26.0, "sonum": 1.0})
	tut.add_child(sr)
	tut.add_child(yy)
	parca.append_array([sr, yy])
	# omuz ve önkol: [üst kol eki, alt kol eki, el eki, yan]
	var kollar: Array = []
	for yan in [1.0, -1.0]:
		var ad := "Right" if yan > 0.0 else "Left"
		var ust = pj.bone_attach(c, ad + "UpperArm")
		var alt = pj.bone_attach(c, ad + "LowerArm")
		var el = pj.bone_attach(c, ad + "Hand")
		for b in [ust, alt, el]:
			if b:
				ekler.append(b)
		if ust == null or alt == null or el == null:
			continue
		var om := R.mi(v, "omuz", A, {"titre": 0.01, "sik": 20.0, "sonum": 1.0})
		var kl := R.mi(v, "kol", A, {"titre": 0.012, "sik": 22.0, "sonum": 1.0})
		om.top_level = true
		kl.top_level = true
		kat.add_child(om)
		kat.add_child(kl)
		parca.append_array([om, kl])
		kollar.append([ust, alt, el, yan, om, kl])
	kat.set_meta("parca", parca)
	kat.set_meta("ekler", ekler)
	var isik := OmniLight3D.new()
	isik.light_color = RENK
	isik.light_energy = 1.0
	isik.omni_range = 4.0
	isik.shadow_enabled = false
	isik.position = Vector3.UP * 1.2
	kat.add_child(isik)
	Sfx.play("charge", c.global_position, 0.6, 0.4)
	var cw: WeakRef = weakref(c)
	var t0 := Time.get_ticks_msec()
	var h := {"tut": tut, "sr": sr, "yy": yy}   # kemik ekleri model yenilenince silinebilir: işlev düğümü doğrudan yakalamaz
	var tw := Game.safe_loops(kat.create_tween())
	tw.tween_method(func(_x: float):
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc) or not kat.is_inside_tree() or kat.has_meta("bitiyor"):
			return
		var t := (Time.get_ticks_msec() - t0) / 1000.0
		var fd: Vector3 = cc.face_dir() if cc.has_method("face_dir") else -cc.global_basis.z
		fd.y = 0.0
		var yb := Basis.looking_at(fd.normalized() if fd.length() > 0.1 else Vector3.FORWARD, Vector3.UP)
		if is_instance_valid(h["tut"]) and is_instance_valid(h["sr"]) and is_instance_valid(h["yy"]):
			h["tut"].global_basis = yb * Basis.from_scale(Vector3.ONE * boy)
			# giriş: şeritler 0-0.35 sn örülür, yaylar 0.3 sn'den sonra; omuz / önkol 0.35 sn'den sonra
			h["sr"].set_instance_shader_parameter("yuru", clampf(t / 0.35, 0.0, 1.0) * 1.05)
			h["yy"].set_instance_shader_parameter("sonum", 1.0 - clampf((t - 0.3) / 0.2, 0.0, 1.0))
		for e in kollar:
			if not (is_instance_valid(e[0]) and is_instance_valid(e[1]) and is_instance_valid(e[2]) and is_instance_valid(e[4]) and is_instance_valid(e[5])):
				continue
			var ust: Node3D = e[0]
			var alt: Node3D = e[1]
			var el: Node3D = e[2]
			var yan: float = e[3]
			var om: MeshInstance3D = e[4]
			var kl: MeshInstance3D = e[5]
			var dis := yb.x * yan   # dış yan
			om.global_basis = Basis.looking_at(fd if fd.length() > 0.1 else Vector3.FORWARD, Vector3.UP) * Basis.from_scale(Vector3(yan, 1.0, 1.0) * boy)
			om.global_position = ust.global_position
			var a: Vector3 = alt.global_position
			var b: Vector3 = el.global_position
			var L := a.distance_to(b)
			if L > 0.05:
				var z := (a - b).normalized()   # Blender +Y (dirsek → bilek) = Godot -Z
				var x := (dis - z * dis.dot(z)).normalized()
				if x.length() < 0.5:
					x = z.cross(Vector3.UP).normalized()
				kl.global_basis = Basis(x, z.cross(x), z) * Basis.from_scale(Vector3(boy, boy, L))
				kl.global_position = a
			om.set_instance_shader_parameter("sonum", 1.0 - clampf((t - 0.35) / 0.15, 0.0, 1.0))
			kl.set_instance_shader_parameter("sonum", 1.0 - clampf((t - 0.35) / 0.15, 0.0, 1.0)), 0.0, 1.0, 1.0)


## Karşı darbe: rakibin olduğu yandaki gövde yüzeyinden akım saldırgana yürür (0.2 sn); temas noktasında küçük kıvılcım
static func _geri(v: Dictionary, c: Node3D, e: Node3D) -> void:
	if v.is_empty():
		return
	var boy := (float(c.get("height")) if c.get("height") != null else 1.75) / 1.75
	var hedef: Vector3 = e.global_position + Vector3.UP
	var yon: Vector3 = hedef - (c.global_position + Vector3.UP * 1.1 * boy)
	yon.y = 0.0
	yon = yon.normalized() if yon.length() > 0.05 else Vector3.FORWARD
	var a: Vector3 = c.global_position + Vector3.UP * 1.1 * boy + yon * 0.22 * boy
	var L := a.distance_to(hedef)
	if L < 0.15:
		return
	var m := R.mi(v, "geri", R.simsek("A", 1.9), {"yuru": 0.0, "titre": 0.03, "sik": 30.0})
	R.sahne().add_child(m)
	m.global_position = a
	m.look_at(hedef, Vector3.UP if absf((hedef - a).normalized().y) < 0.97 else Vector3.RIGHT)
	m.scale = Vector3(boy, boy, L)
	R.surec(m, 0.2, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.09) / 0.11, 0.0, 1.0)))
	if R.kamera_uzak(hedef) < 30.0:
		var k := R.kivilcim(6, 0.12, -yon, 60.0, 2.0, 5.0, ["CBF9FF", "4FAFFF"])
		R.sahne().add_child(k)
		k.global_position = hedef
		k.get_tree().create_timer(0.5).timeout.connect(k.queue_free)
	Sfx.play("zap", hedef, randf_range(0.8, 1.0), 0.6)


## Çıkış: sayaç sıfırlanınca zırh yukarıdan tabana doğru çözülür (0.35 sn), kemik ekleri silinir
static func _bitir(c) -> void:
	if c == null or not is_instance_valid(c) or not c.has_meta(META):
		return
	var kat = c.get_meta(META)
	if kat == null or not is_instance_valid(kat):
		c.remove_meta(META)
		return
	var say := int(kat.get_meta("say", 1)) - 1
	kat.set_meta("say", say)
	if say > 0:
		return
	c.remove_meta(META)
	var parca: Array = kat.get_meta("parca", [])
	var ekler: Array = kat.get_meta("ekler", [])
	kat.set_meta("bitiyor", true)
	var tw: Tween = kat.create_tween()
	tw.tween_method(func(x: float):
		for m in parca:
			if is_instance_valid(m):
				m.set_instance_shader_parameter("sonum", x), 0.0, 1.0, 0.35)
	tw.tween_callback(func():
		for b in ekler:
			if is_instance_valid(b):
				b.queue_free()
		kat.queue_free())
