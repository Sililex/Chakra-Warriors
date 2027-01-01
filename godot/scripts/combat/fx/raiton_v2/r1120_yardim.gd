extends RefCounted
## Raiton v2 kart 011-020 ortak yerleştirme yardımcıları (yalnız konum / zaman; görünen her şey tekniğin kendi Blender modelinden,
## malzemeler raiton_v2/ortak.gd). Hazır efekt yok.

const RO := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const MAVI := Color(0.45, 0.75, 1.0)


## Model kökü (0,0,0) → ucu Blender +Y (Godot -Z) boyunca L0 m. a → b arasına oturtur; yanal ölçek boyun kareköküyle (kırıklar sıkışmaz)
static func ara(n: Node3D, a: Vector3, b: Vector3, L0: float, yan_sinir := Vector2(0.6, 1.6)) -> void:
	var v := b - a
	var L := v.length()
	if L < 0.02:
		n.visible = false
		return
	n.visible = true
	var d := v / L
	var up := Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT
	var bs := Basis.looking_at(d, up)
	var k := L / L0
	var yan := clampf(sqrt(k), yan_sinir.x, yan_sinir.y)
	n.global_transform = Transform3D(Basis(bs.x * yan, bs.y * yan, bs.z * k), a)


## Dik kanal (model +Z Blender = Godot +Y yukarı): p tabanda, boy h (model boyu H0)
static func dik(n: Node3D, p: Vector3, h: float, H0: float, don := 0.0) -> void:
	var k := h / H0
	n.global_transform = Transform3D(Basis(Vector3.UP, don).scaled(Vector3(1.0, k, 1.0)), p)


## Kanal yaşamı: 0..t_ac kökten uca açılır, t_tut boyunca durur (kırıklar titrer), t_son içinde söner (önce ince lifler); sonra silinir
static func oynat(mi: GeometryInstance3D, t_ac: float, t_tut: float, t_son: float, titre := 0.05, sik := 18.0) -> void:
	mi.set_instance_shader_parameter("titre", titre)
	mi.set_instance_shader_parameter("sik", sik)
	mi.set_instance_shader_parameter("yuru", 0.0 if t_ac > 0.0 else 2.0)
	RO.surec(mi, t_ac + t_tut + t_son, func(x: float):
		mi.set_instance_shader_parameter("yuru", 2.0 if x >= t_ac else x / maxf(t_ac, 1e-3) * 1.05)
		mi.set_instance_shader_parameter("sonum", clampf((x - t_ac - t_tut) / maxf(t_son, 1e-3), 0.0, 1.0)))


## Kısa mavi ışık (en çok 4, gölgesiz), sn içinde söner
static func flas(p: Vector3, enerji: float, menzil: float, sn: float, renk := MAVI) -> void:
	var h := Node3D.new()
	RO.sahne().add_child(h)
	h.global_position = p
	var l := RO.isik(h, enerji, menzil, renk)
	RO.surec(h, sn, func(x: float):
		if l:
			l.light_energy = enerji * (1.0 - x / sn))


## Küçük keskin kıvılcımlar (kamera uzaklığına göre azalır, uzakta hiç)
static func kivil(p: Vector3, adet: int, yon: Vector3, ac := 70.0, hiz := Vector2(2.5, 7.0), renkler := ["E8FCFF", "64CFFF"]) -> void:
	var u := RO.kamera_uzak(p)
	if u > 45.0:
		return
	var n := adet if u < 15.0 else maxi(2, adet / 2)
	var k := RO.kivilcim(n, 0.1, yon, ac, hiz.x, hiz.y, renkler, true)
	RO.sahne().add_child(k)
	k.global_position = p
	k.get_tree().create_timer(0.8).timeout.connect(k.queue_free)


## Kemik ucu (BoneAttachment3D) ya da null; sn sonra silinir
static func kemik(pj, c: Node3D, ad: String, sn: float) -> Node3D:
	if c == null or not is_instance_valid(c):
		return null
	var ba = pj.bone_attach(c, ad)
	if ba:
		pj.free_after(sn, ba)
	return ba


## İki kemik arasında (taban → uç) kanal: her kare yeniden oturtur. Kemikler yoksa düğüm gizli kalır
static func kemik_arasi(pj, c: Node3D, mi: Node3D, kemik_a: String, kemik_b: String, L0: float, sn: float, uzat := 0.0) -> void:
	var a := kemik(pj, c, kemik_a, sn + 0.1)
	var b := kemik(pj, c, kemik_b, sn + 0.1)
	RO.sahne().add_child(mi)
	mi.visible = false
	if a == null or b == null:
		mi.queue_free()
		return
	var aw: WeakRef = weakref(a)
	var bw: WeakRef = weakref(b)
	RO.surec(mi, sn, func(_x: float):
		var x = aw.get_ref()
		var y = bw.get_ref()
		if x == null or y == null or not x.is_inside_tree() or not y.is_inside_tree():
			mi.visible = false
			return
		var pa: Vector3 = x.global_position
		var pb: Vector3 = y.global_position
		ara(mi, pa, pb + (pb - pa).normalized() * uzat, L0))


## Kök kemikte, (yon_kemik → kok_kemik) yönünde boy uzunlukta kanal (ör. dirsek ucundan geriye, topuktan aşağı); her kare
static func kemik_uc(pj, c: Node3D, mi: Node3D, kok_kemik: String, yon_kemik: String, boy: float, L0: float, sn: float) -> void:
	var a := kemik(pj, c, kok_kemik, sn + 0.1)
	var b := kemik(pj, c, yon_kemik, sn + 0.1)
	RO.sahne().add_child(mi)
	mi.visible = false
	if a == null or b == null:
		mi.queue_free()
		return
	var aw: WeakRef = weakref(a)
	var bw: WeakRef = weakref(b)
	RO.surec(mi, sn, func(_x: float):
		var x = aw.get_ref()
		var y = bw.get_ref()
		if x == null or y == null or not x.is_inside_tree() or not y.is_inside_tree():
			mi.visible = false
			return
		var pa: Vector3 = x.global_position
		var yon: Vector3 = pa - (y.global_position as Vector3)
		if yon.length() < 0.01:
			return
		ara(mi, pa, pa + yon.normalized() * boy, L0, Vector2(0.9, 1.1)))
