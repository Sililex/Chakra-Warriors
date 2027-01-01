extends RefCounted
## 094 Hayabusa Otoshi v2 (Raiton rehberi): belden kilitlenen baş aşağı düşüş. FİZİKSEL teknik: veri elementi raiton olsa da yıldırım yok
## (eski Raiton zırhı parıltısı ve mavi ışık kaldırıldı).
## Oynanış eskisiyle birebir (raiton_g10.hayabusa_otoshi): hedef 6 m (yoksa hiçbir şey), meşguliyet 1.2, _jump_at(0, 12);
## 0.25 sn: hedef 0.3 sn'de 9 m yukarı, 0.2 sn'de zemine; atan yukarı hız 20. 0.5 sn sonra zeminde: sarsıntı 0.8,
## küre (hedef + 1 m, yarıçap hedef + 0.5): hasar 2.4, knock 4, stun 1.5. İlk ses punch.
## Görsel: plan/blender/raiton/v2/hayabusa_otoshi.py → data/fx_hayabusa_otoshi.bin: yükseliş-dönüş-iniş yolunu çizen ince beyaz hava
## çizgileri, çakılışta alçak katı toz çemberi + pahlı kesekler + yer yarığı (dünyanın kendi iz sistemi).

const ID := "hayabusa_otoshi"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const TOPRAK := ["D0A274", "90664B", "49362F"]
const I := preload("res://scripts/combat/fx/lib/inton_lib.gd")
const J := preload("res://scripts/combat/fx/jugo_v2.gd")
const HAVA := [Color("5C6A84"), Color("C6D2DF"), Color("FFFFFF")]
const SARIL := {   # dizler açılıp öne kapanır: bacaklar rakibin gövdesini sarar
	"RightUpperLeg": Vector3(-0.42, -0.25, 0.87), "RightLowerLeg": Vector3(0.55, -0.35, 0.60),
	"LeftUpperLeg": Vector3(0.42, -0.25, 0.87), "LeftLowerLeg": Vector3(-0.55, -0.35, 0.60)}


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 1.2)
	if not tt:
		return
	pj._jump_at(c, tt, 0.0, 12.0)
	var cw: WeakRef = weakref(c)
	var tw0: WeakRef = weakref(tt)
	pj.after(0.25, func():
		var c2 = cw.get_ref()
		var t2 = tw0.get_ref()
		if c2 == null or t2 == null or not pj.live(c2) or not pj.live(t2):
			return
		var top = t2.global_position + Vector3.UP * 9.0
		var tw = t2.create_tween()
		tw.tween_property(t2, "global_position", top, 0.3).set_ease(Tween.EASE_OUT)
		tw.tween_property(t2, "global_position", pj.gp(t2.global_position), 0.2).set_ease(Tween.EASE_IN)
		c2.velocity = Vector3.ZERO
		_kilit(pj, c2, t2)
		Sfx.play("whoosh", t2.global_position, 0.8, 0.6)
		pj.after(0.5, func():
			var t3 = tw0.get_ref()
			var c3 = cw.get_ref()
			if t3 != null and pj.live(t3):
				var g: Vector3 = pj.gp(t3.global_position)
				var yon: Vector3 = c3.face_dir() if c3 != null and pj.live(c3) else Vector3.FORWARD
				if not v.is_empty():
					_carpma(v, g, yon)
				O.YI.ekle(g, 2.8, O.YI.YARIK, 10.0, yon, 1.0)
				O.YI.ekle(g, 3.5, O.YI.RUZGAR, 0.7, Vector3.ZERO, 1.0)
				pj.shake(0.8)
				Sfx.play("earth", g, 0.9, 0.8)
				if c3 != null and pj.live(c3):
					pj.hit(c3, t3.global_position + Vector3.UP, t3.radius + 0.5, pj.inf(c3, ID, 2.4, {"knock": 4.0, "kind": "heavy", "element": "raiton", "stun": 1.5}))))
	Sfx.play("punch", c.global_position, 0.7)


## Belden kilit: atan rakibin sırtına yapışır, iki beden ortak ağırlık merkezi çevresinde ters döner ve baş aşağı iner.
## Çakılıştan 0.12 sn sonra kollar açılır, atan bir adım geriye iner.
static func _kilit(pj, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = (t.global_position - c.global_position) * Vector3(1, 0, 1)
	d = d.normalized() if d.length() > 0.1 else c.face_dir()
	var kc := [c]
	var kt := [t]
	var hb: float = float(t.get("height")) if t.get("height") != null else 1.8
	var m0 := {}
	for n in [c, t]:
		if n.get("model") != null:
			m0[n.get_instance_id()] = [n.model.position, n.model.rotation.x]
	J.poz(pj, c, 0.72, 0.5, [J.K(0.0, 0.25, 0, 10, J.G_R, J.G_L, SARIL), J.K(0.12, 0.10, 0, 6, J.G_R, J.G_L, SARIL), J.K(0.62, 0.10, 0, 6, J.G_R, J.G_L, SARIL)])
	var gec: Array = []
	var son := {"bit": false}
	var birak := func():
		if son["bit"]:
			return
		son["bit"] = true
		for k in [kc, kt]:
			var n = VFX.canli(k)
			if n != null and m0.has(n.get_instance_id()):
				n.model.position = m0[n.get_instance_id()][0]
				n.model.rotation.x = m0[n.get_instance_id()][1]
		var x = VFX.canli(kc)
		var y = VFX.canli(kt)
		if x != null and y != null:
			x.global_position = pj.gp(y.global_position - d * 1.2) + Vector3.UP * 0.05
			x.velocity = Vector3.ZERO
	pj.every(0.62, 0.016, func(_i, k):
		var el: float = float(k) * 0.62
		var x = VFX.canli(kc)
		var y = VFX.canli(kt)
		if x == null or y == null or not pj.live(x):
			birak.call()
			return
		x.global_position = y.global_position - d * 0.42
		x.velocity = Vector3.ZERO
		var a := PI * smoothstep(0.10, 0.36, el)                                   # yükselirken ağır, tepede ters
		for n in [x, y]:
			if n.get("model") == null:
				continue
			var yo: float = n.model.rotation.y
			var on: Vector3 = Basis(Vector3.UP, yo) * Vector3(0, 0, 1)
			var yn := 1.0 if on.dot(d) >= 0.0 else -1.0                             # ikisi de aynı yöne döner
			var eks: Vector3 = (n.global_basis.inverse() * (d.cross(Vector3.UP) * -1.0)).normalized()
			var o: Vector3 = Vector3.UP * hb * 0.5 + n.global_basis.inverse() * ((x.global_position + y.global_position) * 0.5 - n.global_position)
			n.model.rotation.x = a * yn
			n.model.position = (m0[n.get_instance_id()][0] as Vector3) + o - Basis(eks, a) * o
		gec.append([y.global_position + Vector3.UP * hb * 0.5, a])
		if gec.size() > 40:
			gec.pop_front(), birak)
	var sg := d.cross(Vector3.UP).normalized()
	for k in 5:                                                                  # bedenlerin geçtiği yolda incelen hava telleri (dönüşle burulur)
		var f := k * TAU / 5.0
		I.serit(pj, 0.85, [0.13, 0.05, 0.09, 0.04, 0.07][k], HAVA, func(u: float) -> Array:
			var P := []
			var n := gec.size()
			for i in n:
				var q: Array = gec[i]
				var an: float = f + float(q[1]) * 1.6 + i * 0.05
				P.append((q[0] as Vector3) + (sg * cos(an) + d * sin(an)) * (0.45 + 0.16 * sin(k * 2.0)))
			return P if n > 2 else [], {"sa": func(u: float, s: float) -> float: return smoothstep(0.0, 0.5, s) * (1.0 - smoothstep(0.62, 1.0, u))})


## Çakılış: 0.06 sn'de alçak toz çemberi açılır, dışa kayıp basıklaşarak parça parça çözülür; kesekler dışa fırlar
static func _carpma(v: Dictionary, g: Vector3, d: Vector3) -> void:
	var uzak := O.kamera_uzak(g)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = g + Vector3.UP * 0.02
	var toz := O.mi(v, "toz", O.govde(TOPRAK))
	toz.rotation.y = randf() * TAU
	kok.add_child(toz)
	var parca: Array = []
	if uzak < 45.0:
		for k in 7:
			var m := O.mi(v, "kesek%d" % (k % 3), O.govde(TOPRAK))
			kok.add_child(m)
			var a := k / 7.0 * TAU + randf_range(-0.3, 0.3)
			parca.append([m, Vector3(cos(a), 0, sin(a)) * randf_range(2.0, 4.0) + Vector3.UP * randf_range(3.0, 5.5), Vector3(randf(), randf(), randf()) * 8.0])
	O.surec(kok, 0.9, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.25, 0.0, 1.0), 3.0)
		toz.scale = Vector3(0.5 + 2.3 * u + 0.4 * x, 1.0 + 1.6 * u - 1.0 * x, 0.5 + 2.3 * u + 0.4 * x)
		toz.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.6, 0.0, 1.0))
		for e in parca:
			var m: MeshInstance3D = e[0]
			m.position = (e[1] as Vector3) * x + Vector3(0, -9.0, 0) * x * x
			m.rotation = (e[2] as Vector3) * x
			m.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.25, 0.0, 1.0)))
