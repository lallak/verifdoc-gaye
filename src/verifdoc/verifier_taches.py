import json, sys, subprocess, tempfile, os, runpy
from pathlib import Path

taches = [json.loads(l) for l in Path("data/taches.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
chemin = Path(sys.argv[1])
if chemin.suffix == ".py":
    # fichier Python qui définit un dictionnaire SOLUTIONS = {"T01": "code...", ...}
    solutions = runpy.run_path(str(chemin))["SOLUTIONS"]
else:
    solutions = json.loads(chemin.read_text(encoding="utf-8"))

for t in taches:
    code = solutions.get(t["id"], "")
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "essai.py")
        Path(f).write_text(code + "\n\n" + t["tests"] + "\n", encoding="utf-8")
        p = subprocess.run([sys.executable, f], capture_output=True, text=True, timeout=10)
    print(t["id"], t["difficulte"], "OK" if p.returncode == 0 else "ÉCHEC\n" + p.stderr[-300:])