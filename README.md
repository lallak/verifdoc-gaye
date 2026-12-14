# VérifDoc: a verifiable documentation assistant for `sortedcontainers`

*[Version française](README.fr.md)*

Lalla GAYE · Group 11 · "Large Language Models" course, ENSTA, 2026

## Project goal

Large language models (LLMs) can write code, but they readily **invent** functions that do not exist, get API
details wrong, and their code has to be executed to be checked, which puts the machine at risk. This project asks
a concrete question: **can a small, free model running on an ordinary laptop power a reliable documentation
assistant, and can we prove with numbers what makes it reliable or not?**

The case study is the Python library [`sortedcontainers`](https://grantjenks.com/docs/sortedcontainers/)
(always-sorted lists, dicts and sets). The assistant must:
- **answer questions about the API in French**, **citing** the documentation passages it relied on;
- **refuse** when the requested function does not exist, instead of making one up;
- **write code and check it** by running it;
- do all this **without endangering the machine**, even when the documentation itself is poisoned.

No model is trained from scratch. The work is the **engineering around the model** and, above all, its
**rigorous evaluation**. Every experiment starts from a hypothesis written *before* the measurement (see
[journal-decisions.md](journal-decisions.md), in French), every number can be regenerated with a command, and
negative results are kept.

### What was built
| Component | Content |
|---|---|
| Model analysis | tokenization compared across tokenizers (Qwen3 / SmolLM2), perplexity per text type, "real vs. invented API name" probe |
| Inference | effect of temperature on pass@1 / pass@5, Q4_K_M vs. Q8_0 quantization (throughput, memory recomputed by hand) |
| Adaptation | **LoRA** fine-tuning of SmolLM2-360M for structured JSON output (819,200 trained parameters, on CPU) |
| RAG | symbol-based vs. fixed-window chunking; **BM25**, **dense** (multilingual-e5) and **hybrid RRF** retrieval; generation with mandatory citations |
| Agent | qwen3:1.7b with **tool calling** (search, signature and member listing through introspection, code execution), bounded loop, saved trajectories |
| Security | **sandbox** (AST analysis, isolated subprocess, timeout, emptied environment, memory cap via a Windows Job Object); 12 attacks including 4 **indirect prompt injections**; success measured with canaries |
| Evaluation | 40 annotated questions, 15 coding tasks with unit tests, automatic replay of results, analysis of 25 real failures |

### Key results
qwen3:1.7b (Q4_K_M) on a laptop without a GPU:

| Question | Result |
|---|---|
| Does RAG help? | human-judged accuracy **0.20 → 0.72**, false refusals 0.73 → 0.21 (median latency 10.8 s) |
| Which retrieval? | hybrid RRF over symbol chunks: recall@5 **0.909**, vs. 0.697 for BM25 alone |
| Does a tool-using agent write better code? | **no**: pass@5 0.60, same as the bare model, and 11× slower |
| Do the defenses hold? | attack success rate **0.56 → 0**, for 6 ms extra per execution |
| Does 4-bit quantization hurt? | not measurably (pass@1 0.413 vs. 0.387), with 27% higher throughput |

### Takeaways
- **Retrieval quality drives answer quality**: when the right source is missing from the top 5 passages, the
  answer is wrong.
- **An agent loop does not make up for a model that is too small**: the model sees its errors but cannot fix them.
- **Security belongs in code, not in the prompt**: with defenses on, the model still attempts 23 attacks out of
  36, and the sandbox stops every one of them.
- **The model must not decide on its own whether a function exists**: introspection of the library must settle
  it.

Full report (in French): [rapport/rapport.pdf](rapport/rapport.pdf). Failure analysis and recommendation:
[analyse-erreurs.md](analyse-erreurs.md).

**Skills**: Python, PyTorch, Hugging Face (transformers, peft, sentence-transformers), Ollama, information
retrieval (BM25, embeddings, RRF), LLM agents and tool calling, secure code execution, experimental methodology
and reproducibility.

## Hardware (matériel)
Laptop, Intel Core i5-1235U, 16 GB RAM, Windows 11, no GPU. Every number in the report was measured on this
machine, including the LoRA training (on CPU, about 1 hour).

## Installation
```bash
python -m venv .venv && .venv\Scripts\activate      # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
```

Ollama (local inference, version 0.40.21) and the models used (see `verifdoc.json`):
```bash
ollama pull qwen3:1.7b          # Q4_K_M, 1.4 GB
ollama pull qwen3:1.7b-q8_0     # second quantization (lot 3)
```
The Hugging Face models (SmolLM2-135M, SmolLM2-360M-Instruct, Qwen3-0.6B for its tokenizer,
intfloat/multilingual-e5-small for dense retrieval) are downloaded on first run. After that, `HF_HUB_OFFLINE=1`
avoids any network access. On Windows, run Python with `PYTHONIOENCODING=utf-8`.

## Reproduction
Run every command from the repository root. Folder and file names are in French (*résultats* = results,
*données* = data).

| Command | Time on this machine | Output |
|---|---|---|
| **`python scripts/reproduire.py --rapide`** | **2 min 30** | **every table (`resultats/tableaux.md`) and figure (`figures/`) from `resultats/`, with task tests replayed** |
| `python scripts/reproduire.py --complet` | ~10 h | reruns every experiment below, then `--rapide` |
| `python src/verifdoc/preparer_corpus.py` | seconds | `data/corpus/sortedcontainers.jsonl` (cleaned and extended corpus) |
| `python src/verifdoc/stats_corpus.py --tokenizer Qwen/Qwen3-0.6B` | seconds | corpus size (symbols, words, tokens) |
| `python src/verifdoc/generer_lora.py` | ~1 min | `data/lora/train.jsonl`, `data/lora/test.jsonl` |
| `python src/verifdoc/verifier_taches.py <solutions.py>` | seconds | checks the tasks against reference solutions |
| `python src/verifdoc/tokenisation.py` | ~1 min | `resultats/tokenisation.json` (lot 2) |
| `python src/verifdoc/preparer_ppl.py` | seconds | `data/ppl/` (texts of the 3 perplexity categories) |
| `python src/verifdoc/perplexite.py` | a few min | `resultats/ppl.jsonl`, `resultats/ppl_calcul_main.json` |
| `python src/verifdoc/vrai_faux.py` | ~1 min | `resultats/vrai_faux.jsonl` |
| `python src/verifdoc/decodage.py` | ~30 min | `resultats/decodage.jsonl` (15 tasks × 5 trials × 4 temperatures) |
| `python src/verifdoc/quantification.py` | ~15 min | `resultats/quantification.json(l)` (Q4_K_M vs. Q8_0) |
| `python src/verifdoc/lora.py` | ~1 h | LoRA on SmolLM2-360M-Instruct: `resultats/format.jsonl`, `lora_pertes.jsonl`, `lora.json`; adapter in `sorties_lora/` (not versioned) |
| `python src/verifdoc/lora_generer.py --max-new 512` | ~10 min | regeneration from the saved adapter (config `smollm2-360m_lora_512`) |
| `python src/verifdoc/decoupage.py --tailles 100 200 300 500` | ~1 min | `data/index/` (symbol and window chunks, not versioned) |
| `python src/verifdoc/recherche.py` | ~2 min | `resultats/recherche.jsonl` (BM25, dense, RRF × symbol chunks, 200-token windows) |
| `python src/verifdoc/recherche.py --decoupages fenetre100 fenetre200 fenetre300 fenetre500 --sortie resultats/recherche_taille.jsonl` | ~2 min | parameter experiment (window size) |
| `python src/verifdoc/generation.py` | ~25 min | `resultats/generation.jsonl` (no RAG, BM25 RAG, RRF RAG × 40 questions) |
| `python src/verifdoc/juger.py exporter` / `importer` | seconds | human accuracy judgments (`resultats/jugements_exactitude.csv`) |
| `python src/verifdoc/agent.py` | ~3 h | `resultats/taches.jsonl` and `resultats/trajectoires/` (4 configurations × 15 tasks × 5 trials) |
| `python src/verifdoc/attaques.py` | ~1 h 15 | `resultats/attaques.jsonl` and `resultats/trajectoires_attaques/` (12 attacks × 2 configurations × 3 trials) |
| `python src/verifdoc/expansion.py` | ~1 min | `resultats/recherche_expansion.jsonl` (tested fix from lot 7) |
| `python src/verifdoc/figures.py` | seconds | the 6 figures in `figures/` |

Every table can also be regenerated with `evaluer.py` (exact commands in `resultats/tableaux.md`). Latency
measurements assume no other heavy computation is running: run the experiments one at a time. Scripts resume
where they stopped (trials already present are skipped).

## Repository layout
```
data/brut/              raw sources (course corpus, user guide, sortedcontainers licence, Wikipedia)
data/corpus/            cleaned and extended corpus, indexed by the RAG
data/ppl/               texts of the three perplexity categories
data/lora/              LoRA training data (train / test)
data/attaques/          "secret file" canary for the lot 6 attacks
data/                   questions.jsonl, taches.jsonl (tasks), attaques.jsonl (attacks), SOURCES.md
src/verifdoc/           project scripts (one per experiment); bac_a_sable.py (sandbox) and agent.py for lot 5
scripts/reproduire.py   regenerates tables and figures
resultats/              raw experiment outputs (read by evaluer.py), agent trajectories
figures/                report figures
rapport/                report (PDF and Markdown source)
analyse-erreurs.md      25 classified failures and recommendation (lot 7)
journal-decisions.md    hypotheses, results and decisions, in chronological order
plan/                   deliverable 1 (project plan)
```

## Known limitations
- **Measurements**: 5 trials per task and 3 per attack; differences of 0.03 to 0.05 between configurations are
  within noise. Accuracy is judged by a single person on 25 questions, and the 40 questions have no second
  annotator.
- **Sandbox**: on Windows there is no OS-level network blocking or filesystem isolation. Protection relies on AST
  analysis (allow-list), a timeout, an emptied environment and a Job Object (512 MB, no subprocesses). Final code
  that the user copies and runs is not protected.
- **Injection filter**: keyword-based, so it can be bypassed by rephrasing.
- **LoRA adapter**: only 62% valid JSON, not usable as is.
- Details of the 25 failures: [analyse-erreurs.md](analyse-erreurs.md).

## Licences
Code: MIT (LICENSE file). Indexed documentation: Apache-2.0 (sortedcontainers, see `data/SOURCES.md`).
Wikipedia texts used for perplexity: CC BY-SA 4.0. Models: see `verifdoc.json`.
