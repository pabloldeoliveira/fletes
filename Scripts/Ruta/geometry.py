"""Primitivas de sombreado plano en centímetros y exportación de modelos GLB."""

import json
import math
import struct
from pathlib import Path


# Tolerancias para normales casi nulas y caras de área despreciable en el GLB.
MIN_VECTOR_LENGTH = 1.0e-8
MIN_FACE_CROSS_LENGTH = 1.0e-9
VERTICAL_AXIS_COSINE = 0.999
GLB_HEADER_BYTES = 28  # Cabecera del archivo y las dos cabeceras de bloque.


def diff(a, b):
    """Calcula el vector de desplazamiento desde b hasta a."""
    return tuple(x - y for x, y in zip(a, b))


def add(a, b):
    """Suma dos vectores componente a componente."""
    return tuple(x + y for x, y in zip(a, b))


def scale(a, k):
    """Multiplica cada componente del vector por el factor k."""
    return tuple(x * k for x in a)


def cross(a, b):
    """Devuelve el producto vectorial de a y b en tres dimensiones."""
    x, y, z = a
    u, v, w = b
    return y * w - z * v, z * u - x * w, x * v - y * u


def unit(a):
    """Normaliza un vector limitando el divisor para evitar una división por cero."""
    return scale(a, 1 / max(MIN_VECTOR_LENGTH, math.hypot(*a)))


def linear(color):
    """Aproxima el color RGB lineal a partir de seis dígitos hexadecimales."""
    return tuple((int(color[i : i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def gltf(p):
    """Convierte centímetros de Unreal a metros e intercambia los ejes Y y Z para glTF."""
    x, y, z = p
    return x / 100, z / 100, y / 100


class Model:
    """Acumula triángulos con color por vértice y un esqueleto opcional."""

    def __init__(self):
        """Prepara una malla vacía sin huesos activos."""
        self.triangles = []
        self.joints = {}
        self.active = 0

    def joint(self, name, p, parent=None):
        """Registra el pivote mundial del hueso y le asigna las caras siguientes."""
        self.active = len(self.joints)
        self.joints[name] = (p, parent)

    def face(self, points, color):
        """Triangula una cara convexa en abanico y descarta triángulos degenerados."""
        # El intercambio de ejes invierte la orientación de las caras.
        points = [gltf(p) for p in reversed(points)]

        for k in range(2, len(points)):
            a, b, c = points[0], points[k - 1], points[k]
            n = cross(diff(b, a), diff(c, a))

            if math.hypot(*n) > MIN_FACE_CROSS_LENGTH:
                self.triangles.append(((a, b, c), unit(n), linear(color), self.active))

    def loft(self, rings, color):
        """Une anillos de igual cantidad de vértices y cierra sus extremos."""
        self.face(rings[0][::-1], color)
        self.face(rings[-1], color)

        for base, top in zip(rings, rings[1:]):

            for i in range(len(base)):
                self.face((base[i - 1], base[i], top[i], top[i - 1]), color)

    def box(self, p, size, color, yaw=0, bevel=0):
        """Crea una caja centrada en p con giro en radianes y bisel en centímetros."""
        x, y, z = (d / 2 for d in size)
        b = min(bevel, x * 0.95, y * 0.95)
        corners = [(-x, -y), (x, -y), (x, y), (-x, y)]

        if b:
            corners = [
                (-x + b, -y),
                (x - b, -y),
                (x, -y + b),
                (x, y - b),
                (x - b, y),
                (-x + b, y),
                (-x, y - b),
                (-x, -y + b),
            ]

        c, s = math.cos(yaw), math.sin(yaw)
        self.loft([[add(p, (u * c - v * s, u * s + v * c, w)) for u, v in corners] for w in (-z, z)], color)

    def beam(self, p, end, width, depth, color):
        """Construye una viga de sección rectangular entre p y end."""
        fwd = unit(diff(end, p))
        side = unit(cross((0, 0, 1), fwd)) if abs(fwd[2]) < VERTICAL_AXIS_COSINE else (1, 0, 0)
        up = cross(fwd, side)
        self.loft(
            [
                [
                    add(add(q, scale(side, w * width)), scale(up, h * depth))
                    for w, h in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))
                ]
                for q in (p, end)
            ],
            color,
        )

    def oval(self, p, sizes, color, count=9, axis=2, phase=0):
        """Conecta anillos definidos por altura y dos radios según el eje elegido."""

        def vertex(z, x, y, a):
            """Orienta un punto del anillo en torno al eje X, Y o Z."""
            v = (x * math.cos(a), y * math.sin(a), z)
            return add(p, ((v[2], v[0], v[1]), (v[1], v[2], v[0]), v)[axis])

        self.loft(
            [[vertex(z, x, y, phase + i * math.tau / count) for i in range(count)] for z, x, y in sizes],
            color,
        )

    def tube(self, p, radius, length, color, count=12, axis=2):
        """Genera un cilindro centrado en p con la cantidad de lados indicada."""
        self.oval(p, [(z, radius, radius) for z in (-length / 2, length / 2)], color, count, axis)

    def texcoords(self):
        """Asigna un triángulo UV de referencia a cada cara sin textura propia."""
        return [(0, 0), (1, 0), (0, 1)] * len(self.triangles)

    def export(self, directory, name):
        """Escribe la geometría y, cuando corresponde, los huesos en un único GLB."""
        out = Path(directory)
        out.mkdir(parents=True, exist_ok=True)
        data = bytearray()
        views, access = [], []

        def store(items, shape, fmt="f"):
            """Agrega un bloque binario alineado a cuatro bytes y devuelve su índice de acceso."""
            start = len(data)

            for item in items:
                data.extend(struct.pack("<" + fmt * len(item), *item))

            views.append(dict(buffer=0, byteOffset=start, byteLength=len(data) - start))
            data.extend(bytes(-len(data) % 4))
            access.append(
                dict(
                    bufferView=len(views) - 1,
                    componentType={"f": 5126, "H": 5123, "I": 5125}[fmt],
                    count=len(items),
                    type=shape,
                )
            )
            return len(views) - 1

        points = [p for tri, *_ in self.triangles for p in tri]
        attributes = {"POSITION": store(points, "VEC3")}
        access[0].update(min=list(map(min, zip(*points))), max=list(map(max, zip(*points))))

        for index, key in enumerate(("NORMAL", "COLOR_0"), 1):
            attributes[key] = store([t[index] for t in self.triangles for _ in range(3)], "VEC3")

        attributes["TEXCOORD_0"] = store(self.texcoords(), "VEC2")
        prim = dict(attributes=attributes, indices=store([(i,) for i in range(len(points))], "SCALAR", "I"))
        nodes = [dict(mesh=0, name=name)]
        doc = dict(
            asset=dict(version="2.0", generator="Fletes"),
            scene=0,
            scenes=[dict(nodes=[0])],
            nodes=nodes,
            meshes=[dict(name=name, primitives=[prim])],
            accessors=access,
            bufferViews=views,
        )

        if self.joints:
            attributes["JOINTS_0"] = store(
                [(t[3], 0, 0, 0) for t in self.triangles for _ in range(3)], "VEC4", "H"
            )
            attributes["WEIGHTS_0"] = store([(1, 0, 0, 0)] * len(points), "VEC4")
            # Matrices inversas de la postura base. Los pivotes originales están en espacio mundial.
            bind = []

            for bone, (p, parent) in self.joints.items():
                x, y, z = gltf(p)
                bind.append((1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -x, -y, -z, 1))

                if parent:
                    nodes[1 + list(self.joints).index(parent)].setdefault("children", []).append(len(nodes))
                    p = diff(p, self.joints[parent][0])

                nodes.append(dict(name=bone, translation=gltf(p)))

            nodes[0]["skin"] = 0
            doc["scenes"][0]["nodes"].append(1)
            doc["skins"] = [
                dict(skeleton=1, joints=list(range(1, len(nodes))), inverseBindMatrices=store(bind, "MAT4"))
            ]

        doc["buffers"] = [dict(byteLength=len(data))]
        desc = json.dumps(doc, separators=(",", ":")).encode()
        desc += b" " * (-len(desc) % 4)

        with (out / (name + ".glb")).open("wb") as stream:
            stream.write(
                struct.pack(
                    "<4sIII4s", b"glTF", 2, GLB_HEADER_BYTES + len(desc) + len(data), len(desc), b"JSON"
                )
            )
            stream.write(desc)
            stream.write(struct.pack("<I4s", len(data), b"BIN\0"))
            stream.write(data)


class ModeloVial(Model):
    """Divide las caras largas al generar el GLB para que la ruta y las paredes sigan la curvatura."""

    def face(self, points, color):
        """Muestrea los cuadriláteros en el plano del mapa. Conserva los bordes de cada paño."""

        if len(points) != 4:
            return super().face(points, color)

        # Tramos de 2 m para evitar que la pared tape los carteles y que el asfalto oculte las líneas.
        paso_cm = 200
        a, b, c, d = points

        def tramos(p, q):
            """Cuenta los segmentos horizontales incluso en las caras verticales."""
            return max(1, math.ceil(math.hypot(q[0] - p[0], q[1] - p[1]) / paso_cm))

        ancho = max(tramos(a, b), tramos(d, c))
        fondo = max(tramos(a, d), tramos(b, c))

        if ancho == fondo == 1:
            return super().face(points, color)

        def fila(j):
            """Interpola los puntos de una fila para compartir los bordes entre paños."""
            v = j / fondo
            inicio = [x * (1 - v) + y * v for x, y in zip(a, d)]
            fin = [x * (1 - v) + y * v for x, y in zip(b, c)]
            return [tuple(x + (y - x) * i / ancho for x, y in zip(inicio, fin)) for i in range(ancho + 1)]

        anterior = fila(0)

        for j in range(1, fondo + 1):
            actual = fila(j)

            for i in range(ancho):
                super().face((anterior[i], anterior[i + 1], actual[i + 1], actual[i]), color)

            anterior = actual
