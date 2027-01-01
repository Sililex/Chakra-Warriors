extends RefCounted
## Fūton rehberi kart 071 · Chōōdama Rasenshuriken v2: ortak chakrayla kurulan çok geniş TEK disk (Rikudō sürümünün uyduları yok).
## Oynanış eskisiyle birebir (path_jutsu._big_rsh, s = 2.2): meşguliyet 1.4, hedef menzili 50, baş üstünde (3 + s) m + 0.6 ileri,
## 0.8 sn sonra mermi: hız 20, ömür 3.0, güdüm dönüşü 2.0, yarıçap s * 1.2, hasar 2.4 (knock 8, heavy, fuuton);
## çarpınca blast_r * 0.6 = 12 m alanda 1.8 sn boyunca her 0.2 sn 0.72 hasar (bleed 2), sarsıntı 1.8 + 1.0, ekran parlaması 0.35.
## Görsel: plan/blender/futon/v2/chooodama_rasenshuriken.py → data/fx_chooodama_rasenshuriken.bin (kendi modelleri; ortak efekt yok).
## Hazırlık: iki ayrı akım (kullanıcı + destek chakrası) iki yandan sarmalla tek merkeze akar; çekirdek dolar, kanat lifleri kökten uca uzar.
## Uçuş: kanatlar 9 rad/sn (60 kare/sn'de kare başı 0.15 rad; dört katlı simetride ters dönme görünmez), yörünge lifleri ters yönde.
## Temas: uzun yatay dış halka + içinde yoğun kesme bulutu, kesme süresi boyunca döner; yerde rüzgâr izi ve yarık.

const ID := "chooodama_rasenshuriken"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const S := 2.2
const KANAT_R := 3.4        # görsel kanat yarıçapı (m); modelde 1.0
const CEKIRDEK := ["F4FEFF", "C9F3FF", "8EDCF5", "54B6E6", "2F84C2", "1E5C97"]
const AKIS_B := ["1F4F8A", "4DA8E2", "D6F6FF"]   # ikinci giriş akımı: daha koyu mavi ton


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.4)
	var tt = pj.tg(c, t, 50.0)
	var over: Vector3 = c.global_position + Vector3.UP * (3.0 + S) + c.face_dir() * 0.6
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = over
	var disk := _disk(v)
	kok.add_child(disk)
	_hazirlik(v, kok, disk, c)
	# gecikmeli işlerde düğümler doğrudan yakalanmaz (silinmiş yakalama hatası): tutucu sözlük + is_instance_valid
	var h := {"c": c, "t": tt, "kok": kok}
	pj.after(0.8, func():
		var cc = h["c"]
		if is_instance_valid(h["kok"]):
			(h["kok"] as Node).queue_free()
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		var hedef = h["t"] if is_instance_valid(h["t"]) else null
		var govde := _disk(v)
		_ac(govde, 1.0)
		var gh := {"g": govde}
		var pr = pj.shot(cc, over, pj.aim_at(cc, hedef, over), 20.0, govde, pj.inf(cc, ID, 2.4, {"knock": 8.0, "kind": "heavy", "element": "fuuton"}), hedef, false, 3.0, func(p, _h):
			_patla(pj, v, p)
			pj.every(1.8, 0.2, func(_i, _k):
				var c2 = h["c"]
				if is_instance_valid(c2):
					pj.hit(c2, p, 20.0 * 0.6, pj.inf(c2, ID, 2.4 * 0.3, {"knock": 0.0, "kind": "light", "element": "fuuton", "bleed": 2.0})), Callable())
			pj.shake(1.8))
		pr.homing_turn = 2.0
		pr.radius = S * 1.2
		var iz := {"t": 0.0, "yas": 0.8}
		_don(govde, 0.8)
		pr.on_tick = func(p, dt: float) -> void:
			var g = gh["g"]
			if not is_instance_valid(g):
				return
			iz["yas"] += dt
			_don(g, iz["yas"])
			iz["t"] += dt
			if iz["t"] > 0.07 and O.kamera_uzak(p.global_position) < 70.0:
				iz["t"] = 0.0
				_iz(v, p.global_position, p.global_basis, g)
		Sfx.play("whoosh", over, 0.6, 0.9))
	# iki ayrı giriş tonu + ortak bas
	Sfx.play("wind", over, 1.25, 0.7)
	pj.after(0.12, func(): Sfx.play("wind", over, 0.85, 0.7))
	Sfx.play("rasengan", c.global_position, 0.9)


## Disk kökü: eğik (arkadan bakınca düz çizgiye inmesin), içinde dönen katmanlar
static func _disk(v: Dictionary) -> Node3D:
	var d := Node3D.new()
	var e := Node3D.new()
	e.name = "e"
	e.rotation.x = 0.33
	e.scale = Vector3.ONE * KANAT_R
	d.add_child(e)
	var ck := O.mi(v, "cekirdek", O.kutle(CEKIRDEK, 1.35), {"akis": 3.5, "dalga": 0.015, "salinim": 0.0})
	ck.name = "ck"
	e.add_child(ck)
	var yr := O.mi(v, "yorunge", O.akim("R"), {"akis": 7.0, "bosluk": 0.35})
	yr.name = "yr"
	e.add_child(yr)
	var kn := O.mi(v, "kanat", O.akim("R"), {"akis": 5.0, "bosluk": 0.2, "salinim": 0.006})
	kn.name = "kn"
	e.add_child(kn)
	var cv := O.mi(v, "cevre", O.akim("R"), {"akis": 2.0, "bosluk": 0.5})
	cv.name = "cv"
	e.add_child(cv)
	return d


## Açılış: 0 = yalnız çekirdek tohumu, 1 = tam disk (kanat lifleri kökten uca R ile açılır)
static func _ac(d: Node3D, k: float) -> void:
	var e := d.get_node_or_null("e")
	if e == null:
		return
	(e.get_node("ck") as Node3D).scale = Vector3.ONE * lerpf(0.25, 1.0, clampf(k * 1.6, 0.0, 1.0))
	(e.get_node("kn") as GeometryInstance3D).set_instance_shader_parameter("yuru", lerpf(0.0, 1.15, clampf((k - 0.3) / 0.6, 0.0, 1.0)))
	(e.get_node("yr") as GeometryInstance3D).set_instance_shader_parameter("yuru", lerpf(0.0, 1.15, clampf(k / 0.5, 0.0, 1.0)))
	(e.get_node("cv") as GeometryInstance3D).set_instance_shader_parameter("yuru", 2.0 if k > 0.9 else 0.0)


## Dönüş (mutlak zamanla: kare hızından bağımsız, her karede)
static func _don(d: Node3D, t: float) -> void:
	var e := d.get_node_or_null("e")
	if e == null:
		return
	(e.get_node("kn") as Node3D).rotation.y = -9.0 * t
	(e.get_node("ck") as Node3D).rotation.y = -5.0 * t
	(e.get_node("yr") as Node3D).rotation.y = 13.0 * t
	(e.get_node("cv") as Node3D).rotation.y = -3.0 * t


## Hazırlık 0.8 sn: iki akım yandan merkeze akar (R dıştan içe açılır), disk büyür
static func _hazirlik(v: Dictionary, kok: Node3D, disk: Node3D, c: Node3D) -> void:
	_ac(disk, 0.0)
	var akis := Node3D.new()
	kok.add_child(akis)
	akis.rotation.x = 0.33
	akis.scale = Vector3.ONE * KANAT_R * 0.75
	var a := O.mi(v, "akis_a", O.akim("R"), {"akis": 6.0, "bosluk": 0.3, "yuru": 0.0})
	var b := O.mi(v, "akis_b", O.akim(AKIS_B), {"akis": 6.0, "bosluk": 0.3, "yuru": 0.0})
	akis.add_child(a)
	akis.add_child(b)
	var disk_kutu := [disk]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(akis, 0.8, func(x: float):
		var disk_can = VFX.canli(disk_kutu)
		if not is_instance_valid(disk_can):
			return
		var k := x / 0.8
		a.set_instance_shader_parameter("yuru", clampf(k / 0.45, 0.0, 1.0) * 1.1)
		b.set_instance_shader_parameter("yuru", clampf((k - 0.06) / 0.45, 0.0, 1.0) * 1.1)   # ikinci kaynak bir an geç
		a.set_instance_shader_parameter("sonum", clampf((k - 0.6) / 0.4, 0.0, 1.0))
		b.set_instance_shader_parameter("sonum", clampf((k - 0.65) / 0.35, 0.0, 1.0))
		akis.rotation.y = -4.0 * x
		_ac(disk_can, k)
		_don(disk_can, x))
	# kaynakta toplanan yaprak / toz: yalnız yere yakınsa (baş üstü 5 m: genelde boş)


## İz: geçtiği yerde kısa, kesik çevre çizgileri bırakır (gövdeden ayrı kök; mermi bitince yeni iz doğmaz → son geçerli noktada kesilir)
static func _iz(v: Dictionary, p: Vector3, b: Basis, govde: Node3D) -> void:
	var e := govde.get_node_or_null("e")
	if e == null:
		return
	var m := O.mi(v, "cevre", O.akim("R"), {"akis": 1.0, "bosluk": 0.6})
	O.sahne().add_child(m)
	m.global_transform = Transform3D(b * (e as Node3D).transform.basis, p)
	m.rotate_object_local(Vector3.UP, (e.get_node("cv") as Node3D).rotation.y)
	O.surec(m, 0.3, func(x: float):
		m.set_instance_shader_parameter("sonum", x / 0.3)
		m.scale = Vector3.ONE * KANAT_R * (1.0 - 0.25 * x / 0.3))


## Temas: çekirdek ezilir → uzun yatay dış halka 12 m'ye açılır, içinde kesme bulutu 1.8 sn döner, sonra söner
static func _patla(pj, v: Dictionary, p: Vector3) -> void:
	var ep: float = VFX.epic
	var R := 20.0 * 0.6 * ep
	var g: Vector3 = FutonLib.floor_at(p)
	var yerde := p.y - g.y < 3.0
	var uzak := O.kamera_uzak(p)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var ck := O.mi(v, "cekirdek", O.kutle(CEKIRDEK, 1.5), {"akis": 6.0, "dalga": 0.03})
	kok.add_child(ck)
	var hal := O.mi(v, "dis_halka", O.akim("R"), {"akis": 6.0, "bosluk": 0.15})
	hal.position = Vector3(0, (g.y + 0.6 - p.y) if yerde else 0.0, 0)
	kok.add_child(hal)
	var bul: MeshInstance3D = null
	if uzak < 90.0:
		bul = O.mi(v, "bulut", O.akim("R"), {"akis": 9.0, "bosluk": 0.3, "yuru": 0.0})
		kok.add_child(bul)
	var ic: MeshInstance3D = O.mi(v, "yorunge", O.akim("R"), {"akis": 10.0, "bosluk": 0.2})
	kok.add_child(ic)
	var T := 0.3 + 1.8 + 0.45
	O.surec(kok, T, func(x: float):
		var ac := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 3.0)
		var son := clampf((x - 2.1) / 0.45, 0.0, 1.0)
		var ez := clampf(x / 0.06, 0.0, 1.0)
		ck.scale = Vector3(1.0 + 0.6 * ez, 1.0 - 0.45 * ez, 1.0 + 0.6 * ez) * 0.9 * KANAT_R * (1.0 - son) * (1.0 + 0.4 * ac)
		ic.scale = Vector3.ONE * KANAT_R * (1.0 + 1.2 * ac) * (1.0 - 0.7 * son)
		ic.rotation.y = 12.0 * x
		hal.scale = Vector3(1.0, 1.0, 1.0) * maxf(0.3, R * (0.12 + 0.88 * ac) * (1.0 + 0.1 * son))
		hal.rotation.y = -2.5 * x
		hal.set_instance_shader_parameter("sonum", son)
		ic.set_instance_shader_parameter("sonum", son)
		if bul:
			bul.scale = Vector3(R * 0.7, R * 0.45, R * 0.7) * (0.2 + 0.8 * ac)
			bul.rotation.y = -7.0 * x
			bul.set_instance_shader_parameter("yuru", clampf(x / 0.2, 0.0, 1.0) * 1.0)
			bul.set_instance_shader_parameter("sonum", son))
	if yerde:
		O.YI.ekle(g, R * 1.1, O.YI.RUZGAR, 2.5, Vector3.ZERO, 1.5)
		O.YI.ekle(g, R * 0.45, O.YI.YARIK, 12.0)
		if uzak < 70.0:
			var gc: Color = FutonLib.ground_col(g)
			var toz := O.zerre(28 if uzak < 35.0 else 12, R * 0.5, Vector3.UP, 70.0, 6.0, 14.0, [gc, gc.darkened(0.35)])
			O.sahne().add_child(toz)
			toz.global_position = g + Vector3.UP * 0.3
			toz.get_tree().create_timer(2.0).timeout.connect(toz.queue_free)
	if Game.world:
		Game.world.env.add_shake(1.0)
		Game.world.env.screen_flash(0.35)
	Sfx.play("wind", p, 0.6)
	Sfx.play("rasengan", p, 0.7)
