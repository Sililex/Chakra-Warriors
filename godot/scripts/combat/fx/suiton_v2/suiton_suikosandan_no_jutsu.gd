extends RefCounted
## Suiton: Suikōsandan no Jutsu v2 (Suiton rehberi kart 034, palet D): zemin altından ardışık gelen beş avcı.
## Oynanış eskisiyle birebir (suiton_g13.suikosandan): hedef 26 m, meşguliyet 1.0, "push" hareketi; 0.2 + k × 0.17 sn'de beş
## yüzgeç (1.2 m önde, 0.55 m aralıklı) yerden hedefin 2 m önüne süre = mesafe / 22 (0.3-1.2 sn) yüzer; varınca 0.55 sn sonra
## hedef noktasında 1.7 m vuruş (çarpan 0.9, itme 3, aşağı -8, kanama 1.5).
## Görsel: plan/blender/suiton/v2/suiton_suikosandan_no_jutsu.py → data/fx_suiton_suikosandan_no_jutsu.bin. Her iz ayrı: toprağı
## yaran yüzgeç + önünde kabaran tümsek, ardında V açan sırtlar; varınca yer yırtılır, tıknaz köpekbalığı fırlar, burnu yukarı kırılır,
## kısa yay çizip hedefe dalar; inişte dar dik taç, ıslak leke. Havada sürekli uçan sürü yok.

const ID := "suiton_suikosandan_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s3140.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 26.0)
	pj.busy(c, 1.0)
	var d: Vector3 = pj._face(c, tt)
	var side := d.cross(Vector3.UP).normalized()
	pj.anim(c, "push", 1.4)
	Sfx.play("water", c.global_position, 1.0)
	var aim0: Vector3 = pj.gp(tt.global_position) if tt else pj.gp(c.global_position + d * 12.0)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	for k in 5:
		pj.after(0.2 + k * 0.17, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var from: Vector3 = pj.gp(cc.global_position + d * 1.2 + side * (k - 2) * 0.55)
			var x = tw.get_ref() if tw else null
			var to: Vector3 = pj.gp(x.global_position) if x != null and pj.live(x) else aim0
			var yz := to - from
			yz.y = 0.0
			var dn := yz.normalized() if yz.length() > 0.1 else d
			var a: Vector3 = to - dn * 2.0
			var sure := clampf(yz.length() / 22.0, 0.3, 1.2)
			_yuzgec(pj, v, from, a, to, dn, sure, k, cw))


## Yüzgeç yerde yüzer (eski yol birebir: from → a, yana dalgalanarak, zemine yapışık); bitince fırlayış + 0.55 sn'de vuruş
static func _yuzgec(pj, v: Dictionary, from: Vector3, a: Vector3, to: Vector3, dn: Vector3, sure: float, k: int, cw: WeakRef) -> void:
	var fin := S.parca(from, dn)
	var bitti := [false]
	if not v.is_empty():
		fin.add_child(S.mi(v, "yuzgec", "D", {"akis": 3.0, "dalga": 0.05, "salinim": 0.04, "kopuk": 1.0}))
		var iz := Node3D.new()   # ayrı kök: iz yüzgeçle dönmez, gidiş yönüne bakar
		fin.add_child(iz)
		iz.add_child(S.mi(v, "iz", "D", {"akis": 2.5, "dalga": 0.04, "kopuk": 1.0}))
	fin.scale = Vector3.ONE * 0.2
	fin.tik = func(n: S.Parca, dt: float) -> void:
		var q := clampf(n.t / sure, 0.0, 1.0)
		var p := from.lerp(a, q) + dn.cross(Vector3.UP) * sin(q * 7.0 + k) * 0.6 * (1.0 - q)
		p.y = Game.jutsu_floor_at(p).y
		var once := n.global_position
		n.global_position = p
		var hiz := p - once
		hiz.y = 0.0
		if hiz.length() > 0.001:
			S.yonelt(n, hiz)
		n.scale = Vector3.ONE * lerpf(0.2, 1.0, S.ease_out(n.t / 0.12))
		if n.get_child_count() > 1:
			(n.get_child(1) as Node3D).global_basis = Basis.looking_at(dn, Vector3.UP).scaled(n.global_basis.get_scale())
		if int(n.t * 60.0) % 6 == 0:
			O.YI.ekle(p, 1.0, O.YI.SU, 1.5, dn, 0.6)
		if q >= 1.0 and not bitti[0]:
			bitti[0] = true
			n.bitir(0.1)
			_firla(v, pj.gp(a), to, dn)
			pj.after(0.55, func():
				var cc = cw.get_ref()
				if cc != null and pj.live(cc):
					pj.hit(cc, to, 1.7, pj.inf(cc, ID, 0.9, {"knock": 3.0, "launch": -8.0, "kind": "heavy", "element": "suiton", "bleed": 1.5, "hitstop": 0.04}))
				if not v.is_empty():
					_inis(v, to, dn)
				Sfx.play("water", to, 1.5, 0.5))
	Sfx.play("water", from, 0.7, 0.3)   # dip vuruşu


## Fırlayış: yer yırtılır, köpekbalığı a'dan çıkar, burnu yukarı kırılır, 0.55 sn'de kısa yayla hedefe dalar
static func _firla(v: Dictionary, a: Vector3, to: Vector3, dn: Vector3) -> void:
	if v.is_empty():
		return
	var ck := S.parca(a, dn)
	var cm := S.mi(v, "cikis", "D", {"akis": 2.0, "dalga": 0.05, "kopuk": 1.0})
	ck.add_child(cm)
	ck.tik = func(n: S.Parca, _dt: float) -> void:
		var e := S.ease_out(n.t / 0.15)
		var son := clampf((n.t - 0.2) / 0.4, 0.0, 1.0)
		cm.scale = Vector3(0.4 + 0.8 * e, maxf(0.03, e * (1.0 - 0.6 * son)), 0.4 + 0.8 * e)
		cm.set_instance_shader_parameter("sonum", son)
	ck.omur = 0.6
	ck.sonme = 0.01
	S.damla(a + Vector3.UP * 0.3, 14, 0.4, Vector3.UP + dn * 0.4, 35.0, 3.0, 6.0, "D")
	var sh := S.parca(a, dn)
	var g := Node3D.new()
	sh.add_child(g)
	g.add_child(S.mi(v, "atla", "D", {"akis": 2.2, "dalga": 0.03, "salinim": 0.02}))
	var kp := Node3D.new()
	kp.position = Vector3(0, 0, 1.1)
	g.add_child(kp)
	kp.add_child(S.mi(v, "kuyruk_a", "D", {"akis": 2.4, "dalga": 0.03}))
	var tepe := 1.6 + a.distance_to(to) * 0.25
	sh.tik = func(n: S.Parca, _dt: float) -> void:
		var q := clampf(n.t / 0.55, 0.0, 1.0)
		var p := a.lerp(to, q) + Vector3.UP * (sin(q * PI) * tepe - 0.6 * (1.0 - S.ease_out(q / 0.2)))
		var q2 := minf(1.0, q + 0.02)
		var ileri := (a.lerp(to, q2) + Vector3.UP * sin(q2 * PI) * tepe) - (a.lerp(to, q) + Vector3.UP * sin(q * PI) * tepe)
		n.global_position = p
		if ileri.length() > 0.0001:
			S.yonelt(n, ileri)
		kp.rotation.y = sin(n.t * 14.0) * 0.4
		g.scale = Vector3.ONE * lerpf(0.4, 1.0, S.ease_out(q / 0.25))
		if q >= 0.92:
			for m in [g.get_child(0), kp.get_child(0)]:
				(m as MeshInstance3D).set_instance_shader_parameter("sonum", (q - 0.92) / 0.08)
	sh.omur = 0.56
	sh.sonme = 0.01


## İniş: dar dik taç + ıslak leke (ilk inişin köpüğü sonuncu gelene dek seyrelir)
static func _inis(v: Dictionary, to: Vector3, dn: Vector3) -> void:
	var p := S.parca(to, dn)
	var m := S.mi(v, "tac", "D", {"akis": 2.5, "dalga": 0.05, "salinim": 0.05, "kopuk": 1.0})
	p.add_child(m)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var a := S.ease_out(n.t / 0.12)
		var son := clampf((n.t - 0.25) / 0.6, 0.0, 1.0)
		m.scale = Vector3(0.6 + 0.4 * a + 0.3 * son, maxf(0.03, a * (1.0 - 0.55 * son)), 0.6 + 0.4 * a + 0.3 * son)
		m.set_instance_shader_parameter("sonum", son)
		m.set_instance_shader_parameter("kopuk", 1.0 - 0.6 * son)
	p.omur = 0.85
	p.sonme = 0.01
	S.damla(to + Vector3.UP * 0.4, 18, 0.4, Vector3.UP, 40.0, 4.0, 8.0, "D")
	S.islak(v, "islak", to, Vector2(2.4, 2.4), 6.0)
