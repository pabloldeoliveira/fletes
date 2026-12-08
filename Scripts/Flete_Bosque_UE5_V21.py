# -*- coding: utf-8 -*-
"""Unreal Engine 5 Vehicle · Execute with py in the editor Output Log.
Generates /Game/FleteBosque/Lvl_FleteBosque and enables its single-player PIE logic.
Run again after reopening Unreal. Keep this file outside Content.
"""
import builtins
import math
import random
import traceback

import unreal

ROOT = "/Game/FleteBosque"
MAP = ROOT + "/Lvl_FleteBosque"
READY = "FB_Ready"
DETAILS = "FB_DetallesV3"
MAP_POLISH = "FB_TechosYOjosV4"
ROOF = "FB_TechoV4"
HANDS_UPDATE = "FB_BirrasYManosV6"
HAND = "FB_ManoV6"
BEER_MODEL = "FB_BotellaV7"
EFFECTS_UPDATE = "FB_EfectosV8"
EFFECT_PART = "FB_PiezaEfectoV8"
EXHAUST_TIP = "FB_SalidaEscapeV8"
BEER_DROP = "FB_GotaBirraV8"
BEER_SPLASH = "FB_CharcoBirraV8"
EXHAUST_SMOKE = "FB_HumoEscapeV8"
SWEAT_DROP = "FB_GotaSudorV8"
BEER_GRIP_HEIGHT = 31
BEER_HELD_SCALE = .78
DRINK_DURATION = 1.15
BEER_SPOTS = ((780, 1800), (5700, 1560), (11850, 3110),
              (17820, 4370), (25400, 1180), (32500, -2710))
BEER_PARTS = {
    "Base": (4, (35, 35, 8), "BirraAmbarOscuro", "Cylinder"),
    "Cuerpo": (26, (33, 33, 44), "BirraAmbar", "Cylinder"),
    "Hombro": (43, (33, 33, 30), "BirraAmbar", "Sphere"),
    "Cuello": (59, (14, 14, 26), "BirraAmbar", "Cylinder"),
    "Tapa": (72.5, (17, 17, 5), "BirraDorado", "Cylinder"),
    "Etiqueta": (30, (34.4, 34.4, 19), "BirraCrema", "Cylinder"),
    "Banda verde": (27, (35, 35, 6), "BirraVerde", "Cylinder"),
}
HOUSES = (
    ("Casa de la cuadrilla", 1000, 2270, "Verde"),
    ("Casa para cargar", 18200, 4840, "Naranja"),
    ("Casa de entrega", 33000, -2220, "Verde"),
)
FACES = (
    ("Turro", 160, 1530, 94, True, "Goma"),
    ("Melenudo", 52, 1900, 89, False, "Madera"),
    ("Rulo", 460, 1860, 89, False, "Oxido"),
)
BLINK = "FB_Parpadeo_"
rng = random.Random(788)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assets = unreal.EditorAssetLibrary
game = unreal.GameplayStatics
V = unreal.Vector
R = unreal.Rotator
START = (550, 1250)
OLD_LANDSCAPE_UPDATE = "FB_LargadaYPaisajeV18"
OLD_LANDSCAPE_PART = "FB_PiezaLargadaYPaisajeV18"
LANDSCAPE_UPDATE = "FB_PaisajeV19"
LANDSCAPE_PART = "FB_PiezaPaisajeV19"
PARKING = (18000, 3800)
DROP = (32700, -3300)
ROUTE = [(0, 700), (4300, 700), (8400, 2000), (12200, 3800),
         (18000, 3800), (21600, 3800), (25500, 1900),
         (29300, -1300), (32700, -3300), (35200, -3300)]
OLD_WORKSHOP_UPDATE = "FB_TallerPeterV10"
WORKSHOP_UPDATE = "FB_TallerPeterV18"
WORKSHOP_PART = "FB_PiezaTallerPeterV10"
PETER_DIALOGUE = "FB_DialogoPeterV10"
WORKSHOP_X, WORKSHOP_Y = 14800, 4650
PETER_X, PETER_Y = 14210, 4280
PETER_LINE = ("EPETACULAR A A A A A A,\n"
              "PINTANDO POR ACÁ,\n"
              "TE PINTO ESA CAMIONETA A A A A A?")
TRUCK_COLORS = (
    ("Rojo", "RojoF100", "RojoF100Opaco"),
    ("Azul", "PinturaAzul", "PinturaAzulOpaca"),
    ("Verde", "PinturaVerde", "PinturaVerdeOpaca"),
    ("Crema", "PinturaCrema", "PinturaCremaOpaca"),
    ("Negro", "PinturaNegra", "PinturaNegraOpaca"),
)
PAINT_CAN_PREFIX = "FB_TarroPinturaV18_"
PAINT_REACH = 155
MUD_START, MUD_END = 19300, 21300
MUD_Y = 3800
MUD_RIDGES = (19740, 20300, 20900)
MUD_UPDATE = "FB_BarroV11"
MUD_PART = "FB_PiezaBarroV11"
OLD_ROUTE_UPDATE = "FB_PuenteRampaV12"
ROUTE_UPDATE = "FB_PuenteRampaV19"
RAMP_END = 2400
RAMP_HEIGHT = 420
RAMP_WIDTH = 1060
ROUTE_PART = "FB_PiezaPuenteRampaV12"
DESTINATION_BANNER = "FB_FelicitacionesV12"
TRUCK_BODY = "FB_CarroceriaF100V14"
DRIVER_TAG = "FB_ConductorV14"
ROPE_LEFT = "FB_SogaFijaV14"
ROPE_RIGHT = "FB_SogaEngancheV14"
ROPE_HOOK = "FB_SogaGanchoV14"
ROPE_LINK = "FB_SogaTramoV14"
WHEEL_TAG = "FB_RuedaF100V13"
FRONT_WHEEL_TAG = "FB_RuedaDelanteraF100V13"
WHEEL_RADIUS = 39
HIGHWAY = ((15000, 3800), (15500, 2350), (20700, -2150),
           (28200, -2150), (31300, -4600), (31900, -2855))
CHECK_X, CHECK_Y = 24500, -2150
HIGHWAY_HEIGHT = 340
DISTRICT_READY = "FB_BarrioV21"
DISTRICT_PART = "FB_EdificioV21"
CHECK_UPDATE = "FB_ControlV16"
OLD_CHECK_PART = "FB_PiezaControlV15"
CHECK_PART = "FB_PiezaControlV16"
CHECK_OFFICER = "FB_PoliciaV15"
CHECK_TEXT = "FB_TextoControlV15"
CIG_UPDATE = "FB_CigarrilloV17"
CIG_PART = "FB_CigPiezaV17"
CIG_KEYS = ("Papel", "Filtro", "Brasa", "Encendedor", "Tapa", "Llama")
CIG_SMOKE = "FB_HumoBlancoV17"
CIG_LIGHT_TIME = 1.65
CIG_PUFFS = (5, 10, 15, 20)
CARGO_Z = 69
BOARD_RADIUS = 310
BEER_RADIUS = 145
MOUSE_SENSITIVITY = .18
WALK_SPEED = 545.0
RUN_SPEED = 850.0
CROUCH_SPEED = 245.0
CARRY_SPEEDS = {"Heladera": 275.0, "Caja": 385.0, "Valija": 435.0}
PUNCH_PEAK = .13
PUNCH_DURATION = .39
PUNCH_REACH = 145
MESH = {
    shape: unreal.load_asset(f"/Engine/BasicShapes/{shape}.{shape}")
    for shape in ("Cube", "Cylinder", "Sphere", "Cone")
}
attach_rules = (unreal.AttachmentRule.KEEP_WORLD,) * 3

# RGB lineal, paleta mate para luz de tarde.
PALETTE = {
    "BarrioLadrillo": (.39, .155, .096), "BarrioArena": (.57, .45, .31),
    "BarrioGris": (.31, .38, .42), "BarrioBlanco": (.68, .67, .58),
    "BarrioSalvia": (.23, .34, .28), "BarrioVidrio": (.055, .12, .17),
    "PinturaAzul": (.029, .123, .44), "PinturaAzulOpaca": (.018, .065, .24),
    "PinturaVerde": (.063, .32, .12), "PinturaVerdeOpaca": (.035, .17, .065),
    "PinturaCrema": (.72, .62, .39), "PinturaCremaOpaca": (.43, .36, .23),
    "PinturaNegra": (.035, .039, .045), "PinturaNegraOpaca": (.015, .018, .021),
    "Barro": (.108, .052, .024), "BarroHundido": (.063, .030, .016),
    "AguaTurbia": (.129, .087, .045),
    "AguaArroyo": (.038, .24, .31), "CorrienteArroyo": (.073, .36, .43),
    "VidrioClaroF100": (.59, .77, .81), "SogaF100": (.53, .27, .07),
    "CromoF100": (.59, .64, .69), "VidrioF100": (.055, .102, .13),
    "BrilloVidrioF100": (.105, .17, .21), "FaroF100": (.83, .79, .63),
    "FrenoF100": (.43, .014, .008), "BandaF100": (.031, .034, .036),
    "Asfalto": (.067, .072, .08), "AzulSirena": (.035, .25, .90),
    "RojoSirena": (.86, .022, .018),
    "HumoBlanco": (.91, .91, .91), "BrasaCig": (1, .08, .008),
    "LlamaCig": (1, .32, .015),
    "Pasto": (.077, .116, .034), "Camino": (.245, .132, .066),
    "Huella": (.175, .088, .041), "Pino": (.054, .118, .055),
    "Copa": (.105, .184, .061), "Brote": (.158, .226, .068),
    "Corteza": (.133, .064, .032), "Grava": (.145, .159, .145),
    "Crema": (.66, .47, .24), "Verde": (.086, .236, .176),
    "Madera": (.231, .121, .059), "Techo": (.146, .047, .029),
    "Noche": (.024, .042, .044), "Acero": (.29, .32, .32),
    "RojoF100": (.35, .009, .009), "RojoF100Opaco": (.205, .012, .011),
    "Oxido": (.215, .064, .023), "Goma": (.018, .022, .020),
    "Luz": (.91, .73, .37), "Marfil": (.67, .67, .56),
    "Piel": (.48, .264, .157), "Azul": (.063, .117, .215),
    "Naranja": (.62, .221, .034), "Violeta": (.216, .056, .26),
    "BirraAmbar": (.29, .086, .021), "BirraAmbarOscuro": (.18, .045, .008),
    "BirraCrema": (.96, .81, .48), "BirraVerde": (.023, .23, .10),
    "BirraDorado": (.86, .55, .105),
    "BirraLiquida": (.83, .33, .039), "BirraMojada": (.20, .067, .012),
    "HumoNegro": (.009, .008, .007), "Sudor": (.26, .72, .93),
}
mats = {}


def tag(actor, *names):
    actor.set_editor_property("tags", list(names))
    return actor


def spawn(cls, label, p, rotation=None, folder="Bosque"):
    actor = actors.spawn_actor_from_class(cls, V(*p), rotation or R())
    if not actor:
        raise RuntimeError(f"No se pudo crear {label}.")
    actor.set_actor_label(label)
    actor.set_folder_path("FleteBosque/" + folder)
    return actor


def material(name):
    if name in mats:
        return mats[name]
    directory = ROOT + "/Materiales"
    path = directory + "/M_" + name
    mat = unreal.find_object(None, path + ".M_" + name)
    if mat is None and assets.does_asset_exist(path):
        mat = assets.load_asset(path)
    if mat is None:
        factory = unreal.MaterialFactoryNew()
        mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_" + name, directory, unreal.Material, factory
        )
        lib = unreal.MaterialEditingLibrary
        color = lib.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -300, 0)
        color.set_editor_property("constant", unreal.LinearColor(*PALETTE[name], 1))
        if name in ("HumoNegro", "HumoBlanco"):
            mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
            mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
            lib.connect_material_property(color, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
            opacity = lib.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -300, 150)
            opacity.set_editor_property("parameter_name", "Opacidad")
            opacity.set_editor_property("default_value", .6)
            lib.connect_material_property(opacity, "", unreal.MaterialProperty.MP_OPACITY)
        elif name == "VidrioClaroF100":
            mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
            mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
            lib.connect_material_property(color, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
            opacity = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 150)
            opacity.set_editor_property("r", .13)
            lib.connect_material_property(opacity, "", unreal.MaterialProperty.MP_OPACITY)
        else:
            lib.connect_material_property(color, "", unreal.MaterialProperty.MP_BASE_COLOR)
            rough = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 150)
            rough.set_editor_property("r", .30 if name in ("BirraLiquida", "Sudor") else .78)
            lib.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
        if name == "CromoF100":
            rough.set_editor_property("r", .28)
            metal = lib.create_material_expression(mat, unreal.MaterialExpressionConstant, -300, 285)
            metal.set_editor_property("r", .72)
            lib.connect_material_property(metal, "", unreal.MaterialProperty.MP_METALLIC)
        lib.recompile_material(mat)
        assets.save_loaded_asset(mat)
    mats[name] = mat
    return mat


def piece(name, p, size, mat, shape="Cube", *, yaw=0, pitch=0, roll=0,
          solid=False, moving=False, folder="Bosque"):
    actor = spawn(unreal.StaticMeshActor, name, p, R(yaw=yaw, pitch=pitch, roll=roll), folder)
    component = actor.get_editor_property("static_mesh_component")
    component.set_static_mesh(MESH[shape])
    component.set_material(0, material(mat))
    component.set_collision_profile_name("BlockAll" if solid else "NoCollision")
    if moving:
        component.set_mobility(unreal.ComponentMobility.MOVABLE)
    actor.set_actor_scale3d(V(*(value / 100.0 for value in size)))
    return actor


def sign(title, p, scale=45, yaw=0):
    actor = spawn(unreal.TextRenderActor, title, p, R(yaw=yaw), "Carteles")
    text = actor.get_component_by_class(unreal.TextRenderComponent)
    text.set_text(title)
    text.set_world_size(scale)
    text.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
    text.set_text_render_color(unreal.Color(255, 238, 182, 255))
    return actor


def road_segment(a, b):
    x, y = a
    dx, dy = b[0] - x, b[1] - y
    yaw = math.degrees(math.atan2(dy, dx))
    length = math.hypot(dx, dy) + 180
    cx, cy = x + dx / 2, y + dy / 2
    piece("Tierra", (cx, cy, -2), (length, 1150, 8), "Camino",
          yaw=yaw, folder="Camino")
    for offset in (-255, 255):
        angle = math.radians(yaw)
        piece("Huella", (cx - offset * math.sin(angle), cy + offset * math.cos(angle), 2),
              (length - 20, 110, 2), "Huella", yaw=yaw, folder="Camino")


def near_road(x, y, clearance):
    for a, b in zip(ROUTE, ROUTE[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = min(1.0, max(0.0, ((x-a[0])*dx + (y-a[1])*dy) / (dx*dx+dy*dy)))
        if math.hypot(x-a[0]-t*dx, y-a[1]-t*dy) < clearance:
            return True
    return False


def house(title, x, y, trim):
    folder = "Casas"
    piece(title, (x, y, 160), (930, 670, 320), "Madera", solid=True, folder=folder)
    piece("Chimenea", (x+280, y+100, 448), (86, 82, 220), "Grava", folder=folder)
    for xx in (-285, 285):
        piece("Marco", (x+xx, y-339, 187), (154, 12, 128), trim, folder=folder)
        piece("Ventana iluminada", (x+xx, y-348, 187), (112, 7, 82), "Luz", folder=folder)
        piece("Cruce ventana", (x+xx, y-353, 187), (8, 6, 85), "Madera", folder=folder)
    piece("Puerta", (x, y-342, 112), (121, 15, 222), trim, folder=folder)
    piece("Porche", (x, y-435, 13), (520, 200, 26), "Madera", solid=True, folder=folder)
    for delta in (-232, 232):
        piece("Poste porche", (x+delta, y-506, 150), (24, 24, 300), "Madera", folder=folder)
    piece("Alero", (x, y-434, 304), (550, 230, 24), "Techo", folder=folder)


def house_roof(body):
    position = body.get_actor_location()
    x, y = position.x, position.y
    scale = body.get_actor_scale3d()
    half_length, half_width = 50*scale.x, 50*scale.y
    wall_top = position.z + 50*scale.z
    run, rise = half_width + 50, 124
    ridge_z = wall_top + rise
    slope = math.degrees(math.atan2(rise, run))
    panel = math.hypot(run, rise)
    length = 2*(half_length + 65)

    def roof_piece(label, p, size, color, roll=0):
        tag(piece(label, p, size, color, roll=roll, folder="Casas/Techos"), ROOF)

    for side in (-1, 1):
        # Un roll positivo baja el borde +Y: ambos faldones bajan hacia afuera.
        roof_piece("Cubierta inclinada", (x, y+side*run/2, wall_top+rise/2),
                   (length, panel+2, 22), "Techo", roll=side*slope)
        roof_piece("Frente del alero", (x, y+side*run, wall_top-4),
                   (length, 15, 26), "RojoF100Opaco", roll=side*slope)
        # Tablas horizontales que cierran el triángulo bajo la cubierta.
        course_height = rise / 8
        for row in range(8):
            height = (row+.5)*course_height
            width = 2*min(half_width, run*(1-height/rise))
            roof_piece("Tabla de frontón", (x+side*(half_length-4), y, wall_top+height),
                       (17, width, course_height+.5), "Madera")
    roof_piece("Cumbrera", (x, y, ridge_z+5), (length+8, 46, 23), "RojoF100Opaco")


def pad(title, x, y, color):
    piece(title, (x, y, -5), (1600, 1130, 16), "Grava", folder="Camino")
    for side in (-1, 1):
        piece("Marca estacionamiento", (x, y+side*235, 4), (670, 16, 3), color, folder="Camino")


def figure(name, x, y, z, shirt, feature, playable=False):
    # Coordenadas relativas al centro de la capsula si es el personaje jugador.
    def part(label, p, size, mat, shape="Cube", yaw=0, pitch=0):
        a = piece(label, (x+p[0], y+p[1], z+p[2]), size, mat, shape,
                  yaw=yaw, pitch=pitch, moving=playable, folder="Cuadrilla")
        if playable:
            tag(a, "FB_Ropa")
        return a

    for side in (-1, 1):
        part("Borcego", (10, 19*side, -78), (46, 32, 20), "Goma", "Sphere")
        part("Pantalon", (0, 15*side, -54), (26, 26, 37), "Azul")
        part("Brazo", (4, (39 if feature == "fuerte" else 31)*side, 4),
             (27, 28, 63), "Piel", "Sphere", yaw=side*15)
    part("Torso", (0, 0, -9), (41, 68 if feature == "fuerte" else 52, 62), shirt, "Sphere")
    part("Cabeza", (1, 0, 40), (47, 47, 49), "Piel", "Sphere")
    for side in (-1, 1):
        part("Ojo", (21, side*9, 43), (5, 6, 6), "Goma", "Sphere")
    if feature == "gorra":
        part("Gorra violeta", (-2, 0, 58), (51, 51, 26), "Violeta", "Sphere")
        part("Visera", (25, 0, 55), (37, 46, 5), "Violeta")
    elif feature == "pelo":
        part("Pelo largo", (-16, 0, 29), (29, 51, 64), "Madera", "Sphere")
        part("Jopo", (-4, 0, 61), (46, 47, 19), "Madera", "Sphere")
    else:
        for side in (-1, 0, 1):
            part("Rulo", (-4, 15*side, 61), (27, 24, 21), "Oxido", "Sphere")
    if playable:
        return
    sign(name, (x-12, y, z+110), 32, 90)


def faces():
    for name, x, y, z, playable, hair in FACES:
        def detail(label, delta, size, mat, shape="Sphere", roll=0):
            actor = piece(name + " - " + label, (x+delta[0], y+delta[1], z+delta[2]),
                          size, mat, shape, roll=roll, moving=playable, folder="DetallesV3")
            if playable:
                tag(actor, "FB_Ropa")

        for side in (-1, 1):
            detail("Oreja", (0, side*23, 40), (17, 12, 22), "Piel")
            detail("Blanco del ojo", (25, side*9, 44), (5, 9, 9), "Marfil")
            detail("Pupila", (28, side*9, 44), (4, 4, 6), "Goma")
            detail("Ceja", (24, side*10, 51), (6, 12, 4), hair, roll=side*12)
        detail("Nariz", (25, 0, 39), (15, 12, 11), "Piel")
        if name == "Turro":
            detail("Sonrisa", (23, 0, 29), (6, 16, 5), "Goma")
            detail("Costura de gorra", (10, 0, 68), (29, 2, 3), "Marfil", "Cube")
        elif name == "Melenudo":
            detail("Barba", (15, 0, 25), (22, 33, 19), hair)
            detail("Boca", (26, 0, 32), (4, 15, 4), "Goma")
        else:
            detail("Bigote izquierdo", (22, -7, 33), (9, 15, 6), "Madera", roll=19)
            detail("Bigote derecho", (22, 7, 33), (9, 15, 6), "Madera", roll=-19)
            detail("Mentón", (18, 0, 23), (13, 19, 14), "Piel")


def bottle_parts(group, x, y):
    for label, (height, size, color, shape) in BEER_PARTS.items():
        part = piece("BIRRA - " + label, (x, y, height), size, color, shape,
                     moving=True, folder="DetallesV3")
        tag(part, group)


def bottles():
    for index, (x, y) in enumerate(BEER_SPOTS):
        group = f"FB_Birra_{index}"
        bottle_parts(group, x, y)
        label = sign("BIRRA", (x, y, 93), 22, -90)
        label.set_folder_path("FleteBosque/DetallesV3")
        tag(label, group, "FB_Birra", BEER_MODEL)


def bottle_spec(actor):
    label = actor.get_actor_label()
    return next((spec for name, spec in BEER_PARTS.items() if label.startswith("BIRRA - " + name)), None)


def truck(x, y, z):
    # Mantener los ejes, el escape y el piso de carga alineados con la física existente.
    def panel(label, pos, size, mat, shape="Cube", *, carried=True, **angles):
        actor = piece(label, (x+pos[0], y+pos[1], z+pos[2]), size, mat, shape,
                      moving=True, folder="F100", **angles)
        return tag(actor, TRUCK_BODY, "FB_F100") if carried else tag(actor, TRUCK_BODY)

    red, shade, chrome = "RojoF100", "RojoF100Opaco", "CromoF100"
    panel("Chasis", (-15, 0, 52), (445, 126, 32), "Goma")
    panel("Piso de caja largo", (-153, 0, 64), (229, 180, 10), shade)
    for across in range(-72, 73, 18):
        panel("Nervio del piso", (-153, across, 69), (221, 4, 2), red)
    panel("Frente interior de caja", (-59, 0, 102), (10, 179, 69), red)
    panel("Portón trasero", (-270, 0, 99), (12, 186, 74), red)
    panel("Estampado del portón", (-276, 0, 103), (2, 143, 49), shade)
    panel("Borde superior del portón", (-270, 0, 138), (13, 190, 5), red)
    panel("Manija del portón", (-278, 0, 123), (4, 23, 6), chrome)
    panel("Paragolpes trasero cromado", (-285, 0, 52), (24, 198, 14), chrome)
    panel("Patente trasera", (-298, 0, 53), (3, 34, 11), "Marfil")

    panel("Cabina", (1, 0, 99), (126, 181, 77), red)
    panel("Tablero interior", (49, 0, 139), (23, 159, 29), "Goma")
    panel("Asiento corrido", (-34, 0, 128), (25, 155, 44), "Goma")
    panel("Techo recto", (-2, 0, 193), (144, 184, 10), red)
    panel("Centro del techo", (-2, 0, 199), (130, 166, 3), red)
    for label, edge, pitch in (("Parabrisas", 64, -13), ("Luneta", -63, 9)):
        lean = -math.tan(math.radians(pitch))
        for height in (135, 185):
            panel("Marco " + label, (edge+(height-160)*lean, 0, height),
                  (8, 181, 6), red)
        for side in (-1, 1):
            panel("Parante " + label, (edge, side*82, 160),
                  (10, 13, 53), red, pitch=pitch)
        panel(label + " transparente", (edge, 0, 160),
              (.6, 153, 48), "VidrioClaroF100", pitch=pitch)

    panel("Capó largo", (144, 0, 135), (165, 180, 12), red, pitch=-2)
    panel("Estampado del capó", (142, 0, 141), (148, 120, 4), red, pitch=-2)
    panel("Frente de la camioneta", (224, 0, 96), (14, 182, 67), red)
    panel("Marco de parrilla", (233, 0, 102), (8, 171, 45), chrome)
    panel("Fondo de parrilla", (238, 0, 102), (4, 103, 32), "Goma")
    for row in range(4):
        panel("Rejilla horizontal", (241, 0, 91+row*7), (3, 101, 2), chrome)
    panel("Paragolpes delantero cromado", (244, 0, 57), (27, 198, 15), chrome)

    def side_panel(label, side, left, right, axle):
        # Paneles contiguos con un paso de rueda abierto en el borde inferior.
        cuts = [left, axle-46, axle-39, axle-29, axle-15, axle+15,
                axle+29, axle+39, axle+46, right]
        for a, b in zip(cuts, cuts[1:]):
            midpoint = (a+b)/2
            relief = math.sqrt(max(0, 46**2-(midpoint-axle)**2))
            bottom = max(52, 39+relief)
            panel(label, (midpoint, side*91, (137+bottom)/2),
                  (b-a+.08, 10, 137-bottom), red)
        for angle in range(20, 161, 20):
            radians = math.radians(angle)
            panel("Labio fino del guardabarros", (axle+47*math.cos(radians), side*96,
                  39+47*math.sin(radians)), (17, 3, 4), red, pitch=angle+90)

    for side in (-1, 1):
        sy = lambda value: side*value
        side_panel("Lateral recto de caja", side, -269, -62, -146)
        side_panel("Guardabarros delantero", side, 66, 224, 131)
        panel("Borde superior de la caja", (-165, sy(91), 138), (210, 12, 5), red)
        panel("Puerta", (1, sy(92), 100), (116, 4, 71), red)
        panel("Junta trasera de puerta", (-58, sy(94), 101), (1.2, 1.5, 68), shade)
        panel("Marco inferior de ventanilla", (0, sy(91), 136), (119, 5, 4), red)
        panel("Ventanilla clara", (-2, sy(91), 160), (110, .6, 46), "VidrioClaroF100")
        panel("División del ventilete", (42, sy(94), 159), (3, 2, 46), chrome, pitch=-10)
        panel("Goterón de techo", (-2, sy(91), 189), (139, 4, 3), red)
        for a, b, lateral in ((-268, -63, 96.5), (-57, 59, 94.5), (66, 223, 96.5)):
            panel("Banda lateral negra", ((a+b)/2, sy(lateral), 111),
                  (b-a, 3, 6), "BandaF100")
            panel("Filete cromado", ((a+b)/2, sy(lateral+1), 114),
                  (b-a, 2, 1.5), chrome)
        panel("Manija de puerta", (-36, sy(96), 123), (20, 4, 4), chrome)
        panel("Soporte de espejo", (42, sy(103), 146), (5, 22, 4), chrome)
        panel("Espejo rectangular", (45, sy(114), 156), (13, 12, 19), chrome)
        panel("Optica trasera", (-277, sy(84), 98), (5, 11, 40), "FrenoF100")
        panel("Luz de marcha atrás", (-280, sy(84), 85), (2, 8, 7), "FaroF100")
        panel("Bisel redondo del faro", (238, sy(69), 104), (35, 35, 6),
              chrome, "Cylinder", pitch=90)
        panel("Faro redondo", (242, sy(69), 104), (28, 28, 5), "FaroF100", "Cylinder", pitch=90)
        panel("Giro delantero", (237, sy(69), 74), (5, 25, 9), "Naranja")
        for axle in (-146, 131):
            tire = panel("Cubierta", (axle, sy(91), 39), (78, 78, 23),
                         "Goma", "Cylinder", roll=90)
            wheel_tags = [TRUCK_BODY, "FB_F100", WHEEL_TAG]
            if axle > 0:
                wheel_tags.append(FRONT_WHEEL_TAG)
            tag(tire, *wheel_tags)

            def wheel_pieces():
                yield "Flanco de cubierta", 0, 103, 39, 68, 3, "BandaF100"
                yield "Llanta de acero", 0, 105, 39, 49, 5, "Acero"
                yield "Aro de llanta", 0, 108, 39, 41, 3, chrome
                yield "Hueco de llanta", 0, 110, 39, 34, 3, "BandaF100"
                yield "Taza cromada", 0, 113, 39, 17, 6, chrome
                for hole in range(5):
                    angle = math.tau*hole/5
                    yield "Tuerca", 13*math.cos(angle), 112, 39+13*math.sin(angle), 4, 3, chrome

            for label, offset, lateral, height, diameter, depth, mat in wheel_pieces():
                detail = panel(label, (axle+offset, sy(lateral), height),
                               (diameter, diameter, depth), mat, "Cylinder", roll=90, carried=False)
                if not detail.attach_to_actor(tire, "", *attach_rules, False):
                    raise RuntimeError("No se pudo armar la rueda de la F-100.")

    # Conductor sentado, visible únicamente cuando el jugador maneja.
    for label, pos, size, mat in (
        ("Torso", (-2, -36, 145), (32, 39, 40), "Naranja"),
        ("Cara", (7, -36, 175), (30, 32, 32), "Piel"),
        ("Gorra", (4, -36, 189), (34, 36, 15), "Violeta"),
        ("Visera", (22, -36, 186), (19, 29, 4), "Violeta"),
        ("Brazo izquierdo", (25, -53, 148), (31, 11, 12), "Piel"),
        ("Brazo derecho", (25, -18, 148), (31, 11, 12), "Piel"),
        ("Ojo izquierdo", (20, -44, 177), (5, 4, 4), "Goma"),
        ("Ojo derecho", (20, -28, 177), (5, 4, 4), "Goma"),
    ):
        driver = panel("Conductor - " + label, pos, size, mat, "Sphere")
        tag(driver, TRUCK_BODY, "FB_F100", DRIVER_TAG)
        driver.set_actor_hidden_in_game(True)
    panel("Volante", (39, -36, 150), (28, 28, 4), "Goma", "Cylinder", pitch=60)

    for side, anchor in ((-1, ROPE_LEFT), (1, ROPE_RIGHT)):
        eye = panel("Argolla de carga", (-161, side*99, 140),
                    (13, 7, 13), chrome, "Cylinder", roll=90)
        tag(eye, TRUCK_BODY, "FB_F100", anchor)
        panel("Centro de argolla", (-161, side*103, 140),
              (7, 2, 7), "Goma", "Cylinder", roll=90)
    hook = panel("Gancho móvil de soga", (-161, -105, 119), (11, 7, 10),
                 chrome, "Cylinder", roll=90, carried=False)
    tag(hook, TRUCK_BODY, ROPE_HOOK)
    for index in range(4):
        link = panel(f"Soga de carga {index+1}", (-161, -103, 130), (17, 3, 3),
                     "SogaF100", carried=False)
        tag(link, TRUCK_BODY, ROPE_LINK)
        link.set_actor_hidden_in_game(True)


def upgrade_truck():
    world = editor.get_editor_world()
    old = [actor for version in ("FB_F100_V3", "FB_CarroceriaF100V13")
           for actor in game.get_all_actors_with_tag(world, version)]
    if not old:
        return
    for actor in game.get_all_actors_with_tag(world, TRUCK_BODY):
        actors.destroy_actor(actor)
    truck(*START, 0)
    for actor in old:
        actors.destroy_actor(actor)
    if not levels.save_current_level():
        raise RuntimeError("Unreal no pudo guardar la nueva carrocería.")


def add_cargo(id_, title, x, y, height, width, depth, mat):
    group = "FB_Carga_" + id_
    a = piece(title, (x, y, height/2), (depth, width, height), mat,
              moving=True, folder="Carga")
    tag(a, group, "FB_CargaCentro_" + id_)
    if id_ == "Heladera":
        part = piece("Division heladera", (x-depth/2-1, y, height*.68),
                     (3, width, 2), "Noche", moving=True, folder="Carga")
        tag(part, group)
        for fraction in (.57, .78):
            part = piece("Manija", (x-depth/2-3, y+width*.32, height*fraction),
                         (6, 4, 19), "Acero", moving=True, folder="Carga")
            tag(part, group)
    elif id_ == "Caja":
        part = piece("Cinta caja", (x, y, height+.5), (depth, 8, 1), "Crema",
                     moving=True, folder="Carga")
        tag(part, group)


def select_vehicle_mode(world):
    setting = world.get_world_settings()
    if setting:
        current = setting.get_editor_property("default_game_mode")
        if current and "vehicle" in current.get_name().lower():
            return current
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    candidates = []
    for data in registry.get_assets_by_path("/Game", recursive=True):
        name = str(data.asset_name).lower()
        if "vehicle" in name and "gamemode" in name:
            candidates.append(str(data.package_name))
    for path in sorted(candidates, key=lambda p: ("variant" in p.lower(), len(p), p)):
        cls = assets.load_blueprint_class(path)
        if cls:
            return cls
    raise RuntimeError("Abri primero el mapa inicial de un proyecto Games > Vehicle, variante None.")


def light_world():
    spawn(unreal.SkyAtmosphere, "Atmosfera", (0, 0, -100))
    sun = spawn(unreal.DirectionalLight, "Sol de tarde", (0, 0, 1500), R(pitch=-29, yaw=-42))
    light = sun.get_component_by_class(unreal.DirectionalLightComponent)
    light.set_mobility(unreal.ComponentMobility.MOVABLE)
    light.set_atmosphere_sun_light(True)
    light.set_intensity(8.5)
    light.set_light_color(unreal.LinearColor(1, .88, .72, 1), False)
    skylight = spawn(unreal.SkyLight, "Luz del cielo", (0, 0, 700))
    sky = skylight.get_component_by_class(unreal.SkyLightComponent)
    sky.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky.set_real_time_capture(True)
    fog = spawn(unreal.ExponentialHeightFog, "Niebla baja", (0, 0, 10))
    component = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    component.set_editor_property("fog_density", .012)


def build(mode):
    world = editor.get_editor_world()
    setting = world.get_world_settings()
    if setting is None:
        raise RuntimeError("El nivel nuevo no tiene WorldSettings accesible.")
    setting.set_editor_property("default_game_mode", mode)
    light_world()
    piece("Suelo continuo", (17100, 0, -110), (65000, 47000, 220), "Pasto", solid=True)
    for a, b in zip(ROUTE, ROUTE[1:]):
        road_segment(a, b)
    pad("Patio inicial", *START, "Luz")
    pad("Patio de carga", *PARKING, "Naranja")
    pad("Patio de entrega", *DROP, "Verde")
    for house_spec in HOUSES:
        house(*house_spec)
    sign("BASE DEL FLETE", (500, 1900, 270), 54, -90)
    sign("01   CARGA", (17500, 4480, 280), 53, -90)
    sign("02   ENTREGA", (31900, -2770, 280), 53, -90)
    for x, y in ((200, 2170), (17680, 4290), (32100, -2710)):
        piece("Poste de farol", (x, y, 136), (24, 24, 272), "Madera", folder="Casas")
        piece("Difusor", (x, y, 278), (41, 41, 49), "Luz", folder="Casas")
        piece("Sombrero de farol", (x, y, 308), (66, 66, 19), "Goma", "Cone", folder="Casas")
        lamp = spawn(unreal.PointLight, "Farol de patio", (x, y, 278), folder="Casas")
        bulb = lamp.get_component_by_class(unreal.PointLightComponent)
        bulb.set_mobility(unreal.ComponentMobility.MOVABLE)
        bulb.set_intensity(1050)
        bulb.set_light_color(unreal.LinearColor(1, .69, .32, 1), False)

    piece("Zona para dejar cosas", (DROP[0]+510, DROP[1]+320, 4),
          (365, 210, 5), "Verde", folder="Camino")
    for x, y in ROUTE[1:-1]:
        piece("Mojon vial", (x, y-660, 54), (29, 34, 108), "Madera")
        piece("Reflectante", (x, y-660, 101), (35, 39, 16), "Luz")
    for index in range(185):
        x, y = rng.uniform(-5400, 40000), rng.uniform(-14900, 14900)
        if near_road(x, y, 1290) or any(math.hypot(x-a, y-b) < 1950 for a,b in (START,PARKING,DROP)):
            continue
        height = rng.uniform(410, 900)
        thick = rng.uniform(36, 63)
        piece("Pino - tronco", (x, y, height*.3), (thick, thick, height*.6),
              "Corteza", "Cylinder", solid=True, folder="Arboles")
        for index, layer in enumerate((.49, .72, .91)):
            width = height * (.49 - index*.104)
            piece("Pino - copa", (x, y, height*layer), (width, width, height*.48),
                  ("Pino", "Copa", "Brote")[index], "Cone", folder="Arboles")
        if rng.random() < .38:
            piece("Piedra", (x+190, y+130, 23), (148, 100, 75), "Grava", "Sphere")
    for index in range(37):
        x, y = rng.uniform(-8500, 46500), rng.choice((-1, 1))*rng.uniform(15600, 21000)
        radius = rng.uniform(3200, 8200)
        piece("Loma al fondo", (x, y, -300), (radius, radius, rng.uniform(2300, 5800)),
              rng.choice(("Pasto", "Pino", "Copa")), "Sphere")
    tag(spawn(unreal.PlayerStart, "F100 - punto de inicio", (*START, 120), R(), "F100"), "FB_Arranque")
    tag(spawn(unreal.Character, "El Turro - jugador", (160, 1530, 94), R(), "Cuadrilla"), "FB_Turro")
    camera = spawn(unreal.CameraActor, "Camara a pie", (-235, 1530, 310), R(pitch=-17), "Cuadrilla")
    tag(camera, "FB_Camara")
    camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(82)
    figure("El Turro", 160, 1530, 94, "Naranja", "gorra", True)
    figure("EL MELENUDO", 52, 1900, 89, "Verde", "pelo")
    figure("EL RULO", 460, 1860, 89, "Azul", "fuerte")
    add_cargo("Heladera", "Heladera", 18130, 4250, 152, 67, 60, "Marfil")
    add_cargo("Caja", "Caja de mudanza", 18280, 4260, 59, 54, 55, "Madera")
    add_cargo("Valija", "Valija", 18410, 4240, 48, 67, 32, "Violeta")
    tag(spawn(unreal.TargetPoint, "Flete listo", (0, 0, 0), folder="Mision"), READY)
    if not levels.save_current_level():
        raise RuntimeError("Unreal no pudo guardar el mapa generado.")


def upgrade_details():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, DETAILS):
        return
    for actor in actors.get_all_level_actors():
        if str(actor.get_folder_path()) == "FleteBosque/DetallesV3":
            actors.destroy_actor(actor)
    old_truck = list(game.get_all_actors_with_tag(world, "FB_F100"))
    truck(*START, 0)
    faces()
    bottles()
    for actor in old_truck:
        actors.destroy_actor(actor)
    marker = spawn(unreal.TargetPoint, "Detalles actualizados", (0, 0, 0), folder="DetallesV3")
    tag(marker, DETAILS)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar los detalles actualizados.")


def upgrade_houses_and_eyes():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, MAP_POLISH):
        return
    house_labels = {house_spec[0] for house_spec in HOUSES}
    for actor in actors.get_all_level_actors():
        folder = str(actor.get_folder_path())
        label = actor.get_actor_label()
        if actor.actor_has_tag(ROOF) or (folder == "FleteBosque/Casas" and label.startswith("Faldon")):
            actors.destroy_actor(actor)
        elif folder == "FleteBosque/Casas" and label in house_labels:
            house_roof(actor)
        elif (folder == "FleteBosque/Cuadrilla" and label.startswith("Ojo")) or (
            folder == "FleteBosque/DetallesV3" and (" - Blanco del ojo" in label or " - Pupila" in label)
        ):
            position = actor.get_actor_location()
            name = min(FACES, key=lambda face: distance(position, V(face[1], face[2], 0)))[0]
            eye_tag = BLINK + name
            if not actor.actor_has_tag(eye_tag):
                tag(actor, *actor.get_editor_property("tags"), eye_tag)
            actor.get_component_by_class(unreal.StaticMeshComponent).set_mobility(unreal.ComponentMobility.MOVABLE)
    marker = tag(spawn(unreal.TargetPoint, "Techos y ojos actualizados", (0, 0, 0), folder="Mision"), MAP_POLISH)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar los techos y ojos actualizados.")


def upgrade_bottles():
    world = editor.get_editor_world()
    updated = []
    for index in range(len(BEER_SPOTS)):
        group = f"FB_Birra_{index}"
        parts = game.get_all_actors_with_tag(world, group)
        label = next((part for part in parts if part.actor_has_tag("FB_Birra")), None)
        if label is None or label.actor_has_tag(BEER_MODEL):
            continue
        position = label.get_actor_location()
        for part in parts:
            if part != label:
                actors.destroy_actor(part)
        bottle_parts(group, position.x, position.y)
        label.set_actor_location(V(position.x, position.y, 93), False, True)
        label.get_component_by_class(unreal.TextRenderComponent).set_world_size(22)
        updated.append((label, list(label.get_editor_property("tags"))))
    for label, previous_tags in updated:
        tag(label, *previous_tags, BEER_MODEL)
    if updated and not levels.save_current_level():
        for label, previous_tags in updated:
            tag(label, *previous_tags)
        raise RuntimeError("Unreal no pudo guardar las botellas actualizadas.")


def upgrade_hands():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, HANDS_UPDATE):
        return
    for part in game.get_all_actors_with_tag(world, HAND):
        actors.destroy_actor(part)
    x, y, z = FACES[0][1:4]
    for side in (-1, 1):
        for name, offset, size in (
            ("Mano", (3, 32*side, -26), (17, 16, 19)),
            ("Pulgar", (9, 27*side, -23), (8, 8, 11)),
        ):
            part = piece(name, (x+offset[0], y+offset[1], z+offset[2]), size, "Piel", "Sphere",
                         moving=True, folder="Cuadrilla")
            tag(part, "FB_Ropa", HAND)
    marker = tag(spawn(unreal.TargetPoint, "Manos actualizadas", (0, 0, 0), folder="Mision"), HANDS_UPDATE)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar las manos actualizadas.")


def upgrade_effects():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, EFFECTS_UPDATE):
        return
    for actor in game.get_all_actors_with_tag(world, EFFECT_PART):
        actors.destroy_actor(actor)
    x, y = START
    pipe = piece("Caño de escape", (x-262, y+69, 34), (14, 14, 53), "Acero", "Cylinder",
                 pitch=90, moving=True, folder="Efectos")
    tag(pipe, EFFECT_PART, "FB_F100")
    tip = piece("Salida del escape", (x-289, y+69, 34), (10, 10, 3), "Goma", "Cylinder",
                pitch=90, moving=True, folder="Efectos")
    tag(tip, EFFECT_PART, "FB_F100", EXHAUST_TIP)
    for label, key, material_name, shape, count in (
        ("Gota de birra", BEER_DROP, "BirraLiquida", "Sphere", 14),
        ("Mancha de birra", BEER_SPLASH, "BirraMojada", "Cylinder", 14),
        ("Humo del escape", EXHAUST_SMOKE, "HumoNegro", "Sphere", 24),
        ("Gota de transpiración", SWEAT_DROP, "Sudor", "Sphere", 10),
    ):
        for index in range(count):
            actor = piece(f"{label} {index+1}", (0, 0, -10000), (1, 1, 1), material_name, shape,
                          moving=True, folder="Efectos")
            actor.set_actor_hidden_in_game(True)
            tag(actor, EFFECT_PART, key)
    marker = tag(spawn(unreal.TargetPoint, "Efectos listos", (0, 0, 0), folder="Mision"), EFFECTS_UPDATE)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar los efectos.")


def upgrade_workshop():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, WORKSHOP_UPDATE):
        return
    for name in (WORKSHOP_PART, OLD_WORKSHOP_UPDATE):
        for actor in game.get_all_actors_with_tag(world, name):
            actors.destroy_actor(actor)

    def build_piece(label, position, size, mat, shape="Cube", **options):
        actor = piece(label, position, size, mat, shape, folder="TallerPeter", **options)
        return tag(actor, WORKSHOP_PART)

    x, y = WORKSHOP_X, WORKSHOP_Y
    build_piece("Entrada al taller", (x, y-300, -2), (1040, 800, 8), "Grava")
    build_piece("Piso del taller", (x, y, 1), (900, 740, 6), "Acero")
    build_piece("Pared del fondo", (x, y+365, 168), (900, 28, 336), "Grava", solid=True)
    build_piece("Techo del taller", (x, y+5, 352), (980, 800, 28), "Noche")
    for side in (-1, 1):
        build_piece("Pared lateral", (x+side*443, y+20, 168), (24, 690, 336),
                    "Grava", solid=True)
        build_piece("Columna del portón", (x+side*439, y-365, 168), (38, 45, 336),
                    "Naranja", solid=True)
        build_piece("Línea de estacionamiento", (x+side*320, y, 5), (12, 570, 4), "Luz")
    build_piece("Frente del taller", (x, y-388, 327), (940, 34, 64), "Noche")
    tag(sign("EL TALLER DE PETER", (x, y-408, 347), 51, -90), WORKSHOP_PART)
    for index, (label, color, _) in enumerate(TRUCK_COLORS):
        can_x, can_y = x + (index-2)*154, y+280
        can = build_piece("Tarro de pintura " + label, (can_x, can_y, 60),
                          (106, 106, 112), color, "Cylinder", solid=True)
        tag(can, WORKSHOP_PART, PAINT_CAN_PREFIX + str(index))
        for height in (13, 111):
            build_piece("Aro metálico", (can_x, can_y, height),
                        (112, 112, 9), "Acero", "Cylinder")
        build_piece("Pintura visible", (can_x, can_y, 116), (89, 89, 5), color, "Cylinder")
        tag(sign(label.upper(), (can_x, can_y-59, 76), 20, -90), WORKSHOP_PART)

    px, py = PETER_X, PETER_Y

    def peter_piece(label, offset, size, mat, shape="Sphere", **options):
        ox, oy, oz = offset
        build_piece("Peter - " + label, (px+ox, py+oy, oz), size, mat, shape, **options)

    for side in (-1, 1):
        peter_piece("zapato", (side*16, -9, 10), (31, 40, 20), "Goma")
        peter_piece("pierna", (side*14, 0, 35), (25, 28, 50), "Azul", "Cube")
        peter_piece("brazo", (side*33, -2, 82), (24, 26, 61), "Piel", roll=side*12)
    peter_piece("campera azul", (0, 0, 79), (60, 43, 67), "Azul")
    peter_piece("cabeza", (0, 0, 133), (52, 46, 62), "Piel")
    for index in range(13):
        angle = math.pi * index / 12
        peter_piece("rulo", (28*math.cos(angle), -3, 135+29*math.sin(angle)),
                    (20, 32, 22), "Noche")
    for side in (-1, 1):
        for z in (118, 130, 145):
            peter_piece("rulo lateral", (side*27, 7, z), (18, 32, 24), "Noche")
        peter_piece("ojo entrecerrado", (side*11, -21, 140), (12, 6, 4), "Goma")
    peter_piece("rulo sobre la frente", (-15, -18, 149), (22, 23, 24), "Noche")
    peter_piece("nariz", (0, -22, 134), (11, 13, 11), "Piel")
    peter_piece("boca abierta", (0, -20, 121), (27, 12, 19), "Noche")
    peter_piece("dientes", (0, -26, 126), (19, 4, 4), "Marfil")
    tag(sign("PETER", (px, py-12, 192), 25, -90), WORKSHOP_PART)
    dialogue = tag(sign(PETER_LINE, (px, py, 282), 19, -90), WORKSHOP_PART, PETER_DIALOGUE)
    dialogue.set_actor_hidden_in_game(True)
    marker = tag(spawn(unreal.TargetPoint, "Taller de Peter listo", (x, y, 0),
                       folder="TallerPeter"), WORKSHOP_UPDATE)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el taller de Peter.")


def upgrade_mud():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, MUD_UPDATE):
        return
    for actor in game.get_all_actors_with_tag(world, MUD_PART):
        actors.destroy_actor(actor)

    def surface(label, pos, size, mat, shape="Cube", **options):
        return tag(piece(label, pos, size, mat, shape, folder="Barro", **options), MUD_PART)

    length = MUD_END - MUD_START
    center = (MUD_START + MUD_END) / 2
    surface("Tramo de barro", (center, MUD_Y, 4), (length, 1100, 4), "Barro")
    for side in (-1, 1):
        surface("Huella profunda", (center, MUD_Y+side*120, 7),
                (length-20, 145, 3), "BarroHundido")
        for index, x in enumerate(MUD_RIDGES):
            surface("Charco", (x-90, MUD_Y+side*(115+index*37), 9),
                    (340, 130+index*24, 2), "AguaTurbia", "Cylinder")
    for x in MUD_RIDGES:
        surface("Lomo de barro", (x, MUD_Y, 7), (125, 1090, 13),
                "Huella", "Sphere")
    for side, yaw in ((-1, 180), (1, 0)):
        x = MUD_START - 260 if side < 0 else MUD_END + 180
        surface("Poste de aviso", (x, MUD_Y-620, 130), (23, 23, 260), "Madera")
        tag(sign("BARRO - DESPACIO", (x+side*13, MUD_Y-620, 265), 39, yaw), MUD_PART)
    marker = tag(spawn(unreal.TargetPoint, "Tramo de barro listo", (center, MUD_Y, 0),
                       folder="Barro"), MUD_UPDATE)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el tramo de barro.")


def upgrade_route():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, ROUTE_UPDATE):
        return
    for name in (ROUTE_PART, OLD_ROUTE_UPDATE, "FB_PuenteRampaV18"):
        for actor in game.get_all_actors_with_tag(world, name):
            actors.destroy_actor(actor)

    def frame(start, end):
        dx, dy = end[0]-start[0], end[1]-start[1]
        length = math.hypot(dx, dy)
        return start, dx/length, dy/length, math.degrees(math.atan2(dy, dx))

    start, ux, uy, yaw = frame(*ROUTE[5:7])

    def at(along, side, height):
        return (start[0]+ux*along-uy*side, start[1]+uy*along+ux*side, height)

    def segment(label, along, side, height, size, mat, **options):
        actor = piece(label, at(along, side, height), size, mat, yaw=yaw,
                      folder="PuenteYRampa", **options)
        return tag(actor, ROUTE_PART)

    def slope(label, a, b, bottom, top, width, mat):
        pitch = math.atan2(top-bottom, b-a)
        thickness = 32
        segment(label, (a+b)/2 + thickness/2*math.sin(pitch), 0,
                (bottom+top)/2 - thickness/2*math.cos(pitch),
                (math.hypot(b-a, top-bottom), width, thickness), mat,
                pitch=math.degrees(pitch), solid=True)

    segment("Arroyo", 1060, 0, 12, (1160, 3700, 8), "AguaArroyo")
    for along, side, span in ((680, -980, 680), (870, 1130, 820), (1210, -1130, 460),
                              (1330, 920, 520), (1460, 1450, 520), (1010, -1490, 470)):
        segment("Corriente del arroyo", along, side, 17, (11, span, 1), "CorrienteArroyo")
    slope("Subida al puente", 190, 490, 0, 66, 1110, "Madera")
    segment("Tablero del puente", 1060, 0, 48, (1140, 1110, 36), "Madera", solid=True)
    slope("Bajada del puente", 1630, 1950, 66, 0, 1110, "Madera")
    for along in range(510, 1630, 58):
        segment("Junta entre tablas", along, 0, 66.5, (4, 1095, 1), "Corteza")
    for side in (-1, 1):
        segment("Baranda", 1060, side*535, 177, (1140, 26, 30), "Madera", solid=True)
        for along in (505, 780, 1060, 1340, 1615):
            segment("Poste del puente", along, side*535, 113, (34, 34, 142), "Madera", solid=True)
        for along in (510, 1610):
            segment("Reflectante del puente", along, side*535, 191, (35, 36, 12), "Luz")

    # La rampa va en la recta siguiente y deja libre el giro después del puente.
    start, ux, uy, yaw = frame(*ROUTE[6:8])
    slope("Entrada a la rampa", 1100, 1450, 0, 48, RAMP_WIDTH, "Grava")
    grade = (RAMP_HEIGHT-48)/(RAMP_END-1450)
    slope("Rampa de salto", 1450, RAMP_END, 48, RAMP_HEIGHT, RAMP_WIDTH, "Grava")
    for along in range(1510, RAMP_END, 105):
        top = 48 + (along-1450)*grade
        for side in (-1, 1):
            segment("Marca de borde de rampa", along, side*490, top+3,
                    (64, 18, 4), "Luz", pitch=math.degrees(math.atan(grade)))
    for side in (-1, 1):
        segment("Poste de rampa", 850, side*630, 126, (22, 22, 252), "Madera")
        for along in (3420, 4100):
            segment("Marcador de aterrizaje", along, side*480, 25, (30, 30, 50), "Naranja")
    tag(sign("RAMPA - TOMÁ IMPULSO", at(835, -630, 264), 39, yaw+180), ROUTE_PART)

    banner = tag(sign("FELICITACIONES", (DROP[0]+400, DROP[1]+230, 555), 90, -90),
                 ROUTE_PART, DESTINATION_BANNER)
    banner.set_actor_hidden_in_game(True)
    marker = tag(spawn(unreal.TargetPoint, "Puente y rampa listos", (*ROUTE[5], 0),
                       folder="PuenteYRampa"), ROUTE_UPDATE)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el puente y la rampa.")


def upgrade_landscape():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, LANDSCAPE_UPDATE):
        return
    for name in (OLD_LANDSCAPE_UPDATE, OLD_LANDSCAPE_PART, LANDSCAPE_PART):
        for actor in game.get_all_actors_with_tag(world, name):
            actors.destroy_actor(actor)

    start = game.get_all_actors_with_tag(world, "FB_Arranque")[0]
    start.set_actor_location(V(*START, 120), False, True)

    scenery = random.Random(218)
    for side in (-1, 1):
        for x in range(-5000, 39000, 4200):
            ridge_x = x + scenery.uniform(-1100, 1100)
            ridge_y = side * scenery.uniform(10700, 14500)
            width = scenery.uniform(4800, 7800)
            height = scenery.uniform(3500, 6900)
            tag(piece("Montaña boscosa", (ridge_x, ridge_y, -800),
                      (width, width*.9, height), scenery.choice(("Pino", "Pasto", "Copa")),
                      "Sphere", folder="Paisaje"), LANDSCAPE_PART)
            tag(piece("Ladera rocosa", (ridge_x+width*.18, ridge_y-side*width*.11, -850),
                      (width*.54, width*.58, height*.79), "Grava", "Sphere",
                      yaw=side*20, folder="Paisaje"), LANDSCAPE_PART)
            for _ in range(3):
                tree_x = x + scenery.uniform(-1200, 1200)
                tree_y = side * scenery.uniform(6500, 9000)
                height = scenery.uniform(550, 960)
                tag(piece("Pino de ladera", (tree_x, tree_y, height*.46),
                          (height*.45, height*.45, height), "Pino", "Cone",
                          folder="Paisaje"), LANDSCAPE_PART)
                tag(piece("Matorral de ladera", (tree_x+200, tree_y-side*210, 26),
                          (145, 116, 78), "Brote", "Sphere", folder="Paisaje"), LANDSCAPE_PART)

    marker = tag(spawn(unreal.TargetPoint, "Paisaje listo", (*START, 0),
                       folder="Paisaje"), LANDSCAPE_UPDATE)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el paisaje.")


def upgrade_highway():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, CHECK_UPDATE):
        return
    for version_tag in (OLD_CHECK_PART, CHECK_PART):
        for actor in game.get_all_actors_with_tag(world, version_tag):
            actors.destroy_actor(actor)

    elevation = 0

    def put(label, pos, size, mat, shape="Cube", **options):
        x, y, z = pos
        return tag(piece(label, (x, y, z+elevation), size, mat, shape,
                         folder="Autopista", **options), CHECK_PART)

    def post(title, pos, size, yaw):
        x, y, z = pos
        return tag(sign(title, (x, y, z+elevation), size, yaw), CHECK_PART)

    heights = (0, 0, HIGHWAY_HEIGHT, HIGHWAY_HEIGHT, 0, 0)
    for index, (a, b) in enumerate(zip(HIGHWAY, HIGHWAY[1:])):
        dx, dy = b[0]-a[0], b[1]-a[1]
        length = math.hypot(dx, dy)
        yaw = math.degrees(math.atan2(dy, dx))
        ux, uy = dx/length, dy/length

        base, top = heights[index:index+2]
        grade = (top-base)/length
        pitch = math.degrees(math.atan(grade))

        def point(along, across, z):
            return (a[0]+along*ux-across*uy, a[1]+along*uy+across*ux,
                    base+along*grade+z)

        put("Tablero elevado de autopista", point(length/2, 0, -22),
            (math.hypot(length, top-base)+190, 1340, 46),
            "Asfalto", yaw=yaw, pitch=pitch, solid=True)
        if base == top == HIGHWAY_HEIGHT:
            for along in range(600, int(length)-300, 1050):
                for side in (-1, 1):
                    put("Pilar de autopista", point(along, side*445, -177),
                        (95, 106, 325), "Grava")
        if max(base, top) > 0:
            for side in (-1, 1):
                put("Protección lateral elevada", point(length/2, side*655, 42),
                    (math.hypot(length, top-base)-140, 29, 76),
                    "Acero", yaw=yaw, pitch=pitch, solid=True)
        for across in (-580, 580):
            put("Línea de borde", point(length/2, across, 9), (length-50, 13, 2),
                "Marfil", yaw=yaw, pitch=pitch)
        for along in range(240, int(length)-180, 330):
            put("Línea de carril", point(along, 0, 9), (155, 15, 2), "Luz", yaw=yaw, pitch=pitch)
        # Despejar solamente vegetación y piedras generadas que invaden el asfalto.
        for actor in actors.get_all_level_actors():
            label = actor.get_actor_label()
            if not label.startswith(("Pino -", "Piedra")):
                continue
            if str(actor.get_folder_path()) not in ("FleteBosque/Arboles", "FleteBosque/Bosque"):
                continue
            center = actor.get_actor_location()
            ox, oy = center.x-a[0], center.y-a[1]
            along, across = ox*ux+oy*uy, -ox*uy+oy*ux
            if -160 <= along <= length+160 and abs(across) <= 830:
                actors.destroy_actor(actor)

    post("DESVÍO A AUTOPISTA", (14800, 3020, 291), 43, 155)
    elevation = HIGHWAY_HEIGHT
    x, y = CHECK_X, CHECK_Y
    for side in (-1, 1):
        put("Guardarraíl del control", (x, y+side*700, 63), (3000, 42, 90),
            "Acero", solid=True)
        for along in range(-1440, 1450, 320):
            put("Soporte de guardarraíl", (x+along, y+side*700, 49),
                (17, 18, 98), "Acero")
    put("Barrera física del control", (x, y, 45), (70, 1420, 90), "Grava", solid=True)
    for across in range(-600, 601, 200):
        put("Marca reflectante de barrera", (x-36, y+across, 58), (3, 100, 31),
            "Naranja")
    for across in (-505, -260, 260, 505):
        put("Cono de control", (x-480, y+across, 31), (46, 46, 59), "Naranja", "Cone")
        put("Banda reflectante del cono", (x-480, y+across, 23),
            (32, 32, 7), "Marfil", "Cylinder")
    post("CONTROL POLICIAL", (x-1050, y+530, 253), 43, 180)
    post("ALTO", (x-61, y+490, 150), 45, 180)

    # Patrullero estacionado dentro de la banquina derecha.
    px, py = x-255, y+480
    put("Patrullero - carrocería", (px, py, 68), (435, 166, 64), "Marfil", solid=True)
    put("Patrullero - capó azul", (px+141, py, 102), (136, 160, 11), "Azul")
    put("Patrullero - techo", (px-20, py, 146), (166, 154, 14), "Marfil")
    put("Patrullero - cabina", (px-20, py, 122), (157, 138, 41), "VidrioF100")
    for side in (-1, 1):
        put("Patrullero - franja azul", (px, py+side*84, 82), (423, 4, 20), "Azul")
        for along in (-135, 135):
            put("Patrullero - cubierta", (px+along, py+side*76, 34), (67, 67, 20),
                "Goma", "Cylinder", roll=90)
            put("Patrullero - llanta", (px+along, py+side*88, 34), (35, 35, 4),
                "Acero", "Cylinder", roll=90)
        put("Patrullero - faro", (px+219, py+side*54, 77), (5, 39, 19), "FaroF100")
        put("Patrullero - luz trasera", (px-219, py+side*54, 77), (5, 30, 19), "FrenoF100")
        post("POLICÍA", (px-22, py+side*87, 91), 17, side*90)
    put("Patrullero - soporte de baliza", (px-15, py, 157), (28, 112, 11), "Goma")
    put("Patrullero - baliza azul", (px-15, py-27, 167), (27, 53, 15), "AzulSirena")
    put("Patrullero - baliza roja", (px-15, py+27, 167), (27, 53, 15), "RojoSirena")

    for label, offset, size, mat, shape in (
        ("Torso", (0, 0, 91), (37, 53, 63), "Azul", "Sphere"),
        ("Cabeza", (-6, 0, 140), (35, 40, 43), "Piel", "Sphere"),
        ("Gorra", (-8, 0, 160), (44, 45, 17), "Noche", "Sphere"),
        ("Visera", (-29, 0, 155), (27, 37, 5), "Noche", "Cube"),
        ("Pierna izquierda", (0, -13, 42), (25, 23, 64), "Noche", "Cube"),
        ("Pierna derecha", (0, 13, 42), (25, 23, 64), "Noche", "Cube"),
        ("Bota izquierda", (-8, -13, 12), (42, 26, 22), "Goma", "Sphere"),
        ("Bota derecha", (-8, 13, 12), (42, 26, 22), "Goma", "Sphere"),
        ("Brazo alzado", (-11, -32, 117), (22, 24, 57), "Azul", "Sphere"),
        ("Palma de alto", (-15, -32, 148), (11, 20, 21), "Piel", "Sphere"),
        ("Brazo derecho", (0, 32, 91), (21, 21, 54), "Azul", "Sphere"),
        ("Chapa", (-19, 13, 109), (3, 9, 9), "Luz", "Cube"),
    ):
        ox, oy, oz = offset
        part = put("Policía - " + label, (x-145+ox, y+326+oy, oz), size,
                   mat, shape, moving=True)
        tag(part, CHECK_PART, CHECK_OFFICER)
    dialogue = post("CONTROL VEHICULAR,\nPRESENTAR VTV.", (x-145, y+326, 295), 31, 180)
    tag(dialogue, CHECK_PART, CHECK_TEXT)
    dialogue.set_actor_hidden_in_game(True)
    tag(spawn(unreal.TargetPoint, "Control policial listo", (x, y, 0), folder="Autopista"),
        CHECK_PART, CHECK_UPDATE)
    if not levels.save_current_level():
        for actor in game.get_all_actors_with_tag(world, CHECK_UPDATE):
            actors.destroy_actor(actor)
        raise RuntimeError("Unreal no pudo guardar el control policial.")


def upgrade_district():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, DISTRICT_READY):
        return
    for actor in game.get_all_actors_with_tag(world, DISTRICT_PART):
        actors.destroy_actor(actor)

    def put(label, position, size, mat, **options):
        return tag(piece(label, position, size, mat, folder="BarrioAutopista",
                         **options), DISTRICT_PART)

    # Las dos filas quedan al sur del tablero elevado, frente al recorrido.
    buildings = (
        (20300, -4820, 3, 880, 720, "BarrioLadrillo", "balcones"),
        (21580, -4870, 5, 790, 810, "BarrioArena", "vertical"),
        (22850, -4700, 4, 980, 690, "BarrioSalvia", "balcones"),
        (24220, -4940, 6, 860, 900, "BarrioGris", "vertical"),
        (25610, -4730, 3, 1020, 700, "BarrioBlanco", "balcones"),
        (26980, -4920, 5, 880, 780, "BarrioLadrillo", "vertical"),
        (21680, -6500, 4, 1130, 810, "BarrioBlanco", "vertical"),
        (24850, -6590, 5, 1120, 930, "BarrioArena", "balcones"),
        (27000, -6440, 4, 1060, 760, "BarrioSalvia", "vertical"),
    )
    for actor in actors.get_all_level_actors():
        if str(actor.get_folder_path()) != "FleteBosque/Arboles":
            continue
        p = actor.get_actor_location()
        if any(abs(p.x-x) < w/2+130 and abs(p.y-y) < d/2+130
               for x, y, _, w, d, _, _ in buildings):
            actors.destroy_actor(actor)

    put("Vereda frente a la autopista", (23640, -4210, 2), (7850, 220, 8), "Grava")
    put("Calle interna del barrio", (23640, -5750, 1), (7850, 460, 6), "Asfalto")

    for x, y, floors, width, depth, base, style in buildings:
        height = floors*295
        front = y+depth/2
        put(f"Edificio de {floors} pisos", (x, y, height/2),
            (width, depth, height), base, solid=True)
        put("Cornisa de azotea", (x, y, height+12), (width+34, depth+34, 24), "Grava")
        put("Entrada del edificio", (x, front+5, 106), (113, 14, 212), "BarrioVidrio")
        for floor in range(floors):
            window_z = 166+floor*295
            bays = (-.34, .34) if floor == 0 else (-.34, 0, .34)
            for bay in bays:
                put("Ventanal frontal", (x+bay*width, front+6, window_z),
                    (width*.20, 14, 122), "BarrioVidrio")
            for side in (-1, 1):
                put("Ventana lateral", (x+side*(width/2+5), y+depth*.12, window_z),
                    (12, depth*.48, 111), "BarrioVidrio")
            if style == "balcones" and floor > 0:
                put("Losa de balcón", (x, front+48, window_z-72),
                    (width*.56, 106, 18), "BarrioBlanco")
                put("Baranda de balcón", (x, front+98, window_z-27),
                    (width*.56, 10, 72), "Acero")
        if style == "vertical":
            for side in (-1, 1):
                put("Franja de fachada", (x+side*width*.19, front+7, height/2),
                    (26, 18, height), "BarrioBlanco")

    marker = tag(spawn(unreal.TargetPoint, "Barrio de la autopista listo",
                       (23640, -5750, 0), folder="BarrioAutopista"), DISTRICT_READY)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el barrio de la autopista.")


def upgrade_cigarette():
    world = editor.get_editor_world()
    if game.get_all_actors_with_tag(world, CIG_UPDATE):
        return
    for actor in game.get_all_actors_with_tag(world, CIG_PART):
        actors.destroy_actor(actor)
    for key, size, mat, shape in (
        ("Papel", (15, 3, 3), "Marfil", "Sphere"),
        ("Filtro", (5, 3, 3), "BirraDorado", "Sphere"),
        ("Brasa", (2.4, 3.2, 3.2), "BrasaCig", "Sphere"),
        ("Encendedor", (6, 3.5, 10), "Azul", "Cube"),
        ("Tapa", (6, 3.5, 3), "Acero", "Cube"),
        ("Llama", (4, 4, 9), "LlamaCig", "Sphere"),
    ):
        actor = piece(key, (0, 0, -10000), size, mat, shape, moving=True, folder="Cigarrillo")
        tag(actor, CIG_PART, CIG_PART+key)
        actor.set_actor_hidden_in_game(True)
    for index in range(36):
        actor = piece(f"Humo blanco {index+1}", (0, 0, -10000), (1, 1, 1),
                      "HumoBlanco", "Sphere", moving=True, folder="Cigarrillo")
        tag(actor, CIG_PART, CIG_SMOKE)
        actor.set_actor_hidden_in_game(True)
    marker = tag(spawn(unreal.TargetPoint, "Cigarrillo listo", (0, 0, 0), folder="Cigarrillo"),
                 CIG_UPDATE)
    if not levels.save_current_level():
        actors.destroy_actor(marker)
        raise RuntimeError("Unreal no pudo guardar el cigarrillo.")


def vector_add(a, b):
    return V(a.x+b.x, a.y+b.y, a.z+b.z)


def vector_sub(a, b):
    return V(a.x-b.x, a.y-b.y, a.z-b.z)


def scaled(a, value):
    return V(a.x*value, a.y*value, a.z*value)


def distance(a, b):
    return math.hypot(a.x-b.x, a.y-b.y)


def attached(actor, parent, socket, location):
    if not actor.attach_to_actor(parent, socket, *attach_rules, False):
        raise RuntimeError("No se pudo fijar una pieza a " + parent.get_name())
    actor.set_actor_relative_location(location, False, True)


def lower_key(name):
    key = unreal.Key()
    key.set_editor_property("key_name", name)
    return key


def start_effect(pool, position, velocity, lifetime, scale):
    effect = next((slot for slot in pool if not slot["lifetime"]), None)
    if effect is not None:
        effect.update(position=position, velocity=velocity, age=0.0, lifetime=lifetime)
        actor = effect["actor"]
        actor.set_actor_scale3d(scale)
        actor.set_actor_location(position, False, True)
        actor.set_actor_hidden_in_game(False)


def stop_effect(effect):
    effect["lifetime"] = 0.0
    effect["actor"].set_actor_hidden_in_game(True)


def beer_impact_position(hit, position):
    if hit is not None:
        try:
            # HitResult.to_tuple() usa el orden de Break Hit Result.
            result = hit.to_tuple()
            impact_point, impact_normal = result[5], result[7]
            return impact_point if impact_normal.z > .45 else None
        except (AttributeError, IndexError, TypeError, RuntimeError, ValueError):
            # En versiones que no exponen esos datos, el piso base del mapa está en Z=0.
            if position.z <= 6:
                return V(position.x, position.y, 0)
            return None
    if position.z <= 0:
        return V(position.x, position.y, 0)
    return None


class Playtest:
    def __init__(self, paint_options):
        self.paint_options = paint_options
        self.world = None
        self.state = None
        self.failed = False
        self.keys = {name: lower_key(name) for name in
                     ("W", "A", "S", "D", "E", "F", "G", "Left", "Right",
                      "SpaceBar", "LeftControl", "RightControl", "LeftShift", "RightShift",
                      "LeftMouseButton", "RightMouseButton")}
        self.blink_rng = random.Random()
        self.effect_rng = random.Random()

    def find(self, world, name):
        return game.get_all_actors_with_tag(world, name)

    def boot(self, world, controller, truck_pawn):
        if self.failed or not self.find(world, READY):
            return None
        if not truck_pawn or not truck_pawn.get_component_by_class(unreal.SkeletalMeshComponent):
            return None
        walker = self.find(world, "FB_Turro")[0]
        camera = self.find(world, "FB_Camara")[0]
        walker.set_editor_property("use_controller_rotation_yaw", False)
        movement = walker.character_movement
        movement.set_editor_property("max_walk_speed", WALK_SPEED)
        movement.set_editor_property("max_walk_speed_crouched", CROUCH_SPEED)
        movement.set_editor_property("crouched_half_height", 54.0)
        movement.set_editor_property("jump_z_velocity", 475.0)
        movement.set_editor_property("orient_rotation_to_movement", False)
        agent = movement.get_editor_property("nav_agent_props")
        agent.set_editor_property("can_crouch", True)
        movement.set_editor_property("nav_agent_props", agent)
        body_mesh = truck_pawn.get_component_by_class(unreal.SkeletalMeshComponent)
        midpoint, bounds, _ = unreal.SystemLibrary.get_component_bounds(body_mesh)
        guess = midpoint.z - bounds.z - truck_pawn.get_actor_location().z
        root_ground = max(-90, min(25, guess))
        original_meshes = truck_pawn.get_components_by_class(unreal.MeshComponent)
        for mesh in original_meshes:
            mesh.set_hidden_in_game(True, False)
            mesh.set_visibility(False, False)

        paint_meshes = []
        for part in self.find(world, "FB_F100"):
            pos = vector_sub(part.get_actor_location(), V(*START, 0))
            pos.z += root_ground
            attached(part, truck_pawn, "", pos)
            mesh = part.get_component_by_class(unreal.StaticMeshComponent)
            original = mesh.get_material(0) if mesh else None
            if original and not part.get_actor_label().startswith("Optica trasera"):
                if original.get_name() == "M_RojoF100":
                    paint_meshes.append((mesh, 0))
                elif original.get_name() == "M_RojoF100Opaco":
                    paint_meshes.append((mesh, 1))
        dialogue = next(iter(self.find(world, PETER_DIALOGUE)), None)
        outfit = []
        arms = {}
        walk_origin = V(*FACES[0][1:4])
        clothes = self.find(world, "FB_Ropa")
        for part in clothes:
            if part.actor_has_tag(HAND):
                continue
            pos = vector_sub(part.get_actor_location(), walk_origin)
            attached(part, walker, "", pos)
            label = part.get_actor_label()
            gait = next((kind for kind in ("Borcego", "Pantalon", "Brazo") if label.startswith(kind)), None)
            outfit.append((part, pos, part.get_actor_rotation(), part.get_actor_scale3d(), gait,
                           part.actor_has_tag(BLINK + "Turro")))
            if gait == "Brazo":
                arms[pos.y > 0] = part
        for hand in self.find(world, HAND):
            location = hand.get_actor_location()
            arm = arms.get(location.y > walk_origin.y)
            if arm is None:
                attached(hand, walker, "", vector_sub(location, walk_origin))
            elif not hand.attach_to_actor(arm, "", *attach_rules, False):
                raise RuntimeError("No se pudo vincular la mano al brazo.")
        eyes = [
            dict(parts=[(part, part.get_actor_scale3d()) for part in self.find(world, BLINK + name)],
                 playable=playable, next=self.blink_rng.uniform(1.2, 4.6), scale=1.0)
            for name, _, _, _, playable, _ in FACES
        ]
        effects = {key: [dict(actor=actor, lifetime=0.0) for actor in self.find(world, key)]
                   for key in (BEER_DROP, BEER_SPLASH, EXHAUST_SMOKE, SWEAT_DROP)}
        for slot in effects[EXHAUST_SMOKE]:
            mesh = slot["actor"].get_component_by_class(unreal.StaticMeshComponent)
            slot["material"] = mesh.create_dynamic_material_instance(0)
        cigarette = {}
        for key in CIG_KEYS:
            part = next(iter(self.find(world, CIG_PART+key)), None)
            if part:
                attached(part, walker, "", V())
                cigarette[key] = part
        smoke = []
        for actor in self.find(world, CIG_SMOKE):
            mesh = actor.get_component_by_class(unreal.StaticMeshComponent)
            smoke.append(dict(actor=actor, lifetime=0.0, material=mesh.create_dynamic_material_instance(0)))
        tailpipe = next(iter(self.find(world, EXHAUST_TIP)), None)
        controller.possess(walker)
        controller.set_control_rotation(R())
        controller.set_view_target_with_blend(camera)
        return dict(truck=truck_pawn, walker=walker, camera=camera, driving=False,
                    pressed=set(), yaw=0.0, pitch=-20.0, camera_focus=0.0,
                    cargo_state={}, bed_z=CARGO_Z+root_ground,
                    held=None, drinking=None, punch=None, hud=0, notice="", notice_time=0,
                    finished=False, outfit=outfit, clothes=clothes, phase=0.0, eyes=eyes,
                    crouch_input=False, crouch_pose=0.0, capsule_drop=0.0, walk_speed=WALK_SPEED,
                    stand_height=walker.capsule_component.get_scaled_capsule_half_height(),
                    health=100, previous_speed=0.0, impact_cooldown=0.0,
                    cigarette=cigarette, cigarette_time=None, puff_index=0,
                    cigarette_smoke=smoke, cigarette_hands=(0.0, 0.0),
                    effects=effects, tailpipe=tailpipe, smoke_timer=0.0, sweat_timer=0.0,
                    liquid_effects_enabled=True,
                    beers={a: self.find(world, f"FB_Birra_{i}")
                           for i in range(len(BEER_SPOTS))
                           for a in self.find(world, f"FB_Birra_{i}")
                           if a.actor_has_tag("FB_Birra")},
                    peter_dialogue=dialogue, peter_time=0.0,
                    paint_meshes=paint_meshes,
                    paint_cans=[(index, can.get_actor_location())
                                for index in range(len(self.paint_options))
                                for can in self.find(world, PAINT_CAN_PREFIX + str(index))],
                    wheels=[(wheel, wheel.actor_has_tag(FRONT_WHEEL_TAG))
                            for wheel in self.find(world, WHEEL_TAG)],
                    wheel_spin=0.0, wheel_steer=0.0,
                    driver=self.find(world, DRIVER_TAG), rope_mode="suelta",
                    rope_fixed=next(iter(self.find(world, ROPE_LEFT)), None),
                    rope_receiver=next(iter(self.find(world, ROPE_RIGHT)), None),
                    rope_hook=next(iter(self.find(world, ROPE_HOOK)), None),
                    rope_links=self.find(world, ROPE_LINK),
                    mud_mesh=body_mesh, dry_damping=body_mesh.get_linear_damping(),
                    in_mud=False, mud_position=None, ramp_along=None,
                    arrived=False, check_active=False, check_step=0.0,
                    check_parts=[(part, part.get_actor_location()) for part in self.find(world, CHECK_OFFICER)],
                    check_text=next(iter(self.find(world, CHECK_TEXT)), None),
                    destination_banner=next(iter(self.find(world, DESTINATION_BANNER)), None),
                    original_meshes=original_meshes)

    def collection(self, world, state):
        for index, name in enumerate(("Heladera", "Caja", "Valija")):
            key = "FB_Carga_" + name
            parts = self.find(world, key)
            center = self.find(world, "FB_CargaCentro_" + name)[0]
            ref = center.get_actor_location()
            height = center.get_actor_scale3d().z * 100
            state["cargo_state"][name] = {
                "parts": [(a, vector_sub(a.get_actor_location(), ref)) for a in parts],
                "center": center, "height": height, "stage": "por cargar", "index": index,
            }

    def say(self, state, message):
        state["notice"] = message
        state["notice_time"] = 2.5
        state["hud"] = 0

    def toggle_truck(self, pc, s):
        truck, walker = s["truck"], s["walker"]
        vehicle_component = getattr(unreal, "ChaosVehicleMovementComponent", None)
        move = truck.get_component_by_class(vehicle_component) if vehicle_component else None
        if s["driving"]:
            vel = truck.get_velocity()
            if math.hypot(vel.x, vel.y) > 100:
                return self.say(s, "Frena para bajarte.")
            location = vector_add(truck.get_actor_location(), scaled(truck.get_actor_right_vector(), 185))
            location.z = max(s["stand_height"]+2, location.z+35)
            walker.set_actor_location(location, False, True)
            pc.possess(walker)
            if game.get_player_pawn(self.world, 0) != walker:
                pc.possess(truck)
                pc.set_view_target_with_blend(s["camera"])
                return self.say(s, "No se pudo bajar. Probá de nuevo con E.")
            s["driving"] = False
            if move:
                move.set_throttle_input(0)
                move.set_handbrake_input(True)
            walker.set_actor_hidden_in_game(False)
            walker.set_actor_enable_collision(True)
            for part in s["clothes"]:
                part.set_actor_hidden_in_game(False)
            for part in s["driver"]:
                part.set_actor_hidden_in_game(True)
            s["yaw"] = truck.get_actor_rotation().yaw + s["yaw"]
            s["pitch"] = -20.0
            pc.set_control_rotation(R(yaw=s["yaw"]))
            pc.set_view_target_with_blend(s["camera"])
            self.say(s, "Bajaste de la F-100.")
        elif s["held"]:
            self.say(s, "Deja la carga en la caja de la camioneta primero.")
        elif distance(truck.get_actor_location(), walker.get_actor_location()) <= BOARD_RADIUS:
            walker.stop_jumping()
            walker.un_crouch()
            s["crouch_input"] = False
            pc.possess(truck)
            if game.get_player_pawn(self.world, 0) != truck:
                pc.possess(walker)
                pc.set_view_target_with_blend(s["camera"])
                return self.say(s, "No se pudo subir. Probá de nuevo con E.")
            s["driving"] = True
            s["punch"] = None
            walker.set_actor_hidden_in_game(True)
            walker.set_actor_enable_collision(False)
            for part in s["clothes"]:
                part.set_actor_hidden_in_game(True)
            for part in s["driver"]:
                part.set_actor_hidden_in_game(False)
            pc.set_control_rotation(R(yaw=truck.get_actor_rotation().yaw))
            pc.set_view_target_with_blend(s["camera"])
            s["yaw"] = 0.0
            s["pitch"] = -18.0
            s["camera_focus"] = 0.0
            if move:
                move.set_handbrake_input(False)
                move.set_sleeping(False)
            self.say(s, "Subiste a la F-100. WASD para manejar.")
        else:
            self.say(s, "Acercate a la F-100 para subir.")

    def nearby_cargo(self, s):
        position = s["walker"].get_actor_location()
        cargo = s["cargo_state"]
        loaded_trip = all(item["stage"] in ("en caja", "entregado", "descargando") for item in cargo.values())
        at_drop = loaded_trip and distance(s["truck"].get_actor_location(), V(*DROP, 0)) < 900
        candidates = [
            (distance(position, item["center"].get_actor_location()), name, item)
            for name, item in cargo.items()
            if item["stage"] in ("por cargar", "caido") or (item["stage"] == "en caja" and at_drop)
        ]
        nearest = min(candidates, default=None, key=lambda entry: entry[0])
        return nearest if nearest and nearest[0] <= 285 else None

    def handle_cargo(self, s, nearest=None):
        if s["driving"]:
            return self.say(s, "Bajate para mover la carga.")
        if s["drinking"] is not None:
            return
        walker = s["walker"]
        truck = s["truck"]
        wp = walker.get_actor_location()
        cargo = s["cargo_state"]
        if s["held"]:
            item = cargo[s["held"]]
            if item["stage"] == "llevando" and distance(wp, truck.get_actor_location()) < 370:
                spots = ((-148, -38), (-101, 41), (-211, 44))
                x, y = spots[item["index"]]
                center = V(x, y, s["bed_z"] + item["height"]/2 + 9)
                for actor, offset in item["parts"]:
                    attached(actor, truck, "", vector_add(center, offset))
                    actor.set_actor_relative_rotation(R(), False, True)
                item["stage"] = "en caja"
                s["held"] = None
                return self.say(s, "Cargado en la caja.")
            if item["stage"] == "descargando" and distance(wp, V(DROP[0]+500, DROP[1]+290, 0)) < 390:
                center = V(DROP[0]+470+95*item["index"], DROP[1]+320, item["height"]/2)
                for actor, offset in item["parts"]:
                    actor.detach_from_actor(*((unreal.DetachmentRule.KEEP_WORLD,)*3))
                    actor.set_actor_location(vector_add(center, offset), False, True)
                    actor.set_actor_rotation(R(), True)
                item["stage"] = "entregado"
                s["held"] = None
                s["finished"] = all(i["stage"] == "entregado" for i in cargo.values())
                return self.say(s, "FLETE COMPLETADO" if s["finished"] else "Objeto entregado.")
            return self.say(s, "Acercate a la camioneta." if item["stage"] == "llevando"
                            else "Lleva el objeto al borde del patio, del lado de la casa.")
        nearest = nearest or self.nearby_cargo(s)
        if not nearest:
            return self.say(s, "Acercate a un objeto. Para descargar, estaciona en ENTREGA.")
        _, name, item = nearest
        if s["rope_mode"] == "en mano":
            return self.say(s, "Enganchá la soga o devolvé el gancho antes de mover carga.")
        if item["stage"] == "en caja" and s["rope_mode"] == "atada":
            return self.say(s, "Desenganchá la soga del lado derecho con E.")
        if item["stage"] in ("por cargar", "caido"):
            item["stage"] = "llevando"
        else:
            item["stage"] = "descargando"
        for actor, offset in item["parts"]:
            attached(actor, walker, "", vector_add(V(76, 0, max(-8, item["height"]/2-48)), offset))
            actor.set_actor_relative_rotation(R(), False, True)
        s["held"] = name
        self.say(s, "Llevando: " + name)

    def drink(self, s, label):
        parts = []
        for part in s["beers"][label]:
            spec = bottle_spec(part)
            if spec is not None:
                parts.append((part, (spec[0]-BEER_GRIP_HEIGHT)*BEER_HELD_SCALE))
        if not parts:
            return self.say(s, "Faltan las piezas de la botella.")
        for part, _ in parts:
            part.set_actor_scale3d(scaled(part.get_actor_scale3d(), BEER_HELD_SCALE))
            attached(part, s["walker"], "", V(32, 40, -30))
        label.set_actor_hidden_in_game(True)
        del s["beers"][label]
        cap = max(parts, key=lambda entry: entry[1])[0]
        s["drinking"] = dict(parts=parts, elapsed=0.0, lift=0.0, cap=cap, drip_timer=0.0)
        self.say(s, "Tomando una birra…")

    def start_cigarette(self, s):
        if (s["driving"] or s["held"] or s["drinking"] is not None
                or s["rope_mode"] == "en mano" or s["cigarette_time"] is not None):
            return
        if len(s["cigarette"]) == len(CIG_KEYS):
            s["cigarette_time"] = 0.0
            s["puff_index"] = 0

    def emit_cigarette_smoke(self, s):
        walker = s["walker"]
        forward = walker.get_actor_forward_vector()
        origin = s["cigarette"]["Filtro"].get_actor_location()
        origin = vector_add(origin, scaled(forward, 12))
        for _ in range(13):
            speed = self.effect_rng.uniform(58, 188)
            velocity = vector_add(scaled(forward, speed),
                                  V(self.effect_rng.uniform(-23, 23), self.effect_rng.uniform(-38, 38),
                                    self.effect_rng.uniform(14, 76)))
            start_effect(s["cigarette_smoke"], origin, velocity,
                         self.effect_rng.uniform(.9, 1.9), V(.08, .08, .08))

    def animate_cigarette(self, s, dt):
        for puff in s["cigarette_smoke"]:
            if not puff["lifetime"]:
                continue
            puff["age"] += dt
            ratio = puff["age"]/puff["lifetime"]
            if ratio >= 1:
                stop_effect(puff)
                continue
            puff["position"] = vector_add(puff["position"], scaled(puff["velocity"], dt))
            puff["actor"].set_actor_location(puff["position"], False, True)
            size = .09 + .48*ratio
            puff["actor"].set_actor_scale3d(V(size, size, size*.84))
            if puff["material"]:
                puff["material"].set_scalar_parameter_value("Opacidad", .43*(1-ratio)**1.3)
        s["cigarette_hands"] = (0.0, 0.0)
        if s["cigarette_time"] is None:
            return
        elapsed = s["cigarette_time"] + dt
        if s["driving"]:
            s["cigarette_time"] = None
            for part in s["cigarette"].values():
                part.set_actor_hidden_in_game(True)
            return
        s["cigarette_time"] = elapsed
        burn = elapsed-CIG_LIGHT_TIME
        height = s["stand_height"]
        mouth_z = (29+height)*(1-.28*s["crouch_pose"])-height+s["capsule_drop"]
        mouth = V(23, 4, mouth_z)
        lift = min(1.0, max(0.0, (elapsed-.12)/.5))
        pocket = V(7, 31, mouth_z-59)
        cigarette = vector_add(pocket, scaled(vector_sub(mouth, pocket), lift))
        lighter_lift = max(0.0, min(1.0, (elapsed-.23)/.65, (CIG_LIGHT_TIME-elapsed)/.28))
        lighter = vector_add(V(9, -31, mouth_z-61), V(34*lighter_lift, 33*lighter_lift, 48*lighter_lift))
        next_puff = s["puff_index"]
        if next_puff < len(CIG_PUFFS):
            until_puff = CIG_PUFFS[next_puff]-burn
            draw = max(0.0, min(1.0, (.43-until_puff)/.20))
        else:
            draw = 0.0
        right_hand = min(lift, max(0.0, (1.07-elapsed)/.25)) if burn < 0 else draw
        if not s["held"] and s["drinking"] is None:
            s["cigarette_hands"] = (right_hand, lighter_lift)
        for key, position, visible in (
            ("Filtro", cigarette, elapsed >= .12),
            ("Papel", vector_add(cigarette, V(8, 0, 0)), elapsed >= .12),
            ("Brasa", vector_add(cigarette, V(15, 0, 0)), elapsed >= 1.12),
            ("Encendedor", lighter, .23 <= elapsed < CIG_LIGHT_TIME),
            ("Tapa", vector_add(lighter, V(0, 0, 5)), .23 <= elapsed < CIG_LIGHT_TIME),
            ("Llama", vector_add(lighter, V(0, 0, 10)), 1.0 <= elapsed < 1.37),
        ):
            part = s["cigarette"][key]
            part.set_actor_relative_location(position, False, True)
            part.set_actor_hidden_in_game(not visible)
        while s["puff_index"] < len(CIG_PUFFS) and burn >= CIG_PUFFS[s["puff_index"]]:
            self.emit_cigarette_smoke(s)
            s["puff_index"] += 1
        if s["puff_index"] == len(CIG_PUFFS):
            for part in s["cigarette"].values():
                part.set_actor_hidden_in_game(True)
            s["cigarette_time"] = None
            s["cigarette_hands"] = (0.0, 0.0)

    def animate_drink(self, s, dt):
        drink = s["drinking"]
        if drink is None:
            return
        drink["elapsed"] += dt
        elapsed = drink["elapsed"]
        if elapsed >= DRINK_DURATION:
            for part, _ in drink["parts"]:
                part.set_actor_hidden_in_game(True)
            s["drinking"] = None
            s["health"] = min(100, s["health"] + 25)
            self.say(s, f"BIRRA tomada. Vida: {s['health']}/100")
            return
        lift = min(1.0, elapsed/.32, (DRINK_DURATION-elapsed)/.26)
        lift = lift*lift*(3-2*lift)
        drink["lift"] = lift
        pitch = 5 + 74*lift
        angle = math.radians(pitch)
        x, y = 32 + 29*lift, 40 - 36*lift
        height = s["stand_height"]
        z = (-30 + 54*lift + height)*(1.0-.28*s["crouch_pose"]) - height + s["capsule_drop"]
        rotation = R(pitch=pitch)
        for part, offset in drink["parts"]:
            part.set_actor_relative_location(V(x-offset*math.sin(angle), y, z+offset*math.cos(angle)), False, True)
            part.set_actor_relative_rotation(rotation, False, True)

    def emit_beer_spill(self, s, dt):
        drink = s["drinking"]
        if drink is None or drink["lift"] <= .92:
            return
        drink["drip_timer"] -= dt
        if drink["drip_timer"] <= 0:
            forward = s["walker"].get_actor_forward_vector()
            mouth = vector_add(drink["cap"].get_actor_location(), V(7*forward.x, 7*forward.y, -3))
            velocity = V(33*forward.x+self.effect_rng.uniform(-8, 8),
                         33*forward.y+self.effect_rng.uniform(-8, 8), -36)
            start_effect(s["effects"][BEER_DROP], mouth, velocity, .90, V(.05, .05, .13))
            drink["drip_timer"] = .055

    def emit_sweat(self, s, dt):
        if not s["held"]:
            s["sweat_timer"] = 0.0
            return
        s["sweat_timer"] -= dt
        if s["sweat_timer"] > 0:
            return
        walker = s["walker"]
        front, right = walker.get_actor_forward_vector(), walker.get_actor_right_vector()
        side = self.effect_rng.choice((-1, 1))
        compression = 1.0-.28*s["crouch_pose"]
        height = (50+s["stand_height"])*compression-s["stand_height"]+s["capsule_drop"]
        cheek = vector_add(walker.get_actor_location(), V(24*front.x+15*side*right.x,
                                                        24*front.y+15*side*right.y, height))
        velocity = V(14*front.x+25*side*right.x, 14*front.y+25*side*right.y, -21)
        start_effect(s["effects"][SWEAT_DROP], cheek, velocity, .85, V(.045, .045, .085))
        s["sweat_timer"] = .20 if s["held"] == "Heladera" else .35

    def animate_liquids(self, s, dt):
        channel = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
        debug = unreal.DrawDebugTrace.NONE
        walker = s["walker"]
        for key in (BEER_DROP, SWEAT_DROP):
            for effect in s["effects"][key]:
                if not effect["lifetime"]:
                    continue
                effect["age"] += dt
                previous = effect["position"]
                velocity = effect["velocity"]
                position = vector_add(previous, V(velocity.x*dt, velocity.y*dt,
                                                  velocity.z*dt-490*dt*dt))
                hit = unreal.SystemLibrary.line_trace_single(walker, previous, position,
                                                             channel, False, [walker], debug)
                if hit is not None or position.z <= 0:
                    if key == BEER_DROP:
                        ground = beer_impact_position(hit, position)
                        if ground is not None:
                            start_effect(s["effects"][BEER_SPLASH], vector_add(ground, V(0, 0, 1.3)),
                                         V(), 3.8, V(.09, .075, .012))
                    stop_effect(effect)
                elif effect["age"] >= effect["lifetime"]:
                    stop_effect(effect)
                else:
                    effect["position"] = position
                    effect["velocity"] = V(velocity.x, velocity.y, velocity.z-980*dt)
                    effect["actor"].set_actor_location(position, False, True)
        for effect in s["effects"][BEER_SPLASH]:
            if not effect["lifetime"]:
                continue
            effect["age"] += dt
            ratio = effect["age"] / effect["lifetime"]
            if ratio >= 1:
                stop_effect(effect)
            else:
                spread = min(1.0, effect["age"]*7) * min(1.0, (1-ratio)*4)
                effect["actor"].set_actor_scale3d(V(.09+.13*spread, .075+.09*spread, .012))

    def update_liquid_effects(self, s, dt):
        if not s["liquid_effects_enabled"]:
            return
        try:
            self.emit_beer_spill(s, dt)
            self.emit_sweat(s, dt)
            self.animate_liquids(s, dt)
        except Exception:
            s["liquid_effects_enabled"] = False
            unreal.log_warning("FleteBosque PIE - efectos de líquido:\n" + traceback.format_exc())
            for key in (BEER_DROP, BEER_SPLASH, SWEAT_DROP):
                for effect in s["effects"][key]:
                    if effect["lifetime"]:
                        try:
                            stop_effect(effect)
                        except (AttributeError, RuntimeError, TypeError):
                            unreal.log_warning("FleteBosque PIE - no se pudo ocultar una gota.")

    def animate_smoke(self, s, dt):
        truck = s["truck"]
        velocity = truck.get_velocity()
        speed = math.hypot(velocity.x, velocity.y)
        pool = s["effects"][EXHAUST_SMOKE]
        if speed > 60 and s["tailpipe"] is not None:
            s["smoke_timer"] -= dt
            if s["smoke_timer"] <= 0:
                front = truck.get_actor_forward_vector()
                outlet = vector_add(s["tailpipe"].get_actor_location(), scaled(front, -6))
                drift = V(-102*front.x+self.effect_rng.uniform(-20, 20),
                          -102*front.y+self.effect_rng.uniform(-20, 20), self.effect_rng.uniform(18, 32))
                start_effect(pool, outlet, drift, 1.35, V(.12, .12, .10))
                s["smoke_timer"] += .13 - .075*min(1.0, speed/2100)
                s["smoke_timer"] = max(0.0, s["smoke_timer"])
        else:
            s["smoke_timer"] = 0.0
        for effect in pool:
            if not effect["lifetime"]:
                continue
            effect["age"] += dt
            ratio = effect["age"]/effect["lifetime"]
            if ratio >= 1:
                stop_effect(effect)
                continue
            actor = effect["actor"]
            position = vector_add(effect["position"], scaled(effect["velocity"], dt))
            effect["position"] = position
            width = .12 + .61*ratio
            actor.set_actor_location(position, False, True)
            actor.set_actor_scale3d(V(width*1.22, width, width*.83))
            if effect["material"] is not None:
                effect["material"].set_scalar_parameter_value("Opacidad", .75*(1-ratio)**1.5)

    def push_cargo(self, s):
        walker = s["walker"]
        position = walker.get_actor_location()
        forward = walker.get_actor_forward_vector()
        closest = PUNCH_REACH
        target = None
        for name in ("Caja", "Valija"):
            item = s["cargo_state"].get(name)
            if not item or item["stage"] != "por cargar":
                continue
            center = item["center"].get_actor_location()
            delta = vector_sub(center, position)
            reach = math.hypot(delta.x, delta.y)
            ahead = delta.x*forward.x + delta.y*forward.y
            if 0 < reach <= closest and ahead >= .75*reach and abs(delta.z) <= 105:
                target = name, item, center
                closest = reach
        if target is None:
            return

        name, item, center = target
        destination = vector_add(center, V(68*forward.x, 68*forward.y, 0))
        start = V(position.x, position.y, center.z)
        size = item["center"].get_actor_scale3d()
        half_size = V(size.x*50, size.y*50, max(1, size.z*50-2))
        ignored = [walker, *(actor for actor, _ in item["parts"])]
        channel = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
        debug = unreal.DrawDebugTrace.NONE
        if unreal.SystemLibrary.line_trace_single(walker, start, center, channel, False, ignored, debug):
            return
        if unreal.SystemLibrary.box_trace_single(walker, center, destination, half_size, R(),
                                                 channel, False, ignored, debug):
            return
        for actor, offset in item["parts"]:
            actor.set_actor_location(vector_add(destination, offset), False, True)
        self.say(s, "Empujaste la " + name.lower() + ".")

    def animate_punch(self, s, dt):
        punch = s["punch"]
        if punch is None:
            return
        if s["held"] or s["drinking"] is not None:
            s["punch"] = None
            return
        previous = punch["elapsed"]
        elapsed = previous + dt
        if previous < PUNCH_PEAK <= elapsed:
            self.push_cargo(s)
        if elapsed >= PUNCH_DURATION:
            s["punch"] = None
            return
        reach = min(elapsed/PUNCH_PEAK, (PUNCH_DURATION-elapsed)/(PUNCH_DURATION-PUNCH_PEAK))
        punch["elapsed"] = elapsed
        punch["reach"] = reach*reach*(3-2*reach)

    def in_workshop(self, s):
        position = s["truck"].get_actor_location()
        return abs(position.x-WORKSHOP_X) <= 220 and abs(position.y-WORKSHOP_Y) <= 115

    def paint_truck(self, s, color_index):
        if not s["paint_meshes"]:
            self.say(s, "No se encontraron piezas de carrocería para pintar.")
            return
        label, materials = self.paint_options[color_index]
        for mesh, finish in s["paint_meshes"]:
            mesh.set_material(0, materials[finish])
        self.say(s, "Peter pintó la F-100 de " + label.lower() + ".")

    def update_peter(self, s, dt):
        dialogue = s["peter_dialogue"]
        if not dialogue or s["peter_time"] <= 0:
            return
        s["peter_time"] -= dt
        if s["peter_time"] <= 0:
            dialogue.set_actor_hidden_in_game(True)
            return
        eye = s["camera"].get_actor_location()
        angle = math.degrees(math.atan2(eye.y-PETER_Y, eye.x-PETER_X))
        dialogue.set_actor_rotation(R(yaw=angle), True)

    def rope_action(self, s, position):
        fixed, receiver = s["rope_fixed"], s["rope_receiver"]
        if not fixed or not receiver:
            return None
        mode = s["rope_mode"]
        near_fixed = distance(position, fixed.get_actor_location()) <= 115
        near_receiver = distance(position, receiver.get_actor_location()) <= 115
        if mode == "en mano":
            if near_receiver:
                return "enganchar soga"
            if near_fixed:
                return "devolver gancho"
            return "llevar gancho al otro lado"
        if mode == "atada" and near_receiver:
            return "soltar soga"
        if mode == "suelta" and near_fixed:
            return "agarrar gancho"
        return None

    def use_rope(self, s, action):
        if action == "agarrar gancho":
            s["rope_mode"] = "en mano"
            self.say(s, "Rodeá la caja y apretá E en la argolla del otro lado.")
        elif action == "enganchar soga":
            s["rope_mode"] = "atada"
            self.say(s, "Soga enganchada. Carga asegurada.")
        elif action == "soltar soga":
            s["rope_mode"] = "suelta"
            self.say(s, "Soga desenganchada. El gancho volvió al lado fijo.")
        elif action == "devolver gancho":
            s["rope_mode"] = "suelta"
            self.say(s, "Gancho guardado.")

    def update_rope(self, s):
        fixed, receiver, hook = s["rope_fixed"], s["rope_receiver"], s["rope_hook"]
        if not fixed or not receiver or not hook:
            return
        start = fixed.get_actor_location()
        right = s["truck"].get_actor_right_vector()
        mode = s["rope_mode"]
        points = [start]
        if mode == "atada":
            items = [item for item in s["cargo_state"].values() if item["stage"] == "en caja"]
            for item in items:
                center = item["center"].get_actor_location()
                top = vector_add(center, V(0, 0, item["height"]/2+4))
                points.append(top)
            points[1:] = sorted(points[1:], key=lambda p: (p.x-start.x)*right.x + (p.y-start.y)*right.y)
            end = receiver.get_actor_location()
        elif mode == "en mano":
            walker = s["walker"]
            end = vector_add(walker.get_actor_location(), scaled(walker.get_actor_forward_vector(), 36))
            end.z -= 36
        else:
            end = vector_add(vector_add(start, scaled(right, -9)), V(0, 0, -24))
        points.append(end)
        hook.set_actor_location(end, False, True)
        for index, link in enumerate(s["rope_links"]):
            visible = index+1 < len(points)
            link.set_actor_hidden_in_game(not visible)
            if visible:
                a, b = points[index:index+2]
                delta = vector_sub(b, a)
                horizontal = math.hypot(delta.x, delta.y)
                link.set_actor_location(scaled(vector_add(a, b), .5), False, True)
                link.set_actor_rotation(R(yaw=math.degrees(math.atan2(delta.y, delta.x)),
                                          pitch=math.degrees(math.atan2(delta.z, horizontal))), True)
                link.set_actor_scale3d(V(max(.01, math.hypot(horizontal, delta.z)/100), .032, .032))

    def interaction_target(self, s):
        if s["driving"]:
            return "bajar", None
        if s["drinking"] is not None:
            return "tomando birra", None
        if s["held"]:
            return "dejar carga", None
        position = s["walker"].get_actor_location()
        closest_can = min(s["paint_cans"], default=None,
                          key=lambda can: distance(position, can[1]))
        if closest_can and distance(position, closest_can[1]) <= PAINT_REACH:
            return "pintar la F-100", closest_can[0]
        rope_action = self.rope_action(s, position)
        if rope_action:
            return rope_action, None
        if s["peter_dialogue"] and distance(position, V(PETER_X, PETER_Y, 0)) <= 220:
            return "hablar con Peter", None
        beer = min(s["beers"], default=None, key=lambda a: distance(position, a.get_actor_location()))
        if beer is not None and distance(position, beer.get_actor_location()) <= BEER_RADIUS:
            return "agarrar birra", beer
        cargo = self.nearby_cargo(s)
        truck_distance = distance(position, s["truck"].get_actor_location())
        if cargo and cargo[0] <= truck_distance:
            return "agarrar carga", cargo
        if truck_distance <= BOARD_RADIUS:
            return "subir a la F-100", None
        return None, None

    def interact(self, pc, s):
        action, target = self.interaction_target(s)
        if action in ("subir a la F-100", "bajar"):
            self.toggle_truck(pc, s)
        elif action in ("agarrar gancho", "enganchar soga", "soltar soga", "devolver gancho"):
            self.use_rope(s, action)
        elif action == "hablar con Peter":
            s["peter_time"] = 8.0
            s["peter_dialogue"].set_actor_hidden_in_game(False)
            self.say(s, "Tocá E junto al tarro del color que quieras para la F-100.")
        elif action == "pintar la F-100":
            self.paint_truck(s, target)
        elif action == "agarrar birra":
            self.drink(s, target)
        elif action in ("agarrar carga", "dejar carga"):
            self.handle_cargo(s, target)
        elif action is None:
            self.say(s, "Acercate a la F-100, a una birra o a la carga.")

    def update_walk_input(self, s, pressed, previous):
        walker = s["walker"]
        crouch = "LeftControl" in pressed or "RightControl" in pressed
        if crouch != s["crouch_input"]:
            if crouch:
                walker.crouch()
            else:
                walker.un_crouch()
            s["crouch_input"] = crouch
        normal_speed = CARRY_SPEEDS.get(s["held"], WALK_SPEED)
        sprint = not crouch and not s["held"] and ("LeftShift" in pressed or "RightShift" in pressed)
        speed = RUN_SPEED if sprint else normal_speed
        if speed != s["walk_speed"]:
            movement = walker.character_movement
            movement.set_editor_property("max_walk_speed", speed)
            movement.set_editor_property("max_walk_speed_crouched", CROUCH_SPEED*normal_speed/WALK_SPEED)
            s["walk_speed"] = speed
        if "SpaceBar" in pressed and "SpaceBar" not in previous and not crouch:
            walker.jump()
        elif "SpaceBar" in previous and "SpaceBar" not in pressed:
            walker.stop_jumping()

    def spill_cargo(self, s, speed, jump_velocity=None):
        if s["rope_mode"] == "atada":
            return
        fallen = []
        for name, item in s["cargo_state"].items():
            if item["stage"] != "en caja":
                continue
            origin = item["center"].get_actor_location()
            ground = item["height"]/2+9
            duration = .58
            if jump_velocity is None:
                position = s["truck"].get_actor_location()
                side = 1 if position.y <= MUD_Y else -1
                landing = V(origin.x + min(230, speed*.25), position.y+side*240, ground)
            else:
                side = -1 if len(fallen) % 2 else 1
                sideways = side*(175+45*len(fallen))
                upward = max(0, jump_velocity.z)*.7
                duration = (upward + math.sqrt(upward**2 + 1960*max(0, origin.z-ground)))/980
                duration = max(.58, duration)
                landing = V(origin.x + jump_velocity.x*duration*.48 - jump_velocity.y/speed*sideways,
                            origin.y + jump_velocity.y*duration*.48 + jump_velocity.x/speed*sideways,
                            ground)
            for actor, _ in item["parts"]:
                actor.detach_from_actor(*((unreal.DetachmentRule.KEEP_WORLD,)*3))
                actor.set_actor_rotation(R(), True)
            item["stage"] = "cayendo"
            item["fall"] = dict(origin=origin, landing=landing, elapsed=0.0,
                                duration=duration, arc=200 if jump_velocity is None else 490*duration**2)
            fallen.append(name)
            if jump_velocity is None:
                break
        if fallen:
            self.say(s, f"Carga caída: {', '.join(fallen)}. Frená y bajate para volver a cargar.")

    def update_ramp(self, s):
        start, end = ROUTE[6:8]
        dx, dy = end[0]-start[0], end[1]-start[1]
        length = math.hypot(dx, dy)
        ux, uy = dx/length, dy/length
        truck = s["truck"]
        position = truck.get_actor_location()
        x, y = position.x-start[0], position.y-start[1]
        along = x*ux + y*uy
        previous = s["ramp_along"]
        s["ramp_along"] = along
        if not s["driving"] or previous is None or not previous < RAMP_END <= along:
            return
        if abs(y*ux-x*uy) > RAMP_WIDTH/2 or position.z < RAMP_HEIGHT-80:
            return
        velocity = truck.get_velocity()
        if velocity.x*ux+velocity.y*uy > 100:
            self.spill_cargo(s, math.hypot(velocity.x, velocity.y), velocity)

    def update_mud(self, s, dt):
        for item in s["cargo_state"].values():
            if item["stage"] != "cayendo":
                continue
            fall = item["fall"]
            fall["elapsed"] += dt
            alpha = min(1.0, fall["elapsed"]/fall["duration"])
            center = vector_add(fall["origin"], scaled(vector_sub(fall["landing"], fall["origin"]), alpha))
            center.z += fall["arc"]*alpha*(1-alpha)
            for actor, offset in item["parts"]:
                actor.set_actor_location(vector_add(center, offset), False, True)
            if alpha >= 1:
                item["stage"] = "caido"
                del item["fall"]

        truck = s["truck"]
        position = truck.get_actor_location()
        inside = MUD_START <= position.x <= MUD_END and abs(position.y-MUD_Y) <= 550
        previous = s["mud_position"]
        s["mud_position"] = position
        if inside != s["in_mud"]:
            s["in_mud"] = inside
            damping = s["dry_damping"] + (2.15 if inside else 0)
            s["mud_mesh"].set_linear_damping(damping)
        if not (inside and s["driving"] and previous):
            return
        velocity = truck.get_velocity()
        speed = math.hypot(velocity.x, velocity.y)
        if speed < 315 and s["previous_speed"] < 380:
            return
        if any(previous.x < ridge <= position.x or position.x <= ridge < previous.x
               for ridge in MUD_RIDGES):
            self.spill_cargo(s, speed)

    def update_damage(self, s, dt):
        s["impact_cooldown"] = max(0.0, s["impact_cooldown"] - dt)
        velocity = s["truck"].get_velocity()
        speed = math.hypot(velocity.x, velocity.y)
        lost_speed = s["previous_speed"] - speed
        if s["driving"] and not s["in_mud"] and dt <= .09 and lost_speed > 440 and not s["impact_cooldown"]:
            damage = min(35, max(10, round(lost_speed / 36)))
            s["health"] = max(0, s["health"] - damage)
            s["impact_cooldown"] = .7
            self.say(s, f"Impacto fuerte. -{damage} de vida.")
        s["previous_speed"] = speed

    def animate_walk(self, s, dt):
        walker = s["walker"]
        velocity = walker.get_velocity()
        speed = math.hypot(velocity.x, velocity.y)
        weight = 0.0 if walker.character_movement.is_falling() else min(1.0, speed / 335.0)
        run = max(0.0, min(1.0, (speed-WALK_SPEED)/(RUN_SPEED-WALK_SPEED)))
        s["phase"] = (s["phase"] + speed * dt * math.tau / 195.0) % math.tau
        previous_pose = s["crouch_pose"]
        height = s["stand_height"]
        drop = height - walker.capsule_component.get_scaled_capsule_half_height()
        target = float(drop > .1)
        pose = previous_pose + max(-12*dt, min(12*dt, target-previous_pose))
        compression = 1.0 - .28*pose
        pose_changed = pose != previous_pose
        drink = s["drinking"]
        punch = s["punch"]
        for actor, origin, angle, scale, gait, eye in s["outfit"]:
            y, yaw = origin.y, angle.yaw
            if gait:
                step = math.sin(s["phase"]) * weight * (-1 if origin.y < 0 else 1)
                if gait == "Brazo":
                    swing, lift, tilt = -(13+6*run)*step, 0, -(26+13*run)*step
                    if drink is not None and origin.y > 0:
                        reach = drink["lift"]
                        swing = swing*(1-reach) + 29*reach
                        lift = 12*reach
                        tilt = tilt*(1-reach) + 76*reach
                        y -= 10*reach
                        yaw -= 45*reach
                    elif s["cigarette_hands"][0 if origin.y > 0 else 1] > 0:
                        reach = s["cigarette_hands"][0 if origin.y > 0 else 1]
                        swing = swing*(1-reach) + 26*reach
                        lift = 13*reach
                        tilt = tilt*(1-reach) + 74*reach
                        side = 1 if origin.y > 0 else -1
                        y -= side*16*reach
                        yaw -= side*40*reach
                    elif punch is not None and origin.y > 0:
                        reach = punch["reach"]
                        swing = swing*(1-reach) + 39*reach
                        lift = 19*reach
                        tilt = tilt*(1-reach) + 84*reach
                        y -= 5*reach
                        yaw -= 16*reach
                else:
                    swing = (21+5*run)*step
                    lift, tilt = max(0.0, step)*(11+5*run), (17+7*run)*step
                actor.set_actor_relative_rotation(R(pitch=angle.pitch+tilt, yaw=yaw,
                                                    roll=angle.roll), False, True)
            else:
                swing, lift = 0, 0
            if gait or pose_changed or drop != s["capsule_drop"]:
                z = (origin.z+lift+height)*compression - height + drop
                actor.set_actor_relative_location(V(origin.x+swing, y, z), False, True)
            if pose_changed and not eye:
                actor.set_actor_scale3d(V(scale.x, scale.y, scale.z*compression))
        s["crouch_pose"], s["capsule_drop"] = pose, drop

    def animate_eyes(self, s, dt):
        duration = .17
        for group in s["eyes"]:
            group["next"] -= dt
            elapsed = -group["next"]
            aperture = 1.0
            if elapsed >= duration:
                group["next"] = self.blink_rng.uniform(2.5, 5.4)
            elif elapsed > 0:
                aperture -= .94*math.sin(math.pi*elapsed/duration)
            compression = 1.0 - .28*s["crouch_pose"] if group["playable"] else 1.0
            factor = aperture*compression
            if factor != group["scale"]:
                for actor, scale in group["parts"]:
                    actor.set_actor_scale3d(V(scale.x, scale.y, scale.z*factor))
                group["scale"] = factor

    def update_view(self, controller, s, pressed, dt):
        mouse_x, mouse_y = controller.get_input_mouse_delta()
        keyboard_turn = int("Right" in pressed) - int("Left" in pressed)
        yaw_delta = mouse_x*MOUSE_SENSITIVITY + keyboard_turn*100*dt
        s["yaw"] = (s["yaw"] + yaw_delta) % 360
        s["pitch"] = max(-65.0, min(12.0, s["pitch"] + mouse_y*MOUSE_SENSITIVITY))

        vehicle = s["driving"]
        orbiting = not vehicle and "RightMouseButton" in pressed
        actor = s["truck"] if vehicle else s["walker"]
        view_yaw = s["yaw"] + (actor.get_actor_rotation().yaw if vehicle else 0)
        yaw = math.radians(view_yaw)
        forward = V(math.cos(yaw), math.sin(yaw), 0)
        right = V(-math.sin(yaw), math.cos(yaw), 0)
        if not vehicle:
            x = int("W" in pressed) - int("S" in pressed)
            y = int("D" in pressed) - int("A" in pressed)
            if not orbiting and (yaw_delta or x or y):
                actor.set_actor_rotation(R(yaw=view_yaw), True)
            if x or y:
                actor.add_movement_input(forward, x, False)
                actor.add_movement_input(right, y, False)

        pitch = math.radians(s["pitch"])
        focus = s["camera_focus"]
        focus += (float(orbiting) - focus) * min(1.0, 8*dt)
        s["camera_focus"] = focus
        arm = 660 if vehicle else 380 - 140*focus
        height = 155 if vehicle else 65 - 13*s["crouch_pose"] - 18*focus
        pivot = vector_add(actor.get_actor_location(), V(0, 0, height))
        direction = vector_add(scaled(forward, math.cos(pitch)), V(0, 0, math.sin(pitch)))
        eye = vector_add(pivot, scaled(direction, -arm))
        eye.z = max(45.0, eye.z)
        aim_pitch = math.degrees(math.atan2(pivot.z-eye.z, distance(pivot, eye)))
        s["camera"].set_actor_location(eye, False, True)
        s["camera"].set_actor_rotation(R(pitch=aim_pitch, yaw=view_yaw), True)

    def animate_wheels(self, s, dt):
        truck = s["truck"]
        velocity = truck.get_velocity()
        forward = truck.get_actor_forward_vector()
        speed = velocity.x*forward.x + velocity.y*forward.y + velocity.z*forward.z
        if abs(speed) >= 2:
            s["wheel_spin"] = (s["wheel_spin"] - math.degrees(speed*dt/WHEEL_RADIUS)) % 360
        keys = s["pressed"]
        direction = int("D" in keys) - int("A" in keys) if s["driving"] else 0
        target = direction*26
        s["wheel_steer"] += (target-s["wheel_steer"]) * min(1.0, 12*dt)
        for wheel, front in s["wheels"]:
            wheel.set_actor_relative_rotation(
                R(pitch=s["wheel_spin"], yaw=s["wheel_steer"] if front else 0, roll=90),
                False, True)

    def update_checkpoint(self, s, dt):
        text = s["check_text"]
        if not text:
            return
        vehicle = s["truck"].get_actor_location()
        approaching = (CHECK_X-1550 <= vehicle.x <= CHECK_X+1300
                       and abs(vehicle.y-CHECK_Y) < 675
                       and vehicle.z >= HIGHWAY_HEIGHT-60)
        if approaching != s["check_active"]:
            s["check_active"] = approaching
            text.set_actor_hidden_in_game(not approaching)
            if approaching:
                self.say(s, "CONTROL VEHICULAR, PRESENTAR VTV. Paso cerrado.")
        target = 1.0 if approaching else 0.0
        previous = s["check_step"]
        step = previous + max(-dt*1.7, min(dt*1.7, target-previous))
        s["check_step"] = step
        if step != previous:
            for part, home in s["check_parts"]:
                part.set_actor_location(V(home.x, home.y-326*step, home.z), False, True)
            text.set_actor_location(V(CHECK_X-145, CHECK_Y+326*(1-step), HIGHWAY_HEIGHT+295), False, True)
        if approaching:
            eye = s["camera"].get_actor_location()
            pos = text.get_actor_location()
            text.set_actor_rotation(R(yaw=math.degrees(math.atan2(eye.y-pos.y, eye.x-pos.x))), True)

    def update_destination(self, s):
        if not s["arrived"]:
            if distance(s["truck"].get_actor_location(), V(*DROP, 0)) > 550:
                return
            if not all(item["stage"] in ("en caja", "descargando", "entregado")
                       for item in s["cargo_state"].values()):
                return
            s["arrived"] = True
            if s["destination_banner"]:
                s["destination_banner"].set_actor_hidden_in_game(False)
            self.say(s, "¡FELICITACIONES! Llegaste a destino con toda la carga.")

        banner = s["destination_banner"]
        if banner:
            eye = s["camera"].get_actor_location()
            offset = vector_sub(eye, banner.get_actor_location())
            yaw = math.degrees(math.atan2(offset.y, offset.x))
            banner.set_actor_rotation(R(yaw=yaw), True)

    def hud(self, pc, s, dt):
        s["hud"] -= dt
        s["notice_time"] -= dt
        if s["hud"] > 0:
            return
        s["hud"] = .10
        cargo = s["cargo_state"]
        picked = sum(item["stage"] in ("en caja", "descargando", "entregado") for item in cargo.values())
        fallen = [name for name, item in cargo.items() if item["stage"] in ("cayendo", "caido")]
        delivered = sum(item["stage"] == "entregado" for item in cargo.values())
        vehicle = s["truck"].get_actor_location()
        if s["finished"]:
            objective = "¡FELICITACIONES!   |   FLETE COMPLETADO   |   3/3 entregados"
        elif fallen:
            objective = f"RECUPERÁ LA CARGA   |   {', '.join(fallen)}   |   {picked}/3 cargados"
        elif picked < 3:
            meters = round(distance(vehicle, V(*PARKING, 0)) / 100)
            objective = f"01 CARGA   |   {picked}/3 cargados   |   casa a {meters} m"
        else:
            meters = round(distance(vehicle, V(*DROP, 0)) / 100)
            objective = f"02 ENTREGA   |   {delivered}/3 entregados   |   patio a {meters} m"
        if s["driving"]:
            controls = "WASD conducir | Mouse camara | E bajar (frenado)"
            if s["in_mud"]:
                controls += " | BARRO: cruzá despacio"
            elif self.in_workshop(s):
                controls += " | Frená y bajá para elegir pintura"
            elif distance(vehicle, V(WORKSHOP_X, WORKSHOP_Y, 0)) < 1300:
                controls += " | Estacioná entre las líneas del taller"
        else:
            action, target = self.interaction_target(s)
            if action == "agarrar carga":
                action = "agarrar " + target[1].lower()
            if action == "pintar la F-100":
                action = "pintar de " + self.paint_options[target][0].lower()
            action_hint = "Tomando birra…" if action == "tomando birra" else "E " + (action or "interactuar")
            controls = ("WASD caminar | Shift correr | Espacio saltar | Ctrl agacharse\n"
                        "Clic izq. empujar | F fumar | G carga | " + action_hint)
        notice = ("\n" + s["notice"]) if s["notice_time"] > 0 else ""
        unreal.SystemLibrary.print_string(pc, objective+f"   |   VIDA {s['health']}/100"+"\n"+controls+notice, True, False,
                                         unreal.LinearColor(1, .84, .54, 1), .22, "FB_HUD")

    def tick(self, dt):
        world = editor.get_game_world()
        if world != self.world:
            self.world, self.state, self.failed = world, None, False
        if not world or self.failed or MAP.rsplit("/",1)[1] not in world.get_name():
            return
        try:
            pc = game.get_player_controller(world, 0)
            if not pc:
                return
            if self.state is None:
                self.state = self.boot(world, pc, game.get_player_pawn(world, 0))
                if self.state is None:
                    return
                self.collection(world, self.state)
            s = self.state
            pressed = {name for name, key in self.keys.items() if pc.is_input_key_down(key)}
            previous = s["pressed"]
            edge = pressed - previous
            s["pressed"] = pressed
            if "E" in edge:
                self.interact(pc, s)
            elif "F" in edge:
                self.start_cigarette(s)
            elif "G" in edge:
                self.handle_cargo(s)
            self.animate_cigarette(s, dt)
            if not s["driving"]:
                if ("LeftMouseButton" in edge and s["punch"] is None
                    and not s["held"] and s["drinking"] is None):
                    s["punch"] = dict(elapsed=0.0, reach=0.0)
                self.update_walk_input(s, pressed, previous)
                self.animate_drink(s, min(.10, dt))
                self.animate_punch(s, min(.10, dt))
                self.animate_walk(s, min(.05, dt))
            self.animate_eyes(s, min(.10, dt))
            self.update_view(pc, s, pressed, min(.05, dt))
            self.update_peter(s, min(.10, dt))
            self.update_destination(s)
            self.update_checkpoint(s, min(.10, dt))
            self.update_mud(s, min(.10, dt))
            self.update_ramp(s)
            self.update_rope(s)
            self.update_damage(s, dt)
            self.update_liquid_effects(s, min(.10, dt))
            self.animate_smoke(s, min(.10, dt))
            self.animate_wheels(s, min(.10, dt))
            for mesh in s["original_meshes"]:
                mesh.set_hidden_in_game(True, False)
            self.hud(pc, s, min(.10, dt))
        except Exception:
            self.failed = True
            unreal.log_error("FleteBosque PIE:\n" + traceback.format_exc())


def main():
    if editor.get_game_world():
        raise RuntimeError("Detene Play antes de ejecutar el script.")
    if not all(MESH.values()):
        raise RuntimeError("Faltan las mallas BasicShapes de Unreal.")
    assets.make_directory(ROOT)
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    if registry.get_assets_by_package_name(MAP):
        if editor.get_editor_world().get_name() != MAP.rsplit("/", 1)[1]:
            if not levels.load_level(MAP):
                raise RuntimeError("No se pudo abrir el mapa del flete.")
        if not game.get_all_actors_with_tag(editor.get_editor_world(), READY):
            old = actors.get_all_level_actors()
            generated = [a for a in old if str(a.get_folder_path()).startswith("FleteBosque/")]
            mode = select_vehicle_mode(editor.get_editor_world())
            for actor in generated:
                actors.destroy_actor(actor)
            build(mode)
    else:
        mode = select_vehicle_mode(editor.get_editor_world())
        if not levels.new_level(MAP):
            raise RuntimeError("No se pudo crear el nivel " + MAP)
        build(mode)
    upgrade_details()
    upgrade_truck()
    upgrade_houses_and_eyes()
    upgrade_bottles()
    upgrade_hands()
    upgrade_effects()
    upgrade_workshop()
    upgrade_mud()
    upgrade_route()
    upgrade_landscape()
    upgrade_highway()
    upgrade_district()
    upgrade_cigarette()
    paint_options = [(label, (material(base), material(shade)))
                     for label, base, shade in TRUCK_COLORS]
    handler = getattr(builtins, "_flete_bosque_tick", None)
    if handler is not None:
        unreal.unregister_slate_post_tick_callback(handler)
    session = Playtest(paint_options)
    builtins._flete_bosque_tick = unreal.register_slate_post_tick_callback(session.tick)
    spawn_point = next((a for a in actors.get_all_level_actors() if a.actor_has_tag("FB_Arranque")), None)
    if spawn_point:
        actors.set_selected_level_actors([spawn_point])
    unreal.log("FLETE BOSQUE LISTO - V21: barrio de edificios junto a la autopista. Usá Play en el viewport.")


main()
