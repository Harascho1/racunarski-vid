"""
Lab 2 - Zadatak 2: segmentacija bakarnog novčića.

Izlaz: binarna maska, bakarni novčić = 255, srebrni novčići i pozadina = 0.

Koraci:
  1. PRAG na sivoj slici (Otsu)      -> svi novčići, ali sa rupama od odsjaja.
  2. ZATVARANJE + POPUNJAVANJE RUPA  -> MASKA: puni novčići.
     OTVARANJE                       -> nestanu tačkice šuma sa pozadine.
  3. MARKER = crvenkasti pikseli (LAB kanal a* > prag). Ima ih samo bakarni novčić.
  4. REKONSTRUKCIJA(marker, maska)   -> od par crvenih piksela dobije se ceo bakarni novčić.

Pokretanje (iz foldera "Zadatak 2"):  python zadatak2.py
"""

from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent / "coins.png"
IZLAZ = Path(__file__).resolve().parent / "izlaz"
IZLAZ.mkdir(exist_ok=True)

ZATVARANJE_K = 5  # spoji sitne prekide na ivici novčića; manje od razmaka između novčića
OTVARANJE_K = 9   # veće od tačkica šuma, mnogo manje od novčića (~90 px)
PRAG_CRVENO = 8   # a* > 8 je crvenkasto. OpenCV čuva a* + 128. Bakar ima a* oko 13, srebro oko 0


def elipsa(k):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))


def rekonstrukcija(marker, maska):
    """Marker se širi dilatacijom, ali posle svakog koraka AND sa maskom, dok se ne ustali."""
    kernel = np.ones((3, 3), np.uint8)
    marker = cv2.bitwise_and(marker, maska)
    while True:
        prosiren = cv2.bitwise_and(cv2.dilate(marker, kernel), maska)
        if np.array_equal(prosiren, marker):
            return prosiren
        marker = prosiren


def popuni_rupe(binarna):
    """Prava pozadina je ona do koje se stiže sa ivice slike; sve ostalo su novčići i njihove rupe."""
    pozadina = cv2.bitwise_not(binarna)
    ivica = np.zeros_like(binarna)
    ivica[[0, -1], :] = 255
    ivica[:, [0, -1]] = 255
    return cv2.bitwise_not(rekonstrukcija(ivica, pozadina))


def segmentacija(img):
    # 1. novčići su tamniji od pozadine, zato INV: tamno -> 255
    siva = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    prag, sa_rupama = cv2.threshold(siva, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # 2. maska punih novčića
    zatvoreno = cv2.morphologyEx(sa_rupama, cv2.MORPH_CLOSE, elipsa(ZATVARANJE_K))
    maska = cv2.morphologyEx(popuni_rupe(zatvoreno), cv2.MORPH_OPEN, elipsa(OTVARANJE_K))

    # 3. marker: crvenkasti pikseli. LAB: L = svetlina, a* = zeleno/crveno, b* = plavo/žuto
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    crveno = (lab[:, :, 1] > 128 + PRAG_CRVENO).astype(np.uint8) * 255
    marker = cv2.bitwise_and(crveno, maska)

    # 4. rekonstrukcija
    bakarni = rekonstrukcija(marker, maska)
    return dict(prag=prag, siva=siva, sa_rupama=sa_rupama, maska=maska, marker=marker, bakarni=bakarni)


def main():
    img = cv2.imread(str(ULAZ))
    if img is None:
        raise FileNotFoundError(ULAZ)
    r = segmentacija(img)
    cv2.imwrite(str(IZLAZ / "z2_bakarni.png"), r["bakarni"])  # ← REZULTAT ZADATKA

    broj = lambda m: cv2.connectedComponents(m)[0] - 1  # oznaka 0 je pozadina
    print(f"ulaz: {img.shape}, Otsu prag: {r['prag']:.0f}")
    print(f"objekata posle praga: {broj(r['sa_rupama'])}, u masci: {broj(r['maska'])}, bakarnih: {broj(r['bakarni'])}")
    x, y, w, h = cv2.boundingRect(r["bakarni"])
    print(f"bakarni: x={x}, y={y}, {w}x{h} px, površina {cv2.countNonZero(r['bakarni'])} px, "
          f"marker {cv2.countNonZero(r['marker'])} px")

    oznaceno = img.copy()
    konture, _ = cv2.findContours(r["bakarni"], cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(oznaceno, konture, -1, (0, 200, 0), 3)

    rgb = lambda s: cv2.cvtColor(s, cv2.COLOR_BGR2RGB)
    paneli = [(rgb(img), "ulaz"), (r["sa_rupama"], "1. Otsu prag"), (r["maska"], "2. maska: puni novčići"),
              (r["marker"], "3. marker: a* > 8"), (r["bakarni"], "4. REZULTAT: bakarni"), (rgb(oznaceno), "provera na ulazu")]
    fig, ax = plt.subplots(2, 3, figsize=(14, 8))
    for a, (s, naslov) in zip(ax.ravel(), paneli):
        a.imshow(s, cmap="gray", interpolation="nearest")
        a.set_title(naslov)
        a.axis("off")
    fig.tight_layout()
    fig.savefig(IZLAZ / "z2_pregled.png", dpi=90)
    print("Sačuvano u:", IZLAZ)
    plt.show()


if __name__ == "__main__":
    main()
