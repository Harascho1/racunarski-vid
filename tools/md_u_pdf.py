#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown>=3.6", "pygments>=2.17"]
# ///
"""Pravi PDF od beleške: knowledge/ime.md -> docs/crafted/ime.pdf

    uv run tools/md_u_pdf.py knowledge/lab4_objasnjenje.md

Treba: uv i google-chrome. Stil je isti kao u Lab 1 skripti (labs/lab1/skripta_izvor/style.css).
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown
from pygments.formatters import HtmlFormatter

KOREN = Path(__file__).resolve().parents[1]
DODATNI_STIL = """
h1 { font-family: var(--head); font-size: 20pt; line-height: 1.2; color: var(--accent); margin: 0 0 4mm;
     padding-bottom: 2mm; border-bottom: 1.4pt solid var(--accent); }
html { font-size: 10pt; line-height: 1.5; }
p, ul, ol { margin-bottom: 2.4mm; }
h2 { font-size: 13.5pt; margin-top: 7mm; }
h3 { font-size: 11pt; margin-top: 4mm; }
hr { display: none; }
img { display: block; max-width: 100%; margin: 2mm auto 3mm; break-inside: avoid; }
table { font-size: 9pt; }
blockquote { margin: 2mm 0 3mm; padding: 2mm 3mm; background: #edf3fb; border-left: 2.6pt solid #1f4e8c; break-inside: avoid; }
blockquote p { margin: 0; }
.codehilite pre { font-family: var(--mono); font-size: 8pt; line-height: 1.4; background: #f6f8fa; margin: 1.5mm 0 3mm;
     border-left: 2.4pt solid #8fb0dc; padding: 2mm 3mm; white-space: pre-wrap; }
.codehilite.kratko pre { break-inside: avoid; }
.codehilite pre code { background: none; padding: 0; font-size: inherit; }
"""


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    beleska = Path(sys.argv[1]).resolve()
    cilj = KOREN / "docs/crafted" / f"{beleska.stem}.pdf"
    tekst = beleska.read_text(encoding="utf-8")
    naslov = re.search(r"^# (.+)$", tekst, re.M).group(1)
    telo = markdown.markdown(tekst, extensions=["tables", "fenced_code", "codehilite", "sane_lists"],
                             extension_configs={"codehilite": {"guess_lang": False}})
    # linkovi ka drugim fajlovima u PDF-u ne rade, pa ostaje samo njihov tekst
    telo = re.sub(r'<a href="(?!https?:)[^"]*">(.*?)</a>', r"\1", telo, flags=re.S)
    telo = re.sub(r'<div class="codehilite">(?=(.*?)</div>)',
                  lambda m: f'<div class="codehilite{" kratko" if m.group(1).count(chr(10)) < 40 else ""}">', telo, flags=re.S)
    stil = (KOREN / "labs/lab1/skripta_izvor/style.css").read_text(encoding="utf-8")
    stil = stil.replace("Računarski vid · Lab 1 · skripta", f"Računarski vid · {naslov}".replace('"', "'"))
    stil += HtmlFormatter(style="friendly").get_style_defs(".codehilite") + DODATNI_STIL
    html = (f'<!doctype html><html lang="sr-Latn"><head><meta charset="utf-8"><base href="{beleska.parent.as_uri()}/">'
            f"<title>{naslov}</title><style>{stil}</style></head><body>{telo}</body></html>")
    cilj.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        ulaz = Path(tmp) / "ulaz.html"
        ulaz.write_text(html, encoding="utf-8")
        subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={tmp}/profil", f"--print-to-pdf={cilj}", ulaz.as_uri()],
                       check=True, capture_output=True, timeout=90)
    print("napravljeno:", cilj.relative_to(KOREN))


if __name__ == "__main__":
    main()
