extends RefCounted
## Raitoningu Sutorēto v2 (Raiton rehberi kart 060, palet A): Raiton Chakra Modu'nda koşudan tam hız düz yumruk.
## Oynanış eskisiyle birebir (raiton_g7.raiton_sutoreeto): meşguliyet 0.7, menzil 14; hedefe atılma (yukarı 0.4, ileri 16); 0.2 sn'de
## önde 8 m / ±20° / 2.5 m bölge vuruşu hasar 2.0 (knock 22, heavy, stun 0.6, hitstop 0.12); ıslak zeminde iletim (wet_shock 1.6);
## sarsıntı 0.7. Mod şartı eskisi gibi tekniğin kendi kaydında (burada değişmedi).
## Görsel: plan/blender/raiton/v2/raiton_sutoreeto.py → data/fx_raiton_sutoreeto.bin. Atılış boyunca (1 sn) gövdede omuz / sırt yayları
## (yüzün önü açık) ve ön kolda dirsekten yumruğa kısa yaylar (kemiği her karede izler); yerde başlangıçtan bugünkü konuma uzayan iki
## adım izi. Temas anında hız çizgileri yumruk boğumlarına yığılır, önde kısa kırık basınç halkası + ileri kısa çatallar; koşu yolunda iz.

const ID := "raiton_sutoreeto"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const H := preload("res://scripts/combat/fx/raiton_v2/_r51_yardim.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	_beden(pj, v, c, 1.0)
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 14.0)
	var d: Vector3 = pj._jump_at(c, tt, 0.4, 16.0)
	var g0: Vector3 = pj.gp(c.global_position)
	_adim(pj, v, c, g0, d)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		var at: Vector3 = c.global_position + Vector3.UP * 1.2 + d * 1.2
		_temas(v, pj.live_hand(c, true), d)
		var g1: Vector3 = pj.gp(c.global_position)
		if g0.distance_to(g1) > 0.5:
			H.iz(v, "iz", (g0 + g1) * 0.5, Vector2(1.6, g0.distance_to(g1)), 5.0, g1 - g0)
			O.YI.ekle((g0 + g1) * 0.5, 1.2, O.YI.RUZGAR, 0.8, g1 - g0, 0.8)
		var il := Node3D.new()
		O.sahne().add_child(il)
		il.global_position = at + d * 3.0
		var l := O.isik(il, 8.0, 12.0, Color(0.5, 0.75, 1.0))
		O.surec(il, 0.2, func(x: float):
			if l:
				l.light_energy = 8.0 * (1.0 - x / 0.2))
		RaitonLib.wet_shock(at, 1.6)
		for e in Combat.hit_zone(c, c.global_position, d, 8.0, 20.0, 2.5, pj.inf(c, ID, 2.0, {"knock": 22.0, "kind": "heavy", "element": "raiton", "stun": 0.6, "hitstop": 0.12})):
			if e is Node3D:
				_isabet(v, e, d)
		pj.shake(0.7))
	Sfx.play("thunder", c.global_position, 1.4)
	Sfx.play("step", c.global_position, 1.5, 0.6)   # hızlanan ayaklar


## Gövde + ön kol yayları (sn boyunca); kol yayı dirsek → yumruk eksenini her karede izler
static func _beden(pj, v: Dictionary, c: Node3D, sn: float) -> void:
	if O.kamera_uzak(c.global_position) > 45.0:
		return
	var b = c.get("height")
	var s := (float(b) if b != null else 1.75) / 1.75
	var gv := O.mi(v, "sert_govde", O.simsek("A", 1.6), {"titre": 0.03, "sik": 26.0, "guc": 0.8, "yuru": 0.0})
	c.add_child(gv)
	gv.scale = Vector3.ONE * s
	O.surec(gv, sn, func(x: float):
		gv.set_instance_shader_parameter("yuru", clampf(x / 0.08, 0.0, 2.0))
		gv.set_instance_shader_parameter("sonum", clampf((x - sn + 0.25) / 0.25, 0.0, 1.0)))
	var kl := O.mi(v, "sert_kol", O.simsek("A", 1.8), {"titre": 0.012, "sik": 30.0})
	O.sahne().add_child(kl)
	var cw: WeakRef = weakref(c)
	O.surec(kl, sn, func(x: float):
		var cx = cw.get_ref()
		if cx == null or not is_instance_valid(cx) or not cx.is_inside_tree():
			kl.visible = false
			return
		var r: Vector3 = pj.live_hand(cx, true)
		var e: Vector3 = r - cx.face_dir() * 0.3
		var m = cx.get("model")
		if m and m.skel:
			var sk: Skeleton3D = m.skel
			var bi := sk.find_bone("RightLowerArm")
			if bi >= 0:
				e = sk.global_transform * sk.get_bone_global_pose(bi).origin
		var dd: Vector3 = r - e
		if dd.length() > 0.05:
			kl.global_transform = Transform3D(Basis.looking_at(dd.normalized(), Vector3.UP if absf(dd.normalized().y) < 0.98 else Vector3.RIGHT).scaled(Vector3(1, 1, dd.length() / 0.34)), e)
		kl.set_instance_shader_parameter("sonum", clampf((x - sn + 0.2) / 0.2, 0.0, 1.0)))


## Adım izi: başlangıçtan atanın şimdiki ayağına uzanır (0.2 sn), sonra 0.5 sn'de söner
static func _adim(pj, v: Dictionary, c: Node3D, g0: Vector3, d: Vector3) -> void:
	if O.kamera_uzak(g0) > 45.0:
		return
	var m := O.mi(v, "sert_adim", O.simsek("A", 1.6), {"titre": 0.01, "sik": 20.0, "guc": 0.7})
	O.sahne().add_child(m)
	var cw: WeakRef = weakref(c)
	var son := {"g": g0 + d * 0.5}
	O.surec(m, 0.75, func(x: float):
		var cx = cw.get_ref()
		if x < 0.25 and cx != null and is_instance_valid(cx) and cx.is_inside_tree():
			son["g"] = pj.gp(cx.global_position)
		var g1: Vector3 = son["g"]
		var f := Vector3(g1.x - g0.x, 0.0, g1.z - g0.z)
		if f.length() < 0.2:
			f = Vector3(d.x, 0.0, d.z).normalized() * 0.2
		m.global_transform = Transform3D(Basis.looking_at(f.normalized(), Vector3.UP).scaled(Vector3(1, 1, f.length())), g0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.5, 0.0, 1.0)))


## Temas: hız çizgileri boğumlara yığılır (dıştan içe), önde kırık basınç halkası + ileri kısa çatallar
static func _temas(v: Dictionary, el: Vector3, d: Vector3) -> void:
	var xf := Transform3D(Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT), el)
	var hz := O.mi(v, "sert_hiz", O.simsek("A", 1.7), {"titre": 0.0, "sik": 10.0, "yuru": 0.0})
	O.sahne().add_child(hz)
	hz.global_transform = xf
	H.cak(hz, 0.05, 0.04, 0.1)
	var bs := O.mi(v, "sert_basinc", O.simsek("A", 2.0), {"titre": 0.03, "sik": 30.0, "yuru": 0.0})
	O.sahne().add_child(bs)
	bs.global_transform = xf
	O.surec(bs, 0.35, func(x: float):
		bs.set_instance_shader_parameter("yuru", clampf((x - 0.03) / 0.06, 0.0, 2.0))
		bs.scale = Vector3.ONE * (0.8 + 0.6 * clampf(x / 0.2, 0.0, 1.0))
		bs.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.2, 0.0, 1.0)))
	Sfx.play("hit_heavy", el, 0.8, 0.8)   # bas


static func _isabet(v: Dictionary, e: Node3D, d: Vector3) -> void:
	if not is_instance_valid(e) or O.kamera_uzak(e.global_position) > 45.0:
		return
	var b = e.get("height")
	var m := O.mi(v, "sert_basinc", O.simsek("A", 1.8), {"titre": 0.03, "sik": 30.0})
	O.sahne().add_child(m)
	m.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT), e.global_position + Vector3.UP * (float(b) if b != null else 1.75) * 0.6)
	m.scale = Vector3.ONE * 0.6
	H.cak(m, 0.0, 0.1, 0.2)
