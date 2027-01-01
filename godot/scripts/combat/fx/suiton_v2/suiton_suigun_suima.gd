extends RefCounted
## Suiton: Suigun Suima no Jutsu v2 (Suiton rehberi kart 097): yüzeyden bağımsız yükselen sudan savaşçılar.
## Oynanış eskisiyle birebir (suiton_g8.suiton_suigun_suima): meşguliyet 0.9; 0.2 + k*0.12 sn'de (k = 0..3) yapanın dört yanında 3 m'de bir
## savaşçı; 5 sn boyunca saniyede 20 kez: 18 m içindeki ilk düşmana en çok 0.35 m yürür, ona döner; 1.6 m'den yakınsa her 10 adımda
## 0.4 hasar (savurma 6, ağır). Savaşçılar gerçek dövüşçü değil (eski kodda da değildi), yalnız bu döngü.
## Görsel: plan/blender/suiton/v2/suiton_suigun_suima.py → data/fx_suiton_suigun_suima.bin. Birikintiden baş ve omuz yükselir, kollar sudan
## çekilir; her savaşçı kendi hedefine döner (görsel 60 kare/sn yumuşak izler), vuruşta kol savrulur; sonunda gövde tepeden bacaklara dökülür.
## Her savaşçının kendi düğümü ve süreci var: biri dağılınca ötekiler etkilenmez.

const ID := "suiton_suigun_suima"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.9)
	var D := O.su("D")
	var H := {"c": c}   # sonra çalışan kapanışlar yapanı doğrudan tutmaz (silinmiş yakalama)
	for k in 4:
		pj.after(0.2 + k * 0.12, func():
			if not is_instance_valid(H["c"]) or not pj.live(H["c"]):
				return
			var cc = H["c"]
			var a := TAU * k / 4.0
			var p: Vector3 = pj.gp(cc.global_position + Vector3(cos(a), 0, sin(a)) * 3.0)
			var head := Node3D.new()
			pj.scene_add(head, p)
			var vis := _gorsel(v, D)
			O.sahne().add_child(vis)
			vis.global_position = p
			_islak(v, p, 1.3, 3.0)
			Sfx.play("step_water", p, 0.9, 0.6)
			_savasci(pj, H, v, D, head, vis))
	Sfx.play("water", c.global_position, 0.8)


## Görsel kök: taban (dönen birikinti) + g (gövde, iki kol). g tabandan yükselir.
static func _gorsel(v: Dictionary, D: Material) -> Node3D:
	var vis := Node3D.new()
	var tb := O.mi(v, "taban", D, {"akis": 0.8, "dalga": 0.02, "kopuk": 1.0})
	tb.name = "taban"
	tb.scale = Vector3(0.2, 1, 0.2)
	vis.add_child(tb)
	var g := Node3D.new()
	g.name = "g"
	vis.add_child(g)
	var gv := O.mi(v, "govde", D, {"akis": -1.2, "dalga": 0.03, "salinim": 0.04, "kopuk": 1.0})
	gv.name = "govde"
	g.add_child(gv)
	for s in [1, -1]:
		var om := Node3D.new()
		om.name = "kol_%s" % ("sag" if s > 0 else "sol")
		om.position = Vector3(0.48 * s, 1.5, 0)
		g.add_child(om)
		om.add_child(O.mi(v, "kol", D, {"akis": -1.5, "dalga": 0.02}))
	g.scale = Vector3(1, 0.05, 1)
	return vis


## Oynanış döngüsü (eskisiyle aynı, 20 Hz) + görselin her kare yumuşak izlemesi
static func _savasci(pj, H: Dictionary, v: Dictionary, D: Material, hd: Node3D, vis: Node3D) -> void:
	var S := {"yas": 0.0, "vur": -1.0, "bit": -1.0, "h": hd}
	# görsel süreç (60+ kare/sn): yükseliş, salınım, vuruş, çöküş
	O.surec(vis, 6.4, func(x: float):
		var dt := 1.0 / 60.0
		if vis.is_inside_tree():
			dt = vis.get_process_delta_time()
		S["yas"] = x
		var h = S["h"]
		var g: Node3D = vis.get_node("g")
		var tb: MeshInstance3D = vis.get_node("taban")
		var gv: MeshInstance3D = g.get_node("govde")
		if h != null and is_instance_valid(h):
			var hn: Node3D = h
			vis.global_position = vis.global_position.lerp(hn.global_position, 1.0 - exp(-dt * 14.0))
			vis.global_basis = Basis(Quaternion(vis.global_basis.orthonormalized()).slerp(Quaternion(hn.global_basis.orthonormalized()), 1.0 - exp(-dt * 10.0)))
		# yükseliş 0-0.33 sn: birikinti açılır, omuz ve baş sudan çıkar
		var r := 1.0 - pow(1.0 - clampf(x / 0.33, 0.0, 1.0), 2.0)
		var b: float = S["bit"]
		var dok := 0.0 if b < 0.0 else clampf((x - b) / 0.6, 0.0, 1.0)
		tb.scale = Vector3(0.2 + 0.9 * r + 0.8 * dok, 1.0, 0.2 + 0.9 * r + 0.8 * dok)
		tb.rotation.y = -x * 1.6
		tb.set_instance_shader_parameter("sonum", clampf((dok - 0.5) / 0.5, 0.0, 1.0))
		var nefes := 0.02 * sin(x * 5.0)
		g.scale = Vector3(1.0 + nefes, maxf(0.05, r * (1.0 - 0.7 * dok)), 1.0 + nefes)
		g.rotation.x = 0.06 * sin(x * 3.1)
		gv.set_instance_shader_parameter("sonum", dok)
		# kollar: sudan çekilir (0.15-0.4), boşta sallanır; vuruşta sağ kol yukarı kalkıp öne iner
		var kc := clampf((x - 0.15) / 0.25, 0.0, 1.0)
		var vu: float = S["vur"]
		var w := -1.0 if vu < 0.0 else (x - vu) / 0.38
		for kn in ["kol_sag", "kol_sol"]:
			var om: Node3D = g.get_node(kn)
			var km: MeshInstance3D = om.get_child(0)
			om.scale = Vector3.ONE * maxf(0.05, kc)
			var rx := 0.15 * sin(x * 4.0 + (0.0 if kn == "kol_sag" else 1.7))
			if kn == "kol_sag" and w >= 0.0 and w <= 1.0:
				rx = -2.4 * sin(w * PI * 0.5) if w < 0.45 else lerpf(-2.4, 0.4, (w - 0.45) / 0.55)
			om.rotation.x = -rx
			km.set_instance_shader_parameter("sonum", dok))
	pj.every(5.0, 1.0 / 20.0, func(i, _kk):
		if not is_instance_valid(S["h"]) or not is_instance_valid(H["c"]):
			return
		var head = S["h"]
		var cc = H["c"]
		var e = null
		for f in pj.enemies_near(cc, head.global_position, 18.0):
			if pj.live(f):
				e = f
				break
		var base: Vector3 = pj.gp(head.global_position)
		if e:
			var ve: Vector3 = (e as Node3D).global_position - base
			ve.y = 0
			base += ve.normalized() * minf(ve.length(), 0.35)
			if ve.length() > 0.1:
				head.look_at(head.global_position + ve, Vector3.UP)
			if ve.length() < 1.6 and i % 10 == 0:
				pj.hit(cc, (e as Node3D).global_position + Vector3.UP, e.radius + 0.4, pj.inf(cc, ID, 0.4, {"knock": 6.0, "kind": "heavy", "element": "suiton"}))
				S["vur"] = S["yas"]
				var ep: Vector3 = (e as Node3D).global_position
				pj.after(0.22, func(): _sicra(ep + Vector3.UP * 0.9))
				Sfx.play("water", ep, 1.2, 0.7)
		head.global_position = base
		if i % 12 == 0:
			O.YI.ekle(base, 0.8, O.YI.SU, 2.0), func():
		S["bit"] = S["yas"]
		if is_instance_valid(S["h"]):
			var head = S["h"]
			var g: Vector3 = pj.gp(head.global_position)
			_islak(v, g, 1.6, 3.0)
			_sicra(g + Vector3.UP * 1.5)
			Sfx.play("water", g, 0.8, 0.8)
			head.queue_free())


static func _sicra(p: Vector3) -> void:
	if O.kamera_uzak(p) > 45.0:
		return
	var dm := O.damla(12, 0.4, Vector3.UP, 75.0, 2.0, 4.5, ["ADF4EF", "258BAA"])
	O.sahne().add_child(dm)
	dm.global_position = p
	dm.get_tree().create_timer(1.2).timeout.connect(dm.queue_free)


static func _islak(v: Dictionary, p: Vector3, r: float, sn: float) -> void:
	O.YI.ekle(p, r, O.YI.SU, sn)
	if WaterWaves.ground_on_water(p, r, "water"):
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v.get("t", {}) as Dictionary).get("islak")
	dc.size = Vector3(r * 2.0, 3.0, r * 2.0)
	dc.upper_fade = 0.5
	dc.lower_fade = 0.5
	O.sahne().add_child(dc)
	dc.global_position = p + Vector3(0, 0.4, 0)
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(sn * 0.55)
	tw.tween_property(dc, "modulate:a", 0.0, sn * 0.45)
	tw.tween_callback(dc.queue_free)
