"""Autoría de la cuadrilla para Unreal. Ejecutar después de importar el Fletero de Paso del Pino."""

from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cuadrilla
import crew

ROOT = "/Game/Ruta/Cuadrilla"
OUT = Path(u.Paths.project_dir()).resolve() / "Saved/Ruta/Cuadrilla"
ASSETS = u.EditorAssetLibrary
TOOLS = u.AssetToolsHelpers.get_asset_tools()


def importar(nombre, ruta, archivo):
    """Importa un recurso nuevo y respeta las ediciones de los ya guardados."""
    ruta = ROOT + "/" + ruta

    if not ASSETS.does_asset_exist(ruta):
        tarea = u.AssetImportTask()
        tarea.filename = str(archivo)
        tarea.destination_path = ROOT
        tarea.automated = True
        tarea.save = True
        TOOLS.import_asset_tasks([tarea])

    recurso = ASSETS.load_asset(ruta)

    if not recurso:
        raise RuntimeError(f"No se importó {nombre} en {ruta}")

    return recurso


def material(base):
    """Crea el único material de la cuadrilla con la textura intercambiable Vestuario."""
    ruta = ROOT + "/M_Cuadrilla"

    if ASSETS.does_asset_exist(ruta):
        return ASSETS.load_asset(ruta)

    mat = TOOLS.create_asset("M_Cuadrilla", ROOT, u.Material, u.MaterialFactoryNew())
    edit = u.MaterialEditingLibrary
    nodo = edit.create_material_expression(
        mat, u.MaterialExpressionTextureSampleParameter2D, -415, 0
    )
    nodo.set_editor_property("parameter_name", "Vestuario")
    nodo.set_editor_property("texture", base)
    edit.connect_material_property(nodo, "RGB", u.MaterialProperty.MP_BASE_COLOR)
    edit.set_material_usage(mat, u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    edit.recompile_material(mat)
    ASSETS.save_loaded_asset(mat, False)
    return mat


def preparar():
    """Exporta tres cuerpos compatibles y sus texturas sin abrir ni modificar el mapa."""
    OUT.mkdir(parents=True, exist_ok=True)
    original = ASSETS.load_asset("/Game/Ruta/Modelos/Fletero/SkeletalMeshes/Fletero")
    esqueleto = original.get_editor_property("skeleton")
    pivotes = crew.mover().joints
    mat = None

    for persona in cuadrilla.PERSONAS:

        for indice in range(len(cuadrilla.PALETAS[persona])):
            nombre = f"T_{persona}_{indice}"
            archivo = OUT / (nombre + ".tga")
            cuadrilla.textura(persona, indice, archivo)
            textura = importar(nombre, nombre, archivo)

            if mat is None:
                mat = material(textura)

        modelo = cuadrilla.fletero(persona)

        if modelo.joints != pivotes:
            raise RuntimeError(f"Pivotes incompatibles en {persona}")

        modelo.export(OUT, persona)
        cuerpo = importar(
            persona, f"{persona}/SkeletalMeshes/{persona}", OUT / (persona + ".glb")
        )

        if not u.RutaTools.prepare_crew(cuerpo, original):
            raise RuntimeError(f"Esqueleto incompatible en {persona}")

        slots = list(cuerpo.get_editor_property("materials"))
        slots[0].set_editor_property("material_interface", mat)
        cuerpo.set_editor_property("materials", slots)

        if cuerpo.get_editor_property("skeleton") != esqueleto or len(slots) != 1:
            raise RuntimeError(f"Revisá el esqueleto y el material de {persona}")

        ASSETS.save_loaded_asset(cuerpo, False)
        u.log(
            f"RUTA_PERSONA {persona} {len(modelo.triangles)} triángulos, {esqueleto.get_name()}"
        )


preparar()
