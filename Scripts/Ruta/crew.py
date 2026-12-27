"""Modelos del fletero y de la carga de Paso del Pino."""

from geometry import Model


def crate():
    """Crea un cajón de madera con el origen en la base para apoyarlo en el playón."""
    m = Model()

    for z in (6, 17, 28, 39):
        m.box((0, 0, z), (61, 48, 10.8), "b15d32" if z == 17 else "cc7840", bevel=1)

    for y in (-25, 25):

        for x in (-27, 27):
            m.box((x, y, 23), (7, 3, 46), "f5b860")

            for z in (5, 41):
                m.tube((x, y * 1.07, z), 1, 1, "503d35", 6, 1)

        m.beam((-23, y, 3), (23, y, 42), 3, 6, "f1a758")
        m.box((9, y * 1.08, 23), (19, 1, 13), "fff3d1")
        m.box((9, y * 1.11, 23), (12, 0.6, 3), "284860")

    for x in (-29, 29):
        m.box((x, 0, 46), (6, 52, 3), "f6be72")

    m.box((0, 0, 45), (53, 50, 2), "df9954")
    return m


def mover():
    """Construye el fletero y su esqueleto para las posturas de marcha y carga."""
    m = Model()
    skin, navy, denim, cream, ink = "bd6745", "233957", "335986", "ffeed0", "252435"
    m.joint("Base", (0, 0, 0))
    m.joint("Cadera", (0, 0, 87), "Base")
    m.oval((0, 0, 0), [(77, 12, 17), (85, 16, 21), (98, 14, 19)], denim, 10)
    m.oval((0, 0, 96), [(-4, 16, 21), (4, 16, 21)], ink, 10)
    m.box((16, 0, 96), (2, 9, 6), "e99f3e", bevel=0.9)
    m.joint("Pecho", (0, 0, 99), "Cadera")
    m.oval(
        (0, 0, 0), [(98, 16, 21), (109, 18, 22), (130, 17, 26), (139, 13, 23), (144, 10, 11)], "147d81", 12
    )
    m.oval((0, 0, 0), [(123, 18, 26), (129, 17.5, 27)], "57b6af", 12)
    m.tube((0, 0, 145), 10, 13, skin)
    m.tube((0, 0, 142), 13, 5, navy)
    # Tiradores cruzados y parche en la espalda.

    for s in (-1, 1):
        m.beam((-16, 12 * s, 100), (-18, -12 * s, 136), 5, 3, navy)
        m.beam((16, 12 * s, 103), (14, 13 * s, 139), 4, 4, navy)

    m.box((-20, 0, 118), (3, 11, 8), "ed9a42", bevel=1)
    m.joint("Cabeza", (0, 0, 147), "Pecho")
    m.oval((2, 0, 0), [(145, 10, 11), (152, 15, 15), (168, 16, 17), (179, 12, 14)], skin, 12)
    m.oval((-6, 0, 0), [(149, 9, 13), (165, 13, 17), (177, 10, 15)], "3c2730", 12)
    m.oval((8, 0, 0), [(143, 7, 8), (148, 11, 14), (154, 11, 14)], "492932", 10)

    for s in (-1, 1):
        m.tube((1, 16 * s, 159), 4, 6, skin, 8, 1)
        m.box((17, 7 * s, 163), (4, 11, 7), ink, bevel=1)
        m.box((19.1, 7 * s, 164), (1, 6, 1.5), "72969b")
        m.box((8, 15 * s, 163), (16, 2, 2), ink)

    m.box((18, 0, 163), (2, 7, 2), ink)
    m.box((19, 0, 158), (6, 6, 6), "cf7956", bevel=1.8)
    m.box((19, 0, 150), (1, 7, 1.2), cream)
    m.oval((-1, 0, 0), [(168, 19, 19), (177, 18, 18), (183, 12, 13), (185, 5, 6)], "ec5b27", 12)
    m.box((16, 0, 169), (26, 35, 3), "b53225", bevel=9)
    m.box((17, 0, 175), (1.2, 11, 7), cream)
    m.box((-20, 0, 171), (1, 13, 4), navy)

    for s, side in [(-1, "I"), (1, "D")]:
        y = s * 11
        m.joint("Muslo_" + side, (0, y, 85), "Cadera")
        m.oval((0, y, 0), [(48, 10, 9), (69, 12, 10), (85, 13, 10)], denim)
        m.box((-10, y, 77), (4, 14, 13), navy, bevel=1.6)
        m.joint("Pierna_" + side, (0, y, 49), "Muslo_" + side)
        m.oval((0, y, 0), [(11, 9, 8), (40, 10, 9), (52, 10.5, 9.5)], navy)
        m.tube((0, y, 18), 10, 5, "537696", 10)
        m.box((5, y, 7), (33, 19, 14), "82432f", bevel=6)
        m.box((5, y, 2), (35, 20, 4), ink, bevel=5)
        m.box((10, y, 14), (9, 15, 2), "bd7641", bevel=0.8)
        y = s * 27
        m.joint("Brazo_" + side, (0, y, 133), "Pecho")
        m.oval((0, y, 0), [(107, 9, 8), (129, 11, 10), (136, 9, 8), (140, 4, 5)], "147d81")
        m.tube((0, y, 109), 10, 5, "59b9b4")
        m.tube((0, y, 102), 7, 10, skin)
        m.joint("Codo_" + side, (0, y, 99), "Brazo_" + side)
        m.oval((0, y, 0), [(78, 6, 6), (92, 8, 7), (102, 7, 7)], skin)
        m.tube((0, y, 78), 8, 7, "ed9a3c")
        m.box((1, y, 69), (16, 13, 16), "463644", bevel=5)
        m.box((6, y - s * 6, 71), (8, 6, 9), "63423a", bevel=2)

    return m
