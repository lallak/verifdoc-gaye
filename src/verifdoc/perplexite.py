"""Lot 2 — Perplexité d'un petit modèle causal sur trois catégories de textes.

Usage :
    python src/verifdoc/perplexite.py [--modele HuggingFaceTB/SmolLM2-135M] [--taille 512]
Entrées : data/ppl/{docstrings,code,francais}.txt (voir preparer_ppl.py)
Sorties :
  - resultats/ppl.jsonl : une ligne par bloc de texte (modele, categorie, bloc, nb_tokens, somme_logprob),
    lue par `python evaluer.py ppl resultats/ppl.jsonl` ;
  - resultats/ppl_calcul_main.json : probabilités de 3 tokens consécutifs, pour refaire le calcul à la main.

Le texte est découpé en blocs indépendants de `taille` tokens ; dans chaque bloc, le premier token n'est pas
prédit (pas de contexte), donc nb_tokens = taille du bloc - 1. Log naturel.
"""
import argparse
import json
import math
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

CATEGORIES = ["docstrings", "code", "francais"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modele", default="HuggingFaceTB/SmolLM2-135M")
    ap.add_argument("--taille", type=int, default=512)
    a = ap.parse_args()

    torch.manual_seed(0)
    tok = AutoTokenizer.from_pretrained(a.modele)
    mod = AutoModelForCausalLM.from_pretrained(a.modele, torch_dtype=torch.float32).eval()

    lignes, calcul_main = [], None
    for cat in CATEGORIES:
        ids = tok(Path(f"data/ppl/{cat}.txt").read_text(encoding="utf-8"), return_tensors="pt").input_ids[0]
        somme_cat, n_cat = 0.0, 0
        for b, i in enumerate(range(0, len(ids), a.taille)):
            bloc = ids[i:i + a.taille].unsqueeze(0)
            if bloc.shape[1] < 2:
                continue
            with torch.no_grad():
                logits = mod(bloc).logits[0, :-1]
            lp = torch.log_softmax(logits.float(), -1).gather(1, bloc[0, 1:].unsqueeze(1)).squeeze(1)
            lignes.append({"modele": a.modele, "categorie": cat, "bloc": b,
                           "nb_tokens": int(lp.numel()), "somme_logprob": float(lp.sum())})
            somme_cat += float(lp.sum())
            n_cat += int(lp.numel())
            if cat == "docstrings" and b == 0:
                # 3 tokens consécutifs prédits (positions 1 à 3 du premier bloc)
                calcul_main = {
                    "modele": a.modele, "categorie": cat,
                    "contexte": tok.decode(bloc[0, :1]),
                    "tokens": [{"token": tok.decode(bloc[0, k + 1]), "logprob": float(lp[k]),
                                "probabilite": math.exp(float(lp[k]))} for k in range(3)]}
                lps = [t["logprob"] for t in calcul_main["tokens"]]
                calcul_main["perplexite_3_tokens"] = math.exp(-sum(lps) / 3)
        print(f"{cat:11} tokens prédits={n_cat:6}  NLL moy.={-somme_cat / n_cat:.3f}  perplexité={math.exp(-somme_cat / n_cat):.2f}")

    Path("resultats").mkdir(exist_ok=True)
    with open("resultats/ppl.jsonl", "w", encoding="utf-8") as h:
        for l in lignes:
            h.write(json.dumps(l, ensure_ascii=False) + "\n")
    Path("resultats/ppl_calcul_main.json").write_text(json.dumps(calcul_main, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(calcul_main, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
