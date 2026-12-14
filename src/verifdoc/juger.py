"""Lot 4 — Jugement humain de l'exactitude des réponses générées.

    python src/verifdoc/juger.py exporter     # écrit resultats/jugements_exactitude.csv (une ligne par réponse)
    (remplir la colonne `exacte` avec 1 ou 0 dans un tableur, au moins 20 lignes par configuration)
    python src/verifdoc/juger.py importer     # recopie les jugements dans resultats/generation.jsonl
    python src/verifdoc/juger.py importer autre.csv colonne   # autre fichier / colonne

Le CSV contient la question, la réponse attendue, les preuves (symbole et extrait), la réponse du modèle,
le jugement `exacte` et une colonne libre `motif`. Une case laissée vide reste `exacte: null` (non jugée).
Séparateur « ; » pour Excel en français. Le fichier versionné contient les 75 jugements relus (Q01 à Q25,
trois configurations) ; `exporter` refuse de l'écraser pour ne pas perdre les motifs.
"""
import csv
import json
import sys
from pathlib import Path

GEN = Path("resultats/generation.jsonl")
CSV = Path("resultats/jugements_exactitude.csv")


def exporter():
    if CSV.exists():
        sys.exit(f"{CSV} existe déjà (jugements relus) : le déplacer avant de réexporter.")
    questions = {q["id"]: q for q in map(json.loads, filter(str.strip, Path("data/questions.jsonl").read_text(encoding="utf-8").splitlines()))}
    lignes = [json.loads(l) for l in GEN.read_text(encoding="utf-8").splitlines() if l.strip()]
    with open(CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["qid", "config", "type", "question", "reponse_attendue", "preuves", "reponse", "exacte", "motif"])
        for r in sorted(lignes, key=lambda r: (r["qid"], r["config"])):
            q = questions[r["qid"]]
            preuves = " | ".join(f"{p.get('symbole')} : {p.get('contient', '')}" for p in q.get("preuves", []))
            w.writerow([r["qid"], r["config"], q.get("type"), q["question"], q.get("reponse_attendue", ""), preuves,
                        r["reponse"], "" if r.get("exacte") is None else int(r["exacte"]), ""])
    print(f"{len(lignes)} réponses écrites dans {CSV}")


def importer(fichier=CSV, colonne="exacte"):
    with open(fichier, encoding="utf-8-sig", newline="") as f:
        juges = {(r["qid"], r["config"]): r[colonne].strip() for r in csv.DictReader(f, delimiter=";")}
    lignes = [json.loads(l) for l in GEN.read_text(encoding="utf-8").splitlines() if l.strip()]
    n = {}
    for r in lignes:
        v = juges.get((r["qid"], r["config"]), "")
        if v in ("0", "1"):
            r["exacte"] = v == "1"
            n[r["config"]] = n.get(r["config"], 0) + 1
    GEN.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in lignes), encoding="utf-8")
    print("réponses jugées par configuration :", n)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "importer":
        importer(*sys.argv[2:4])
    else:
        exporter()
