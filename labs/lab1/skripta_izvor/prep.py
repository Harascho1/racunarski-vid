"""content.html -> out/skripta.src.html: ubacuje kod (sa bojama) i matrice (grids)."""
import builtins
import html
import io
import keyword
import re
import tokenize
from pathlib import Path

import numpy as np

B = Path(__file__).resolve().parent
OUT = B / "out"

# ------------------------------------------------------------ bojenje koda
MODULI = {"cv2", "np", "plt", "numpy", "matplotlib", "cv"}
UGRADJENE = set(dir(builtins))
FSTR = {getattr(tokenize, n) for n in ("FSTRING_START", "FSTRING_MIDDLE", "FSTRING_END") if hasattr(tokenize, n)}


def oboji(code: str) -> str:
    code = code.strip("\n")
    linije = code.splitlines(keepends=True)
    poc = [0]
    for ln in linije:
        poc.append(poc[-1] + len(ln))
    off = lambda rc: poc[rc[0] - 1] + rc[1]
    out, pos, preth, u_fstr = [], 0, None, 0
    for tok in tokenize.generate_tokens(io.StringIO(code + "\n").readline):
        if tok.type == tokenize.ENDMARKER:
            break
        s, e = off(tok.start), off(tok.end)
        if s >= len(code):
            break
        e = min(e, len(code))
        if s > pos:
            out.append(html.escape(code[pos:s]))
        tekst = code[max(s, pos):e]
        t, cls = tok.type, None
        if tok.type == getattr(tokenize, "FSTRING_START", -1):
            u_fstr += 1
        if t == tokenize.COMMENT:
            cls = "c"
        elif t == tokenize.STRING or t in FSTR:
            cls = "s"
        elif u_fstr and t == tokenize.OP and tekst in "{}":
            cls = "s"
        elif t == tokenize.NUMBER:
            cls = "n"
        elif t == tokenize.NAME:
            if keyword.iskeyword(tekst):
                cls = "k"
            elif preth == "def":
                cls = "f"
            elif tekst in MODULI:
                cls = "m"
            elif tekst in UGRADJENE:
                cls = "b"
        if tok.type == getattr(tokenize, "FSTRING_END", -1):
            u_fstr -= 1
        if tekst:
            out.append(f'<span class="{cls}">{html.escape(tekst)}</span>' if cls else html.escape(tekst))
        pos = max(pos, e)
        if t not in (tokenize.NL, tokenize.NEWLINE, tokenize.COMMENT, tokenize.INDENT, tokenize.DEDENT):
            preth = tekst
    if pos < len(code):
        out.append(html.escape(code[pos:]))
    return "".join(out)


def blok_koda(code, ime=None, split=False):
    code = re.sub(r"\n{3,}", "\n\n", code)   # u PDF-u najviše jedan prazan red
    klasa = "code split" if split else "code"
    glava = f'<span class="fname">{html.escape(ime)}</span>' if ime else ""
    return f'<pre class="{klasa}">{glava}{oboji(code)}</pre>'


# ------------------------------------------------------------ matrice
def mx(M, cw=4.4, ch=None, fmt=str, prozori=(), boje=None, bold=(), font=7.4, prigusi_nule=False):
    ch = ch or cw
    redovi, kolone = len(M), len(M[0])
    celije = []
    for r in range(redovi):
        for c in range(kolone):
            v = M[r][c]
            klase = ["cell"]
            stil = ""
            if v is None:
                txt = ""
                klase.append("e")
            else:
                txt = fmt(v)
                if prigusi_nule and v == 0:
                    klase.append("z")
            if boje and (r, c) in boje:
                stil += f"background:{boje[(r, c)]};"
            if (r, c) in bold:
                stil += "font-weight:700;color:#111;"
            celije.append(f'<div class="{" ".join(klase)}" style="{stil}">{txt}</div>')
    win = "".join(
        f'<div class="win" style="top:{r0 * ch}mm;left:{c0 * cw}mm;width:{w * cw}mm;height:{h * ch}mm;border-color:{b}"></div>'
        for (r0, c0, h, w, b) in prozori)
    return (f'<div class="mx" style="--cols:{kolone};--cw:{cw}mm;--ch:{ch}mm;font-size:{font}pt">'
            f'{"".join(celije)}{win}</div>')


def fig(matrica_html, labela):
    return f'<div class="mxfig">{matrica_html}<div class="lab">{labela}</div></div>'


CRVENA, PLAVA, ZELENA, NARANDZ = "#d64545", "#2f6fe0", "#c8efd4", "#f08c00"


def grid_kernel():
    I = np.array([[0, 1, 1, 1, 0, 0, 0], [0, 0, 1, 1, 1, 0, 0], [0, 0, 0, 1, 1, 1, 0], [0, 0, 0, 1, 1, 0, 0],
                  [0, 0, 1, 1, 0, 0, 0], [0, 1, 1, 0, 0, 0, 0], [1, 1, 0, 0, 0, 0, 0]])
    K = np.array([[1, 0, 1], [0, 1, 0], [1, 0, 1]])
    R = np.array([[np.sum(I[i:i + 3, j:j + 3] * K[::-1, ::-1]) for j in range(5)] for i in range(5)])
    assert R.tolist() == [[1, 4, 3, 4, 1], [1, 2, 4, 3, 3], [1, 2, 3, 4, 1], [1, 3, 3, 1, 1], [3, 3, 1, 1, 0]]
    boje_i = {(r, c): "#fde4e4" for r in range(3) for c in range(3, 6)}
    a = fig(mx(I.tolist(), cw=4.6, prozori=[(0, 3, 3, 3, CRVENA)], boje=boje_i, prigusi_nule=True), "<b>I</b> (7×7)")
    k = fig(mx(K.tolist(), cw=4.6, prozori=[(0, 0, 3, 3, PLAVA)], boje={(r, c): "#e3ecfd" for r in range(3) for c in range(3)},
               prigusi_nule=True), "<b>K</b> (3×3)")
    r = fig(mx(R.tolist(), cw=4.6, boje={(0, 3): ZELENA}, bold={(0, 3)}), "<b>I ∗ K</b> (5×5)")
    return f'<div class="mxrow">{a}<span class="op">∗</span>{k}<span class="op">=</span>{r}</div>'


def grid_okolina():
    O = [[38, 17, 91], [14, 66, 5], [29, 111, 42]]
    return f'<div class="mxrow">{fig(mx(O, cw=7, ch=5.6, font=8.2, boje={(1, 1): "#fff1c2"}, bold={(1, 1)}), "okolina 3×3")}</div>'


def grid_box10():
    I = np.zeros((10, 10), int)
    I[2:7, 3:8] = 90
    I[5, 4] = 0
    I[8, 2] = 90
    h = np.full((10, 10), None, object)
    for m in range(1, 9):
        for n in range(1, 9):
            h[m, n] = int(round(I[m - 1:m + 2, n - 1:n + 2].sum() / 9))
    assert h[6, 4] == 50 and h[4, 6] == 90
    med = np.full((10, 10), None, object)
    for m in range(1, 9):
        for n in range(1, 9):
            med[m, n] = int(np.median(I[m - 1:m + 2, n - 1:n + 2]))
    assert med[6, 4] == 90
    cw, f = 4.5, 6.4
    A = (5, 3, 3, 3, NARANDZ)
    Bw = (3, 5, 3, 3, PLAVA)
    beli = {(r, c): "#e9edf2" for r in range(10) for c in range(10) if I[r, c] == 90}
    a = fig(mx(I.tolist(), cw=cw, font=f, prozori=[A, Bw], boje=beli, prigusi_nule=True), "<b>I</b>: 10×10, rupa na (5,4), beli piksel na (8,2)")
    hb = fig(mx(h.tolist(), cw=cw, font=f, boje={(6, 4): "#ffe3bf", (4, 6): "#dbe7ff"}, bold={(6, 4), (4, 6)}),
             "<b>box 3×3</b>: ?₁ = 50 (narandžasto), ?₂ = 90 (plavo)")
    mb = fig(mx(med.tolist(), cw=cw, font=f, boje={(6, 4): "#ffe3bf"}, bold={(6, 4)}, prigusi_nule=True),
             "<b>medijan 3×3</b>: ? = 90")
    return f'<div class="mxrow" style="gap:2.6mm">{a}{hb}{mb}</div>'


def grid_gaus5():
    x = np.arange(-2, 3)
    X, Y = np.meshgrid(x, x)
    G = np.exp(-(X ** 2 + Y ** 2) / 2) / (2 * np.pi)
    assert abs(G[2, 2] - 0.159) < 1e-3 and abs(G[0, 0] - 0.003) < 1e-3
    boje = {(r, c): f"rgba(31,78,140,{0.06 + 0.5 * G[r, c] / G.max():.3f})" for r in range(5) for c in range(5)}
    return f'<div class="mxrow">{fig(mx(G.tolist(), cw=10.5, ch=5.2, font=7.6, fmt=lambda v: f"{v:.3f}", boje=boje), "")}</div>'


GRIDS = {"kernel": grid_kernel, "okolina": grid_okolina, "box10": grid_box10, "gaus5": grid_gaus5}

# ------------------------------------------------------------ sklapanje
IMENA = {
    "zadatak1.py": "zadatak1.py",
    "zadatak1_adaptivno.py": "slika 3, adaptivno (nastavak istog fajla)",
    "zadatak2.py": "zadatak2.py",
    "zadatak3.py": "zadatak3.py",
    "zadatak3_dodatno.py": "dodatno (posle koda iznad)",
    "zadatak4.py": "zadatak4.py",
    "zadatak4_rucno.py": "ručno (posle importa iz zadatak4.py)",
}


def main():
    src = (B / "content.html").read_text(encoding="utf-8")

    def zameni_kod(m):
        ime = m.group(1)
        code = (B / "kod" / ime).read_text(encoding="utf-8")
        return blok_koda(code, IMENA.get(ime, ime), split=len(code.splitlines()) > 60)

    src = re.sub(r"\{\{code:([\w.]+)\}\}", zameni_kod, src)
    src = re.sub(r"\{\{grid:(\w+)\}\}", lambda m: GRIDS[m.group(1)](), src)
    src = re.sub(r"(<dt>.*?</dt>\s*<dd>.*?</dd>)", r'<div class="qa">\1</div>', src, flags=re.S)
    src = re.sub(r'<pre class="py">(.*?)</pre>', lambda m: blok_koda(html.unescape(m.group(1))), src, flags=re.S)
    assert "{{" not in src, re.findall(r"\{\{.*?\}\}", src)

    doc = f"""<!doctype html>
<html lang="sr-Latn">
<head>
<meta charset="utf-8">
<title>Računarski vid – Lab 1 – skripta</title>
<link rel="stylesheet" href="katex/katex.min.css">
<link rel="stylesheet" href="style.css">
</head>
<body>
{src}
</body>
</html>
"""
    OUT.mkdir(exist_ok=True)
    (OUT / "skripta.src.html").write_text(doc, encoding="utf-8")
    print("ok: out/skripta.src.html", len(doc) // 1024, "KB")


if __name__ == "__main__":
    main()
