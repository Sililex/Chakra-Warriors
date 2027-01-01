extends RefCounted
## Suien: Chakra Junkan v2 — Suiton rehberi kart 111: chakra yollarını izleyen çift yeşil dolaşım şeridi.
## Oynanış eskisiyle birebir (suiton_g23.chakra_junkan): meşguliyet 0.6, "power" hareketi 1.1, 12 sn Suien güçlenmesi (suien_junkan_until),
## 0.03 sn aralıklı döngüde her 8. adımda azami chakranın %2'si (~2.5%/sn), yazı + ses. Yeniden yapılırsa eskisi gibi ikinci döngü de işler.
## Görsel: plan/blender/suiton/v2/suien_chakra_junkan.py → data/fx_suien_chakra_junkan.bin.
##   Hazırlık: göğüsteki girdaptan akış omuz → dirsek → bileğe ayrılır (gerçek kemikler arasında, her kare).
##   Etkin: iki yassı şerit bedenden taşmadan ters eğimli halkalarda ters yönde döner (kubbe değil, açık yay).
##   Tek durum parametresi (yoğunluk): boşta yavaş / ince, yeni teknik yapıldığında hızlı; güçlenen Suien tekniğinde göğüs kaynağı bir an parlar.
##   Yenileme: ikinci görsel kök kurulmaz, var olanın süresi uzar. Bitiş: şeritler çözülür, uçlar bileklerden göğse geri yürür.

const ID := "suien_chakra_junkan"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const META := "sv2_junkan_kok"


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	pj.anim(c, "power", 1.1)
	var DUR := 12.0
	c.set_meta("suien_junkan_until", Game.now() + DUR)
	Combat.popup_text(c.global_position + Vector3.UP * 2.4, LazyFx.g("Lang").t("Chakra Junkan"), LazyFx.g("SuienFX").JADE_LIGHT)
	Sfx.play("charge", c.global_position, 1.1, 0.6)
	var h := {"c": c}   # geç çalışan işlev düğüm yakalamaz (atan silinirse hata yağmuru)
	pj.every(DUR, 0.03, func(i, _k):
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		if i % 8 == 0 and cc.get("chakra") != null and cc.get("max_chakra") != null:
			cc.chakra = minf(cc.max_chakra, cc.chakra + cc.max_chakra * 0.02), func(): pass)   # ~2.5%/sn
	_gorsel(pj, c, Game.now() + DUR + 0.3)


## Görsel kök (karakterin çocuğu). Varsa yalnız süresi uzar (yenilemede ikinci şerit grubu yok).
static func _gorsel(pj, c: Node3D, bitis: float) -> void:
	var eski = c.get_meta(META) if c.has_meta(META) else null
	if eski != null and is_instance_valid(eski):
		eski.set_meta("bitis", maxf(float(eski.get_meta("bitis")), bitis))
		eski.set_meta("parla", 1.0)
		eski.set_meta("yog", 1.0)
		return
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var G := O.su("G", 0.6)
	var hs := clampf(float(c.get("height")) if c.get("height") != null else 1.8, 0.8, 6.0) / 1.8
	var kok := Node3D.new()
	kok.set_meta("bitis", bitis)
	kok.set_meta("parla", 0.0)
	kok.set_meta("yog", 1.0)
	c.add_child(kok)
	c.set_meta(META, kok)
	# iki şerit: ters eğim, ters dönüş (ikincisi X'te ters çevrilir: baş öbür yöne)
	var pv: Array = []
	var sr: Array = []
	for k in 2:
		var p := Node3D.new()
		p.position = Vector3(0, (0.95 if k == 0 else 1.25) * hs, 0)
		p.rotation = Vector3(deg_to_rad(22.0 if k == 0 else -18.0), 0, deg_to_rad(8.0 if k == 0 else -6.0))
		kok.add_child(p)
		var don := Node3D.new()
		p.add_child(don)
		var s := O.mi(v, "serit", G, {"akis": 2.2, "dalga": 0.012, "salinim": 0.02, "kopuk": 1.0, "sonum": 1.0})
		s.scale = Vector3.ONE * hs * (1.0 if k == 0 else 0.9)
		if k == 1:
			s.rotation.x = PI
		don.add_child(s)
		don.rotation.y = randf() * TAU
		pv.append(don)
		sr.append(s)
	# göğüs kaynağı + kol akışları (sağ / sol: göğüs→omuz, omuz→dirsek, dirsek→bilek)
	var kay := O.mi(v, "kaynak", G, {"akis": 1.5, "dalga": 0.006, "kopuk": 1.0})
	kay.scale = Vector3.ONE * 0.01
	kok.add_child(kay)
	var kollar: Array = []
	for _s in 2:
		var zincir: Array = []
		for _j in 3:
			var kl := O.mi(v, "kol", G, {"akis": 3.0, "dalga": 0.004, "kopuk": 0.8, "sonum": 1.0})
			kl.top_level = true
			kok.add_child(kl)
			zincir.append(kl)
		kollar.append(zincir)
	var tree := kok.get_tree()
	var durum := {"t": 0.0, "nabiz": 0.0, "kok": kok, "c": c, "kay": kay}
	# güçlenen Suien tekniği: kaynak bir an parlar (Suien teknikleri bu süre içinde %30 güçlü)
	var on_cast := func(caster, jid) -> void:
		var kk = durum["kok"]
		if is_instance_valid(kk) and is_instance_valid(durum["c"]) and caster == durum["c"] and jid != ID and (String(jid).begins_with("suien_") or jid == "seisui_ryujin_no_taki"):
			kk.set_meta("parla", 1.0)
			kk.set_meta("yog", 1.0)
	Jutsu.jutsu_cast.connect(on_cast)
	var cb_h: Array = []
	var cb := func() -> void:
		var kk = durum["kok"]
		var cc = durum["c"]
		var ky = durum["kay"]
		if not is_instance_valid(kk) or not is_instance_valid(cc) or not is_instance_valid(ky):
			return
		var dt: float = kk.get_process_delta_time()
		durum["t"] += dt
		var t: float = durum["t"]
		var kalan: float = float(kk.get_meta("bitis")) - Game.now()
		var yog: float = maxf(0.45, float(kk.get_meta("yog")) - dt * 0.4)
		kk.set_meta("yog", yog)
		var parla: float = maxf(0.0, float(kk.get_meta("parla")) - dt / 0.35)
		kk.set_meta("parla", parla)
		var son := clampf(1.0 - kalan / 0.6, 0.0, 1.0)   # 0 etkin → 1 bitti
		if kalan <= 0.0 or not pj.live(cc):
			kk.queue_free()
			return
		var uzak := O.kamera_uzak(cc.global_position)
		# şeritler: hazırlık 0.3-0.65 sn başlarından doğar; bitişte çözülür
		var dog := clampf((t - 0.3) / 0.35, 0.0, 1.0)
		var w := lerpf(2.6, 6.8, yog)
		for k in 2:
			var don: Node3D = pv[k]
			don.rotation.y += w * dt * (1.0 if k == 0 else -1.15)
			don.position.y = 0.07 * hs * sin(t * (1.3 + 0.4 * k) + k * 2.0)
			var s: MeshInstance3D = sr[k]
			s.set_instance_shader_parameter("sonum", maxf(1.0 - dog, son))
			s.set_instance_shader_parameter("akis", lerpf(1.6, 3.8, yog))
			s.set_instance_shader_parameter("salinim", lerpf(0.015, 0.045, yog))
			s.set_instance_shader_parameter("kopuk", 0.8 + 0.6 * parla)
		# göğüs kaynağı (kemik) + kollar
		var m = cc.get("model")
		var sk: Skeleton3D = m.skel if m != null and is_instance_valid(m) and m.get("skel") != null else null
		var gogus := _kemik(sk, "UpperChest", cc, Vector3(0, 1.35 * hs, 0.12 * hs))
		var fw: Vector3 = cc.face_dir() if cc.has_method("face_dir") else -cc.global_basis.z
		var kp := clampf(t / 0.2, 0.0, 1.0) * (1.0 - clampf((son - 0.75) / 0.25, 0.0, 1.0))
		ky.global_position = gogus + fw * 0.16 * hs
		ky.global_basis = Basis.looking_at(fw, Vector3.UP) * Basis(Vector3.BACK, t * 2.5)
		ky.scale = Vector3.ONE * hs * maxf(0.01, kp * (1.0 + 0.6 * parla * parla) * (1.0 + 0.05 * sin(t * 6.0)))
		ky.set_instance_shader_parameter("kopuk", 1.0 + 1.5 * parla)
		ky.visible = uzak < 45.0
		for si in 2:
			var sag := si == 0
			var nok := [gogus,
				_kemik(sk, "RightUpperArm" if sag else "LeftUpperArm", cc, Vector3((-0.2 if sag else 0.2) * hs, 1.42 * hs, 0)),
				_kemik(sk, "RightLowerArm" if sag else "LeftLowerArm", cc, Vector3((-0.3 if sag else 0.3) * hs, 1.15 * hs, 0)),
				_kemik(sk, "RightHand" if sag else "LeftHand", cc, Vector3((-0.35 if sag else 0.35) * hs, 0.9 * hs, 0))]
			for j in 3:
				var kl: MeshInstance3D = kollar[si][j]
				kl.visible = uzak < 40.0
				if not kl.visible:
					continue
				var a: Vector3 = nok[j]
				var b: Vector3 = nok[j + 1]
				var d := b - a
				if d.length() < 0.02:
					kl.visible = false
					continue
				var bb := Basis.looking_at(d, Vector3.UP if absf(d.normalized().y) < 0.95 else Vector3.FORWARD)
				var kal := hs * (0.75 + 0.35 * yog)
				kl.global_transform = Transform3D(Basis(bb.x * kal, bb.y * kal, bb.z * d.length()), a)
				# hazırlık: göğüsten bileğe sırayla dolar; bitiş: bilekten göğse sırayla çekilir
				var gir := clampf((t - j * 0.11) / 0.16, 0.0, 1.0)
				var cik := clampf((son - (2 - j) * 0.28) / 0.3, 0.0, 1.0)
				kl.set_instance_shader_parameter("sonum", maxf(1.0 - gir, cik) * 0.95 + (0.05 if j == 2 and son > 0.0 else 0.0))
		# düzenli düşük nabız
		durum["nabiz"] += dt
		if durum["nabiz"] > 1.8 and son <= 0.0:
			durum["nabiz"] = 0.0
			Sfx.play("water", cc.global_position, 0.5, 0.12)
	cb_h.append(cb)
	tree.process_frame.connect(cb)
	kok.tree_exiting.connect(func():
		if tree.process_frame.is_connected(cb_h[0]):
			tree.process_frame.disconnect(cb_h[0])
		if Jutsu.jutsu_cast.is_connected(on_cast):
			Jutsu.jutsu_cast.disconnect(on_cast)
		var cc = durum["c"]
		if is_instance_valid(cc) and cc.has_meta(META) and cc.get_meta(META) == durum["kok"]:
			cc.remove_meta(META))


## Kemiğin dünya konumu (yoksa karaktere göre yedek nokta)
static func _kemik(sk: Skeleton3D, ad: String, c: Node3D, yedek: Vector3) -> Vector3:
	if sk:
		var bi := sk.find_bone(ad)
		if bi >= 0:
			return (sk.global_transform * sk.get_bone_global_pose(bi)).origin
	return c.global_transform * yedek
