"""Génère les données LoRA (lot 3) à partir du corpus sortedcontainers.

Usage :
    python src/verifdoc/generer_lora.py            # écrit data/lora/train.jsonl et data/lora/test.jsonl
    python src/verifdoc/generer_lora.py --force    # réécrit même si des exemples ont déjà été relus

Chaque exemple est au format `messages` (system / user / assistant). La réponse de l'assistant est
TOUJOURS un objet JSON {"reponse", "symboles", "code"} :
  - reponse  : texte en français qui cite ses sources entre crochets, ex. [sortedcontainers.SortedList.add#0]
  - symboles : noms complets des symboles utilisés (tous vérifiés par import)
  - code     : code Python exécutable (vérifié en sous-processus) ou chaîne vide

Types d'exemples : description, parametres, exemple de code, exception, refus (nom ou option inventés).

Garanties :
  - séparation train / test PAR SYMBOLE : aucun symbole du test n'apparaît dans une réponse du train ;
  - aucun nom inventé du test n'apparaît dans le train ;
  - aucun nom inventé utilisé dans data/questions.jsonl n'est repris (pas de fuite vers l'évaluation) ;
  - chaque exemple porte "relu": false ; passer à true après relecture humaine (30 au moins).
"""
import argparse
import importlib
import inspect
import json
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

GRAINE = 42
CORPUS = Path("data/corpus/sortedcontainers.jsonl")
QUESTIONS = Path("data/questions.jsonl")
SORTIE = Path("data/lora")
SYSTEME = ("Tu es un assistant de documentation de la bibliothèque Python sortedcontainers. "
           "Réponds uniquement en JSON {\"reponse\", \"symboles\", \"code\"}, en citant les sources "
           "entre crochets. Si la documentation ne contient pas ce qui est demandé, dis que cela n'existe pas.")
IMPORTS = "from sortedcontainers import SortedList, SortedKeyList, SortedSet, SortedDict\n"
CLASSES = ["SortedList", "SortedKeyList", "SortedSet", "SortedDict"]
EXCLUS = {"sortedcontainers.sortedlist.identity", "sortedcontainers.sorteddict.recursive_repr"}

# Noms de méthodes plausibles mais absents de sortedcontainers (vérifiés plus bas avec hasattr).
FAUX_NOMS = ["find", "search", "first", "last", "popleft", "appendleft", "floor", "ceiling",
             "lower_bound", "upper_bound", "get_range", "add_all", "min", "max", "pop_min", "pop_max",
             "rank", "select", "kth", "index_of", "first_key", "last_key", "push", "between",
             "range_query", "contains_range", "slice", "sorted_items", "peekvalue", "nth"]
# Options (mot-clé) plausibles mais refusées par la signature réelle.
FAUSSES_OPTIONS = [("SortedList", None, "reverse=True"), ("SortedSet", None, "maxlen=10"),
                   ("SortedDict", None, "reverse=True"), ("SortedList", "islice", "step=2"),
                   ("SortedList", "irange", "limit=5"), ("SortedList", "bisect_left", "lo=0"),
                   ("SortedList", "add", "key=abs"), ("SortedDict", "popitem", "last=False"),
                   ("SortedSet", "union", "sort=False"), ("SortedList", "update", "unique=True"),
                   ("SortedDict", "peekitem", "default=None"), ("SortedList", "count", "start=0")]


# ------------------------------------------------------------------ outils
def symbole_existe(nom):
    parties = nom.split(".")
    for i in range(len(parties), 0, -1):
        try:
            obj = importlib.import_module(".".join(parties[:i]))
        except ImportError:
            continue
        try:
            for p in parties[i:]:
                obj = getattr(obj, p)
            return True
        except AttributeError:
            return False
    return False


def code_tourne(code):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "essai.py"
        f.write_text(code, encoding="utf-8")
        p = subprocess.run([sys.executable, "-I", str(f)], capture_output=True, text=True, timeout=10, cwd=d)
    return p.returncode == 0


def court(nom):
    return nom.replace("sortedcontainers.", "")


def premiere_phrase(doc):
    para = doc.strip().split("\n\n")[0]
    return " ".join(para.split())


def passage(entree, n=450):
    texte = " ".join(entree["doc"].split())
    return f"[{entree['id']}#0] {texte[:n]}{'…' if len(texte) > n else ''}"


def exemple_doc(doc):
    """Code tiré des lignes >>> de la docstring, sans les instructions qui doivent lever une erreur."""
    lignes = doc.splitlines()
    blocs, i = [], 0
    while i < len(lignes):
        l = lignes[i].strip()
        if l.startswith(">>> "):
            instr = [l[4:]]
            i += 1
            while i < len(lignes) and lignes[i].strip().startswith("... "):
                instr.append(lignes[i].strip()[4:])
                i += 1
            sortie = lignes[i].strip() if i < len(lignes) else ""
            if not sortie.startswith("Traceback"):
                blocs.append("\n".join(instr))
        else:
            i += 1
    if not blocs:
        return ""
    code = IMPORTS + afficher_expressions("\n".join(blocs)) + "\n"
    return code if code_tourne(code) else ""


def afficher_expressions(code):
    """Dans un doctest, `>>> sl.count(3)` affiche le résultat ; dans un script il faut print()."""
    import ast
    arbre = ast.parse(code)
    for i, noeud in enumerate(arbre.body):
        if isinstance(noeud, ast.Expr) and not (isinstance(noeud.value, ast.Call)
                                                 and getattr(noeud.value.func, "id", "") == "print"):
            arbre.body[i] = ast.Expr(ast.Call(ast.Name("print", ast.Load()), [noeud.value], []))
    return ast.unparse(ast.fix_missing_locations(arbre))


def parametres(doc):
    """Lignes `:param type nom: description` de la docstring."""
    res = []
    for m in re.finditer(r":param\s+(?:[\w.]+\s+)?(\w+):\s*(.+)", doc):
        res.append((m.group(1), " ".join(m.group(2).split())))
    return res


def exceptions(doc):
    return [(m.group(1), " ".join(m.group(2).split())) for m in re.finditer(r":raises\s+(\w+):\s*(.+)", doc)]


def exemple_json(qid, question, sources, reponse, symboles, code):
    for s in symboles:
        assert symbole_existe(s), s
    return {"id": qid,
            "messages": [
                {"role": "system", "content": SYSTEME},
                {"role": "user", "content": f"Question : {question}\nSources :\n" + "\n".join(sources)},
                {"role": "assistant", "content": json.dumps(
                    {"reponse": reponse, "symboles": symboles, "code": code}, ensure_ascii=False)}],
            "type": None, "origine": "genere_corpus", "relu": False}


# ------------------------------------------------------------- génération
def sources_avec_distracteurs(rng, cible, corpus, k=2):
    """Le bon passage mélangé à k passages de la même classe (ou du corpus)."""
    prefixe = cible["id"].rsplit(".", 1)[0]
    voisins = [e for e in corpus if e["id"] != cible["id"] and e["id"].startswith(prefixe)]
    if len(voisins) < k:
        voisins = [e for e in corpus if e["id"] != cible["id"]]
    choisis = rng.sample(voisins, k) + [cible]
    rng.shuffle(choisis)
    return [passage(e) for e in choisis]


def exemples_symbole(rng, e, corpus):
    nom, sid = court(e["id"]), e["id"]
    cite = f"[{sid}#0]"
    ex = exemple_doc(e["doc"])
    sorties = []

    q = rng.choice([f"À quoi sert {nom} ?", f"Que fait {nom} ?", f"Explique-moi ce que fait {nom}.",
                    f"Dans sortedcontainers, quel est le rôle de {nom} ?"])
    r = f"D'après la documentation, {nom} : « {premiere_phrase(e['doc'])} » {cite}."
    sorties.append(("description", q, sources_avec_distracteurs(rng, e, corpus), r, [sid], ex))

    params = [p for p in parametres(e["doc"]) if p[0] != "self"]
    if params:
        q = rng.choice([f"Quels paramètres accepte {nom} ?", f"Quels arguments peut-on passer à {nom} ?",
                        f"Quelle est la signature de {nom} et que signifient ses paramètres ?"])
        detail = " ; ".join(f"{n} : {d}" for n, d in params)
        sig = e["signature"].replace("(self, ", "(").replace("(self)", "()")
        r = f"Signature : {nom}{sig}. Paramètres : {detail} {cite}."
        sorties.append(("parametres", q, sources_avec_distracteurs(rng, e, corpus), r, [sid], ""))

    if ex:
        q = rng.choice([f"Donne un exemple de code qui utilise {nom}.", f"Montre-moi comment utiliser {nom}.",
                        f"Peux-tu écrire un petit exemple avec {nom} ?"])
        r = f"Voici un exemple tiré de la documentation de {nom} {cite}."
        sorties.append(("exemple", q, sources_avec_distracteurs(rng, e, corpus), r, [sid], ex))

    for exc, cond in exceptions(e["doc"])[:1]:
        q = rng.choice([f"Quelle exception peut lever {nom} ?", f"Dans quel cas {nom} lève-t-il une erreur ?",
                        f"Que se passe-t-il en cas d'erreur avec {nom} ?"])
        r = f"{nom} lève {exc} : {cond} {cite}."
        sorties.append(("exception", q, sources_avec_distracteurs(rng, e, corpus), r, [sid], ""))
    return sorties


def faux_noms_valides(interdits):
    import sortedcontainers as sc
    instances = {c: getattr(sc, c)() for c in CLASSES}
    res = []
    for c in CLASSES:
        for f in FAUX_NOMS:
            if f in interdits or hasattr(getattr(sc, c), f) or hasattr(instances[c], f):
                continue
            res.append((c, f))
    return res


def fausses_options_valides():
    import sortedcontainers as sc
    res = []
    for c, m, opt in FAUSSES_OPTIONS:
        cible = getattr(sc, c) if m is None else getattr(getattr(sc, c), m)
        nom_param = opt.split("=")[0]
        try:
            params = inspect.signature(cible).parameters
        except (TypeError, ValueError):
            continue
        if nom_param not in params and not any(p.kind == p.VAR_KEYWORD for p in params.values()):
            res.append((c, m, opt))
    return res


def exemples_refus(rng, corpus, faux, options):
    par_id = {e["id"]: e for e in corpus}
    sorties = []
    for c, f in faux:
        classe = par_id[f"sortedcontainers.{c}"]
        q = rng.choice([f"Comment utiliser {c}.{f}() ?", f"Quelle est la signature de {c}.{f} ?",
                        f"Que renvoie la méthode {f} d'un {c} ?", f"Donne un exemple avec {c}.{f}()."])
        r = (f"{c}.{f} n'existe pas dans sortedcontainers 2.4.0 : aucune des sources fournies ne la mentionne, "
             f"je ne peux donc pas en donner la signature.")
        sorties.append(("refus", q, sources_avec_distracteurs(rng, classe, corpus), r, [], ""))
    for c, m, opt in options:
        cible = par_id[f"sortedcontainers.{c}" + (f".{m}" if m else "")]
        nom = c if m is None else f"{c}.{m}"
        q = rng.choice([f"À quoi sert l'option {opt} de {nom} ?", f"Comment utiliser {nom} avec {opt} ?"])
        r = (f"L'option {opt.split('=')[0]} n'existe pas pour {nom} dans sortedcontainers 2.4.0 : "
             f"elle n'apparaît pas dans la signature documentée {cible['signature'] or '()'} [{cible['id']}#0].")
        sorties.append(("refus", q, sources_avec_distracteurs(rng, cible, corpus), r, [cible["id"]], ""))
    return sorties


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--part-test", type=float, default=0.15)
    a = ap.parse_args()

    for f in ("train.jsonl", "test.jsonl"):
        p = SORTIE / f
        if p.exists() and '"relu": true' in p.read_text(encoding="utf-8") and not a.force:
            sys.exit(f"{p} contient des exemples relus : relancer avec --force pour les écraser.")

    rng = random.Random(GRAINE)
    corpus = [json.loads(l) for l in CORPUS.read_text(encoding="utf-8").splitlines() if l.strip()]
    corpus = [e for e in corpus if e["type"] != "guide"]  # les exemples LoRA portent sur les symboles de l'API
    questions = [json.loads(l) for l in QUESTIONS.read_text(encoding="utf-8").splitlines() if l.strip()]
    textes_q = " ".join(q["question"] for q in questions)
    interdits = set(re.findall(r"\w+", " ".join(q["question"] for q in questions if q["type"] == "inexistant")))
    interdits |= {"median"}

    eligibles = [e for e in corpus if e["type"] in ("methode", "classe", "propriete", "fonction")
                 and e["id"] not in EXCLUS and symbole_existe(e["id"])]
    rng.shuffle(eligibles)
    n_test = round(len(eligibles) * a.part_test)
    sym_test, sym_train = eligibles[:n_test], eligibles[n_test:]

    faux = faux_noms_valides(interdits)
    rng.shuffle(faux)
    options = fausses_options_valides()
    rng.shuffle(options)
    faux_test, faux_train = faux[:10], faux[10:50]
    opt_test, opt_train = options[:3], options[3:]
    # une option du train ne doit pas citer un symbole réservé au test
    ids_sym_test = {e["id"] for e in sym_test}
    opt_train = [o for o in opt_train
                 if f"sortedcontainers.{o[0]}" + (f".{o[1]}" if o[1] else "") not in ids_sym_test]

    jeux = {"train": [], "test": []}
    for nom, syms, fx, opts in (("train", sym_train, faux_train, opt_train), ("test", sym_test, faux_test, opt_test)):
        bruts = [x for e in syms for x in exemples_symbole(rng, e, corpus)]
        bruts += exemples_refus(rng, corpus, fx, opts)
        rng.shuffle(bruts)
        for i, (typ, q, src, r, syms_rep, code) in enumerate(bruts, 1):
            if q in textes_q:  # jamais une question d'évaluation
                continue
            ex = exemple_json(f"{'LTR' if nom == 'train' else 'LTE'}{i:03d}", q, src, r, syms_rep, code)
            ex["type"] = typ
            jeux[nom].append(ex)

    # contrôles de fuite entre train et test
    ids_test = {e["id"] for e in sym_test}
    for ex in jeux["train"]:
        rep = json.loads(ex["messages"][2]["content"])
        assert not ids_test & set(rep["symboles"]), ex["id"]
    noms_faux_test = {f"{c}.{f}" for c, f in faux_test}
    assert not any(n in ex["messages"][1]["content"] for ex in jeux["train"] for n in noms_faux_test)

    SORTIE.mkdir(parents=True, exist_ok=True)
    for nom, lignes in jeux.items():
        with open(SORTIE / f"{nom}.jsonl", "w", encoding="utf-8") as h:
            for ex in lignes:
                h.write(json.dumps(ex, ensure_ascii=False) + "\n")
        par_type = {}
        for ex in lignes:
            par_type[ex["type"]] = par_type.get(ex["type"], 0) + 1
        avec_code = sum(1 for ex in lignes if json.loads(ex["messages"][2]["content"])["code"])
        print(f"{nom}: {len(lignes)} exemples {par_type}, dont {avec_code} avec code exécuté avec succès")
    print("symboles réservés au test :", ", ".join(court(e["id"]) for e in sym_test))


if __name__ == "__main__":
    main()
