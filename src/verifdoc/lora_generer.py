"""Lot 3 — Régénère les sorties du LoRA déjà entraîné (sans réentraîner), avec une autre limite de tokens.

Usage :
    python src/verifdoc/lora_generer.py --max-new 512
Charge SmolLM2-360M-Instruct + l'adaptateur de sorties_lora/smollm2-360m-verifdoc, génère sur
data/lora/test.jsonl et ajoute les sorties à resultats/format.jsonl (config smollm2-360m_lora_<max-new>).
Sert à vérifier si les JSON invalides venaient de la troncature à 256 tokens.
"""
import argparse
import sys
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

sys.path.insert(0, str(Path(__file__).parent))
from lora import MODELE, generer, lire_jsonl  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-new", type=int, default=512)
    ap.add_argument("--adaptateur", default="sorties_lora/smollm2-360m-verifdoc")
    a = ap.parse_args()
    torch.manual_seed(0)
    tok = AutoTokenizer.from_pretrained(MODELE)
    mod = PeftModel.from_pretrained(AutoModelForCausalLM.from_pretrained(MODELE, dtype=torch.float32), a.adaptateur)
    generer(mod, tok, lire_jsonl("data/lora/test.jsonl"), f"smollm2-360m_lora_{a.max_new}", a.max_new,
            Path("resultats/format.jsonl"))


if __name__ == "__main__":
    main()
