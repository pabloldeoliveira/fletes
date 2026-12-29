"""Importa los recursos viales sin reemplazar las mallas editadas de Paso del Pino."""

from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tunel

ROOT = "/Game/Ruta/Vial"
OUT = Path(u.Paths.project_dir()).resolve() / "Saved/Ruta/Vial"
ASSETS = u.EditorAssetLibrary
MESHES = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)


def conservar_detalles(malla):
    """Evita que la malla simplificada de Nanite borre la señalización fina en DirectX 11."""
    ajustes = malla.get_editor_property("nanite_settings")

    if ajustes.get_editor_property("enabled"):
        ajustes.set_editor_property("enabled", False)
        MESHES.set_nanite_settings(malla, ajustes, True)

        if not ASSETS.save_loaded_asset(malla, False):
            raise RuntimeError(malla.get_path_name())


def importar(nombre, modelo, auto=False):
    """Genera un GLB y prepara el material de vértices y la caja de colisión de cada auto."""
    modelo.export(OUT, nombre)
    ruta = f"{ROOT}/{nombre}/StaticMeshes/{nombre}"

    if ASSETS.does_asset_exist(ruta):
        conservar_detalles(ASSETS.load_asset(ruta))
        return

    tarea = u.AssetImportTask()
    tarea.filename = str(OUT / (nombre + ".glb"))
    tarea.destination_path = ROOT
    tarea.automated = True
    tarea.save = False
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([tarea])
    malla = ASSETS.load_asset(ruta)

    if not malla:
        raise RuntimeError(ruta)

    malla.set_material(0, ASSETS.load_asset("/Game/Ruta/M_Pintura"))
    MESHES.remove_collisions(malla)

    if auto:
        MESHES.add_simple_collisions(malla, u.ScriptingCollisionShapeType.BOX)

    conservar_detalles(malla)

    if not ASSETS.save_loaded_asset(malla, False):
        raise RuntimeError(f"No se pudo guardar {ruta}")

    u.log(f"RUTA_VIAL {nombre} {len(modelo.triangles)} triángulos")


conservar_detalles(ASSETS.load_asset("/Game/Ruta/Modelos/Asfalto/StaticMeshes/Asfalto"))
importar("Tunel", tunel.galeria())
importar("Autopista", tunel.autopista())

for nombre in tunel.AUTOS:
    importar(nombre, tunel.auto(nombre), True)

u.log("RUTA_VIAL Modelos listos")
