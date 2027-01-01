extends RefCounted
## Fūjinheki v2 (Fūton rehberi kart 029, palet V). Oynanış eskisiyle birebir (futon_g3.fujinheki):
## meşguliyet 0.5; 4 sn boyunca 0.1 sn'de bir kullanıcının 3 m içine giren düşman mermisi yok olur, 2.8 m içindeki düşmanlar
## dışa itilir (hız +6); oyuncuya 4 sn zırh 0.6 ("Rüzgâr Duvarı"; eski kodda yapay zekâya zırh yoktu, aynen bırakıldı).
## Görsel: plan/blender/futon/v2/fujinheki.py → data/fx_fujinheki.bin. Oynanış çemberinin (3 m) üstünde zeminden yükselen düz
## şerit demetleri, aralarında açık görüş bantları, demet uçları kalın; mermi kesildiği yerde akım yukarı çatallanıp düzleşir.

const ID := "fujinheki"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/yardim_f21.gd")


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.5)
	var root := _duvar(v)
	c.add_child(root)
	_cikis(v, pj.gp(c.global_position))
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(4.0, 0.1, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if p.get("shooter") != c_can and p.global_position.distance_to(c_can.global_position) < 3.0:
				_catal(v, p.global_position, (p.global_position - c_can.global_position).normalized())
				p.queue_free()
		for e in pj.enemies_near(c_can, c_can.global_position, 2.8):
			if e.get("velocity") != null:
				e.velocity += (e.global_position - c_can.global_position).normalized() * 6.0, Callable())
	if c is Player:
		Buffs.add("fujinheki", 4.0, {"armor": 0.6, "_name": "Rüzgâr Duvarı"})
	Sfx.play("wind", c.global_position, 0.9)
	Sfx.play("wind", c.global_position, 1.4, 0.35)   # kesintisiz hava perdesi


## Duvar (kullanıcıya bağlı, 4.2 sn): 0.2 sn'de zeminden yükselir, şeritler yukarı akar, yavaşça döner, sonda söner
static func _duvar(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	var pe := Y.serit(v, "perde", "V", {"akis": 7.0, "bosluk": 0.4, "yuru": 0.0, "salinim": 0.03})
	var tb := Y.serit(v, "taban", "V", {"akis": 4.0, "bosluk": 0.15, "yuru": 0.0})
	kok.add_child(pe)
	kok.add_child(tb)
	kok.ready.connect(func():
		O.surec(kok, 4.2, func(x: float):
			var cik := clampf(x / 0.2, 0.0, 1.0)
			var s := clampf((x - 3.95) / 0.25, 0.0, 1.0)
			pe.set_instance_shader_parameter("yuru", 2.0 * cik)
			tb.set_instance_shader_parameter("yuru", 2.0 * clampf(x / 0.1, 0.0, 1.0))
			pe.set_instance_shader_parameter("sonum", s)
			tb.set_instance_shader_parameter("sonum", s)
			pe.scale = Vector3(1.0, 0.2 + 0.8 * cik, 1.0)
			pe.rotation.y += 0.006
			tb.rotation.y = pe.rotation.y), CONNECT_ONE_SHOT)
	return kok


## Çıkış: ayak altında dairesel toz + çim dışa yatar
static func _cikis(v: Dictionary, g: Vector3) -> void:
	Y.toz(g + Vector3.UP * 0.1, 14, 2.4, Vector3.UP, 30.0, 2.0, 5.0, 0.9)
	Y.yer_tepki(g, 3.2, Vector3.ZERO, 1.0, 1.0)


## Temas: akım yukarı çatallanır (0.15 sn), sonra düzleşip söner
static func _catal(v: Dictionary, p: Vector3, nrm: Vector3) -> void:
	var yd := Vector3(nrm.x, 0.0, nrm.z)
	yd = yd.normalized() if yd.length() > 0.05 else Vector3.FORWARD
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_transform = Transform3D(Y.taban(yd), p)
	var m := Y.serit(v, "catal", "V", {"akis": 12.0, "bosluk": 0.1})
	n.add_child(m)
	Y.oynat(n, [m], 0.06, 0.09, 0.2, func(x: float):
		n.scale = Vector3(1.0 + 0.6 * x, 1.0 - 0.5 * clampf((x - 0.4) / 0.6, 0.0, 1.0), 1.0))
	Sfx.play("whoosh", p, 1.6, 0.4)
