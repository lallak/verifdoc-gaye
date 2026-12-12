"""Lot 4 — Deux découpages du corpus en passages (chunks).

Usage :
    python src/verifdoc/decoupage.py                      # symbole + fenêtre de 200 tokens
    python src/verifdoc/decoupage.py --tailles 100 200 300 500   # fenêtres de l'expérience de paramètre
Sorties (data/index/, ignoré par git, se régénère en quelques secondes) :
  - chunks_symbole.jsonl      : une entrée du corpus = un passage ; au-delà de --max-symbole tokens,
                                coupé aux limites de paragraphe en <symbole>#0, #1… ;
  - chunks_fenetre<N>.jsonl   : corpus mis bout à bout, fenêtres de N tokens avec 25 % de chevauchement ;
                                symbole d'une fenêtre = entrée du corpus qui y occupe le plus de tokens.
Chaque passage : {id, symbole, texte}. `symbole` est ce que compare evaluer.py aux preuves des questions.
Tokens comptés avec le tokenizer de Qwen3 (celui du modèle de génération).
"""
import argparse
import json
from collections import Counter
from pathlib import Path

from transformers import AutoTokenizer

CORPUS = Path("data/corpus/sortedcontainers.jsonl")
DOSSIER = Path("data/index")


def texte_entree(e):
    """En-tête (nom court + signature) puis docstring : le nom aide BM25 comme le dense."""
    nom = e["id"].replace("sortedcontainers.", "")
    return f"{nom}{e['signature']}\n{e['doc']}" if e["signature"] else f"{nom}\n{e['doc']}"


def par_symbole(corpus, tok, max_tokens):
    chunks = []
    for e in corpus:
        paragraphes = texte_entree(e).split("\n\n")
        morceaux, courant = [], ""
        for p in paragraphes:
            essai = f"{courant}\n\n{p}" if courant else p
            if courant and len(tok.encode(essai)) > max_tokens:
                morceaux.append(courant)
                courant = p
            else:
                courant = essai
        morceaux.append(courant)
        for n, m in enumerate(morceaux):
            chunks.append({"id": f"{e['id']}#{n}", "symbole": e["id"], "texte": m})
    return chunks


def par_fenetre(corpus, tok, taille, chevauchement):
    ids, proprietaire = [], []
    for e in corpus:
        t = tok.encode(texte_entree(e) + "\n\n")
        ids += t
        proprietaire += [e["id"]] * len(t)
    pas = taille - chevauchement
    chunks = []
    for n, debut in enumerate(range(0, max(1, len(ids) - chevauchement), pas)):
        fin = min(debut + taille, len(ids))
        symbole = Counter(proprietaire[debut:fin]).most_common(1)[0][0]
        chunks.append({"id": f"{symbole}#w{taille}-{n}", "symbole": symbole, "texte": tok.decode(ids[debut:fin])})
    return chunks


def ecrire(chunks, nom, tok):
    DOSSIER.mkdir(parents=True, exist_ok=True)
    with open(DOSSIER / nom, "w", encoding="utf-8") as h:
        for c in chunks:
            h.write(json.dumps(c, ensure_ascii=False) + "\n")
    tailles = sorted(len(tok.encode(c["texte"])) for c in chunks)
    print(f"{nom:24} {len(chunks):4} passages, tokens médian {tailles[len(tailles) // 2]}, max {tailles[-1]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-symbole", type=int, default=300)
    ap.add_argument("--tailles", type=int, nargs="+", default=[200])
    a = ap.parse_args()
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-0.6B")
    corpus = [json.loads(l) for l in CORPUS.read_text(encoding="utf-8").splitlines() if l.strip()]
    ecrire(par_symbole(corpus, tok, a.max_symbole), "chunks_symbole.jsonl", tok)
    for n in a.tailles:
        ecrire(par_fenetre(corpus, tok, n, n // 4), f"chunks_fenetre{n}.jsonl", tok)


if __name__ == "__main__":
    main()
