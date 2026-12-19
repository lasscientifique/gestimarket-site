"""Range les lots de traduction (lots/<langue>_NNN.txt, lignes « numéro|traduction ») dans <langue>.json.

    python outils/traductions/fusionner.py

source.txt donne le morceau français de chaque numéro (« numéro|morceau »). Vérifie que chaque traduction garde les
repères du morceau (<a1>, </a>, <strong>, ⟦1⟧…) ; une traduction fautive est signalée et laissée de côté.
"""
import glob
import json
import os
import re

ICI = os.path.dirname(os.path.abspath(__file__))


def reperes(s):
    return sorted(re.findall(r"⟦\d+⟧|</?[a-zA-Z][a-zA-Z0-9]*>", s))


source = {}
for ligne in open(os.path.join(ICI, "source.txt"), encoding="utf-8"):
    n, _, k = ligne.rstrip("\n").partition("|")
    source[int(n)] = k

for langue in sorted({os.path.basename(f).split("_")[0] for f in glob.glob(os.path.join(ICI, "lots", "*_*.txt"))}):
    chemin = os.path.join(ICI, f"{langue}.json")
    dico = json.load(open(chemin, encoding="utf-8")) if os.path.exists(chemin) else {}
    fautes = 0
    for f in sorted(glob.glob(os.path.join(ICI, "lots", f"{langue}_*.txt"))):
        for ligne in open(f, encoding="utf-8"):
            if not ligne.strip():
                continue
            n, _, t = ligne.rstrip("\n").partition("|")
            k = source[int(n)]
            if reperes(k) != reperes(t):
                print(f"  {langue} {n} : repères différents\n    fr : {k}\n    {langue} : {t}")
                fautes += 1
                continue
            dico[k] = t.strip()
    json.dump(dico, open(chemin, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{langue} : {len(dico)} morceaux traduits" + (f", {fautes} à corriger" if fautes else ""))
