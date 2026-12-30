"""Genera las tres bocas, la conexión vial y el parque automotor de Paso del Pino en cm."""

from math import cos, sin, hypot, pi
from random import Random

from geometry import Model, ModeloVial
from valley import road_y

CENTRO = (15000, 1410)
OESTE, ESTE, RAMAL = -3850, 1950, -2100
ANCHO, ALTO = 765, 550  # Semiancho y gálibo libre bajo la losa.
ACCESO, FONDO = 6000, -4900
CARRIL = 224
GRIS, OSCURO, MARFIL = "a8aca3", "243a47", "fff0cd"
ORO, VERDE, ROJO = "ffc539", "126958", "e45634"
ASFALTO, BORDE = "46515a", "c49156"
# Largo, ancho, altura, color, longitud del techo y desplazamiento de la cabina.
AUTOS = {
    "Escarabajo": (416, 181, 149, "fae2aa", 144, -10),
    "Cabrio": (384, 172, 133, "308ccb", 0, -5),
    "Sedan": (451, 177, 143, "c7ced1", 174, -11),
    "Compacto": (362, 165, 141, "dfa86b", 136, -22),
    "Hatch": (360, 155, 145, "e94a36", 163, -29),
    "Clasico": (422, 166, 144, "199a98", 170, -9),
    "Coupe": (472, 188, 137, "343847", 125, -25),
}


def auto(nombre):
    """Combina carrocería, cristales, ópticas, patente y ruedas en una sola malla por auto."""
    m = Model()
    b = m.box
    largo, ancho, alto, tono, techo, dx = AUTOS[nombre]
    x, y = largo / 2, ancho / 2
    vidrio, goma, metal = "295068", "1b2330", "dce4dc"
    redondo = nombre in ("Compacto", "Escarabajo")
    b((0, 0, 52), (largo, ancho, 55), tono, bevel=28 if redondo else 14)
    b((0, 0, 82), (largo - 16, ancho - 4, 14), tono, bevel=28)
    b((0, 0, 29), (largo - 38, ancho - 10, 13), goma, bevel=12)

    if techo:
        # Parabrisas y luneta inclinados, con una cola más vertical en los hatchbacks.
        atras = 15 if nombre in ("Compacto", "Hatch") else 54
        a, d = dx - techo / 2, dx + techo / 2
        m.loft(
            [
                [(u, v, z) for u, v in ((i, -w), (j, -w), (j, w), (i, w))]
                for i, j, w, z in ((a - atras, d + 55, y - 6, 87), (a, d, y - 20, alto - 7))
            ],
            vidrio,
        )
        b((dx, 0, alto - 4), (techo + 7, ancho - 35, 11), tono, bevel=13)

        for s in (-1, 1):

            for u, v in ((a - atras, a), (dx - 5, dx - 5), (d + 55, d)):
                m.beam((u, s * (y - 6), 87), (v, s * (y - 20), alto - 6), 9, 9, tono)
    else:
        b((dx, 0, 89), (189, ancho - 19, 5), goma, bevel=12)

        for s in (-1, 1):
            b((-21, s * 37, 102), (23, 52, 48), "b96536", bevel=6)
            m.beam((87, s * (y - 9), 89), (51, s * (y - 17), 133), 7, 8, metal)

        m.beam((86, 0, 89), (51, 0, 131), ancho - 29, 5, vidrio)
        b((51, 0, 133), (8, ancho - 28, 6), metal)

    for s in (-1, 1):
        b((s * x, 0, 40), (11, ancho - 10, 14), metal, bevel=4)
        b((s * (x + 2), 0, 57), (6, 48, 16), MARFIL)
        b((s * (x + 3), 0, 64), (7, 49, 4), "32608c")
        b((76, s * (y + 3), 93), (19, 18, 11), tono, bevel=5)
        b((-18, s * y, 76), (21, 3, 5), metal)
        b((x, s * (y - 29), 70), (6, 31, 16), MARFIL, bevel=2)
        b((-x, s * (y - 28), 69), (7, 33, 19), "cf291f")
        b((-x - 1, s * (y - 20), 74), (7, 12, 8), ORO)

        for k in (-1, 1):
            eje = k * largo * 0.31

            for radio, espesor, offset, color in ((34, 22, -7, goma), (21, 5, 6, metal), (10, 6, 8, OSCURO)):
                m.tube((eje, s * (y + offset), 34), radio, espesor, color, 12, 1)

    b((x, 0, 74), (6, 69, 12), OSCURO)
    return m


def curva(a, b, c, cantidad):
    """Redondea un cambio de rumbo con una Bézier cuadrática sin repetir el extremo."""

    for i in range(cantidad):
        t = i / cantidad
        yield tuple((1 - t) ** 2 * u + 2 * t * (1 - t) * v + t * t * w for u, v, w in zip(a, b, c))


def enlace():
    """Dibuja el eje de la autopista desde la boca lateral hasta el acceso de El Pinar."""
    x = CENTRO[0]
    r = 1480
    yield (x, road_y(x))
    yield (x, FONDO + r)

    for i in range(1, 25):
        a = i * pi / 48
        yield (x - r + r * cos(a), FONDO + r - r * sin(a))

    for i in range(25):
        a = i * pi / 48
        yield (ACCESO + r - r * sin(a), FONDO + r - r * cos(a))

    yield (ACCESO, road_y(ACCESO))


def desplazar(p, a, b, distancia):
    """Desplaza un punto según la normal derecha del segmento a-b."""
    x, y = b[0] - a[0], b[1] - a[1]
    f = distancia / hypot(x, y)
    return p[0] - y * f, p[1] + x * f


def carriles():
    """Obtiene dos circuitos cerrados con sentidos opuestos y circulación por la derecha."""
    x = CENTRO[0]
    r = 900
    puntos = list(
        curva((ACCESO, road_y(ACCESO) - r), (ACCESO, road_y(ACCESO)), (ACCESO + r, road_y(ACCESO + r)), 22)
    )
    puntos.extend((i, road_y(i)) for i in range(ACCESO + r, x - r, 100))
    puntos.extend(curva((x - r, road_y(x - r)), (x, road_y(x)), (x, road_y(x) - r), 22))
    puntos.extend(list(enlace())[1:-1])
    # Subdividir las rectas largas antes de calcular las normales de los empalmes.
    eje = []

    for a, b in zip(puntos, puntos[1:] + puntos[:1]):
        n = max(1, round(hypot(a[0] - b[0], a[1] - b[1]) / 100))
        eje.extend((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n))

    for s in (1, -1):
        yield [desplazar(p, eje[i - 1], eje[(i + 1) % len(eje)], s * CARRIL) for i, p in enumerate(eje)][::s]


def autopista():
    """Une los dos cruces con asfalto, banquinas, líneas y guardarraíles."""
    m = ModeloVial()
    eje = list(enlace())
    # Apoyar las banquinas del túnel sobre hormigón en vez de mostrar el pasto bajo techo.
    m.box((CENTRO[0] + (OESTE + ESTE) / 2, CENTRO[1], 1.25), (ESTE - OESTE, 1530, 0.8), "697677")
    m.box((CENTRO[0], CENTRO[1] + (RAMAL - ANCHO) / 2, 1.25), (1530, -RAMAL - ANCHO, 0.8), "697677")

    def tramo(i, d, z):
        """Alinea ambos bordes en una junta de calzada."""
        a, b = eje[max(0, i - 1)], eje[min(len(eje) - 1, i + 1)]

        if i in (1, len(eje) - 2):
            a, b = (0, 0), (0, -1 if i == 1 else 1)
        elif i in (25, 26):
            a, b = (0, 0), (-1, 0)

        x, y = desplazar(eje[i], a, b, d)

        if i in (0, len(eje) - 1):
            # La demarcación y la banquina terminan antes de invadir el carril transversal.
            y = road_y(x) - (328 if z == 4 else 470)

        return x, y, z

    for i in range(len(eje) - 1):

        for d, e, z, color in (
            (-610, 610, 3.4, BORDE),
            (-455, 455, 4, ASFALTO),
            (-442, -430, 5, MARFIL),
            (430, 442, 5, MARFIL),
        ):
            m.face([tramo(i, d, z), tramo(i + 1, d, z), tramo(i + 1, e, z), tramo(i, e, z)], color)

        a, b = eje[i : i + 2]
        length = hypot(a[0] - b[0], a[1] - b[1])

        if length > 600:

            for j in range(760 if i == 0 else 210, int(length) - (820 if i == len(eje) - 2 else 220), 530):
                m.beam(
                    (*[u + (v - u) * j / length for u, v in zip(a, b)], 5),
                    (*[u + (v - u) * (j + 205) / length for u, v in zip(a, b)], 5),
                    12,
                    1,
                    ORO,
                )

        elif i % 6 < 3:
            m.beam((*a, 5), (*b, 5), 12, 1, ORO)

        if 1 <= i <= 49:

            for s in (-1, 1):
                m.beam(tramo(i, s * 532, 68), tramo(i + 1, s * 532, 68), 13, 26, GRIS)

                if i % 3 == 1 or i == 25:
                    m.box(tramo(i, s * 532, 40), (13, 13, 80), OSCURO)
                    m.box(tramo(i, s * 532, 83), (15, 15, 9), ORO)

    return m


def galeria():
    """Agrupa estructura, señales, iluminación decorativa y laderas en una malla estática."""
    m = ModeloVial()
    b = m.box
    medio, largo = (OESTE + ESTE) / 2, ESTE - OESTE
    b((medio, 0, 595), (largo, 1650, 90), "727e81")
    b((0, (RAMAL - 825) / 2, 595), (1650, -RAMAL - 825, 90), "727e81")

    def frente(p, w, h, d, color):
        """Orienta los tramos rectos de pared y sus bandas hacia el interior."""
        x, y, z, vertical = p
        b((x, y, z), (d, w, h) if vertical else (w, d, h), color)

    for a, c, s, vertical in (
        (OESTE, ESTE, 1, False),
        (OESTE, -765, -1, False),
        (765, ESTE, -1, False),
        (RAMAL, -765, -1, True),
        (RAMAL, -765, 1, True),
    ):

        def panel(t, u, z, h, d, offset, color):
            """Apoya una pieza en la cara de la pared según el eje del ramal."""
            q = s * (ANCHO + offset)
            frente((q, t, z, True) if vertical else (t, q, z, False), u, h, d, color)

        for z, h, d, o, color in (
            (275, 550, 60, 30, "a8b2ac"),
            (63, 126, 8, -4, "384f59"),
            (155, 22, 6, -3, ORO),
            (196, 32, 7, -4, VERDE),
            (480, 11, 10, -5, OSCURO),
            (31, 62, 54, -27, "778688"),
        ):
            panel((a + c) / 2, c - a, z, h, d, o, color)

        for t in range(a + 140, c, 425):
            panel(t, 12, 275, 550, 18, -9, "64737b")
            panel(t, 29, 96, 51, 22, -11, MARFIL)
            panel(t, 56, 431, 36, 23, -12, ORO)

    # Las vigas y luminarias se repiten dentro de la misma malla.

    for x in range(-3500, 1950, 575):
        b((x, 0, 536), (51, 1525, 27), "525c69")

        for y in (-420, 420):
            b((x, y, 514), (160, 65, 18), OSCURO)
            b((x, y, 500), (144, 46, 11), "fffbd4")

    for y in (-1160, -1840):
        b((0, y, 534), (1525, 56, 30), OSCURO)

        for x in (-420, 420):
            b((x, y, 509), (51, 159, 25), MARFIL)

    # Cada boca tiene pórtico, jambas a franjas y un panel para el texto nativo.

    for x, y, ang in ((OESTE, 0, pi), (ESTE, 0, 0), (0, RAMAL, -pi / 2)):

        def pieza(u, v, z, largo, w, h, c):
            """Ubica un detalle en el sistema local de la boca, positivo hacia afuera."""
            b((x + u * cos(ang) - v * sin(ang), y + u * sin(ang) + v * cos(ang), z), (largo, w, h), c, ang)

        pieza(0, 0, 649, 160, 2010, 198, GRIS)
        pieza(0, 0, 750, 188, 2050, 36, OSCURO)
        pieza(82, 0, 645, 12, 1840, 142, OSCURO)
        pieza(92, 0, 582, 12, 1842, 10, ORO)

        for s in (-1, 1):
            pieza(0, s * 871, 277, 148, 212, 554, GRIS)
            pieza(76, s * 868, 269, 12, 145, 492, OSCURO)

            for z in range(60, 510, 87):
                m.beam(
                    (
                        x + 86 * cos(ang) - (s * 868 - 70) * sin(ang),
                        y + 86 * sin(ang) + (s * 868 - 70) * cos(ang),
                        z + 29 * s,
                    ),
                    (
                        x + 86 * cos(ang) - (s * 868 + 70) * sin(ang),
                        y + 86 * sin(ang) + (s * 868 + 70) * cos(ang),
                        z - 29 * s,
                    ),
                    6,
                    41,
                    ORO,
                )

            pieza(88, s * 815, 648, 20, 99, 52, "92eaad")

    # Tableros colgantes enfrentados al camino y a la salida lateral.

    for x, y, w, angle in ((-1150, 0, 1350, 0), (0, -1780, 1150, pi / 2)):
        b((x, y, 467), (21, w, 116), VERDE, angle)

        for z in (413, 521):
            b((x, y, z), (26, w, 8), MARFIL, angle)

        for s in (-1, 1):
            b((x - s * w * 0.4 * sin(angle), y + s * w * 0.4 * cos(angle), 538), (14, 14, 40), OSCURO)

    # Rombo amarillo de bifurcación en la banquina derecha.
    x, y = -4940, 157
    b((x, y, 125), (13, 13, 250), OSCURO)

    for i, c in enumerate((ORO, OSCURO, ORO)):
        r = 103 - i * 9

        for s in (-1, 1):
            m.face([(x - 3 * i, y + v, 261 + z) for v, z in ((0, -r), (r, 0), (0, r), (-r, 0))][::s], c)

    b((x - 11, y, 258), (6, 17, 96), OSCURO)
    b((x - 11, y, 294), (6, 90, 17), OSCURO)
    rng = Random(52)
    # Apoyar la sierra sobre la losa y dejar abiertas las tres bocas.

    for i in range(14):
        x = rng.uniform(OESTE + 730, ESTE - 730)
        y = rng.uniform(-460, 460)
        altura = rng.uniform(495, 1130)
        m.oval(
            (x, y, 640),
            [(-27, 740, 695), (altura * 0.65, 521, 450), (altura, 206, 173)],
            rng.choice(("717b78", "8f8974", "586c68")),
            7,
        )
        m.oval(
            (x, y, 640),
            [(altura * 0.82, 389, 330), (altura + 29, 198, 166)],
            rng.choice(("63904e", "789742")),
            7,
        )

    for x in range(-3150, 1500, 690):

        for s in (-1, 1):

            if s < 0 and abs(x) < 1540:
                continue

            m.oval((x, s * 1365, 0), [(-24, 688, 590), (535, 527, 506), (880, 241, 229)], "777e70", 7)
            m.oval((x, s * 1365, 0), [(752, 368, 354), (948, 173, 154)], "80a342", 7)

    return m


def defensas():
    """Aproxima las curvas de los guardarraíles con ocho cajas por lado."""

    for x, sentido in ((CENTRO[0] - 1480, 1), (ACCESO + 1480, -1)):

        for radio in (1480 - 532, 1480 + 532):

            for i in range(8):

                for paso in (i, i + 1):
                    a = paso * pi / 16
                    yield x + sentido * radio * cos(a), FONDO + 1480 - radio * sin(a), 42

    for lado in (-1, 1):

        for x in (ACCESO + 1480, CENTRO[0] - 1480):
            yield x, FONDO + lado * 532, 42


def ocupado(x, y, margen):
    """Reserva solo las laderas y el corredor adicional para la circulación."""

    if CENTRO[0] + OESTE - margen < x < CENTRO[0] + ESTE + margen and abs(y - CENTRO[1]) < 1950 + margen:
        return True

    puntos = list(enlace())

    for a, b in zip(puntos, puntos[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)))

        if hypot(x - a[0] - dx * t, y - a[1] - dy * t) < 680 + margen:
            return True

    return False
