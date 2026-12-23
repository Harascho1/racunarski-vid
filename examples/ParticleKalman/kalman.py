import numpy as np
import cv2
import matplotlib.pyplot as plt


def initialize_gaussian(width, height):
    mean = np.asarray([width // 2, height // 2])
    sigma = 50.0
    return mean, sigma


def estimate_gaussian(image, target_pixel):
    # x, y = np.meshgrid(np.linspace(-1, 1, image.shape[1]),
    #                    np.linspace(-1, 1, image.shape[0]))
    # # dst = np.sqrt(x ** 2 + y ** 2)
    image_diff = np.linalg.norm(image - target_pixel, axis=-1)
    pixel = np.unravel_index(np.argmin(image_diff), image_diff.shape)
    mean = np.asarray(pixel)
    sigma = 1.0 + np.min(image_diff)
    return mean, sigma


def display_measurement(image, mean, sigma, color):
    image_new = cv2.circle(image, np.asarray(mean, dtype=np.int32), int(sigma * 10), color, 5)
    return image_new


def update_mean_and_sigma(mean, sigma, mean_measure, sigma_measure):
    new_mean = (sigma * sigma * mean_measure + sigma_measure * sigma_measure * mean) / (
            sigma * sigma + sigma_measure * sigma_measure)
    new_sigma = 1 / ((1 / (sigma * sigma)) + (1 / (sigma_measure * sigma_measure)))
    return new_mean, new_sigma


def outside(mean, shape):
    if shape[0] < mean[0]:
        mean[0] = shape[0]
    elif 0 > mean[0]:
        mean[0] = 0
    if shape[1] < mean[1]:
        mean[1] = shape[1]
    elif 0 > mean[1]:
        mean[1] = shape[1]
    return mean


if __name__ == '__main__':
    video = cv2.VideoCapture("walking.mp4")
    initialize = True
    i = 0
    target = np.array((90, 90, 100))
    while video.isOpened():
        ret, frame = video.read()
        # frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        if initialize:
            mean, sigma = initialize_gaussian(frame.shape[1], frame.shape[0])
            initialize = False
            plt.imshow(frame)
            plt.show()
        if ret:
            if i % 30 == 5:
                mean_m, sigma_m = estimate_gaussian(frame, target)
                print(sigma, sigma_m)
                new_image = display_measurement(frame, mean_m, sigma_m, color=(255, 0, 0))
                new_measurement_with_old_gauss = display_measurement(new_image, mean, sigma, color=(0, 0, 255))
                cv2.imshow('frame', new_measurement_with_old_gauss)
                cv2.waitKey(50)
                mean, sigma = update_mean_and_sigma(mean, sigma, mean_m, sigma_m)
                mean = outside(mean, (frame.shape[1], frame.shape[0]))
            new_frame = display_measurement(frame, mean, sigma, color=(0, 0, 255))
            cv2.imshow('frame', new_frame)
            cv2.waitKey(50)
        else:
            break
        i = i + 1
    video.release()
