extends Node
## Bütün köyler + köy dışı noktalar: her durakta 4 yöne bakarak FPS, ekran kartı / işlemci payı, çizim sayıları.
## TUR=konoha,suna,... yalnız o duraklar; TUR_AYIR=1 her durakta parça kapatarak pahalı olanı bulur.
var main: Node
var vrid: RID


## BEL=1: saniyede bir bellek dökümü (açılıştaki sıçramanın yeri)
var _bel_t := 0
func _process(_dt: float) -> void:
	if OS.get_environment("BEL") == "" or Time.get_ticks_msec() - _bel_t < 1000:
		return
	_bel_t = Time.get_ticks_msec()
	var m := OS.get_memory_info()
	printerr("BEL sn=%.0f bos=%.1f statik=%.2f vram=%.2f doku=%.2f tampon=%.2f dugum=%d nesne=%d kaynak=%d sahipsiz=%d" % [_bel_t / 1000.0, float(m["available"]) / 1073741824.0,
		OS.get_static_memory_usage() / 1073741824.0, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1073741824.0, Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1073741824.0,
		Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / 1073741824.0, int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)), int(Performance.get_monitor(Performance.OBJECT_COUNT)),
		int(Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT)), int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))])


func _bekle(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _olc(sn: float) -> Dictionary:
	if DisplayServer.window_get_vsync_mode() != DisplayServer.VSYNC_DISABLED:   # oyun ayarı geri açıyor
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		print("TUR dikey eşitleme yeniden kapatıldı")
		await _bekle(0.2)
	Engine.max_fps = 0
	var t0 := Time.get_ticks_usec()
	var son := t0
	var n := 0
	var kotu := 0
	var gpu := 0.0
	var cpu := 0.0
	var sur := 0.0
	var fiz := 0.0
	while Time.get_ticks_usec() - t0 < int(sn * 1000000.0):
		await get_tree().process_frame
		var s := Time.get_ticks_usec()
		kotu = maxi(kotu, s - son)
		son = s
		n += 1
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(vrid)
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(vrid)
		sur += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
		fiz += Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
	var k := maxf(1.0, n)
	return {"fps": n / ((son - t0) / 1000000.0), "kotu": kotu / 1000.0, "gpu": gpu / k, "cpu": cpu / k, "surec": sur / k, "fizik": fiz / k,
		"nesne": int(Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)), "cagri": int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
		"ucgen": int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))}


func _satir(ad: String, r: Dictionary) -> void:
	print("TUR %s fps=%.0f kart=%.1f cizim_islemci=%.1f surec=%.1f fizik=%.1f en_uzun=%.0f nesne=%d cagri=%d ucgen=%.1fM dugum=%d vram=%.0f" % [ad, r["fps"], r["gpu"], r["cpu"], r["surec"], r["fizik"],
		r["kotu"], r["nesne"], r["cagri"], r["ucgen"] / 1000000.0, int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0])


## sahnedeki animasyon oynatıcıları: kaçı oynuyor, nerede duruyor
func _animler(ad: String) -> void:
	var yer := {}
	var oynar := 0
	var tum := get_tree().root.find_children("*", "AnimationPlayer", true, false)
	for a in tum:
		var ap := a as AnimationPlayer
		if ap.is_playing() and ap.active:
			oynar += 1
		var y := String(ap.get_path()).trim_prefix(String(main.get_path())).split("/", false)
		var k := "/".join(y.slice(0, 4)) + (" oynuyor" if ap.is_playing() else " duruyor")
		yer[k] = int(yer.get(k, 0)) + 1
	var s := yer.keys()
	s.sort_custom(func(p, q): return yer[p] > yer[q])
	print("TUR %s animasyon toplam=%d oynayan=%d: %s" % [ad, tum.size(), oynar, ", ".join(s.slice(0, 6).map(func(k): return "%s=%d" % [k, yer[k]]))])


## arayüzde çizilen parçalar: hangi üst öğenin altında kaç görünür öğe var
func _arayuz_dok() -> void:
	var t := {}
	for n in get_tree().root.find_children("*", "CanvasItem", true, false):
		if not (n as CanvasItem).is_visible_in_tree():
			continue
		var p := String(n.get_path()).trim_prefix("/root/").split("/", false)
		var k := "/".join(p.slice(0, 5))
		t[k] = int(t.get(k, 0)) + 1
	var ks := t.keys()
	ks.sort_custom(func(a, b): return t[a] > t[b])
	print("DOKUM arayüz: ", ", ".join(ks.slice(0, 30).map(func(x): return "%s=%d" % [x, t[x]])))


## kişilerin dökümü: klan, uzaklık halkası, ekranda sayılan, model kademesi
func _kalabalik() -> void:
	var cp := get_viewport().get_camera_3d().global_position
	var halka := {}
	var klan := {}
	var kad := {}
	var ek := [0, 0]
	var thr := 0
	var UK = load("res://scripts/actors/uzak_kisi.gd")
	for f in get_tree().get_nodes_in_group("fighters"):
		var m = f.get("model")
		if m == null or not is_instance_valid(m):
			continue
		var u: float = cp.distance_to(f.global_position)
		var h := "%d-%d" % [int(u / 20.0) * 20, int(u / 20.0) * 20 + 20] if u < 200.0 else "200+"
		halka[h] = int(halka.get(h, 0)) + 1
		var kk := "%s/%s" % [f.get("clan") if f.get("clan") != null else "-", f.get("role") if f.get("role") != null else "-"]
		klan[kk] = int(klan.get(kk, 0)) + 1
		kad[m._lod] = int(kad.get(m._lod, 0)) + 1
		ek[0 if UK.gorunmuyor(m) else 1] += 1
		thr += 1 if m._thr_live else 0
	print("KALABALIK halka=%s klan=%s kademe=%s ekranda=%d değil=%d ayrıİşP=%d" % [halka, klan, kad, ek[1], ek[0], thr])


## KAPAT=1: grupları tek tek çizimden çıkar, her birinin kare süresine etkisini ölç
func _sinif(g: GeometryInstance3D) -> String:
	var nm := String(g.name)
	var p: Node = g.get_parent()
	for q in 5:
		if p is Skeleton3D:
			return "kisi"
		p = p.get_parent() if p != null else null
	var ust: Node = g
	for q in 6:
		if ust != null and ust.has_meta("kb_nm"):
			return "KB"
		ust = ust.get_parent() if ust != null else null
	if nm.begins_with("ESYA_"):
		return "esya"
	if nm.begins_with("K2") or nm.begins_with("Golge_K2"):
		return nm.left(3)
	if g is MultiMeshInstance3D and (g as MultiMeshInstance3D).multimesh and (g as MultiMeshInstance3D).multimesh.mesh:
		var m: Mesh = (g as MultiMeshInstance3D).multimesh.mesh
		if "uzak_" in m.resource_name or nm.begins_with("KART_"):
			return "agac_kart"
		var mt := m.surface_get_material(0)
		if mt and ("leafcard" in mt.resource_name or "barkcard" in mt.resource_name):
			return "agac_yakin"
		if mt is ShaderMaterial and (mt as ShaderMaterial).shader and "yaprak" in (mt as ShaderMaterial).shader.resource_path:
			return "agac_yakin"
	var u: Node = g
	while u.get_parent() != null and not String(u.get_parent().name) in ["World", "Main", "Sites", "Actors"]:
		u = u.get_parent()
	return "diger:" + String(u.name).rstrip("0123456789_-@").left(16)


func _kapat_dene(ad: String) -> void:
	var t := {}
	for n in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		var g := n as GeometryInstance3D
		if g.is_visible_in_tree() and g.layers != 0:
			var k := _sinif(g)
			if not t.has(k):
				t[k] = []
			t[k].append([g, g.layers])
	var KK = load("res://scripts/actors/kisi_kademe.gd")
	print("KADEME bekleyen=%d özet=%s" % [KK.bekleyen(), KK.ozet])
	var t9 := Time.get_ticks_msec()
	while KK.bekleyen() > 0 and Time.get_ticks_msec() - t9 < 40000:
		await _bekle(0.2)
	print("KADEME bitti bekleme=%d ms özet=%s" % [Time.get_ticks_msec() - t9, KK.ozet])
	_satir(ad + "/TABAN", await _olc(2.0))
	var ks := t.keys()
	ks.sort_custom(func(a, b): return t[a].size() > t[b].size())
	for k in ks.slice(0, int(OS.get_environment("KAPAT"))):
		for x in t[k]:
			if is_instance_valid(x[0]):
				x[0].layers = 0
		await _bekle(0.4)
		_satir(ad + "/YOK_%s(%d)" % [k, t[k].size()], await _olc(1.5))
		for x in t[k]:
			if is_instance_valid(x[0]):
				x[0].layers = x[1]
	Hud.visible = false
	await _bekle(0.3)
	_satir(ad + "/YOK_arayuz", await _olc(1.5))
	Hud.visible = true
	_satir(ad + "/TABAN2", await _olc(2.0))
	get_tree().paused = true
	process_mode = Node.PROCESS_MODE_ALWAYS
	_satir(ad + "/DONMUS", await _olc(2.0))
	get_tree().paused = false


## KISI_AG=1: kişilerin ağları (üçgen, köşe, kademe), arayüz öğelerinin çizim payı, süs animasyonlarının adları
func _kisi_ag() -> void:
	var cp := get_viewport().get_camera_3d().global_position
	var top := {}
	var ornek := 0
	for n in get_tree().root.find_children("*", "Skeleton3D", true, false):
		var sk := n as Skeleton3D
		if not sk.is_visible_in_tree():
			continue
		var l := []
		for m in sk.get_parent().find_children("*", "MeshInstance3D", true, false):
			var mi := m as MeshInstance3D
			if mi.mesh == null or not mi.is_visible_in_tree():
				continue
			var uc := 0
			var ko := 0
			var ka := 0
			var son := 0
			for si in mi.mesh.get_surface_count():
				var d: Dictionary = RenderingServer.mesh_get_surface(mi.mesh.get_rid(), si)
				uc += int(d.get("index_count", d["vertex_count"])) / 3
				ko += int(d["vertex_count"])
				var lo: Array = d.get("lods", [])
				ka = maxi(ka, lo.size())
				son += ((lo.back()["index_data"] as PackedByteArray).size() / (2 if int(d["vertex_count"]) <= 65536 else 4) / 3) if not lo.is_empty() else int(d.get("index_count", 0)) / 3
			var ad := String(mi.name).rstrip("0123456789_-@")
			if ad == "":
				ad = "adsiz"
			l.append("%s %dy %d/%d kademe%d son%d gor%.0f-%.0f" % [ad, mi.mesh.get_surface_count(), uc, ko, ka, son, mi.visibility_range_begin, mi.visibility_range_end])
			if not top.has(ad):
				top[ad] = [0, 0, 0, 0, 0]
			top[ad][0] += 1
			top[ad][1] += uc
			top[ad][2] += son
			top[ad][3] += 1 if ka > 0 else 0
			top[ad][4] += mi.mesh.get_surface_count()
		if ornek < 5 and l.size() > 3 and cp.distance_to(sk.global_position) > 30.0:
			ornek += 1
			print("KISI ornek uz=%.0f %s: %s" % [cp.distance_to(sk.global_position), sk.get_path(), " | ".join(l)])
	var ks := top.keys()
	ks.sort_custom(func(a, b): return top[a][1] > top[b][1])
	for k in ks.slice(0, 24):
		print("KISI toplam %s: adet=%d ucgen=%dK en_seyrek=%dK kademeli=%d yuzey=%d" % [k, top[k][0], top[k][1] / 1000, top[k][2] / 1000, top[k][3], top[k][4]])
	var taban: Dictionary = await _olc(0.6)
	for ka2 in Hud.get_children():
		await _hud_dene(ka2, taban, 0)
	var i := 0
	var adlar := {}
	for a in get_tree().root.find_children("*", "AnimationPlayer", true, false):
		var ap := a as AnimationPlayer
		var ls := ap.get_animation_list()
		var kk := "%s" % [ls.slice(0, 2)] if ls.size() < 4 else "cok"
		adlar[kk] = int(adlar.get(kk, 0)) + 1
	var ak := adlar.keys()
	ak.sort_custom(func(a, b): return adlar[a] > adlar[b])
	print("ANIM adlari: ", ", ".join(ak.slice(0, 25).map(func(x): return "%s=%d" % [x, adlar[x]])))


## KISI_KADEME=1: 8-60 m'deki kişilerin kademesiz / kademeli görüntüsü, büyütülmüş yan yana
func _kademe_kiyas(ad: String) -> void:
	var vp := get_viewport()
	var cam := vp.get_camera_3d()
	var hedef := []
	for n in get_tree().root.find_children("*", "Skeleton3D", true, false):
		var sk := n as Skeleton3D
		if sk.find_bone("Head") < 0 or not sk.is_visible_in_tree():
			continue
		var p := sk.global_position + Vector3.UP * 0.9
		var u := cam.global_position.distance_to(p)
		if u < 16.0 or u > 60.0 or not cam.is_position_in_frustum(p):
			continue
		hedef.append([u, sk])
	hedef.sort_custom(func(a, b): return a[0] < b[0])
	Hud.visible = false
	Engine.time_scale = 0.0001
	var res := []
	for th in [0.0, 1.0]:
		vp.mesh_lod_threshold = th
		for q in 4:
			await get_tree().process_frame
		res.append(vp.get_texture().get_image())
	Engine.time_scale = 1.0
	vp.mesh_lod_threshold = 1.0
	Hud.visible = true
	print("KADEME özet ", load("res://scripts/actors/kisi_kademe.gd").ozet)
	var out := Image.create(6 * 200, 4 * 300, false, res[0].get_format())
	var sc: float = float(res[0].get_height()) / vp.get_visible_rect().size.y
	var i := 0
	for h in hedef:
		if i >= 12:
			break
		var s: Vector2 = cam.unproject_position((h[1] as Skeleton3D).global_position + Vector3.UP * 0.9) * sc
		var ph: float = (cam.unproject_position((h[1] as Skeleton3D).global_position + Vector3.UP * 2.0) * sc).distance_to(cam.unproject_position((h[1] as Skeleton3D).global_position) * sc)
		var r := Rect2i(int(s.x - ph * 0.4), int(s.y - ph * 0.6), int(ph * 0.8), int(ph * 1.2))
		if not Rect2i(Vector2i.ZERO, res[0].get_size()).encloses(r) or ph < 20.0:
			continue
		for k in 2:
			var c: Image = res[k].get_region(r)
			c.resize(200, 300, Image.INTERPOLATE_NEAREST)
			out.blit_rect(c, Rect2i(0, 0, 200, 300), Vector2i((i % 6) * 200, (i / 6 * 2 + k) * 300))
		print("KADEME kişi %d uz=%.0f boy=%d px" % [i, h[0], int(ph)])
		i += 1
	out.save_png(OS.get_environment("OUT") + "/kademe_%s.png" % ad)


func _hud_dene(n: Node, taban: Dictionary, d: int) -> void:
	if not n is CanvasItem or not (n as CanvasItem).visible:
		return
	(n as CanvasItem).visible = false
	await _bekle(0.12)
	var no := int(Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME))
	var ca := int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	(n as CanvasItem).visible = true
	await _bekle(0.08)
	var no2 := int(Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME))
	var ca2 := int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	if no2 - no > 25 or ca2 - ca > 15:
		var met := ""
		if n is Label:
			met = (n as Label).text.left(30)
		print("ARAYUZ %s%s [%s] nesne=%d cizim=%d %s %s" % ["  ".repeat(d), n.name, n.get_class(), no2 - no, ca2 - ca, (n as Control).get_global_rect() if n is Control else "", met])
		if d < 4:
			for c in n.get_children():
				await _hud_dene(c, taban, d + 1)


## KISI=1: uzaktaki kişilerin sade gölgesi / yüzü ile tam hâli aynı karede yan yana (donmuş oyun)
func _kisi_kiyas(ad: String) -> void:
	get_tree().paused = true
	process_mode = Node.PROCESS_MODE_ALWAYS
	await _bekle(0.3)
	get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/%s_kisi_sade.png" % ad)
	var r1: Dictionary = await _olc(1.5)
	_satir(ad + "/kisi_sade", r1)
	var ms := get_tree().root.find_children("*", "Node3D", true, false).filter(func(n): return n is CharacterModel and not (n._uk as Dictionary).is_empty())
	var eski := []
	var uz := 0
	for m in ms:
		uz += 1 if m._uk["uzak"] else 0
		m.UzakKisi.adim(m, 0.0)
		eski.append(m._uk)
		if is_instance_valid(m.face_mi):
			m.face_mi.visibility_range_end = 0.0
		if is_instance_valid(m._uk.get("yuz")):
			m._uk["yuz"].visible = false
	await _bekle(0.3)
	get_viewport().get_texture().get_image().save_png(OS.get_environment("OUT") + "/%s_kisi_tam.png" % ad)
	_satir(ad + "/kisi_tam", await _olc(1.5))
	print("TUR kisi sayısı ", ms.size(), " sade gölgeli ", uz)
	for m in ms:
		if is_instance_valid(m) and is_instance_valid(m.face_mi):
			m.face_mi.visibility_range_end = 40.0
		if is_instance_valid(m) and is_instance_valid(m._uk.get("yuz")):
			m._uk["yuz"].visible = true
	get_tree().paused = false


## YON=1: bu bakışta çizilenler ve gölgeye girenler, düğüm adının başına göre üçgen / çizim sayısı
func _dokum(ad: String) -> void:
	var cam := get_viewport().get_camera_3d()
	var cp := cam.global_position
	var gm: float = main.world.env.sun.directional_shadow_max_distance
	var pl := cam.get_frustum()
	var t := {}
	for n in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		var g := n as GeometryInstance3D
		if not g.is_visible_in_tree() or g is GPUParticles3D or g is Label3D:
			continue
		var kutu := g.global_transform * g.get_aabb()
		var orta := kutu.get_center()
		var u := cp.distance_to(orta)   # motor da görünme sınırını kutu ortasından ölçer
		if (g.visibility_range_end > 0.0 and u > g.visibility_range_end + g.visibility_range_end_margin) or u < g.visibility_range_begin:
			continue
		var m: Mesh = null
		var k := 1
		if g is MeshInstance3D:
			m = (g as MeshInstance3D).mesh
		elif g is MultiMeshInstance3D and (g as MultiMeshInstance3D).multimesh:
			m = (g as MultiMeshInstance3D).multimesh.mesh
			k = (g as MultiMeshInstance3D).multimesh.instance_count
			if (g as MultiMeshInstance3D).multimesh.visible_instance_count >= 0:
				k = (g as MultiMeshInstance3D).multimesh.visible_instance_count
		if m == null:
			continue
		var uc := 0
		for si in m.get_surface_count():
			var am := m as ArrayMesh
			var il: int = am.surface_get_array_index_len(si) if am != null else 36
			uc += (il if il > 0 else am.surface_get_array_len(si)) / 3
		var ic := g.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		for p in pl:
			if (p as Plane).distance_to(kutu.get_support(-(p as Plane).normal)) > 0.0:
				ic = false
				break
		var yk := clampf(cp.distance_to(cp.clamp(kutu.position, kutu.end)), 0.0, 99999.0)
		var go := g.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and yk < gm
		var nm := String(g.name).rstrip("0123456789_-@").left(26)
		var ust: Node = g
		for q in 6:
			if ust != null and ust.has_meta("kb_nm"):
				nm = "KB:" + String(ust.get_meta("kb_nm"))
				break
			ust = ust.get_parent() if ust != null else null
		if nm.begins_with("@") or nm == "":
			var mt := m.surface_get_material(0)
			nm = "<%s|%s|%s>" % [String(g.get_parent().name).rstrip("0123456789_-@").left(12), m.resource_name.left(24), mt.resource_name.left(20) if mt else "-"]
		if not t.has(nm):
			t[nm] = [0, 0, 0, 0]
		if ic:
			t[nm][0] += uc * k
			t[nm][1] += m.get_surface_count()
		if go:
			t[nm][2] += uc * k
			t[nm][3] += m.get_surface_count()
	for q in ([1, 3] if OS.get_environment("CIZIM") != "" else [0, 2]):   # CIZIM=1: çizim sayısına göre sırala
		var ks := t.keys()
		ks.sort_custom(func(a, b): return t[a][q] > t[b][q])
		print("DOKUM %s %s: %s" % [ad, "görünen üçgen(K)/çizim" if q < 2 else "gölge(%.0f m) üçgen(K)/çizim" % gm,
			", ".join(ks.slice(0, 60 if q % 2 else 16).filter(func(x): return t[x][q] > 0).map(func(x): return "%s=%d/%d" % [x, t[x][q - q % 2] / 1000, t[x][q - q % 2 + 1]]))])


func _durak(ad: String) -> void:
	await _bekle(3.0)
	Hud.close_dialog()
	var top := {}
	if OS.get_environment("YER") != "":   # YER=x,y,z: köyün bu noktasında bekle (kişiler doğsun), sonra ölç
		var yp := OS.get_environment("YER").split(",")
		main.player.respawn(Vector3(float(yp[0]), float(yp[1]), float(yp[2])))
		await _bekle(30.0)
		_kalabalik()
	if OS.get_environment("GPUP") != "":   # --gpu-profile ile: ağır yönde bekle, motor kartın adım adım süresini yazar
		for y in ([90.0, 0.0, 180.0] if OS.get_environment("KISI_KADEME") != "" else [90.0, 0.0]):
			main.player.yaw = y
			await _bekle(1.0)
			print("GPUP basla ", ad, " ", y)
			if OS.get_environment("CIZIM") != "":
				_dokum(ad + "/%d" % int(y))
				_arayuz_dok()
				continue
			if OS.get_environment("BETIK") != "":   # _tmp/instr.py sarılıyken: hangi betik kare başına kaç ms
				var pf := {}
				Engine.set_meta("pf", pf)
				var kf := Engine.get_process_frames()
				var ff := Engine.get_physics_frames()
				await _bekle(8.0)
				Engine.remove_meta("pf")
				kf = Engine.get_process_frames() - kf
				ff = Engine.get_physics_frames() - ff
				var ps := pf.keys()
				ps.sort_custom(func(a, b): return pf[a] > pf[b])
				var tp := 0
				for q in ps:
					tp += int(pf[q])
				print("BETIK %d kare %d fizik, toplam %.2f ms/kare" % [kf, ff, tp / 1000.0 / kf])
				for q in ps.slice(0, 45):
					print("BETIK %-26s %.3f ms/kare" % [q, pf[q] / 1000.0 / kf])
				if y == 90.0:
					break
				continue
			if OS.get_environment("KISI_KADEME") != "":
				await _kademe_kiyas(ad + "_%d" % int(y))
				continue
			if OS.get_environment("KISI_AG") != "":
				if y == 90.0:
					await _kisi_ag()
				continue
			if OS.get_environment("KAPAT") != "":
				await _kapat_dene(ad + "/%d" % int(y))
				continue
			if OS.get_environment("SAMP") != "":   # örnekleyici dışarıdan bağlanır (_tmp/samp/samp.py)
				await _bekle(11.0)
				get_tree().paused = true
				process_mode = Node.PROCESS_MODE_ALWAYS
				await _bekle(0.5)
				print("GPUP dondu ", ad, " ", y)
				await _bekle(11.0)
				get_tree().paused = false
				if y == 90.0:
					break
				continue
			_satir(ad + "/gpup%d" % int(y), await _olc(3.0))
			get_tree().paused = true
			process_mode = Node.PROCESS_MODE_ALWAYS
			_satir(ad + "/gpup%d_donmus" % int(y), await _olc(3.0))
			var vp := get_viewport()
			var eo := vp.scaling_3d_scale
			vp.scaling_3d_scale = 0.35
			_satir(ad + "/gpup%d_donmus_kucuk" % int(y), await _olc(3.0))
			vp.scaling_3d_scale = eo
			Hud.visible = false
			_satir(ad + "/gpup%d_donmus_arayuzsuz" % int(y), await _olc(3.0))
			Hud.visible = true
			get_tree().paused = false
			print("GPUP bitti ", ad, " ", y)
		return
	for k in 4:
		main.player.yaw = k * 90.0
		await _bekle(0.4)
		var r: Dictionary = await _olc(1.0)
		if OS.get_environment("YON") != "":
			_satir(ad + "/yon%d" % (k * 90), r)
			_dokum(ad + "/yon%d" % (k * 90))
			if OS.get_environment("OUT") != "":
				get_viewport().get_texture().get_image().save_jpg(OS.get_environment("OUT") + "/%s_yon%d.jpg" % [ad, k * 90], 0.9)
			if k == 1 and OS.get_environment("KISI") != "":
				await _kisi_kiyas(ad)
		for q in r:
			top[q] = maxf(float(top.get(q, 0.0)), float(r[q])) if q == "kotu" else float(top.get(q, 0.0)) + float(r[q]) / 4.0
	_satir(ad, top)
	printerr("BELLEK %s boş=%.1f GB" % [ad, float(OS.get_memory_info()["free"]) / 1073741824.0])
	if OS.get_environment("KARE") != "":
		await _kare_ici(ad)
		if ad == "konoha":
			await _bekle(35.0)
			await _kare_ici("konoha_sonra")
	if OS.get_environment("GOLGE") != "":
		await _golge_dene(ad)
	if OS.get_environment("OUT") != "":
		get_viewport().get_texture().get_image().save_jpg(OS.get_environment("OUT").path_join(ad + ".jpg"), 0.85)
	if OS.get_environment("TUR_AYIR") != "":
		await _ayir(ad)


## parça parça kapat: hangisi kaç FPS yiyor (sınır kapalı; kart saati düşmesin)
func _tek(ad: String, kapat: Callable, ac: Callable) -> void:
	kapat.call()
	await _bekle(0.25)
	_satir(ad, await _olc(0.8))
	ac.call()


func _ayir(ad: String) -> void:
	var env = main.world.env
	var e: Environment = env.env
	var gun: DirectionalLight3D = env.sun
	var vp := get_viewport()
	_satir(ad + "/taban", await _olc(1.0))
	await _tek(ad + "/golgesiz", func(): gun.shadow_enabled = false, func(): gun.shadow_enabled = true)
	await _tek(ad + "/ssaosuz", func(): e.ssao_enabled = false, func(): e.ssao_enabled = true)
	env.set_process(false)   # ortam betiği sis / parıltıyı her kare geri açar
	var sis := e.volumetric_fog_enabled
	await _tek(ad + "/hacimsissiz(%s)" % sis, func(): e.volumetric_fog_enabled = false, func(): e.volumetric_fog_enabled = sis)
	await _tek(ad + "/parilitisiz", func(): e.glow_enabled = false, func(): e.glow_enabled = true)
	env.set_process(true)
	var ms := vp.msaa_3d
	await _tek(ad + "/msaasiz(%d)" % ms, func(): vp.msaa_3d = Viewport.MSAA_DISABLED, func(): vp.msaa_3d = ms)
	for g in {"cimen": "Grass", "yapilar": "Sites", "bitki": "Vegetation", "parsel": "Parsel", "manzara": "Manzara", "arazi": "Terrain", "ortam": "Ambience"}:
		var n = main.world.get_node_or_null({"cimen": "Grass", "yapilar": "Sites", "bitki": "Vegetation", "parsel": "Parsel", "manzara": "Manzara", "arazi": "Terrain", "ortam": "Ambience"}[g])
		if n is Node3D:
			var pm: int = n.process_mode
			await _tek(ad + "/" + g + "siz", func():
				n.visible = false
				if g == "cimen":
					n.process_mode = Node.PROCESS_MODE_DISABLED, func():
				n.visible = true
				n.process_mode = pm)
	var eski := vp.scaling_3d_scale
	await _tek(ad + "/yari_cozunurluk", func(): vp.scaling_3d_scale = eski * 0.5, func(): vp.scaling_3d_scale = eski)
	await _tek(ad + "/arayuzsuz", func(): Hud.visible = false, func(): Hud.visible = true)
	await _tek(ad + "/kisiler_durmus", func(): main.actors.process_mode = Node.PROCESS_MODE_DISABLED, func(): main.actors.process_mode = Node.PROCESS_MODE_INHERIT)


## BEL=1: ilk karelerde nerede kalındığını ayrı iş parçacığından yazar (ana iş parçacığı donarken de)
var _evre := "hazır"
var _izle := true
func _izleyici() -> void:
	var son := ""
	var ts := Time.get_ticks_msec()
	while _izle:
		var m := OS.get_memory_info()
		if _evre != son or Time.get_ticks_msec() - ts > 1500:
			printerr("EVRE sn=%.1f %s bos=%.1f statik=%.2f" % [Time.get_ticks_msec() / 1000.0, _evre, float(m["available"]) / 1073741824.0, OS.get_static_memory_usage() / 1073741824.0])
			son = _evre
			ts = Time.get_ticks_msec()
		OS.delay_msec(40)


## ILK=1: ilk çizimde hangi grup ne kadar sürüyor / bellek alıyor: her şey gizlenir, sırayla açılır
func _grupla(k: Node, ad: String, derin: int, cik: Dictionary) -> void:
	for n in k.get_children():
		if not (n is Node3D) or not n.visible or n is Light3D or n is Camera3D:
			continue
		var a := ad + "/" + String(n.name).rstrip("0123456789_-").left(22)
		if String(n.name).begins_with("@"):
			a = ad + "/@" + n.get_class()
			if n is MultiMeshInstance3D and n.multimesh != null and n.multimesh.mesh != null and n.multimesh.mesh.get_surface_count() > 0:
				var m: Material = n.material_override if n.material_override else n.multimesh.mesh.surface_get_material(0)
				a += " " + (String(m.shader.resource_path.get_file()) if m is ShaderMaterial and m.shader else m.get_class() if m else "yok")
		if derin > 0 and n.get_child_count() > 0 and not n is GeometryInstance3D:
			_grupla(n, a, derin - 1, cik)
			continue
		if not cik.has(a):
			cik[a] = []
		cik[a].append(n)


func _boru() -> int:
	return int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_MESH) + Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SURFACE) + Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_DRAW) + Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SPECIALIZATION))


func _ilk_cizim() -> void:
	var g := {}
	for n in main.world.get_children():
		if n is Node3D and n.visible and not n is Light3D and not n is Camera3D:
			if String(n.name) == "Sites":
				_grupla(n, "Sites", 2, g)
			else:
				g[String(n.name)] = [n]
	for a in g:
		for n in g[a]:
			n.visible = false
	printerr("ILK gizlendi %d grup boru=%d" % [g.size(), _boru()])
	var sira := g.keys()
	sira.push_front("(boş sahne)")
	var top := 0
	for a in sira:
		var b0 := _boru()
		var v0 := Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)
		var ram := float(OS.get_memory_info()["available"])
		var t0 := Time.get_ticks_msec()
		for n in g.get(a, []):
			n.visible = true
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var ms := Time.get_ticks_msec() - t0
		top += ms
		if ms > 120:
			printerr("ILK %6d ms boru +%d kart +%.0f MB  %s (%d)" % [ms, _boru() - b0, (Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) - v0) / 1048576.0, a, g.get(a, []).size()])
	printerr("ILK bitti toplam %d ms" % top)


## SAYIM=1: çizim yapmadan, sahnedeki farklı gölgelendirici x model biçimi birleşimleri (her biri ekran kartında ayrı program demek)
func _mal_ad(m: Material) -> Array:   # [gölgelendirici kimliği, okunur ad]
	if m == null:
		return ["yok", "malzemesiz"]
	if m is ShaderMaterial:
		var sh: Shader = m.shader
		return ["yok", "gölgelendiricisiz"] if sh == null else [str(sh.get_rid().get_id()), sh.resource_path.get_file() if sh.resource_path != "" else "KOD " + sh.code.md5_text().left(6) + " " + m.resource_name]
	if m is BaseMaterial3D:
		var k := ""
		for p in m.get_property_list():
			var t: int = p["type"]
			if (t == TYPE_BOOL or (t == TYPE_INT and int(p["hint"]) == PROPERTY_HINT_ENUM)) and int(p["usage"]) & PROPERTY_USAGE_STORAGE:
				k += str(int(m.get(p["name"])))
		for t in ["albedo_texture", "normal_texture", "roughness_texture", "metallic_texture", "emission_texture", "ao_texture"]:
			k += "T" if m.get(t) != null else "-"
		return ["S" + k, "Standart " + k.md5_text().left(5)]
	return [m.get_class(), m.get_class()]


func _sayim() -> void:
	var cift := {}
	var golg := {}
	var kod := {}
	var bic := {}
	var mal := {}
	var n := 0
	var sv := 0
	var kay := {}
	for q in get_tree().root.find_children("*", "", true, false):
		if q is SubViewport:
			sv += 1
		var me: Mesh = null
		if q is MeshInstance3D:
			me = q.mesh
		elif q is MultiMeshInstance3D and q.multimesh != null:
			me = q.multimesh.mesh
		if me == null:
			continue
		var mm := "mm" if q is MultiMeshInstance3D else ""
		for i in me.get_surface_count():
			n += 1
			var m: Material = q.material_override
			if m == null and q is MeshInstance3D:
				m = q.get_surface_override_material(i)
			if m == null:
				m = me.surface_get_material(i)
			var ka: Array
			if m != null and mal.has(m):
				ka = mal[m]
			else:
				ka = _mal_ad(m)
				if m != null:
					mal[m] = ka
			var f := int(me.surface_get_format(i)) if me is ArrayMesh else -1
			bic[f] = int(bic.get(f, 0)) + 1
			golg[ka[0]] = ka[1]
			var c := "%s|%d" % [ka[0], f]
			if not cift.has(c):
				cift[c] = [ka[1], f]
				kay[ka[1]] = int(kay.get(ka[1], 0)) + 1
			if m is ShaderMaterial and m.shader != null:
				kod[m.shader.code.md5_text()] = true
	printerr("SAYIM yüzey=%d malzeme=%d gölgelendirici=%d (kodu farklı %d) biçim=%d birleşim=%d altekran=%d boru=%d" % [n, mal.size(), golg.size(), kod.size(), bic.size(), cift.size(), sv, _boru()])
	var s := kay.keys()
	s.sort_custom(func(a, b): return kay[a] > kay[b])
	for a in s.slice(0, 24):
		printerr("SAYIM %4d birleşim  %s" % [kay[a], a])
	var bs := bic.keys()
	bs.sort_custom(func(a, b): return bic[a] > bic[b])
	for f in bs.slice(0, 16):
		printerr("SAYIM biçim %x yüzey %d" % [f, bic[f]])


## KARE=1: bir karenin içi (fizik / kod / çizim / bekleme) + en pahalı betikler (_tmp/instr.py açıkken)
var _k := {"fizik": 0, "uyanan": 0, "kod": 0, "kuyruk": 0, "cizim": 0, "bekleme": 0}   # uyanan: await ile bekleyen kurulumlar; kuyruk: tween / zamanlayıcı / ertelenen
class Uc extends Node:
	var f: Callable
	func _process(_dt: float) -> void:
		f.call()
var _kt := 0
var _ks := "bekleme"
func _gec(yeni: String) -> void:
	var t := Time.get_ticks_usec()
	_k[_ks] += t - _kt
	_kt = t
	_ks = yeni


func _kare_ici(ad: String, sn := 4.0) -> void:
	if _kt == 0:
		_kt = Time.get_ticks_usec()
		get_tree().physics_frame.connect(func(): _gec("fizik"))
		get_tree().process_frame.connect(func(): _gec("uyanan"))
		for uc in [[-100000, "kod"], [100000, "kuyruk"]]:
			var u := Uc.new()
			u.process_mode = Node.PROCESS_MODE_ALWAYS
			u.process_priority = uc[0]
			u.f = _gec.bind(uc[1])
			get_tree().root.add_child(u)
		RenderingServer.frame_pre_draw.connect(func(): _gec("cizim"))
		RenderingServer.frame_post_draw.connect(func(): _gec("bekleme"))
	for q in _k:
		_k[q] = 0
	Engine.set_meta("pf", {})
	Engine.set_meta("pfs", [])
	var t0 := Time.get_ticks_usec()
	var son := t0
	var sure: Array = []
	while Time.get_ticks_usec() - t0 < int(sn * 1000000.0):
		await get_tree().process_frame
		var t := Time.get_ticks_usec()
		sure.append((t - son) / 1000.0)
		son = t
	var n := float(sure.size())
	sure.sort()
	print("KARE %s ort %.1f ms orta %.1f en kötü %%5 %.1f | fizik %.1f uyanan %.1f kod %.1f kuyruk %.1f çizim %.1f bekleme %.1f | sınır %d eşitleme %d" % [ad, (son - t0) / 1000.0 / n, sure[int(n * 0.5)], sure[int(n * 0.95)],
		_k["fizik"] / n / 1000.0, _k["uyanan"] / n / 1000.0, _k["kod"] / n / 1000.0, _k["kuyruk"] / n / 1000.0, _k["cizim"] / n / 1000.0, _k["bekleme"] / n / 1000.0, Engine.max_fps, DisplayServer.window_get_vsync_mode()])
	var pf: Dictionary = (Engine.get_meta("pf") as Dictionary).duplicate()   # sarmalayıcılar sözlüğe yazarken okunmasın; meta silinmez
	var l: Array = []
	for q in pf:
		l.append([float(pf[q]) / n / 1000.0, String(q)])
	l.sort()
	l.reverse()
	var top := 0.0
	var yaz := PackedStringArray()
	for e in l:
		top += e[0]
		if yaz.size() < 30:
			yaz.append("%s=%.2f" % [e[1], e[0]])
	var sp := {}
	for e in Engine.get_meta("pfs"):
		if not sp.has(e[0]):
			sp[e[0]] = []
		sp[e[0]].append(roundi(e[1] / 1000.0))
	print("KARE %s 5 ms üstü çağrılar (%d kare): %s" % [ad, sure.size(), sp])
	print("KARE %s betikler toplam %.1f ms/kare: %s" % [ad, top, ", ".join(yaz)])


func _cek(ad: String) -> void:
	for i in 4:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(OS.get_environment("OUT").path_join("gd_" + ad + ".jpg"), 0.9)


## GOLGE=1: aynı kare, farklı güneş gölgesi yumuşatması + hafif / ayrıntılı bina gölgesi
func _golge_dene(ad: String) -> void:
	var env = main.world.env
	var gun: DirectionalLight3D = env.sun
	Hud.visible = false
	for v in [[0.05, gun.shadow_normal_bias], [0.5, gun.shadow_normal_bias], [1.0, gun.shadow_normal_bias], [1.0, gun.shadow_normal_bias * 1.6]]:
		env.sun_blur_base = v[0]
		gun.shadow_blur = v[0]
		var nb := gun.shadow_normal_bias
		gun.shadow_normal_bias = v[1]
		await _cek("%s_b%.2f_n%.1f" % [ad, v[0], v[1]])
		print("GOLGE %s istenen %.2f gerçek %.2f normal %.2f sapma %.3f güneş açısı %.0f" % [ad, v[0], gun.shadow_blur, gun.shadow_normal_bias, gun.shadow_bias, rad_to_deg(asin(clampf(gun.global_basis.z.y, -1, 1)))])
		gun.shadow_normal_bias = nb
	var g: Array = []
	var y: Array = []
	for m in get_tree().root.find_children("*", "MultiMeshInstance3D", true, false):
		if m.has_meta("golge_bl"):
			g.append(m)
		elif (String(m.name).begins_with("K2Y") or String(m.name).begins_with("S2Y")) and m.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
			y.append(m)
	for m in g:
		m.visible = false
	for m in y:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	await _cek(ad + "_eskigolge")
	for m in g:
		m.visible = true
	for m in y:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	env.sun_blur_base = 0.05
	gun.shadow_blur = 0.05
	Hud.visible = true


## AYAR=1: ilk kareye görüntü ayarları kapalı girilir, tek tek açılır: hangisi süreyi / belleği yiyor
func _ayar_sira() -> void:
	var vp := get_viewport()
	var env = main.world.env
	var e: Environment = env.env
	var gun: DirectionalLight3D = env.sun
	var ilk := {"msaa": vp.msaa_3d, "taa": vp.use_taa, "ssaa": vp.screen_space_aa, "olcek": vp.scaling_3d_mode, "ssao": e.ssao_enabled, "sis": e.volumetric_fog_enabled, "parilti": e.glow_enabled, "golge": gun.shadow_enabled}
	printerr("AYAR ilk ", ilk, " sis ", e.fog_enabled, " ssil ", e.ssil_enabled, " ssr ", e.ssr_enabled, " sdfgi ", e.sdfgi_enabled)
	env.set_process(false)
	vp.msaa_3d = Viewport.MSAA_DISABLED
	vp.use_taa = false
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	e.ssao_enabled = false
	e.volumetric_fog_enabled = false
	e.glow_enabled = false
	gun.shadow_enabled = false
	var adim := [["hepsi kapalı", func(): pass], ["parıltı", func(): e.glow_enabled = ilk["parilti"]], ["hacimli sis", func(): e.volumetric_fog_enabled = ilk["sis"]],
		["gölge", func(): gun.shadow_enabled = ilk["golge"]], ["temas gölgesi", func(): e.ssao_enabled = ilk["ssao"]], ["ölçekleme", func(): vp.scaling_3d_mode = ilk["olcek"]],
		["taa", func(): vp.use_taa = ilk["taa"]], ["msaa", func(): vp.msaa_3d = ilk["msaa"]]]
	for a in adim:
		var b0 := _boru()
		var ram := float(OS.get_memory_info()["physical"])
		var t0 := Time.get_ticks_msec()
		printerr("AYAR başlıyor sn=%.1f %s" % [t0 / 1000.0, a[0]])
		(a[1] as Callable).call()
		await RenderingServer.frame_post_draw
		var t1 := Time.get_ticks_msec()
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		printerr("AYAR %-14s ilk kare %5d ms, sonraki iki %5d ms, boru +%d (toplam %d)" % [a[0], t1 - t0, Time.get_ticks_msec() - t1, _boru() - b0, _boru()])


func _ready() -> void:
	if OS.get_environment("TAA") == "0":
		get_viewport().use_taa = false
	if OS.get_environment("AYAR") != "":
		await _ayar_sira()
		get_tree().quit()
		return
	if OS.get_environment("SAYIM") != "":
		_sayim()
		OS.kill(OS.get_process_id())   # ilk çizime girmeden kendini kapatır
		return
	if OS.get_environment("ILK") != "":
		await _ilk_cizim()
		get_tree().quit()
		return
	if OS.get_environment("BEL") != "":
		get_tree().physics_frame.connect(func(): _evre = "fizik")
		get_tree().process_frame.connect(func(): _evre = "kod")
		RenderingServer.frame_pre_draw.connect(func(): _evre = "çizim")
		RenderingServer.frame_post_draw.connect(func(): _evre = "çizim bitti boru=%d/%d/%d/%d" % [Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_MESH), Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SURFACE),
			Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_DRAW), Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SPECIALIZATION)])
		var th := Thread.new()
		th.start(_izleyici)
		get_tree().create_timer(40.0).timeout.connect(func():
			_izle = false
			th.wait_to_finish())
	await get_tree().process_frame
	print("TUR acilis_sn=%.1f" % (Time.get_ticks_msec() / 1000.0))
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "eye": Color(0.2, 0.4, 0.9), "skin": Color(0.96, 0.8, 0.66)}
	var t0 := Time.get_ticks_msec()
	await main._start_new_game()
	print("TUR oyuna_giris_sn=%.1f" % ((Time.get_ticks_msec() - t0) / 1000.0))
	await _bekle(3.0)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _bekle(2.0)
	main.world.env.time_of_day = 0.45
	WorldDay.auto = false
	Game.perf_uncap = true   # oyunun 60 sınırı ölçümü kesmesin
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)   # başlık çubuğu 60 satır yiyordu
	DisplayServer.window_set_size(Vector2i(2560, 1440))
	await _bekle(0.5)
	print("TUR pencere ", get_viewport().get_visible_rect().size, " ", DisplayServer.window_get_size())
	vrid = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vrid, true)
	var secim := OS.get_environment("TUR").split(",", false)
	for v in Game.world_info["villages"]:
		var id := String(v["id"])
		if not secim.is_empty() and not secim.has(id):
			continue
		var t1 := Time.get_ticks_msec()
		await main.fast_travel(id)
		print("TUR %s varis_sn=%.1f" % [id, (Time.get_ticks_msec() - t1) / 1000.0])
		await _durak(id)
		# köyün dışı: kapıdan sonra açık arazi
		if OS.get_environment("TUR_DIS") != "0":
			var at: Vector3 = Missions.open_ground(Game.from_map(Vector2(float(v["x"]), float(v["y"]) - float(v["r"]) * 1.5)), 40.0)
			main.player.respawn(at + Vector3.UP * 0.5)
			await _durak(id + "_disi")
	print("TUR bitti")
	get_tree().quit()
