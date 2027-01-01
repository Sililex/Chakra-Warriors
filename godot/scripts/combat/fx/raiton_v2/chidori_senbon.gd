extends RefCounted
## Chidori Senbon v2 (Raiton rehberi kart 007): yelpaze biçimli ince elektrik iğneleri.
## Oynanış eskisiyle birebir (raiton_g8.chidori_senbon): meşguliyet 0.6, menzil 24; çıkış noktası atış anındaki el; 0.2 sn sonra 16 iğne,
## yön = nişan ± (k-7.5)·3.2° yatay, ±3° rastgele dikey; hız 50, ömür 0.8, hasar 0.12, knock 0.5, light, stun 0.3; ışık 0.1 sn; "chidori" 1.5.
## Görsel: plan/blender/raiton/v2/chidori_senbon.py → data/fx_chidori_senbon.bin. Avuçta yana açılan yelpaze yük (0.3 sn, eli izler);
## her iğne ayrı burunlu düz gövde, tabanda kısa zikzak (uzakta yalnız gövde); isabette iğne boyu çizgi içeri kapanır.

const ID := "chidori_senbon"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r01_yardim.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 24.0)
	var from = pj.hand_pos(c, true)
	var v := O.yukle(ID)
	if not v.is_empty():
		_yuk(pj, c, v)
	var cw: WeakRef = weakref(c)
	var tw = weakref(tt) if tt != null else null
	pj.after(0.2, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var tx = tw.get_ref() if tw != null else null
		if tx != null and not is_instance_valid(tx):
			tx = null
		var uzak := O.kamera_uzak(from)
		for k in 16:
			var dir: Vector3 = pj.aim_at(cc, tx, from).rotated(Vector3.UP, deg_to_rad((k - 7.5) * 3.2)).rotated(Vector3.RIGHT, deg_to_rad(randf_range(-3.0, 3.0)))
			var nd := Node3D.new()
			if not v.is_empty():
				var m := R.kanal(v, "sert_igne" if uzak < 25.0 else "sert_igne_uzak", "E", {"titre": 0.012, "sik": 26.0})
				nd.add_child(m)
			pj.shot(cc, from, dir, 50.0, nd, pj.inf(cc, ID, 0.12, {"knock": 0.5, "kind": "light", "element": "raiton", "stun": 0.3}), null, false, 0.8, func(p, _h):
				if not v.is_empty():
					_vur(v, p, dir))
		R.isik(from, 4.0, 10.0, 0.1)
		Sfx.play("chidori", from, 1.5, 0.6))


## Avuçta yana açılan yelpaze yük: 0.3 sn eli izler (yapan silinirse söner)
static func _yuk(pj, c: Node3D, v: Dictionary) -> void:
	var m := R.kanal(v, "sert_yuk", "E", {"titre": 0.015, "sik": 24.0, "yuru": 0.0})
	O.sahne().add_child(m)
	var cw: WeakRef = weakref(c)
	O.surec(m, 0.32, func(x: float):
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc) or not cc.is_inside_tree():
			m.visible = false
			return
		var p: Vector3 = pj.live_hand(cc, true)
		m.global_transform = Transform3D(Basis.looking_at(R.yassi(cc.face_dir()), Vector3.UP).scaled(Vector3.ONE * (0.5 + 0.5 * clampf(x / 0.15, 0.0, 1.0))), p)
		m.set_instance_shader_parameter("yuru", clampf(x / 0.1, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.1, 0.0, 1.0)))


## İsabet: iğne boyu çizgi isabet noktasına doğru içeri kapanır + dar çentik
static func _vur(v: Dictionary, p: Vector3, dir: Vector3) -> void:
	if O.kamera_uzak(p) > 40.0:
		return
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_transform = Transform3D(R.bakis(dir), p)
	var m := R.kanal(v, "sert_vur", "E", {"titre": 0.01, "sik": 30.0})
	k.add_child(m)
	O.surec(k, 0.16, func(x: float):
		m.scale = Vector3(1.0, 1.0, maxf(0.02, 1.0 - x / 0.1))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.08, 0.0, 1.0)))
