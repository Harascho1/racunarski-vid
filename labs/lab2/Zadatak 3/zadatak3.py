"""
Lab 2 - Zadatak 3: segmentacija BELIH zvezda na noćnom nebu.

Izlaz: binarna maska, bele zvezde = 255, sve ostalo (žute zvezde, planete, Mesec, oblaci) = 0.

Koraci:
  1. TOP-HAT (siva - otvaranje(siva)) izvuče sve sitno i svetlo = sve zvezde.
     Oblaci (veliki i glatki) i planete/Mesec (veći od strukturnog elementa) nestanu.
  2. Prag na top-hat-u  ->  MASKA svih zvezda (bele + žute).
  3. Dodatak: izbaci okolinu Meseca i planeta. Top-hat ostavi sitne svetle detalje
     teksture Meseca (krateri), a oni bi izgledali kao bele zvezde.
  4. MARKER = pikseli maske koji su sigurno ŽUTI (LAB kanal b* > prag).
  5. REKONSTRUKCIJA(marker, maska) = cele žute zvezde.
  6. BELE ZVEZDE = maska - žute zvezde.

Zašto marker od žutih, a ne od belih piksela?
  Žute zvezde imaju presvetljen, skoro beo centar (R = G = 255), pa bi "beli" marker ušao i u
  njih. Žuti oreol (rub) ima SVAKA žuta zvezda, a nijedna bela ga nema. Zato je žuto
  sigurniji znak. Brojke su u ispisu (funkcija uporedi_sa_belim_markerom).

Pokretanje (iz foldera "Zadatak 3"):  python zadatak3.py
"""

from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent / "nebo.png"  # slika je pored skripte
IZLAZ = Path(__file__).resolve().parent / "izlaz"
IZLAZ.mkdir(exist_ok=True)

TOPHAT_K = 15  # strukturni element: veći od zvezde (~6 px), manji od planete (~80 px)
PRAG_ZVEZDA = 30  # prag na top-hat-u. Šum pozadine je < 8 za 99% piksela
PRAG_VELIKA_TELA = 140  # posle otvaranja ostanu samo velika tela. Mesec i planete su > 140, oblaci < 100
PRAG_ZUTO = 14  # b* > 14 je žuto. OpenCV čuva b* + 128, pa je uslov lab[:, :, 2] > 128 + 14


def rekonstrukcija(marker, maska):
    """Morfološka rekonstrukcija dilatacijom (kao na vežbama).

    Marker se širi dilatacijom, ali posle svakog koraka AND sa maskom, pa ne može da izađe
    iz objekta maske. Kraj kada se ništa više ne menja (zasićenje).
    Kernel je 3x3: marker sme da pređe samo na DODIRNI piksel. Sa većim kernelom (npr. 7x7
    sa vežbi) marker bi preskočio prazninu od par piksela i "zarazio" susednu belu zvezdu.
    """
    kernel = np.ones((3, 3), np.uint8)
    marker = cv2.bitwise_and(marker, maska)
    while True:
        prosiren = cv2.bitwise_and(cv2.dilate(marker, kernel), maska)
        if np.array_equal(prosiren, marker):
            return prosiren
        marker = prosiren


def segmentacija(img):
    siva = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 1. top-hat = siva - otvaranje(siva)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (TOPHAT_K, TOPHAT_K))
    otvorena = cv2.morphologyEx(siva, cv2.MORPH_OPEN, k)  # zvezde nestanu, ostanu oblaci i velika tela
    tophat = cv2.subtract(siva, otvorena)  # isto što i cv2.morphologyEx(siva, cv2.MORPH_TOPHAT, k)

    # 2. maska svih zvezda
    _, sve_zvezde = cv2.threshold(tophat, PRAG_ZVEZDA, 255, cv2.THRESH_BINARY)

    # 3. izbaci Mesec i planete (i malo oko njih)
    _, velika_tela = cv2.threshold(otvorena, PRAG_VELIKA_TELA, 255, cv2.THRESH_BINARY)
    velika_tela = cv2.dilate(velika_tela, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
    maska = cv2.bitwise_and(sve_zvezde, cv2.bitwise_not(velika_tela))

    # 4. marker: žuti pikseli unutar maske. LAB: L = svetlina, a* = zeleno/crveno, b* = plavo/žuto
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    zuto = (lab[:, :, 2] > 128 + PRAG_ZUTO).astype(np.uint8) * 255
    marker = cv2.bitwise_and(zuto, maska)

    # 5. rekonstrukcija: od par žutih piksela -> cele žute zvezde
    zute_zvezde = rekonstrukcija(marker, maska)

    # 6. bele = sve - žute
    bele_zvezde = cv2.subtract(maska, zute_zvezde)

    return dict(siva=siva, tophat=tophat, sve_zvezde=sve_zvezde, velika_tela=velika_tela,
                maska=maska, marker=marker, zute=zute_zvezde, bele=bele_zvezde)


def broj_objekata(binarna):
    n, _ = cv2.connectedComponents(binarna, connectivity=8)
    return n - 1  # oznaka 0 je pozadina


def uporedi_sa_belim_markerom(img, r):
    """Šta bi bilo da je marker 'beli piksel' (b* blizu 0 i svetao)? Za objašnjenje."""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    belo = ((np.abs(lab[:, :, 2].astype(int) - 128) < 6) & (r["siva"] > 150)).astype(np.uint8) * 255
    direktno = rekonstrukcija(cv2.bitwise_and(belo, r["maska"]), r["maska"])
    pogresne = cv2.bitwise_and(direktno, r["zute"])  # žute zvezde koje bi ušle kao bele
    print(f"  direktan 'beli' marker: {broj_objekata(direktno)} zvezda, od toga "
          f"{broj_objekata(pogresne)} ŽUTIH (greška), a promašio bi "
          f"{broj_objekata(r['bele']) - broj_objekata(cv2.bitwise_and(direktno, r['bele']))} belih")


def main():
    img = cv2.imread(str(ULAZ))
    if img is None:
        raise FileNotFoundError(ULAZ)
    print("ulaz:", img.shape, img.dtype)

    r = segmentacija(img)
    cv2.imwrite(str(IZLAZ / "z3_bele_zvezde.png"), r["bele"])  # ← REZULTAT ZADATKA

    sve_bez_izbacivanja = broj_objekata(r["sve_zvezde"])
    print(f"top-hat > {PRAG_ZVEZDA}: {sve_bez_izbacivanja} objekata "
          f"(od toga {sve_bez_izbacivanja - broj_objekata(r['maska'])} na Mesecu i planetama)")
    print(f"zvezda ukupno: {broj_objekata(r['maska'])}, žutih: {broj_objekata(r['zute'])}, "
          f"BELIH: {broj_objekata(r['bele'])}")
    uporedi_sa_belim_markerom(img, r)

    # pregled: bele zvezde zeleno, žute crveno
    pregled = img.copy()
    for binarna, boja in ((r["bele"], (0, 255, 0)), (r["zute"], (0, 0, 255))):
        n, _, _, centri = cv2.connectedComponentsWithStats(binarna, connectivity=8)
        for x, y in centri[1:]:
            cv2.circle(pregled, (int(x), int(y)), 7, boja, 1)
    cv2.imwrite(str(IZLAZ / "z3_oznaceno.png"), pregled)

    # -------------------------------------------------------- prikaz
    debelo = lambda m: cv2.dilate(m, np.ones((5, 5), np.uint8))  # samo za prikaz, tačke su sitne
    y0, x0, d = 0, 0, 320  # isečak gore levo za uvećan prikaz
    isecak = lambda s: s[y0:y0 + d, x0:x0 + d]
    rgb = lambda s: cv2.cvtColor(s, cv2.COLOR_BGR2RGB)

    paneli = [
        (rgb(img), "ulaz"),
        (r["tophat"], "1. top-hat (siva - otvaranje)"),
        (debelo(r["sve_zvezde"]), "2. prag: sve zvezde + ostaci Meseca"),
        (debelo(r["maska"]), "3. maska (bez Meseca i planeta)"),
        (debelo(r["marker"]), "4. marker: žuti pikseli"),
        (debelo(r["bele"]), "6. REZULTAT: bele zvezde"),
        (rgb(isecak(img)), "isečak: ulaz"),
        (isecak(r["zute"]), "isečak: 5. rekonstrukcija = žute"),
        (isecak(r["bele"]), "isečak: bele zvezde"),
    ]
    fig, ax = plt.subplots(3, 3, figsize=(14, 14))
    for a, (s, naslov) in zip(ax.ravel(), paneli):
        a.imshow(s, cmap="gray", interpolation="nearest")
        a.set_title(naslov)
        a.axis("off")
    fig.tight_layout()
    fig.savefig(IZLAZ / "z3_pregled.png", dpi=90)
    print("Sačuvano u:", IZLAZ)
    plt.show()


if __name__ == "__main__":
    main()
