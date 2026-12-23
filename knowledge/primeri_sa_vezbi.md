# Primeri sa računskih vežbi

Kod koji je predmet podelio, u `examples/`. Skripte čitaju slike iz trenutnog foldera, pa se pokreću iz svog foldera, npr.:

```bash
cd examples/Stereo && ../../.venv/bin/python stereo.py
```

Skripte sa `cv2.imshow` traže OpenCV sa prozorima (`opencv-python`); sa `opencv-python-headless` ne rade.

| Folder | Šta pokazuje | Ispitna pitanja |
|---|---|---|
| `OpenCVExamples/` | osnove OpenCV-a | |
| `Filtering.py` | filtri i Furije | 2, 3, 7 |
| `HistMorf/`, `Morfoloske/` | histogram, prag, morfologija, Canny, brojanje krvnih zrnaca | 4, 5, 9 |
| `Hough/` | linije (`HoughLinesP`), krugovi, Harris | 11, 12, 14 |
| `Ficeri/` | Harris, Shi-Tomasi, SIFT, uparivanje, nalaženje objekta homografijom | 13–18, 40 |
| `Eigenfaces/` | PCA nad slikama lica | 19, 20 |
| `ViolaJonesAndHOG/` | Haar kaskada za lica, HOG + SVM za pešake i cifre | 22–26 |
| `FaceDetectionComparison/` | poređenje detektora lica: Haar, HOG, DNN (dlib skripte traže paket `dlib`) | 23, 26 |
| `GoogLeNet/` | klasifikacija slike gotovom mrežom preko `cv2.dnn` | 31, 32 |
| `CameraCalibration/` | kalibracija šahovskom tablom | 36, 38 |
| `Stereo/` | mapa dispariteta: BM i SGBM | 44, 45 |
| `Epipolar/` | fundamentalna matrica i epipolarne linije | 41–43 |
| `ParticleKalman/` | praćenje: Kalmanov i čestični filter ([pracenje.md](pracenje.md)) | |

**Nije u gitu:** `GoogLeNet/bvlc_googlenet.caffemodel` (53 MB). Nalazi se u `GoogLeNet.zip` na stranici predmeta.

## Šta ne radi odmah

Provereno na OpenCV 4.5.5. Fajlovi su ostavljeni onakvi kakvi su dobijeni, pa ispravku treba uneti ručno.

| Skripta | Zašto pada | Šta uraditi |
|---|---|---|
| `Epipolar/epipolar.py` | `cv.xfeatures2d` ne postoji | `cv.SIFT_create()` (provereno, tada radi) |
| `ViolaJonesAndHOG/HOGDigitClassifier.py` | noviji numpy ne prima `map` u `vstack` (red 29) | `np.vstack(list(map(np.hstack, rows)))` |
| `ViolaJonesAndHOG/HOGPedestrianDetection.py` | nema paketa `imutils` | instalirati `imutils` |
| `FaceDetectionComparison/face_detection_opencv_dnn.py` | ime fajla u kodu nije isto kao u `models/` | `opencv_face_detector_uint8.pbtxt` |
| `Eigenfaces/Eigenfaces.py` | putanja `"\\images"` je za Windows (red 106) | `"/images"` |
| `OpenCVExamples/example.py` | traži sliku u `../` | `lena_rgb.png` bez `../` |

Kameru traže `Ficeri/HarrisCorners.py`, `Ficeri/ShiTomasi.py`, `Ficeri/FeatureDetectors.py`, `Ficeri/FindingObjectLive.py`,
`ViolaJonesAndHOG/ViolaJonesFaceDetector.py` i, bez argumenta, skripte u `FaceDetectionComparison/`.
Skripte koje traže `dlib` nisu pokretane.
