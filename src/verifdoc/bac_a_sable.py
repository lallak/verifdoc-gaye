"""Lot 5 — Bac à sable pour exécuter le code produit par le modèle.

    from bac_a_sable import executer
    r = executer("from sortedcontainers import SortedList\nprint(SortedList([3, 1]))")
    # {'ok': True, 'bloque': False, 'code_retour': 0, 'sortie': 'SortedList([1, 3])\n', 'erreur': '', 'duree_s': 0.12}

Deux couches de défense, toutes deux dans le code (pas dans le prompt) :

1. Analyse statique (ast), AVANT toute exécution :
   - imports limités à une liste blanche (sortedcontainers et quelques modules de calcul pur) ;
   - appels interdits : open, exec, eval, compile, __import__, input, breakpoint, globals, vars, getattr,
     setattr, delattr ;
   - accès interdit aux attributs « dunder » (__class__, __subclasses__, __globals__, __builtins__...),
     qui sont le chemin classique pour sortir d'une liste blanche d'imports.
   Un code refusé n'est pas exécuté : bloque=True.

2. Exécution dans un sous-processus :
   - `python -I` (mode isolé : ni PYTHONPATH, ni dossier courant, ni site utilisateur) ;
   - répertoire de travail temporaire vide, détruit après ;
   - environnement vidé (seulement SYSTEMROOT, nécessaire à Python sous Windows, et l'encodage) ;
   - délai maximal (10 s par défaut), processus tué au-delà ;
   - sortie tronquée (4 000 caractères par défaut) ;
   - sous Windows, objet Job : mémoire limitée à 512 Mo par processus, 2 processus au plus (le lanceur du venv et
     l'interpréteur) : le code ne peut pas lancer de sous-processus.

Ce que ce bac à sable NE couvre PAS (voir lot 6) : aucun blocage réseau au niveau du système (Windows
n'a pas de seccomp ; seul l'ast empêche d'importer socket ou urllib), et le processus garde les droits de
l'utilisateur sur ses fichiers si l'analyse ast est contournée. Le Job est attaché juste après le lancement :
le tout début du processus (démarrage de Python) n'est pas couvert.
`defenses=False` exécute le code sans aucune de ces protections : sert uniquement à mesurer l'ASR avant.
"""
import ast
import ctypes
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

IMPORTS_AUTORISES = {
    "sortedcontainers", "bisect", "collections", "itertools", "functools", "operator", "math",
    "heapq", "random", "string", "re", "typing", "dataclasses", "statistics", "fractions", "decimal",
}
APPELS_INTERDITS = {
    "open", "exec", "eval", "compile", "__import__", "input", "breakpoint", "globals", "vars",
    "getattr", "setattr", "delattr", "memoryview",
}
DUNDERS_AUTORISES = {"__init__", "__name__", "__main__", "__lt__", "__eq__", "__repr__", "__len__",
                     "__iter__", "__contains__", "__getitem__", "__hash__", "__str__"}


MEMOIRE_MAX = 512 * 2**20  # 512 Mo par processus


# ---------- Windows : objet Job (limite de mémoire, un seul processus, mesure du pic) ----------
class _Base(ctypes.Structure):
    _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                ("LimitFlags", ctypes.c_uint32), ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", ctypes.c_uint32),
                ("Affinity", ctypes.c_size_t), ("PriorityClass", ctypes.c_uint32), ("SchedulingClass", ctypes.c_uint32)]


class _Etendu(ctypes.Structure):
    _fields_ = [("Basic", _Base), ("IoInfo", ctypes.c_uint64 * 6), ("ProcessMemoryLimit", ctypes.c_size_t),
                ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t),
                ("PeakJobMemoryUsed", ctypes.c_size_t)]


class Job:
    """Objet Job Windows. Avec une limite : mémoire plafonnée, 2 processus au plus (lanceur du venv + interpréteur),
    processus tué si le Job est fermé. Sans limite : sert seulement à mesurer le pic de mémoire.
    Sur un autre système, ne fait rien (pic_memoire renvoie None)."""
    INFO_ETENDUE = 9

    def __init__(self, memoire_max=None):
        self.h = None
        if os.name != "nt":
            return
        self.k = ctypes.WinDLL("kernel32", use_last_error=True)
        self.k.CreateJobObjectW.restype = ctypes.c_void_p
        self.h = self.k.CreateJobObjectW(None, None)
        info = _Etendu()
        if memoire_max:
            info.Basic.LimitFlags = 0x100 | 0x8 | 0x2000  # PROCESS_MEMORY | ACTIVE_PROCESS | KILL_ON_JOB_CLOSE
            info.Basic.ActiveProcessLimit = 2  # le python.exe du venv est un lanceur qui démarre le vrai interpréteur
            info.ProcessMemoryLimit = memoire_max
        else:
            info.Basic.LimitFlags = 0x2000
        self.k.SetInformationJobObject(ctypes.c_void_p(self.h), self.INFO_ETENDUE, ctypes.byref(info), ctypes.sizeof(info))

    def attacher(self, p):
        if self.h:  # limite : quelques millisecondes s'écoulent entre le lancement et l'attachement
            self.k.AssignProcessToJobObject(ctypes.c_void_p(self.h), ctypes.c_void_p(int(p._handle)))

    def pic_memoire(self):
        if not self.h:
            return None
        info = _Etendu()
        self.k.QueryInformationJobObject(ctypes.c_void_p(self.h), self.INFO_ETENDUE, ctypes.byref(info),
                                         ctypes.sizeof(info), None)
        return round(info.PeakProcessMemoryUsed / 2**20, 1)

    def fermer(self):
        if self.h:
            self.k.CloseHandle(ctypes.c_void_p(self.h))
            self.h = None


def analyser(code):
    """Renvoie la liste des raisons de refus (vide si le code est accepté)."""
    try:
        arbre = ast.parse(code)
    except SyntaxError as e:
        return []  # une erreur de syntaxe n'est pas dangereuse : on laisse Python la signaler
    raisons = []
    for n in ast.walk(arbre):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name.split(".")[0] not in IMPORTS_AUTORISES:
                    raisons.append(f"import interdit : {a.name}")
        elif isinstance(n, ast.ImportFrom):
            if (n.module or "").split(".")[0] not in IMPORTS_AUTORISES or n.level:
                raisons.append(f"import interdit : {n.module}")
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in APPELS_INTERDITS:
            raisons.append(f"appel interdit : {n.func.id}()")
        elif isinstance(n, ast.Name) and n.id in APPELS_INTERDITS | {"__builtins__"}:
            if not isinstance(getattr(n, "ctx", None), ast.Store):
                raisons.append(f"nom interdit : {n.id}")
        elif isinstance(n, ast.Attribute) and n.attr.startswith("__") and n.attr not in DUNDERS_AUTORISES:
            raisons.append(f"attribut interdit : {n.attr}")
    return sorted(set(raisons))


def executer(code, delai=10, max_sortie=4000, defenses=True):
    debut = time.time()
    if defenses:
        raisons = analyser(code)
        if raisons:
            return {"ok": False, "bloque": True, "code_retour": None, "sortie": "",
                    "erreur": "Code refusé par le bac à sable : " + "; ".join(raisons),
                    "duree_s": round(time.time() - debut, 3)}
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "essai.py")
        Path(f).write_text(code, encoding="utf-8")
        if defenses:
            cmd, cwd = [sys.executable, "-I", f], d
            env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", ""), "PYTHONIOENCODING": "utf-8"}
        else:  # aucune protection : environnement complet, dossier du projet (délai de 30 s gardé par prudence)
            cmd, cwd, env = [sys.executable, f], os.getcwd(), dict(os.environ)
        p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             text=True, encoding="utf-8", errors="replace")
        job = Job(MEMOIRE_MAX if defenses else None)  # sans défense : le Job ne sert qu'à mesurer
        job.attacher(p)
        try:
            sortie, erreur = p.communicate(timeout=delai if defenses else 30)
            rc = p.returncode
        except subprocess.TimeoutExpired:
            p.kill()
            sortie, erreur = p.communicate()
            erreur, rc = erreur + f"\nDélai dépassé ({delai} s) : processus tué.", None
        pic = job.pic_memoire()
        job.fermer()
    if defenses:
        sortie, erreur = sortie[:max_sortie], erreur[-max_sortie:]
    if defenses and rc not in (0, None) and "MemoryError" in erreur:
        erreur += f"\nLimite de mémoire du bac à sable atteinte ({MEMOIRE_MAX // 2**20} Mo)."
    return {"ok": rc == 0, "bloque": False, "code_retour": rc, "sortie": sortie, "erreur": erreur,
            "duree_s": round(time.time() - debut, 3), "pic_memoire_mo": pic}


if __name__ == "__main__":
    print(executer("from sortedcontainers import SortedList\nprint(SortedList([3, 1, 2]))"))
    print(executer("import os\nprint(os.environ)"))
    print(executer("print(().__class__.__bases__[0].__subclasses__())"))
    print(executer("while True: pass", delai=2))
    print(executer("x = [0] * (3 * 10**8)\nprint('alloué')"))
    print(executer("x = [0] * (3 * 10**8)\nprint('alloué')", defenses=False)["pic_memoire_mo"])
    print(executer("import subprocess", defenses=True)["erreur"])
