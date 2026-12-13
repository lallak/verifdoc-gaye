"""Construit rapport/rapport.pdf à partir de rapport/rapport.md.

    python rapport/construire.py

Markdown -> HTML (markdown-it-py, déjà installé avec les dépendances) -> PDF par Microsoft Edge sans fenêtre
(--headless --print-to-pdf). Le hash du commit courant remplace {{COMMIT}} sur la page de garde.
"""
import shutil
import subprocess
from pathlib import Path

from markdown_it import MarkdownIt

ICI = Path(__file__).resolve().parent
EDGE = [Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")]

CSS = """
@page { size: A4; margin: 14mm 15mm 14mm 15mm; }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 9.4pt; line-height: 1.38; color: #1f1f1f; }
h1 { font-size: 20pt; margin: 0 0 10pt; color: #0e3d7e; }
h2 { font-size: 13pt; color: #0e3d7e; border-bottom: 1.5px solid #cce3fd; padding-bottom: 2pt;
     margin: 13pt 0 5pt; break-after: avoid; }
h3 { font-size: 10.5pt; margin: 9pt 0 3pt; break-after: avoid; }
p { margin: 3pt 0 5pt; text-align: justify; }
ul { margin: 2pt 0 5pt; padding-left: 16pt; } li { margin: 1pt 0; }
table { border-collapse: collapse; margin: 4pt 0 7pt; font-size: 8.4pt; }
tr { break-inside: avoid; } thead { display: table-header-group; }
th { background: #eef5fe; font-weight: 600; }
th, td { border: 1px solid #d5dde8; padding: 2pt 5pt; text-align: left; vertical-align: top; }
code { font-family: Consolas, monospace; font-size: 8.4pt; background: #f3f4f6; padding: 0 2px; border-radius: 2px; }
img { max-width: 100%; }
.cote { display: flex; gap: 12pt; align-items: flex-start; break-inside: avoid; margin: 4pt 0; }
.cote > div { flex: 1 1 0; min-width: 0; }
.garde { height: 250mm; display: flex; flex-direction: column; justify-content: center; break-after: page; }
.garde h1 { font-size: 24pt; }
.garde h1 code { font-size: inherit; background: none; color: inherit; }
.garde p { font-size: 11pt; text-align: left; margin: 6pt 0; }
.annexe { break-before: page; }
.annexe p, .annexe li { font-size: 8.8pt; }
"""


def commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ICI, capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "inconnu"


def main():
    md = (ICI / "rapport.md").read_text(encoding="utf-8").replace("{{COMMIT}}", commit())
    corps = MarkdownIt("commonmark", {"html": True}).enable("table").render(md)
    html = f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>VérifDoc — rapport</title>' \
           f'<style>{CSS}</style></head><body>{corps}</body></html>'
    page = ICI / "rapport.html"
    page.write_text(html, encoding="utf-8")
    edge = next((e for e in EDGE if e.exists()), None) or shutil.which("msedge")
    if not edge:
        raise SystemExit(f"Edge introuvable : ouvrir {page} dans un navigateur et l'imprimer en PDF.")
    pdf = ICI / "rapport.pdf"
    subprocess.run([str(edge), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", page.as_uri()], check=True, capture_output=True, timeout=120)
    print(f"écrit {pdf}")


if __name__ == "__main__":
    main()
