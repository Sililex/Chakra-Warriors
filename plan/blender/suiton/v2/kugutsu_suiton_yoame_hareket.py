# kugutsu_suiton_yoame: atış hareketi 60 kare/sn (CLAUDE.md kural 27). Duruş anahtarları yapan_su.py'deki klipten aynen; hazırlık / bırakış süreleri değişmez.
import sys, importlib.util
sp = importlib.util.spec_from_file_location("yapan_su", "D:/Naruto 3D Game/plan/blender/suiton/yapan_su.py"); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
S.Y.FPS60["kugutsu_suiton_yoame"] = 60
sys.argv = [sys.argv[0], "--", "kugutsu_suiton_yoame"]
S.Y.main()
