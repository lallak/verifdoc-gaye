"""Figures du rapport, régénérées à partir de resultats/ (sans relancer d'expérience).

Usage :
    python src/verifdoc/figures.py
Sorties (figures/) :
  - decodage_passk.png : pass@1 et pass@5 selon la température (resultats/decodage.jsonl) ;
  - lora_pertes.png    : pertes d'entraînement et de validation du LoRA (resultats/lora_pertes.jsonl).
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
from evaluer import pass_at_k  # noqa: E402

BLEU, ORANGE = "#257de0", "#f47230"          # emplacements 1 et 2 de la palette catégorielle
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
    ax.annotate(f"{val[0][1]:.3f}", val[0], xytext=(8, 0), textcoords="offset points",
                va="center", color=TEXTE, fontsize=8)
    ax.set_title("LoRA sur SmolLM2-360M-Instruct : perte (entropie croisée, réponse seule)",
                 loc="left", color=TEXTE, fontsize=11)
    ax.set_xlabel("époque", color=TEXTE_2, fontsize=9)
    ax.set_ylabel("perte (nats/token)", color=TEXTE_2, fontsize=9)
    ax.set_ylim(bottom=0)
    ax.legend(frameon=False, fontsize=9, labelcolor=TEXTE)
    fig.tight_layout()
    fig.savefig(DOSSIER / "lora_pertes.png")
    plt.close(fig)
    print("figures/lora_pertes.png : validation", round(val[0][1], 3), "->", round(val[-1][1], 3))


if __name__ == "__main__":
    DOSSIER.mkdir(exist_ok=True)
    figure_decodage()
    figure_lora()
