"""T22 phase 0 : fidélité et temps d'extraction de 4 PDF de librarian-bench.

Bras : pypdfium2 (parser actuel du banc), LiteParse sur le PDF (couche texte),
LiteParse + OCRia-nano sur les pages rendues en PNG (simule un scan).
Référence : le texte source `pdf-src/<doc>.txt`. Métrique : ratio difflib sur
les suites de mots normalisés (0 à 1), plus le temps écoulé.

Usage : <python du venv T22> phase0.py <dossier minicorpus> <lit.exe> <dossier de travail>
"""
import difflib
import json
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

import pypdfium2 as pdfium

corpus, lit, travail = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
travail.mkdir(parents=True, exist_ok=True)
DPI = 200


def mots(t: str) -> list[str]:
    t = unicodedata.normalize("NFKC", t).lower()
    return re.findall(r"\w+", t)


def score(ref: str, hyp: str) -> float:
    return round(difflib.SequenceMatcher(None, mots(ref), mots(hyp), autojunk=False).ratio(), 3)


def lit_parse(src: Path, *opts: str) -> tuple[str, float]:
    out = travail / (src.stem + "-" + "-".join(o.strip("-") for o in opts) + ".txt")
    t0 = time.perf_counter()
    subprocess.run([str(lit), "parse", str(src), "--format", "text", "-o", str(out), "--quiet", *opts],
                   check=True, capture_output=True)
    return out.read_text(encoding="utf-8"), time.perf_counter() - t0


resultats = []
for pdf in sorted((corpus / "docs").glob("*.pdf")):
    ref = (corpus / "pdf-src" / f"{pdf.stem}.txt").read_text(encoding="utf-8")
    ligne = {"doc": pdf.stem, "mots_ref": len(mots(ref))}

    t0 = time.perf_counter()
    doc = pdfium.PdfDocument(pdf)
    txt = "\n".join(doc[i].get_textpage().get_text_range() for i in range(len(doc)))
    ligne["pypdfium2"] = {"score": score(ref, txt), "s": round(time.perf_counter() - t0, 3)}

    txt, s = lit_parse(pdf, "--no-ocr")
    ligne["liteparse_texte"] = {"score": score(ref, txt), "s": round(s, 3)}

    pages = []
    for i in range(len(doc)):
        png = travail / f"{pdf.stem}-p{i + 1}.png"
        doc[i].render(scale=DPI / 72).to_pil().convert("L").save(png)
        pages.append(png)
    hyp, total = [], 0.0
    for png in pages:
        txt, s = lit_parse(png, "--ocr-backend", "ocria-nano")
        hyp.append(txt)
        total += s
    ligne["ocria_scan"] = {"score": score(ref, "\n".join(hyp)), "s": round(total, 3), "pages": len(pages)}
    resultats.append(ligne)
    print(json.dumps(ligne, ensure_ascii=False))

(travail / "resultats.json").write_text(json.dumps(resultats, ensure_ascii=False, indent=2), encoding="utf-8")
