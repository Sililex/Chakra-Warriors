extends RefCounted
## Fūton: Hien v2 (Fūton rehberi kart 035, palet B): chakra bıçağından ayrılan uzun kesikler.
## Oynanış eskisiyle birebir (futon_g8.sarutobi_hien): iki elde chakra bıçağı 1.6 sn, "hien" güçlendirmesi 10 sn (erim 1.8, yakın
## dövüş 1.15; oyuncu ve yapay zekâ), meşguliyet 0.9, hedef 8 m (varsa atılış 8), 0.8 sn boyunca 0.2 sn arayla dört savuruş:
## 1.8 m önde 2.1 yarıçap isabet (hasar 0.4, savurma 4, hafif, kanama 1.0); isabette eski yakın dövüş sarsıntısı (0.4).
## Görsel: plan/blender/futon/v2/sarutobi_hien.py → data/fx_sarutobi_hien.bin.
## Elde: her bıçağın metal kenarına paralel, ucun 0.9 m ötesine uzanan soluk uzantı (bıçak ekseni modelin kendi kutusundan bulunur).
## Savuruş: uzantının dış bölümü ince hilal olarak kopar, isabet erimi kadar (≈3.3 m) ilerler ve lekeli kenarla yırtılarak söner;
## elde kalan kaplama sürer. Hedefte kesik çizgisi yalnız gerçek isabette.

const ID := "sarutobi_hien"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")


static func _tut(c: Node3D, id: String, sn: float, el := "Right") -> Node3D:
	var m = c.get("model")
	return m.hold_temp(id, sn, el) if m != null and m.has_method("hold_temp") else null


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	for el in [["chakra_bicak", "Right"], ["chakra_bicak_sol", "Left"]]:
		var n := _tut(c, el[0], 1.6, el[1])
		if n and not v.is_empty():
			_uzanti(v, n, 1.6)
	if c is Player:
		Buffs.add("hien", 10.0, {"reach": 1.8, "melee": 1.15})
	elif c.has_method("add_buff"):
		c.add_buff("hien", 10.0, {"reach": 1.8, "melee": 1.15})
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 8.0)
	if tt:
		pj._jump_at(c, tt, 0.0, 8.0)
	var tut := {"c": c, "tt": tt}   # gecikmeli lambdalar düğümü doğrudan yakalamaz (silinmiş yakalama hatası)
	pj.every(0.8, 0.2, func(i, _k):
		if not is_instance_valid(tut["c"]) or not pj.live(tut["c"]):
			return
		var cc = tut["c"]
		var hd: Node3D = tut["tt"] if is_instance_valid(tut["tt"]) else null
		pj.anim(cc, ["slash_a", "slash_b"][i % 2], 2.0)
		var d = pj.fwd(cc, hd)
		if not v.is_empty():
			_hilal(v, cc.global_position + Vector3.UP * 1.1 + d * 0.7, d, i)
		var hs = pj.hit(cc, cc.global_position + Vector3.UP + d * 1.8, 2.1, pj.inf(cc, ID, 0.4, {"knock": 4.0, "kind": "light", "bleed": 1.0}))
		if not hs.is_empty():
			pj.shake(0.4)
			if not v.is_empty():
				_kesik(v, (hs[0] as Node3D).global_position + Vector3.UP * 1.05, d, i)
		Sfx.play("wind", cc.global_position, 1.8, 0.5)
		Sfx.play("swing_blade", cc.global_position, 1.25, 0.5), Callable())


## Bıçak ekseni: tutulan modelin kendi kutusunun en uzun ekseni (düğüm uzayında), yönü kutunun ağırlık tarafına; [eksen, uç uzaklığı]
static func _eksen(n: Node3D) -> Array:
	var ab := AABB()
	var ilk := true
	var ms: Array = n.find_children("*", "MeshInstance3D", true, false)
	if n is MeshInstance3D:
		ms.append(n)
	var inv := n.global_transform.affine_inverse()
	for m in ms:
		var mm := m as MeshInstance3D
		if mm.mesh == null:
			continue
		var a: AABB = (inv * mm.global_transform) * mm.get_aabb()
		ab = a if ilk else ab.merge(a)
		ilk = false
	if ilk:
		return [Vector3(0, 0, 1), 0.33]
	var ax := ab.get_longest_axis().normalized()
	var cm := ab.get_center().dot(ax)
	if cm < 0.0:
		ax = -ax
		cm = -cm
	return [ax, cm + ab.get_longest_axis_size() * 0.5]


## Elde kalan uzantı: bıçağın ortasından ucun 0.9 m ötesine; akan kesik çizgi + uçta hafif salınım; tutuş bitmeden söner
static func _uzanti(v: Dictionary, n: Node3D, sure: float) -> void:
	var e := _eksen(n)
	var ax: Vector3 = e[0]
	var uc: float = e[1]
	var olc := n.global_basis.get_scale().x
	var boy := (uc * 0.5 + 0.9 / maxf(olc, 0.01))
	var m := O.mi(v, "uzanti", O.akim("B"), {"yuru": 0.0, "akis": 5.0, "bosluk": 0.2, "salinim": 0.015})
	n.add_child(m)
	var yan := Vector3.UP if absf(ax.y) < 0.9 else Vector3.RIGHT
	m.transform = Transform3D(Basis.looking_at(ax, yan) * Basis.from_scale(Vector3(1.0 / maxf(olc, 0.01), 1.0 / maxf(olc, 0.01), boy)), ax * uc * 0.5)
	O.surec(m, sure - 0.02, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.12, 0.0, 1.0) * 2.0)
		m.set_instance_shader_parameter("sonum", clampf((x - (sure - 0.25)) / 0.22, 0.0, 1.0)))


## Kopan hilal: 0.2 sn'de 3.3 m ilerler ve genişler, sonra lekeli kenarla yırtılıp söner; ters savuruşta ters yatık
static func _hilal(v: Dictionary, p: Vector3, d: Vector3, i: int) -> void:
	var h := O.mi(v, "hilal", O.akim("B"), {"yuru": 0.0, "akis": 8.0, "bosluk": 0.06})
	O.sahne().add_child(h)
	h.global_position = p
	var yuk := d.cross(Vector3.UP).cross(d).normalized()
	var b := Basis.looking_at(d, yuk if yuk.length() > 0.1 else Vector3.UP).rotated(d, 0.35 if i % 2 == 0 else -0.35)
	O.surec(h, 0.38, func(x: float):
		var u := clampf(x / 0.2, 0.0, 1.0)
		var e := 1.0 - (1.0 - u) * (1.0 - u)
		h.global_position = p + d * 3.3 * e
		h.global_basis = b.scaled(Vector3.ONE * lerpf(0.75, 1.45, e))
		h.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 2.0)
		h.set_instance_shader_parameter("sonum", clampf((x - 0.16) / 0.22, 0.0, 1.0)))


## Gerçek isabet: hedefin önünde tek ince çizgi açılır ve kapanır
static func _kesik(v: Dictionary, p: Vector3, d: Vector3, i: int) -> void:
	var k := O.mi(v, "kesik", O.akim("B"), {"yuru": 2.0, "akis": 0.0, "bosluk": 0.0})
	O.sahne().add_child(k)
	k.global_position = p - d * 0.35
	var yan := d.cross(Vector3.UP).normalized()
	if yan.length() < 0.1:
		yan = Vector3.RIGHT
	var b := Basis.looking_at(yan, Vector3.UP).rotated(d, 0.45 if i % 2 == 0 else -0.45)
	O.surec(k, 0.26, func(x: float):
		var u := clampf(x / 0.06, 0.0, 1.0)
		k.global_basis = b * Basis.from_scale(Vector3(1.0, 1.0, lerpf(0.2, 1.4, u)))
		k.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.18, 0.0, 1.0)))
	Sfx.play("hit_blade", p, 1.2, 0.6)
