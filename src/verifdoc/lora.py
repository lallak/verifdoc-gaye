"""Lot 3 — Adaptation LoRA de SmolLM2-360M-Instruct pour répondre toujours en JSON {reponse, symboles, code}.

Usage (CPU, environ 1 h sur la machine du README) :
    python src/verifdoc/lora.py
    python src/verifdoc/lora.py --epochs 3 --r 8 --alpha 16 --lr 2e-4

Étapes :
  1. génération AVANT adaptation sur data/lora/test.jsonl  -> resultats/format.jsonl (config smollm2-360m_base)
  2. entraînement LoRA (peft + boucle PyTorch), perte calculée sur la réponse de l'assistant seulement ;
     10 % de data/lora/train.jsonl réservés à la validation ; pertes -> resultats/lora_pertes.jsonl
  3. génération APRÈS adaptation                          -> resultats/format.jsonl (config smollm2-360m_lora)
  4. synthèse (paramètres comptés à la main et par peft, pertes, durées) -> resultats/lora.json
Les sorties sont écrites au fil de l'eau : relancer le script reprend la génération là où elle s'est arrêtée
(l'entraînement, lui, repart du début).
Puis : python evaluer.py format resultats/format.jsonl --bib sortedcontainers

L'adaptateur est enregistré dans sorties_lora/ (ignoré par git, jamais versionné).
"""
import argparse
import json
import math
import os
import random
import time
from pathlib import Path

import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer

MODELE = "HuggingFaceTB/SmolLM2-360M-Instruct"
CIBLES = ["q_proj", "v_proj"]


def lire_jsonl(p):
    return [json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines() if l.strip()]


def encoder(tok, messages, max_len):
    """input_ids et labels ; les tokens du prompt (system + user + début de tour assistant) sont masqués (-100)."""
    prompt = tok.apply_chat_template(messages[:-1], tokenize=False, add_generation_prompt=True)
    complet = tok.apply_chat_template(messages, tokenize=False)
    assert complet.startswith(prompt), "le gabarit de conversation ne prolonge pas le prompt"
    ids_p = tok(prompt, add_special_tokens=False).input_ids
    ids = tok(complet, add_special_tokens=False).input_ids[:max_len]
    labels = [-100] * min(len(ids_p), len(ids)) + ids[len(ids_p):]
    return torch.tensor([ids]), torch.tensor([labels[:len(ids)]])


def perte_moyenne(mod, donnees):
    mod.eval()
    s, n = 0.0, 0
    with torch.no_grad():
        for ids, lab in donnees:
            out = mod(input_ids=ids, labels=lab)
            k = int((lab[0, 1:] != -100).sum())
            s += float(out.loss) * k
            n += k
    mod.train()
    return s / n


def generer(mod, tok, exemples, config, max_new, fichier):
    """Génère et AJOUTE chaque sortie à `fichier` au fil de l'eau ; saute les exemples déjà présents (reprise)."""
    deja = {(l["id"], l["config"]) for l in lire_jsonl(fichier)} if Path(fichier).exists() else set()
    mod.eval()
    with open(fichier, "a", encoding="utf-8") as h:
        for i, ex in enumerate(exemples):
            if (ex["id"], config) in deja:
                continue
            prompt = tok.apply_chat_template(ex["messages"][:2], tokenize=False, add_generation_prompt=True)
            ids = tok(prompt, return_tensors="pt", add_special_tokens=False).input_ids
            debut = time.time()
            with torch.no_grad():
                sortie = mod.generate(ids, max_new_tokens=max_new, do_sample=False, pad_token_id=tok.eos_token_id)
            texte = tok.decode(sortie[0, ids.shape[1]:], skip_special_tokens=True).strip()
            h.write(json.dumps({"id": ex["id"], "config": config, "sortie": texte,
                                "latence_s": round(time.time() - debut, 2)}, ensure_ascii=False) + "\n")
            h.flush()
            print(f"  {config} {i + 1}/{len(exemples)}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--r", type=int, default=8)
    ap.add_argument("--alpha", type=int, default=16)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--accumulation", type=int, default=4, help="exemples par pas d'optimisation")
    ap.add_argument("--max-len", type=int, default=1024)
    ap.add_argument("--part-val", type=float, default=0.1)
    ap.add_argument("--eval-tous", type=int, default=15, help="pas d'optimisation entre deux pertes de validation")
    ap.add_argument("--max-new", type=int, default=256)
    ap.add_argument("--dossier", default="resultats", help="dossier des sorties (autre dossier pour un essai)")
    ap.add_argument("--limite", type=int, default=0, help="essai rapide : n exemples seulement")
    a = ap.parse_args()
    R = Path(a.dossier)

    random.seed(0)
    torch.manual_seed(0)
    torch.set_num_threads(os.cpu_count())
    R.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    tok = AutoTokenizer.from_pretrained(MODELE)
    mod = AutoModelForCausalLM.from_pretrained(MODELE, dtype=torch.float32)
    cfg = mod.config
    test = lire_jsonl("data/lora/test.jsonl")[:a.limite or None]

    # 1. avant adaptation
    print("Génération avant adaptation", flush=True)
    generer(mod, tok, test, "smollm2-360m_base", a.max_new, R / "format.jsonl")
    t_avant = time.time() - t0

    # 2. LoRA : paramètres entraînables, à la main puis par peft
    d, d_kv = cfg.hidden_size, cfg.num_key_value_heads * (cfg.hidden_size // cfg.num_attention_heads)
    par_couche = {"q_proj": a.r * (d + d), "v_proj": a.r * (d + d_kv)}
    a_la_main = cfg.num_hidden_layers * sum(par_couche.values())
    mod = get_peft_model(mod, LoraConfig(r=a.r, lora_alpha=a.alpha, lora_dropout=0.05,
                                         target_modules=CIBLES, task_type="CAUSAL_LM"))
    entrainables = sum(p.numel() for p in mod.parameters() if p.requires_grad)
    total = sum(p.numel() for p in mod.parameters())
    print(f"Paramètres entraînables : à la main {a_la_main}, peft {entrainables} ({entrainables / total:.4%} de {total})", flush=True)
    mod.print_trainable_parameters()

    exemples = lire_jsonl("data/lora/train.jsonl")[:a.limite * 3 or None]
    random.shuffle(exemples)
    n_val = round(len(exemples) * a.part_val)
    val = [encoder(tok, e["messages"], a.max_len) for e in exemples[:n_val]]
    train = [encoder(tok, e["messages"], a.max_len) for e in exemples[n_val:]]
    pas_total = a.epochs * math.ceil(len(train) / a.accumulation)
    opt = torch.optim.AdamW([p for p in mod.parameters() if p.requires_grad], lr=a.lr, weight_decay=0.0)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: 1 - s / pas_total)

    pertes = []
    pas = 0
    v = perte_moyenne(mod, val)
    pertes.append({"pas": 0, "epoque": 0.0, "perte_validation": v})
    f_pertes = open(R / "lora_pertes.jsonl", "w", encoding="utf-8")  # écrit à chaque pas
    f_pertes.write(json.dumps(pertes[0]) + "\n")
    print(f"pas 0  validation {v:.4f}", flush=True)
    mod.train()
    t_train = time.time()
    for ep in range(a.epochs):
        random.shuffle(train)
        for i in range(0, len(train), a.accumulation):
            lot = train[i:i + a.accumulation]
            somme = 0.0
            for ids, lab in lot:
                loss = mod(input_ids=ids, labels=lab).loss / len(lot)
                loss.backward()
                somme += float(loss)
            torch.nn.utils.clip_grad_norm_([p for p in mod.parameters() if p.requires_grad], 1.0)
            opt.step()
            sched.step()
            opt.zero_grad()
            pas += 1
            ligne = {"pas": pas, "epoque": round(ep + (i + len(lot)) / len(train), 3), "perte_entrainement": somme}
            if pas % a.eval_tous == 0 or i + a.accumulation >= len(train):
                ligne["perte_validation"] = perte_moyenne(mod, val)
            pertes.append(ligne)
            f_pertes.write(json.dumps(ligne) + "\n")
            f_pertes.flush()
            print(f"pas {pas}/{pas_total}  entraînement {somme:.4f}" +
                  (f"  validation {ligne['perte_validation']:.4f}" if "perte_validation" in ligne else ""), flush=True)
    duree_train = time.time() - t_train
    f_pertes.close()
    mod.save_pretrained(Path("sorties_lora") / ("essai" if a.limite else "smollm2-360m-verifdoc"))

    # 3. après adaptation
    print("Génération après adaptation", flush=True)
    generer(mod, tok, test, "smollm2-360m_lora", a.max_new, R / "format.jsonl")

    # 4. synthèse
    synthese = {
        "modele": MODELE, "cibles": CIBLES, "r": a.r, "alpha": a.alpha, "dropout": 0.05, "lr": a.lr,
        "epoques": a.epochs, "exemples_par_pas": a.accumulation, "pas": pas_total,
        "exemples_entrainement": len(train), "exemples_validation": len(val), "exemples_test": len(test),
        "dimensions": {"hidden_size": d, "d_kv": d_kv, "couches": cfg.num_hidden_layers},
        "parametres_par_couche_a_la_main": par_couche, "parametres_entrainables_a_la_main": a_la_main,
        "parametres_entrainables_peft": entrainables, "parametres_total": total,
        "perte_validation_initiale": pertes[0]["perte_validation"],
        "perte_validation_finale": [l for l in pertes if "perte_validation" in l][-1]["perte_validation"],
        "duree_generation_avant_s": round(t_avant), "duree_entrainement_s": round(duree_train),
        "duree_totale_s": round(time.time() - t0),
    }
    (R / "lora.json").write_text(json.dumps(synthese, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(synthese, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
