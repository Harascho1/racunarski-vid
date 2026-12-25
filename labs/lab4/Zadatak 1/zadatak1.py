import sys
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

ULAZ = Path(__file__).resolve().parent
IZLAZ = ULAZ / "izlaz"
MODEL = ULAZ / "yolo26s.pt"

KLASE = [2, 5, 7]
SIRINA_ULAZA = 1280
POUZDANOST = 0.25

PROZOR = 24
MIN_TACAKA = 6
PRAG = 0.16

BOJE = {"PREMA": (0, 200, 0), "OD": (0, 0, 255), "STOJI": (170, 170, 170), None: (255, 255, 255)}


def odredi_smer(istorija):
    if len(istorija) < MIN_TACAKA:
        return None
    t, y, visina = np.array(istorija).T
    nagib = np.polyfit(t, y, 1)[0]
    pomeraj = nagib * PROZOR / visina.mean()
    if pomeraj > PRAG:
        return "PREMA"
    if pomeraj < -PRAG:
        return "OD"
    return "STOJI"


def nacrtaj(frejm, okvir, track_id, smer):
    x1, y1, x2, y2 = okvir.astype(int).tolist()
    cv2.rectangle(frejm, (x1, y1), (x2, y2), BOJE[smer], 2)
    if smer:
        tekst = f"{smer} {track_id}"
        cv2.rectangle(frejm, (x1, y1 - 13), (x1 + 8 * len(tekst), y1), BOJE[smer], -1)
        cv2.putText(frejm, tekst, (x1 + 2, y1 - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1, cv2.LINE_AA)


def main():
    prozor = "--bez-prozora" not in sys.argv
    IZLAZ.mkdir(exist_ok=True)

    ulaz = cv2.VideoCapture(str(ULAZ / "cars.mp4"))
    if not ulaz.isOpened():
        raise FileNotFoundError(ULAZ / "cars.mp4")
    fps = ulaz.get(cv2.CAP_PROP_FPS)
    velicina = (int(ulaz.get(cv2.CAP_PROP_FRAME_WIDTH)), int(ulaz.get(cv2.CAP_PROP_FRAME_HEIGHT)))
    izlaz = cv2.VideoWriter(str(IZLAZ / "cars_smer.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), fps, velicina)

    model = YOLO(str(MODEL))
    istorija = {}
    br = 0
    while True:
        ok, frejm = ulaz.read()
        if not ok:
            break
        br += 1

        rez = model.track(frejm, persist=True, classes=KLASE, imgsz=SIRINA_ULAZA, conf=POUZDANOST,
                          iou=0.5, tracker="bytetrack.yaml", verbose=False)[0].boxes
        if rez.id is not None:
            for okvir, track_id in zip(rez.xyxy.cpu().numpy(), rez.id.int().tolist()):
                x1, y1, x2, y2 = okvir
                tacke = [t for t in istorija.get(track_id, []) if t[0] > br - PROZOR]
                tacke.append((br, (y1 + y2) / 2, y2 - y1))
                istorija[track_id] = tacke
                nacrtaj(frejm, okvir, track_id, odredi_smer(tacke))

        izlaz.write(frejm)
        if br in (48, 144):
            cv2.imwrite(str(IZLAZ / f"frejm_{br:03d}.jpg"), frejm)
        if prozor:
            cv2.imshow("Lab 4: smer automobila (q = kraj)", frejm)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    ulaz.release()
    izlaz.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
