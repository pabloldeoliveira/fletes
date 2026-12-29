"""Geometría del taller en centímetros. La calle está hacia Y negativo y el playón en el origen."""

from math import cos, sin, pi
from geometry import Model
import crew

AZUL, SOMBRA, PETROLEO = "194761", "142739", "187577"
CHAPA, BLANCO, METAL = "b8c9bb", "fff2c9", "8496a3"
ROJO, ORO, GOMA = "d7472f", "ffb628", "202432"
PINTURAS = ("d83f25", "236abe", "248458", "e9d3a5", "1c202b")


def herramientas(m):
    """Detalla el fondo del galpón y la mesa de muestras frente a la oficina."""
    b = m.box
    b((125, 858, 53), (410, 68, 96), PETROLEO)
    b((125, 858, 107), (423, 77, 12), "b16a43")
    b((125, 884, 195), (400, 15, 146), SOMBRA)

    for x in range(-50, 330, 46):
        m.tube((x, 872, 226), 11, 8, METAL, 8, 1)
        b((x, 872, 195), (8, 7, 60), METAL)
        b((x, 870, 166), (11, 8, 27), ROJO if x % 4 else ORO)

    for x in (0, 125, 250):

        for z in (38, 69):
            b((x, 823, z), (113, 7, 27), AZUL)
            b((x, 818, z + 4), (42, 5, 5), BLANCO)

    # Carro de herramientas y pilas de neumáticos.
    b((527, 771, 70), (146, 74, 123), ROJO, bevel=6)
    b((527, 771, 134), (157, 78, 9), SOMBRA)

    for z in range(30, 124, 19):
        b((527, 732, z), (127, 4, 5), METAL)

    for x, y, count in ((635, 477, 5), (544, 466, 3), (-727, 304, 4)):

        for k in range(count):
            m.tube((x, y, 23 + 26 * k), 43, 24, GOMA, 14)
            m.tube((x, y, 23 + 26 * k), 44, 5, "343643", 14)

        m.tube((x, y, 10 + 26 * count), 23, 2, SOMBRA, 14)

    b((-233, 302, 51), (245, 80, 91), AZUL)
    b((-233, 302, 102), (252, 90, 11), BLANCO, bevel=5)

    for i, color in enumerate(PINTURAS):
        x = -327 + i * 47
        m.tube((x, 288, 131), 19, 46, color, 12)

        for z in (110, 152):
            m.tube((x, 288, z), 20, 4, METAL, 12)

        m.tube((x, 288, 154), 16, 2, color, 12)
        b((x, 269, 130), (21, 2, 10), BLANCO)
        b((x, 267, 130), (13, 1, 4), color)


def galpon():
    """Agrupa oficina, bahía, cartelería, playón y utilería en una sola malla."""
    m = Model()
    b = m.box
    b((0, 257, 5), (1720, 1420, 2), "9c8977", bevel=92)
    b((0, 636, 7), (1490, 590, 2), "738084")
    # Cajón amarillo de 8,8 m por 4,6 m. Los cortes facilitan reconocer el acceso.
    b((205, 0, 6.5), (880, 460, 0.8), "837b70", bevel=10)

    for s in (-1, 1):
        b((205, s * 228, 8), (880, 11, 2), ORO)
        b((205 + s * 435, 0, 8), (11, 460, 2), ORO)

        for i in range(-3, 4):
            m.beam(
                (205 + s * 446, 52 * i - 20, 8),
                (205 + s * 489, 52 * i + 7, 8),
                13,
                1.7,
                ORO,
            )

    # La fachada tiene una oficina y una bahía transitable, sin colisión sobre la abertura.
    b((0, 909, 199), (1430, 22, 390), CHAPA)
    b((-430, 630, 200), (550, 560, 390), PETROLEO)
    b((-430, 349, 74), (550, 13, 132), AZUL)
    b((699, 630, 200), (25, 570, 390), CHAPA)

    for x in (-700, -150, 699):
        b((x, 345, 210), (37, 40, 408), ROJO)
        b((x, 345, 66), (49, 53, 115), SOMBRA)

        for z in (38, 83):
            b((x, 345, z), (50, 54, 18), ORO)

    for x in range(-680, 701, 46):
        b((x, 897, 198), (6, 7, 360), METAL)

    b((-561, 340, 133), (116, 14, 246), BLANCO)
    b((-561, 330, 130), (99, 10, 236), ROJO)
    b((-561, 321, 188), (80, 9, 93), SOMBRA)
    b((-526, 315, 117), (9, 9, 14), ORO)
    b((-331, 337, 202), (267, 13, 144), BLANCO)

    for i in range(3):
        b((-416 + i * 85, 326, 203), (78, 8, 125), "326582")
        b((-416 + i * 85, 320, 245), (77, 3, 26), "75b1be")
        b((-416 + i * 85, 320, 207), (77, 4, 6), BLANCO)

    # Techo de zinc, marquesina bicolor y persiana levantada.
    b((0, 608, 401), (1520, 690, 24), AZUL)

    for x in range(-740, 745, 57):
        b((x, 608, 418), (8, 688, 15), METAL)

    for z in (335, 354, 373):
        b((272, 347, z), (807, 21, 16), METAL)

    b((0, 285, 457), (1500, 49, 155), SOMBRA, bevel=15)
    b((0, 253, 461), (1464, 18, 118), AZUL)
    b((0, 237, 530), (1515, 43, 15), ROJO)
    b((0, 236, 390), (1515, 43, 13), ORO)

    for side in (-1, 1):
        x = side * 653
        m.tube((x, 232, 459), 49, 22, ROJO, 12, 1)
        m.tube((x, 220, 459), 41, 6, SOMBRA, 12, 1)
        m.beam((x - 20, 214, 439), (x + 18, 214, 477), 9, 10, BLANCO)
        m.tube((x + 16, 211, 475), 14, 10, BLANCO, 8, 1)
        m.tube((x + 16, 205, 475), 7, 4, SOMBRA, 6, 1)
        m.tube((x - 19, 211, 440), 10, 10, ORO, 8, 1)

    # Filetes, luces del techo y bandera argentina sobre la oficina.
    b((-430, 301, 306), (522, 134, 18), ORO)
    b((-430, 234, 291), (523, 12, 27), ROJO)

    for i in range(8):
        b((-650 + i * 64, 227, 291), (30, 5, 26), BLANCO)

    for x in (60, 490):
        b((x, 445, 380), (154, 33, 15), SOMBRA)
        b((x, 445, 371), (133, 25, 6), BLANCO)

    m.tube((-627, 501, 548), 5, 274, METAL, 8)

    for z, color in ((594, "4da8df"), (628, "fff8e6"), (662, "4da8df")):
        b((-554, 501, z), (146, 4, 34), color)

    m.tube((-554, 497, 628), 12, 5, ORO, 10, 1)
    herramientas(m)
    return m


def peter():
    """Viste a Peter de mecánico y conserva los doce pivotes de la cuadrilla para los gestos."""
    m = Model()
    b = m.box
    piel = "ce8759"
    tela = "275aaf"
    tinta = "261f2b"
    # Se reutilizan los mismos pivotes y padres que en los personajes jugables.
    huesos = crew.mover().joints

    def hueso(nombre):
        """Activa el hueso de referencia para las siguientes caras."""
        m.joint(nombre, *huesos[nombre])

    hueso("Base")
    hueso("Cadera")
    m.oval((0, 0, 0), [(76, 13, 18), (85, 17, 23), (98, 15, 20)], AZUL, 10)
    m.tube((0, 0, 94), 20, 8, GOMA)
    hueso("Pecho")
    m.oval(
        (0, 0, 0), [(94, 19, 24), (113, 23, 28), (132, 21, 30), (142, 12, 19)], tela, 12
    )
    m.tube((0, 0, 145), 11, 15, piel)
    m.tube((0, 0, 142), 14, 7, SOMBRA)
    b((22, 0, 116), (3, 3, 42), CHAPA)
    b((21, 13, 126), (4, 15, 8), BLANCO, bevel=1.5)
    b((23, 13, 126), (2, 10, 2), ROJO)
    b((20, -13, 119), (4, 12, 13), AZUL)
    b((21, -11, 127), (2, 2, 10), ORO)
    hueso("Cabeza")
    m.oval(
        (3, 0, 0),
        [(143, 12, 13), (152, 18, 18), (165, 19, 20), (177, 16, 17), (181, 10, 14)],
        piel,
        12,
    )
    m.oval(
        (-6, 0, 0),
        [(149, 9, 13), (166, 17, 20), (181, 16, 17), (187, 11, 14)],
        tinta,
        12,
    )

    for i in range(13):
        a = pi * i / 12
        m.oval(
            (-2, 21 * cos(a), 161 + 22 * sin(a)),
            [(-8, 6, 5), (0, 13, 10), (7, 9, 8), (10, 4, 4)],
            tinta if i % 3 else "392839",
            8,
        )

    for y, z in ((-7, 178), (6, 180)):
        m.oval(
            (12, y, 0),
            [(z - 9, 4, 5), (z - 3, 10, 11), (z + 7, 8, 7), (z + 9, 2, 2)],
            tinta,
            8,
        )

    for s in (-1, 1):
        m.tube((4, 19 * s, 157), 5, 6, piel, 8, 1)
        m.beam((22, 3 * s, 166), (19, 13 * s, 168), 3, 3, tinta)
        b((20, 8 * s, 162), (4, 9, 4), BLANCO, bevel=1)
        b((22.2, 7 * s, 162), (1.3, 4, 4), tinta)
        b((20, 8 * s, 160), (4, 9, 1), tinta)

    b((23, 0, 157), (9, 8, 8), "df9162", bevel=3)
    b((21, 0, 150), (4, 15, 6), tinta, bevel=1.8)
    b((23.1, 0, 151.6), (1, 12, 2), BLANCO)

    for s, lado in ((-1, "I"), (1, "D")):
        y = s * 12
        hueso("Muslo_" + lado)
        m.oval((0, y, 0), [(46, 11, 10), (80, 14, 11), (85, 13, 11)], AZUL)
        hueso("Pierna_" + lado)
        m.oval((0, y, 0), [(10, 10, 9), (51, 11, 10)], AZUL)
        b((4, y, 8), (35, 21, 16), "623737", bevel=5)
        b((4, y, 3), (36, 22, 6), GOMA, bevel=5)
        y = s * 30
        hueso("Brazo_" + lado)
        m.oval((0, y, 0), [(99, 9, 9), (127, 12, 11), (137, 10, 10), (141, 4, 6)], tela)
        m.tube((0, y, 105), 10, 6, ORO)
        hueso("Codo_" + lado)
        m.oval((0, y, 0), [(77, 7, 7), (94, 9, 8), (101, 8, 8)], piel)
        b((1, y, 70), (17, 15, 17), piel, bevel=5)
        b((6, y - s * 7, 72), (8, 6, 9), piel, bevel=2)

        if s == 1:
            b((8, y, 64), (6, 5, 40), METAL)
            m.tube((8, y, 45), 9, 6, CHAPA, 8, 1)
            m.tube((8, y, 45), 5, 8, GOMA, 6, 1)

    assert m.joints == huesos
    return m
