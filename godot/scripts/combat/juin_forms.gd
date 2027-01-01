class_name JuinForms
extends RefCounted
## Lanetli Mühür II beden biçimleri (ref: refs/juin/sheet.jpg, sheet2.jpg). Parçaların hepsi Blender'dan
## (plan/blender/juin/juin_model.py -> tests/juin_aktar.gd -> assets/fx_bl/juin). Her parça bedenin kendi kemiğinden çıkar ve onunla
## yaşar: kanat sırt kemiğinde çırpar, ek kollar gerçek kolların pozunu izler, iri gövde gerçek kemik ölçeğiyle büyür.

const YOL := "res://assets/fx_bl/juin/%s.res"


## El kanat (2026-12-31 kullanıcının modeli): iki dev perdeli el sırttan çıkar. Yerde bekleme, siperde kapanma, uçuşta çırpma
## hareketi modelin kendi kemiklerinde; açılışta parmaklar yelpaze gibi açılır, vuruşta eller öne savrulur
class ElKanat extends Node3D:
	var who: Node3D
	var ap: AnimationPlayer
	var sk: Skeleton3D
	var isin: Array = []    # [kemik, dinlenme dönüşü, orta parmağın dönüşü]
	var kok: Array = []     # [kemik, yön]
	var cengel: Array = []
	var klip := ""
	var acik := 0.0         # 0 kapalı, 1 açık
	var hedef := 1.0
	var sav := 0.0          # vuruş savuruşu
	func kur(m: Node3D) -> void:
		add_child(m)
		ap = m.find_children("*", "AnimationPlayer", true, false)[0]
		sk = m.find_children("*", "Skeleton3D", true, false)[0]
		ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		for a in ap.get_animation_list():
			ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
		for y in ["Left", "Right"]:
			kok.append([sk.find_bone(y + "RootWing"), 1.0 if y == "Left" else -1.0])
			for i in range(1, 6):
				isin.append([sk.find_bone(y + "Ray%d" % i), sk.find_bone(y + "Ray3")])
				cengel.append(sk.find_bone(y + "Hook%d" % i))
		_process(0.0)
	func _ad(k: String) -> String:
		for a in ap.get_animation_list():
			if String(a).begins_with(k):
				return a
		return ""
	func vur(son: bool) -> void:
		sav = 1.0 if son else 0.7
	func _process(dt: float) -> void:
		if not is_instance_valid(sk):
			return
		var k := "Idle"
		if is_instance_valid(who):
			if who is Player and (who as Player).is_flying():
				k = "Flight"
			elif (who is Player and (who as Player).combat != null and (who as Player).combat.action == "guard") or who.get("guarding") == true:
				k = "Guard"
		if k != klip:
			klip = k
			ap.play(_ad(k), 0.3)
		ap.advance(dt)
		sav = move_toward(sav, 0.0, dt * 3.2)
		acik = move_toward(acik, hedef, dt / (0.6 if hedef > 0.5 else 0.45))
		var u := sin(PI * sqrt(sav)) if sav > 0.0 else 0.0
		var ac := smoothstep(0.0, 1.0, acik)
		for q in kok:
			var r: Quaternion = sk.get_bone_pose_rotation(q[0])
			sk.set_bone_pose_rotation(q[0], Quaternion(Vector3.UP, -float(q[1]) * 0.95 * u) * r)
			sk.set_bone_pose_scale(q[0], Vector3.ONE * lerpf(0.12, 1.0, ac))
		if ac < 1.0:
			for q in isin:
				var orta: Quaternion = sk.get_bone_pose_rotation(q[1])
				sk.set_bone_pose_rotation(q[0], orta.slerp(sk.get_bone_pose_rotation(q[0]), ac))
			for h in cengel:
				sk.set_bone_pose_scale(h, Vector3.ONE * lerpf(0.55, 1.0, ac))
		elif cengel.size() > 0 and sk.get_bone_pose_scale(cengel[0]).x < 0.999:
			for h in cengel:
				sk.set_bone_pose_scale(h, Vector3.ONE)


## Ek kol: kendi duruşunda bekler (dışa-öne açık, dirsek bükük); gerçek kol savrulunca onunla birlikte savrulur, vuruşta öne yumruklar
class Arm extends Node3D:
	var sk: Skeleton3D
	var ua := -1
	var la := -1
	var rest_b := Basis.IDENTITY   # gerçek üst kolun dinlenme yönü (model uzayı)
	var idle_q := Quaternion.IDENTITY   # gerçek kolun bekleme pozu (ilk karede alınır): yalnız ondan sapma izlenir
	var have_idle := false
	var base := Basis.IDENTITY     # ek kolun kendi duruşu: +Y kol yönü, +Z öne
	var on := Quaternion.IDENTITY  # yumruk yönü
	var follow := 0.8
	var bend := 1.0
	var elbow: Node3D
	var q_s := Quaternion.IDENTITY
	var e_s := 0.0
	var grow := 0.05
	var boy := 1.0
	var t := 0.0
	var v := 9.0
	var gec := 0.0
	func vur(_son: bool) -> void:
		v = -gec
	func _process(dt: float) -> void:
		if not is_instance_valid(sk) or ua < 0 or la < 0:
			return
		t += dt
		v += dt
		var pq = (sk.get_bone_rest(ua).basis.get_rotation_quaternion().inverse() * sk.get_bone_pose_rotation(ua)).normalized()
		if not have_idle:
			idle_q = pq
			have_idle = true
		# bekleme pozundan sapma, model uzayına çevrilir (ek kolun kendi eksenlerinde uygulanabilsin)
		var dq = Quaternion(rest_b * Basis(pq * idle_q.inverse()) * rest_b.inverse()).normalized()
		var de = (sk.get_bone_rest(la).basis.get_rotation_quaternion().inverse() * sk.get_bone_pose_rotation(la)).normalized()
		var k = minf(1.0, dt * 13.0)
		q_s = q_s.slerp(Quaternion.IDENTITY.slerp(dq, follow), k)
		e_s = lerpf(e_s, clampf(de.get_angle(), 0.0, 1.6) * 0.45, k)
		var u := smoothstep(0.0, 0.07, v) * (1.0 - smoothstep(0.13, 0.34, v))
		basis = Basis((q_s * Quaternion(base)).normalized().slerp(on, u)).scaled(Vector3.ONE * grow * boy)
		if is_instance_valid(elbow):
			elbow.basis = Basis(Vector3.RIGHT, lerpf(bend - e_s * 0.6 + sin(t * 1.6 + bend * 7.0) * 0.05, 0.06, u))


## Kemik biçimi: kuyruk geriden salınır; avuç kemikleri vuruşta fırlar; son vuruşta kemik matkap sağ kolu sarıp döner
class Kemik extends Node3D:
	var ov
	var kuy: ShaderMaterial
	var sirt: Node3D
	var bicak := []
	var matkap: Node3D
	var t := 0.0
	var v := 9.0
	var mk := 0.0
	var yon_e := 0.0
	var sal := Vector2.ZERO
	func vur(son: bool) -> void:
		if not son:
			v = 0.0
	func _process(dt: float) -> void:
		t += dt
		v += dt
		var yon: float = global_basis.get_euler().y
		var sap := clampf(wrapf(yon - yon_e, -PI, PI) / maxf(dt, 0.001) * 0.05, -0.45, 0.45)
		yon_e = yon
		sal = sal.lerp(Vector2(sin(t * 1.5) * 0.14 - sap, sin(t * 2.3) * 0.05), minf(1.0, dt * 6.0))
		kuy.set_shader_parameter("sal", sal)
		var u := smoothstep(0.0, 0.03, v) * (1.0 - smoothstep(0.16, 0.34, v))
		for b in bicak:
			if is_instance_valid(b):
				b.scale = Vector3.ONE * lerpf(0.30, 1.0, u)
		if is_instance_valid(sirt):
			sirt.scale = Vector3.ONE * (1.0 + 0.07 * u)
		if is_instance_valid(matkap):
			var acik: bool = is_instance_valid(ov) and ov.key_t >= 0.10 and ov.key_t < 0.86 and String(ov.key_anim.get("ad", "")) == "tai_juin_kemik_5"
			mk = move_toward(mk, 1.0 if acik else 0.0, dt / 0.14)
			matkap.visible = mk > 0.01
			matkap.scale = Vector3.ONE * maxf(0.02, mk)
			matkap.rotate_object_local(Vector3.RIGHT, dt * 26.0)


## Döner: {"nodes": silinecek düğümler, "undo": gövdeyi eski hâline döndüren çağrı, "kapa": kapanacak kanatlar}
static func build(c: Node3D, form: String, skin: Color) -> Dictionary:
	var m = c.get("model")
	var res = {"nodes": [], "undo": Callable()}
	if m == null or not is_instance_valid(m) or m.skel == null:
		return res
	var sk: Skeleton3D = m.skel
	var tone = Color(CharacterModel.VROID_SKIN.r * skin.r, CharacterModel.VROID_SKIN.g * skin.g, CharacterModel.VROID_SKIN.b * skin.b)
	var chest_b = "UpperChest" if sk.find_bone("UpperChest") >= 0 else "Chest"
	var par := []
	var kor := []   # yeni çıkan parça mor korla parlar, söner
	var mat = func(tur: float, uc: Color) -> ShaderMaterial:
		var s := ShaderMaterial.new()
		s.shader = load("res://shaders/juin_et.gdshader")
		s.set_shader_parameter("ten", tone)
		s.set_shader_parameter("uc", uc)
		s.set_shader_parameter("tur", tur)
		s.set_shader_parameter("kor", 1.0)
		kor.append(s)
		return s
	var mk = func(ad: String, mt: ShaderMaterial) -> MeshInstance3D:
		var mi = MeshInstance3D.new()
		mi.mesh = load(YOL % ad)
		mi.material_override = mt
		return mi
	# kemiğin köküne takılan, içinden büyüyerek çıkan parça
	var tak = func(ad: String, kemik: String, mt: ShaderMaterial, sure: float, kay := Vector3.ZERO) -> void:
		var bi := sk.find_bone(kemik)
		if bi < 0:
			return
		var ba = m._attach(kemik, Transform3D(Basis.IDENTITY, m._grest(bi).origin + kay))
		var mi: MeshInstance3D = mk.call(ad, mt)
		ba.get_child(0).add_child(mi)
		mi.scale = Vector3.ONE * 0.55
		mi.create_tween().tween_property(mi, "scale", Vector3.ONE, sure).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		res["nodes"].append(ba)
	match form:
		"kanat":
			var p_ch: Vector3 = m._grest(sk.find_bone(chest_b)).origin
			res["kapa"] = []
			var ba = m._attach(chest_b, Transform3D.IDENTITY)   # model uzayı: +X karakterin solu, -Z sırt
			var ek := ElKanat.new()
			ek.who = c
			ek.position = p_ch + Vector3(0, 0.05, -0.085)
			ba.get_child(0).add_child(ek)
			ek.kur((load("res://assets/fx_bl/juin/el_kanat.glb") as PackedScene).instantiate())
			var em := ShaderMaterial.new()
			em.shader = load("res://shaders/juin_elkanat.gdshader")
			em.set_shader_parameter("ten", tone)
			em.set_shader_parameter("kor", 1.0)
			kor.append(em)
			for mi in ek.find_children("*", "MeshInstance3D", true, false):
				mi.material_override = em
				mi.extra_cull_margin = 1.0
			res["kapa"].append([ek, ek])
			res["nodes"].append(ba)
			par.append(ek)
		"boynuz":
			tak.call("boynuz", "Head", mat.call(2.0, Color(0.93, 0.89, 0.78)), 0.5, Vector3(0, -0.025, 0))
		"kaya":
			# gövde gerçek kemiklerle irileşir: omuz, göğüs, boyun, kol ve bacak kalınlaşır
			var ov = m.get("overlay")
			if ov != null:
				var o = {"b_arm": ov.b_arm, "b_leg": ov.b_leg, "b_chest": ov.b_chest, "b_rib": ov.b_rib, "b_neck": ov.b_neck, "b_belly": ov.b_belly, "head_scale": ov.head_scale}
				var k = {"b_arm": 1.42, "b_leg": 1.34, "b_chest": 1.26, "b_rib": 1.30, "b_neck": 1.45, "b_belly": 1.24, "head_scale": 0.90}
				var boy0: Vector3 = m.scale   # bütün beden de irileşir (Jirōbō ikinci aşamada dev gibi)
				var ov_kutu := [ov]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
				var kat = func(u: float):
					var ov_can = VFX.canli(ov_kutu)
					if is_instance_valid(ov_can):
						for key in o:
							ov_can.set(key, o[key] * lerpf(1.0, float(k[key]), u))
						m.scale = boy0 * lerpf(1.0, 1.20, u)
				m.create_tween().tween_method(kat, 0.0, 1.0, 0.75).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)   # tek yönde büyür: geri yaylanma şişip inme gibi duruyordu
				res["undo"] = func():
					if is_instance_valid(ov) and is_instance_valid(m):
						m.create_tween().tween_method(kat, 1.0, 0.0, 0.35)
			var mt = mat.call(0.0, tone)
			tak.call("kaya_alin", "Head", mt, 0.5, Vector3(0, -0.058, -0.007))
		"orumcek":
			var mt = mat.call(0.0, Color(0.085, 0.085, 0.10))
			tak.call("orumcek_omuz", chest_b, mt, 0.5)
			tak.call("orumcek_alin", "Head", mt, 0.5, Vector3(0, -0.035, 0.022))
			tak.call("orumcek_goz", "Head", mt, 0.9, Vector3(0, -0.035, 0.022))
			for side in ["Left", "Right"]:
				var sx = 1.0 if side == "Left" else -1.0
				var ua = sk.find_bone(side + "UpperArm")
				var la = sk.find_bone(side + "LowerArm")
				if ua < 0 or la < 0:
					continue
				var rest: Transform3D = m._grest(ua)
				var Lu: float = rest.origin.distance_to(m._grest(la).origin)
				for k in 2:
					var ba = m._attach(chest_b, Transform3D.IDENTITY)
					var arm = Arm.new()
					arm.sk = sk
					arm.ua = ua
					arm.la = la
					arm.rest_b = rest.basis.orthonormalized()
					arm.boy = 0.98 - 0.06 * k
					arm.gec = [0.0, 0.05, 0.03, 0.08][k * 2 + (0 if sx > 0.0 else 1)]
					var dir = (Vector3(sx * 0.85, -0.12, 0.5) if k == 0 else Vector3(sx * 0.55, -0.62, 0.56)).normalized()
					var zf = (Vector3(0, 0.25, 1) - dir * dir.dot(Vector3(0, 0.25, 1))).normalized()
					arm.base = Basis(dir.cross(zf).normalized(), dir, zf)
					var yd := Vector3(-sx * 0.22, 0.10 - 0.16 * k, 1.0).normalized()
					var yz := (Vector3.UP - yd * yd.y).normalized()
					arm.on = Quaternion(Basis(yd.cross(yz).normalized(), yd, yz)).normalized()
					arm.bend = 1.25 if k == 0 else 0.85
					arm.follow = 0.8 - 0.15 * k
					arm.position = rest.origin + Vector3(-sx * (0.03 + 0.01 * k), -0.09 - 0.1 * k, 0.0)
					ba.get_child(0).add_child(arm)
					arm.add_child(mk.call("orumcek_ust_" + side[0], mt))
					var el = Node3D.new()
					el.position = Vector3(0, Lu, 0)
					arm.add_child(el)
					el.add_child(mk.call("orumcek_alt_" + side[0], mt))
					arm.elbow = el
					var tw = arm.create_tween()
					tw.tween_interval(0.08 * k)
					tw.tween_property(arm, "grow", 1.0, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
					res["nodes"].append(ba)
					par.append(arm)
		"kemik":
			var kemik_r := Color(0.93, 0.91, 0.86)
			var mt = mat.call(3.0, kemik_r)
			var km = Kemik.new()
			km.ov = m.get("overlay")
			km.kuy = mat.call(3.0, kemik_r)
			m.add_child(km)
			res["nodes"].append(km)
			tak.call("kemik_sirt", chest_b, mt, 0.42)
			km.sirt = res["nodes"][-1].get_child(0)
			tak.call("kemik_kuyruk", "Hips", km.kuy, 0.6)
			tak.call("kemik_bicak_L", "LeftHand", mt, 0.4)
			km.bicak.append(res["nodes"][-1].get_child(0).get_child(0))
			tak.call("kemik_bicak_R", "RightHand", mt, 0.4)
			km.bicak.append(res["nodes"][-1].get_child(0).get_child(0))
			tak.call("kemik_matkap", "RightHand", mt, 0.05)
			km.matkap = res["nodes"][-1].get_child(0).get_child(0)
			par.append(km)
	c.set_meta("juin_par", par)
	m.create_tween().tween_method(func(u: float):
		for s in kor:
			s.set_shader_parameter("kor", 1.0 - u), 0.0, 1.0, 1.1)
	return res


## Lanetli Mühür II açıklaması oyuncunun KENDİ biçimini anlatır (2026-12-10 oyuncu: "kanatlanırsın yazıyor ama bana örümcek geldi").
## Biçimi oyuncu her açışta listeden seçer (2026-12-31 kullanıcı); açıklama en son seçileni anlatır, hiç seçmediyse beşini sayar.
static func desc_sync() -> void:
	var e = Data.jutsu.get("juin_ni_no_dankai")
	if not (e is Dictionary):
		return
	var T = LazyFx.g("Lang")
	var pr: Dictionary = Game.profile
	var known: bool = not pr.is_empty() and "juin_ni_no_dankai" in pr.get("learned", [])
	var txt := ""
	if known and LazyFx.g("PathJutsu").JUIN_FORMS.has(String(pr.get("juin_form", ""))):
		var F: Dictionary = LazyFx.g("PathJutsu").JUIN_FORMS[String(pr["juin_form"])]
		txt = T.t("Ten rengin değişir ve mührün kendi biçiminde uyanır — %s. %s. Güç ve hız patlar; can her saniye hızla erir.") % [T.t(String(F["name"])), T.t(String(F["desc"]))]
	else:
		txt = T.t("Ten rengin değişir ve mührün kendi biçiminde uyanır: kanat, boynuz, dev gövde, ek kollar ya da kemik (biçimini ilk açışta seçersin, Tab > Modlar'dan değiştirirsin). Güç ve hız patlar; can her saniye hızla erir.")
	e["desc"] = txt
	if e.get("_tr") is Dictionary:
		e["_tr"].erase("desc")   # dil değişiminde eski kanatlı yazı geri gelmesin; apply_lang sonunda bu işlev yeniden çağrılır
