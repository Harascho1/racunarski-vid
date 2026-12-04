"""
Lab 2 - Zadatak 4: Comic filter.

OSNOVNA VERZIJA (5 poena), tačno po koracima iz teksta:
  1. Gausov filter  -> manje šuma, da Canny ne bi hvatao zrnca
  2. Canny na zamućenoj sivoj slici  -> tanke ivice (pragovi nađeni eksperimentom)
  3. medijan filter na ULAZNOJ slici  -> ujednačene površine
  4. kvantizacija: 0-31 -> 16, 32-63 -> 48, ..., 224-255 -> 240  (8 nivoa po kanalu)
  5. podebljaj ivice (dilatacija) i oboji ih u crno

  Redosled: ivice se crtaju POSLEDNJE. Da je kvantizacija posle crtanja, crna (0) bi postala 16.

BONUS VERZIJA (svaka stavka je jedna "značajna novina"):
  B1. Canny po svakom kanalu boje (B, G, R) pa OR. Žuta šolja i plava pozadina imaju
      skoro istu sivu vrednost, pa ih Canny na sivoj slici ne razdvaja. U plavom kanalu je razlika ogromna.
  B2. Čišćenje ivica: izbaci sitne komade ivica (povezane komponente manje od MIN_IVICA piksela).
      Ostanu konture predmeta, nestanu "mrvice" od teksture kruške i stola.
  B3. Pojačanje zasićenosti (HSV, S * 1.4), jer stripovi imaju jarke boje.
  B4. Halftone (Ben-Day tačkice), kao na referentnoj slici: mreža tačaka zarotirana za 45°,
      tačka je veća gde je slika tamnija. Tako se senke crtaju tačkama, kao u štampanom stripu.

Pokretanje (iz foldera "Zadatak 4"):  python zadatak4.py
"""

from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent / "ulazna slika.png"  # slika je pored skripte
IZLAZ = Path(__file__).resolve().parent / "izlaz"
IZLAZ.mkdir(exist_ok=True)

GAUS_K, GAUS_SIGMA = 5, 1.5
CANNY_NIZI, CANNY_VISI = 20, 60  # sa 40/120 nestaje šolja (vidi z4_canny_pragovi.png)
MEDIJAN_K = 7
DEBLJINA = 3  # kernel za dilataciju ivica (3 -> linija ~3 px)

# bonus
CANNY_BOJA = (40, 120)  # po kanalu možemo više pragove, jer B1 hvata šolju i bez niskog praga
MIN_IVICA = 40  # komad ivice manji od ovoliko piksela se briše
ZASICENOST = 1.4
HALFTONE_KORAK = 7  # razmak tačaka u pikselima


def kvantizacija(img):
    """0-31 -> 16, 32-63 -> 48, ...: v // 32 kaže u kom je intervalu, * 32 + 16 je sredina intervala."""
    return (img // 32) * 32 + 16  # radi na uint8: najveće je 7 * 32 + 16 = 240


def podebljaj(ivice, k=DEBLJINA):
    return cv2.dilate(ivice, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))


def comic_osnovni(img):
    zamucena = cv2.GaussianBlur(img, (GAUS_K, GAUS_K), GAUS_SIGMA)  # 1.
    siva = cv2.cvtColor(zamucena, cv2.COLOR_BGR2GRAY)
    ivice = cv2.Canny(siva, CANNY_NIZI, CANNY_VISI, L2gradient=True)  # 2.
    glatka = cv2.medianBlur(img, MEDIJAN_K)  # 3.
    rez = kvantizacija(glatka)  # 4.
    rez[podebljaj(ivice) > 0] = 0  # 5. crne debele ivice
    return rez, ivice


# ---------------------------------------------------------------- bonus


def ivice_u_boji(zamucena):
    """B1: Canny na svakom kanalu posebno, pa OR. Hvata ivice između boja iste svetline."""
    ivice = np.zeros(zamucena.shape[:2], np.uint8)
    for c in range(3):
        ivice |= cv2.Canny(zamucena[:, :, c], *CANNY_BOJA, L2gradient=True)
    return ivice


def ocisti_ivice(ivice, min_piksela=MIN_IVICA):
    """B2: zadrži samo povezane komponente ivica sa bar min_piksela piksela."""
    n, oznake, stat, _ = cv2.connectedComponentsWithStats(ivice, connectivity=8)
    velike = np.zeros(n, bool)
    velike[1:] = stat[1:, cv2.CC_STAT_AREA] >= min_piksela  # 0 je pozadina, nju ne diramo
    return velike[oznake].astype(np.uint8) * 255


def pojacaj_zasicenost(img, faktor=ZASICENOST):
    """B3: S kanal u HSV-u puta faktor."""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * faktor, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)


def halftone(img, siva, korak=HALFTONE_KORAK):
    """B4: Ben-Day tačke. Poluprečnik tačke raste sa tamnoćom; tačka je ista boja, ali tamnija."""
    M, N = siva.shape
    y, x = np.mgrid[:M, :N].astype(np.float32)
    u = (x + y) / np.sqrt(2)  # mreža zarotirana za 45°, kao u štampi
    v = (x - y) / np.sqrt(2)
    du = (u % korak) - korak / 2  # udaljenost od centra najbliže tačke
    dv = (v % korak) - korak / 2
    rastojanje = np.sqrt(du ** 2 + dv ** 2)

    tamnoca = 1.0 - siva.astype(np.float32) / 255  # 0 = belo, 1 = crno
    poluprecnik = 0.5 * korak * np.sqrt(tamnoca)  # sqrt: površina tačke ~ tamnoća
    tacka = (rastojanje < poluprecnik) & (tamnoca > 0.25)  # najsvetlije delove ne diramo

    rez = img.copy()
    rez[tacka] = (rez[tacka] * 0.6).astype(np.uint8)
    return rez


def comic_bonus(img):
    zamucena = cv2.GaussianBlur(img, (GAUS_K, GAUS_K), GAUS_SIGMA)
    siva = cv2.cvtColor(zamucena, cv2.COLOR_BGR2GRAY)

    ivice = cv2.Canny(siva, CANNY_NIZI, CANNY_VISI, L2gradient=True) | ivice_u_boji(zamucena)  # B1
    ivice = ocisti_ivice(ivice)  # B2

    glatka = cv2.medianBlur(img, MEDIJAN_K)
    glatka = pojacaj_zasicenost(glatka)  # B3
    rez = kvantizacija(glatka)
    rez = halftone(rez, cv2.medianBlur(siva, MEDIJAN_K))  # B4
    rez[podebljaj(ivice) > 0] = 0
    return rez, ivice


# ---------------------------------------------------------------- glavni deo


def main():
    img = cv2.imread(str(ULAZ))
    if img is None:
        raise FileNotFoundError(ULAZ)
    print("ulaz:", img.shape, img.dtype)

    osnovni, ivice_o = comic_osnovni(img)
    bonus, ivice_b = comic_bonus(img)
    cv2.imwrite(str(IZLAZ / "z4_comic_osnovni.png"), osnovni)
    cv2.imwrite(str(IZLAZ / "z4_comic_bonus.png"), bonus)

    print("vrednosti posle kvantizacije:", np.unique(kvantizacija(img)))
    print("piksela ivica: osnovni", int((ivice_o > 0).sum()), " bonus", int((ivice_b > 0).sum()))

    # eksperiment sa pragovima Canny-ja (ovako su izabrani 20/60)
    siva = cv2.cvtColor(cv2.GaussianBlur(img, (GAUS_K, GAUS_K), GAUS_SIGMA), cv2.COLOR_BGR2GRAY)
    fig, ax = plt.subplots(2, 2, figsize=(14, 9.5))
    for a, (t1, t2) in zip(ax.ravel(), [(20, 60), (40, 120), (60, 180), (100, 250)]):
        a.imshow(255 - cv2.Canny(siva, t1, t2, L2gradient=True), cmap="gray")
        a.set_title(f"Canny {t1}/{t2}")
        a.axis("off")
    fig.tight_layout()
    fig.savefig(IZLAZ / "z4_canny_pragovi.png", dpi=80)

    rgb = lambda s: cv2.cvtColor(s, cv2.COLOR_BGR2RGB)
    fig, ax = plt.subplots(2, 2, figsize=(16, 11))
    paneli = [(rgb(img), "ulaz"), (255 - ivice_o, f"Canny {CANNY_NIZI}/{CANNY_VISI} na sivoj"),
              (rgb(osnovni), "osnovni comic (5 koraka)"), (rgb(bonus), "bonus: B1-B4")]
    for a, (s, naslov) in zip(ax.ravel(), paneli):
        a.imshow(s, cmap="gray")
        a.set_title(naslov)
        a.axis("off")
    fig.tight_layout()
    fig.savefig(IZLAZ / "z4_pregled.png", dpi=90)
    print("Sačuvano u:", IZLAZ)
    plt.show()


if __name__ == "__main__":
    main()
