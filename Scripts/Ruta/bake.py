"""Prepara los recursos de Ruta en Unreal Editor sin intervenir en la partida."""

import math
import sys
from pathlib import Path
from random import Random

import unreal as u

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crew
import pickup
import valley
from geometry import Model

# El generador del mapa y el del asfalto usan secuencias independientes.
SCENERY_SEED = 77
YARD_CLEARANCE_CM = 1960
TREE_CLEARANCE_CM = 1300
SHRUB_CLEARANCE_CM = 707
ROOT = "/Game/Ruta"
LEVEL = ROOT + "/PasoDelPino"
OUT = Path(u.Paths.project_dir()).resolve() / "Saved" / "Ruta"
assets = u.EditorAssetLibrary
levels = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
meshes = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
V, R = u.Vector, u.Rotator


def paint():
    """Reutiliza o crea el material que lee los colores de cada vértice."""
    path = ROOT + "/M_Pintura"

    if assets.does_asset_exist(path):
        return assets.load_asset(path)

    mat = u.AssetToolsHelpers.get_asset_tools().create_asset(
        "M_Pintura", ROOT, u.Material, u.MaterialFactoryNew()
    )
    edit = u.MaterialEditingLibrary
    vertex = edit.create_material_expression(mat, u.MaterialExpressionVertexColor, -510, 0)
    edit.connect_material_property(vertex, "", u.MaterialProperty.MP_BASE_COLOR)
    edit.set_material_usage(mat, u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    edit.set_material_usage(mat, u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    edit.recompile_material(mat)
    assets.save_loaded_asset(mat)
    return mat


def model(name, shape, mat, collision=False):
    """Exporta el GLB, importa la malla si falta y configura material y colisión."""
    shape.export(OUT, name)
    folder = "SkeletalMeshes" if shape.joints else "StaticMeshes"
    path = f"{ROOT}/Modelos/{name}/{folder}/{name}"

    if not assets.does_asset_exist(path):
        task = u.AssetImportTask()
        task.filename = str(OUT / (name + ".glb"))
        task.destination_path = ROOT + "/Modelos"
        task.automated = True
        task.save = True
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

    obj = assets.load_asset(path)

    if not obj:
        raise ValueError(path)

    if shape.joints:
        slots = list(obj.get_editor_property("materials"))
        slots[0].set_editor_property("material_interface", mat)
        obj.set_editor_property("materials", slots)

        if not obj.has_vertex_colors() or obj.materials[0].material_interface != mat:
            raise ValueError(f"Pintura inválida en {name}")

        if name == "Chata":

            if not u.RutaTools.prepare_pickup(obj):
                raise ValueError("Chata sin chasis")

            assets.save_loaded_asset(obj.get_editor_property("physics_asset"), False)
    else:
        obj.set_material(0, mat)
        meshes.remove_collisions(obj)

        if collision:
            meshes.add_simple_collisions(obj, u.ScriptingCollisionShapeType.BOX)

    assets.save_loaded_asset(obj, False)
    u.log(f"RUTA {name} {len(shape.triangles)} triángulos")
    return obj


def spawn(cls, label, p, yaw=0):
    """Crea un actor de editor en centímetros, con rótulo y giro en grados."""
    a = actors.spawn_actor_from_class(cls, V(*p), R(yaw=yaw))
    a.set_actor_label(label)
    return a


def group(name, mesh, locations, solid=False, shadows=True):
    """Agrupa las transformaciones de una misma malla en un actor de instancias."""
    a = spawn(u.RutaScenery, name, (0, 0, 0))
    c = a.get_editor_property("instances")
    c.set_static_mesh(mesh)
    c.set_collision_profile_name("BlockAll" if solid else "NoCollision")
    c.set_cast_shadow(shadows)
    transforms = [
        u.Transform(location=V(x, y, z), rotation=R(yaw=yaw), scale=V(size, size, size))
        for x, y, z, yaw, size in locations
    ]
    c.add_instances(transforms, False, False, False)


def light():
    """Configura el sol de tarde, la luz del cielo y la bruma del valle."""
    spawn(u.SkyAtmosphere, "Cielo", (0, 0, -100))
    sun = spawn(u.DirectionalLight, "Sol de tarde", (0, 0, 1999))
    sun.set_actor_rotation(R(pitch=-36, yaw=43), True)
    d = sun.get_component_by_class(u.DirectionalLightComponent)
    d.set_mobility(u.ComponentMobility.MOVABLE)
    d.set_atmosphere_sun_light(True)
    d.set_intensity(8.2)
    d.set_light_color(u.LinearColor(1, 0.934, 0.842, 1), False)
    d.set_editor_property("dynamic_shadow_distance_movable_light", 11000)
    d.set_editor_property("dynamic_shadow_cascades", 3)
    sky = spawn(u.SkyLight, "Luz ambiente", (0, 0, 650)).get_component_by_class(u.SkyLightComponent)
    sky.set_mobility(u.ComponentMobility.MOVABLE)
    sky.set_intensity(1.55)
    sky.set_light_color(u.LinearColor(0.67, 0.85, 1, 1))
    fog = spawn(u.ExponentialHeightFog, "Bruma", (0, 0, 0)).get_component_by_class(
        u.ExponentialHeightFogComponent
    )
    fog.set_editor_property("fog_density", 0.023)
    fog.set_editor_property("fog_inscattering_luminance", u.LinearColor(0.22, 0.43, 0.61, 1))
    fog.set_editor_property("start_distance", 3800)


def main():
    """Prepara los recursos y crea el mapa solo si todavía no existe."""
    mat = paint()
    model("Chata", pickup.pickup(), mat)
    model("Rueda", pickup.wheel(), mat)
    model("Fletero", crew.mover(), mat)
    model("Cajon", crew.crate(), mat)
    ground = Model()
    ground.box((15000, 0, -65), (110000, 81000, 130), "92ab58")
    kit = {
        n: model(n, shape, mat, solid)
        for n, shape, solid in (
            ("Suelo", ground, True),
            ("Asfalto", valley.road(), False),
            ("Galpon", valley.lodge(False), True),
            ("Almacen", valley.lodge(True), True),
            ("Pino", valley.pine(False), True),
            ("PinoClaro", valley.pine(True), True),
            ("Alamo", valley.poplar(), True),
            ("Cerco", valley.fence(), True),
            ("Poste", valley.pole(), True),
            ("Mata", valley.scrub(), False),
            ("Sierra", valley.summit(), True),
            ("Molino", valley.windmill(), True),
        )
    }

    if assets.does_asset_exist(LEVEL):
        u.log("RUTA Mapa existente conservado")
        return

    if not levels.new_level(LEVEL):
        raise RuntimeError("No se pudo crear el mapa")

    light()
    spawn(u.PlayerStart, "A pie", (-589, -302, 104), 4)
    job = spawn(u.RutaJob, "Flete a La Posta", (0, 0, 0))
    job.set_editor_property("road", [V(x, valley.road_y(x), 0) for x in range(0, 30001, 500)])

    for name in ("Suelo", "Asfalto"):
        group(name, kit[name], [(0, 0, 0, 0, 1)], name == "Suelo", False)

    for x, house, sign in ((0, "Galpon", "EL PINAR"), (30000, "Almacen", "LA POSTA")):
        group(house, kit[house], [(x, -1510, 0, 0, 1)], True)
        a = spawn(u.TextRenderActor, sign, (x, -979, 470), 90)
        t = a.get_component_by_class(u.TextRenderComponent)
        t.set_text(sign)
        t.set_text_render_color(u.Color(255, 229, 163, 255))
        t.set_world_size(108)
        t.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER)
        t.set_vertical_alignment(u.VerticalTextAligment.EVRTA_TEXT_CENTER)

    group("Molinos", kit["Molino"], [(2000, -2210, 0, 170, 1.04), (23500, 3730, 0, 197, 1.23)], True)
    group(
        "Postes",
        kit["Poste"],
        [(x, valley.road_y(x) + 1060, 0, 0, 1) for x in range(-3500, 35000, 2580)],
        True,
    )
    fences = [
        (x, valley.road_y(x) + s * 1130, 0, 0, 1)
        for x in range(3000, 27000, 474)
        for s in (-1, 1)
        if (x // 4000) % 3 != (1 if s == 1 else 0)
    ]
    group("Cercos", kit["Cerco"], fences, True)
    rng = Random(SCENERY_SEED)

    for name, count in (("Pino", 252), ("PinoClaro", 164), ("Alamo", 67), ("Mata", 592)):
        entries = []

        for _ in range(count):
            x = rng.uniform(-8500, 39100)
            s = rng.choice((-1, 1))
            # Dejar libres los playones y acercar solo las matas a la banquina.
            at_yard = x < 3000 or x > 27000
            clearance = SHRUB_CLEARANCE_CM if name == "Mata" else TREE_CLEARANCE_CM
            edge = YARD_CLEARANCE_CM if at_yard else clearance
            y = valley.road_y(x) + s * (edge + rng.random() ** 2 * (7800 if name != "Mata" else 1930))
            # Mantener despejados los accesos al galpón y al almacén.

            if min(abs(x), abs(x - 30000)) < 1280 and -2650 < y < 0:
                continue

            entries.append((x, y, 0, rng.uniform(0, 360), rng.uniform(0.72, 1.53)))

        group(name, kit[name], entries, name != "Mata", name != "Mata")

    mountains = [
        (
            15000 + 30600 * math.cos(a * 0.17),
            18600 * math.sin(a * 0.17),
            -400,
            28 * a,
            rng.uniform(0.72, 1.97),
        )
        for a in range(37)
    ]
    group("Sierras", kit["Sierra"], mountains, True, False)

    if not levels.save_current_level():
        raise RuntimeError("No se pudo guardar el mapa")

    u.log("RUTA Mapa listo")


main()
