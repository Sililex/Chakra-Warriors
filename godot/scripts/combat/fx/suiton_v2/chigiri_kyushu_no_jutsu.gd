extends RefCounted
## Chigiri Kyūshū no Jutsu v2 (Suiton rehberi kart 036, palet R): Samehada kaynaklı koyu kırmızı emiş sisi.
## Oynanış eskisiyle birebir (suiton_g18.chigiri_kyushu): meşguliyet 0.9, "slash_a" hareketi, kan bedeli canın %3'ü; sis 12 m'ye
## (0.25 + k × 4) büyür, 8 sn boyunca 0.1 sn'de bir; her 0.5 sn'de son 30 sn'de yaralanmış (oyuncu: canı %90 altı) rakiplere
## çarpan 0.07 vuruş + 7 chakra emme, yapana kişi başı +5 chakra.
## Görsel: plan/blender/suiton/v2/chigiri_kyushu_no_jutsu.py → data/fx_chigiri_kyushu_no_jutsu.bin. Avuçtan kılıca kısa kızıl damar
## yürür; çevreye alçak, aralıklı, opak kızıl sis kümeleri yayılır (merkez ve dış çeper ters yönde döner); saniyede bir kılıçtan
## göğe çatallanan damar çıkıp geri çekilir; yalnız yaralı rakipten yapana ince kan akıntısı akar; bitince sis kısa süre incelir.

const ID := "chigiri_kyushu_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s3140.gd")
const R_SIS := ["2A0F1E", "6E2440", "A8505F"]   # sis: R paletinin koyu katı


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	pj.anim(c, "slash_a", 1.2)
	if not v.is_empty():
		_kan(pj, v, c)   # kan bedeli: avucunu kılıca sürer
	if "hp" in c:
		c.hp = maxf(1.0, c.hp - c.max_hp * 0.03)
	Sfx.play("th_steam", c.global_position, 0.7)
	var cen = pj.gp(c.global_position)
	var cw = weakref(c)
	var R := 12.0
	if not v.is_empty():
		_sis(v, cen, R)
		S.islak(v, "islak", cen, Vector2(R * 2.0, R * 2.0), 9.0)
	var mist = func(i, k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var rr = R * minf(1.0, 0.25 + k * 4.0)
		if i % 10 == 0 and not v.is_empty():   # havaya kaldırılan kılıçtan gökyüzüne kızıl damarlar
			_damar(pj, v, cc, rr / R)
		if i % 5 != 4:
			return
		var got := 0
		for e in pj.enemies_near(cc, cen, rr):
			var wounded = false
			if e.has_meta("last_wound"):
				wounded = Time.get_ticks_msec() - int(e.get_meta("last_wound")) < 30000
			elif e is Player:
				wounded = e.hp < e.max_hp * 0.9
			if not wounded:
				continue
			got += 1
			e.take_hit(pj.inf(cc, ID, 0.07, {"knock": 0.0, "launch": 0.0, "kind": "light", "chakra_drain": 7.0, "hitstop": 0.0, "pierce": true}))
			if not v.is_empty():
				_ip(v, e, cc)
		if got > 0:
			pj.chakra_gain(cc, 5.0 * got)
			Sfx.play("th_steam", cc.global_position, 1.6, 0.25)   # düzenli emiş
	pj.every(8.0, 0.1, mist, Callable())


## Avuçtan kılıca yürüyen kızıl damar (0.3 sn yürür, 0.6 sn'de söner); eli izler
static func _kan(pj, v: Dictionary, c: Node3D) -> void:
	var cw: WeakRef = weakref(c)
	var p := S.parca(pj.hand_pos(c, false), c.face_dir())
	var m := S.mi(v, "kan", "R", {"akis": 2.0, "dalga": 0.0, "kopuk": 0.0})
	p.add_child(m)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc):
			n.global_position = pj.hand_pos(cc, false)
			S.yonelt(n, cc.face_dir())
		var a := S.ease_out(n.t / 0.3)
		m.scale = Vector3(1.0, maxf(0.02, a), 1.0)
		m.set_instance_shader_parameter("sonum", clampf((n.t - 0.5) / 0.4, 0.0, 1.0))
	p.omur = 0.9
	p.sonme = 0.01


## Sis: merkez ve dış çeper ters yönde döner, 1.5 sn'de 12 m'ye yayılır; 7.6 sn sonra 0.6 sn'de incelip biter
static func _sis(v: Dictionary, cen: Vector3, R: float) -> void:
	var p := S.parca(cen, Vector3.FORWARD)
	var ic := O.mi(v, "sis_ic", O.su(R_SIS, 0.9), {"akis": 0.3, "dalga": 0.04, "kopuk": 0.0})
	var dis := O.mi(v, "sis_dis", O.su(R_SIS, 0.9), {"akis": 0.3, "dalga": 0.05, "kopuk": 0.0})
	p.add_child(ic)
	p.add_child(dis)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var k := n.t / 8.0
		var rr := R * minf(1.0, 0.25 + k * 4.0)
		ic.scale = Vector3(rr, R * minf(1.0, 0.4 + n.t), rr)
		dis.scale = ic.scale
		ic.rotation.y = n.t * 0.35
		dis.rotation.y = -n.t * 0.18
	p.son = func(_n: S.Parca, x: float) -> void:
		ic.set_instance_shader_parameter("sonum", x)
		dis.set_instance_shader_parameter("sonum", minf(1.0, x * 1.3))
		dis.position.y = -0.4 * x
	p.omur = 7.6
	p.sonme = 0.6


## Kılıçtan göğe çatallanan damar: 0.25 sn'de çıkar, 0.8 sn'de silaha geri çekilir
static func _damar(pj, v: Dictionary, c: Node3D, s: float) -> void:
	if O.kamera_uzak(c.global_position) > 70.0:
		return
	var cw: WeakRef = weakref(c)
	var p := S.parca(pj.hand_pos(c, true) + Vector3.UP * 0.3, c.face_dir())
	var m := S.mi(v, "damar", "R", {"akis": -2.0, "dalga": 0.02, "salinim": 0.04, "kopuk": 1.0})
	p.add_child(m)
	p.rotate_y(randf() * TAU)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc):
			n.global_position = pj.hand_pos(cc, true) + Vector3.UP * 0.3
		var cik := S.ease_out(n.t / 0.25)
		var don := clampf((n.t - 0.45) / 0.35, 0.0, 1.0)
		m.scale = Vector3(s, maxf(0.02, s * cik * (1.0 - don)), s)
		m.set_instance_shader_parameter("sonum", don * 0.7)
	p.omur = 0.8
	p.sonme = 0.01


## Yaralıdan yapana 0.7 sn akan ince kan akıntısı (8 parça yay boyunca; eski ipin aynı ilerleyişi)
static func _ip(v: Dictionary, e: Node3D, cc: Node3D) -> void:
	var from: Vector3 = e.global_position + Vector3.UP * 1.1
	var cw: WeakRef = weakref(cc)
	var son := {"to": cc.global_position + Vector3.UP * 1.2}
	var p := S.parca(from, Vector3.FORWARD)
	var ps: Array = []
	for i in 8:
		var m := S.mi(v, "ip", "R", {"akis": 3.5, "dalga": 0.0, "kopuk": 0.0})
		O.sahne().add_child(m)
		ps.append(m)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var c2 = cw.get_ref()
		if c2 != null and is_instance_valid(c2):
			son["to"] = c2.global_position + Vector3.UP * 1.2
		var to: Vector3 = son["to"]
		var k := clampf(n.t / 0.7, 0.0, 1.0)
		var u1 := clampf(k * 1.5, 0.02, 1.0)
		var u0 := clampf(k * 1.5 - 0.55, 0.0, u1 - 0.02)
		for i in 8:
			var m: MeshInstance3D = ps[i] if is_instance_valid(ps[i]) else null
			if not is_instance_valid(m):
				continue
			var ua := lerpf(u0, u1, i / 8.0)
			var ub := lerpf(u0, u1, (i + 1) / 8.0)
			var pa := from.lerp(to, ua) + Vector3.UP * sin(ua * PI) * 0.8
			var pb := from.lerp(to, ub) + Vector3.UP * sin(ub * PI) * 0.8
			var dd := pb - pa
			m.visible = dd.length() > 0.01
			if not m.visible:
				continue
			m.global_position = (pa + pb) * 0.5
			S.yonelt(m, dd)   # mesh Blender +Y = Godot -Z boyunca
			m.scale = Vector3(1.0, 1.0, dd.length() * 1.1)
	p.omur = 0.7
	p.sonme = 0.01
	p.tree_exiting.connect(func():
		for m in ps:
			if is_instance_valid(m):
				(m as Node).queue_free())
