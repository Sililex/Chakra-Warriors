extends RefCounted
## Suiton: Suiren no Jutsu v2 (Suiton rehberi kart 099): kavranan kabzadan uzayan berrak su kılıcı.
## Oynanış eskisiyle birebir (suiton_g21.suiren): meşguliyet 0.6; kılıç sağ el kemiğine bağlı, 10 sn; oyuncuda 10 sn yakın dövüş x1.18
## (eski kodda da yalnız oyuncu); 9.6 sn'de kılıç dağılır, 10 sn'de bağ silinir. Erişim değişmez: görünen uç gerçek el boyunda.
## Görsel: plan/blender/suiton/v2/suiton_suiren.py → data/fx_suiton_suiren.bin. Parmaklar kapanırken bilekten çıkan akıntı doğrulur
## (0.25 sn), sırtı sürekli dalgalanır, kesici kenar beyaz ve net; hızlı savuruşta uç yörüngesinde ince hilal kalır ve damla kopar;
## süre sonunda uç kabzaya çekilir. Tek görsel kök (süre yenilense de ikinci kök kurulmaz: eski bağ da her atışta yenidir).

const ID := "suiton_suiren"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.6)
	var J := O.su("J", 0.62)
	var hp: Vector3 = pj.hand_pos(c, true)
	_cik(v, J, hp)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		var root := Node3D.new()
		ba.add_child(root)
		var kz := O.mi(v, "kabza", J, {"akis": 4.0, "dalga": 0.004})
		var bc := O.mi(v, "bicak", J, {"akis": 2.5, "dalga": 0.004, "salinim": 0.012, "kopuk": 1.0})
		root.add_child(kz)
		root.add_child(bc)
		bc.scale = Vector3(1.0, 0.02, 1.0)
		var S := {"son": Vector3.INF, "bek": 0.0, "dm": 0.0}
		O.surec(root, 10.0, func(x: float):
			var dt := root.get_process_delta_time() if root.is_inside_tree() else 1.0 / 60.0
			# 0-0.25 sn doğrulur (hafif aşar), 9.6-9.9 ucu kabzaya çekilir
			var u := clampf(x / 0.25, 0.0, 1.0)
			var boy := 1.0 + 0.12 * sin(u * PI) if u < 1.0 else 1.0
			boy *= u
			if x > 9.6:
				boy *= 1.0 - clampf((x - 9.6) / 0.3, 0.0, 1.0)
			bc.scale = Vector3(1.0, maxf(0.02, boy), 1.0)
			bc.visible = x < 9.92
			kz.visible = x < 9.92
			kz.rotation.y = x * 5.0
			if not root.is_inside_tree():
				return
			var uc := root.to_global(Vector3(0, 1.07 * boy, 0))
			var el := root.global_position
			var son: Vector3 = S["son"]
			S["son"] = uc
			S["bek"] = float(S["bek"]) - dt
			if son == Vector3.INF or dt <= 0.0 or x < 0.3 or x > 9.6:
				return
			var hiz := uc - son
			if hiz.length() / dt > 9.0 and float(S["bek"]) <= 0.0:
				S["bek"] = 0.09
				_hilal(v, J, el, uc, hiz)
				S["dm"] = float(S["dm"]) + 1.0
				if int(S["dm"]) % 3 == 0:
					_damla(v, J, uc, hiz / dt * 0.3))
		var w: WeakRef = weakref(root)
		pj.after(9.6, func():
			var r = w.get_ref()
			if r != null and is_instance_valid(r) and r.is_inside_tree():
				_cik(v, J, (r as Node3D).global_position)
				Sfx.play("water", (r as Node3D).global_position, 1.5, 0.6))
		pj.free_after(10.0, ba)
	if c is Player:
		Buffs.add("suiton_suiren", 10.0, {"melee": 1.18})
	Sfx.play("water", c.global_position, 1.3)
	Sfx.play("swing_blade", c.global_position, 1.4, 0.4)


## Avuçta kısa su sargısı (çıkış / dağılış)
static func _cik(v: Dictionary, J: Material, p: Vector3) -> void:
	var k := O.mi(v, "kabza", J, {"akis": 6.0, "dalga": 0.01})
	O.sahne().add_child(k)
	k.global_position = p
	O.surec(k, 0.35, func(x: float):
		k.scale = Vector3.ONE * (1.0 + 2.5 * x)
		k.rotation.y = x * 12.0
		k.set_instance_shader_parameter("sonum", clampf(x / 0.35, 0.0, 1.0)))
	if O.kamera_uzak(p) < 30.0:
		var dm := O.damla(8, 0.1, Vector3.UP, 80.0, 1.0, 2.5, ["E1FFFF", "40C5DE"])
		O.sahne().add_child(dm)
		dm.global_position = p
		dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)


## Uç yörüngesinde ince hilal: kılıç düzleminde, 0.25 sn'de söner
static func _hilal(v: Dictionary, J: Material, el: Vector3, uc: Vector3, hiz: Vector3) -> void:
	var x := (uc - el)
	var r := x.length()
	if r < 0.2:
		return
	x /= r
	var n := x.cross(hiz.normalized())
	if n.length() < 0.1:
		return
	n = n.normalized()
	var z := x.cross(n).normalized()
	var h := O.mi(v, "hilal", J, {"dalga": 0.0, "kopuk": 1.0})
	O.sahne().add_child(h)
	h.global_transform = Transform3D(Basis(x, n, z).scaled(Vector3.ONE * r), el)
	O.surec(h, 0.25, func(t: float):
		h.set_instance_shader_parameter("sonum", clampf(t / 0.25, 0.0, 1.0)))


static func _damla(v: Dictionary, J: Material, p: Vector3, hz0: Vector3) -> void:
	var d := O.mi(v, "damla", J, {"dalga": 0.0})
	O.sahne().add_child(d)
	d.global_position = p
	var hz := [hz0]
	O.surec(d, 0.5, func(t: float):
		var dt := d.get_process_delta_time() if d.is_inside_tree() else 1.0 / 60.0
		hz[0] += Vector3(0, -12.0 * dt, 0)
		d.global_position += (hz[0] as Vector3) * dt
		d.set_instance_shader_parameter("sonum", clampf((t - 0.3) / 0.2, 0.0, 1.0)))
