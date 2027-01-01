extends RefCounted
## Ranshinshō v2 (Raiton rehberi kart 005): temasla yönü karışan sinir darbeleri.
## Oynanış eskisiyle birebir (raiton_g17.ranshinsho): menzil 6, meşguliyet 0.6, "jab" 1.6; hedef 4 m içindeyse take_hit 0.6 (knock 1,
## light), stun 3.0; 3 sn sonra slow 4.0 + "Sinirler karıştı!" yazısı; "chidori" 1.6 / 0.4. (Kontrol / kamera ikinci kez ters çevrilmez.)
## Görsel: plan/blender/raiton/v2/ranshinsho.py → data/fx_ranshinsho.bin. Açık elde parmak uçları sırayla yanar; hedef bedeninde sağ omuzdan
## sol dize ve sol kalçadan sağ bileğe kesintili damarlar yürür (sersemleme süresince), yavaşlamada seyrek ince kesikler kalır; görsel hedefin
## durumuna bağlı: durum erken kalkarsa (arınma / kurtulma) hemen söner.

const ID := "ranshinsho"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r01_yardim.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 0.6)
	pj.anim(c, "jab", 1.6)
	var p: Vector3 = pj.hand_pos(c, true)
	var v := O.yukle(ID)
	if not v.is_empty():
		_parmak(pj, c, v)
	R.isik(p + c.face_dir() * 0.4, 3.0, 5.0, 0.12)
	Sfx.play("chidori", p, 1.6, 0.4)
	if tt and tt.global_position.distance_to(c.global_position) < 4.0:
		tt.take_hit(pj.inf(c, ID, 0.6, {"knock": 1.0, "kind": "light"}))
		pj.st(tt, "stun", 3.0)
		if not v.is_empty():
			_damar(v, tt, "sert_capraz", "stun", 3.0)
		Sfx.play("chidori", tt.global_position + Vector3.UP, 2.1, 0.3)   # ikinci, ters yönlü tık
		var tw: WeakRef = weakref(tt)
		pj.after(3.0, func():
			var e = tw.get_ref()
			if e == null or not is_instance_valid(e):
				return
			pj.st(e, "slow", 4.0)
			if not v.is_empty():
				_damar(v, e, "sert_titre", "slow", 4.0))
		Combat.popup_text(tt.global_position + Vector3.UP * 2.4, "Sinirler karıştı!", Color(0.6, 1, 0.7))


## Açık elde parmak uçları sırayla (0.25 sn), eli izler
static func _parmak(pj, c: Node3D, v: Dictionary) -> void:
	var m := R.kanal(v, "sert_parmak", "E", {"titre": 0.004, "sik": 30.0, "yuru": 0.0})
	O.sahne().add_child(m)
	var cw: WeakRef = weakref(c)
	O.surec(m, 0.4, func(x: float):
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc) or not cc.is_inside_tree():
			m.visible = false
			return
		m.global_transform = Transform3D(Basis.looking_at(R.yassi(cc.face_dir()), Vector3.UP), pj.live_hand(cc, true))
		m.set_instance_shader_parameter("yuru", clampf(x / 0.25, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.28) / 0.12, 0.0, 1.0)))


## Hedef bedeninde kesintili çapraz damarlar: hedefin durumuna bağlı (durum kalkınca hemen söner)
static func _damar(v: Dictionary, e: Node3D, ad: String, durum: String, sn: float) -> void:
	if not is_instance_valid(e) or not e.is_inside_tree():
		return
	var k := Node3D.new()
	e.add_child(k)
	var h = e.get("height")
	k.scale = Vector3.ONE * ((float(h) / 1.75) if h != null else 1.0)
	var m := R.kanal(v, ad, "E", {"titre": 0.012, "sik": 14.0, "yuru": 0.0})
	k.add_child(m)
	var ew: WeakRef = weakref(e)
	var st := {"bit": -1.0}
	O.surec(k, sn + 0.3, func(x: float):
		var ee = ew.get_ref()
		if ee == null or not is_instance_valid(ee):
			return
		if float(st["bit"]) < 0.0 and (x > sn or (x > 0.2 and ee.has_method("has_status") and not ee.has_status(durum))):
			st["bit"] = x
		var son: float = clampf((x - float(st["bit"])) / 0.2, 0.0, 1.0) if float(st["bit"]) >= 0.0 else 0.0
		# damarlar hat boyunca yürür, sonra döngüde yeniden yürür (kesintili sinyal)
		var yuru: float = clampf(fmod(x, 0.7) / 0.45, 0.0, 1.0) * 1.05 if x > 0.45 else clampf(x / 0.45, 0.0, 1.0)
		m.set_instance_shader_parameter("yuru", maxf(yuru, 0.35) if x > 0.45 else yuru)
		m.set_instance_shader_parameter("sonum", son)
		if son >= 1.0:
			k.visible = false)
