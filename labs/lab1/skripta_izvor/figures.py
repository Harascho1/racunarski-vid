"""Generiše sve slike za skriptu u out/img/ (pokreće se jednom; sporo zbog NL-means)."""
import sys
from pathlib import Path

import cv2
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

LAB = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "out" / "img"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": ["Noto Sans", "DejaVu Sans"],
    "font.size": 9,
    "axes.edgecolor": "#8a94a3",
    "axes.labelcolor": "#2b3138",
    "xtick.color": "#5b6470",
    "ytick.color": "#5b6470",
    "svg.fonttype": "path",
})
INK = "#1f4e8c"
ACC = "#d9480f"


def jpg(name, img, q=88):
    cv2.imwrite(str(OUT / name), img, [cv2.IMWRITE_JPEG_QUALITY, q])


def png(name, img):
    cv2.imwrite(str(OUT / name), img)


def u8(x):
    return cv2.normalize(np.asarray(x, np.float64), None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)


def resize_w(img, w, inter=cv2.INTER_AREA):
    s = w / img.shape[1]
    return cv2.resize(img, (w, int(round(img.shape[0] * s))), interpolation=inter)


def stretch(x, lo=0.5, hi=99.5):
    a, b = np.percentile(x, [lo, hi])
    return np.clip((x - a) / (b - a) * 255, 0, 255).astype(np.uint8)


def spektar_prikaz(img_f):
    F = np.fft.fftshift(np.fft.fft2(img_f))
    return u8(np.log1p(np.abs(F)))


# ------------------------------------------------------------------ Zadatak 1
def zadatak1():
    s1, s2, s3 = [cv2.imread(str(LAB / "Zadatak 1" / f"slika {i}.png")) for i in (1, 2, 3)]
    m = cv2.medianBlur
    r1 = cv2.GaussianBlur(s1, (9, 9), 2)
    r1b = cv2.fastNlMeansDenoisingColored(s1, None, 10, 10, 7, 21)
    r2 = m(s2, 5)
    b2 = cv2.blur(s2, (5, 5))
    r3 = m(m(m(s3, 5), 9), 15)

    def adaptivno(img):
        rez = img.copy()
        for prag in (40, 30):
            siva = cv2.cvtColor(rez, cv2.COLOR_BGR2GRAY)
            ref = cv2.medianBlur(siva, 31)
            maska = (cv2.absdiff(siva, ref) > prag).astype(np.uint8) * 255
            maska = cv2.dilate(maska, np.ones((3, 3), np.uint8))
            rez = cv2.inpaint(rez, maska, 5, cv2.INPAINT_TELEA)
        return cv2.medianBlur(rez, 3)

    r3b = adaptivno(s3)
    c1 = lambda im: im[330:690, 120:480]     # ivica kugle
    c3 = lambda im: im[300:660, 160:520]
    for name, im in [("z1_s1", s1), ("z1_s1_gaus", r1), ("z1_s1_nlm", r1b)]:
        jpg(name + ".jpg", c1(im), 90)
    for name, im in [("z1_s2", s2), ("z1_s2_med", r2), ("z1_s2_box", b2)]:
        jpg(name + ".jpg", c1(im), 90)
    for name, im in [("z1_s3", s3), ("z1_s3_med", r3), ("z1_s3_adapt", r3b)]:
        jpg(name + ".jpg", c3(im), 90)


# ------------------------------------------------------------------ Zadatak 2
def zadatak2():
    img = cv2.imread(str(LAB / "Zadatak 2" / "primer.png"))
    f = img.astype(np.float64)
    M, N = f.shape[:2]
    k, sigma = 31, 5
    g1 = cv2.getGaussianKernel(k, sigma)
    kernel = g1 @ g1.T
    P, Q = M + k - 1, N + k - 1
    H = np.fft.fft2(kernel, s=(P, Q))
    rez = np.zeros_like(f)
    for c in range(3):
        g = np.real(np.fft.ifft2(np.fft.fft2(f[:, :, c], s=(P, Q)) * H))
        rez[:, :, c] = g[k // 2:k // 2 + M, k // 2:k // 2 + N]
    rez = np.clip(rez, 0, 255).astype(np.uint8)
    # isečak oko Velike crvene pege, da se zamućenje vidi
    y0, x0 = 1000, 1020
    jpg("z2_orig.jpg", img[y0:y0 + 420, x0:x0 + 420], 90)
    jpg("z2_rez.jpg", rez[y0:y0 + 420, x0:x0 + 420], 90)
    jpg("z2_orig_cela.jpg", resize_w(img, 420), 88)
    png("z2_kernel.png", cv2.resize(u8(kernel), (248, 248), interpolation=cv2.INTER_NEAREST))
    siva = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float64)
    Fs = np.fft.fftshift(np.fft.fft2(siva))
    Hs = np.fft.fftshift(np.fft.fft2(kernel, s=siva.shape))
    def sp(a):   # kvadratni isečak oko centra spektra, da sve sličice budu iste veličine
        Mh, Nh = a.shape[0] // 2, a.shape[1] // 2
        r = min(Mh, Nh)
        return cv2.resize(a[Mh - r:Mh + r, Nh - r:Nh + r], (420, 420), interpolation=cv2.INTER_AREA)
    jpg("z2_F.jpg", sp(u8(np.log1p(np.abs(Fs)))), 90)
    jpg("z2_H.jpg", sp(u8(np.abs(Hs))), 90)
    jpg("z2_FH.jpg", sp(u8(np.log1p(np.abs(Fs * Hs)))), 90)


# ------------------------------------------------------------------ Zadatak 3
def zadatak3():
    img = cv2.imread(str(LAB / "Zadatak 3" / "primer.png"), cv2.IMREAD_GRAYSCALE)
    F = np.fft.fft2(img.astype(np.float64))
    A, faza = np.abs(F), np.angle(F)
    rez = np.abs(np.fft.ifft2(faza * np.exp(1j * A)))
    rez = cv2.equalizeHist(u8(rez))
    samo_faza = np.real(np.fft.ifft2(np.exp(1j * faza)))
    samo_amp = np.fft.fftshift(np.real(np.fft.ifft2(A)))
    W = 380
    jpg("z3_orig.jpg", resize_w(img, W))
    jpg("z3_amp.jpg", resize_w(u8(np.log1p(np.fft.fftshift(A))), W))
    jpg("z3_faza.jpg", resize_w(u8(np.fft.fftshift(faza)), W))
    jpg("z3_rez.jpg", resize_w(rez, W))
    sf = cv2.GaussianBlur(np.abs(samo_faza), (0, 0), 1.2)       # samo za prikaz: obris
    jpg("z3_samo_faza.jpg", resize_w(stretch(sf, 1, 99.7), W))
    jpg("z3_samo_amp.jpg", resize_w(u8(np.log1p(np.abs(samo_amp))), W))


# ------------------------------------------------------------------ Zadatak 4
def zadatak4():
    def ukloni(img, prag=2.2, r_centar=6):
        M, N = img.shape
        F = np.fft.fftshift(np.fft.fft2(img.astype(np.float64)))
        S = np.log1p(np.abs(F)).astype(np.float32)
        D = S - cv2.blur(S, (15, 15))
        y, x = np.mgrid[:M, :N]
        vrhovi = (D > prag) & (np.hypot(y - M // 2, x - N // 2) > r_centar)
        maska = cv2.dilate(vrhovi.astype(np.uint8), np.ones((5, 5), np.uint8))
        F[maska > 0] = 0
        rez = np.real(np.fft.ifft2(np.fft.ifftshift(F)))
        return np.clip(rez, 0, 255).astype(np.uint8), S, vrhovi

    for i in range(5):
        img = cv2.imread(str(LAB / "Zadatak 4" / f"slika_{i}.png"), cv2.IMREAD_GRAYSCALE)
        rez, S, vrhovi = ukloni(img)
        sp = cv2.cvtColor(u8(S), cv2.COLOR_GRAY2BGR)
        for yy, xx in zip(*np.nonzero(vrhovi)):
            cv2.circle(sp, (int(xx), int(yy)), 11, (40, 40, 230), 3, cv2.LINE_AA)
        jpg(f"z4_ulaz_{i}.jpg", cv2.resize(img, (300, 300), interpolation=cv2.INTER_AREA), 90)
        jpg(f"z4_sp_{i}.jpg", cv2.resize(sp, (300, 300), interpolation=cv2.INTER_AREA), 90)
        jpg(f"z4_rez_{i}.jpg", cv2.resize(rez, (300, 300), interpolation=cv2.INTER_AREA), 90)


# ------------------------------------------------------------------ teorija
def spektri():
    n = 256
    y, x = np.mgrid[:n, :n]
    c = n // 2
    slike = {
        "vert": 0.5 + 0.5 * np.cos(2 * np.pi * 16 * x / n),
        "horiz": 0.5 + 0.5 * np.cos(2 * np.pi * 16 * y / n),
        "kose": 0.5 + 0.5 * np.cos(2 * np.pi * (12 * x + 12 * y) / n),
        "gaus": np.exp(-((x - c) ** 2 + (y - c) ** 2) / (2 * 14.0 ** 2)),
    }
    for ime, s in slike.items():
        png(f"sp_{ime}.png", cv2.resize(u8(s), (200, 200), interpolation=cv2.INTER_AREA))
        F = np.abs(np.fft.fftshift(np.fft.fft2(s)))
        if ime == "gaus":
            d = u8(F)
        else:
            d = u8(np.log1p(F * 50))
            d = cv2.dilate(d, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
        png(f"sp_{ime}_F.png", cv2.resize(d, (200, 200), interpolation=cv2.INTER_AREA))


def aliasing():
    # 2D: zone plate. Original je mali (160 px) i ograničen na lokalnu frekvenciju <= 0.36 ciklusa/px,
    # pa se čisto prikazuje i na ekranu; posle [::4] (Nikvist 0.125) spoljni deo alijasira.
    N = 160
    yy, xx = np.mgrid[0:N, 0:N] - (N - 1) / 2
    r2 = xx ** 2 + yy ** 2
    zp = (0.5 + 0.5 * np.cos(np.pi * r2 / (1.4 * N))).astype(np.float32)
    zp[r2 > (N / 2) ** 2] = 0.5
    bez = zp[::4, ::4]
    sa = cv2.GaussianBlur(zp, (0, 0), 2)[::4, ::4]
    W = 480   # povećano "nearest" da preglednik ne zamuti piksele
    png("al_orig.png", cv2.resize((zp * 255).astype(np.uint8), (W, W), interpolation=cv2.INTER_NEAREST))
    png("al_bez.png", cv2.resize((bez * 255).astype(np.uint8), (W, W), interpolation=cv2.INTER_NEAREST))
    png("al_sa.png", cv2.resize((np.clip(sa, 0, 1) * 255).astype(np.uint8), (W, W), interpolation=cv2.INTER_NEAREST))

    # 1D: 9 Hz semplovano sa 10 Hz izgleda kao 1 Hz
    fig, ax = plt.subplots(figsize=(5.2, 1.9))
    t = np.linspace(0, 1, 2000)
    n = np.arange(11) / 10
    ax.plot(t, np.sin(2 * np.pi * 9 * t), color="#9aa5b1", lw=0.9, label="pravi signal: 9 Hz")
    ax.plot(t, -np.sin(2 * np.pi * 1 * t), color=ACC, lw=1.6, ls="--", label="ono što „vidimo“: 1 Hz")
    ax.plot(n, np.sin(2 * np.pi * 9 * n), "o", color=INK, ms=5, label="odbirci (fs = 10 Hz)")
    ax.set_xlabel("vreme [s]")
    ax.set_yticks([-1, 0, 1])
    ax.set_xlim(0, 1)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.32), ncol=3, frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "al_1d.svg")
    plt.close(fig)


def furijeova_serija():
    t = np.linspace(-np.pi, np.pi, 1500)
    kvadrat = np.sign(np.sin(t))
    fig, ax = plt.subplots(figsize=(5.2, 1.9))
    ax.plot(t, kvadrat, color="#2b3138", lw=1.2, label="pravougaoni")
    boje = ["#9ec5fe", "#4f8fd9", INK]
    for (K, b) in zip((1, 3, 15), boje):
        s = sum(np.sin(k * t) / k for k in range(1, 2 * K, 2)) * 4 / np.pi
        ax.plot(t, s, color=b, lw=1.1, label=f"{K} {'sinus' if K == 1 else 'sinusa'}")
    ax.set_xlim(-np.pi, np.pi)
    ax.set_xticks([-np.pi, 0, np.pi], ["−π", "0", "π"])
    ax.set_yticks([-1, 0, 1])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.32), ncol=4, frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "fs_kvadrat.svg")
    plt.close(fig)


def dekonvolucija():
    img = cv2.imread(str(LAB / "Zadatak 2" / "primer.png"), cv2.IMREAD_GRAYSCALE).astype(float) / 255
    kg = cv2.getGaussianKernel(15, 1.0)
    ker = np.zeros_like(img)
    ker[:15, :15] = kg @ kg.T
    ker = np.roll(ker, (-7, -7), axis=(0, 1))
    H = np.fft.fft2(ker)
    blur = np.real(np.fft.ifft2(np.fft.fft2(img) * H))
    y0, x0, w = 900, 950, 520
    crop = lambda a: a[y0:y0 + w, x0:x0 + w]
    png_list = [("dk_blur", blur)]
    for jac, ime in [(0, "dk_0"), (1e-6, "dk_6"), (1e-4, "dk_4"), (1e-3, "dk_3")]:
        sum_ = np.random.default_rng(2).normal(0, jac, img.shape) if jac else 0
        v = np.real(np.fft.ifft2(np.fft.fft2(blur + sum_) / H))
        png_list.append((ime, v))
    for ime, a in png_list:
        jpg(ime + ".jpg", cv2.resize((np.clip(crop(a), 0, 1) * 255).astype(np.uint8), (240, 240),
                                     interpolation=cv2.INTER_AREA), 90)


if __name__ == "__main__":
    koraci = sys.argv[1:] or ["zadatak1", "zadatak2", "zadatak3", "zadatak4", "spektri", "aliasing",
                              "furijeova_serija", "dekonvolucija"]
    for k in koraci:
        globals()[k]()
        print("ok:", k)
