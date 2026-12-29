"""Importa los recursos del taller sin alterar las mallas de la camioneta ni sus colisiones."""

from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pickup
import taller
from geometry import linear

ROOT = "/Game/Ruta/Taller"
OUT = Path(u.Paths.project_dir()).resolve() / "Saved/Ruta/Taller"
ASSETS = u.EditorAssetLibrary
TOOLS = u.AssetToolsHelpers.get_asset_tools()


def importar(nombre, forma, carpeta):
    """Importa una sola malla por modelo. Una segunda ejecución conserva los recursos editados."""
    forma.export(OUT, nombre)
    tipo = "SkeletalMeshes" if forma.joints else "StaticMeshes"
    ruta = f"{carpeta}/{nombre}/{tipo}/{nombre}"

    if not ASSETS.does_asset_exist(ruta):
        tarea = u.AssetImportTask()
        tarea.filename = str(OUT / (nombre + ".glb"))
        tarea.destination_path = carpeta
        tarea.automated = True
        tarea.save = True
        TOOLS.import_asset_tasks([tarea])

    recurso = ASSETS.load_asset(ruta)

    if not recurso:
        raise RuntimeError(ruta)

    u.log(f"RUTA_TALLER {nombre} {len(forma.triangles)} triángulos")
    return recurso


def esmalte():
    """Identifica los tres tonos de chapa por color de vértice. Conserva luces, vidrios y madera."""
    ruta = ROOT + "/M_Esmalte"

    if ASSETS.does_asset_exist(ruta):
        return

    mat = TOOLS.create_asset("M_Esmalte", ROOT, u.Material, u.MaterialFactoryNew())
    edit = u.MaterialEditingLibrary
    color = edit.create_material_expression(
        mat, u.MaterialExpressionVertexColor, -850, -120
    )
    pintura = edit.create_material_expression(
        mat, u.MaterialExpressionVectorParameter, -850, 160
    )
    pintura.set_editor_property("parameter_name", "Esmalte")
    pintura.set_editor_property(
        "default_value", u.LinearColor(*linear(pickup.red), 1.0)
    )
    nodo = edit.create_material_expression(mat, u.MaterialExpressionCustom, -395, 0)
    entradas = []

    for nombre in ("Original", "Tono"):
        entrada = u.CustomInput()
        entrada.set_editor_property("input_name", nombre)
        entradas.append(entrada)

    nodo.set_editor_property("inputs", entradas)
    nodo.set_editor_property("description", "Esmalte sobre la chapa original")
    # Tolerancia de dos pasos de cuantización de los canales lineales de ocho bits.
    codigo = "float3 acabado = Original.rgb;\n"

    for base, factor in ((pickup.red, 1.0), (pickup.cherry, 0.45), ("ed5130", 1.22)):
        r, g, b = linear(base)
        codigo += f"if (all(abs(Original.rgb - float3({r:.6f},{g:.6f},{b:.6f})) < 0.008)) acabado = saturate(Tono.rgb * {factor:.2f});\n"

    nodo.set_editor_property("code", codigo + "return acabado;")

    if not (
        edit.connect_material_expressions(color, "", nodo, "Original")
        and edit.connect_material_expressions(pintura, "", nodo, "Tono")
        and edit.connect_material_property(nodo, "", u.MaterialProperty.MP_BASE_COLOR)
    ):
        raise RuntimeError("No se pudo conectar el material de la chata")

    edit.set_base_material_usage(mat, u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    edit.recompile_material(mat)
    ASSETS.save_loaded_asset(mat, False)
    u.log("RUTA_TALLER Esmalte listo")


def preparar():
    """Prepara el galpón y el mecánico. El actor nativo define las cajas de colisión."""
    mat = ASSETS.load_asset("/Game/Ruta/M_Pintura")
    galpon = importar("TallerPeter", taller.galpon(), ROOT)
    galpon.set_material(0, mat)
    ASSETS.save_loaded_asset(galpon, False)
    peter = importar("Peter", taller.peter(), "/Game/Ruta/Cuadrilla")
    base = ASSETS.load_asset("/Game/Ruta/Modelos/Fletero/SkeletalMeshes/Fletero")

    if not u.RutaTools.prepare_crew(peter, base):
        raise RuntimeError("Esqueleto de Peter incompatible")

    slots = list(peter.get_editor_property("materials"))
    slots[0].set_editor_property("material_interface", mat)
    peter.set_editor_property("materials", slots)
    ASSETS.save_loaded_asset(peter, False)
    esmalte()
    u.log("RUTA_TALLER Recursos preparados")


preparar()
