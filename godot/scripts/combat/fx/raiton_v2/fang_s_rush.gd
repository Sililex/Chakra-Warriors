extends RefCounted
## Raiton kart 017 · Fang's Rush v2 (palet J): elde gerçek Kiba (silah şartı); bıçakların kesici kenarında ince düz akım, sırtta kırık yaylar.
## Atılışta iki kesici kenar paralel iz bırakır, uçlar hedefte dar bir V'de buluşur; temas eden ağızdan dışa kısa çentikler savrulur.
## Oynanış eskisiyle birebir (raiton_g13.fang_s_rush): menzil 12, meşguliyet 0.8, hedefe atılış (ileri 22 / hedefsiz 8), 0.2 sn'de
## slash_c; yüz yönünde 1 m + 0.6'da 2.2 m küre: 1.6 hasar (knock 10, sersem 0.5); ıslak zemin şoku (0.9); sarsıntı 0.45 / 0.3.
## Görsel: plan/blender/raiton/v2/fang_s_rush.py → data/fx_fang_s_rush.bin. Bıçak kökleri doğru elleri izler (sağ / sol el kemiği).

const ID := "fang_s_rush"
const RO := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const RY := preload("res://scripts/combat/fx/raiton_v2/r1120_yardim.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := RO.yukle(ID)
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 0.8)
	if not v.is_empty():
		_akim(pj, v, c, 0.8, "RightHand")
		_akim(pj, v, c, 0.8, "LeftHand")
	var bas := [pj.hand_pos(c, true), pj.hand_pos(c, false)]
	var d: Vector3 = pj._jump_at(c, tt, 0.0, 22.0 if tt else 8.0)
	var cw: WeakRef = weakref(c)
	pj.after(0.2, func():
		var x = cw.get_ref()
		if x == null or not pj.live(x):
			return
		pj.anim(x, "slash_c", 1.8)
		var at: Vector3 = x.global_position + Vector3.UP * 1.1 + d * 1.0
		if not v.is_empty():
			_isir(v, at + d * 0.3, d, bas)
		var hs = pj.hit(x, at + d * 0.6, 2.2, pj.inf(x, ID, 1.6, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.5}))
		if not v.is_empty():
			for e in hs:
				if is_instance_valid(e):
					_centik(v, (e as Node3D).global_position + Vector3.UP * 1.1, d)
		RaitonLib.wet_shock(at + d * 0.6, 0.9)
		pj.shake(0.45 if not hs.is_empty() else 0.3)
		Sfx.play("thunder", at, 1.6, 0.5)
		Sfx.play("clink", at, 1.4, 0.5))   # çift metal ıslığı


## Bıçak akımı: el kemiğinde, eski silah ekiyle aynı eksen (bıçak el +Z); kenar ince, sırt kırık
static func _akim(pj, v: Dictionary, c: Node3D, sn: float, el: String) -> void:
	var ba := RY.kemik(pj, c, el, sn + 0.1)
	if ba == null:
		return
	var mi := RO.mi(v, "akim", RO.simsek("J", 1.7))
	ba.add_child(mi)
	mi.rotation_degrees = Vector3(0, 180, 0)
	RY.oynat(mi, 0.08, sn - 0.2, 0.12, 0.012, 26.0)


## Temas: iki elin çıkış yerinden gelen paralel kenar izleri dar V'de buluşur
static func _isir(v: Dictionary, uc: Vector3, d: Vector3, bas: Array) -> void:
	var J := RO.simsek("J", 1.8)
	var f := Vector3(d.x, 0.0, d.z).normalized() if Vector2(d.x, d.z).length() > 0.05 else Vector3.FORWARD
	var yan := f.cross(Vector3.UP).normalized()
	var V := RO.mi(v, "isir", J)
	RO.sahne().add_child(V)
	V.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP), uc)
	RY.oynat(V, 0.04, 0.1, 0.15, 0.02, 24.0)
	for k in 2:
		var a: Vector3 = bas[k]
		var b: Vector3 = uc - f * 0.9 + yan * (0.45 if k == 0 else -0.45)
		if a.distance_to(b) < 0.5:
			continue
		var iz := RO.mi(v, "iz", J)
		RO.sahne().add_child(iz)
		RY.ara(iz, a, b, 6.0, Vector2(1.0, 1.0))
		RY.oynat(iz, 0.05, 0.08, 0.2, 0.01, 20.0)
	RY.flas(uc, 5.0, 9.0, 0.2)


## İsabet eden gövdede ağızdan dışa savrulan kısa çentikler (yalnız gerçek temasta)
static func _centik(v: Dictionary, p: Vector3, d: Vector3) -> void:
	var c := RO.mi(v, "centik", RO.simsek("J", 1.7))
	RO.sahne().add_child(c)
	c.global_position = p
	c.rotation = Vector3(randf_range(-0.4, 0.4), atan2(-d.x, -d.z), randf_range(-0.4, 0.4))
	RY.oynat(c, 0.03, 0.06, 0.12, 0.03, 30.0)
	RY.kivil(p, 8, d, 70.0, Vector2(3.0, 7.0), ["EDFAFF", "6AD4FF"])
