extends RefCounted
## Fūton: Fūhakujun v2 (Fūton rehberi kart 026, palet V). Oynanış eskisiyle birebir (futon_g7.futon_fuhakujun):
## meşguliyet 0.5; 4 sn boyunca 0.1 sn'de bir, önde (1.4 m ileri, 1 m yukarı) 2.6 m içine giren düşman mermisi yok olur;
## 4 sn zırh 0.5 (oyuncu "Rüzgâr Kalkanı" güçlendirmesi, yapay zekâ aynı).
## Görsel: plan/blender/futon/v2/futon_fuhakujun.py → data/fx_futon_fuhakujun.bin. Kalkan önde, kullanıcıya bağlı: iki yandan gelip
## merkezde buluşan çerçeve akımları + dışbükey yüzeyde bir kenardan diğerine hızlanan yatay kesik çizgiler (orta boş). Mermi
## kesildiğinde yeni teğetine (kalkanın yanına) kıvrılan kısa hava yayı: mermi yana savrulmuş okunur.

const ID := "futon_fuhakujun"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/yardim_f21.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.5)
	var kal := _kalkan(v)
	c.add_child(kal)
	kal.position = Vector3(0, 1.1, -1.4)   # karakterin önü -Z
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(4.0, 0.1, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		var on: Vector3 = c_can.global_position + c_can.face_dir() * 1.4 + Vector3.UP
		for pr in pj.get_tree().get_nodes_in_group("projectiles"):
			if pr.get("shooter") != c_can and pr.global_position.distance_to(on) < 2.6:
				_sav(v, pr, c_can.face_dir(), on)
				pr.queue_free(), Callable())
	if c is Player:
		Buffs.add("fuhakujun", 4.0, {"armor": 0.5, "_name": "Rüzgâr Kalkanı"})
	elif c.has_method("add_buff"):
		c.add_buff("fuhakujun", 4.0, {"armor": 0.5})
	Sfx.play("wind", c.global_position, 1.0)
	Sfx.play("whoosh", c.global_position, 1.9, 0.35)   # kayan ince ses


## Kalkan (kullanıcıya bağlı, 4.3 sn): çerçeve 0.15 sn'de yanlardan merkeze kapanır, iç akış hızlanır, sonda söner
static func _kalkan(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	var ce := Y.serit(v, "cerceve", "V", {"akis": 5.0, "bosluk": 0.15, "yuru": 0.0})
	var ak := Y.serit(v, "akis", "V", {"akis": 3.0, "bosluk": 0.5, "yuru": 0.0})
	kok.add_child(ce)
	kok.add_child(ak)
	kok.ready.connect(func():
		O.surec(kok, 4.3, func(x: float):
			ce.set_instance_shader_parameter("yuru", 2.0 * clampf(x / 0.15, 0.0, 1.0))
			ak.set_instance_shader_parameter("yuru", 2.0 * clampf((x - 0.1) / 0.25, 0.0, 1.0))
			ak.set_instance_shader_parameter("akis", 3.0 + 9.0 * clampf(x / 0.8, 0.0, 1.0))   # bir kenardan diğerine hızlanır
			var s := clampf((x - 4.0) / 0.3, 0.0, 1.0)
			ce.set_instance_shader_parameter("sonum", s)
			ak.set_instance_shader_parameter("sonum", s)
			kok.scale = Vector3(1.0, 0.85 + 0.15 * clampf(x / 0.15, 0.0, 1.0), 1.0)), CONNECT_ONE_SHOT)
	return kok


## Kesilen mermi: temas noktasından kalkanın yanına (yeni teğet) kıvrılan hava yayı + kalkan yüzeyinde kısa kırılma
static func _sav(v: Dictionary, pr: Node3D, ileri: Vector3, on: Vector3) -> void:
	var p: Vector3 = pr.global_position
	var gel: Vector3 = pr.get("vel") if pr.get("vel") is Vector3 else -ileri
	var yan := ileri.cross(Vector3.UP).normalized()
	var s := 1.0 if (p - on).dot(yan) >= 0.0 else -1.0   # merminin çarptığı yarıya doğru savrulur
	var n := Node3D.new()
	O.sahne().add_child(n)
	# model: kök orijinde, önce +Y (Godot -Z) sonra +X'e kıvrılır → yerel -Z = gelen yön, +X = savrulma yanı
	var z := gel.normalized() if gel.length() > 0.1 else -ileri
	var x := yan * s
	x = (x - z * x.dot(z)).normalized()
	n.global_transform = Transform3D(Basis(x, (-z).cross(x).normalized(), -z), p)
	var m := Y.serit(v, "sav", "V", {"akis": 10.0, "bosluk": 0.1})
	n.add_child(m)
	Y.oynat(n, [m], 0.08, 0.05, 0.2)
	var mc := Y.mercek(1.2)
	O.sahne().add_child(mc)
	mc.global_position = p
	O.surec(mc, 0.25, func(q: float):
		mc.set_instance_shader_parameter("guc", 1.6 * (1.0 - q / 0.25)))
	Sfx.play("whoosh", p, 1.5, 0.45)
