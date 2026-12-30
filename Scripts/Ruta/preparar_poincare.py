"""Prepara las vistas de H³ y S³ en Unreal. Conserva el nombre de la herramienta de la primera versión."""

import unreal as u

ASSETS = u.EditorAssetLibrary
EDIT = u.MaterialEditingLibrary
CARPETA = "/Game/Ruta/Geometria"
COLECCION = "MPC_Proyeccion"
PARAMETRO = "Disco"
ANTERIOR = "Disco de Poincare de Ruta"
ROTULO = "Geometria tridimensional de Ruta"
CURVATURA = "Curvatura3D"
MARCO = "MarcoHiperbolico"
SALIDA = u.MaterialProperty.MP_WORLD_POSITION_OFFSET

# Disco.xyz guarda el ojo en cm. Marco almacena las coordenadas transversales del
# observador, su factor temporal y la inversa del radio. Ver FRutaProjection::Project.
CODIGO = """
[branch]
if (Disco.w == 0.0)
{
    return float3(0.0, 0.0, 0.0);
}

float3 d = Punto.xyz - Disco.xyz;
float3 vista = d;

[branch]
if (Marco.w > 0.0)
{
    // Hiperboloide en coordenadas de Fermi alrededor del eje de la ruta.
    float2 yz = d.yz * Marco.w + Marco.xy;
    float radio = sqrt(1.0 + dot(yz, yz));
    float p = exp(clamp(d.x * Marco.w, -30.0, 30.0));
    float t = radio * 0.5 * (p + rcp(p));
    float x = radio * 0.5 * (p - rcp(p));
    float producto = dot(Marco.xy, yz);
    float2 local = yz + Marco.xy * (producto / (1.0 + Marco.z) - t);
    float tiempo = Marco.z * t - producto;
    vista = float3(x, local) * (2.0 / (Marco.w * (1.0 + tiempo)));
}

float3 b = Curva.xyz;
float d2 = dot(vista, vista);
float denom = 1.0 + 2.0 * dot(b, vista) + dot(b,b) * d2;
return (vista + b * d2) / max(denom, 1.e-6) - d;
"""


def guardar(recurso):
    """Persiste un recurso sólo después de completar su configuración."""

    if not ASSETS.save_loaded_asset(recurso, False):
        raise RuntimeError(recurso.get_path_name())


def coleccion():
    """Agrega sólo los vectores que faltan y conserva las referencias de los demás materiales."""
    ruta = f"{CARPETA}/{COLECCION}"

    if ASSETS.does_asset_exist(ruta):
        recurso = ASSETS.load_asset(ruta)
    else:
        recurso = u.AssetToolsHelpers.get_asset_tools().create_asset(
            COLECCION, CARPETA, u.MaterialParameterCollection, u.MaterialParameterCollectionFactoryNew()
        )

    vectores = recurso.get_editor_property("vector_parameters")

    existentes = {str(v.get_editor_property("parameter_name")) for v in vectores}

    for nombre in (PARAMETRO, CURVATURA, MARCO):

        if nombre not in existentes:
            indice = len(vectores)
            vectores.resize(indice + 1)
            vector = vectores[indice]
            vector.set_editor_property("parameter_name", nombre)
            vectores[indice] = vector

    if len(vectores) != len(existentes):
        recurso.set_editor_property("vector_parameters", vectores)
        guardar(recurso)

    return recurso


def proyectar(ruta, parametros):
    """Conecta el desplazamiento sin tocar la pintura, las texturas ni otras salidas del artista."""
    material = ASSETS.load_asset(ruta)

    if not material:
        raise RuntimeError(ruta)

    nodo = EDIT.get_material_property_input_node(material, SALIDA)

    if nodo:

        if not isinstance(nodo, u.MaterialExpressionCustom) or nodo.get_editor_property("description") not in (ANTERIOR, ROTULO):
            raise RuntimeError(f"{ruta} ya tiene otro desplazamiento de vértices")

        if nodo.get_editor_property("code") == CODIGO:
            u.log(f"RUTA_VISTA Se conserva {ruta}")
            return

    else:
        nodo = EDIT.create_material_expression(material, u.MaterialExpressionCustom, -530, 680)
        nodo.set_editor_property("output_type", u.CustomMaterialOutputType.CMOT_FLOAT3)
        nodo.set_editor_property("inputs", [])

    entradas = list(nodo.get_editor_property("inputs"))

    for nombre, parametro in (("Punto", None), ("Disco", PARAMETRO), ("Curva", CURVATURA), ("Marco", MARCO)):

        if any(str(e.get_editor_property("input_name")) == nombre for e in entradas):
            continue

        entrada = u.CustomInput()
        entrada.set_editor_property("input_name", nombre)
        entradas.append(entrada)
        nodo.set_editor_property("inputs", entradas)
        tipo = u.MaterialExpressionCollectionParameter if parametro else u.MaterialExpressionWorldPosition
        origen = EDIT.create_material_expression(material, tipo, -980, 470 + len(entradas) * 210)

        if parametro:
            origen.set_editor_property("collection", parametros)
            origen.set_editor_property("parameter_name", parametro)

        if not EDIT.connect_material_expressions(origen, "", nodo, nombre):
            raise RuntimeError(f"No se pudo conectar {nombre} en {ruta}")

        entradas = list(nodo.get_editor_property("inputs"))

    if not EDIT.connect_material_property(nodo, "", SALIDA):
        raise RuntimeError(f"No se pudo conectar la proyección en {ruta}")

    nodo.set_editor_property("description", ROTULO)
    nodo.set_editor_property("code", CODIGO)
    EDIT.recompile_material(material)
    guardar(material)
    u.log(f"RUTA_VISTA Preparado {ruta}")


def preparar_paisaje():
    """Da margen de visibilidad a cada instancia del paisaje sólo durante la proyección."""
    nombre = "MI_PaisajeCurvo"
    ruta = CARPETA + "/" + nombre
    pintura = ASSETS.load_asset("/Game/Ruta/M_Pintura")
    # La diagonal de Paso del Pino mide 1366 m. El tope admite desplazar una
    # instancia de un extremo al otro y deja fuera al casquete de cierre.
    margen_cm = 150000.0

    if ASSETS.does_asset_exist(ruta):
        instancia = ASSETS.load_asset(ruta)
    else:
        instancia = u.AssetToolsHelpers.get_asset_tools().create_asset(
            nombre, CARPETA, u.MaterialInstanceConstant, u.MaterialInstanceConstantFactoryNew()
        )

    if instancia.get_editor_property("parent") != pintura:
        EDIT.set_material_instance_parent(instancia, pintura)

    cambios = instancia.get_editor_property("base_property_overrides")
    cambios.set_editor_property("override_max_world_position_offset_displacement", True)
    cambios.set_editor_property("max_world_position_offset_displacement", margen_cm)
    instancia.set_editor_property("base_property_overrides", cambios)
    EDIT.update_material_instance(instancia)
    guardar(instancia)
    u.log(f"RUTA_VISTA Preparado {ruta}")


def preparar():
    """Prepara también una copia local del material de texto para los letreros del mapa."""
    parametros = coleccion()
    texto = CARPETA + "/M_Carteles"

    if not ASSETS.does_asset_exist(texto):
        ASSETS.duplicate_asset("/Engine/EngineMaterials/DefaultTextMaterialOpaque", texto)

    for ruta in (
        "/Game/Ruta/M_Pintura",
        "/Game/Ruta/Taller/M_Esmalte",
        "/Game/Ruta/Cuadrilla/M_Cuadrilla",
        texto,
    ):
        proyectar(ruta, parametros)

    preparar_paisaje()


preparar()
