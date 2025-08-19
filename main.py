import numpy as np
import cv2
from draw import Draw
from camera import Camera


def main():
    width = 960
    height = 540
    square_length_px = 250

    center_x = width / 2
    center_y = height / 2
    square_center_x = center_x - square_length_px / 2
    square_center_y = center_y - square_length_px / 2
    top_left_px = (int(square_center_x), int(square_center_y))
    top_right_px = (int(square_center_x + square_length_px), int(square_center_y))
    bottom_right_px = (int(square_center_x + square_length_px), int(square_center_y + square_length_px))
    bottom_left_px = (int(square_center_x), int(square_center_y + square_length_px))

    camera = Camera(f=600, width=width, height=height, image=None)

    draw = Draw(camera, top_left_px, top_right_px, bottom_right_px, bottom_left_px)
    draw.render()


    # image_black = np.zeros((height, width, 1), dtype=np.uint8)
    # cv2.rectangle(image_black, top_left_px, bottom_right_px, 255, -1)
    # cv2.rectangle(image_black, top_right_px, bottom_left_px, 255, -1)
    # cv2.imshow("image", image_black)
    # cv2.waitKey(0)
    # cv2.destroyAllWindows()

if __name__ == "__main__":
    main()