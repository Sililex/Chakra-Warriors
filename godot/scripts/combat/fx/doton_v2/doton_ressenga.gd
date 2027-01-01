extends RefCounted
## Doton: Ressenga v2 (Doton rehberi kart 019, palet A): kol ekseninde dönen matkap yumruk.
## Oynanış eskisiyle birebir (DotonFXD.ressenga): hedef 7 m, hedefe atılış (ileri 14, hedef yoksa 3), meşguliyet 0.9; 0.35 sn'de
## (atan yaşıyorsa) çapraz yumruk hareketi, 1.4 m önde yarık zemin (4 x destan) + 2.2 m içine hasar 1.8 (itme 14, ağır, doton, kanama 2).
## Görsel: plan/blender/doton/v2/doton_ressenga.py → data/fx_doton_ressenga.bin.
##   0.00-0.15 önkolda dirsekten bileğe üst üste eğimli taş çıkıntılar dizilir (dönmez), yumruğu sivri taş matkap sarar
##   koşu      matkabın YALNIZ dış olukları kemik ekseninde döner (kol kemiği dönmez), hız artar; arkasına ince kırıntı
##   0.35      temas: dönüş yönünde toz ve kısa iki kollu sarmal çatlak, birkaç parça dönüş yönüne savrulur (ıska olsa da
##             yalnız zemin tepkisi; hedef parlaması yok)
##   0.60-0.90 matkap ve çıkıntılar çözülür

const ID := "doton_ressenga"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const D := preload("res://scripts/combat/fx/doton_v2/d1724_ortak.gd")


static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s = size * VFX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 7.0)
	var d = pj._jump_at(c, tt, 0.0, 14.0 if tt else 3.0)
	pj.busy(c, 0.9)
	_kol(pj, v, c)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(0.6, 0.1, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if pj.live(c_can):
			D.toz(c_can.global_position + Vector3.UP * 1.0 + d * 1.2, 4, 0.2, -d + Vector3.UP * 0.3, 35.0, 2.0, 5.0, "A", 0.45, O.kamera_uzak(c_can.global_position)), Callable())
	pj.after(0.35, func():
		if not pj.live(c):
			return
		pj.anim(c, "cross", 1.6)
		var at = pj.gp(c.global_position + d * 1.4)
		_zone(at, 4.0)
		_temas(v, at, d)
		pj.hit(c, at + Vector3.UP, 2.2, pj.inf(c, ID, 1.8, {"knock": 14.0, "kind": "heavy", "element": "doton", "bleed": 2.0}))
		Sfx.play("earth", at, 1.0))


## kemiğe bağlı kök: iskelet ölçeğini dengeler (metre cinsinden model)
static func _kemik(pj, c: Node3D, kemik: String) -> Array:
	var ba = pj.bone_attach(c, kemik)
	if ba == null:
		return []
	var root := Node3D.new()
	ba.add_child(root)
	var p = ba.get_parent()
	if p is Node3D:
		var sc: Vector3 = (p as Node3D).global_basis.get_scale()
		var k := (sc.x + sc.y + sc.z) / 3.0
		if k > 0.0001:
			root.scale = Vector3.ONE / k
	pj.free_after(0.9, ba)
	return [ba, root]


static func _kol(pj, v: Dictionary, c: Node3D) -> void:
	var tas := O.tas("A")
	var el := _kemik(pj, c, "RightHand")
	var ok := _kemik(pj, c, "RightLowerArm")
	var kol: MeshInstance3D = null
	if not ok.is_empty():
		kol = O.mi(v, "tas_kol", tas)
		(ok[1] as Node3D).add_child(kol)
	if el.is_empty():
		return
	var piv := Node3D.new()
	(el[1] as Node3D).add_child(piv)
	var mk := O.mi(v, "sert_matkap", tas)
	piv.add_child(mk)
	var ses := [false, 0.0]
	var kol_kutu := [kol]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(piv, 0.88, func(x: float):
		var kol_can = VFX.canli(kol_kutu)
		var kur := D.geri(0.0, 0.15, x, 1.3)
		piv.scale = Vector3(maxf(0.05, kur), maxf(0.05, kur), maxf(0.05, kur))
		# yalnız matkap oluğu döner: hız 0.35'e dek artar (tur/sn ~ 3 → 7), sonra yavaşlar
		var w := lerpf(18.0, 44.0, D.ss(0.0, 0.35, x)) * (1.0 - 0.6 * D.ss(0.5, 0.85, x))
		mk.rotation.y = fmod(mk.rotation.y + w * maxf(0.0, x - ses[1]), TAU)
		ses[1] = x
		mk.set_instance_shader_parameter("titre", 0.004 * D.ss(0.1, 0.3, x))
		mk.set_instance_shader_parameter("sonum", D.ss(0.62, 0.88, x))
		if kol_can and is_instance_valid(kol_can):
			# önkol çıkıntıları dirsekten bileğe dizilir (A sırası), sonda çözülür
			kol_can.set_instance_shader_parameter("sonum", maxf(1.0 - D.ss(0.0, 0.14, x) * 1.2, D.ss(0.6, 0.86, x)))
		if x > 0.05 and not ses[0]:
			ses[0] = true
			Sfx.play("earth", piv.global_position, 1.6, 0.35))


## temas: dönüş yönünde toz, kısa sarmal çatlak, dönüş yönüne savrulan parçalar
static func _temas(v: Dictionary, at: Vector3, d: Vector3) -> void:
	var uzak := O.kamera_uzak(at)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.basis = D.yaw_baz(d)
	var sm := D.yer_mi(v, "sarmal", D.yer_mat("T", at, 2.2), 2.5)
	sm.set_instance_shader_parameter("sonum", 1.0)
	kok.add_child(sm)
	O.surec(kok, 2.6, func(x: float):
		sm.set_instance_shader_parameter("sonum", 1.0 - D.ss(0.0, 0.18, x) + D.ss(2.0, 2.6, x))
		sm.rotation.y = -0.6 * D.ss(0.0, 0.18, x))   # açılırken dönüş yönünde kıvrılır
	var yan := d.cross(Vector3.UP).normalized()
	var tas := O.tas("A")
	if uzak < 45.0:
		for i in 5:
			var a := randf_range(-0.5, 0.5)
			var h := (yan * randf_range(3.0, 5.5) + d * randf_range(1.0, 3.0)).rotated(Vector3.UP, a) + Vector3.UP * randf_range(2.5, 4.5)
			D.parca(v, "tas_kirinti_%d" % (i % 2), tas, at + Vector3.UP * 0.4, h, randf_range(0.8, 1.3), 1.0)
	D.toz(at + Vector3.UP * 0.3, 20, 0.5, (yan + d * 0.5 + Vector3.UP * 0.5).normalized(), 40.0, 3.0, 7.0, "T", 0.8, uzak)
