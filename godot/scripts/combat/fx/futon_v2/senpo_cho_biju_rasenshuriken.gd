extends RefCounted
## Senpō: Chō Bijū Rasenshuriken v2 (Fūton rehberi 064, palet R + kuyruk renkleri): çok renkli kuyrukların taşıdığı dev disk.
## Oynanış eskisiyle birebir (PathJutsu._big_rsh, s 1.8, çarpan 2.2, patlama 18): meşguliyet 1.4, menzil 50; 0.8 sn'de başın 4.8 m
## üstünden mermi (hız 20, güdümlü, dönüş 2.0, ömür 3.0, yarıçap 2.16; vuruş 2.2, savurma 8, ağır); çarpınca 1.8 sn boyunca 0.2 sn'de bir
## 10.8 m vuruş (0.66, kanama 2); sarsıntı 1.0 + 1.8; rüzgâr yanan zemini büyütür.
## Görsel: plan/blender/futon/v2/senpo_cho_biju_rasenshuriken.py → data/fx_senpo_cho_biju_rasenshuriken.bin. Avuç üstünde dört renkli
## akım içe kıvrılarak toplanır; disk: önder kenarı uzun-keskin, arka kenarı parçalı dört kanat + bantlı göbek + üç eğik düzlemde lif;
## göbeğin gerisinde eşit evreli dört renkli sarmal kuyruk (birbirine dolanmaz, kanat ya da ayrı mermi gibi değil, ayrı kök).
## Çarpınca kesik çizgi kafesi açılır, renkler dış çeperde birbirinden ayrılıp solar. Erken çarpışmada kuyruk son noktada kesilir.

const ID := "senpo_cho_biju_rasenshuriken"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const S := 1.8
const MUL := 2.2
const BLAST := 18.0
const KR := [["A0521C", "F29A4A", "FFE2B8"], ["2E6BA8", "7FC4F2", "E2F4FF"], ["3E7F3A", "9ED97E", "EAFFE0"], ["9C3F6E", "EE8FBE", "FFE4F1"]]
const CEKIRDEK := ["F4FEFF", "C8F2FF", "7FD6F2", "4BA9DB", "2A73B0", "1E4F86"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.4)
	var tt = pj.tg(c, t, 50.0)
	var over: Vector3 = c.global_position + Vector3.UP * (3.0 + S) + c.face_dir() * 0.6
	if not v.is_empty():
		_topla(v, over, c.face_dir())
	var h := {"c": c, "tt": tt}   # geç çalışan işlevler silinebilen düğümü doğrudan yakalamasın (tutucu + geçerlilik)
	pj.after(0.8, func():
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		var hd = h["tt"] if is_instance_valid(h["tt"]) else null
		var box := {"core": _govde(v)}
		var pr = pj.shot(cc, over, pj.aim_at(cc, hd, over), 20.0, box["core"], pj.inf(cc, ID, MUL, {"knock": 8.0, "kind": "heavy", "element": "fuuton"}), hd, false, 3.0, func(p, _h):
			var ep := 1.0
			if box.has("pr") and is_instance_valid(box["pr"]):
				ep = float(box["pr"].epic)
			if is_instance_valid(box["core"]):
				_kuyruk_kes(box["core"])
			if not v.is_empty():
				_patla(v, p, BLAST * 0.6 * ep)
			var g := FutonLib.floor_at(p)
			GroundFX.wind(Vector3(p.x, g.y, p.z) + Vector3.UP * 0.5, BLAST * 0.6 * ep * 1.8 * ep)   # eski patlamanın zemin etkisi
			pj.every(1.8, 0.2, func(_i, _k):
				if is_instance_valid(h["c"]):
					pj.hit(h["c"], p, BLAST * 0.6, pj.inf(h["c"], ID, MUL * 0.3, {"knock": 0.0, "kind": "light", "element": "fuuton", "bleed": 2.0})), Callable())
			pj.shake(1.0)
			pj.shake(1.8))
		box["pr"] = pr
		pr.homing_turn = 2.0
		pr.radius = S * 1.2
		pr.on_tick = func(_p, dt: float) -> void:
			if is_instance_valid(box["core"]):
				_don(box["core"], dt))
	Sfx.play("rasengan", c.global_position, 0.9)
	Sfx.play("roar", c.global_position, 0.55, 0.35)   # alçak çok sesli titreşim


## Avuç üstünde 0.8 sn: dört renkli akım içe kıvrılarak göbeğe toplanır (her biri kendi renginde)
static func _topla(v: Dictionary, over: Vector3, fd: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = over
	kok.look_at(over + fd, Vector3.UP)
	var m := O.mi(v, "toplanma", O.akim(KR[0]), {"yuru": 0.0, "akis": -6.0, "bosluk": 0.35})
	kok.add_child(m)
	var ck := O.mi(v, "cekirdek", O.kutle(CEKIRDEK, 1.25), {"akis": 6.0, "dalga": 0.03, "salinim": 0.0})
	kok.add_child(ck)
	var tint := []
	for k in 3:   # diğer üç renk aynı akımın döndürülmüş kopyası, kendi renginde
		var mk := O.mi(v, "toplanma", O.akim(KR[k + 1]), {"yuru": 0.0, "akis": -6.0, "bosluk": 0.35})
		mk.rotation.y = (k + 1) * 0.4
		mk.scale = Vector3.ONE * (0.9 - 0.1 * k)
		kok.add_child(mk)
		tint.append(mk)
	O.surec(kok, 0.82, func(x: float):
		var u := clampf(x / 0.8, 0.0, 1.0)
		kok.rotation.y = -u * 4.0
		for mm in [m] + tint:
			(mm as MeshInstance3D).set_instance_shader_parameter("yuru", clampf(x / 0.3, 0.0, 1.0) * 2.0)
			(mm as MeshInstance3D).set_instance_shader_parameter("sonum", clampf((u - 0.6) / 0.4, 0.0, 1.0))
		m.scale = Vector3.ONE * (1.3 - 0.5 * u) * S
		for mm in tint:
			(mm as Node3D).scale = Vector3.ONE * (1.25 - 0.5 * u) * S
		ck.scale = Vector3.ONE * S * (0.1 + 0.9 * u * u))


## Mermi görseli: eğik disk (kanat + göbek + lif) dönerek; arkasında ayrı kökte dört renkli kuyruk
static func _govde(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var disk := Node3D.new()
	disk.name = "disk"
	disk.rotation.x = 0.5
	disk.scale = Vector3.ONE * S
	kok.add_child(disk)
	var don := Node3D.new()
	don.name = "don"
	disk.add_child(don)
	don.add_child(O.mi(v, "kanat", O.akim("R"), {"akis": 5.0, "bosluk": 0.12, "salinim": 0.02}))
	disk.add_child(O.mi(v, "cekirdek", O.kutle(CEKIRDEK, 1.25), {"akis": 7.0, "dalga": 0.03, "salinim": 0.0}))
	var lf := O.mi(v, "lif", O.akim("R"), {"akis": 9.0, "bosluk": 0.2})
	lf.name = "lif"
	disk.add_child(lf)
	var kuy := Node3D.new()
	kuy.name = "kuyruk"
	kok.add_child(kuy)
	for k in 4:
		var m := O.mi(v, "kuyruk%d" % k, O.akim(KR[k]), {"akis": 6.0, "bosluk": 0.25, "salinim": 0.08})
		m.scale = Vector3.ONE * S * 0.85
		kuy.add_child(m)
	return kok


## 60 kare/sn dönüş: dört kanat 8 rad/sn (kare başı ~7.6°, 90° simetride ters dönme görünmez); kuyruklar yavaşça birlikte döner
static func _don(kok: Node3D, dt: float) -> void:
	var d := kok.get_node_or_null("disk/don")
	if d:
		d.rotation.y += 8.0 * dt
	var lf := kok.get_node_or_null("disk/lif")
	if lf:
		lf.rotate_object_local(Vector3(0.2, 1.0, 0.4).normalized(), 11.0 * dt)
	var ky := kok.get_node_or_null("kuyruk")
	if ky:
		ky.rotation.z += 2.2 * dt


## Erken çarpışma / ömür sonu: kuyruklar son geçerli noktada kalır ve 0.25 sn'de söner (mermiyle birlikte silinmez)
static func _kuyruk_kes(kok: Node3D) -> void:
	var ky := kok.get_node_or_null("kuyruk")
	if ky == null:
		return
	var gt: Transform3D = ky.global_transform
	var yeni := Node3D.new()
	O.sahne().add_child(yeni)
	yeni.global_transform = gt
	for m in ky.get_children():
		m.reparent(yeni)
	O.surec(yeni, 0.25, func(x: float):
		for m in yeni.get_children():
			(m as MeshInstance3D).set_instance_shader_parameter("sonum", x / 0.25))


## Çarpma: göbek kabarır; kesik çizgi kafesi 0.3 sn'de patlama yarıçapına açılır, vuruş süresince (1.8 sn) döner, söner;
## dört renk dış çeperde ayrı halkalar olarak birbirinden ayrılıp farklı hızlarla açılır ve solar
static func _patla(v: Dictionary, p: Vector3, rad: float) -> void:
	var uzak := O.kamera_uzak(p)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var kf := O.mi(v, "patlama", O.akim("R"), {"akis": 6.0, "bosluk": 0.3})
	kok.add_child(kf)
	var ck := O.mi(v, "cekirdek", O.kutle(CEKIRDEK, 1.3), {"akis": 8.0, "dalga": 0.05, "salinim": 0.0})
	kok.add_child(ck)
	var hl := []
	for k in 4:
		var h := O.mi(v, "renk_halka%d" % k, O.akim(KR[k]), {"akis": 5.0, "bosluk": 0.2})
		kok.add_child(h)
		hl.append(h)
	var son := [0.0]
	O.surec(kok, 2.3, func(x: float):
		var dt := maxf(0.0, x - float(son[0]))
		son[0] = x
		var ac := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 4.0)
		var sn := clampf((x - 1.8) / 0.45, 0.0, 1.0)
		kf.scale = Vector3.ONE * rad * maxf(0.05, ac) * (1.0 + 0.12 * sn)
		kf.rotate_object_local(Vector3.UP, 1.6 * dt)
		kf.set_instance_shader_parameter("sonum", sn)
		ck.scale = Vector3.ONE * clampf(rad * 0.16, 0.8, 3.0) * (0.6 + 0.8 * ac) * (1.0 - sn)
		ck.set_instance_shader_parameter("sonum", clampf((x - 1.5) / 0.4, 0.0, 1.0))
		for k in 4:
			var h: MeshInstance3D = hl[k]
			var hu := clampf((x - 0.15 - k * 0.07) / (0.9 + k * 0.15), 0.0, 1.0)
			h.visible = x > 0.15 + k * 0.07
			h.scale = Vector3.ONE * rad * (0.75 + (0.35 + 0.12 * k) * (1.0 - pow(1.0 - hu, 2.0)))
			h.rotate_object_local(Vector3.UP, (1.2 + 0.5 * k) * dt * (1.0 if k % 2 == 0 else -1.0))
			h.set_instance_shader_parameter("sonum", clampf((hu - 0.55) / 0.45, 0.0, 1.0)))
	var g := FutonLib.floor_at(p)
	if p.y - g.y < rad:
		O.YI.ekle(g, rad * 1.3, O.YI.RUZGAR, 1.5, Vector3.ZERO, 1.4)
		if uzak < 60.0:
			var yc := FutonLib.ground_col(g)
			var z := O.zerre(30 if uzak < 25.0 else 12, rad * 0.3, Vector3.UP, 85.0, rad * 0.6, rad * 1.1, [yc.to_html(false), yc.darkened(0.3).to_html(false)])
			(z.process_material as ParticleProcessMaterial).radial_velocity_min = rad * 0.8
			(z.process_material as ParticleProcessMaterial).radial_velocity_max = rad * 1.3
			z.lifetime = 1.4
			O.sahne().add_child(z)
			z.global_position = Vector3(p.x, g.y + 0.3, p.z)
			z.get_tree().create_timer(1.8).timeout.connect(z.queue_free)
	Sfx.play("wind", p, 0.6)
	Sfx.play("rasengan", p, 0.7)
