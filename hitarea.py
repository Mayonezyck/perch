"""Set the native input region even on systems without the optional PyGObject Cairo bridge."""

from ctypes import CDLL, c_void_p, c_int, py_object, c_char_p, pythonapi
from PIL import ImageFilter
import sys
import math

get_pointer = pythonapi.PyCapsule_GetPointer
get_pointer.restype = c_void_p
get_pointer.argtypes = [py_object, c_char_p]
gtk = CDLL("gtk-3-vs17.dll" if sys.platform == "win32" else "libgtk-3.so.0")
cairo = CDLL("cairo-2.dll" if sys.platform == "win32" else "libcairo.so.2")
cairo.cairo_region_create_rectangles.restype = c_void_p
cairo.cairo_region_create_rectangles.argtypes = [c_void_p, c_int]
cairo.cairo_region_destroy.argtypes = [c_void_p]
cairo.cairo_region_destroy.restype = None
gtk.gtk_widget_input_shape_combine_region.restype = None
gtk.gtk_widget_input_shape_combine_region.argtypes = [c_void_p, c_void_p]


def apply(win, frame, x, y):
    mask = frame.getchannel("A").filter(ImageFilter.MaxFilter(5))
    spans = []
    for j in range(mask.height):
        line = mask.crop((0, j, mask.width, j + 1)).getbbox()
        if line:
            spans.extend((x + line[0], y + j, line[2] - line[0], 1))
    rects = (c_int * len(spans))(*spans)
    region = cairo.cairo_region_create_rectangles(rects, len(spans) // 4)
    try:
        gtk.gtk_widget_input_shape_combine_region(get_pointer(win.__gpointer__, None), region)
    finally:
        cairo.cairo_region_destroy(region)


def round_panel(win, bounds):
    """Keep transparent shadow pixels out of Windows' non-composited fallback."""
    import cairo as draw
    width, height = bounds.width - 24, bounds.height - 25
    if min(width, height) < 40:
        return
    r = 19
    shape = draw.Region()
    for row in range(height):
        dy = max(0, r - min(row, height - row - 1) - 0.5)
        inset = round(r - math.sqrt(r * r - dy * dy))
        shape.union(draw.RectangleInt(12 + inset, 11 + row, width - 2 * inset, 1))
    win.shape_combine_region(shape)
