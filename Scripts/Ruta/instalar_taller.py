"""Coloca el actor del taller en el playón de El Pinar una sola vez, conservando las ediciones del mapa."""

import unreal as u

NIVEL = "/Game/Ruta/PasoDelPino"
# Centro del patio a 9 m del eje de la ruta. El fondo queda dentro de la zona sin vegetación.
POSICION = u.Vector(0, 900, 0)


def instalar():
    """Instala el taller en el nivel existente sin mover ni regenerar otros actores."""
    niveles = u.get_editor_subsystem(u.LevelEditorSubsystem)
    actores = u.get_editor_subsystem(u.EditorActorSubsystem)

    if not niveles.load_level(NIVEL):
        raise RuntimeError("No se pudo abrir Paso del Pino")

    iniciales = actores.get_all_level_actors()

    if any(isinstance(actor, u.RutaWorkshop) for actor in iniciales):
        u.log("RUTA_TALLER El taller existente se conserva")
        return

    taller = actores.spawn_actor_from_class(u.RutaWorkshop, POSICION)
    taller.set_actor_label("Taller de Peter")

    if len(actores.get_all_level_actors()) != len(iniciales) + 1 or not niveles.save_current_level():
        raise RuntimeError("No se pudo guardar el taller")

    u.log(f"RUTA_TALLER Taller instalado, se conservaron los {len(iniciales)} actores iniciales")


instalar()
