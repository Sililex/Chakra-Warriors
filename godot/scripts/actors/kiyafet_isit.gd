extends RefCounted
## Köylülerin / ninjaların kıyafetleri yükleme ekranında belleğe alınır (2026-12-23): pakette pişmiş dosya doğrudan okunur. Eskiden
## denetim yalnız oyuncunun disk önbelleğine bakıyor, pakette hazır duran 60 set için her açılışta birer kişi modeli kurulup siliniyordu.
## Ayrı dosya: set_el*.gd değişirse bütün kıyafetler yeniden pişirilir (build.py _el_key).
const MeshArr = preload("res://scripts/core/mesh_arr.gd")


static func doldur() -> void:
	var SE = CharacterModel.SetEl
	if SE._disk_path("x", "m") == "":
		return   # geliştirme koşusu: kıyafetler koddan kurulur
	for e in LazyFx.g("Outfits").TYPE_WEAR:
		var sid := String(e["set"])
		for g in ["m", "f"]:
			var ck := "%s|%s" % [sid, g]
			var pk: String = SE.pisik(sid, g)
			if SE._cache.has(ck) or not SE.has(sid) or not LazyFx.g("Outfits")._fits(sid, g == "f") or not ResourceLoader.exists(pk):
				continue
			var pm = MeshArr.load_lean(pk, ResourceLoader.CACHE_MODE_REUSE)
			if pm is ArrayMesh:
				SE._cache[ck] = [pm, pm.get_meta("dg", [])]
