"""Crea el material de previsualización de curvatura en el editor de Unreal."""

import unreal as u

CARPETA = "/Game/Ruta/Geometria"
NOMBRE = "M_VistaCurva"
# Transformación inversa de pantalla. Cada borde se conserva y el centro queda fijo.
# Mantener sincronizada con FRutaLens::Sample en RutaGeometryCamera.cpp.
MUESTREO = """
float2 p = Pantalla.xy * 2.0 - 1.0;
float2 q = p - Curvatura * (1.0 - p*p) * float2(p.x, 0.9*p.x*p.x + 0.38*p.y);
return 0.5 + 0.5*q;
"""


def preparar():
    """Conecta la deformación a la escena después del mapeo de tonos, antes de dibujar el HUD."""
    ruta = CARPETA + "/" + NOMBRE
    assets = u.EditorAssetLibrary

    if assets.does_asset_exist(ruta):
        u.log("RUTA_LENTE Se conserva el material existente")
        return

    material = u.AssetToolsHelpers.get_asset_tools().create_asset(
        NOMBRE, CARPETA, u.Material, u.MaterialFactoryNew()
    )
    material.set_editor_property("material_domain", u.MaterialDomain.MD_POST_PROCESS)
    material.set_editor_property("blendable_location", u.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)
    edit = u.MaterialEditingLibrary
    pantalla = edit.create_material_expression(material, u.MaterialExpressionScreenPosition, -940, -140)
    fuerza = edit.create_material_expression(material, u.MaterialExpressionScalarParameter, -940, 80)
    fuerza.set_editor_property("parameter_name", "Curvatura")
    lente = edit.create_material_expression(material, u.MaterialExpressionCustom, -610, 0)
    entradas = []

    for nombre in ("Pantalla", "Curvatura"):
        entrada = u.CustomInput()
        entrada.set_editor_property("input_name", nombre)
        entradas.append(entrada)

    lente.set_editor_property("inputs", entradas)
    lente.set_editor_property("description", "Vista de curvatura")
    lente.set_editor_property("output_type", u.CustomMaterialOutputType.CMOT_FLOAT2)
    lente.set_editor_property("code", MUESTREO)
    escena = edit.create_material_expression(material, u.MaterialExpressionSceneTexture, -320, 0)
    escena.set_editor_property("scene_texture_id", u.SceneTextureId.PPI_POST_PROCESS_INPUT0)
    escena.set_editor_property("filtered", True)

    if not (
        edit.connect_material_expressions(pantalla, "", lente, "Pantalla")
        and edit.connect_material_expressions(fuerza, "", lente, "Curvatura")
        and edit.connect_material_expressions(lente, "", escena, "")
        and edit.connect_material_property(escena, "", u.MaterialProperty.MP_EMISSIVE_COLOR)
    ):
        raise RuntimeError("No se pudo conectar la vista de curvatura")

    edit.recompile_material(material)

    if not assets.save_loaded_asset(material, False):
        raise RuntimeError(ruta)

    u.log("RUTA_LENTE Material preparado")


preparar()
