# Setup tkinter early (necessary on MacOS).
from tkinter import Tk

base = Tk()

# Standard packages
import logging

# External packages
import cv2 as cv
import numpy as np
import typer
import chorus

# Local packages and modules
from .camera_processor import camera_setup, show_camera_pov, process_frame
from .spatial.spatial_model import SpatialModel, PaperRecord
from .offset import offset_string, projector_monitor
from .calibration.calibration import Calibration
from .graphics.canvas import Canvas

# Global variables
logger = logging.getLogger(__name__)
TICK_LENGTH = 1


def logging_setup(log: bool, log_level: int) -> None:
    """Configure the logger.

    Args:
        log: To log or not to log that is the question. (Turns on logging)
        log_level: log level to use with the logging package.
    """
    if log:
        logging.basicConfig(level=log_level)
        logger.info(f"Logging working at level {log_level}")


def tk_setup(projector_id: int | None) -> None:
    """Sets up the tkinter window where it will draw graphics."""
    # base.tk.call("tk", "scaling", 2.0)
    base.title("Tkinter Widget Size")
    # base.wm_attributes("-fullscreen", True)

    # Assume 1080p double-monitor setup.
    base.geometry(offset_string(projector_monitor(projector_id)))


def canvas_setup(base: Tk, projector_id: int | None = None) -> Canvas:
    """Set up a Tk.Canvas object on the base object.

    Args:
        base: an instance of Tk(), also commonly referred to as "root".
    """
    m = projector_monitor(projector_id)
    canvas = Canvas(
        base, height=m.height, width=m.width, background="black"
    )

    # Allows canvas to be seen by the user.
    canvas.pack()
    return canvas


def update(
    cam: cv.VideoCapture,
    encoding_to_actor_id: dict[str, chorus.ActorID],
    canvas: Canvas,
    calibration: Calibration,
    spatial_model: chorus.Proxy,
) -> None:
    """Updates the system with event using visual input from the camera."""
    logger.debug("Called the Update Function")

    # Get a frame
    _, frame = cam.read()
    show_camera_pov(frame)

    # Recognise and execute papers
    paper_records = [
        PaperRecord(program_encoding, ordered_shape_list)
        for ordered_shape_list, program_encoding in process_frame(
            frame, calibration
        )
        if program_encoding
    ]

    spatial_model.tell.update(paper_records)
    chorus.process_pending([canvas])

    # Handle quitting
    if cv.waitKey(1) == ord("q"):
        logger.info("In the stopping condition")
        spatial_model.tell.kill_all()
        # If crashing due to thread conditions, please consider .join
        base.quit()

    # Run this function again shortly
    base.after(
        TICK_LENGTH,
        update,
        cam,
        encoding_to_actor_id,
        canvas,
        calibration,
        spatial_model,
    )


def start_puck(
    log: bool = True,
    log_level: int = 20,
    camera_id: int = 0,
    projector_id: int | None = None,
    calibration_path: str = "data/camera_cal.npz",
) -> None:
    """Runs the puck recognition system"""
    logging_setup(log, log_level)
    logger.info("Welcome to Puck!")

    # Set up components
    tk_setup(projector_id)
    encoding_to_actor_id: dict[str, chorus.ActorID] = {}
    canvas = canvas_setup(base)
    calibration, cam = camera_setup(camera_id, canvas, calibration_path)
    canvas.real_to_proj = calibration.real_to_proj
    spatial_model = chorus.spawn_server_with_proxy(
        [SpatialModel(main=chorus.me())]
    )
    chorus.process_pending([canvas])

    # Start the main update loop
    base.after(
        TICK_LENGTH,
        update,
        cam,
        encoding_to_actor_id,
        canvas,
        calibration,
        spatial_model,
    )

    # Start the event loop, which runs until stopping condition is met
    base.mainloop()

    # Cleanup
    cam.release()
    cv.destroyAllWindows()


def main_like() -> None:
    """Runs the 'start_puck' function.

    Wrapped up in typer.run so it can act as a CLI and take in CL args."""
    typer.run(start_puck)


def main() -> None:
    chorus.run_main(main_like)
