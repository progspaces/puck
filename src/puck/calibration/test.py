# saved_cal = ""

# try:
#     cal = load(saved_cal)
# except OSError:
#     calibration_info = calibrate()
#     calibration_info.save(camera_calibration)

# Setup tkinter early (necessary on MacOS).
from tkinter import Tk, NW

import time
from PIL import ImageTk, Image

base = Tk()
import cv2 as cv
from puck.calibration.calibration import (
    project_chessboard,
    get_photos,
    chessboard_matrix,
    combo,
    Calibration
)
from puck.camera_processor import camera_setup
from puck.offset import offset_string, size_of_second
from ..graphics.canvas import Canvas


CANVAS_HEIGHT, CANVAS_WIDTH = size_of_second()


def tk_setup() -> None:
    """Sets up the tkinter window where it will draw graphics."""
    # base.tk.call("tk", "scaling", 2.0)
    base.title("Tkinter Widget Size")
    # base.wm_attributes("-fullscreen", True)

    # Assume 1080p double-monitor setup.
    base.geometry(offset_string())


def canvas_setup(base: Tk) -> Canvas:
    """Set up a Tk.Canvas object on the base object.

    Args:
        base: an instance of Tk(), also commonly referred to as "root".
    """
    canvas = Canvas(
        base, height=CANVAS_HEIGHT, width=CANVAS_WIDTH, background="white"
    )

    # Allows canvas to be seen by the user.
    canvas.pack()
    return canvas


def main() -> None:
    tk_setup()
    canvas = canvas_setup(base)
    cam = cv.VideoCapture(0)
    paper_matrix = combo(cam, 1, "paper_chessboard.png")
    project_chessboard(canvas)
    base.update()
    time.sleep(2)
    projected_matrix = combo(cam, 1, "projected_chessboard.png")
    cal_obj = Calibration(paper_matrix, projected_matrix) 


main()
