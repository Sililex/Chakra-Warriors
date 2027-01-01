extends RefCounted
## Chidori Eisō v2 (Raiton rehberi kart 008): elden uzayan ince ve sert Chidori mızrağı.
## Oynanış eskisiyle birebir (raiton_g10.chidori_eiso): meşguliyet 1.15, menzil 20; 0.4 sn'de el konumundan nişana; uç = 18 m (hedef varsa
## hedef göğsü + 1.2, en çok 18) ışın sorgusuyla ilk engelde durur (duvarın arkasına değmez); 0.07 sn sonra dar koni isabet (boy uç + 0.6,
## açı 4, yükseklik 2.5) hasar 1.8, knock 8, heavy, stun 0.8, hitstop 0.08, proj; "chidori" 1.2.
## Görsel: plan/blender/raiton/v2/chidori_eiso.py → data/fx_chidori_eiso.bin. Hazırlıkta avuçtaki teller tek eksende gerilir (0.4 sn);
## salınımda kök kare kare ele bağlı, uç dünyada sabit: gövde 0.07 sn'de uca uzar (gerçek boyda üretildi, sıkıştırılmaz), uca yakın çatallar
## titrer; geçerli temasta dar çapraz kıvılcım; bitişte uç ele çekilir.

const ID := "chidori_eiso"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r01_yardim.gd")
const BOY := 18.0


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.15)
	var tt = pj.tg(c, t, 20.0)
	var v := O.yukle(ID)
	if not v.is_empty():
		_topla(pj, c, v, 0.4)
	var cw: WeakRef = weakref(c)
	var tw = weakref(tt) if tt != null else null
	pj.after(0.4, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var tx = tw.get_ref() if tw != null else null
		if tx != null and not is_instance_valid(tx):
			tx = null
		var from: Vector3 = pj.hand_pos(cc, true)
		var dir: Vector3 = pj.aim_at(cc, tx, from).normalized()
		var tip := _eiso_tip(cc, from, dir, tx)
		var reach := from.distance_to(tip)
		var mz := {}
		if not v.is_empty():
			mz = _mizrak(pj, cc, v, tip)
		R.isik(from, 4.0, 8.0, 0.3)
		pj.after(0.07, func():
			var c2 = cw.get_ref()
			if c2 == null or not pj.live(c2):
				return
			# ince mızrak: dar koni, menzil = mızrağın gerçek boyu (duvarın arkasındakine değmez); uzak isabet sayılır
			for e in Combat.hit_zone(c2, c2.global_position, dir, reach + 0.6, 4.0, 2.5, pj.inf(c2, ID, 1.8, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 0.8, "hitstop": 0.08, "proj": true})):
				if e is Node3D and not v.is_empty():
					_capraz(v, e.global_position + Vector3.UP * 1.1, dir)
					R.sars(v, "sert_catal", e, 0.8)
			R.isik(tip, 5.0, 8.0, 0.5)
			if not v.is_empty():
				R.kivilcim(tip, 8, -dir, 55.0)
				if tip.y - Game.jutsu_floor_at(tip).y < 1.5:
					R.iz(v, "uc_iz", pj.gp(tip), 2.0 * VFX.yog, 2.0 * VFX.yog, 6.0, dir))
		Sfx.play("chidori", from, 1.2))


static func _eiso_tip(c: Node3D, from: Vector3, dir: Vector3, tt: Node3D) -> Vector3:
	var reach := 18.0
	if tt and is_instance_valid(tt):
		reach = minf(18.0, from.distance_to(tt.global_position + Vector3.UP * 1.1) + 1.2)
	var q = PhysicsRayQueryParameters3D.create(from, from + dir * reach, 1)
	q.exclude = [c.get_rid()] if c is CollisionObject3D else []
	var hit = c.get_world_3d().direct_space_state.intersect_ray(q)
	if not hit.is_empty() and not (tt and is_instance_valid(tt) and hit.get("collider") == tt):
		return hit["position"]
	return from + dir * reach


## Hazırlık: avuçtaki teller tek eksende (hedef yönünde) gerilir; eli izler
static func _topla(pj, c: Node3D, v: Dictionary, sn: float) -> void:
	var m := R.kanal(v, "sert_topla", "E", {"titre": 0.012, "sik": 24.0, "yuru": 0.0})
	O.sahne().add_child(m)
	var cw: WeakRef = weakref(c)
	O.surec(m, sn + 0.05, func(x: float):
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc) or not cc.is_inside_tree():
			m.visible = false
			return
		var g := clampf(x / sn, 0.0, 1.0)
		m.global_transform = Transform3D(R.bakis(cc.face_dir()) * Basis.from_scale(Vector3(1.0 - 0.4 * g, 1.0 - 0.4 * g, 0.6 + 0.8 * g)), pj.live_hand(cc, true))
		m.set_instance_shader_parameter("yuru", clampf(x / 0.15, 0.0, 2.0))
		m.set_instance_shader_parameter("guc", 0.4 + 0.6 * g)
		m.set_instance_shader_parameter("sonum", clampf((x - sn) / 0.05, 0.0, 1.0)))


## Mızrak: kök kare kare elde, uç dünyada sabit; 0.07 sn uzar, 0.45'e dek tutar, 0.2 sn'de uç ele çekilir
static func _mizrak(pj, c: Node3D, v: Dictionary, tip: Vector3) -> Dictionary:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var g := R.kanal(v, "sert_govde", "E", {"titre": 0.012, "sik": 20.0, "yuru": 0.0})
	kok.add_child(g)
	var uc := R.kanal(v, "sert_uc", "E", {"titre": 0.006, "sik": 30.0})
	uc.top_level = true
	kok.add_child(uc)
	var ct := R.kanal(v, "sert_catal", "E", {"titre": 0.04, "sik": 26.0})
	ct.top_level = true
	kok.add_child(ct)
	var cw: WeakRef = weakref(c)
	var son := {"kok": pj.live_hand(c, true)}
	O.surec(kok, 0.68, func(x: float):
		var cc = cw.get_ref()
		var p: Vector3 = son["kok"]
		if cc != null and is_instance_valid(cc) and cc.is_inside_tree():
			p = pj.live_hand(cc, true)
			son["kok"] = p
		var tam := p.distance_to(tip)
		var u := clampf(x / 0.07, 0.0, 1.0) * (1.0 - clampf((x - 0.45) / 0.2, 0.0, 1.0))
		var L := maxf(0.05, tam * u)
		var d := (tip - p).normalized() if tam > 0.05 else Vector3.FORWARD
		var b := R.bakis(d)
		var uc_p := p + d * L
		kok.global_transform = Transform3D(b, p)
		g.set_instance_shader_parameter("yuru", L / BOY)
		uc.global_transform = Transform3D(b, uc_p)
		ct.global_transform = Transform3D(b.rotated(d, x * 9.0), uc_p)
		ct.visible = L > 1.5 and O.kamera_uzak(uc_p) < 40.0
		var s := clampf((x - 0.6) / 0.08, 0.0, 1.0)
		for m in [g, uc, ct]:
			m.set_instance_shader_parameter("sonum", s))
	return son


## Geçerli temas: dar çapraz kıvılcım (yalnız gerçekten değen bedende)
static func _capraz(v: Dictionary, p: Vector3, dir: Vector3) -> void:
	var m := R.kanal(v, "sert_capraz", "E", {"titre": 0.01, "sik": 30.0})
	O.sahne().add_child(m)
	m.global_transform = Transform3D(R.bakis(dir), p)
	O.surec(m, 0.18, func(x: float):
		m.scale = Vector3.ONE * (0.6 + 0.6 * clampf(x / 0.05, 0.0, 1.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.06) / 0.12, 0.0, 1.0)))
