img = cv2.imread("Zadatak 4/slika_0.png", 0)
F = np.fft.fftshift(np.fft.fft2(img.astype(float)))
plt.imshow(np.log1p(np.abs(F)), cmap="gray")
plt.show()                # očitaj gde su vrhovi

cy, cx = img.shape[0] // 2, img.shape[1] // 2
for dy, dx in [(100, 20), (100, -20)]:
    for z in (1, -1):     # + simetrična tačka
        y, x = cy + z * dy, cx + z * dx
        F[y - 2:y + 3, x - 2:x + 3] = 0

rez = np.real(np.fft.ifft2(np.fft.ifftshift(F)))
rez = np.clip(rez, 0, 255).astype(np.uint8)
