"""Pravi knowledge/slike/sigma.png (slika uz knowledge/standardna_devijacija.md).

Pokretanje iz korena repoa:  python knowledge/slike/sigma_slika.py
"""

from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

KOREN = Path(__file__).resolve().parents[2]  # koren repoa
rng = np.random.default_rng(0)


def gaus(x, s):
    return np.exp(-x**2 / (2 * s**2)) / (np.sqrt(2 * np.pi) * s)


img = cv2.imread(str(KOREN / "labs/lab1/Zadatak 2/primer.png"), cv2.IMREAD_GRAYSCALE)
isecak = img[950:1350, 850:1250]  # Velika crvena pega

fig = plt.figure(figsize=(14, 7.5))
gs = fig.add_gridspec(2, 12, height_ratios=[1, 1.1])

ax = fig.add_subplot(gs[0, 0:4])
x = np.linspace(-6, 6, 600)
for s, boja in [(0.5, "tab:red"), (1, "tab:blue"), (2, "tab:green")]:
    ax.plot(x, gaus(x, s), color=boja, label=f"σ = {s}")
    ax.plot([-s, s], [gaus(s, s)] * 2, "o", color=boja, ms=4)
ax.set_title("Gausova kriva: veća σ = šira i niža\n(tačke su na ±σ)")
ax.set_xlabel("x (pikseli od centra)")
ax.legend()

ax = fig.add_subplot(gs[0, 4:8])
ax.plot(x, gaus(x, 1), color="black")
for k, alfa, udeo in [(3, 0.15, "99,7 %"), (2, 0.3, "95 %"), (1, 0.5, "68 %")]:
    m = np.abs(x) <= k
    ax.fill_between(x[m], gaus(x[m], 1), color="tab:blue", alpha=alfa)
    ax.text(0, 0.03 + 0.1 * (3 - k), f"±{k}σ: {udeo}", ha="center", fontsize=9)
ax.set_xlim(-4, 4)
ax.set_title("Pravilo 68–95–99,7 (σ = 1)\nzato je polu-širina kernela ≈ 3σ")

ax = fig.add_subplot(gs[0, 8:12])
for s, boja in [(10, "tab:blue"), (40, "tab:orange")]:
    ax.hist(rng.normal(0, s, 100_000), bins=200, range=(-150, 150), density=True,
            color=boja, alpha=0.6, label=f"np.random.normal(0, {s})")
ax.set_title("Šum: σ = jačina šuma\n(u nivoima sive)")
ax.legend(fontsize=8)

paneli = [
    ("original", isecak),
    ("GaussianBlur, σ = 2", cv2.GaussianBlur(isecak, (0, 0), 2)),
    ("GaussianBlur, σ = 6", cv2.GaussianBlur(isecak, (0, 0), 6)),
    ("+ šum σ = 30", np.clip(isecak + rng.normal(0, 30, isecak.shape), 0, 255).astype(np.uint8)),
]
for i, (naslov, p) in enumerate(paneli):
    ax = fig.add_subplot(gs[1, 3 * i:3 * i + 3])
    ax.imshow(p, cmap="gray", vmin=0, vmax=255)
    ax.set_title(naslov)
    ax.axis("off")

fig.tight_layout()
izlaz = KOREN / "knowledge/slike/sigma.png"
fig.savefig(izlaz, dpi=90)
print("sačuvano:", izlaz)
