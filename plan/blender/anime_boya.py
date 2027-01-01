"""ANİME BOYA (CLAUDE.md 25, kullanıcı 2026-12-21: "ateş ve suyu anime tarzına çevir, Blender için de kural"): Blender'da üretilen
her efekt gölgelendiricisinin SON adımı. Katon / Suiton üreticileri (shader_uret.py) her maddeyi yazarken bundan geçirir:
  1) renk beş tondan (c_beyaz, c_sari, c_turuncu, c_kizil, c_kor) en yakınına oturur: yumuşak geçiş / gürültü sisi kalmaz, keskin bant
  2) yarı saydamlık yok: blend_mix + depth_draw_never kalkar, alfa yalnız kesme (ALPHA_SCISSOR_THRESHOLD)
  3) kenarda koyu kontur (yüzeyin bakışa dik yerleri)
Gece kararması (su) bantlamadan önce geri alınır, sonra yeniden uygulanır."""
import re


def gece(su):
    return 'mix(vec3(1.0), vec3(0.42, 0.50, 0.78), g_night)' if su else 'vec3(1.0)'


def son_adim(su, kontur=0.10):
    return '''	// ---- ANİME BOYA (plan/blender/anime_boya.py, CLAUDE.md 25): beş tondan en yakını (keskin bant), kenarda kontur
	{
		vec3 gk = %s;
		vec3 a0 = max(ALBEDO / gk, vec3(0.0));
		vec3 P[5] = {c_beyaz, c_sari, c_turuncu, c_kizil, c_kor};
		vec3 en = P[0];
		float ed = 1e9;
		for (int i = 0; i < 5; i++) {
			vec3 d = log(a0 + 0.04) - log(P[i] + 0.04);
			float e = dot(d, d);
			if (e < ed) { ed = e; en = P[i]; }
		}
		float bk = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
		if (bk < %.3f) en = c_kor;
		ALBEDO = en * gk;
	}
''' % (gece(su), kontur)


def uygula(rm, fr, su):
    """render_mode ve fragment gövdesini anime boyaya çevirir"""
    saydam = 'ALPHA' in fr
    if saydam:
        rm = ', '.join(p.strip() for p in rm.split(',') if p.strip() not in ('blend_mix', 'blend_add', 'depth_draw_never'))
        fr = fr + '\tALPHA_SCISSOR_THRESHOLD = 0.3;   // saydam katman yok: yalnız kesme\n'
    return rm, fr + son_adim(su)
