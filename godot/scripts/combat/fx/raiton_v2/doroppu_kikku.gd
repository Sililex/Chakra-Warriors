extends RefCounted
## 092 Doroppu Kikku v2 (Raiton rehberi, palet A): iki ayakla yatay uçan tekme.
## Oynanış eskisiyle birebir (raiton_g8.doroppu_kikku): hedef 10 m, meşguliyet 0.7, _jump_at(yükseklik 3, ileri 18 / hedefsiz 4),
## 0.3 sn sonra göğüs hizası + 1 m önde küre 2.0 m: hasar 1.5, knock 18, launch 4, stun 0.8; sarsıntı 0.35; sesler punch.
## Görsel: plan/blender/raiton/v2/doroppu_kikku.py → data/fx_doroppu_kikku.bin. Her topuk kemiğinin arkasında ayrı hız şeridi
## (gerçek hareket yönünün tersine), iki topuk hizasında tek geniş yatay halka; yerdeyse kesekler + yarık izi. Eski Raiton zırhı
## parıltısı (başka tekniğin görseli) kaldırıldı.

const ID := "doroppu_kikku"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const TOPRAK := ["D0A274", "90664B", "49362F"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 10.0)
	pj.busy(c, 0.7)
	pj._jump_at(c, tt, 3.0, 18.0 if tt else 4.0)
	if not v.is_empty():
		for foot in ["RightFoot", "LeftFoot"]:
			_serit(pj, c, v, foot)
	Sfx.play("whoosh", c.global_position, 1.3, 0.5)
	var cw: WeakRef = weakref(c)
	pj.after(0.3, func():
		var c2 = cw.get_ref()
		if c2 == null or not pj.live(c2):
			return
		var at: Vector3 = c2.global_position + Vector3.UP + c2.face_dir()
		var g: Vector3 = pj.gp(at)
		var yerde: bool = at.y - g.y < 2.5
		if not v.is_empty():
			_halka(v, c2, at, c2.face_dir())
			if yerde:
				_kesek(v, g, c2.face_dir())
		if yerde:
			O.YI.ekle(g, 1.6, O.YI.YARIK, 8.0, c2.face_dir(), 0.8)
		pj.hit(c2, at, 2.0, pj.inf(c2, ID, 1.5, {"knock": 18.0, "launch": 4.0, "kind": "heavy", "element": "raiton", "stun": 0.8}))
		pj.shake(0.35)
		Sfx.play("punch", at, 0.8))


## Baldır arkasında hız şeridi: topuk kemiğinde doğar, her karede topuğun gerçek hız yönünün tersine uzanır (hız arttıkça uzar);
## 0.45 sn sonra uçtan köke söner. İki ayak ayrı şerit (tek tüpe birleşmez).
static func _serit(pj, c: Node3D, v: Dictionary, foot: String) -> void:
	var ba = pj.bone_attach(c, foot)
	if ba == null:
		return
	var s := O.mi(v, "serit", O.simsek("A"), {"titre": 0.015, "sik": 24.0})
	O.sahne().add_child(s)
	s.global_position = ba.global_position
	var onceki := [ba.global_position]
	var bw: WeakRef = weakref(ba)
	var cw: WeakRef = weakref(c)
	O.surec(s, 0.5, func(x: float):
		var b = bw.get_ref()
		var cc = cw.get_ref()
		if b == null or not is_instance_valid(b) or not b.is_inside_tree():
			return
		var p: Vector3 = b.global_position
		var hiz: Vector3 = (p - (onceki[0] as Vector3)) * 60.0
		onceki[0] = p
		var geri: Vector3 = -hiz.normalized() if hiz.length() > 1.0 else (-(cc.face_dir() as Vector3) if cc != null and is_instance_valid(cc) else Vector3.BACK)
		var boy := clampf(hiz.length() * 0.12, 0.4, 2.2)
		s.global_transform = Transform3D(Basis.looking_at(geri, Vector3.UP if absf(geri.y) < 0.95 else Vector3.RIGHT) * Basis.from_scale(Vector3(1, 1, boy)), p)
		s.set_instance_shader_parameter("yuru", clampf(x / 0.08, 0.0, 1.0) * 1.05)
		s.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.2, 0.0, 1.0)))
	pj.free_after(0.55, ba)


## Tek geniş darbe halkası: iki topuk hizasında, ileri bakar, 0.06 sn'de açılır, 0.3 sn'de söner; kısa ışık ve kıvılcım
static func _halka(v: Dictionary, c: Node3D, at: Vector3, d: Vector3) -> void:
	var h := O.mi(v, "halka", O.simsek("A"), {"titre": 0.03, "sik": 20.0})
	O.sahne().add_child(h)
	h.global_position = at
	var dd := Vector3(d.x, 0.0, d.z).normalized() if Vector3(d.x, 0.0, d.z).length() > 0.1 else Vector3.FORWARD
	h.global_basis = Basis.looking_at(dd, Vector3.UP)
	var l := O.isik(h, 4.0, 8.0)
	O.surec(h, 0.36, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.06, 0.0, 1.0), 2.0)
		h.scale = Vector3.ONE * (0.4 + 0.75 * u + 0.25 * x)
		h.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.28, 0.0, 1.0))
		if l:
			l.light_energy = 4.0 * maxf(0.0, 1.0 - x / 0.15))
	if O.kamera_uzak(at) < 30.0:
		var k := O.kivilcim(10, 0.4, dd, 70.0, 3.0, 8.0, ["CBF9FF", "4FAFFF"])
		O.sahne().add_child(k)
		k.global_position = at
		k.get_tree().create_timer(0.6).timeout.connect(k.queue_free)


## Yerde: tekmenin altından ileri fırlayan küçük kesekler (taşta keskin kıvılcım yerine kuru toprak parçası)
static func _kesek(v: Dictionary, g: Vector3, d: Vector3) -> void:
	if O.kamera_uzak(g) > 45.0:
		return
	var kk := Node3D.new()
	O.sahne().add_child(kk)
	kk.global_position = g
	var parca: Array = []
	for k in 4:
		var m := O.mi(v, "kesek%d" % (k % 3), O.govde(TOPRAK))
		kk.add_child(m)
		parca.append([m, d * randf_range(2.0, 4.5) + Vector3.UP * randf_range(2.5, 4.5) + d.cross(Vector3.UP) * randf_range(-2.0, 2.0), Vector3(randf(), randf(), randf()) * 8.0])
	O.surec(kk, 0.6, func(x: float):
		for e in parca:
			var m: MeshInstance3D = e[0]
			m.position = (e[1] as Vector3) * x + Vector3(0, -9.0, 0) * x * x + Vector3.UP * 0.1
			m.rotation = (e[2] as Vector3) * x
			m.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.2, 0.0, 1.0)))
