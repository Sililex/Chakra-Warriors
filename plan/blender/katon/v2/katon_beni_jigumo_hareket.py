# katon_beni_jigumo: atış hareketi 60 kare/sn (CLAUDE.md kural 27). Duruş anahtarları yapan.py'deki onaylı klipten aynen; hazırlık / bırakış süreleri değişmez.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["katon_beni_jigumo"] = 60
sys.argv = [sys.argv[0], "--", "katon_beni_jigumo"]
yapan.main()
