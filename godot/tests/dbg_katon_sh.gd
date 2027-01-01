extends Node
## Derleme denetimi: katon_v2 dosyalarındaki bütün gölgelendiriciler (ham metin + 0 argümanlı *mat* işlevlerinin verdiği
## malzemeler) bir küreye takılıp ekrana çizilir; derleme hatası günlüğe "SHADER ERROR" olarak düşer. Dünya açılmaz.
var main: Node
const DIZINLER := ["res://scripts/combat/fx/katon_v2/", "res://scripts/combat/fx/doton_v2/", "res://scripts/combat/fx/raiton_v2/", "res://scripts/combat/fx/suiton_v2/", "res://scripts/combat/fx/futon_v2/"]


func _ready() -> void:
	await get_tree().process_frame
	var kok := Node3D.new()
	get_tree().root.add_child(kok)
	var cam := Camera3D.new()
	kok.add_child(cam)
	cam.position = Vector3(0, 0, 6)
	cam.current = true
	var mats: Array = []
	var re := RegEx.new()
	re.compile("(?s)\"\"\"(\\s*shader_type.*?)\"\"\"")
	for DIZIN in DIZINLER:
		var d := DirAccess.open(DIZIN)
		if d == null:
			continue
		for f in d.get_files():
			if not f.ends_with(".gd"):
				continue
			var src := FileAccess.get_file_as_string(DIZIN + f)
			for m in re.search_all(src):
				var sh := Shader.new()
				sh.code = m.get_string(1)
				var sm := ShaderMaterial.new()
				sm.shader = sh
				mats.append([f + " (metin)", sm])
			var s = load(DIZIN + f)
			if s == null:
				print("KSH YUKLENEMEDI ", f)
				continue
			for md in s.get_script_method_list():
				var ad: String = md["name"]
				if md["args"].size() == 0 and "mat" in ad.to_lower() and (md["flags"] & METHOD_FLAG_STATIC):
					var r = s.call(ad)
					if r is ShaderMaterial:
						mats.append([f + " " + ad, r])
	var fx := "res://scripts/combat/fx/"
	mats.append(["doton tas", load(fx + "doton_v2/ortak.gd").tas("T")])
	mats.append(["doton camur", load(fx + "doton_v2/ortak.gd").camur("M", 1.0)])
	mats.append(["raiton simsek", load(fx + "raiton_v2/ortak.gd").simsek("E")])
	mats.append(["suiton su", load(fx + "suiton_v2/ortak.gd").su("W")])
	mats.append(["futon akim", load(fx + "futon_v2/ortak.gd").akim("H")])
	print("KSH toplam ", mats.size())
	var i := 0
	for e in mats:
		var mi := MeshInstance3D.new()
		var sp := SphereMesh.new()
		sp.radius = 0.3
		sp.height = 0.6
		mi.mesh = sp
		mi.material_override = e[1]
		kok.add_child(mi)
		mi.position = Vector3((i % 10) * 0.7 - 3.2, (i / 10) * 0.7 - 2.0, 0)
		print("KSH ", i, " ", e[0])
		i += 1
		await get_tree().process_frame
	for k in 10:
		await get_tree().process_frame
	print("KSH BITTI")
	get_tree().quit()
