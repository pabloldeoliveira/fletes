"""Cuadrilla de Paso del Pino. Tres siluetas, un esqueleto y un patrón UV compartido."""

import math
import struct

from geometry import Model

# La mitad superior del atlas contiene 16 muestras en dos filas.
# La inferior reserva dos estampas de 128 × 128 para el pecho y la espalda.
(
    PIEL,
    NARIZ,
    PELO,
    BARBA,
    TELA,
    VIVO,
    DETALLE,
    CUELLO,
    JEAN,
    BOLSILLO,
    DOBLADILLO,
    BOTA,
    SUELA,
    TINTA,
    BLANCO,
    METAL,
) = range(16)
FRENTE, DORSO = 16, 17
LADO = 256
PERSONAS = ("Turro", "Melenudo", "Rulo")
# El orden de cada paleta coincide con las zonas UV anteriores.
PALETAS = {
    "Turro": (
        "c57b50 db8857 292035 402336 602399 ffe8af ba67ed 39215c 314779 233759 5472a1 f3ebe3 371950 211930 fff5df f5b336",
        "c57b50 db8857 292035 402336 eaf7ff 1975bc 6bd5fc 1b3259 182c45 273d56 52738a 2076bf 152746 211930 fff5df ffad29",
    ),
    "Melenudo": (
        "b96c45 d58050 422231 632e28 186247 ff8b39 259269 1f2434 343740 1f2732 505357 84442e 1b2131 211930 fff5df f8b751",
        "b96c45 d58050 422231 632e28 282236 ffd151 e54645 151926 3b5376 263956 7993ac a93138 211528 211930 fff5df f8b751",
    ),
    "Rulo": (
        "d08a60 e09967 8d3523 b44f24 325585 f6f1da 42c7ca 152e54 26405e 1d3249 537196 b86b38 1c2130 291a27 fff5df e9a045",
        "d08a60 e09967 8d3523 b44f24 c63e28 fff4dc ffad32 611e32 304959 223447 526d73 503241 1c2130 291a27 fff5df e9a045",
    ),
}


def estampado(persona, espalda, x, y):
    """Devuelve la zona de color de cada píxel de estampa en coordenadas de 128 × 128."""
    dx = abs(x - 64)

    if persona == "Turro":

        if espalda:
            # Dorsal 10 con borde de contraste.

            for borde, tono in ((0, VIVO), (4, CUELLO)):
                uno = 32 - borde <= x < 48 + borde or (
                    20 - borde <= x < 32 and y < 38 + borde
                )
                cero = 59 - borde <= x < 108 + borde and not (
                    74 + borde <= x < 93 - borde and 40 + borde <= y < 89 - borde
                )

                if 24 - borde <= y < 105 + borde and (uno or cero):
                    return tono

        elif 70 < x < 98 and 28 <= y < 58 - abs(x - 84) * 0.65:
            return METAL if x < 75 or x > 93 or y < 34 else VIVO

        if 66 < y < 88:
            return VIVO

        return DETALLE if x % 28 < 4 else TELA

    if persona == "Melenudo":
        # Medallón del recital, con un rayo sobre el disco.
        r = math.hypot(dx, y - 65)

        if (26 < y < 65 and 63 - (y - 26) * 0.72 < x < 86 - (y - 26) * 0.48) or (
            58 <= y < 104 and 60 - (y - 58) * 0.38 < x < 92 - (y - 58) * 1.05
        ):
            return VIVO

        if 40 < r < 44 or (r < 34 and y % 7 == 0):
            return DETALLE

        return TINTA if r < 40 else TELA

    # Franja en V de la musculosa y tres estrellas.

    if 48 < y + 0.53 * dx < 64:
        return VIVO

    if 66 < y + 0.53 * dx < 72:
        return DETALLE

    for centro in (44, 64, 84):

        if abs(x - centro) + abs(y - 27) < 6:
            return METAL

    return TELA


def textura(persona, variante, destino):
    """Escribe un atlas TGA sRGB de 24 bits con origen superior izquierdo."""
    colores = [bytes.fromhex(c)[::-1] for c in PALETAS[persona][variante].split()]
    assert len(colores) == 16

    with destino.open("wb") as archivo:
        archivo.write(struct.pack("<BBB5x4xHHBB", 0, 0, 2, LADO, LADO, 24, 32))

        for y in range(LADO):

            for x in range(LADO):
                zona = (
                    y // 64 * 8 + x // 32
                    if y < 128
                    else estampado(persona, x >= 128, x % 128, y - 128)
                )
                archivo.write(colores[zona])


class Uniforme(Model):
    """Guarda las zonas del atlas por triángulo, con un único material para el cuerpo."""

    def __init__(self):
        """Inicia la tabla de zonas en el mismo orden que las caras del GLB."""
        super().__init__()
        self.zonas = []

    def face(self, points, color):
        """Conserva la zona de las caras válidas, incluso al descartar triángulos degenerados."""
        previo = len(self.triangles)
        super().face(points, "ffffff")
        self.zonas.extend([color] * (len(self.triangles) - previo))

    def texcoords(self):
        """Proyecta las estampas sobre el torso y mantiene el resto en el centro de su muestra."""
        uv = []

        for (puntos, *_), zona in zip(self.triangles, self.zonas, strict=True):

            for i, (_, altura, lateral) in enumerate(puntos):

                if zona in (FRENTE, DORSO):
                    lado = 1 if zona == FRENTE else -1
                    u = (0.25 if lado == 1 else 0.75) + lado * lateral * 0.96
                    v = 0.5 + (1.435 - altura) * 1.035
                else:
                    u = ((zona % 8) + 0.5) / 8 + (0.012 if i == 1 else 0)
                    v = ((zona // 8) + 0.5) / 4 + (0.018 if i == 2 else 0)

                uv.append((u, v))

        return uv


def cabeza(m, persona):
    """Arma el rostro, el pelo y los accesorios sobre el pivote de la cabeza."""
    m.joint("Cabeza", (0, 0, 147), "Pecho")
    m.oval(
        (2, 0, 0),
        [(144, 9, 10), (150, 14, 14), (159, 16, 16), (170, 15, 16), (177, 12, 13)],
        PIEL,
        12,
    )
    m.oval((-6, 0, 0), [(150, 8, 13), (166, 13, 17), (176, 11, 15)], PELO, 12)

    for s in (-1, 1):
        m.tube((1, 16 * s, 158), 4, 5, PIEL, 8, 1)
        m.box((16.3, 6 * s, 160), (3, 6.7, 5.3), BLANCO, bevel=1)
        m.box((17.9, 5.6 * s, 160), (1.3, 3.6, 5.1), TINTA, bevel=0.4)
        m.box((18.6, 5.6 * s, 161.4), (0.4, 1.3, 1.1), BLANCO)
        m.beam((17.5, 2.6 * s, 164.3), (15.9, 10.5 * s, 165.3), 2.4, 2.4, PELO)

    m.box((18.3, 0, 155.5), (6.6, 5.6, 5.3), NARIZ, bevel=2)

    if persona == "Turro":
        m.oval(
            (-1, 0, 0),
            [(167, 19, 19), (178, 18, 18), (184, 11, 12), (185, 4, 5)],
            TELA,
            12,
        )
        m.tube((-1, 0, 185), 2.5, 2, VIVO, 8)
        m.box((15, 0, 168), (25, 35, 2.4), CUELLO, bevel=9)
        m.box((17.6, 0, 175), (1.4, 12, 8), VIVO)
        m.box((18.4, 0, 175), (0.6, 7, 4.2), DETALLE)
        m.box((-20, 0, 170), (1, 13, 3), DETALLE)
        m.box((16, 0, 150), (2, 10, 2.6), TINTA, bevel=0.8)
        m.box((17.2, 0, 150.6), (0.8, 8, 1.2), BLANCO)
        m.tube((1, 18, 156), 1.6, 2, METAL, 7, 1)
    elif persona == "Melenudo":
        m.oval(
            (-2, 0, 0),
            [(167, 21, 20), (176, 20, 19), (183, 10, 13), (184, 5, 6)],
            PELO,
            12,
        )

        for i in range(-2, 3):
            m.oval(
                (-17 + abs(i) * 2, i * 7, 0),
                [(127 + abs(i) * 3, 2, 3), (139, 7, 6), (161, 7, 7), (175, 6, 6)],
                BARBA if i % 2 else PELO,
                7,
            )

        for s in (-1, 1):
            m.oval((0, s * 16, 0), [(138, 3, 3), (156, 7, 5), (171, 10, 5)], PELO, 7)

        m.oval((8, 0, 0), [(139, 6, 7), (147, 11, 13), (154, 10.5, 13)], BARBA)
        m.box((19, 0, 150), (1.6, 9, 2), TINTA)
    else:

        for i in range(12):
            a = i * math.tau / 12
            m.oval(
                (-2 + 13 * math.cos(a), 14 * math.sin(a), 173 + i % 3),
                [(-7, 4, 5), (0, 8, 8), (7, 6, 6), (9, 2, 2)],
                PELO if i % 3 else BARBA,
                7,
            )

        m.oval((-2, 0, 0), [(172, 14, 14), (181, 14, 13), (186, 6, 6)], PELO, 9)

        for s in (-1, 1):
            m.beam((18.2, 0, 152.5), (16.6, 9 * s, 150.5), 4.1, 4, PELO)


def fletero(persona):
    """Mantiene los doce pivotes de Fletero y varía solo silueta, pelo y ropa."""
    m = Uniforme()
    fuerte = persona == "Rulo"
    m.joint("Base", (0, 0, 0))
    m.joint("Cadera", (0, 0, 87), "Base")
    m.oval((0, 0, 0), [(77, 12, 17), (85, 16, 21), (98, 14, 19)], JEAN, 10)
    m.oval((0, 0, 0), [(92, 16, 21), (98, 16, 21)], SUELA, 10)
    m.box((16, 0, 95), (2, 9, 5), METAL, bevel=0.9)
    m.joint("Pecho", (0, 0, 99), "Cadera")
    # Cada cara del tronco utiliza la misma proyección UV hasta los laterales.
    ancho = 25 if fuerte else 22
    m.oval(
        (0, 0, 0),
        [
            (97, 14, 19),
            (109, 17, 21),
            (131, 19 if fuerte else 17, ancho),
            (138, 14, ancho),
            (143, 10, 12),
        ],
        TELA,
        12,
    )

    for i, (puntos, normal, *_) in enumerate(m.triangles):

        if (
            m.zonas[i] == TELA
            and abs(normal[0]) > 0.48
            and min(p[1] for p in puntos) > 0.95
        ):
            m.zonas[i] = FRENTE if normal[0] > 0 else DORSO

    m.tube((0, 0, 145), 10, 13, PIEL)
    m.tube((0, 0, 142), 13, 5, CUELLO)
    cabeza(m, persona)

    for s, lado in [(-1, "I"), (1, "D")]:
        y = s * 11
        m.joint("Muslo_" + lado, (0, y, 85), "Cadera")
        m.oval((0, y, 0), [(48, 10, 9), (69, 12, 10), (85, 13, 10)], JEAN)
        m.box((-10, y, 77), (4, 14, 13), BOLSILLO, bevel=1.6)
        m.joint("Pierna_" + lado, (0, y, 49), "Muslo_" + lado)
        m.oval((0, y, 0), [(11, 9, 8), (40, 10, 9), (52, 10.5, 9.5)], JEAN)
        m.tube((0, y, 18), 10, 5, DOBLADILLO, 10)
        m.box((5, y, 7), (33, 19, 14), BOTA, bevel=6)
        m.box((5, y, 2), (35, 20, 4), SUELA, bevel=5)
        m.box((10, y, 14), (9, 15, 2), VIVO, bevel=0.8)
        y = s * (30 if fuerte else 27)
        m.joint("Brazo_" + lado, (0, 27 * s, 133), "Pecho")
        radio = 12 if fuerte else 10
        m.oval(
            (0, y, 0),
            [(107, 9, 8), (124, radio, radio), (135, radio, radio), (140, 6, 6)],
            PIEL if fuerte else TELA,
        )

        if not fuerte:
            m.tube((0, y, 110), 10, 5, VIVO)

        m.tube((0, y, 102), 8, 12, PIEL)
        m.joint("Codo_" + lado, (0, 27 * s, 99), "Brazo_" + lado)
        m.oval((0, y, 0), [(78, 6, 6), (92, 9, 8), (102, 8, 7)], PIEL)
        m.tube((0, y, 78), 8, 7, CUELLO if fuerte else METAL)
        m.box((1, y, 69), (16, 13, 16), PIEL, bevel=5)
        m.box((6, y - s * 6, 71), (8, 6, 9), NARIZ, bevel=2)

    return m
