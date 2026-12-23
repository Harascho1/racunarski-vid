"""Lab 4: praćenje automobila i smer kretanja (PREMA kameri / OD kamere).

1. YOLO na svakom frejmu nađe automobile, a ByteTrack im dodeli stalan ID (kao na računskim vežbama).
2. Za svaki ID pamtimo visinu centra okvira (y) u poslednjih PROZOR frejmova.
3. Kroz te tačke provučemo pravu. Kamera gleda niz ulicu odozgo, pa važi:
       y raste (auto ide naniže po slici)  -> PREMA kameri
       y opada (auto ide naviše po slici)  -> OD kamere
       y se skoro ne menja                 -> STOJI (npr. parkiran)

Pokretanje:  python zadatak1.py                 (prozor + snimak u izlaz/, q prekida)
             python zadatak1.py --bez-prozora   (samo snimak)
"""
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

OVDE = Path(__file__).resolve().parent
IZLAZ = OVDE / "izlaz"
MODEL = OVDE / "yolo26s.pt"  # ako ga nema, ultralytics ga sam skine

KLASE = [2, 5, 7]    # COCO: 2 = automobil, 5 = autobus, 7 = kamion
SIRINA_ULAZA = 1280  # na 640 se gube mali, daleki automobili
POUZDANOST = 0.25

PROZOR = 24          # koliko poslednjih frejmova gledamo (24 fps -> 1 sekunda)
MIN_TACAKA = 6       # sa manje tačaka smer se još ne zna
PRAG = 0.08          # pomeraj u prozoru, kao deo visine okvira; ispod toga auto stoji
MAX_IZGUBLJEN = 30   # posle toliko frejmova bez detekcije brišemo istoriju

BOJE = {"PREMA": (0, 200, 0), "OD": (0, 0, 255), "STOJI": (170, 170, 170), None: (255, 255, 255)}


def odredi_smer(istorija):
    """istorija: niz (frejm, y centra, visina okvira). Vraća "PREMA", "OD", "STOJI" ili None."""
    if len(istorija) < MIN_TACAKA:
        return None
    t, y, visina = np.array(istorija, dtype=float).T
    nagib = np.polyfit(t, y, 1)[0]              # pikseli po frejmu
    pomeraj = nagib * PROZOR / visina.mean()    # deljenje visinom: isti prag za bliske i daleke
    if pomeraj > PRAG:
        return "PREMA"
    if pomeraj < -PRAG:
        return "OD"
    return "STOJI"


def nacrtaj(frejm, okvir, track_id, smer):
    x1, y1, x2, y2 = (int(v) for v in okvir)
    boja = BOJE[smer]
    cv2.rectangle(frejm, (x1, y1), (x2, y2), boja, 1 if smer in ("STOJI", None) else 2)
    if smer is None:
        return
    velicina = float(np.clip((x2 - x1) / 150, 0.35, 0.8))  # manji auto -> manja slova
    tekst = f"{smer} {track_id}" if x2 - x1 > 60 else smer
    (sirina, visina), _ = cv2.getTextSize(tekst, cv2.FONT_HERSHEY_SIMPLEX, velicina, 1)
    x = max(0, min(x1, frejm.shape[1] - sirina - 4))  # natpis ostaje unutar slike
    y = max(y1, visina + 6)
    cv2.rectangle(frejm, (x, y - visina - 6), (x + sirina + 4, y), boja, -1)
    cv2.putText(frejm, tekst, (x + 2, y - 4), cv2.FONT_HERSHEY_SIMPLEX, velicina,
                (0, 0, 0) if smer == "STOJI" else (255, 255, 255), 1, cv2.LINE_AA)


def main():
    prozor = "--bez-prozora" not in sys.argv
    IZLAZ.mkdir(exist_ok=True)

    model = YOLO(str(MODEL))
    ulaz = cv2.VideoCapture(str(OVDE / "cars.mp4"))
    if not ulaz.isOpened():
        raise FileNotFoundError(OVDE / "cars.mp4")
    fps = ulaz.get(cv2.CAP_PROP_FPS)
    velicina = (int(ulaz.get(cv2.CAP_PROP_FRAME_WIDTH)), int(ulaz.get(cv2.CAP_PROP_FRAME_HEIGHT)))
    ukupno = int(ulaz.get(cv2.CAP_PROP_FRAME_COUNT))
    izlaz = cv2.VideoWriter(str(IZLAZ / "cars_smer.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), fps, velicina)

    istorija = defaultdict(deque)  # ID -> (frejm, y centra, visina okvira)
    oznake = defaultdict(Counter)  # ID -> koliko puta je dobio koju oznaku
    br = 0
    while True:
        ok, frejm = ulaz.read()
        if not ok:
            break
        br += 1

        # persist=True: tracker pamti prethodne frejmove, pa isti auto zadržava ID
        rez = model.track(frejm, persist=True, classes=KLASE, imgsz=SIRINA_ULAZA, conf=POUZDANOST,
                          iou=0.5, tracker="bytetrack.yaml", verbose=False)[0].boxes
        if rez.id is not None:
            for okvir, track_id in zip(rez.xyxy.cpu().numpy(), rez.id.int().cpu().tolist()):
                y1, y2 = okvir[1], okvir[3]
                tacke = istorija[track_id]
                tacke.append((br, (y1 + y2) / 2, y2 - y1))
                while tacke[0][0] <= br - PROZOR:  # izbaci tačke starije od prozora
                    tacke.popleft()
                smer = odredi_smer(tacke)
                oznake[track_id][smer] += 1
                nacrtaj(frejm, okvir, track_id, smer)

        for track_id in [i for i, t in istorija.items() if br - t[-1][0] > MAX_IZGUBLJEN]:
            del istorija[track_id]

        izlaz.write(frejm)
        if br in (48, 144):
            cv2.imwrite(str(IZLAZ / f"frejm_{br:03d}.jpg"), frejm)
        if br % 24 == 0:
            print(f"frejm {br}/{ukupno}", flush=True)
        if prozor:
            try:
                cv2.imshow("Lab 4: smer automobila (q = kraj)", frejm)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
            except cv2.error:  # opencv-python-headless nema prozore
                print("OpenCV je bez prozora; gledaj izlaz/cars_smer.mp4")
                prozor = False

    ulaz.release()
    izlaz.release()
    if prozor:
        cv2.destroyAllWindows()

    konacno = Counter()
    for brojevi in oznake.values():
        brojevi.pop(None, None)
        if brojevi:
            konacno[brojevi.most_common(1)[0][0]] += 1
    print("broj ID-eva po najčešćoj oznaci:", dict(konacno))
    print("sačuvano u:", IZLAZ)


if __name__ == "__main__":
    main()
