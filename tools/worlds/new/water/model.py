"""This world's shape, drawn with CAD (build123d, millimetres). Replace it with your own.

It must be one sealed solid with a bowl. The front, where water enters, faces -y. z is up from the floor.
"""

from build123d import Align, Axis, Box, Pos, fillet

cm, WALL = 10, 22


def part(s):
    w, d, lip, r = (s[k] * cm for k in ("bowl_width", "bowl_depth", "lip_height", "corner"))
    foot, top = 30 * cm, 125 * cm
    low = (Align.CENTER, Align.MIN, Align.MIN)
    hole = Pos(0, WALL, foot + 5 * cm) * Box(w - 2 * WALL, d - 2 * WALL, top - foot - 10 * cm, align=low)
    hole = fillet(hole.edges().filter_by(Axis.Y, reverse=True) + hole.edges().filter_by(Axis.Y), min(r, (d - 2 * WALL) / 2 - 1))
    window = Pos(0, -WALL, lip) * Box(w - 2 * WALL, 3 * WALL, top - 5 * cm - lip, align=low)
    return Pos(0, 0, foot) * Box(w, d, top - foot, align=low) - hole - window
