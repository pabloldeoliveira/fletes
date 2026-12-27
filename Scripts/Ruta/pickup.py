"""Carrocería bicolor con cuatro anclajes para la suspensión de Chaos."""

import math
from geometry import Model

red, cherry, ivory, trim = "d83f25", "91232a", "f5e5b9", "ddd7be"
steel, tire, dark, glass = "77858b", "222636", "192336", "294c61"


def pickup():
    """Construye la carrocería, la caja abierta y los pivotes de las ruedas."""
    m = Model()
    box = m.box
    m.joint("Chasis", (0, 0, 0))
    box((0, 0, 49), (461, 145, 24), dark, bevel=10)
    box((0, 0, 89), (470, 182, 42), red, bevel=9)
    box((0, 0, 91), (471, 184, 17), ivory, bevel=9)
    box((0, 0, 80), (472, 185, 3), steel, bevel=9)
    # Piso de madera, bordes y portón trasero de la caja abierta.
    box((-122, 0, 110), (212, 162, 5), "713735")

    for y in range(-70, 71, 14):
        box((-120, y, 113), (209, 12, 3), "b56a42")

    for x in (-231, -13):
        box((x, 0, 116), (9, 179, 34), red, bevel=4)

    box((-237, 0, 112), (4, 130, 27), cherry, bevel=1)
    box((-240, 0, 119), (3, 27, 6), steel)
    box((-241, 0, 121), (2, 25, 2), trim)

    for y in (-46, -27, 27, 46):
        box((-239, y, 107), (3, 14, 3), red)

    # El ancho de la cabina disminuye hacia el techo.
    def cab(z, left, right, width):
        """Devuelve el contorno horizontal de la cabina a la altura z."""
        return [(left, -width, z), (right, -width, z), (right, width, z), (left, width, z)]

    m.loft([cab(106, -7, 126, 87), cab(122, -6, 122, 87), cab(172, 0, 94, 76)], glass)
    box((50, 0, 173), (118, 164, 10), ivory, bevel=12)
    box((50, 0, 179), (105, 150, 4), ivory, bevel=14)
    box((52, 0, 168), (116, 165, 3), cherry, bevel=10)
    box((57, 0, 116), (127, 182, 17), red, bevel=7)
    box((178, 0, 114), (112, 180, 17), red, bevel=6)
    box((174, 0, 123), (99, 124, 5), "ed5130", bevel=10)

    for s in (-1, 1):
        y = 88 * s
        box((-123, y, 118), (220, 9, 24), red, bevel=3)
        box((-123, y, 130), (220, 11, 4), ivory, bevel=2)
        box((14, y, 103), (4, 9, 38), cherry)
        box((57, y, 63), (126, 12, 36), red, bevel=4)
        box((50, 98 * s, 41), (121, 16, 8), steel, bevel=3)
        box((52, 98 * s, 46), (118, 14, 3), dark)
        box((-63, y, 59), (105, 9, 28), red)

        for x in (-211, 211):
            box((x, y, 62), (44, 9, 24), red)

        for x in (-146, 146):

            for i in range(8):
                a, b = i * math.pi / 8, (i + 1) * math.pi / 8
                m.beam(
                    (x + 44 * math.cos(a), 93 * s, 37 + 44 * math.sin(a)),
                    (x + 44 * math.cos(b), 93 * s, 37 + 44 * math.sin(b)),
                    8,
                    6,
                    red,
                )

        m.beam((-2, y, 119), (5, 76 * s, 170), 16, 14, red)
        m.beam((122, y, 120), (95, 76 * s, 170), 8, 8, ivory)
        m.beam((94, y, 120), (91, 76 * s, 170), 4, 4, steel)
        m.beam((90, y, 125), (86, 107 * s, 137), 3, 3, steel)
        box((86, 108 * s, 140), (7, 15, 21), ivory, bevel=3)
        box((82, 108 * s, 140), (2, 12, 16), glass)
        box((32, 94 * s, 107), (19, 4, 4), trim, bevel=1)
        box((61, 93 * s, 92), (31, 3, 10), cherry)
        box((61, 95 * s, 92), (23, 2, 3), ivory)
        box((-236, 79 * s, 102), (6, 16, 44), dark, bevel=2)

        for z, c in ((91, "ff3335"), (105, "e6392c"), (118, "ffaf42")):
            box((-240, 79 * s, z), (4, 13, 11), c, bevel=1)

        box((239 * s, 0, 57), (18, 196, 14), trim, bevel=6)
        box((239 * s, 0, 52), (17, 190, 5), steel, bevel=5)
        box((248 * s, 0, 61), (3, 42, 13), dark)
        box((250 * s, 0, 61), (2, 37, 8), ivory)
        box((251 * s, 0, 61), (1, 26, 3), steel)
        m.tube((237, 71 * s, 97), 18, 8, steel, 16, 0)
        m.tube((242, 71 * s, 97), 14, 6, "fff6cb", 16, 0)
        box((241, 71 * s, 74), (6, 29, 8), "ffa331")

    box((236, 0, 95), (6, 101, 45), dark)

    for z in (78, 86, 94, 102, 110):
        box((240, 0, z), (5, 101, 3), trim)

    m.oval((244, 0, 96), [(-2, 13, 6), (2, 13, 6)], "276294", 12, 0)

    for i, (x, y) in enumerate(((146, -85), (146, 85), (-146, -85), (-146, 85))):
        m.joint("Eje" + str(i), (x, y, 35), "Chasis")
        m.tube((x, y, 35), 6, 10, dark, 8, 1)

    return m


def wheel():
    """Crea una rueda reutilizable con banda de rodadura y llanta de dos caras."""
    m = Model()
    m.oval(
        (0, 0, 0),
        [(h, r, r) for h, r in ((-13, 28), (-10, 36), (-6, 37), (6, 37), (10, 36), (13, 28))],
        tire,
        24,
        1,
    )

    for s in (-1, 1):

        for y, r, c in (
            (13, 25, "363847"),
            (13.4, 21, ivory),
            (14, 18, steel),
            (15, 13, red),
            (16, 9, trim),
        ):
            m.tube((0, s * y, 0), r, 1.8, c, 20, 1)

        for i in range(6):
            a = i * math.tau / 6
            m.tube((11 * math.cos(a), s * 16, 11 * math.sin(a)), 1.7, 1.5, dark, 6, 1)

    return m
