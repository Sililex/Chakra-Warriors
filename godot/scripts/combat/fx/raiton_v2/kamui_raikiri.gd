extends RefCounted
## Kamui Raikiri v2 (Raiton rehberi kart 021, palet V): el çevresinde uzayı büken kesici. Hazırlıkta bilekteki mavi yaylar mor iç kıvrıma
## çekilir; etkin anda dar, düz uç + çevresinde içe sarılan yerel spiral (ekran / nişangâh bükülmez); temasta küçük karanlık oyuk kapanır,
## kalan teller ileri kopar.
## Oynanış eskisiyle birebir (raiton_g18.kamui_raikiri): hedef 14 m, meşguliyet 1.1, 0.45 sn: geçirgenlik 0.35 (oyuncu), hayalet 0.3 sn,
## 0.16 sn atılış (hedefin 1.1 m önüne ya da 8 m ileri), +0.18 sn: ıslaklık şoku 1.6, 2.4 m içindekiler Kamui ile çarpılır (x3.0, knock 8,
## stun 0.8, hitstop 0.12), sarsıntı 0.6. Görsel: plan/blender/raiton/v2/kamui_raikiri.py → data/fx_kamui_raikiri.bin.

const ID := "kamui_raikiri"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const OYUK := ["5A3A8C", "2A1748", "0B0612"]


static func _yon(n: Node3D, d: Vector3) -> void:
	if d.length() > 0.01 and n.is_inside_tree():
		var u := d.normalized()
		n.global_basis = Basis.looking_at(u, Vector3.UP if absf(u.y) < 0.98 else Vector3.RIGHT)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 1.1)
	var h := {"c": c, "tt": tt, "el": null, "parca": {}}
	_el(pj, c, v, h)
	pj.after(0.45, func():
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		if cc is Player:
			cc.combat.invuln = maxf(cc.combat.invuln, 0.35)   # geçirgen yaklaşma
		var m = cc.get("model")
		h["m"] = m
		MsArts.ghost(m, 0.5)
		pj.after(0.3, func():
			var m2 = h.get("m")
			if is_instance_valid(m2):
				MsArts.ghost(m2, 0.0))
		var t2 = h["tt"]
		var t_ok: bool = t2 != null and is_instance_valid(t2) and pj.live(t2)
		var d: Vector3 = pj.fwd(cc, t2 if t_ok else null)
		var dest: Vector3 = pj.gp(t2.global_position - d * 1.1) if t_ok else pj.gp(cc.global_position + d * 8.0)
		pj._face(cc, t2 if t_ok else null)
		pj.anim(cc, "dash", 1.6)
		var from: Vector3 = cc.global_position
		var dash = cc.create_tween()
		dash.tween_method(func(x: float):
			var c3 = h["c"]
			if is_instance_valid(c3) and pj.live(c3):
				var q: Vector3 = from.lerp(dest, x)
				q.y = maxf(q.y, Game.jutsu_floor_at(q).y)
				c3.global_position = q
				if "velocity" in c3:
					c3.velocity = Vector3.ZERO, 0.0, 1.0, 0.16)
		pj.after(0.18, func():
			var c4 = h["c"]
			if not is_instance_valid(c4) or not pj.live(c4):
				return
			pj.anim(c4, "jab", 2.0)
			var at: Vector3 = c4.global_position + Vector3.UP * 1.1 + d * 1.2
			RaitonLib.wet_shock(at, 1.6)
			var kinf = pj.inf(c4, ID, 3.0, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 0.8, "hitstop": 0.12})
			var hs = pj.enemies_near(c4, at, 2.4)
			for e in hs:
				MsArts.kamui_warp(c4, e, kinf, at)
			_temas(v, at, d, not hs.is_empty(), h)
			pj.shake(0.6)))
	Sfx.play("chidori", c.global_position, 1.0)


## Avuç: bilekte mavi yaylar (ilk 0.25 sn) → mor iç kıvrım + dar uç + oyuk (0.9 sn, eski ömür)
static func _el(pj, c: Node3D, v: Dictionary, h: Dictionary) -> void:
	var ba = pj.bone_attach(c, "RightHand")
	if ba == null:
		return
	pj.free_after(1.0, ba)
	var k := Node3D.new()
	ba.add_child(k)
	k.position = Vector3(0, 0.08, 0.04)
	var V := O.simsek("V", 1.6)
	var bl := O.mi(v, "sert_bilek", O.simsek("E", 1.5), {"titre": 0.012, "sik": 22.0})
	var uc := O.mi(v, "sert_uc", V, {"yuru": 0.0, "titre": 0.008, "sik": 18.0})
	var kv := O.mi(v, "sert_kivrim", V, {"yuru": 0.0, "titre": 0.01, "sik": 14.0})
	var oy := O.mi(v, "oyuk", O.govde(OYUK))
	for n in [bl, uc, kv, oy]:
		k.add_child(n)
	oy.scale = Vector3.ONE * 0.01
	var l := O.isik(k, 2.0, 5.0, Color(0.7, 0.45, 1.0))
	h["el"] = k
	h["parca"] = {"uc": uc, "kv": kv, "oy": oy}
	O.surec(k, 0.95, func(x: float):
		var c2 = h["c"]
		if is_instance_valid(c2):
			_yon(k, c2.face_dir())
		bl.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.2, 0.0, 1.0))
		kv.set_instance_shader_parameter("yuru", clampf((x - 0.1) / 0.3, 0.0, 2.0))
		uc.set_instance_shader_parameter("yuru", clampf((x - 0.3) / 0.15, 0.0, 2.0))
		kv.rotation = Vector3(0, 0, -x * 9.0)   # içe sarılan dönüş (uç ekseni çevresinde)
		var ac := clampf((x - 0.35) / 0.15, 0.0, 1.0)
		if not h.get("kapandi", false):
			oy.scale = Vector3.ONE * maxf(0.01, ac) * (1.0 + 0.08 * sin(x * 30.0))
		if l:
			l.light_energy = 2.0 + 1.5 * ac)


## Temas: oyuk kapanır, teller ileri kopar (isabet yoksa yerel kıvrım havada kısa döner)
static func _temas(v: Dictionary, at: Vector3, d: Vector3, isabet: bool, h: Dictionary) -> void:
	h["kapandi"] = true
	var p: Dictionary = h["parca"]
	var oy = p.get("oy")
	if is_instance_valid(oy):
		var tw = (oy as Node3D).create_tween()
		tw.tween_property(oy, "scale", Vector3.ONE * 0.01, 0.1)
	var V := O.simsek("V", 1.7)
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_position = at - d * 0.6
	_yon(k, d)
	var kp := O.mi(v, "sert_kopan", V, {"yuru": 0.0, "titre": 0.03, "sik": 20.0})
	k.add_child(kp)
	var kv: MeshInstance3D = null
	if not isabet:
		kv = O.mi(v, "sert_kivrim", V, {"titre": 0.02, "sik": 14.0})
		kv.scale = Vector3.ONE * 2.6
		kv.position = Vector3(0, 0, -0.6)
		k.add_child(kv)
	var l := O.isik(k, 5.0, 10.0, Color(0.7, 0.45, 1.0))
	O.surec(k, 0.5, func(x: float):
		kp.set_instance_shader_parameter("yuru", clampf(x / 0.08, 0.0, 2.0))
		kp.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.3, 0.0, 1.0))
		kp.position = Vector3(0, 0, -x * 2.0)
		if kv:
			kv.rotate_object_local(Vector3.FORWARD, -0.25)
			kv.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.35, 0.0, 1.0))
		if l:
			l.light_energy = 5.0 * (1.0 - clampf(x / 0.35, 0.0, 1.0)))
	var kc := O.kivilcim(10, 0.12, d, 50.0, 3.0, 7.0, ["F5DFFF", "AC61FF"])
	O.sahne().add_child(kc)
	kc.global_position = at
	kc.get_tree().create_timer(0.6).timeout.connect(kc.queue_free)
	Sfx.play("kamui_in", at, 1.3, 0.6)   # kısa emiş
