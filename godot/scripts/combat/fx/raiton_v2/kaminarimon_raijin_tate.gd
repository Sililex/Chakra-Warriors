extends RefCounted
## Raiton: Raijin no Tate v2 (Raiton rehberi kart 066, palet E): önde dönen elektrik kalkanı.
## Oynanış eskisiyle birebir (raiton_g2.raijin_tate): meşguliyet 0.4; kalkan 5 sn boyunca kullanıcının 1.2 m yukarısı + 1.3 m önünde,
## bakış yönünü izler; 5 sn boyunca her 0.06 sn'de merkeze 2 m'den yakın (kendine ait olmayan) her mermi söner.
## Görsel: plan/blender/raiton/v2/kaminarimon_raijin_tate.py → data/fx_kaminarimon_raijin_tate.bin. Ön kol kalkarken merkezden kırık ışınlar
## dışa yürür; çeper (üç kırık yay + altı yük düğümü) hızla döner, orta yüz seyrek; yönü kullanıcıyla döner. Önden gelen mermiye en yakın
## (dönen) düğümden kısa kanal atlar; engellenen sektörde kısa yanma ve sönme. Arkadan gelen atışa kanal / parıltı yok.

const ID := "kaminarimon_raijin_tate"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const SURE := 5.0


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.4)
	var k := Node3D.new()
	O.sahne().add_child(k)
	var f0: Vector3 = c.face_dir()
	k.global_transform = Transform3D(Basis.looking_at(f0, Vector3.UP), c.global_position + Vector3.UP * 1.2 + f0 * 1.3)
	var cem: MeshInstance3D = null
	var isn: MeshInstance3D = null
	if not v.is_empty():
		cem = O.mi(v, "sert_cember", O.simsek("E", 1.6), {"yuru": 0.0, "titre": 0.03, "sik": 20.0})
		isn = O.mi(v, "sert_isin", O.simsek("E", 1.5), {"yuru": 0.0, "titre": 0.04, "sik": 16.0})
		k.add_child(cem)
		k.add_child(isn)
	var l := O.isik(k, 0.0, 5.0)
	var cw: WeakRef = weakref(c)
	var don := [0.0]
	O.surec(k, SURE + 0.3, func(x: float):
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx):
			if x < SURE:
				k.queue_free()
			return
		var f: Vector3 = cx.face_dir()
		if x < SURE:
			k.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP), cx.global_position + Vector3.UP * 1.2 + f * 1.3)
		don[0] = x * 9.0
		k.set_meta("don", don[0])
		var ac := clampf(x / 0.18, 0.0, 1.0)
		var son := clampf((x - SURE) / 0.3, 0.0, 1.0)
		if cem:
			cem.rotation.z = don[0]
			cem.set_instance_shader_parameter("yuru", clampf((x - 0.08) / 0.12, 0.0, 1.0) * 1.05)
			cem.set_instance_shader_parameter("sonum", son)
			isn.rotation.z = -x * 2.5
			isn.set_instance_shader_parameter("yuru", ac * 1.05)
			isn.set_instance_shader_parameter("guc", 0.7 + 0.3 * sin(x * 23.0))
			isn.set_instance_shader_parameter("sonum", maxf(son, 0.35 * clampf((x - 0.4) / 0.3, 0.0, 1.0)))   # orta yüz seyrekleşir
		if l:
			l.light_energy = 2.0 * ac * (1.0 - son))
	var kw: WeakRef = weakref(k)
	pj.every(SURE, 0.06, func(_i, _k):
		var kx = kw.get_ref()
		var cx = cw.get_ref()
		if not pj.live(cx) or kx == null:
			return
		var m: Vector3 = kx.global_position
		for pr in pj.get_tree().get_nodes_in_group("projectiles"):
			if pr.get("shooter") != cx and pr.global_position.distance_to(m) < 2.0:
				if not v.is_empty():
					_yak(v, kx, pr.global_position)
				pr.queue_free(), Callable())
	Sfx.play("chidori", c.global_position, 1.5)


## Engelleme: mermiye en yakın dönen düğüm; mermi önden geliyorsa düğümden kısa kanal atlar; sektörde kısa yanma
static func _yak(v: Dictionary, k: Node3D, hp: Vector3) -> void:
	var b: Basis = k.global_basis
	var m: Vector3 = k.global_position
	var don: float = float(k.get_meta("don", 0.0))
	var best := m
	var ba := 0.0
	for j in 6:
		var a := j * TAU / 6.0 + don
		var q: Vector3 = m + b.x * cos(a) + b.y * sin(a)
		if q.distance_to(hp) < best.distance_to(hp):
			best = q
			ba = a
	var onde: bool = (hp - m).dot(-b.z) > -0.1
	var y := Node3D.new()
	O.sahne().add_child(y)
	y.global_position = best
	var yn := O.mi(v, "sert_yanik", O.simsek("E", 1.8), {"titre": 0.03, "sik": 24.0, "yuru": 0.0})
	y.add_child(yn)
	var dis: Vector3 = (b.x * cos(ba) + b.y * sin(ba)).normalized()
	y.global_basis = Basis.looking_at(-b.z, dis) if absf(dis.dot(b.z)) < 0.95 else b
	O.surec(y, 0.3, func(x: float):
		yn.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 1.05)
		yn.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.22, 0.0, 1.0)))
	if onde and best.distance_to(hp) > 0.1:
		var kn := Node3D.new()
		O.sahne().add_child(kn)
		kn.global_transform = Transform3D(Basis.looking_at((hp - best).normalized(), Vector3.UP if absf((hp - best).normalized().y) < 0.95 else Vector3.RIGHT), best)
		kn.scale = Vector3(1, 1, best.distance_to(hp))
		var km := O.mi(v, "sert_yak", O.simsek("E", 1.9), {"titre": 0.04, "sik": 30.0, "yuru": 0.0})
		kn.add_child(km)
		var l := O.isik(kn, 2.0, 4.0)
		O.surec(kn, 0.25, func(x: float):
			km.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 1.0) * 1.05)
			km.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.17, 0.0, 1.0))
			if l:
				l.light_energy = 2.0 * (1.0 - x / 0.25))
	Sfx.play("zap", hp, 1.6, 0.4)
