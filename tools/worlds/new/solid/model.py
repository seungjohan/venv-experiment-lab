"""This world's things, drawn with CAD (build123d, millimetres). Replace them with your own."""

from build123d import Align, Box, Pos, Rot
from solid import Thing

cm = 10


def things(s):
    """A block on a slope. s holds this test's settings."""
    a = s["size"] * cm
    up = (Align.CENTER, Align.CENTER, Align.MIN)
    place = Pos(0, 0, 80 * cm) * Rot(0, s["tilt"], 0)
    return {
        "slope": Thing(place * Box(300 * cm, 40 * cm, 2 * cm, align=(Align.CENTER, Align.CENTER, Align.MAX)), fixed=True, friction=s["friction"], color=(0.6, 0.65, 0.7, 1)),
        "block": Thing(place * Box(a, a, a / 2, align=up), friction=s["friction"]),
    }
