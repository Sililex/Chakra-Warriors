# katon_tenka: atış hareketi 60 kare/sn (CLAUDE.md kural 27). Duruş anahtarları yapan.py'deki onaylı klipten aynen; hazırlık / bırakış süreleri değişmez.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["katon_tenka"] = 60
sys.argv = [sys.argv[0], "--", "katon_tenka"]
yapan.main()
