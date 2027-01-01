"""Aile 6: menzil silahları (yay, arbalet, üfleme borusu, sapan, senbon). Oyun modeli çevrilip Blender'da yeniden kurulur
(w_proc): yüksek kesit, pah, gerçek doku. Yay kirişi / sapan lastiği oyunda ayrı parça (gerilir): ayrı id'ler (yumi_yay*, sapan_catal*)."""
from w_fam5 import gen

SPEC = {
    "yumi": ("yumi oku (ok + tüy + temren; elde tutulan ok)", ("yumi",)),
    "yumi_yay": ("yumi (uzun Japon yayı): lake kaplı bambu kollar, sargılı kabza, kiriş", ("yumi",)),
    "yumi_yay_k": ("yumi yayı kısa / kabza kısmı", ("yumi",)),
    "yumi_ebira": ("ebira (ok sadağı) + oklar", ("yumi",)),
    "arbalet": ("arbalet (tatar yayı): gövde + yay + mekanizma", ("arbalet",)),
    "arbalet_govde": ("arbalet gövdesi", ("arbalet",)),
    "fukiya": ("fukiya (üfleme borusu)", ("fukiya",)),
    "sapan": ("sapan mermisi / kesesi", ("sapan",)),
    "sapan_catal": ("sapan çatalı (ahşap Y + lastik)", ("sapan",)),
    "sapan_catal_k": ("sapan çatalı kısa", ("sapan",)),
    "senbon": ("senbon (çelik iğne demeti)", ("weapons_bl/senbon",)),
}

BUILDERS = {}
for _k, (_n, _r) in SPEC.items():
    BUILDERS[_k] = (lambda k=_k, n=_n, r=_r: gen(k, n, r))
