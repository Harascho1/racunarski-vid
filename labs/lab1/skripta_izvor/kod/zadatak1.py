import cv2
import numpy as np
import matplotlib.pyplot as plt


def prikazi(slike, naslovi):
    plt.figure(figsize=(5 * len(slike), 5))
    for i, (s, t) in enumerate(zip(slike, naslovi)):
        plt.subplot(1, len(slike), i + 1)
        plt.imshow(cv2.cvtColor(s, cv2.COLOR_BGR2RGB))  # OpenCV čuva BGR
        plt.title(t)
        plt.axis("off")
    plt.show()


s1 = cv2.imread("Zadatak 1/slika 1.png")
s2 = cv2.imread("Zadatak 1/slika 2.png")
s3 = cv2.imread("Zadatak 1/slika 3.png")

# slika 1: Gausov šum (sitno zrnce svuda) -> Gausov filter
r1 = cv2.GaussianBlur(s1, (9, 9), 2)
# BONUS (nije rađen na vežbama): Non-Local Means
r1b = cv2.fastNlMeansDenoisingColored(s1, None, 10, 10, 7, 21)

# slika 2: so i biber (retke crne i bele tačke) -> medijan
r2 = cv2.medianBlur(s2, 5)

# slika 3: gust impulsni šum + mrlje -> medijan, prozor raste 5 -> 9 -> 15
r3 = cv2.medianBlur(cv2.medianBlur(cv2.medianBlur(s3, 5), 9), 15)

prikazi([s1, r1, r1b], ["slika 1", "Gaus 9x9, sigma=2", "BONUS: NL-means"])
prikazi([s2, r2], ["slika 2", "medijan 5x5"])
prikazi([s3, r3], ["slika 3", "medijan 5 -> 9 -> 15"])
