"""Lot 2 — Comparaison de deux tokenizers ouverts sur trois types de textes.

Usage :
    python src/verifdoc/tokenisation.py
Sortie : resultats/tokenisation.json (et tableau à l'écran)

Textes :
  - doc_anglais  : champs `doc` des entrées API du corpus (hors guide)
  - questions_fr : champ `question` de data/questions.jsonl
  - code         : data/ppl/code.txt (code Python : exemples >>> du corpus + tests du dépôt sortedcontainers)
Mesures : tokens, tokens/mot, tokens/caractère ; découpages commentés ; coût d'un prompt RAG à 5 passages.
"""
import json
import statistics
from pathlib import Path

from transformers import AutoConfig, AutoTokenizer

MODELES = ["Qwen/Qwen3-0.6B", "HuggingFaceTB/SmolLM2-135M"]
EXEMPLES = ["bisect_key_left", "SortedKeyList", "irange_key(min_key=None, max_key=None)",
            "peekitem", "Runtime complexity: `O(log(n))`", "Que se passe-t-il si la valeur est absente ?"]
SYSTEME_RAG = ("Tu es un assistant de documentation de la bibliothèque Python sortedcontainers. Réponds en "
               "français en citant les sources numérotées entre crochets. Si la documentation ne contient pas "
               "ce qui est demandé, réponds que cela n'existe pas.")


def lire_jsonl(p):
    return [json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines() if l.strip()]


def main():
    corpus = lire_jsonl("data/corpus/sortedcontainers.jsonl")
    questions = lire_jsonl("data/questions.jsonl")
    api = [e for e in corpus if e["type"] != "guide"]
    textes = {
        "doc_anglais": "\n\n".join(e["doc"] for e in api),
        "questions_fr": "\n".join(q["question"] for q in questions),
        "code": Path("data/ppl/code.txt").read_text(encoding="utf-8"),
    }
    res = {"textes": {c: {"mots": len(t.split()), "caracteres": len(t)} for c, t in textes.items()},
           "modeles": {}}

    for nom in MODELES:
        tok = AutoTokenizer.from_pretrained(nom)
        cfg = AutoConfig.from_pretrained(nom)
        r = {"vocabulaire": len(tok), "fenetre_contexte": cfg.max_position_embeddings, "categories": {}, "decoupages": {}}
        for cat, t in textes.items():
            n = len(tok.encode(t, add_special_tokens=False))
            r["categories"][cat] = {"tokens": n, "tokens_par_mot": round(n / len(t.split()), 3),
                                    "tokens_par_caractere": round(n / len(t), 4)}
        for ex in EXEMPLES:
            r["decoupages"][ex] = tok.tokenize(ex)

        # coût d'un prompt RAG à 5 passages : un passage = une entrée du corpus (découpage par symbole)
        tailles = sorted(len(tok.encode(f"[{e['id']}#0] {e['doc']}", add_special_tokens=False)) for e in corpus)
        q_moy = statistics.mean(len(tok.encode(q["question"], add_special_tokens=False)) for q in questions)
        n_sys = len(tok.encode(SYSTEME_RAG, add_special_tokens=False))
        moyen = n_sys + q_moy + 5 * statistics.mean(tailles)
        pire = n_sys + q_moy + sum(tailles[-5:])
        r["prompt_rag_5_passages"] = {
            "systeme": n_sys, "question_moyenne": round(q_moy, 1),
            "passage_moyen": round(statistics.mean(tailles), 1), "passage_median": statistics.median(tailles),
            "passage_max": tailles[-1], "total_moyen": round(moyen), "total_pire_cas": pire,
            "part_fenetre_moyen": round(moyen / cfg.max_position_embeddings, 4),
            "part_fenetre_pire": round(pire / cfg.max_position_embeddings, 4),
            "part_4096_moyen": round(moyen / 4096, 3), "part_4096_pire": round(pire / 4096, 3)}
        res["modeles"][nom] = r

    Path("resultats").mkdir(exist_ok=True)
    Path("resultats/tokenisation.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    print("| modèle | texte | mots | tokens | tokens/mot | tokens/caractère |\n|---|---|---|---|---|---|")
    for nom, r in res["modeles"].items():
        for cat, m in r["categories"].items():
            print(f"| {nom} | {cat} | {res['textes'][cat]['mots']} | {m['tokens']} | {m['tokens_par_mot']} | {m['tokens_par_caractere']} |")
    for nom, r in res["modeles"].items():
        print(f"\n{nom} (vocabulaire {r['vocabulaire']}, fenêtre {r['fenetre_contexte']})")
        for ex, d in r["decoupages"].items():
            print(f"  {ex!r:45} -> {d}")
        print("  prompt RAG 5 passages :", r["prompt_rag_5_passages"])


if __name__ == "__main__":
    main()
