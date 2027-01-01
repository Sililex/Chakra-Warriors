extends RefCounted
## Rasengan: Shunki v2 (Fūton rehberi 063, palet R): eldeki sarmalla eşzamanlı ani yaklaşma.
## Oynanış eskisiyle birebir (FutonFXD.rasengan_shunki): meşguliyet 0.7, menzil 14; 0.25 sn'de atan hedefin 1.2 m önüne
## (hedef yoksa 10 m ileri, yere oturtulmuş) ışınlanır; varış noktasında 2.2 m vuruş (çarpan 2.0, savurma 20, kaldırma 4, ağır);
## sarsıntı 0.6 + isabette ağır vuruş sarsıntısı.
## Görsel: plan/blender/futon/v2/rasengan_shunki.py → data/fx_rasengan_shunki.bin. Avuçta küçük yoğun Rasengan (üç eğik düzlemde
## kırık akış lifleri); geçişte kalkış noktasında çöken basınç halkası + eski ve yeni konumu bağlayan kesik hız izi (ara noktalarda
## temas yok); varışta küre hâlâ elde, iz hemen kapanır; hedefte sarmal kollar YALNIZ gerçek temas olunca açılır.

const ID := "rasengan_shunki"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const CEKIRDEK := ["E0FCFF", "B8F0FF", "65CCED", "3FA6DA", "236AA3", "1B4F80"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 14.0)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		if not v.is_empty():
			_avuc(v, ba, 0.24, 0.7)
		pj.free_after(0.7, ba)
	var h := {"c": c, "tt": tt}   # geç çalışan işlev silinmiş düğümü doğrudan yakalamasın (tutucu + geçerlilik)
	pj.after(0.25, func():
		var cc = h["c"]
		var hd = h["tt"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		var a: Vector3 = cc.global_position
		var b: Vector3 = (hd.global_position - (hd.global_position - a).normalized() * 1.2) if is_instance_valid(hd) else a + cc.face_dir() * 10.0
		b = pj.gp(b)
		if not v.is_empty():
			_gecis(v, a, b)
		cc.global_position = b
		var at: Vector3 = b + Vector3.UP * 1.1 + cc.face_dir() * 0.8
		pj.shake(0.6)
		var info: Dictionary = pj.inf(cc, ID, 2.0, {"knock": 20.0, "launch": 4.0, "kind": "heavy", "element": "fuuton"})
		var hs: Array = pj.hit(cc, at, 2.2, info)
		if not hs.is_empty():
			var s := clampf(0.8 + float(info.get("knock", 4.0)) * 0.04 + absf(float(info.get("launch", 0.0))) * 0.03, 0.8, 1.8)
			pj.shake(0.2 + 0.3 * s)   # eski ağır vuruş sarsıntısı
			if not v.is_empty():
				_varis(v, at, cc.face_dir())
		Sfx.play("wind", at, 0.9))
	Sfx.play("rasengan", c.global_position, 1.4)


## Avuçtaki Rasengan: sarmal bantlı çekirdek (bantlar akarak döner) + üç eğik düzlemde dönen kırık lifler + yakına hafif mavi ışık
static func _avuc(v: Dictionary, ba: Node3D, r: float, sure: float) -> void:
	var kok := Node3D.new()
	ba.add_child(kok)
	var ck := O.mi(v, "cekirdek", O.kutle(CEKIRDEK, 1.3), {"akis": 7.0, "dalga": 0.012, "salinim": 0.0})
	var lf := O.mi(v, "lif", O.akim("R"), {"akis": 8.0, "bosluk": 0.2})
	kok.add_child(ck)
	kok.add_child(lf)
	var l := OmniLight3D.new()
	l.light_color = Color("65CCED")
	l.light_energy = 0.0
	l.omni_range = 2.2
	l.shadow_enabled = false
	kok.add_child(l)
	var son := [0.0]
	O.surec(kok, sure, func(x: float):
		var dt := maxf(0.0, x - float(son[0]))
		son[0] = x
		var buyu := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 3.0)
		# 0.25 sn'de (çıkış) kısa parlama: kütle %20 kabarır
		var parla := clampf(1.0 - absf(x - 0.27) / 0.06, 0.0, 1.0)
		kok.scale = Vector3.ONE * r * maxf(0.05, buyu) * (1.0 + 0.2 * parla)
		ck.rotation.y += 16.0 * dt
		lf.rotate_object_local(Vector3(0.3, 1.0, 0.2).normalized(), 21.0 * dt)
		ck.set_instance_shader_parameter("ton_kay", 0.25 * parla)
		var sn := clampf((x - sure + 0.12) / 0.12, 0.0, 1.0)
		ck.set_instance_shader_parameter("sonum", sn)
		lf.set_instance_shader_parameter("sonum", sn)
		l.light_energy = (0.6 + 1.2 * parla) * buyu * (1.0 - sn))


## Geçiş: kalkışta çöken basınç halkası, eski -> yeni konum arası kesik hız izi (0.17 sn'de kapanır); yerde kısa süpürme izi
static func _gecis(v: Dictionary, a: Vector3, b: Vector3) -> void:
	var R := O.akim("R")
	var kl := O.mi(v, "kalkis", R, {"akis": 5.0, "bosluk": 0.2})
	O.sahne().add_child(kl)
	kl.global_position = a + Vector3.UP * 1.1
	O.surec(kl, 0.16, func(x: float):
		var u := x / 0.16
		kl.scale = Vector3.ONE * lerpf(1.5, 0.2, u * u)
		kl.rotation.y = u * 1.2
		kl.set_instance_shader_parameter("sonum", clampf((u - 0.4) / 0.6, 0.0, 1.0)))
	var dv := b - a
	var yatay := Vector3(dv.x, 0.0, dv.z)
	var L := dv.length()
	if L < 0.4 or yatay.length() < 0.2:
		return
	var iz := Node3D.new()
	O.sahne().add_child(iz)
	iz.global_position = a
	iz.look_at(a + yatay, Vector3.UP)
	var m := O.mi(v, "iz", R, {"yuru": 0.0, "akis": 14.0, "bosluk": 0.55})
	iz.add_child(m)
	m.scale = Vector3(1.0, 1.0, L)
	m.rotation.x = atan2(dv.y, yatay.length())   # yokuşta iz eğime uyar
	O.surec(iz, 0.17, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 1.0) * 2.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.05) / 0.12, 0.0, 1.0)))
	for k in 3:
		var p := a.lerp(b, (k + 0.5) / 3.0)
		var g := FutonLib.floor_at(p)
		if p.y - g.y < 1.5:
			O.YI.ekle(g, 1.6, O.YI.RUZGAR, 0.5, yatay.normalized(), 0.8)


## Gerçek temas: hedef önünde dönerek açılan sarmal kollar (bakış eksenine dik), yere yakınsa dışa savrulan toz
static func _varis(v: Dictionary, at: Vector3, fd: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.look_at(at + fd, Vector3.UP if absf(fd.y) < 0.95 else Vector3.RIGHT)
	var m := O.mi(v, "varis", O.akim("R"), {"yuru": 0.0, "akis": 7.0, "bosluk": 0.25, "salinim": 0.04})
	kok.add_child(m)
	O.surec(kok, 0.5, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.18, 0.0, 1.0), 3.0)
		m.scale = Vector3.ONE * (0.35 + 0.75 * u)
		m.rotation.z = -x * 9.0
		m.set_instance_shader_parameter("yuru", clampf(x / 0.1, 0.0, 1.0) * 2.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.28, 0.0, 1.0)))
	var g := FutonLib.floor_at(at)
	if at.y - g.y < 2.5:
		O.YI.ekle(g, 4.5, O.YI.RUZGAR, 0.9, Vector3.ZERO, 1.0)
		if O.kamera_uzak(at) < 40.0:
			var yc := FutonLib.ground_col(g)
			var z := O.zerre(14, 0.8, Vector3.UP, 80.0, 2.0, 5.0, [yc.to_html(false), yc.darkened(0.3).to_html(false)])
			(z.process_material as ParticleProcessMaterial).radial_velocity_min = 4.0
			(z.process_material as ParticleProcessMaterial).radial_velocity_max = 7.0
			O.sahne().add_child(z)
			z.global_position = g + Vector3.UP * 0.2
			z.get_tree().create_timer(1.2).timeout.connect(z.queue_free)
