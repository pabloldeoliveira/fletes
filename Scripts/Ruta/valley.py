"""Modelos del valle y trazado de la ruta de Paso del Pino."""

import math
from random import Random

from geometry import Model, ModeloVial

WOOD, BARK, LIGHT, SHADE = "ae6237", "673a35", "ffe6af", "354456"


ROAD_SEED = 95
CURVE_START_CM = 3500
CURVE_END_CM = 26500
CURVE_WIDTH_CM = 1550


def ground():
    """Genera el suelo plano y la caja de colisión que comparten todas las vistas del valle."""
    m = Model()
    grass = "92ab58"
    # Se conserva el contorno original de 1100 × 810 m con muestras cada 25 m.
    # RutaCurvedGround usa sus límites para generar la superficie de las proyecciones 3D.
    edge_cm = 2500
    corners = [(-40000, -40500), (70000, -40500), (70000, 40500), (-40000, 40500)]

    for (x, y), (u, v) in zip(corners, corners[1:] + corners[:1]):
        count = math.ceil(math.hypot(u - x, v - y) / edge_cm)

        for i in range(count):
            a = (x + (u - x) * i / count, y + (v - y) * i / count)
            b = (x + (u - x) * (i + 1) / count, y + (v - y) * (i + 1) / count)
            m.face(((15000, 0, 0), (*a, 0), (*b, 0)), grass)
            m.face(((15000, 0, -130), (*b, -130), (*a, -130)), grass)
            m.face(((*a, -130), (*b, -130), (*b, 0), (*a, 0)), grass)

    return m


def lodge(store):
    """Construye un almacén o un galpón con la fachada orientada hacia Y positivo."""
    m = Model()
    box = m.box
    wall, roof = ("dc8041", "963e30") if store else ("328487", "255467")
    box((0, 0, 24), (1280, 805, 48), SHADE)
    box((0, 0, 255), (1210, 742, 450), wall)

    for i in range(-11, 12):
        box((50 * i, 373, 238), (5, 7, 415), wall)

    for y in (-370, 370):
        m.beam((-605, y, 460), (605, y, 460), 8, 35, LIGHT)

    for s in (-1, 1):
        # Frontones, aleros y techo de chapa acanalada.
        x = s * 606
        m.face([(x, -370, 475), (x, 370, 475), (x, 0, 681)][::s], wall)
        m.beam((-687, 0, 683), (-687, 467 * s, 444), 10, 32, LIGHT)
        m.beam((687, 0, 683), (687, 467 * s, 444), 10, 32, LIGHT)
        m.beam((0, 0, 680), (0, 467 * s, 441), 1360, 22, roof)

        for i in range(-12, 13):
            m.beam((54 * i, 0, 695), (54 * i, 467 * s, 456), 7, 9, roof)

        for y in (-360, 360):
            box((s * 597, y, 239), (21, 25, 432), LIGHT)

        x = 340 * s
        box((x, 379, 215), (286, 23, 219), LIGHT)
        box((x, 394, 215), (255, 14, 193), "254456")

        for off in (-45, 45):
            box((x + off, 405, 215), (9, 10, 194), LIGHT)

        box((x, 405, 246), (265, 10, 9), LIGHT)
        box((x, 416, 106), (310, 58, 17), WOOD)

    box((0, 380, 163), (216, 30, 288), LIGHT)
    box((0, 400, 157), (184, 17, 277), "264d56")
    box((0, 412, 190), (144, 11, 139), "172b40")
    box((0, 417, 150), (9, 8, 280), WOOD)
    box((0, 528, 12), (1310, 315, 24), "bb8560")

    for x in (-570, -161, 161, 570):
        box((x, 630, 181), (24, 24, 334), LIGHT)
        m.beam((x, 630, 270), (x, 551, 369), 19, 19, WOOD)

    box((0, 633, 351), (1340, 23, 30), LIGHT)
    m.beam((0, 356, 418), (0, 711, 345), 1350, 24, roof)
    box((0, 486, 475), (677, 55, 148), LIGHT, bevel=12)
    box((0, 518, 475), (645, 15, 126), "183d43")
    box((436, -90, 620), (92, 100, 281), BARK)
    box((436, -90, 754), (118, 123, 28), SHADE)

    if store:

        for i in range(-10, 11):
            box((62 * i, 709, 331), (62, 26, 46), LIGHT if i % 2 else "d84931")

        for x in (-360, 360):
            box((x, 551, 82), (246, 71, 16), WOOD)

            for off in (-86, 86):
                box((x + off, 551, 55), (17, 68, 54), BARK)
    else:

        for i in range(3):
            box((-427 + i * 116, 580, 77), (111, 91, 106), "9f653b", bevel=3)
            box((-427 + i * 116, 580, 131), (114, 94, 10), WOOD)

    return m


def pine(light):
    """Crea un pino por niveles con una de dos paletas de follaje."""
    m = Model()
    m.oval((0, 0, 0), [(0, 34, 30), (426, 14, 17)], BARK, 7)
    colors = ("23645a", "2e8060", "58944f", "87ad55") if light else ("194652", "215e59", "287562", "479065")

    for j, color in enumerate(colors):
        r, z = 163 - j * 26, 153 + j * 113
        m.oval(
            (0, 0, z),
            [(-29, r * 0.66, r * 0.66), (0, r, r), (r * 1.5, 16, 14), (r * 1.75, 1, 1)],
            color,
            8,
            phase=0.27 * j,
        )

    return m


def poplar():
    """Genera un álamo de copa alta con hojas de tonos otoñales."""
    m = Model()
    m.tube((0, 0, 238), 26, 476, BARK, 7)

    for x, y, z, r, c in (
        (0, 0, 423, 140, "bc9c34"),
        (-89, 12, 370, 97, "e7972e"),
        (33, -61, 533, 91, "f3be47"),
        (70, 56, 464, 82, "ffca51"),
    ):
        m.oval(
            (x, y, z),
            [(-178, 26, 30), (-66, r, r), (75, r * 0.9, r * 0.9), (216, 47, 41), (240, 5, 5)],
            c,
            8,
        )

    return m


def fence():
    """Genera un tramo de cerco para repetir junto a la ruta."""
    m = Model()

    for x in (-237, 0):
        m.box((x, 0, 72), (19, 21, 144), WOOD, bevel=2)
        m.box((x, 0, 136), (21, 24, 20), LIGHT)

    for z in (56, 104):
        m.box((0, 12, z), (474, 11, 23), "d6a46f")

    return m


def pole():
    """Modela un poste con cruceta, aisladores y bandas de señalización."""
    m = Model()
    m.tube((0, 0, 420), 14, 840, WOOD, 8)
    m.box((0, 0, 771), (22, 193, 20), BARK)

    for y in (-79, 79):
        m.tube((0, y, 802), 9, 42, SHADE)
        m.tube((0, y, 813), 13, 9, LIGHT)

    for z in (130, 165, 200):
        m.tube((0, 0, z), 15, 17, "f5aa32")

    return m


def summit():
    """Compone una sierra de laderas facetadas y cumbre nevada."""
    m = Model()
    m.oval((0, 0, 0), [(-800, 6000, 5500), (3200, 2350, 2100), (4850, 950, 750)], "628489", 9)
    m.oval((0, 0, 0), [(3199, 2359, 2112), (4570, 1216, 1022), (5400, 260, 317)], "95aaa5", 9)
    m.oval((0, 0, 0), [(4460, 1340, 1140), (5230, 605, 562), (5610, 23, 45)], "fff3d6", 9)
    return m


def scrub():
    """Agrupa arbustos y flores pequeñas en una sola malla."""
    m = Model()

    for x, y, z, r, c in ((0, 0, 21, 54, "638444"), (59, 19, 10, 41, "9ba33d"), (-34, 24, 9, 36, "406f50")):
        m.oval((x, y, z), [(-28, 35, 38), (7, r, r), (49, r * 0.45, r * 0.57)], c, 7)

    for i in range(4):
        m.tube((i * 14 - 15, -41, 26), 2, 52, "657b3c", 4)
        m.tube((i * 14 - 15, -41, 54), 7, 12, "ffbb2a", 6)

    return m


def windmill():
    """Construye un molino de campo con torre y aspas radiales."""
    m = Model()

    for s in (-1, 1):

        for t in (-1, 1):
            m.beam((141 * s, 141 * t, 0), (36 * s, 36 * t, 1120), 19, 19, SHADE)
            m.beam((141 * s, 141 * t, 0), (-88 * s, 88 * t, 590), 9, 9, SHADE)
            m.beam((88 * s, 88 * t, 590), (-36 * s, 36 * t, 1120), 9, 9, SHADE)

    m.box((0, 0, 1120), (231, 195, 71), BARK)

    for i in range(14):
        a = math.tau * i / 14

        def pt(r, offset):
            """Ubica un punto del aspa por su radio y desplazamiento angular en radianes."""
            return (151, r * math.cos(a + offset), 1140 + r * math.sin(a + offset))

        m.beam(pt(32, 0), pt(333, 0.16), 9, 12, SHADE)
        m.beam(pt(143, 0), pt(337, 0.16), 23, 71, "cad2ce" if i % 2 else LIGHT)
        m.beam(pt(335, 0.16), pt(335, 0.16 + math.tau / 14), 8, 10, SHADE)

    m.tube((157, 0, 1140), 63, 67, "d44422", 16, 0)
    return m


def road_y(x):
    """Devuelve la coordenada lateral del camino en centímetros para el avance x."""

    if not CURVE_START_CM < x < CURVE_END_CM:
        return 0

    # La curva empieza y termina con tangente horizontal para empalmar con las rectas.
    progress_cm = x - CURVE_START_CM
    curve_length_cm = CURVE_END_CM - CURVE_START_CM
    return CURVE_WIDTH_CM * (1 - math.cos(math.tau * progress_cm / curve_length_cm)) / 2


def road():
    """Genera el asfalto, las banquinas, la señalización y los playones con semilla fija."""
    m = ModeloVial()
    rng = Random(ROAD_SEED)

    def playon(x, y, z, ancho, fondo, bisel, tono):
        """Divide la cara superior del playón conservando los biseles, la altura y la huella."""
        izquierda, derecha = x - ancho / 2, x + ancho / 2
        inicio, fin = y - fondo / 2, y + fondo / 2
        franjas = ((inicio, bisel), (inicio + bisel, 0), (fin - bisel, 0), (fin, bisel))

        for (a, u), (b, v) in zip(franjas, franjas[1:]):
            m.face([(izquierda + u, a, z), (derecha - u, a, z), (derecha - v, b, z), (izquierda + v, b, z)], tono)

    for x in range(-5300, 35500, 300):
        a, b = road_y(x), road_y(x + 300)

        def strip(left, right, z, c):
            """Traza una franja del tramo actual entre dos desplazamientos laterales en centímetros."""
            m.face(
                [(x, a + left, z), (x + 300, b + left, z), (x + 300, b + right, z), (x, a + right, z)], c
            )

        strip(-610, 610, 1, "c49156")
        strip(-455, 455, 2, "46515a")

        for s in (-1, 1):
            strip(435 * s - 6, 435 * s + 6, 3, "f6dfb8")

            for _ in range(6):
                y = rng.uniform(490, 655)
                m.box((x + rng.randint(0, 300), a + y * s, 2), (rng.randint(6, 43), 14, 2), "e2b26c")

        if x % 600 == 100:
            strip(-7, 7, 3, "f9b64a")

    for x in (0, 30000):
        playon(x, -80, 3, 5500, 3030, 615, "d4a161")
        playon(x, 0, 4, 5310, 1120, 270, "bd854f")

        for s in (-1, 1):
            m.box((x, 236 * s, 5), (845, 14, 1.5), LIGHT)
            m.box((x + s * 422, 0, 5), (14, 479, 1.5), LIGHT)

        m.box((x - 165, -466, 5), (422, 262, 2), "754934", bevel=22)
        m.box((x - 165, -466, 6), (397, 239, 2), "e29338" if not x else "218981", bevel=14)

    return m
