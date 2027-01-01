extends RefCounted
## Katon: Gōka Tenrō v2 (Katon rehberi kart 67, palet S; kaynak refs/kusa/Great_Fire_Heavenly_Prison.png): Mui hedefe sıçrar, avucunda kızıl
## mühür girdabı döner; avuç göğse basılınca temas noktasından burgulu kızıl mühür bantları uzuvlara yayılır, beden kızıl alev ağıyla sarılır,
## bastırma biterken ağ temas noktasına çekilip kaybolur; geride Tenrō sisteminin küçük damgası kalır.
## Oynanış eskisiyle birebir (tenro_clan_fx.katon_goka_tenro): menzil 18, hedef yoksa uyarı, meşguliyet 1.3, 0.45 sn sıçrayış, 0.47 sn damga:
## vuruş (yarıçap + 1.4) 1.0 × çarpan, yanma 3; dönüşüm / pelerin / lanetli mühür bastırma (Sennin modu hariç), damga dönen jinchūriki'ye.
## Görsel: plan/blender/katon/v2/katon_goka_tenro.py → data/fx_katon_goka_tenro.bin. Her şey her karede (60+ FPS), hedefin yerinde.

const ID := "katon_goka_tenro"
const BOYA := {
	"ag": [Vector3(0.22, 0.006, 0.02), Vector3(1.5, 0.1, 0.02), Vector3(2.8, 0.75, 0.06), Vector3(5, 3.4, 0.9), {"sik": Vector2(0.6, 3.5), "kontrast": 1.3, "yirt": 0.25, "kontur": 0.08}],
	"yalaz": [Vector3(0.16, 0.004, 0.022), Vector3(1.15, 0.05, 0.018), Vector3(2.2, 0.42, 0.04), Vector3(4.4, 2.7, 0.6), {"sik": Vector2(0.9, 5), "kontrast": 1.7, "yirt": 0.6, "delik": 0.08, "kontur": 0.13}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const KIZIL := Color(1.0, 0.22, 0.1)
## eski etkin zamanlama (palm stili, 0.5 / 0.7); kendi 60 kare/sn klibi (yapan.py anahtarları aynen)
const PANIM := {"base": "palm", "bl": "k_katon_goka_tenro", "pre": 0.5, "post": 0.7, "kendi": true}


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 18.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if tt == null or not pj.live(tt):
		if c is Player:
			Hud.msg(LazyFx.g("Lang").t("Gōka Tenrō: damgalanacak hedef yok."), Color(1.0, 0.7, 0.4))
		return
	pj.busy(c, 1.3)
	var tr: float = float(tt.get("radius") if tt.get("radius") != null else 0.5)
	var hgt: float = float(tt.get("height") if tt.get("height") != null else 1.8)
	# sıçrayış: hedefin göğüs hizasına (dev hedefte yukarı) yay çizerek
	var to: Vector3 = tt.global_position - c.global_position
	to.y = 0.0
	var fw: Vector3 = to.normalized() if to.length() > 0.01 else Vector3.FORWARD
	var land: Vector3 = tt.global_position - fw * (tr + 0.9)
	var p0: Vector3 = c.global_position
	var top: float = maxf(1.5, hgt * 0.45)
	if c.has_method("face_to"):
		c.face_to(tt.global_position)
	pj.anim(c, "jump", 1.4)
	var tw := c.create_tween()
	tw.tween_method(func(x: float):
		var c_l0: Node3D = __cw.get_ref()
		if is_instance_valid(c_l0):
			c_l0.global_position = p0.lerp(land, x) + Vector3.UP * (sin(x * PI) * top * 0.6 + x * maxf(0.0, hgt * 0.35 - 1.0)), 0.0, 1.0, 0.45).set_trans(Tween.TRANS_SINE)
	# avuçta kızıl girdap (yolda)
	var hand: Node3D = pj.bone_attach(c, "RightHand")
	if not v.is_empty():
		_avuc(v, c, hand, fw)
	Sfx.play("chakra", c.global_position, 0.7, 0.6)
	pj.after(0.47, func():
		var c_l1: Node3D = __cw.get_ref()
		var tt_l1 = __ttw.get_ref()
		if not pj.live(tt_l1) or not pj.live(c_l1):
			return
		pj.anim(c_l1, "push", 1.6)
		var chest: Vector3 = tt_l1.global_position + Vector3.UP * hgt * 0.55
		var izle := [tt_l1]
		if not v.is_empty():
			_damga(v, izle, chest, fw, tr, hgt)
		if c_l1 is Player or (Game.player != null and Game.player.global_position.distance_to(chest) < 25.0):
			_kizil_ekran(c_l1, 0.42, 0.6)
		Sfx.play("fire", chest, 0.55, 1.0)
		Sfx.play("boom", chest, 0.5, 0.5)   # kalın damga
		pj.shake(0.6)
		var m: float = Jutsu._mult(c_l1) * Jutsu._elem_bonus(c_l1, "katon")
		pj.hit(c_l1, chest, tr + 1.4, pj.inf(c_l1, "katon_goka_tenro", 1.0 * m, {"knock": 0.0, "launch": 0.0, "kind": "heavy", "burn": 3.0, "element": "katon"}))
		if pj.live(tt_l1):
			var jh = tt_l1.get("jin_host")
			LazyFx.g("TenroClanFX").suppress(tt_l1)
			var who: Node3D = tt_l1
			if jh != null and is_instance_valid(jh) and pj.live(jh):
				who = jh   # canavar formu dağıldı: damga geri dönen jinchūriki'ye
			if pj.live(who):
				izle[0] = who   # ağ yeni bedene geçer (dev formdan normale)
				LazyFx.g("TenroFX").brand(pj, c_l1, who)
		pj.after(0.5, func():   # geri çekilen ateş sesi
			Sfx.play("fire", chest, 1.4, 0.4)))
	pj.free_after(1.2, hand)


## Avuç girdabı: elin önünde, hedefe dönük; büyüyerek döner, temasta söner
static func _avuc(v: Dictionary, c: Node3D, hand: Node3D, fw: Vector3) -> void:
	var __handw = O.zb(hand)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var n := O.mi(v, "avuc", _boya("yalaz"), {"dalga": 0.02, "salinim": 0.03, "akis": 4.0, "ton_kay": 0.15})
	O.sahne().add_child(n)
	var yer := func() -> Vector3:
		var c_l0: Node3D = __cw.get_ref()
		var hand_l0: Node3D = __handw.get_ref()
		if hand_l0 != null and is_instance_valid(hand_l0):
			return hand_l0.global_position + fw * 0.25
		return (c_l0.global_position if is_instance_valid(c_l0) else Vector3.ZERO) + Vector3.UP * 1.3 + fw * 0.5
	n.global_position = yer.call()
	var l := O.isik(n, 3.0, 6.0, KIZIL)
	O.surec(n, 0.56, func(x: float):
		n.global_position = yer.call()
		n.global_basis = Basis.looking_at(fw, Vector3.UP).rotated(fw, x * 14.0)
		var g := smoothstep(0.0, 0.3, x)
		n.scale = Vector3.ONE * (0.15 + 0.55 * g)
		n.set_instance_shader_parameter("sonum", clampf((x - 0.47) / 0.09, 0.0, 1.0))
		if l:
			l.light_energy = 3.0 * g)


## Damga: temas mührü + beden ağı (temastan uzuvlara yayılır, sonra temas noktasına çekilir) + kızıl diller; hedefin yerinde, hedef ölçüsünde
static func _damga(v: Dictionary, izle: Array, chest: Vector3, fw: Vector3, tr: float, hgt: float) -> void:
	var S := _boya("ag")
	var b := clampf(0.55 + tr * 0.35, 0.7, 4.0)
	var uzak := O.kamera_uzak(chest)
	# temas mührü: göğüs önünde, yapana dönük; merkezden dışa açılır
	var dm := O.mi(v, "damga", S, {"dalga": 0.0, "salinim": 0.0, "akis": 3.0, "sonum": 1.0, "ton_kay": 0.3})
	O.sahne().add_child(dm)
	var dp := chest - fw * (tr + 0.15)
	dm.global_position = dp
	dm.global_basis = Basis.looking_at(-fw, Vector3.UP)
	var l := O.isik(dm, 8.0, 10.0 + 3.0 * b, KIZIL)
	if l:
		l.position = Vector3(0, 0, -0.8)
	O.surec(dm, 1.3, func(x: float):
		var ac := 1.0 - pow(1.0 - clampf(x / 0.14, 0.0, 1.0), 3.0)
		var cek := clampf((x - 0.85) / 0.45, 0.0, 1.0)
		dm.scale = Vector3.ONE * b * (0.35 + 0.65 * ac) * (1.0 - 0.75 * cek)
		dm.set_instance_shader_parameter("sonum", maxf(1.0 - ac, cek))
		dm.set_instance_shader_parameter("ton_kay", 0.45 * (1.0 - clampf(x / 0.3, 0.0, 1.0)))
		dm.rotation.z += 0.01
		if l:
			l.light_energy = 8.0 * (1.0 - clampf(x / 1.0, 0.0, 1.0)))
	# beden ağı + diller: hedefi izler (form değişince yeni bedene geçer); ölür / kaybolursa hemen söner
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = (izle[0] as Node3D).global_position
	var ag := O.mi(v, "ag", S, {"dalga": 0.0, "salinim": 0.02, "akis": 3.4, "sonum": 1.0})
	kok.add_child(ag)
	var yl: MeshInstance3D = null
	if uzak < 40.0:
		yl = O.mi(v, "yalaz", _boya("yalaz"), {"dalga": 0.03, "salinim": 0.08, "akis": 3.0, "sonum": 1.0, "kivir": 0.1})
		kok.add_child(yl)
	var olc := [tr, hgt]
	var bitti := [-1.0]
	O.surec(kok, 1.6, func(x: float):
		var h: Node3D = izle[0] if is_instance_valid(izle[0]) else null
		var var_mi: bool = is_instance_valid(h) and not (h.has_method("is_dead") and h.is_dead())
		if var_mi:
			kok.global_position = h.global_position
			var r2: float = float(h.get("radius") if h.get("radius") != null else olc[0])
			var h2: float = float(h.get("height") if h.get("height") != null else olc[1])
			olc[0] = lerpf(olc[0], r2, 0.25)
			olc[1] = lerpf(olc[1], h2, 0.25)
		elif bitti[0] < 0.0:
			bitti[0] = x
		var R := maxf(0.62, float(olc[0]) * 1.15)
		kok.global_basis = Basis.looking_at(-fw, Vector3.UP)
		ag.scale = Vector3(R, float(olc[1]) * 1.02, R)
		var yay := 1.0 - pow(1.0 - clampf(x / 0.28, 0.0, 1.0), 2.0)
		var cek := clampf((x - 0.95) / 0.55, 0.0, 1.0)
		if bitti[0] >= 0.0:
			cek = maxf(cek, clampf((x - bitti[0]) / 0.15, 0.0, 1.0))
		ag.set_instance_shader_parameter("sonum", maxf(1.0 - yay, cek))   # R = temastan uzaklık: yayılırken içten dışa, çekilirken dıştan içe
		ag.set_instance_shader_parameter("ton_kay", 0.35 * (1.0 - clampf(x / 0.4, 0.0, 1.0)))
		if yl:
			yl.scale = Vector3(R * 1.05, float(olc[1]) * 0.85 * maxf(0.05, yay), R * 1.05)
			yl.rotation.y += 0.02
			yl.set_instance_shader_parameter("sonum", maxf(1.0 - yay, clampf((x - 0.7) / 0.6, 0.0, 1.0) if bitti[0] < 0.0 else 1.0))
			yl.set_instance_shader_parameter("isi", 1.0 - 0.5 * cek))
	var kk := O.kor(40 if uzak < 15.0 else (14 if uzak < 40.0 else 4), 0.3 * b, -fw + Vector3.UP * 0.4, 80.0, 6.0, 16.0, true, true)
	(kk.process_material as ParticleProcessMaterial).gravity = Vector3(0, -6.0, 0)
	O.sahne().add_child(kk)
	kk.global_position = chest - fw * tr
	kk.get_tree().create_timer(1.2).timeout.connect(kk.queue_free)


## Kaynak: temas anında ekran kızıla boğulur (kısa)
static func _kizil_ekran(c: Node, a: float, dur: float) -> void:
	var cl := CanvasLayer.new()
	cl.layer = 5
	var cr := ColorRect.new()
	cr.color = Color(0.8, 0.04, 0.04, a)
	cr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cr.set_anchors_preset(Control.PRESET_FULL_RECT)
	cl.add_child(cr)
	c.get_tree().current_scene.add_child(cl)
	var tw := cr.create_tween()
	tw.tween_property(cr, "color:a", 0.0, dur).set_delay(0.12)
	tw.tween_callback(cl.queue_free)
