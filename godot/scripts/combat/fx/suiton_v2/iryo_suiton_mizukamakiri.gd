extends RefCounted
## Iryō Suiton: Mizukamakiri v2 (Suiton rehberi kart 078): ön kollardan çıkan iki dirsekli su orağı. İnce kıvrık pençeler bilek dışından
## açılır (dirsekler gövdeye yakın), ilk kesik içeri, ikinci karşı çapraza; kesici iç kenar berrak, sırt taraklı. Her kesikte ince bir
## hilal kesit kalır; sıçrama yalnız gerçek temasta. Son harekette pençeler kol boyunca geri akar.
## Oynanış eskisiyle birebir (suiton_g10.iryo_suiton_mizukamakiri): menzil 6, hedefe atılma (ileri 10, hedef yoksa 3), meşguliyet 0.7,
## 0.2 / 0.38 sn'de slash_a / slash_b (1.8 hız), önde 1.2 m, yarıçap 1.8 vuruş: 0.8 hasar, knock 4, heavy, bleed 3; "water" sesi.
## Görsel: plan/blender/suiton/v2/iryo_suiton_mizukamakiri.py → data/fx_iryo_suiton_mizukamakiri.bin

const ID := "iryo_suiton_mizukamakiri"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _yum(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 6.0)
	pj._jump_at(c, tt, 0.0, 10.0 if tt else 3.0)
	pj.busy(c, 0.7)
	var h := {"c": c}   # gecikmeli işlerde silinmiş düğüm yakalanmasın
	if not v.is_empty():
		for side in [true, false]:
			_kama(pj, v, h, side)
	for k in 2:
		pj.after(0.2 + k * 0.18, func():
			var cc = h["c"]
			if not is_instance_valid(cc) or not pj.live(cc):
				return
			pj.anim(cc, "slash_a" if k == 0 else "slash_b", 1.8)
			var fd: Vector3 = cc.face_dir()
			var at: Vector3 = cc.global_position + Vector3.UP * 1.1 + fd * 1.2
			var hs: Array = pj.mhit(cc, at, 1.8, pj.inf(cc, "iryo_suiton_mizukamakiri", 0.8, {"knock": 4.0, "kind": "heavy", "element": "suiton", "bleed": 3.0}))
			if not v.is_empty():
				_kesik(v, at, fd, k)
				for e in hs:
					if is_instance_valid(e):
						_sicra(v, (e as Node3D).global_position + Vector3.UP * 1.1, fd)
			Sfx.play("swing_blade", at, 1.3 + 0.15 * k, 0.6))
	Sfx.play("water", c.global_position, 1.5)


## Bilek dışından açılan pençe: 0-0.2 açılır, iki kesikte savrulur, 0.6-0.8 kol boyunca geri akar (bilek kemiğini izler)
static func _kama(pj, v: Dictionary, h: Dictionary, side: bool) -> void:
	var m := O.mi(v, "kama", O.su("J"), {"dalga": 0.012, "akis": 3.0, "salinim": 0.02, "kopuk": 1.0, "sonum": 1.0})
	O.sahne().add_child(m)
	var sg := 1.0 if side else -1.0
	O.surec(m, 0.82, func(x: float):
		var cc = h["c"]
		if not is_instance_valid(cc):
			m.visible = false
			return
		var el: Vector3 = pj.hand_pos(cc, side)
		var fd: Vector3 = cc.face_dir()
		fd.y = 0.0
		fd = fd.normalized() if fd.length() > 0.05 else Vector3.FORWARD
		var b := Basis.looking_at(fd, Vector3.UP)
		# kesik savruluşu: k=0 (0.2) sağ içe, k=1 (0.38) sol karşı çapraz
		var sav := 0.0
		for k in 2:
			var tk := 0.2 + 0.18 * k
			var u := (x - tk + 0.06) / 0.16
			if u > 0.0 and u < 1.0:
				var yon := (1.0 if (k == 0) == side else -0.35)
				sav += yon * sin(u * PI) * 0.9
		b = b.rotated(Vector3.UP, -sg * sav) * Basis(Vector3.FORWARD, 0.25 * sg)
		# açılma / geri akma: A sırası uçtan (uç önce kaybolur, önce kök belirir)
		var ac := _yum(x / 0.2)
		var geri := _yum((x - 0.6) / 0.2)
		m.set_instance_shader_parameter("sonum", clampf(1.0 - ac + geri, 0.0, 1.0))
		m.global_transform = Transform3D(b * Basis.from_scale(Vector3(sg, 1.0, 1.0) * (0.85 + 0.15 * ac)), el))


## Kesik izi: ince hilal, 0.25 sn
static func _kesik(v: Dictionary, at: Vector3, fd: Vector3, k: int) -> void:
	var m := O.mi(v, "kesik", O.su("J"), {"dalga": 0.0, "akis": 6.0, "kopuk": 1.0})
	O.sahne().add_child(m)
	var b := Basis.looking_at(fd, Vector3.UP)
	b = b * Basis(Vector3.FORWARD, -0.7 if k == 0 else 0.7)
	m.global_transform = Transform3D(b, at - fd * 0.9)
	O.surec(m, 0.25, func(x: float):
		m.scale = Vector3.ONE * (0.8 + 0.35 * _yum(x / 0.08))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.06) / 0.19, 0.0, 1.0)))


## Gerçek temas: kısa yelpaze sıçrama
static func _sicra(v: Dictionary, p: Vector3, fd: Vector3) -> void:
	var m := O.mi(v, "sicra", O.su("J"), {"dalga": 0.0, "akis": 2.0, "kopuk": 1.0})
	O.sahne().add_child(m)
	m.global_position = p
	m.look_at(p + fd, Vector3.UP)
	O.surec(m, 0.35, func(x: float):
		m.scale = Vector3.ONE * (0.4 + 1.0 * _yum(x / 0.12))
		m.global_position = p + Vector3.DOWN * 0.6 * x * x
		m.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.23, 0.0, 1.0)))
