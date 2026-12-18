import tkinter as tk
import numpy as np

from ..geometry import Polygon, transform_shape

class Canvas(tk.Canvas):
    """Puck-specific subclass of tk.Canvas with image transformation support.

    Behaves the same as a tk.Canvas, but with special methods for creating and
    modifying projected shapes. These assume coordinates are given in real
    space, and the canvas will then transform them into projection space with
    its homology matrix.

    This canvas is used as part of the calibration process, so it does not
    require an image transformation matrix at creation. However, the matrix
    should be set before any shapes are projected.
    """
    real_to_proj: np.ndarray | None = None

    def projected_coords(self, shape: Polygon) -> list[int]:
        if self.real_to_proj is None:
            raise UncalibratedCanvasError
        transformed_coords = transform_shape(shape, self.real_to_proj)
        unwrapped_coords = transformed_coords.flat_unwrap()
        return unwrapped_coords

    def make_polygon(self, shape: Polygon) -> int:
        return self.create_polygon(self.projected_coords(shape))

    def change_polygon(self, shape_id: int, shape: Polygon) -> None:
        return self.coords(shape_id, self.projected_coords(shape))


class UncalibratedCanvasError(Exception):
    pass
