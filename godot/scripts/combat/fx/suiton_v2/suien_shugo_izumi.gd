extends RefCounted
## Suien: Shugo Izumi v2 (Suiton rehberi kart 109): yürüyen kullanıcıyı örten ince yeşil su kubbesi. Palet G.
## Oynanış eskisiyle birebir (suiton_g23.shugo_izumi): meşguliyet 0.5, "seal" 1.2, R 4.6; kubbe kullanıcıyı izler (aynı izleme, 5.3 sn);
## 5 sn boyunca 0.03 sn'de bir: merkez = kubbe + 0.6 m; ölü / engellenemez / yarıçapı 1.3 ve üstü / düşman atıcısı olmayan mermiler
## elenir; R + mermi yarıçapı içindekiler patlamadan söner. Hasar azaltmaz. Bitişte zemine SavasSuyu 2.0.
## Görsel: plan/blender/suiton/v2/suien_shugo_izumi.py → data/fx_suien_shugo_izumi.bin. Ayaklardan kalkan yaylar baş üstünde birleşir;
## kubbe aralarında boşluk olan 14 akan meridyen şeridi (içerisi açık, saydam kabuk yok), su aşağı akar; yalnız emilen küçük mermide
## küçük dalga çukuru (patlama / engelleme parlaması yok); bitişte şeritler dışa yatıp dağılır.

const ID := "suien_shugo_izumi"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const N := 14


static func _S():
	return LazyFx.g("SuienFX")


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	pj.anim(c, "seal", 1.2)
	var R := 4.6
	var dome := Node3D.new()   # eski kubbe düğümü (izleme ve emme merkezi)
	O.sahne().add_child(dome)
	dome.global_position = pj.gp(c.global_position)
	_gorsel(v, dome, R)
	Sfx.play("water", c.global_position, 0.9, 0.7)
	Sfx.play("clink", c.global_position, 1.9, 0.2)   # ince su çanı
	_S()._follow(pj, c, dome, Vector3.ZERO, 5.3)
	var h := {"c": c, "dome": dome}   # sonra çalışan işlevler düğümleri sözlükten alır (silinmiş yakalama hatası olmasın)
	pj.every(5.0, 0.03, func(_i, _k):
		var dm = h["dome"]
		var cc = h["c"]
		if not is_instance_valid(dm) or not is_instance_valid(cc) or not pj.live(cc):
			return
		var cen: Vector3 = dm.global_position + Vector3.UP * 0.6
		for pr in cc.get_tree().get_nodes_in_group("projectiles"):
			if not is_instance_valid(pr) or pr.dead or not pr.blockable or pr.radius >= 1.3:
				continue
			if pr.shooter == null or not is_instance_valid(pr.shooter) or not Combat.hostile(cc, pr.shooter):
				continue
			var d: Vector3 = pr.global_position - cen
			if d.length() > R + pr.radius:
				continue
			var hit_at: Vector3 = cen + d.normalized() * R
			_cukur(v, hit_at, d.normalized())
			pr.apply_clash(false, 0.0)   # su yuttu: mermi patlamadan söner
			Sfx.play("water", hit_at, 1.5, 0.4)
			Sfx.play("absorb", hit_at, 1.6, 0.25), func():   # küçük yutma
		var dm = h["dome"]
		if is_instance_valid(dm):
			_dagil(dm)
			SavasSuyu.bas(pj.gp(dm.global_position), 2.0))


## Yaylar (0.3 sn) + akan meridyen şeritleri + taban halkası; şeritler dipten tepeye açılır, kubbe yavaşça döner
static func _gorsel(v: Dictionary, dome: Node3D, R: float) -> void:
	if v.is_empty():
		return
	var mt := O.su("G", 0.6)
	var kub := Node3D.new()
	kub.name = "kub"
	dome.add_child(kub)
	kub.scale = Vector3.ONE * R
	var seritler: Array = []
	for k in N:
		var p := Node3D.new()
		p.rotation.y = k * TAU / N
		kub.add_child(p)
		var s := O.mi(v, "serit", mt, {"dalga": 0.006, "akis": 2.2, "salinim": 0.004, "kopuk": 1.0, "sonum": 1.0})
		p.add_child(s)
		seritler.append(s)
	var tb := O.mi(v, "taban", mt, {"dalga": 0.004, "akis": 1.5, "kopuk": 1.0})
	kub.add_child(tb)
	var yaylar: Array = []
	for k in 6:
		var p := Node3D.new()
		p.rotation.y = k * TAU / 6.0 + 0.3
		kub.add_child(p)
		var y := O.mi(v, "yay", mt, {"dalga": 0.0, "akis": 3.0, "kopuk": 1.0, "sonum": 1.0})
		p.add_child(y)
		yaylar.append(y)
	var tw := dome.create_tween()
	tw.tween_method(func(x: float):
		kub.rotation.y = x * 0.25
		var yk := clampf(x / 0.3, 0.0, 1.0)
		for y in yaylar:
			(y as MeshInstance3D).set_instance_shader_parameter("sonum", (1.0 - yk) * 0.87 + clampf((x - 0.4) / 0.25, 0.0, 1.0))
		var sa := clampf((x - 0.12) / 0.3, 0.0, 1.0)
		for s in seritler:
			(s as MeshInstance3D).set_instance_shader_parameter("sonum", (1.0 - sa) * 0.9)
		tb.scale = Vector3(0.3 + 0.7 * yk, 1.0, 0.3 + 0.7 * yk), 0.0, 5.0, 5.0)


## Emilen küçük mermi: kubbe yüzeyinde küçük dalga çukuru (0.3 sn), patlama yok
static func _cukur(v: Dictionary, at: Vector3, n: Vector3) -> void:
	if v.is_empty():
		return
	var ck := O.mi(v, "cukur", O.su("G", 0.6), {"dalga": 0.0, "kopuk": 1.0})
	O.sahne().add_child(ck)
	ck.global_position = at
	var x := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
	ck.global_basis = Basis(x, n, x.cross(n))
	O.surec(ck, 0.3, func(t: float):
		var u := t / 0.3
		ck.scale = Vector3.ONE * (0.2 + 0.5 * u)
		ck.set_instance_shader_parameter("sonum", clampf((u - 0.35) / 0.65, 0.0, 1.0)))


## Bitiş: şeritler dibinden dışa yatıp dağılır, taban yayılır (0.35 sn); kök silinir
static func _dagil(dome: Node3D) -> void:
	var kub: Node3D = dome.get_node_or_null("kub")
	if kub == null:
		dome.queue_free()
		return
	var g := Node3D.new()
	O.sahne().add_child(g)
	g.global_transform = dome.global_transform
	dome.queue_free()
	kub.reparent(g)
	var tw := g.create_tween()
	tw.tween_method(func(x: float):
		for p in kub.get_children():
			if p is MeshInstance3D:
				p.scale = Vector3(1.0 + 0.3 * x, 1.0 - 0.8 * x, 1.0 + 0.3 * x)
				(p as MeshInstance3D).set_instance_shader_parameter("sonum", x)
				continue
			p.rotation.z = -x * 0.9   # dışa yatar
			for s in p.get_children():
				(s as MeshInstance3D).set_instance_shader_parameter("sonum", clampf(x * 1.2, 0.0, 1.0)), 0.0, 1.0, 0.35)
	tw.tween_callback(g.queue_free)
