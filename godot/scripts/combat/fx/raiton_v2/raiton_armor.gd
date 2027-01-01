extends RefCounted
## Raiton no Yoroi v2 (Raiton rehberi kart 003): omuzları yükselten parçalı yıldırım örtüsü (palet A).
## Oynanış eskisiyle birebir (path_jutsu.p_raiton_armor): Jutsu.j_raiton_armor (buff: hız 1.18, yakın dövüş 1.2, zırh 0.8; refleks kaçış
## "rai_reflex" 0.35; süre Modes "raiton_armor"; "chidori" 0.8) + mod görünüş toplama (fx_begin / fx_new / fx_kill) + Modes.watch 0.5 sn.
## Görsel: plan/blender/raiton/v2/raiton_armor.py → data/fx_raiton_armor.bin. Giriş (0.25 sn, ayak dibinde kısa kollar), sürdürme (omuzda
## yükselen kalın, kalçada saran kalın, dirsek / dizde ince yaylar; kare kare gerçek eklemlerde; koşuda arkaya uzayan teller hızla büyür),
## çıkış (mod kapanınca dış sivriler önce, gövde konturu sonra söner). Yenilemede ikinci örtü üretilmez: var olan örtü yeni süreye devam eder.
## Örtü bedenin kendi malzemesine dokunmaz (geri yüklenecek bir şey yok).

const ID := "raiton_armor"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r01_yardim.gd")
const EKLEM := {"omuzR": "RightUpperArm", "omuzL": "LeftUpperArm", "kalca": "Hips", "dirsekR": "RightLowerArm", "dirsekL": "LeftLowerArm",
	"dizR": "RightLowerLeg", "dizL": "LeftLowerLeg"}


static func cast(pj, c: Node3D, t: Node3D) -> void:
	LazyFx.g("ModlarV3").raiton_zirh(pj, c, t)   # görünüş 2026-12-31: Blender modu


## Örtü: yapanın altında tek düğüm; varsa yeniden kullanılır (yenileme = aynı örtü, yeni nesil)
static func _ortu(v: Dictionary, c: Node3D) -> Dictionary:
	if c.has_meta("rv2_raiton_armor"):
		var eski = c.get_meta("rv2_raiton_armor")
		if eski is Dictionary and is_instance_valid(eski.get("kok")) and float(eski["bit"]) < 0.0:
			eski["nesil"] = int(eski["nesil"]) + 1
			return eski
	var kok := Node3D.new()
	kok.top_level = true
	c.add_child(kok)
	var st := {"kok": kok, "nesil": 1, "bit": -1.0, "t": 0.0, "son_ms": Time.get_ticks_msec()}
	c.set_meta("rv2_raiton_armor", st)
	var parca := {}
	for ad in EKLEM:
		var mesh: String = "sert_omuz" if ad.begins_with("omuz") else ("sert_kalca" if ad == "kalca" else "sert_eklem")
		var m := R.kanal(v, mesh, "A", {"titre": 0.02 if mesh == "sert_eklem" else 0.035, "sik": 20.0, "yuru": 0.0})
		m.top_level = true
		kok.add_child(m)
		parca[ad] = m
	var ky := R.kanal(v, "sert_kuyruk", "A", {"titre": 0.04, "sik": 22.0, "yuru": 0.0})
	ky.top_level = true
	kok.add_child(ky)
	var gr := R.kanal(v, "sert_giris", "A", {"titre": 0.03, "sik": 20.0, "yuru": 0.0})
	gr.top_level = true
	kok.add_child(gr)
	gr.global_transform = Transform3D(Basis.looking_at(R.yassi(c.face_dir()), Vector3.UP), Game.jutsu_floor_at(c.global_position))
	var l := O.isik(kok, 1.2, 4.0)
	var cw: WeakRef = weakref(c)
	var agac := c.get_tree()
	var tut := {"f": Callable()}
	tut["f"] = func():
		var k = st.get("kok")
		if k == null or not is_instance_valid(k) or not k.is_inside_tree():
			return
		var cc = cw.get_ref()
		var simdi := Time.get_ticks_msec()
		var dt := float(simdi - int(st["son_ms"])) / 1000.0
		st["son_ms"] = simdi
		st["t"] = float(st["t"]) + dt
		var tt: float = st["t"]
		if cc == null or not is_instance_valid(cc) or (cc.has_method("is_dead") and cc.is_dead()):
			k.queue_free()
			return
		if float(st["bit"]) >= 0.0:
			st["bit"] = float(st["bit"]) + dt
		var cikis: float = clampf(float(st["bit"]) / 0.45, 0.0, 1.0) if float(st["bit"]) >= 0.0 else 0.0
		if cikis >= 1.0:
			k.queue_free()
			if cc.has_meta("rv2_raiton_armor") and cc.get_meta("rv2_raiton_armor") == st:
				cc.remove_meta("rv2_raiton_armor")
			return
		var uzak := O.kamera_uzak(cc.global_position)
		k.visible = uzak < 70.0
		if not k.visible:
			return
		var bz: Basis = Basis.looking_at(R.yassi(cc.face_dir()), Vector3.UP)
		var h = cc.get("height")
		var olc: float = (float(h) / 1.75) if h != null else 1.0
		var m = cc.get("model")
		var sk: Skeleton3D = m.skel if m != null and is_instance_valid(m) and m.get("skel") else null
		var giris := clampf(tt / 0.25, 0.0, 1.0)
		for ad in parca:
			var mi: MeshInstance3D = parca[ad]
			var b: int = sk.find_bone(EKLEM[ad]) if sk else -1
			var p: Vector3
			if b >= 0:
				p = sk.global_transform * sk.get_bone_global_pose(b).origin
			else:
				var yedek := {"omuzR": Vector3(0.2, 1.4, 0), "omuzL": Vector3(-0.2, 1.4, 0), "kalca": Vector3(0, 0.95, 0), "dirsekR": Vector3(0.32, 1.1, 0),
					"dirsekL": Vector3(-0.32, 1.1, 0), "dizR": Vector3(0.14, 0.5, 0), "dizL": Vector3(-0.14, 0.5, 0)}
				p = cc.global_position + bz * (yedek[ad] * olc)
			var ince: bool = ad.begins_with("dirsek") or ad.begins_with("diz")
			mi.visible = not (ince and uzak > 25.0)   # uzakta önce ince eklem yayları kalkar
			var aynali: bool = String(ad).ends_with("L")
			var tb := bz
			if ince:
				tb = bz.rotated(Vector3.UP, float(int(tt * 8.0) * 2 + ad.length()) * 1.3)   # küçük yaylar birkaç karede bir döner
			mi.global_transform = Transform3D(tb * Basis.from_scale(Vector3(-olc if aynali else olc, olc, olc)), p)
			mi.set_instance_shader_parameter("yuru", clampf((tt - (0.08 if ince else 0.0)) / 0.12, 0.0, 2.0))
			mi.set_instance_shader_parameter("sonum", cikis)
		# koşuda arkaya uzayan teller: gerçek yatay hız
		var hiz := 0.0
		if cc is CharacterBody3D:
			hiz = Vector2(cc.velocity.x, cc.velocity.z).length()
		var kos := clampf((hiz - 2.0) / 7.0, 0.0, 1.0)
		ky.visible = kos > 0.02 and uzak < 45.0
		if ky.visible:
			var gy := R.yassi(Vector3(cc.velocity.x, 0.0, cc.velocity.z))
			ky.global_transform = Transform3D(Basis.looking_at(gy, Vector3.UP) * Basis.from_scale(Vector3(olc, olc, olc * (0.4 + 0.9 * kos))), cc.global_position)
			ky.set_instance_shader_parameter("yuru", 2.0)
			ky.set_instance_shader_parameter("sonum", maxf(cikis, 1.0 - kos))
		gr.visible = tt < 0.6
		if gr.visible:
			gr.set_instance_shader_parameter("yuru", clampf(tt / 0.1, 0.0, 2.0))
			gr.set_instance_shader_parameter("sonum", clampf((tt - 0.25) / 0.3, 0.0, 1.0))
		if l:
			l.global_position = cc.global_position + Vector3.UP * 1.2
			l.light_energy = 1.2 * giris * (1.0 - cikis)
	agac.process_frame.connect(tut["f"])
	kok.tree_exiting.connect(func():
		var f: Callable = tut["f"]
		if agac != null and is_instance_valid(agac) and agac.process_frame.is_connected(f):
			agac.process_frame.disconnect(f))
	return st
