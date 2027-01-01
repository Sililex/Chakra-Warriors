extends RefCounted
## Fūton: Rasenshuriken v2 (Fūton rehberi kart 003, palet R): sıkı sarmal çekirdek çevresinde dönen dört sivri kanat.
## Oynanış eskisiyle birebir (futon_fx_e.form_fuuton_rasenshuriken + fuuton_rasenshuriken + _classic_burst):
##  hazırlık: sağ elin 0.55 m üstünde tutulan disk (atış kesilirse hazırlık + 0.6 sn'de silinir); atış elde tutulanın son dünya konumundan
##  (yoksa elin 0.5 m üstü), hız 26, yarıçap 1.6, ömür 3, güdüm (dönüş 2); çarpma hasarı ortak taban hasarının %20'si (savurma 4, ağır, donma 0.05);
##  çarpınca küre yarıçapı 6 × destan ölçeği, 0.15 sn sonra 0.12 sn arayla 9 kesik (her biri taban × 1.6 / 72 × 8, savurma 0.5, hafif);
##  rüzgâr yanan zemini büyütür (küre × 1.8 × ölçek), yarık zemin (küre × 1.3 × ölçek × 0.6, 5 sn), sarsıntı 1.0.
## Görsel: plan/blender/futon/v2/fuuton_rasenshuriken.py → data/fx_fuuton_rasenshuriken.bin (açıklık 2.8 m, ikinci ölçek çarpanı yok).
## Hazırlık: önce çekirdek, içe sarmallanan çizgiler, sonra kanat kökleri dışa uzar; üç eğik düzlemde lifler akar. Uçuşta disk 0.5 rad eğik
## döner (60 kare/sn'de kare başı ~13°: dört kanatta geriye dönüyor görünmez), iz ayrı kökte. Temasta açık küre, yüzeyde kesikler, dipte toz halkası.

const ID := "fuuton_rasenshuriken"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f0110_yardim.gd")
const FL := preload("res://scripts/combat/fx/lib/futon_lib.gd")
const CEK := ["E0FCFF", "B6F0FB", "65CCED", "3E9BD0", "236AA3", "173F6A"]
const DON := 13.5   # rad/sn


## Disk (yerel Y ekseni etrafında döner): çekirdek + lifler + kanatlar + çevre
static func _disk(v: Dictionary, uzak: float) -> Node3D:
	var d := Node3D.new()
	var R := O.akim("R")
	var ck := O.mi(v, "cekirdek", O.kutle(CEK, 1.25), {"dalga": 0.015, "salinim": 0.0, "akis": 3.0})
	ck.name = "ck"
	d.add_child(ck)
	var lf := O.mi(v, "lif", R, {"bosluk": 0.3, "akis": 10.0})
	lf.name = "lif"
	d.add_child(lf)
	var kn := O.mi(v, "kanat", R, {"bosluk": 0.08, "akis": 5.0})
	kn.name = "kanat"
	d.add_child(kn)
	if uzak < 45.0:
		var cv := O.mi(v, "cevre", R, {"bosluk": 0.4, "akis": 8.0})
		cv.name = "cevre"
		d.add_child(cv)
	return d


static func form(pj, c: Node3D, dur: float) -> void:
	var md = c.get("model")
	if md == null or md.skel == null or md.skel.find_bone("RightHand") < 0:
		return
	var v := O.yukle(ID)
	var ba = BoneAttachment3D.new()
	ba.bone_name = "RightHand"
	md.skel.add_child(ba)
	var holder = Node3D.new()
	ba.add_child(holder)
	holder.top_level = true   # kemik dönüşünü almasın: disk dünyada yatay kalır
	c.set_meta("rs_form", holder)
	Sfx.play("rasengan", c.global_position, 0.8)
	holder.global_position = ba.global_position + Vector3.UP * 0.55
	if v.is_empty():
		pj.free_after(dur + 0.6, ba)
		return
	var disk := _disk(v, O.kamera_uzak(holder.global_position))
	holder.add_child(disk)
	var cek := O.mi(v, "cek", O.akim("R"), {"bosluk": 0.35, "akis": -7.0, "yuru": 0.0})
	holder.add_child(cek)
	var ck: Node3D = disk.get_node("ck")
	var lf: MeshInstance3D = disk.get_node("lif")
	var kn: MeshInstance3D = disk.get_node("kanat")
	var cv: MeshInstance3D = disk.get_node_or_null("cevre")
	for p in [lf, kn, cv]:
		if p:
			p.set_instance_shader_parameter("yuru", 0.0)
	var hc := Y.zayif(c)
	var hb := Y.zayif(ba)
	var st := {"ses": 0}
	# süreç holder'a bağlı: holder (ve çocukları) silinince durur; ba ve atan zayıf başvuruyla
	O.surec(holder, dur + 0.6, func(x: float):
		var b = Y.al(hb)
		if b == null or not b.is_inside_tree():
			return
		holder.global_position = b.global_position + Vector3.UP * 0.55
		var cc = Y.al(hc)
		var fdv: Vector3 = cc.face_dir() if cc != null and cc.has_method("face_dir") else Vector3.FORWARD
		holder.global_basis = Basis(fdv.cross(Vector3.UP).normalized(), 0.6)   # disk arkaya (kameraya) eğik: kanatlar görünür
		var u := clampf(x / maxf(dur, 0.05), 0.0, 1.0)
		# ilk %30: yalnız çekirdek; %30-80 çizgiler içe sarmallanır, lifler akar; son kısım: kanat kökleri dışa uzar
		ck.scale = Vector3.ONE * clampf(u / 0.3, 0.15, 1.0)
		cek.set_instance_shader_parameter("yuru", clampf((u - 0.25) / 0.3, 0.0, 1.0) * 2.0)
		cek.set_instance_shader_parameter("sonum", clampf((u - 0.75) / 0.2, 0.0, 1.0))
		cek.rotation.y = x * 4.0
		lf.set_instance_shader_parameter("yuru", clampf((u - 0.3) / 0.25, 0.0, 1.0) * 2.0)
		kn.set_instance_shader_parameter("yuru", clampf((u - 0.5) / 0.45, 0.0, 1.0) * 1.02)
		if cv:
			cv.set_instance_shader_parameter("yuru", clampf((u - 0.85) / 0.15, 0.0, 1.0) * 2.0)
		disk.rotation.y = x * DON * (0.5 + 0.5 * u)
		var fi := int(x * 60.0)
		if x > 0.25 and fi % 20 == 0 and fi != st["ses"]:
			st["ses"] = fi
			Sfx.play("wind", holder.global_position, 1.8, 0.35)   # ince çınlama
		if x > dur + 0.55 and not b.is_queued_for_deletion():
			b.queue_free())   # atış kesildiyse kendini temizler


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var j = Jutsu
	var start = j._hand(c) + Vector3.UP * 0.5
	if c.has_meta("rs_form"):
		var held = c.get_meta("rs_form")
		c.remove_meta("rs_form")
		if is_instance_valid(held):
			start = held.global_position
			var hb = held.get_parent()
			if is_instance_valid(hb):
				hb.queue_free()   # elde tutulan disk mermiyle aynı karede kalkar: ikinci çekirdek yok
	var pr = Projectile.new()
	pr.shooter = c
	pr.vel = j._aim(c, t) * 26.0
	pr.radius = 1.6
	pr.life = 3.0
	pr.homing = t
	pr.homing_turn = 2.0
	var total = JutsuEngine.base_dmg(c, Data.jutsu.get("fuuton_rasenshuriken", {})) * j._elem_bonus(c, "fuuton")
	pr.info = {"dmg": total * 0.2, "element": "fuuton", "knock": 4.0, "kind": "heavy", "hitstop": 0.05}
	var mb = total * 1.6 / 72.0
	var v := O.yukle(ID)
	if not v.is_empty():
		var eg := Node3D.new()
		eg.rotation.x = 0.5   # uçuşta disk hafif eğik (yandan bakınca kanatlar görünür)
		var disk := _disk(v, O.kamera_uzak(start))
		disk.scale = Vector3.ONE * float(pr.epic)
		eg.add_child(disk)
		pr.add_child(eg)
		O.surec(disk, 8.0, func(x: float):
			disk.rotation.y = x * DON)
	Sfx.play("rasengan", c.global_position, 1.4)
	var hc := Y.zayif(c)
	var hp := {"ep": float(pr.epic)}
	pr.on_hit = func(pos: Vector3, _tg: Node3D) -> void:
		_classic_burst(hc, pos, mb, float(hp["ep"]), v)
	j.get_tree().current_scene.add_child(pr)
	pr.global_position = start
	if not v.is_empty() and O.kamera_uzak(start) < 70.0:
		var iz := Node3D.new()
		var izm := O.mi(v, "iz", O.akim("R"), {"bosluk": 0.45, "akis": 8.0, "yuru": 0.0})
		iz.add_child(izm)
		Y.iz_takip(pr, iz, 0.1, 0.2, [izm])


static func _classic_burst(hc: Dictionary, pos: Vector3, m: float, ep: float, v: Dictionary) -> void:
	var rad = 6.0 * ep
	if not v.is_empty():
		_kure(v, pos, rad)
	var g := FL.floor_at(pos)
	var gw := g + Vector3.UP * 0.5
	# eski _ground: rüzgâr yanan zemini büyütür; yarık zemin üstünden geçeni yavaşlatır
	GroundFX.wind(gw, rad * 1.8 * ep)
	if rad * 1.3 * ep >= 1.5:
		GroundFX.add(FL.floor_at(gw), "cracked", rad * 1.3 * ep * 0.6, 5.0)
	Sfx.play("wind", pos, 0.6)
	Sfx.play("rasengan", pos, 0.7)
	if Game.world:
		Game.world.env.add_shake(1.0)
	# eski _cut_ticks birebir: 0.15 sn sonra 9 × 0.12 sn
	var tk = Node3D.new()
	O.sahne().add_child(tk)
	tk.global_position = pos
	var ht = tk.create_tween()
	ht.tween_interval(0.15)
	for i in 9:
		ht.tween_callback(func():
			var cc = Y.al(hc)
			if cc != null:
				Combat.hit_sphere(cc, pos, rad, {"dmg": 8.0 * m, "element": "fuuton", "knock": 0.5, "kind": "light", "hitstop": 0.02}))
		ht.tween_interval(0.12)
	ht.tween_interval(0.5)
	ht.tween_callback(tk.queue_free)
	if pos.y - g.y < rad * 1.1:
		Y.zemin(Vector3(pos.x, g.y, pos.z), rad * 0.9, Vector3.ZERO, 14, 1.4, true)
		O.YI.ekle(g, rad * 0.8, O.YI.YARIK, 6.0)


## Açık küre: 0.15 sn'de açılır, 1.25 sn kesikler dolaşır, sonra küçülerek söner; ortada çekirdek söner; dipte toz halkası
static func _kure(v: Dictionary, pos: Vector3, rad: float) -> void:
	var R := O.akim("R")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = pos
	var kr := O.mi(v, "kure", R, {"bosluk": 0.3, "akis": 6.0, "yuru": 0.0})
	var ks := O.mi(v, "kesik", R, {"bosluk": 0.1, "akis": 9.0, "yuru": 0.0})
	var ck := O.mi(v, "cekirdek", O.kutle(CEK, 1.3), {"dalga": 0.02})
	kok.add_child(kr)
	kok.add_child(ks)
	kok.add_child(ck)
	kr.rotation.x = 0.3
	var g := FL.floor_at(pos)
	var th: MeshInstance3D = null
	if pos.y - g.y < rad * 1.1 and O.kamera_uzak(pos) < 80.0:
		th = O.mi(v, "toz_halka", R, {"bosluk": 0.2, "akis": 4.0, "yuru": 0.0})
		kok.add_child(th)
		th.global_position = Vector3(pos.x, g.y + 0.05, pos.z)
	O.surec(kok, 1.75, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.15, 0.0, 1.0), 3.0)
		var son := clampf((x - 1.25) / 0.4, 0.0, 1.0)
		kr.scale = Vector3.ONE * rad * maxf(0.05, u) * (1.0 - 0.4 * son)
		kr.rotation.y = x * 2.2
		kr.set_instance_shader_parameter("yuru", minf(2.0, x / 0.08 * 2.0))
		kr.set_instance_shader_parameter("sonum", son)
		ks.scale = Vector3.ONE * rad * maxf(0.05, u)
		ks.rotation = Vector3(0.2, x * 5.0, -x * 7.0)
		ks.set_instance_shader_parameter("yuru", clampf((x - 0.05) / 0.05, 0.0, 1.0) * 2.0)
		ks.set_instance_shader_parameter("sonum", clampf((x - 1.0) / 0.3, 0.0, 1.0))
		ck.scale = Vector3.ONE * maxf(0.01, 1.2 * (1.0 - clampf(x / 0.8, 0.0, 1.0)))
		ck.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.3, 0.0, 1.0))
		if th:
			th.scale = Vector3.ONE * rad * (0.4 + 1.2 * clampf(x / 0.4, 0.0, 1.0))
			th.set_instance_shader_parameter("yuru", clampf((x - 0.08) / 0.1, 0.0, 1.0) * 2.0)
			th.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.5, 0.0, 1.0)))
