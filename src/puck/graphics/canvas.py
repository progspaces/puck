import tkinter as tk
import numpy as np

from ..geometry import transform_shape

class Canvas(tk.Canvas): 
    real_to_proj: np.ndarray
    def __init__(self, root, height, width, background, real_to_proj):
        super(root, height=height, width=width, background=background)
        self.real_to_proj = real_to_proj

    def make_polygon(self, coords, *args, **kwargs):
        transformed_coords= transform_shape(coords, self.real_to_proj)
        unwrapped_coords = transformed_coords.flat_unwrap()
        return self.create_polygon(unwrapped_coords, *args, **kwargs)

    def change_polygon(self, id, coords, *args, **kwargs):
        transformed_coords= transform_shape(coords, self.real_to_proj)
        unwrapped_coords = transformed_coords.flat_unwrap()
        return self.coords(id, unwrapped_coords, *args, **kwargs)
        