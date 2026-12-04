samo_faza = np.real(np.fft.ifft2(np.exp(1j * faza)))     # A = 1: vidi se obris!
samo_amp = np.real(np.fft.ifft2(A))                      # faza = 0: ništa prepoznatljivo
vraceno = np.real(np.fft.ifft2(A * np.exp(1j * faza)))   # bez zamene = original
