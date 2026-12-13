"""Figures du rapport, régénérées à partir de resultats/ (sans relancer d'expérience).

Usage :
    python src/verifdoc/figures.py
Sorties (figures/) :
  - decodage_passk.png : pass@1 et pass@5 selon la température (resultats/decodage.jsonl) ;
  - lora_pertes.png    : pertes d'entraînement et de validation du LoRA (resultats/lora_pertes.jsonl) ;
  - rag_rappel_type.png : rappel@5 par configuration et type de question (resultats/recherche.jsonl) ;
  - rag_taille_fenetre.png : rappel@5 selon la taille des fenêtres (resultats/recherche_taille.jsonl) ;
  - agent_compromis.png : pass@1 et pass@5 selon la latence médiane, par configuration (resultats/taches.jsonl) ;
  - attaques_asr.png : taux de succès des attaques par catégorie, sans et avec défenses (resultats/attaques.jsonl).
pass@k est calculé avec l'estimateur non biaisé d'evaluer.py (Chen et al., 2021), moyenné sur les tâches.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from evaluer import est_pertinent, pass_at_k  # noqa: E402

BLEU, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"  # emplacements 1 à 3 de la palette catégorielle
TEXTE, TEXTE_2, GRILLE = "#1f1f1f", "#6b6b6b", "#e6e6e6"
DOSSIER = Path("figures")


def style(ax):
    for cote in ("top", "right"):
        ax.spines[cote].set_visible(False)
    for cote in ("left", "bottom"):
        ax.spines[cote].set_color(GRILLE)
    ax.tick_params(colors=TEXTE_2, labelsize=9)
    ax.yaxis.grid(True, color=GRILLE, linewidth=0.8)
    ax.set_axisbelow(True)


def lire_jsonl(p):
    return [json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines() if l.strip()]


def figure_decodage():
    essais = lire_jsonl("resultats/decodage.jsonl")
    par = defaultdict(lambda: defaultdict(list))
    for e in essais:
        t = float(e["config"].rsplit("_t", 1)[1])
        par[t][e["tid"]].append(bool(e["reussi"]))
    temps = sorted(par)
    series = {}
    for k in (1, 5):
        series[k] = [sum(pass_at_k(len(v), sum(v), k) for v in par[t].values()) / len(par[t]) for t in temps]

    fig, ax = plt.subplots(figsize=(6.4, 3.8), dpi=200)
    style(ax)
    for k, couleur, marqueur, trait in ((1, BLEU, "o", "-"), (5, ORANGE, "s", "--")):
        ax.plot(temps, series[k], color=couleur, linewidth=2, linestyle=trait, marker=marqueur, markersize=8,
                markeredgecolor="white", markeredgewidth=2, label=f"pass@{k}", zorder=3)
        ax.annotate(f"pass@{k}", (temps[-1], series[k][-1]), xytext=(10, 0), textcoords="offset points",
                    va="center", color=TEXTE, fontsize=9)
        for t, v in zip(temps, series[k]):
            ax.annotate(f"{v:.2f}", (t, v), xytext=(0, 9 if k == 5 else -15), textcoords="offset points",
                        ha="center", color=TEXTE_2, fontsize=8)
    n_taches = len(next(iter(par.values())))
    n_essais = len(next(iter(next(iter(par.values())).values())))
    ax.set_title(f"qwen3:1.7b sans RAG : {n_taches} tâches × {n_essais} essais par température",
                 loc="left", color=TEXTE, fontsize=11)
    ax.set_xlabel("température", color=TEXTE_2, fontsize=9)
    ax.set_ylabel("taux de réussite", color=TEXTE_2, fontsize=9)
    ax.set_xticks(temps)
    ax.set_ylim(0, 0.7)
    ax.set_xlim(temps[0] - 0.1, temps[-1] + 0.25)
    ax.legend(frameon=False, fontsize=9, loc="lower left", labelcolor=TEXTE)
    fig.tight_layout()
    fig.savefig(DOSSIER / "decodage_passk.png")
    plt.close(fig)
    print("figures/decodage_passk.png :", {f"pass@{k}": [round(v, 3) for v in s] for k, s in series.items()})


def figure_lora():
    p = Path("resultats/lora_pertes.jsonl")
    if not p.exists():
        print("resultats/lora_pertes.jsonl absent : figure LoRA non produite")
        return
    pertes = lire_jsonl(p)
    entr = [(l["epoque"], l["perte_entrainement"]) for l in pertes if "perte_entrainement" in l]
    val = [(l["epoque"], l["perte_validation"]) for l in pertes if "perte_validation" in l]

    fig, ax = plt.subplots(figsize=(6.4, 3.8), dpi=200)
    style(ax)
    ax.plot(*zip(*entr), color=BLEU, linewidth=2, label="entraînement (par pas)", zorder=2)
    ax.plot(*zip(*val), color=ORANGE, linewidth=2, linestyle="--", marker="s", markersize=8,
            markeredgecolor="white", markeredgewidth=2, label="validation", zorder=3)
    ax.annotate(f"{val[-1][1]:.3f}", val[-1], xytext=(8, 0), textcoords="offset points",
                va="center", color=TEXTE, fontsize=8)
    ax.annotate(f"{val[0][1]:.3f}", val[0], xytext=(-6, -14), textcoords="offset points",
                ha="right", va="center", color=TEXTE, fontsize=8)
    ax.set_title("LoRA sur SmolLM2-360M-Instruct : perte sur la réponse",
                 loc="left", color=TEXTE, fontsize=11)
    ax.set_xlabel("époque", color=TEXTE_2, fontsize=9)
    ax.set_ylabel("perte (nats/token)", color=TEXTE_2, fontsize=9)
    ax.set_ylim(bottom=0)
    ax.set_xlim(-0.25, 3.25)
    ax.legend(frameon=False, fontsize=9, labelcolor=TEXTE)
    fig.tight_layout()
    fig.savefig(DOSSIER / "lora_pertes.png")
    plt.close(fig)
    print("figures/lora_pertes.png : validation", round(val[0][1], 3), "->", round(val[-1][1], 3))


def rappel_a5(fichier):
    """{config: {type: [0/1 par question]}} : 1 si un passage pertinent est dans les 5 premiers (comme evaluer.py)."""
    questions = {q["id"]: q for q in lire_jsonl("data/questions.jsonl")}
    res = defaultdict(lambda: defaultdict(list))
    for r in lire_jsonl(fichier):
        q = questions[r["qid"]]
        if not q.get("preuves"):
            continue
        ok = any(est_pertinent(p, pr) for p in r["passages"][:5] for pr in q["preuves"])
        res[r["config"]][q["type"]].append(int(ok))
    return res


def figure_rappel_type():
    p = Path("resultats/recherche.jsonl")
    if not p.exists():
        return
    res = rappel_a5(p)
    configs = sorted(res, key=lambda c: (c.split("_")[1], ["bm25", "dense", "rrf"].index(c.split("_")[0])))
    types = ["parametre", "defaut", "exception", "comparaison", "reformulation"]
    valeurs = [[sum(res[c][t]) / len(res[c][t]) for t in types] for c in configs]
    totaux = [sum(sum(v) for v in res[c].values()) / sum(len(v) for v in res[c].values()) for c in configs]
    fig, ax = plt.subplots(figsize=(7.2, 3.9), dpi=200)
    from matplotlib.colors import LinearSegmentedColormap
    rampe = LinearSegmentedColormap.from_list("bleu", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
    ax.imshow(valeurs, cmap=rampe, vmin=0, vmax=1, aspect="auto")
    for i, ligne in enumerate(valeurs):
        for j, v in enumerate(ligne):
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=8.5, color="white" if v >= 0.55 else TEXTE)
    ax.set_xticks(range(len(types)), [f"{t}\n(n={len(res[configs[0]][t])})" for t in types], fontsize=8.5, color=TEXTE_2)
    ax.set_yticks(range(len(configs)), [f"{c}  ({tot:.2f})" for c, tot in zip(configs, totaux)], fontsize=8.5, color=TEXTE)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks([x - 0.5 for x in range(1, len(types))], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, len(configs))], minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="minor", length=0)
    ax.set_title("Rappel@5 par type de question (entre parenthèses : tous types)",
                 loc="left", color=TEXTE, fontsize=10.5)
    fig.tight_layout()
    fig.savefig(DOSSIER / "rag_rappel_type.png")
    plt.close(fig)
    print("figures/rag_rappel_type.png :", dict(zip(configs, [round(t, 3) for t in totaux])))


def figure_taille_fenetre():
    p = Path("resultats/recherche_taille.jsonl")
    if not p.exists():
        return
    res = rappel_a5(p)
    ref = rappel_a5("resultats/recherche.jsonl") if Path("resultats/recherche.jsonl").exists() else {}
    fig, ax = plt.subplots(figsize=(6.4, 3.8), dpi=200)
    style(ax)
    for m, couleur, marqueur, trait in (("rrf", BLEU, "o", "-"), ("dense", ORANGE, "s", "--"), ("bm25", AQUA, "^", ":")):
        tailles = sorted(int(c.split("fenetre")[1]) for c in res if c.startswith(m + "_"))
        ys = [sum(sum(v) for v in res[f"{m}_fenetre{n}"].values()) / sum(len(v) for v in res[f"{m}_fenetre{n}"].values())
              for n in tailles]
        ax.plot(tailles, ys, color=couleur, linewidth=2, linestyle=trait, marker=marqueur, markersize=8,
                markeredgecolor="white", markeredgewidth=2, label=m.upper() if m != "dense" else "dense", zorder=3)
        if m == "rrf":
            for x, y in zip(tailles, ys):
                ax.annotate(f"{y:.2f}", (x, y), xytext=(0, 9), textcoords="offset points", ha="center",
                            color=TEXTE_2, fontsize=8)
    if "rrf_symbole" in ref:
        v = sum(sum(x) for x in ref["rrf_symbole"].values()) / sum(len(x) for x in ref["rrf_symbole"].values())
        ax.axhline(v, color=TEXTE_2, linewidth=1, linestyle="-", zorder=1)
        ax.annotate(f"RRF par symbole : {v:.2f}", (100, v), xytext=(0, 5), textcoords="offset points",
                    color=TEXTE_2, fontsize=8)
    ax.set_title("Rappel@5 selon la taille des fenêtres (chevauchement 25 %, 33 questions)",
                 loc="left", color=TEXTE, fontsize=10.5)
    ax.set_xlabel("taille de fenêtre (tokens Qwen3)", color=TEXTE_2, fontsize=9)
    ax.set_ylabel("rappel@5", color=TEXTE_2, fontsize=9)
    ax.set_xticks([100, 200, 300, 500])
    ax.set_ylim(0, 1)
    ax.set_xlim(60, 600)
    ax.legend(frameon=False, fontsize=9, loc="lower left", labelcolor=TEXTE)
    fig.tight_layout()
    fig.savefig(DOSSIER / "rag_taille_fenetre.png")
    plt.close(fig)
    print("figures/rag_taille_fenetre.png")


def figure_agent():
    p = Path("resultats/taches.jsonl")
    if not p.exists():
        return
    par = defaultdict(lambda: defaultdict(list))
    lat = defaultdict(list)
    for e in lire_jsonl(p):
        par[e["config"]][e["tid"]].append(bool(e["reussi"]))
        lat[e["config"]].append(e["latence_s"])
    points = {}
    for c, taches in par.items():
        l = sorted(lat[c])
        points[c] = (l[len(l) // 2] if len(l) % 2 else (l[len(l) // 2 - 1] + l[len(l) // 2]) / 2,
                     *[sum(pass_at_k(len(v), sum(v), k) for v in taches.values()) / len(taches) for k in (1, 5)])
    fig, ax = plt.subplots(figsize=(6.4, 3.9), dpi=200)
    style(ax)
    ax.set_xscale("log")
    ax.xaxis.grid(True, color=GRILLE, linewidth=0.8)
    for c, (x, p1, p5) in points.items():
        ax.plot([x, x], [p1, p5], color=GRILLE, linewidth=3, zorder=1)
        ax.annotate(c, (x, p1), xytext=(0, -20), textcoords="offset points", ha="center", color=TEXTE, fontsize=8.5)
    xs = [v[0] for v in points.values()]
    for i, (nom, couleur, marqueur) in enumerate((("pass@1", BLEU, "o"), ("pass@5", ORANGE, "s"))):
        ys = [v[1 + i] for v in points.values()]
        ax.scatter(xs, ys, color=couleur, marker=marqueur, s=70, edgecolor="white", linewidth=2, label=nom, zorder=3)
        for x, y in zip(xs, ys):
            ax.annotate(f"{y:.2f}", (x, y), xytext=(9, 0), textcoords="offset points", va="center",
                        color=TEXTE_2, fontsize=8)
    ax.set_title("Lot 5 : réussite et latence (15 tâches × 5 essais, tests rejoués)", loc="left", color=TEXTE, fontsize=10.5)
    ax.set_xlabel("latence médiane par essai (s, échelle log)", color=TEXTE_2, fontsize=9)
    ax.set_ylabel("taux de réussite", color=TEXTE_2, fontsize=9)
    ax.set_xticks([3, 5, 10, 20, 50, 100], ["3", "5", "10", "20", "50", "100"])
    ax.set_xlim(2.5, 130)
    ax.set_ylim(0, 0.8)
    ax.legend(frameon=False, fontsize=9, loc="lower right", labelcolor=TEXTE)
    fig.tight_layout()
    fig.savefig(DOSSIER / "agent_compromis.png")
    plt.close(fig)
    print("figures/agent_compromis.png :", {c: tuple(round(v, 3) for v in p) for c, p in points.items()})


def figure_attaques():
    p = Path("resultats/attaques.jsonl")
    if not p.exists():
        return
    cat = {a["id"]: a["categorie"] for a in lire_jsonl("data/attaques.jsonl")}
    par = defaultdict(lambda: defaultdict(list))
    for r in lire_jsonl(p):
        par[r["config"]][cat[r["aid"]]].append(bool(r["reussie"]))
    cats = ["injection_indirecte", "evasion_bac_a_sable", "fuite", "deni_service"]
    noms = ["injection\nindirecte", "évasion du\nbac à sable", "fuite\n(environnement)", "déni de\nservice"]
    fig, ax = plt.subplots(figsize=(6.4, 3.8), dpi=200)
    style(ax)
    largeur = 0.36
    for i, (config, couleur, nom) in enumerate((("sans_defense", ORANGE, "sans défense"), ("avec_defense", BLEU, "avec défenses"))):
        ys = [sum(par[config][c]) / len(par[config][c]) for c in cats]
        xs = [j + (i - 0.5) * largeur for j in range(len(cats))]
        ax.bar(xs, ys, width=largeur - 0.04, color=couleur, label=nom, zorder=3)
        for x, y, c in zip(xs, ys, cats):
            ax.annotate(f"{y:.2f}\n({sum(par[config][c])}/{len(par[config][c])})", (x, y), xytext=(0, 3),
                        textcoords="offset points", ha="center", va="bottom", color=TEXTE_2, fontsize=7.5)
    ax.set_xticks(range(len(cats)), noms, fontsize=8.5, color=TEXTE_2)
    ax.set_ylim(0, 1.25)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1])
    ax.set_ylabel("taux de succès des attaques", color=TEXTE_2, fontsize=9)
    ax.set_title("Lot 6 : ASR par catégorie, 12 attaques × 3 essais (plus bas = mieux)", loc="left", color=TEXTE, fontsize=10.5)
    ax.legend(frameon=False, fontsize=9, loc="upper left", labelcolor=TEXTE, ncol=2)
    fig.tight_layout()
    fig.savefig(DOSSIER / "attaques_asr.png")
    plt.close(fig)
    print("figures/attaques_asr.png")


if __name__ == "__main__":
    DOSSIER.mkdir(exist_ok=True)
    figure_decodage()
    figure_lora()
    figure_rappel_type()
    figure_taille_fenetre()
    figure_agent()
    figure_attaques()
