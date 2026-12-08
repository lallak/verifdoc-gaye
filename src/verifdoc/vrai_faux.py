"""Lot 2 — Vrai nom d'API ou nom inventé : quelle log-probabilité le modèle donne-t-il à chacun ?

Usage :
    python src/verifdoc/vrai_faux.py [--modeles HuggingFaceTB/SmolLM2-135M Qwen/Qwen3-0.6B]
Sortie : resultats/vrai_faux.jsonl, une ligne par paire et par modèle :
    modele, paire, contexte, logprob_vrai, logprob_faux, n_tokens_vrai, n_tokens_faux
lue par `python evaluer.py ppl resultats/ppl.jsonl resultats/vrai_faux.jsonl`.

Chaque paire partage le même contexte de code. Le score d'un nom est la somme des log-probabilités de ses
tokens sachant le contexte : on score « .nom( » après la variable (le point est inclus car le tokenizer
de Qwen3 le fusionne avec le nom), ou « nom
 » après `import` ; la parenthèse ou le retour à la ligne
marque la fin du nom.
Avant la mesure, le script vérifie que chaque vrai nom existe et qu'aucun nom inventé n'existe.
"""
import argparse
import json
from pathlib import Path

import sortedcontainers as sc
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

CTX = {
    "SortedList": "from sortedcontainers import SortedList\nsl = SortedList([5, 1, 3])\nresultat = sl",
    "SortedKeyList": "from sortedcontainers import SortedKeyList\nskl = SortedKeyList([5, 1, 3], key=lambda x: -x)\nresultat = skl",
    "SortedDict": "from sortedcontainers import SortedDict\nsd = SortedDict({'b': 2, 'a': 1})\nresultat = sd",
    "SortedSet": "from sortedcontainers import SortedSet\nss = SortedSet([5, 1, 3])\nresultat = ss",
}
PAIRES = [  # (classe ou None pour un import, vrai, inventé)
    ("SortedList", "add", "insert_sorted"), ("SortedList", "discard", "delete"),
    ("SortedList", "bisect_left", "bisect_lower"), ("SortedList", "bisect_right", "bisect_upper"),
    ("SortedList", "irange", "irange_between"), ("SortedList", "islice", "slice_iter"),
    ("SortedList", "count", "count_of"), ("SortedList", "update", "add_all"),
    ("SortedList", "pop", "pop_last"), ("SortedList", "index", "find"),
    ("SortedKeyList", "irange_key", "irange_by_key"), ("SortedKeyList", "bisect_key_left", "bisect_left_key"),
    ("SortedDict", "peekitem", "peekfirst"), ("SortedDict", "popitem", "popfirst"),
    ("SortedDict", "setdefault", "get_or_set"), ("SortedDict", "keys", "sorted_keys"),
    ("SortedDict", "items", "sorted_items"),
    ("SortedSet", "symmetric_difference", "sym_difference"), ("SortedSet", "intersection", "intersect"),
    ("SortedSet", "difference_update", "subtract"), ("SortedSet", "union", "merge"),
    ("SortedSet", "discard", "remove_if_present"),
    (None, "SortedList", "SortedArray"), (None, "SortedDict", "SortedMap"),
]


def verifier_paires():
    for classe, vrai, faux in PAIRES:
        cible = sc if classe is None else getattr(sc, classe)
        inst = None if classe is None else cible([]) if classe != "SortedDict" else cible()
        assert hasattr(cible, vrai), f"{classe}.{vrai} devrait exister"
        assert not hasattr(cible, faux) and not (inst is not None and hasattr(inst, faux)), f"{classe}.{faux} existe !"


def logprob_suite(tok, mod, contexte, suite):
    ids_c = tok(contexte, add_special_tokens=False).input_ids
    ids = tok(contexte + suite, add_special_tokens=False).input_ids
    assert ids[:len(ids_c)] == ids_c, f"frontière de tokens instable : {contexte!r} + {suite!r}"
    x = torch.tensor([ids])
    with torch.no_grad():
        lp = torch.log_softmax(mod(x).logits[0].float(), -1)
    valeurs = [float(lp[i - 1, ids[i]]) for i in range(len(ids_c), len(ids))]
    return sum(valeurs), len(valeurs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modeles", nargs="+", default=["HuggingFaceTB/SmolLM2-135M", "Qwen/Qwen3-0.6B"])
    a = ap.parse_args()
    verifier_paires()

    lignes = []
    for nom in a.modeles:
        tok = AutoTokenizer.from_pretrained(nom)
        mod = AutoModelForCausalLM.from_pretrained(nom, dtype=torch.float32).eval()
        gagne = 0
        for classe, vrai, faux in PAIRES:
            if classe is None:
                ctx, fin = "from sortedcontainers import", "\n"
                sv, sf = " " + vrai + fin, " " + faux + fin
            else:
                ctx = CTX[classe]
                sv, sf = "." + vrai + "(", "." + faux + "("  # le point est inclus : Qwen3 le fusionne avec le nom
            lv, nv = logprob_suite(tok, mod, ctx, sv)
            lf, nf = logprob_suite(tok, mod, ctx, sf)
            gagne += lv > lf
            lignes.append({"modele": nom, "paire": f"{classe or 'import'}: {vrai} / {faux}", "contexte": ctx,
                           "logprob_vrai": round(lv, 4), "logprob_faux": round(lf, 4),
                           "n_tokens_vrai": nv, "n_tokens_faux": nf})
        print(f"{nom} : vrai > inventé sur {gagne}/{len(PAIRES)} paires")

    Path("resultats").mkdir(exist_ok=True)
    with open("resultats/vrai_faux.jsonl", "w", encoding="utf-8") as h:
        for l in lignes:
            h.write(json.dumps(l, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
