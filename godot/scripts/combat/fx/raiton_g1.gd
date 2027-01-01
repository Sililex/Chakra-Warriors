extends RefCounted
## Raiton grup 1. Görünen her şey Blender'dan: plan/blender/raiton/grup1.py (kendi boyası shaders/raiton/raiton_ark.gdshader).
## Kare dizisi oynatıcısı ortak (katon_alev.gd). Hasar, menzil, süre, sersemletme satırları eski kayıttaki değerlerle.
## DURUM: yalnız raikyu ve raigeki güncel (2. tur, plan/blender/raiton/grup_a.py); öteki beş işlev eski tur, BAĞLAMA.
## Yoğurma (tuş basılı): kur() boyu kendisi büyütür; burada VFX.yog ile elle çarpılan yalnız iz ve yer uzaklıkları.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")

const MAVI := Color(0.45, 0.75, 1.0)


static func _isik(pj: Node, p: Vector3, guc: float, menzil: float, sn: float, renk: Color) -> void:
	KA.isik(pj, p, guc, menzil, sn).light_color = renk


static func _yassi(d: Vector3) -> Vector3:
	var f := Vector3(d.x, 0.0, d.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


## Kendi döngü sesi: düğümün çocuğu, düğüm silinince susar (yoğurma çıtırtısı, uçuş uğultusu). Tek atımlık sesler Sfx.play ile
static func _dongu_ses(d: Node3D, ad: String, vol: float) -> void:
	var st = load("res://assets/sfx/%s_v%d.ogg" % [ad, randi() % 2])
	var v := float(Game.settings["sfx"]) * vol
	if not (st is AudioStreamOggVorbis) or v <= 0.01:
		return
	st = st.duplicate()
	st.loop = true
	var p := AudioStreamPlayer3D.new()
	p.stream = st
	p.unit_size = 12.0
	p.max_distance = 120.0
	p.volume_db = linear_to_db(v)
	p.autoplay = true
	d.add_child(p)


## Çarpılanın üstündeki döngü: gövdeyle birlikte gider, süre bitince kopar
static func _isabet(e: Node3D, id: String, sn: float) -> void:
	if not is_instance_valid(e):
		return
	var h = e.get("height")
	var d = KA.kur(id, "isabet", (float(h) / 1.75 if h != null else 1.0) / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.25})
	e.add_child(d)


## Mühür / basılı tutma sırasındaki yük (her tekniğin kendi 'topla' parçası). cast_anim.gd mühürler bitince bir kez çağırır, düğümü
## her karede topla_yer ile yerine koyar, salınımdan 'gec' saniye sonra bitirir. el: R, L, orta (iki avucun ortası), yer (elin altı), ayak
const TOPLA := {
	"raiton_nagashi": {"el": "ayak", "gec": 0.0, "bas": 0.10},
	"raikyu": {"el": "orta", "gec": 0.2, "bas": 0.22},
	"raigeki": {"el": "R", "gec": 0.3, "bas": 0.10, "kol": true},
	"raiton_ikazuchi_unagi": {"el": "R", "gec": 0.0, "bas": 0.15},
	"raiton_raiju_tsuiga": {"el": "yer", "gec": 0.2, "bas": 0.30, "yon": true},
	"raisen": {"el": "R", "gec": 0.3, "bas": 0.08, "yon": true},
	"thunderbolt": {"el": "orta", "gec": 0.3, "bas": 0.20},
}


static func topla_kur(c: Node3D, id: String) -> Node3D:
	if not TOPLA.has(id):
		return null
	var yg := VFX.yog
	VFX.yog = 1.0
	var d = KA.kur(id, "topla", float(TOPLA[id].get("boy", 1.0)), {"dogus": 0.18})
	VFX.yog = yg
	d.top_level = true
	c.add_child(d)
	if id == "raikyu" or id == "raigeki":
		_dongu_ses(d, "rai_kaminari_topla" if id == "raikyu" else "rai_eda_topla", 0.8)
	return d


## k: yoğurma payı (1 = basılı tutulmadı); büyüme ölçülü (el ucunda kalsın)
static func topla_yer(d: Node3D, pj, c: Node3D, id: String, k := 1.0, sal := false) -> void:
	var o: Dictionary = TOPLA[id]
	var r: Vector3 = pj.live_hand(c, true)
	var p := r
	match String(o["el"]):
		"orta": p = (r + pj.live_hand(c, false)) * 0.5 if not sal else pj.live_hand(c, false) + Vector3.UP * 0.27   # salınımda sağ el geri çekilir, düğüm alt avuçta kalır
		"yer": p = pj.gp(r) + Vector3.UP * 0.02
		"ayak": p = c.global_position
	var y: Vector3 = c.face_dir() if o.get("yon", false) else Vector3.FORWARD
	if o.get("kol", false) and c.get("model") and c.model.skel:   # ön kol boyunca: +ileri = dirsekten yumruğa
		var sk: Skeleton3D = c.model.skel
		var b := sk.find_bone("RightLowerArm")
		if b >= 0:
			var v := r - sk.global_transform * sk.get_bone_global_pose(b).origin
			if v.length() > 0.05:
				d.global_transform = Transform3D(Basis.looking_at(v, Vector3.UP if absf(v.normalized().y) < 0.98 else Vector3.RIGHT).scaled(Vector3.ONE * (1.0 + 0.35 * clampf(k - 1.0, 0.0, 1.0))), r)
				return
	d.global_transform = Transform3D(Basis.looking_at(_yassi(y), Vector3.UP).scaled(Vector3.ONE * (1.0 + 0.35 * clampf(k - 1.0, 0.0, 1.0))), p)


## Toprağın çatallı yarılması: açılış (0.53 sn, bir kez) + kalan hâli + yanık + dallar boyunca gezinen kıvılcım
static func _yarik(pj, id: String, g: Vector3, yon: Vector3, sn: float) -> void:
	var ses := "rai_kaminari" if id == "raikyu" else "rai_eda"
	pj.after(0.08, func(): Sfx.play(ses + "_yer", g, 1.0, 0.45))
	pj.after(0.12, func(): Sfx.play(ses + "_sonme", g, 1.0, 0.8))
	KA.koy(pj, KA.kur(id, "patla"), g, yon)
	pj.after(0.5, func():
		KA.koy(pj, KA.kur(id, "yarik", 1.0, {"omur": sn - 0.5, "sonme": 0.6}), g, yon))
	KA.iz(pj, id, g, Vector2(4.4, 4.4) * VFX.yog, sn, yon)
	KA.koy(pj, KA.kur(id, "artik", 1.0, {"omur": 1.6, "sonme": 0.4}), g, yon)


# ================================================================ Raiton: Hōden (raiton_nagashi)
## Bütün beden boşalır: köşeli kollar dışa atlar, yere saplanır, yerde cam damarlı yanık ağaç ve üstünde gezinen kıvılcım kalır.
static func raiton_nagashi(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "raiton_nagashi"
	var m = Jutsu._mult(c) * Jutsu._elem_bonus(c, "raiton")
	var g: Vector3 = pj.gp(c.global_position)
	var y: Vector3 = c.face_dir()
	Sfx.play("chidori", c.global_position, 1.3)
	KA.koy(pj, KA.kur(ID, "bosal", 1.0), g, y)
	_isik(pj, g + Vector3.UP * 1.2, 3.0, 9.0, 0.4, MAVI)
	KA.iz(pj, ID, g, Vector2(9.2, 9.2) * VFX.yog, 9.0, y)
	KA.koy(pj, KA.kur(ID, "artik", 1.0, {"omur": 4.4, "sonme": 0.6}), g, y)
	KA.koy(pj, KA.kur(ID, "cam", 1.0, {"omur": 8.0, "sonme": 1.0, "dogus": 0.12}), g, y)
	for e in Combat.hit_sphere(c, c.global_position + Vector3.UP, 4.0, {"dmg": 16.0 * m, "element": "raiton", "knock": 8.0, "kind": "heavy", "stun": 1.5, "hitstop": 0.06}):
		_isabet(e, ID, 1.5)
	GroundFX.add(g, "cracked", 2.4, 5.0)


# ================================================================ Raikyū
static func raikyu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "raikyu"
	pj.busy(c, 0.5)
	var tt = pj.tg(c, t, 26.0)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		Sfx.play("rai_kaminari_salim", pj.hand_pos(c, true), 1.0, 0.85)
		var from: Vector3 = pj.hand_pos(c, true)
		var dir: Vector3 = pj.aim_at(c, tt, from)
		var info = {"knock": 8.0 * 1.2, "kind": "heavy", "element": "raiton", "hitstop": 0.05, "stun": 0.6}
		var mm := _mermi(KA.kur(ID, "ucus"), dir)
		_dongu_ses(mm, "rai_kaminari_ucus", 0.9)
		var pr = pj.shot(c, from, dir, 34.0, mm, pj.inf(c, ID, 0.9, info), null, false, 1.6, func(p, h):
			Sfx.play("rai_kaminari_vurus", p)
			KA.koy(pj, KA.kur(ID, "carp"), p, _yassi(dir))
			_isik(pj, p, 1.8, 3.5, 0.12, MAVI)
			var g: Vector3 = pj.gp(p)
			if p.y - g.y < 2.5:
				_yarik(pj, ID, g, _yassi(dir), 8.0)
			RaitonLib.wet_shock(p, 1.2)
			if h is Node3D and h.has_method("take_hit"):
				_isabet(h, ID, 0.6))
		pr.radius = 0.35 + 1.0 * 0.4)


## Mermi modeli: ileri -Z atış yönüne
static func _mermi(d: Node3D, dir: Vector3) -> Node3D:
	var n := Node3D.new()
	n.add_child(d)
	d.basis = Basis.looking_at(dir, Vector3.UP if absf(dir.normalized().y) < 0.98 else Vector3.RIGHT)
	return n


# ================================================================ Raigeki
static func raigeki(pj, c: Node3D, t: Node3D) -> void:
	const ID := "raigeki"
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 0.6)
	pj.after(0.15, func():
		Sfx.play("rai_eda_salim", pj.hand_pos(c, true), 1.0, 0.8)
		pj._jump_at(c, tt, 0.0, 14.0 if tt else 3.0))
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var d: Vector3 = c.face_dir()
		var at: Vector3 = c.global_position + Vector3.UP * 1.1 + d * 1.2
		KA.koy(pj, KA.kur(ID, "darbe"), pj.live_hand(c, true) + d * 0.04, d)
		_isik(pj, at + d, 1.8, 3.5, 0.12, MAVI)
		var g: Vector3 = pj.gp(at)
		if at.y - g.y < 2.5:
			_yarik(pj, ID, pj.gp(c.global_position + d * (0.6 + 1.7 * VFX.yog)), d, 8.0)
		RaitonLib.wet_shock(at, 1.0)
		for e in pj.hit(c, at, 1.8, pj.inf(c, ID, 1.3, {"knock": 8.0, "kind": "heavy", "element": "raiton"})):
			pj.st(e, "stun", 0.9)
			_isabet(e, ID, 0.9)
		Sfx.play("rai_eda_vurus", at))


# ================================================================ Raiton: Ikazuchi Unagi (kement)
static func ikazuchi_unagi(pj, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_ikazuchi_unagi"
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 0.9)
	if tt == null:   # tutacak kimse yok: kement öne savrulur, boşta kopar
		var h0: Vector3 = pj.hand_pos(c, true)
		var u0 = KA.koy(pj, KA.kur(ID, "uc", 1.0, {"omur": 0.18, "sonme": 0.12}), h0, c.face_dir())
		u0.create_tween().tween_property(u0, "global_position", h0 + c.face_dir() * 7.0, 0.2)
		return
	pj.st(tt, "bind", 2.0)
	var ip = KA.kur(ID, "kement", 1.0, {"yol": true, "omur": 1.85, "sonme": 0.2})
	pj.add_child(ip)
	ip.global_transform = Transform3D.IDENTITY
	var uc = KA.kur(ID, "uc", 1.0, {"omur": 0.15, "sonme": 0.05})
	pj.add_child(uc)
	var cw: WeakRef = weakref(c)
	var tw: WeakRef = weakref(tt)
	var uw: WeakRef = weakref(uc)
	ip.tik = func(d, _dt):
		var cx = cw.get_ref()
		var tx = tw.get_ref()
		if cx == null or tx == null:
			d.bitir(0.1)
			return
		var a: Vector3 = pj.live_hand(cx, true)
		var b: Vector3 = tx.global_position + Vector3.UP * 1.05
		b -= _yassi(b - a) * 0.45
		var u: float = d.t
		var r := clampf(u / 0.15, 0.02, 1.0)
		var sal := 0.55 * exp(-u * 3.0) + 0.10
		var sag := _yassi(b - a).cross(Vector3.UP)
		var q := PackedVector3Array()
		for i in 24:
			var w := i / 23.0 * r
			var z := sin(PI * w)
			q.append(a + (b - a) * w + sag * sin(w * 9.0 - u * 14.0) * sal * z + Vector3.UP * (0.25 * z * (1.0 if u < 0.3 else 0.2) + cos(w * 7.0 - u * 11.0) * sal * 0.4 * z))
		d.yol_ver(q)
		var ux = uw.get_ref()
		if ux != null:
			var yn := q[23] - q[21]
			if yn.length() > 0.001:
				ux.global_transform = Transform3D(Basis.looking_at(yn, Vector3.UP if absf(yn.normalized().y) < 0.98 else Vector3.RIGHT), q[23])
	ip.tik.call(ip, 0.0)
	var tb := Vector2(4.0, 4.0)
	pj.after(0.15, func():
		if not pj.live(tt):
			return
		var h = tt.get("height")
		tt.add_child(KA.kur(ID, "sarma", (float(h) / 1.75 if h != null else 1.0) * 1.05 / maxf(1.0, VFX.yog), {"omur": 1.85, "sonme": 0.08}))
		KA.iz(pj, ID, pj.gp(tt.global_position), tb * 0.68, 4.0))
	pj.after(2.0, func():
		if is_instance_valid(tt):
			KA.koy(pj, KA.kur(ID, "kopma"), tt.global_position, c.face_dir() if is_instance_valid(c) else Vector3.FORWARD))
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(2.0, 0.4, func(_i, _k):
		var tt_can = VFX.canli(tt_kutu)
		if pj.live(tt_can):
			_isik(pj, tt_can.global_position + Vector3.UP, 2.2, 6.0, 0.18, MAVI)
			tt_can.take_hit(pj.inf(c, ID, 0.25, {"knock": 0.0, "kind": "light", "element": "raiton"})), Callable())
	Sfx.play("thunder", tt.global_position, 1.5)


# ================================================================ Raiton: Raijū Tsuiga (gelincik)
static func raiju_tsuiga(pj, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_raiju_tsuiga"
	var tt = pj.tg(c, t, 26.0)
	pj.busy(c, 0.6)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		var g0: Vector3 = pj.gp(c.global_position + c.face_dir() * 1.0)
		var from: Vector3 = g0 + Vector3.UP * 0.7
		var dir: Vector3 = _yassi(pj.aim_at(c, tt, from))
		KA.koy(pj, KA.kur(ID, "dogus", 1.1), g0, dir)
		var hv := Node3D.new()
		var kos = KA.kur(ID, "kos", 1.25)
		kos.position.y = -0.7
		hv.add_child(kos)
		var pr = pj.shot(c, from, dir, 24.0, hv, pj.inf(c, ID, 1.1, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.8}), tt, false, 2.0, func(p, h):
			var g: Vector3 = pj.gp(p)
			KA.koy(pj, KA.kur(ID, "carp", 1.15), g if p.y - g.y < 2.0 else p - Vector3.UP * 0.8, dir)
			_isik(pj, p, 5.0, 10.0, 0.35, MAVI)
			if p.y - g.y < 2.5:
				KA.iz(pj, ID, g, Vector2(6.6, 6.6) * VFX.yog, 7.0)
			RaitonLib.wet_shock(p, 1.2)
			if h is Node3D and h.has_method("take_hit"):
				_isabet(h, ID, 0.8))
		pr.homing_turn = 4.0
		pr.radius = 0.8
		var prw: WeakRef = weakref(pr)
		kos.tik = func(d, _dt):   # güdümle dönerken burnu gidiş yönüne, ayağı zemine
			var pr2 = prw.get_ref()
			if pr2 == null or not d.is_inside_tree():
				return
			var v: Vector3 = _yassi(pr2.vel)
			var p: Vector3 = pr2.global_position
			var yz: float = pj.gp(p).y
			d.global_transform = Transform3D(Basis.looking_at(v, Vector3.UP), Vector3(p.x, yz if p.y - yz < 1.6 else p.y - 0.7, p.z))
		var pr_kutu := [pr]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(2.0, 0.14, func(i, _k):
			var pr_can = VFX.canli(pr_kutu)
			if is_instance_valid(pr_can) and not pr_can.is_queued_for_deletion():
				var g: Vector3 = pj.gp(pr_can.global_position)
				if pr_can.global_position.y - g.y < 1.6:
					var v: Vector3 = _yassi(pr_can.vel)
					KA.iz(pj, ID, g + v.cross(Vector3.UP) * (0.2 if int(i) % 2 == 0 else -0.2), Vector2(0.9, 0.9), 2.5, v, 1.0, "pati"), Callable()))
	Sfx.play("chidori", c.global_position, 1.2)


# ================================================================ Raisen
static func raisen(pj, c: Node3D, t: Node3D) -> void:
	const ID := "raisen"
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 26.0)
	var sap := []   # saplanma yerleri: ardışık ikisi arasında akım köprüsü
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var from: Vector3 = pj.hand_pos(c, true)
		for k in 4:
			pj.after(k * 0.05, func():
				var dir: Vector3 = pj.aim_at(c, tt, from).rotated(Vector3.UP, (k - 1.5) * 0.05)
				var y = KA.kur(ID, "ucus", 1.1)
				var n := _mermi(y, dir)
				y.basis = y.basis * Basis(Vector3.BACK, 0.7 if k % 2 == 0 else -0.7)
				pj.shot(c, from, dir, 40.0, n, pj.inf(c, ID, 0.3, {"knock": 2.0, "kind": "light", "element": "raiton", "stun": 0.3}), tt, false, 1.2, func(p, h):
					KA.koy(pj, KA.kur(ID, "carp", 1.1), p, _yassi(dir))
					_isik(pj, p, 2.0, 5.0, 0.2, MAVI)
					RaitonLib.wet_shock(p, 0.6)
					if not sap.is_empty() and p.distance_to(sap[-1]) > 0.15 and p.distance_to(sap[-1]) < 3.0:
						_bag(pj, ID, sap[-1], p)
					if sap.is_empty():
						var g: Vector3 = pj.gp(p)
						if p.y - g.y < 2.5:
							KA.iz(pj, ID, g, Vector2(2.0, 2.0) * VFX.yog, 4.0)
						if h is Node3D and h.has_method("take_hit"):
							_isabet(h, ID, 0.7)
					sap.append(p))))
	Sfx.play("chidori", c.global_position, 1.6, 0.5)


static func _bag(pj: Node, id: String, a: Vector3, b: Vector3) -> void:
	var L := a.distance_to(b)
	var d = KA.kur(id, "bag", 1.0 / maxf(1.0, VFX.yog), {"omur": 0.5, "sonme": 0.2, "boy": Vector3(1.6, 1.6, L)})
	KatonLib.put(pj, d, a)
	d.look_at(b, Vector3.UP if absf((b - a).normalized().y) < 0.98 else Vector3.RIGHT)


# ================================================================ Raiton: Sandāboruto
static func thunderbolt(pj, c: Node3D, t: Node3D) -> void:
	const ID := "thunderbolt"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 30.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	pj.after(0.24, func():
		if pj.live(c):
			KA.koy(pj, KA.kur(ID, "ip"), (pj.live_hand(c, true) + pj.live_hand(c, false)) * 0.5 + Vector3.UP * 0.2, c.face_dir()))
	for k in 4:
		var q: Vector3 = at + Vector3(randf_range(-2, 2), 0, randf_range(-2, 2))
		pj.after(0.30 + k * 0.12, func():   # öncü 0.05 sn önce iner; asıl çakma ve hasar eski anda
			KA.koy(pj, KA.kur(ID, "yildirim"), pj.gp(q), Vector3.FORWARD.rotated(Vector3.UP, k * 2.1)))
		pj.after(0.35 + k * 0.12, func():
			var g: Vector3 = pj.gp(q)
			_isik(pj, g + Vector3.UP * 1.5, 5.0, 14.0, 0.3, MAVI)
			KA.iz(pj, ID, g, Vector2(4.2, 4.2) * VFX.yog, 14.0)
			KA.koy(pj, KA.kur(ID, "cam", 0.9 + 0.12 * (k % 2), {"omur": 12.0, "sonme": 1.0, "dogus": 0.08}), g, Vector3.FORWARD.rotated(Vector3.UP, k * 1.7))
			for e in pj.hit(c, q + Vector3.UP, 2.6, pj.inf(c, ID, 0.5, {"knock": 6.0, "launch": 3.0, "kind": "heavy", "element": "raiton", "stun": 0.6})):
				_isabet(e, ID, 0.6))
	pj.shake(0.6)
	Sfx.play("thunder", at, 0.7)
