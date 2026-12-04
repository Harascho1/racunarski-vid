def adaptivno(img):
    rez = img.copy()
    for prag in (40, 30):                         # dva prolaza
        siva = cv2.cvtColor(rez, cv2.COLOR_BGR2GRAY)
        ref = cv2.medianBlur(siva, 31)            # skoro bez šuma, ali mutno
        maska = (cv2.absdiff(siva, ref) > prag).astype(np.uint8) * 255
        maska = cv2.dilate(maska, np.ones((3, 3), np.uint8))
        rez = cv2.inpaint(rez, maska, 5, cv2.INPAINT_TELEA)  # popuni SAMO šum
    return cv2.medianBlur(rez, 3)


r3b = adaptivno(s3)
prikazi([s3, r3, r3b], ["slika 3", "medijan 5 -> 9 -> 15", "adaptivno"])
