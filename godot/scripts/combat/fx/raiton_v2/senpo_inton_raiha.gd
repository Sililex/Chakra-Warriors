extends RefCounted
## 098 Senpō: Inton Raiha v2 (Raiton rehberi, palet V koyu): iki parmaktan karanlık mor şimşek fırtınası.
## Oynanış eskisiyle birebir (raiton_g19.senpo_inton_raiha): meşguliyet 1.2, cast (1.4) hareketi, 0.25 sn sonra
## hit_zone(18 m, 35°, 3 m yükseklik) hasar 1.6, knock 8, stun 1.0; ses lightning.
## Görsel: plan/blender/raiton/v2/senpo_inton_raiha.py → data/fx_senpo_inton_raiha.bin. Parmak uçları arasında gerilim yayı;
## ön uyarı (0-0.25 sn): yelpaze yalnız soluk ince dallarla kökten yürür; etkin evre (0.25): ana dallar tam güçte; art iz: uçlardan
## köke söner. Yelpaze gerçek alanla aynı (±30° dal, 35° sınır, 18 m), 360° yayılmaz. Gerçek isabetlerde eklem çevresine mor kıvrım;
## 10 m'de zemin yarığı + kesekler (eskisindeki gibi).

const ID := "senpo_inton_raiha"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const KOYU := ["2A1150", "8A4AE0", "F5DFFF"]
const TOPRAK := ["D0A274", "90664B", "49362F"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.2)
	var d: Vector3 = pj.fwd(c, t)
	pj.anim(c, "cast", 1.4)
	if not v.is_empty():
		_gerilim(pj, c, v, d)
		_yelpaze(pj, c, v, d)
	var cw: WeakRef = weakref(c)
	pj.after(0.25, func():
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc):
			return
		var hs: Array = Combat.hit_zone(cc, cc.global_position, d, 18.0, 35.0, 3.0, pj.inf(cc, ID, 1.6, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 1.0}))
		if not v.is_empty():
			for e in hs:
				if e is Node3D:
					_sarma(v, e)
		var g: Vector3 = pj.gp(cc.global_position + d * 10.0)
		O.YI.ekle(g, 3.0, O.YI.YARIK, 10.0, d, 0.9)
		if not v.is_empty():
			_kesek(v, g, d))
	Sfx.play("lightning", c.global_position, 0.8)


## İki parmak arası gerilim yayı: elde 0.9 sn, ileri bakar, salınımda (0.25) parlar
static func _gerilim(pj, c: Node3D, v: Dictionary, d: Vector3) -> void:
	var ba = pj.bone_attach(c, "RightHand")
	if ba == null:
		return
	var g := O.mi(v, "gerilim", O.simsek(KOYU, 1.6), {"titre": 0.006, "sik": 30.0})
	O.sahne().add_child(g)
	var bw: WeakRef = weakref(ba)
	O.surec(g, 0.9, func(x: float):
		var b = bw.get_ref()
		if b == null or not is_instance_valid(b) or not b.is_inside_tree():
			g.visible = false
			return
		g.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP) * Basis.from_scale(Vector3.ONE * (1.6 if absf(x - 0.27) < 0.06 else 1.0)), b.global_position + d * 0.12)
		g.set_instance_shader_parameter("sonum", clampf((x - 0.75) / 0.15, 0.0, 1.0)))
	pj.free_after(0.95, ba)


## Yelpaze: elden ileri; ön uyarıda kökten ilk üçte bire sakin yürür, 0.25'te tam boy ve sert titreşim,
## sonra uçtan köke (A sırası) söner. Köken her karede eli izler (ilk 0.3 sn)
static func _yelpaze(pj, c: Node3D, v: Dictionary, d: Vector3) -> void:
	var y := O.mi(v, "yelpaze", O.simsek(KOYU, 1.5), {"titre": 0.09, "sik": 16.0, "yuru": 0.0})
	O.sahne().add_child(y)
	var cw: WeakRef = weakref(c)
	var bs := Basis.looking_at(d, Vector3.UP)
	var uzak := O.kamera_uzak(c.global_position)
	var l := O.isik(y, 0.0, 16.0, Color(0.6, 0.35, 0.95))
	if l:
		l.position = Vector3(0, 0.5, -6.0)
	O.surec(y, 1.0, func(x: float):
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc) and x < 0.3:
			y.global_transform = Transform3D(bs, pj.hand_pos(cc, true) + d * 0.15)
		var on := x < 0.25
		y.set_instance_shader_parameter("yuru", (0.35 * x / 0.25) if on else minf(1.05, 0.35 + (x - 0.25) / 0.08))
		# ön uyarı: yalnız kökten ilk üçte bir, sakin titreşim; etkin evrede tam boy, sert titreşim; art izde A sırasıyla söner
		y.set_instance_shader_parameter("sonum", clampf((x - 0.42) / 0.55, 0.0, 1.0))
		y.set_instance_shader_parameter("titre", 0.04 if on else 0.09)
		if l:
			l.light_energy = 0.0 if on else 6.0 * maxf(0.0, 1.0 - (x - 0.25) / 0.45))
	if uzak > 45.0:
		y.set_instance_shader_parameter("sik", 8.0)


## Gerçek isabet: göğüs ve diz hizasında iki kısa mor sarmal, hedefle birlikte; 0.8 sn
static func _sarma(v: Dictionary, e: Node3D) -> void:
	if not is_instance_valid(e):
		return
	var boy := float(e.get("height")) if e.get("height") != null else 1.75
	for h in [0.62, 0.3]:
		var s := O.mi(v, "sarma", O.simsek(KOYU, 1.6), {"titre": 0.02, "sik": 24.0})
		e.add_child(s)
		s.position = Vector3(0, boy * h, 0)
		s.scale = Vector3.ONE * boy / 1.75
		O.surec(s, 0.8, func(x: float):
			s.rotation.y = x * 9.0
			s.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.3, 0.0, 1.0)))


static func _kesek(v: Dictionary, g: Vector3, d: Vector3) -> void:
	if O.kamera_uzak(g) > 45.0:
		return
	var kk := Node3D.new()
	O.sahne().add_child(kk)
	kk.global_position = g
	var parca: Array = []
	for k in 5:
		var m := O.mi(v, "kesek%d" % (k % 3), O.govde(TOPRAK))
		kk.add_child(m)
		parca.append([m, d * randf_range(1.0, 3.0) + Vector3.UP * randf_range(3.0, 5.0) + d.cross(Vector3.UP) * randf_range(-2.0, 2.0), Vector3(randf(), randf(), randf()) * 8.0])
	O.surec(kk, 0.75, func(x: float):
		for e in parca:
			var m: MeshInstance3D = e[0]
			m.position = (e[1] as Vector3) * x + Vector3(0, -9.0, 0) * x * x + Vector3.UP * 0.1
			m.rotation = (e[2] as Vector3) * x
			m.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.25, 0.0, 1.0)))
