"""
Primeri iz PREDAVANJA (prof. Milosavljević): CV02a_Filtiranje i CV02b_Frekventni_domen.
Svaki primer sa slajda gde piše „?“ je ovde izračunat i proveren.

Pokretanje:  cd labs/lab1/primeri && ../../../.venv/bin/python primeri_predavanja.py
Slike se snimaju u izlaz/p_*.png
"""
import os

import cv2
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

np.set_printoptions(precision=3, suppress=True, linewidth=120)
IZLAZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "izlaz")
os.makedirs(IZLAZ, exist_ok=True)


def naslov(t):
    print("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)


def korelacija_valid(I, f):
    """Formula sa slajda: h[m,n] = Σ f[k,l] · I[m+k, n+l]  (k,l od -r do r).
    Vraća samo deo gde kernel ceo staje u sliku (prazne ivice su None)."""
    r = f.shape[0] // 2
    h = np.full(I.shape, np.nan)
    for m in range(r, I.shape[0] - r):
        for n in range(r, I.shape[1] - r):
            h[m, n] = np.sum(f * I[m - r:m + r + 1, n - r:n + r + 1])
    return h


# ----------------------------------------------------------------------------
naslov("1) Box filter na slici sa slajda (10x10, vrednosti 0 i 90)")
I = np.zeros((10, 10))
I[2:7, 3:8] = 90
I[5, 4] = 0        # „rupa“ u belom kvadratu
I[8, 2] = 90       # usamljeni beli piksel (šum)
print("I =\n", I.astype(int))
box = np.ones((3, 3)) / 9
h = korelacija_valid(I, box)
print("h = box(I)  (unutrašnjost 8x8, kao na slajdu):\n", h[1:9, 1:9].astype(int))
print("prvi red na slajdu: 0 10 20 30 30 ->", h[1, 1:6].astype(int))
print("„?“ na slajdu (red 6, kolona 4) =", int(h[6, 4]), "  <- odgovor je 50")
print("   prozor:", I[5:8, 3:6].astype(int).tolist(), "-> zbir 450 / 9 = 50")
# provera sa OpenCV-om
assert np.allclose(cv2.blur(I, (3, 3))[1:9, 1:9], h[1:9, 1:9])

naslov("2) Median filter na ISTOJ slici (slajd „Kako radi median filter?“)")
prozor = I[5:8, 3:6].ravel()
print("prozor sortiran:", np.sort(prozor).astype(int), "-> medijan =", int(np.median(prozor)))
med = cv2.medianBlur(I.astype(np.uint8), 3)
print("ceo rezultat medijana 3x3:\n", med)
print("Primeti: rupa (0 u belom kvadratu) i usamljeni beli piksel (8,2) su NESTALI,")
print("a ivice kvadrata su ostale oštre. Box filter je oba samo razmazao.")

# ----------------------------------------------------------------------------
naslov("3) Filtri 1-4 sa slajdova (šta rade?)")
f1 = np.array([[0, 0, 0], [0, 1, 0], [0, 0, 0]], float)
f2 = np.array([[0, 0, 0], [0, 0, 1], [0, 0, 0]], float)
red = np.array([[10, 20, 30, 40, 50]], float)
red3 = np.repeat(red, 3, axis=0)
print("1. filter (jedinični impuls): slika se NE MENJA ->",
      cv2.filter2D(red3, -1, f1, borderType=cv2.BORDER_REPLICATE)[1])
print("2. filter (1 desno od centra), red", red[0], "->",
      cv2.filter2D(red3, -1, f2, borderType=cv2.BORDER_REPLICATE)[1])
print("   h[m,n] = I[m, n+1]: svaki piksel uzima vrednost SA DESNA, pa se slika")
print("   pomera za 1 piksel U LEVO. (To važi za KORELACIJU, koju radi filter2D i")
print("   koja je na slajdu. Prava konvolucija obrće kernel, pa bi pomerila U DESNO.)")
konv = np.convolve(red[0], [0, 0, 1], mode="same")  # np.convolve = prava konvolucija
print("   prava konvolucija istog kernela [0,0,1]:", konv, "-> pomereno u desno")

sobel_x = np.array([[1, 0, -1], [2, 0, -2], [1, 0, -1]], float)
ivica = np.array([[0, 0, 0, 90, 90, 90]] * 3, float)
print("3. Sobel", sobel_x.tolist(), "na vertikalnoj ivici 0|90:")
print("   ", np.abs(korelacija_valid(ivica, sobel_x)[1, 1:-1]),
      "-> jak odziv SAMO na ivici (vertikalne ivice). Transponovan Sobel -> horizontalne.")
print("   apsolutna vrednost jer prelaz tamno->svetlo daje negativan broj.")

sharpen = 2 * f1 - box
print("4. filter = 2·δ - box/9, zbir elemenata =", round(sharpen.sum(), 6), "(osvetljenost ostaje ista)")
stepenik = np.array([[10, 10, 10, 10, 50, 50, 50, 50]] * 3, float)
print("   stepenik", stepenik[1].astype(int), "->",
      np.round(korelacija_valid(stepenik, sharpen)[1, 1:-1], 1))
print("   Tamna strana postaje tamnija, svetla svetlija: POJAČANJE OŠTRINE.")
print("   Ideja: 2I - blur(I) = I + (I - blur(I)) = original + detalji.")

# ----------------------------------------------------------------------------
naslov("4) Korelacija vs konvolucija; svojstva konvolucije")
a = np.array([1., 2, 3, 4])
b = np.array([1., 0, -1])
c = np.array([2., 1, 0])
print("konvolucija komutativna:   a*b == b*a ?", np.allclose(np.convolve(a, b), np.convolve(b, a)))
print("konvolucija asocijativna:  (a*b)*c == a*(b*c) ?",
      np.allclose(np.convolve(np.convolve(a, b), c), np.convolve(a, np.convolve(b, c))))
k1 = np.correlate(np.correlate(a, b, "full"), c, "full")
k2 = np.correlate(a, np.correlate(b, c, "full"), "full")
print("korelacija asocijativna?   ", np.allclose(k1, k2), " <- NIJE (piše na slajdu!)")
print("   (a ⋆ b) ⋆ c =", k1)
print("   a ⋆ (b ⋆ c) =", k2)
sim = np.array([1., 2, 1])
print("simetričan kernel [1,2,1]: korelacija == konvolucija ?",
      np.allclose(np.correlate(a, sim, "full"), np.convolve(a, sim)))

# ----------------------------------------------------------------------------
naslov("5) Gausov filter: vrednosti, Gaus*Gaus, separabilnost, veličina")
x = np.arange(-2, 3)
X, Y = np.meshgrid(x, x)
G = np.exp(-(X**2 + Y**2) / 2) / (2 * np.pi)   # sigma = 1
print("5x5, σ=1 (formula 1/(2πσ²)·e^(-(x²+y²)/2σ²)) — isto kao tabela na slajdu:\n", np.round(G, 3))


def gaus1d(s, r=60):
    t = np.arange(-r, r + 1)
    g = np.exp(-t**2 / (2 * s * s))
    return g / g.sum()


s = 2.0
gg = np.convolve(gaus1d(s), gaus1d(s), mode="same")
print(f"Gaus(σ={s}) * Gaus(σ={s}) == Gaus(σ={s}·√2 = {s*np.sqrt(2):.3f}) ?  max razlika =",
      f"{np.abs(gg - gaus1d(s * np.sqrt(2))).max():.1e}")

k = cv2.getGaussianKernel(9, 2)              # 9x1 vektor
K2 = k @ k.T                                  # 9x9 = spoljašnji proizvod dva 1D Gausa
slika = np.random.default_rng(0).uniform(0, 255, (64, 64))
r2d = cv2.filter2D(slika, -1, K2)
rsep = cv2.sepFilter2D(slika, -1, k, k)       # prvo po redovima, pa po kolonama
print("2D kernel == (1D po x) pa (1D po y) ?  max razlika =", f"{np.abs(r2d - rsep).max():.1e}")
P = Q = 9
print(f"broj operacija po pikselu: 2D = P·Q = {P*Q}, separabilno = P+Q = {P+Q}, ubrzanje = {P*Q/(P+Q)}x")
print("veličina kernela: polu-širina ≈ 3σ  ->  ksize ≈ 2·3σ + 1  (npr. σ=2 -> 13x13)")

naslov("6) Ivice slike (ekstrapolacija) — 4 načina sa slajda")
v = np.array([[1, 2, 3, 4]], np.uint8)
for ime, tip in [("nule (crno)         ", cv2.BORDER_CONSTANT),
                 ("uviti u krug (wrap) ", cv2.BORDER_WRAP),
                 ("kopiranje ivice     ", cv2.BORDER_REPLICATE),
                 ("reflektovanje       ", cv2.BORDER_REFLECT)]:
    print(ime, cv2.copyMakeBorder(v, 0, 0, 2, 2, tip, value=0)[0])
print("(OpenCV podrazumevano koristi BORDER_REFLECT_101: 3 2 | 1 2 3 4 | 3 2)")

# ----------------------------------------------------------------------------
naslov("7) Aliasing i Nikvist-Šenon: fs ≥ 2·fmax")
n = np.arange(10)
fs = 10
s9 = np.sin(2 * np.pi * 9 * n / fs)    # 9 Hz semplovano sa 10 Hz  (treba ≥ 18 Hz!)
s1 = np.sin(2 * np.pi * 1 * n / fs)    # 1 Hz
print("sin 9 Hz semplovan sa 10 Hz:", np.round(s9, 3))
print("sin 1 Hz semplovan sa 10 Hz:", np.round(s1, 3))
print("-> 9 Hz izgleda TAČNO kao (obrnuti) 1 Hz. To je aliasing („točak se vrti unazad“).")

# 2D: „zone plate“ (koncentrični krugovi sve gušći ka ivici)
N = 512
yy, xx = np.mgrid[0:N, 0:N] - N / 2
zp = (0.5 + 0.5 * np.cos(np.pi * (xx**2 + yy**2) / N)).astype(np.float32)
bez = zp[::4, ::4]                                         # samo uzmi svaki 4. piksel
sa = cv2.GaussianBlur(zp, (0, 0), 2)[::4, ::4]             # prvo low-pass (Gaus), pa uzmi
fig, ax = plt.subplots(1, 3, figsize=(13, 4.6))
for a_, im, t in zip(ax, [zp, bez, sa], ["original 512x512",
                                         "1/4 BEZ filtriranja -> aliasing (lažni krugovi)",
                                         "1/4 sa Gausom pre smanjivanja -> sivo, bez laži"]):
    a_.imshow(im, cmap="gray", vmin=0, vmax=1)
    a_.set_title(t, fontsize=10)
    a_.axis("off")
plt.tight_layout()
plt.savefig(os.path.join(IZLAZ, "p_aliasing.png"), dpi=90)
plt.close()
print("slika: izlaz/p_aliasing.png")
print("Algoritam sa slajda za smanjivanje 2x:  blur = cv.GaussianBlur(img, (7,7), 1);  mala = blur[::2, ::2]")

# ----------------------------------------------------------------------------
naslov("8) Svojstva Furijeove transformacije")
rng = np.random.default_rng(1)
f = rng.uniform(0, 1, (8, 8))
g = rng.uniform(0, 1, (8, 8))
F = np.fft.fft2(f)
print("linearnost: F(2f+3g) == 2F(f)+3F(g) ?",
      np.allclose(np.fft.fft2(2 * f + 3 * g), 2 * F + 3 * np.fft.fft2(g)))
Fneg = np.roll(np.flip(F), 1, axis=(0, 1))           # F(-u, -v)
print("realna slika -> simetričan spektar: F(-u,-v) == conj(F(u,v)) ?", np.allclose(Fneg, np.conj(F)))
print("   pa je |F(-u,-v)| = |F(u,v)|: zato šum u spektru uvek dolazi u PAROVIMA tačaka.")
print("energija (Parseval): Σ|f|² =", round(np.sum(f**2), 4),
      "  Σ|F|²/(M·N) =", round(np.sum(np.abs(F)**2) / f.size, 4))

# ----------------------------------------------------------------------------
naslov("9) Dekonvolucija: može li se zamućenje „poništiti“ deljenjem u frekvenciji?")
img = cv2.imread(os.path.join(os.path.dirname(__file__), "..", "Zadatak 2", "primer.png"),
                 cv2.IMREAD_GRAYSCALE).astype(float) / 255
M_, N_ = img.shape
kg = cv2.getGaussianKernel(15, 1.0)
ker = np.zeros_like(img)
ker[:15, :15] = kg @ kg.T
ker = np.roll(ker, (-7, -7), axis=(0, 1))            # centar kernela na (0,0)
H = np.fft.fft2(ker)
blur = np.real(np.fft.ifft2(np.fft.fft2(img) * H))   # zamućenje = množenje u frekvenciji
print(f"najmanja |H| (Gaus na visokim frekvencijama) = {np.abs(H).min():.1e}  <- skoro nula!")
rez = [("zamućena", blur)]
for jacina in [0, 1e-6, 1e-4, 1e-3]:
    sum_ = np.random.default_rng(2).normal(0, jacina, img.shape) if jacina else 0
    vracena = np.real(np.fft.ifft2(np.fft.fft2(blur + sum_) / H))   # „./“ sa slajda
    print(f"šum {jacina:<7}: greška vraćene slike = {np.abs(vracena - img).mean():.2e}")
    rez.append((f"dekonvolucija, šum {jacina}", vracena))
fig, ax = plt.subplots(1, 5, figsize=(17, 3.8))
for a_, (t, im) in zip(ax, rez):
    a_.imshow(np.clip(im, 0, 1), cmap="gray", vmin=0, vmax=1)
    a_.set_title(t, fontsize=10)
    a_.axis("off")
plt.tight_layout()
plt.savefig(os.path.join(IZLAZ, "p_dekonvolucija.png"), dpi=80)
plt.close()
print("-> Bez šuma radi savršeno. Sa šumom: šum / (skoro 0) = OGROMAN šum (greška 0.43 = skoro cela skala 0..1).")
print("   Gausov filter u teoriji jeste reverzibilan (nema tačnih nula), ali u praksi nije.")
print("slika: izlaz/p_dekonvolucija.png")

# ----------------------------------------------------------------------------
naslov("10) JPEG: DCT na 8x8 bloku + kvantizacija")
blok = (img[528:536, 1616:1624] * 255).astype(np.float32) - 128   # blok sa najviše detalja; oduzmi 128
print("blok (posle -128):\n", blok.astype(int))
B = cv2.dct(blok)
print("B(0,0) =", round(float(B[0, 0]), 2), " = 8 · srednja vrednost bloka =",
      round(8 * float(blok.mean()), 2), "  <- DC komponenta")
Qt = np.array([[16, 11, 10, 16, 24, 40, 51, 61], [12, 12, 14, 19, 26, 58, 60, 55],
               [14, 13, 16, 24, 40, 57, 69, 56], [14, 17, 22, 29, 51, 87, 80, 62],
               [18, 22, 37, 56, 68, 109, 103, 77], [24, 35, 55, 64, 81, 104, 113, 92],
               [49, 64, 78, 87, 103, 121, 120, 101], [72, 92, 95, 98, 112, 100, 103, 99]])
Bq = np.round(B / Qt).astype(int)        # „deljenje magičnim brojem, pa zaokruživanje“
print("kvantizovani koeficijenti (gore-levo niske, dole-desno visoke frekvencije):\n", Bq)
print(f"nula: {np.sum(Bq == 0)} od 64  -> run-length + Hafman ih zapišu u par bajtova")
vracen = cv2.idct((Bq * Qt).astype(np.float32))
print("prosečna greška posle vraćanja:", round(float(np.abs(vracen - blok).mean()), 2), "nivoa sive (od 255)")

# ----------------------------------------------------------------------------
naslov("11) „Poveži slike“ (spektar <-> slika), CV02b")
print("""1-D  mala bela mrlja (Gaus) -> spektar je takođe mala mrlja (Gaus -> Gaus)
2-B  cveće: puno sitnih detalja u svim pravcima -> širok, okrugao spektar
3-A  pravougaonici, samo VERTIKALNE ivice -> energija levo i desno (horizontalne frekvencije)
4-E  more i horizont: HORIZONTALNE linije -> spektar izdužen VERTIKALNO
5-C  zgrada/rešetka: i vertikalne i horizontalne ivice -> „krst“ u spektru
Pravilo: linija u slici daje liniju u spektru NORMALNU (pod 90°) na nju.""")
