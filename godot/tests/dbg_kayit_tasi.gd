extends SceneTree
## Eski kayıt klasörü (kayitlar/kayit_N) yeni düzene (saves/save_N) kayıpsız taşınıyor mu: _tmp/kayit_dene/eski kopyası üstünde

func _hashes(d: String, out: Dictionary) -> void:
	for f in DirAccess.get_files_at(d):
		out[FileAccess.get_md5(d.path_join(f))] = f
	for s in DirAccess.get_directories_at(d):
		_hashes(d.path_join(s), out)


func _initialize() -> void:
	var O = preload("res://scripts/core/one_copy.gd")
	print("TASI klasor ", OS.get_user_data_dir())
	var root := ProjectSettings.globalize_path("res://").path_join("../_tmp/kayit_dene").simplify_path()
	var old := root.path_join("eski")
	var now := root.path_join("yeni")
	var a := {}
	_hashes(old, a)
	O._merge(old.path_join("kayitlar"), now.path_join("saves"), now.path_join("old_copy/saves"))
	O._merge(old, now, now.path_join("old_copy"))
	O._backup_dirs(now.path_join("saves"))
	var b := {}
	_hashes(now, b)
	var lost := a.keys().filter(func(k): return not b.has(k))
	print("TASI once %d sonra %d kayip %d" % [a.size(), b.size(), lost.size()])
	print("TASI adlar ", DirAccess.get_files_at(now.path_join("saves")))
	var ok := 0
	var n := 0
	for f in DirAccess.get_files_at(now.path_join("saves")):
		if f.begins_with("save_") and f.ends_with(".json"):
			n += 1
			var d = JSON.parse_string(FileAccess.get_file_as_string(now.path_join("saves").path_join(f)))
			ok += int(d is Dictionary and not d.is_empty())
	print("TASI okunan kayit %d / %d" % [ok, n])
	quit()
