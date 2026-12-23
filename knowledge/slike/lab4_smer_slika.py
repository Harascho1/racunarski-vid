"""Slika i brojevi za lab4_objasnjenje.md: kako se menja y centra i zašto ne gledamo veličinu okvira.

Pokretanje iz korena repoa: .venv/bin/python knowledge/slike/lab4_smer_slika.py
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from ultralytics import YOLO

OVDE = Path(__file__).resolve().parent
LAB = OVDE.parents[1] / "labs/lab4/Zadatak 1"
sys.path.insert(0, str(LAB))
import zadatak1 as z

SREDINA = 642  # x dvostruke linije: levo svi idu PREMA, desno svi OD


def prati():
    """ID -> lista (frejm, x1, y1, x2, y2)"""
    model, ulaz, putanje, br = YOLO(str(z.MODEL)), cv2.VideoCapture(str(LAB / "cars.mp4")), defaultdict(list), 0
    while True:
        ok, frejm = ulaz.read()
        if not ok:
            return putanje
        br += 1
        rez = model.track(frejm, persist=True, classes=z.KLASE, imgsz=z.SIRINA_ULAZA, conf=z.POUZDANOST,
                          iou=0.5, tracker="bytetrack.yaml", verbose=False)[0].boxes
        if rez.id is not None:
            for o, i in zip(rez.xyxy.cpu().numpy(), rez.id.int().cpu().tolist()):
                putanje[i].append((br, *map(float, o)))


MERE = {"centar (y1+y2)/2": lambda p: (p[2] + p[4]) / 2, "donja ivica y2": lambda p: p[4],
        "gornja ivica y1": lambda p: p[2], "visina y2-y1": lambda p: p[4] - p[2]}


def uporedi(putanje):
    centar = MERE["centar (y1+y2)/2"]
    stoji = {i for i, p in putanje.items() if len(p) >= 20 and
             abs(centar(p[-1]) - centar(p[0])) < 0.35 * np.mean([q[4] - q[2] for q in p])}
    for ime, mera in MERE.items():
        b = Counter()
        for i, p in putanje.items():
            for q in p:
                prozor = [(w[0], mera(w), w[4] - w[2]) for w in p if q[0] - z.PROZOR < w[0] <= q[0]]
                smer = z.odredi_smer(prozor)
                if smer is None:
                    continue
                tacno = "STOJI" if i in stoji else "PREMA" if (q[1] + q[3]) / 2 < SREDINA else "OD"
                b["ukupno"] += 1
                b["tačno"] += smer == tacno
                b["suprotno"] += {smer, tacno} == {"PREMA", "OD"}
        print(f"{ime:18s} oznaka {b['ukupno']}  tačno {100 * b['tačno'] / b['ukupno']:.1f}%  suprotan smer {b['suprotno']}")


def slika(putanje):
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for i, boja, ime in ((46, "#15803d", "PREMA: y raste"), (2, "#c81e1e", "OD: y opada"), (9, "#6b7280", "STOJI")):
        p = putanje[i]
        ax[0].plot([q[0] for q in p], [(q[2] + q[4]) / 2 for q in p], color=boja, lw=2, label=f"{ime} (ID {i})")
    ax[0].set(title="y centra okvira kroz vreme", xlabel="frejm", ylabel="y [px], 0 = vrh slike")
    p = putanje[156]
    t = [q[0] for q in p]
    ax[1].plot(t, [(q[2] + q[4]) / 2 for q in p], color="#c81e1e", lw=2, label="y centra opada: OD (tačno)")
    ax[1].plot(t, [q[4] - q[2] for q in p], color="#1f4e8c", lw=2, ls="--", label="visina raste: „PREMA” (pogrešno)")
    ax[1].set(title="ID 156 ulazi odozdo i udaljava se", xlabel="frejm", ylabel="[px]")
    for a in ax:
        a.grid(alpha=0.25)
        a.spines[["top", "right"]].set_visible(False)
        a.legend(frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(OVDE / "lab4_smer.png", dpi=140)


if __name__ == "__main__":
    putanje = prati()
    uporedi(putanje)
    slika(putanje)
