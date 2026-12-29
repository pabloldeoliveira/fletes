"""Instala el túnel y el tráfico sobre el nivel existente sin rehacer Paso del Pino."""

from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tunel

LEVEL = "/Game/Ruta/PasoDelPino"
ACTORES = u.get_editor_subsystem(u.EditorActorSubsystem)
NIVELES = u.get_editor_subsystem(u.LevelEditorSubsystem)


def liberar(actor):
    """Quita únicamente instancias de vegetación y cercos dentro de la nueva vía."""
    margenes = {"Pino": 310, "PinoClaro": 310, "Alamo": 360, "Mata": 130, "Cercos": 255, "Postes": 131}
    etiqueta = actor.get_actor_label()

    if etiqueta not in margenes or not isinstance(actor, u.RutaScenery):
        return 0

    inst = actor.get_editor_property("instances")
    cambios = 0

    for i in reversed(range(inst.get_instance_count())):
        p = inst.get_instance_transform(i, True).translation

        if tunel.ocupado(p.x, p.y, margenes[etiqueta]):

            if not cambios:
                inst.modify()

            if not inst.remove_instance(i):
                raise RuntimeError(etiqueta)

            cambios += 1

    return cambios


def instalar():
    """Conserva actores ya instalados y verifica el inventario antes de guardar."""

    if not NIVELES.load_level(LEVEL):
        raise RuntimeError(LEVEL)

    originales = ACTORES.get_all_level_actors()
    nuevos = 0

    if not any(isinstance(a, u.RutaTunnel) for a in originales):
        paso = ACTORES.spawn_actor_from_class(u.RutaTunnel, u.Vector(*tunel.CENTRO, 0))
        paso.set_actor_label("Túnel del Flete")
        nuevos += 1

    if not any(isinstance(a, u.RutaTraffic) for a in originales):
        autos = [
            u.EditorAssetLibrary.load_asset(f"/Game/Ruta/Vial/{n}/StaticMeshes/{n}") for n in tunel.AUTOS
        ]

        if not all(autos):
            raise RuntimeError("Faltan autos")

        trafico = ACTORES.spawn_actor_from_class(u.RutaTraffic, u.Vector(0, 0, 0))
        trafico.set_actor_label("Autopista y tráfico")
        trafico.set_editor_property("fleet", autos)

        for nombre, carril in zip(("outbound", "inbound"), tunel.carriles()):
            trafico.set_editor_property(nombre, [u.Vector(x, y, 4) for x, y in carril])

        trafico.set_editor_property("rails", [u.Vector(*p) for p in tunel.defensas()])
        nuevos += 1

    if not nuevos:
        u.log("RUTA_VIAL Se conservan el túnel y los carriles existentes")
        return

    cambios = sum(liberar(a) for a in originales)

    if len(ACTORES.get_all_level_actors()) != len(originales) + nuevos or not NIVELES.save_current_level():
        raise RuntimeError("No se pudo guardar el mapa")

    u.log(f"RUTA_VIAL Instalado. Actores previos {len(originales)}, instancias retiradas {cambios}")


instalar()
