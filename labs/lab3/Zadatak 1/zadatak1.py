"""
Lab 3: panorama od 3 delimično preklopljene slike (SIFT + RANSAC + warpPerspective).

Koraci:
  1. SIFT na sivoj slici: ključne tačke i deskriptor (vektor od 128 brojeva) za svaku tačku.
  2. Uparivanje: za svaki deskriptor jedne slike nađu se 2 najbliža u drugoj (knnMatch, k=2).
     Loweov test: par ostaje samo ako je najbliži jasno bolji od drugog (d1 < 0.75 * d2).
  3. RANSAC (cv2.findHomography): iz parova odredi homografiju H (3x3) i odbaci lažne parove.
     Homografiji trebaju 4 para tačaka (slajd „Modeli 2D transformacija“).
  4. Srednja slika je referentna: levu i desnu preslikamo (cv2.warpPerspective) u njenu ravan.
     Platno se pravi tako da sve tri stanu: uglovi svake slike se preslikaju sa H, uzme se min/max,
     a pomeraj T pomeri sve u pozitivne koordinate.
  5. Spajanje:
     - osnovno: svaka slika se nalepi preko prethodne, srednja ide poslednja;
     - glatko: na preklopu se uzima ponderisana sredina, težina je udaljenost od ivice slike
       (distanceTransform), pa se šavovi ne vide.

Zašto srednja, a ne leva slika kao referentna?
  Sa levom kao referentnom desna slika ide kroz dve homografije (3 -> 2 -> 1) i jako se razvuče
  (kao u primeru rezultata sa sajta). Sa srednjom su obe krajnje slike samo jedan korak daleko.

Pokretanje:  python zadatak1.py   (slike slika1.jpg, slika2.jpg, slika3.jpg su pored skripte, s leva na desno)
"""

from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent
IZLAZ = ULAZ / "izlaz"
IZLAZ.mkdir(exist_ok=True)

SLIKE = ["slika1.jpg", "slika2.jpg", "slika3.jpg"]  # leva, srednja, desna
LOWE_ODNOS = 0.75  # Loweov test: najbliži sused mora biti < 0.75 * drugi najbliži
RANSAC_PRAG = 5.0  # u pikselima: par je „pravi“ (inlier) ako se posle H promaši za manje od 5 px
MIN_PAROVA = 10  # manje od ovoga: slike se ne preklapaju dovoljno


def ucitaj(ime):
    img = cv2.imread(str(ULAZ / ime))
    if img is None:
        raise FileNotFoundError(ULAZ / ime)
    return img


def sift_ficeri(sift, img):
    siva = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return sift.detectAndCompute(siva, None)  # (ključne tačke, deskriptori N x 128)


def upari(des_a, des_b):
    """Parovi a -> b koji prođu Loweov test odnosa."""
    bf = cv2.BFMatcher(cv2.NORM_L2)  # SIFT deskriptori se porede euklidskom daljinom
    parovi = bf.knnMatch(des_a, des_b, k=2)
    return [m for m, n in (p for p in parovi if len(p) == 2) if m.distance < LOWE_ODNOS * n.distance]


def homografija(kp_a, kp_b, parovi):
    """H koja slika a preslikava u ravan slike b, nađena RANSAC-om."""
    if len(parovi) < MIN_PAROVA:
        raise RuntimeError(f"premalo parova ({len(parovi)}), slike se ne preklapaju")
    src = np.float32([kp_a[m.queryIdx].pt for m in parovi]).reshape(-1, 1, 2)
    dst = np.float32([kp_b[m.trainIdx].pt for m in parovi]).reshape(-1, 1, 2)
    H, maska = cv2.findHomography(src, dst, cv2.RANSAC, RANSAC_PRAG)
    return H, maska.ravel().astype(bool)  # maska: True = pravi par (inlier)


def crtaj_parove(img_a, kp_a, img_b, kp_b, parovi, pravi):
    """Lažni parovi crveno, pravi (posle RANSAC-a) zeleno."""
    flag = cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS
    out = cv2.drawMatches(img_a, kp_a, img_b, kp_b, parovi, None, matchColor=(0, 0, 255),
                          matchesMask=(~pravi).astype(int).tolist(), flags=flag)
    return cv2.drawMatches(img_a, kp_a, img_b, kp_b, parovi, out, matchColor=(0, 255, 0),
                           matchesMask=pravi.astype(int).tolist(),
                           flags=flag | cv2.DrawMatchesFlags_DRAW_OVER_OUTIMG)


def platno(slike, homografije):
    """Veličina platna i pomeraj T tako da sve preslikane slike stanu."""
    uglovi = []
    for img, H in zip(slike, homografije):
        h, w = img.shape[:2]
        u = np.float32([[0, 0], [w, 0], [w, h], [0, h]]).reshape(-1, 1, 2)
        uglovi.append(cv2.perspectiveTransform(u, H).reshape(-1, 2))
    uglovi = np.vstack(uglovi)
    x_min, y_min = np.floor(uglovi.min(axis=0)).astype(int)
    x_max, y_max = np.ceil(uglovi.max(axis=0)).astype(int)
    T = np.array([[1, 0, -x_min], [0, 1, -y_min], [0, 0, 1]], dtype=np.float64)
    return T, (x_max - x_min, y_max - y_min)


def preslikaj(slike, homografije):
    """warpPerspective svake slike na zajedničko platno, uz masku gde slika postoji."""
    T, velicina = platno(slike, homografije)
    preslikane, maske = [], []
    for img, H in zip(slike, homografije):
        M = T @  H
        preslikane.append(cv2.warpPerspective(img, M, velicina))
        cela = np.full(img.shape[:2], 255, np.uint8)
        maska = cv2.warpPerspective(cela, M, velicina, flags=cv2.INTER_NEAREST)
        # skupi masku za 2 px: interpolacija na samoj ivici meša sliku sa crnom pozadinom
        maske.append(cv2.erode(maska, np.ones((5, 5), np.uint8)))
    return preslikane, maske


def spoji_osnovno(preslikane, maske, redosled):
    pano = np.zeros_like(preslikane[0])
    for i in redosled:
        pano[maske[i] > 0] = preslikane[i][maske[i] > 0]
    return pano


def spoji_glatko(preslikane, maske):
    """Feathering: težina piksela = udaljenost od ivice svoje slike."""
    suma = np.zeros(preslikane[0].shape, np.float64)
    tezine = np.zeros(maske[0].shape, np.float64)
    for img, maska in zip(preslikane, maske):
        w = cv2.distanceTransform(maska, cv2.DIST_L2, 3).astype(np.float64)
        suma += w[:, :, None] * img
        tezine += w
    pano = suma / np.maximum(tezine, 1e-9)[:, :, None]
    return np.clip(pano + 0.5, 0, 255).astype(np.uint8)


def main():
    slike = [ucitaj(ime) for ime in SLIKE]
    print("ulaz:", [s.shape for s in slike])

    sift = cv2.SIFT_create()
    ficeri = [sift_ficeri(sift, s) for s in slike]
    for ime, (kp, _) in zip(SLIKE, ficeri):
        print(f"  {ime}: {len(kp)} SIFT tačaka")

    REF = 1  # srednja slika
    homografije = [None, np.eye(3), None]
    for i in (0, 2):
        (kp_a, des_a), (kp_b, des_b) = ficeri[i], ficeri[REF]
        parovi = upari(des_a, des_b)
        H, pravi = homografija(kp_a, kp_b, parovi)
        homografije[i] = H
        print(f"{SLIKE[i]} -> {SLIKE[REF]}: {len(parovi)} parova posle Loweovog testa, "
              f"RANSAC zadržao {pravi.sum()} ({100 * pravi.mean():.0f}%)")
        print("  H =", np.array2string(H, precision=4, suppress_small=True).replace("\n", "\n      "))
        cv2.imwrite(str(IZLAZ / f"parovi_{i + 1}_{REF + 1}.png"),
                    crtaj_parove(slike[i], kp_a, slike[REF], kp_b, parovi, pravi))

    preslikane, maske = preslikaj(slike, homografije)
    osnovno = spoji_osnovno(preslikane, maske, redosled=[0, 2, REF])  # srednja poslednja, preko svih
    glatko = spoji_glatko(preslikane, maske)
    cv2.imwrite(str(IZLAZ / "panorama.png"), osnovno)  # ← REZULTAT ZADATKA
    cv2.imwrite(str(IZLAZ / "panorama_glatko.png"), glatko)
    print("panorama:", osnovno.shape, " sačuvano u:", IZLAZ)

    # prikaz preko matplotlib-a: radi i sa opencv-python-headless (tamo cv2.imshow ne postoji)
    fig, ax = plt.subplots(2, 1, figsize=(12, 10))
    for a, (s, naslov) in zip(ax, ((osnovno, "panorama (osnovno spajanje)"), (glatko, "panorama (glatko spajanje)"))):
        a.imshow(cv2.cvtColor(s, cv2.COLOR_BGR2RGB))
        a.set_title(naslov)
        a.axis("off")
    fig.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
