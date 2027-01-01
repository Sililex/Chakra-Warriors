extends RefCounted
## Raiton kart 016 · Erubō v2 (palet A): yumruk göğse, ön omuz hedefe; atılışta sırt boyunca geriye akan yaylar, dirsek başında yoğun kısa
## yaylar geriye yatar (ışık yumrukta değil dirsekte), temasta dirseğe dik küçük basınç halkası açılır.
## Oynanış eskisiyle birebir (raiton_g6.erubo): 0.22 sn / 22 hızla atılış (koşu animasyonu), sonunda kanca; yüz yönünde 1 m, 1.2 m yükseklikte
## 1.6 m küre: 1.4 hasar (knock 6, launch 10, hitstop 0.1) + 1.4 sn sersem. Eski tam beden zırh görseli yerine kendi dirsek / sırt yayları.
## Görsel: plan/blender/raiton/v2/erubo.py → data/fx_erubo.bin.

const ID := "erubo"
const RO := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const RY := preload("res://scripts/combat/fx/raiton_v2/r1120_yardim.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := RO.yukle(ID)
	if not v.is_empty():
		_govde(pj, v, c, 0.9)
	var cw: WeakRef = weakref(c)
	var on_tick = func(_pt):
		var x = cw.get_ref()
		if x != null and is_instance_valid(x) and x.get("model"):
			x.model.play("run", 0.06, 2.0)
	var on_end = func():
		var x = cw.get_ref()
		if x == null or not is_instance_valid(x):
			return
		var p: Vector3 = x.global_position + Vector3.UP * 1.2 + x.face_dir() * 1.0
		pj.anim(x, "hook", 2.0)
		if not v.is_empty():
			_halka(v, p, x.face_dir())
		for h in pj.hit(x, p, 1.6, pj.inf(x, ID, 1.4, {"knock": 6.0, "launch": 10.0, "kind": "heavy", "element": "raiton", "hitstop": 0.1})):
			pj.st(h, "stun", 1.4)
		Sfx.play("thunder", p, 1.4, 0.6)
	Jutsu._dash(c, t, 0.22, 22.0, on_tick, on_end)


## Dirsek düğümü (dirsekten geriye), ön kol örtüsü, sırt yayları; hepsi gerçek kemiklere bağlı, sn sonra söner
static func _govde(pj, v: Dictionary, c: Node3D, sn: float) -> void:
	var A := RO.simsek("A", 1.8)
	var d := RO.mi(v, "dirsek", A)
	RY.kemik_uc(pj, c, d, "RightLowerArm", "RightHand", 0.5, 0.5, sn)
	if is_instance_valid(d):
		RY.oynat(d, 0.05, sn - 0.2, 0.15, 0.02, 24.0)
	var k := RO.mi(v, "kol", RO.simsek("A", 1.4))
	RY.kemik_arasi(pj, c, k, "RightLowerArm", "RightHand", 0.3, sn)
	if is_instance_valid(k):
		RY.oynat(k, 0.05, sn - 0.25, 0.2, 0.015, 26.0)
	if RO.kamera_uzak(c.global_position) < 35.0:
		var b := RO.mi(v, "beden", RO.simsek("A", 1.4))
		RY.kemik_arasi(pj, c, b, "Hips", "Head", 0.6, 0.45)
		if is_instance_valid(b):
			RY.oynat(b, 0.04, 0.2, 0.2, 0.03, 22.0)


## Temas: dirseğe dik basınç halkası (darbe yönüne bakar), hızla açılıp söner; ışık yalnız temas noktasında
static func _halka(v: Dictionary, p: Vector3, yon: Vector3) -> void:
	var h := RO.mi(v, "halka", RO.simsek("A", 1.9))
	RO.sahne().add_child(h)
	h.global_position = p
	var f := yon.normalized() if yon.length() > 0.01 else Vector3.FORWARD
	# model halkası XZ düzleminde (normal model +Y = Godot -Z); -Z darbe yönüne
	h.global_basis = Basis.looking_at(f, Vector3.UP if absf(f.y) < 0.95 else Vector3.RIGHT)
	h.set_instance_shader_parameter("titre", 0.03)
	RO.surec(h, 0.3, func(x: float):
		var u := clampf(x / 0.15, 0.0, 1.0)
		h.scale = Vector3.ONE * (0.35 + 1.0 * (1.0 - pow(1.0 - u, 3.0)))
		h.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.2, 0.0, 1.0)))
	RY.flas(p, 4.0, 8.0, 0.18)
	RY.kivil(p, 10, f, 55.0, Vector2(3.0, 7.0), ["CBF9FF", "4FAFFF"])
