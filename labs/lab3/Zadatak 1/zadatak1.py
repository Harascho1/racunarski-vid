from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent
IZLAZ = ULAZ / "izlaz"
IZLAZ.mkdir(exist_ok=True)

LOWE_ODNOS = 0.75
RANSAC_PRAG = 5.0  # u pikselima
MIN_PAROVA = 10


def ucitaj(ime):
    img = cv2.imread(str(ULAZ / ime))
    if img is None:
        raise FileNotFoundError(ULAZ / ime)
    return img


def homografija(img_a, img_b):
    """Matrica H koja sliku a prebacuje u ravan slike b."""
    sift = cv2.SIFT_create()
    kp_a, des_a = sift.detectAndCompute(cv2.cvtColor(img_a, cv2.COLOR_BGR2GRAY), None)
    kp_b, des_b = sift.detectAndCompute(cv2.cvtColor(img_b, cv2.COLOR_BGR2GRAY), None)

    # Loweov test: najbliži deskriptor mora biti jasno bliži od drugog
    parovi = []
    for prvi, drugi in cv2.BFMatcher(cv2.NORM_L2).knnMatch(des_a, des_b, k=2):
        if prvi.distance < LOWE_ODNOS * drugi.distance:
            parovi.append(prvi)
    if len(parovi) < MIN_PAROVA:
        raise RuntimeError(f"premalo parova ({len(parovi)}), slike se ne preklapaju")

    src = np.float32([kp_a[p.queryIdx].pt for p in parovi])
    dst = np.float32([kp_b[p.trainIdx].pt for p in parovi])
    H, pravi = cv2.findHomography(src, dst, cv2.RANSAC, RANSAC_PRAG)
    print(f"parova: {len(parovi)}, RANSAC zadržao: {pravi.sum()}")
    return H


def platno(slike, homografije):
    """Pomeraj T i veličina platna na koje staju sve preslikane slike."""
    uglovi = []
    for img, H in zip(slike, homografije):
        h, w = img.shape[:2]
        uglovi.append(cv2.perspectiveTransform(np.float32([[[0, 0], [w, 0], [w, h], [0, h]]]), H)[0])
    uglovi = np.vstack(uglovi)
    x_min, y_min = np.floor(uglovi.min(axis=0)).astype(int)
    x_max, y_max = np.ceil(uglovi.max(axis=0)).astype(int)
    T = np.float64([[1, 0, -x_min], [0, 1, -y_min], [0, 0, 1]])
    return T, (int(x_max - x_min), int(y_max - y_min))


leva, srednja, desna = ucitaj("slika1.jpg"), ucitaj("slika2.jpg"), ucitaj("slika3.jpg")

# srednja ostaje gde jeste, a ide poslednja da bi bila preko ostalih
slike = [leva, desna, srednja]
homografije = [homografija(leva, srednja), homografija(desna, srednja), np.eye(3)]
T, velicina = platno(slike, homografije)

osnovno = np.zeros((velicina[1], velicina[0], 3), np.uint8)
suma = np.zeros(osnovno.shape)
tezine = np.zeros(osnovno.shape)
for img, H in zip(slike, homografije):
    preslikana = cv2.warpPerspective(img, T @ H, velicina)
    bela = np.full(img.shape[:2], 255, np.uint8)
    maska = cv2.warpPerspective(bela, T @ H, velicina, flags=cv2.INTER_NEAREST)
    maska = cv2.erode(maska, np.ones((5, 5), np.uint8))  # skini ivicu, tu se slika meša sa crnim

    osnovno[maska > 0] = preslikana[maska > 0]

    # glatko spajanje: težina piksela je udaljenost od ivice njegove slike
    tezina = cv2.distanceTransform(maska, cv2.DIST_L2, 3)[:, :, None]
    suma += tezina * preslikana
    tezine += tezina
glatko = (suma / np.maximum(tezine, 1e-9) + 0.5).astype(np.uint8)

cv2.imwrite(str(IZLAZ / "panorama.png"), osnovno)
cv2.imwrite(str(IZLAZ / "panorama_glatko.png"), glatko)

plt.figure(figsize=(12, 10))
for i, (slika, naslov) in enumerate([(osnovno, "osnovno spajanje"), (glatko, "glatko spajanje")]):
    plt.subplot(2, 1, i + 1)
    plt.imshow(cv2.cvtColor(slika, cv2.COLOR_BGR2RGB))
    plt.title(naslov)
    plt.axis("off")
plt.show()
