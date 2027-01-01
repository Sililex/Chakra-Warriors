extends RefCounted
## Doton: Keijūgan no Jutsu v2 (Doton rehberi kart 016, palet A): ağırlığı azalan serbest uçuş. Giriş: çevredeki birkaç yassı kırıntı
## yerden süzülerek yükselir ve geri düşer, ayak altında ince toz. Sürekli: belde üç kırıntı ağır ağır dolanıp iner kalkar, ayaklardan
## seyrek taneler süzülür. Çıkış (tekrar yapma, chakra bitimi, erken iptal): uçuş görseli oyuncunun uçuş sistemiyle kalkar; yere
## değince dar toz halkası açılır. Kaya kabuğu yok.
## Oynanış eskisiyle birebir (doton_fx_b.keijugan_no_jutsu): yalnız oyuncu uçar (hız 13, kalkış 9, chakra 3/sn, "Hafif Kaya");
## zaten bu uçuştaysa iner. Yapay zekâ yalnız giriş görselini yapar (eskisi gibi).
## Görsel: plan/blender/doton/v2/doton_keijugan_no_jutsu.py → data/fx_doton_keijugan_no_jutsu.bin (kirinti0..2, halka).

const ID := "doton_keijugan_no_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var g: Vector3 = pj.gp(c.global_position)
	var inis: bool = c is Player and c.flight_source() == "light"
	if not v.is_empty() and not inis:
		_giris(pj, v, g)
	# oynanış (klan işleyicisinden birebir)
	if not c is Player:
		return
	if c.flight_source() == "light":
		c.stop_flight()
		return
	var vis := Node3D.new()
	if not v.is_empty():
		_surekli(v, vis)   # uçuş sistemi vis'i oyuncuya ekleyince döngü başlar (ready)
	c.start_flight("light", {"speed": 13.0, "lift": 9.0, "drain": 3.0, "vis": vis, "name": "Hafif Kaya"})
	if not v.is_empty():
		vis.tree_exiting.connect(func(): _cikis(v, c))


## Giriş: yerden 5 kırıntı 1.0 sn'de 1-1.8 m süzülür, 0.35 sn'de düşer (eski zamanlama); ayak altında açık toz
static func _giris(pj, v: Dictionary, g: Vector3) -> void:
	if O.kamera_uzak(g) > 45.0:
		return
	var mt := O.tas("A")
	for i in 5:
		var a := randf() * TAU
		var p0: Vector3 = pj.gp(g + Vector3(cos(a), 0, sin(a)) * randf_range(0.6, 1.6)) + Vector3.UP * 0.05
		var h := randf_range(1.0, 1.8)
		var k := O.mi(v, "kirinti%d" % (i % 3), mt)
		O.sahne().add_child(k)
		k.global_position = p0
		k.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		var don := Vector3(randf_range(-1.5, 1.5), randf_range(-2, 2), randf_range(-1.5, 1.5))
		O.surec(k, 1.35, func(x: float):
			var y := 0.0
			if x < 1.0:
				var u := x
				y = h * sin(u * PI * 0.5)
			else:
				var u := (x - 1.0) / 0.35
				y = h * (1.0 - u * u)
			k.global_position = p0 + Vector3.UP * y
			k.rotation += don / 60.0
			k.set_instance_shader_parameter("sonum", clampf((x - 1.2) / 0.15, 0.0, 1.0)))
	var tz := O.toz(12, 0.9, Vector3.UP, 70.0, 0.6, 1.6, ["C9A57E", "8C7360"], true, 1.2)
	O.sahne().add_child(tz)
	tz.global_position = g + Vector3.UP * 0.08
	tz.get_tree().create_timer(1.6).timeout.connect(tz.queue_free)


## Sürekli: belde dolanan üç kırıntı (her kare), ayaklardan seyrek süzülen taneler
static func _surekli(v: Dictionary, vis: Node3D) -> void:
	var mt := O.tas("A")
	var kir: Array = []
	for i in 3:
		var k := O.mi(v, "kirinti%d" % i, mt, {}, false)
		k.scale = Vector3.ONE * randf_range(0.8, 1.1)
		vis.add_child(k)
		kir.append(k)
	var dus := O.toz(5, 0.25, Vector3.DOWN, 40.0, 0.1, 0.5, ["C9C3B5", "8C8A90"], false, 1.4)
	dus.position = Vector3(0, 0.15, 0)
	vis.add_child(dus)
	# vis oyuncuya eklenince (uçuş sistemi ekler) döngü başlar
	vis.ready.connect(func():
		var tw := Game.safe_loops(vis.create_tween())
		tw.tween_method(func(x: float):
			for i in kir.size():
				var k: MeshInstance3D = kir[i] if is_instance_valid(kir[i]) else null
				if not is_instance_valid(k):
					continue
				var a := x + TAU * i / 3.0
				k.position = Vector3(cos(a) * 0.8, 0.95 + 0.14 * sin(x * 2.0 + i * 2.1), sin(a) * 0.8)
				k.rotation = Vector3(x * 0.7 + i, x * 1.3, x * 0.5), 0.0, TAU, 6.0), CONNECT_ONE_SHOT)


## Çıkış: uçuş bitti (tekrar yapma / chakra / iptal); yere değince dar toz halkası (en çok 4 sn bekler)
static func _cikis(v: Dictionary, c: Node3D) -> void:
	if not is_instance_valid(c) or not c.is_inside_tree():
		return
	var bek := Node.new()
	O.sahne().add_child.call_deferred(bek)
	var s := {"oldu": false}
	bek.ready.connect(func():
		var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
		O.surec(bek, 4.0, func(_x: float):
			var c_g: Node3D = VFX.canli(c_k)
			if s["oldu"] or not is_instance_valid(c_g):
				return
			if (c_g as CharacterBody3D).is_on_floor():
				s["oldu"] = true
				_halka(v, Game.jutsu_floor_at(c_g.global_position))), CONNECT_ONE_SHOT)


static func _halka(v: Dictionary, p: Vector3) -> void:
	if O.kamera_uzak(p) > 40.0:
		return
	var m := O.mi(v, "halka", O.tas("T"), {}, false)
	O.sahne().add_child(m)
	m.global_position = p + Vector3.UP * 0.01
	m.rotation.y = randf() * TAU
	O.surec(m, 0.55, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 2.0)
		m.scale = Vector3(0.6 + 0.7 * u, 1.0 - 0.5 * clampf(x / 0.55, 0.0, 1.0), 0.6 + 0.7 * u)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.35, 0.0, 1.0)))
	O.YI.ekle(p, 1.4, O.YI.RUZGAR, 0.6, Vector3.ZERO, 0.6)
	Sfx.play("land", p, 1.1, 0.4)
